"""The RTM Test Studio's pack schema, without a GPU or a display.

``tests/studio`` is a developer tool (a GUI that builds a case pack, and a
runner that executes it).  What it must never do is emit a pack that the runner
cannot execute, so the schema rules are pinned here.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(REPO, "tests", "studio")
for path in (REPO, STUDIO):
    if path not in sys.path:
        sys.path.insert(0, path)

import manifest as M  # noqa: E402

def _load_runner(name, path):
    """Import a runner script under a unique module name.

    Three suites carry a ``run.py`` (studio / stress / leak); a plain
    ``import run`` returns whichever was imported first, so the studio's test
    picked up the stress runner and lost ``resolve_scene``.  Loading by path
    under a suite-specific name keeps them apart.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module



def test_a_blank_case_passes_validation():
    pack = M.blank_pack()
    pack["cases"].append(M.blank_case("one", "cases.scenes:BasicSquare"))
    assert M.validate(pack) == []


def test_round_trip_through_disk(tmp_path):
    pack = M.blank_pack("round-trip")
    pack["cases"].append(M.blank_case("a", "cases.scenes:BasicSquare"))
    path = tmp_path / "pack.json"
    M.save(pack, str(path))
    again = M.load(str(path))
    assert again["name"] == "round-trip"
    assert [c["id"] for c in again["cases"]] == ["a"]
    assert again["version"] == M.VERSION


def test_save_refuses_a_broken_pack(tmp_path):
    pack = M.blank_pack()
    pack["cases"].append(M.blank_case("dup", "cases.scenes:BasicSquare"))
    pack["cases"].append(M.blank_case("dup", "cases.scenes:BasicSquare"))
    try:
        M.save(pack, str(tmp_path / "bad.json"))
    except M.ManifestError as exc:
        assert "duplicate case id" in str(exc)
    else:                                   # pragma: no cover - the assert is the point
        raise AssertionError("a duplicate id was written to disk")


def test_validation_catches_each_rule():
    base = M.blank_case("ok", "cases.scenes:BasicSquare")

    def broken(**changes):
        case = dict(base)
        case.update(changes)
        pack = M.blank_pack()
        pack["cases"] = [case]
        return M.validate(pack)

    assert any("scene must be" in e for e in broken(scene="no-colon"))
    assert any("unknown check" in e for e in broken(checks=["renders", "nope"]))
    assert any("needs time_budget_ms" in e
               for e in broken(checks=["time_budget"], time_budget_ms=None))
    # An empty baseline is legal: it is what the first --update-baseline run fills.
    assert broken(checks=["baseline_hash"], baseline={}) == []
    assert any("frames must be" in e for e in broken(frames=[]))
    assert any("not a non-negative int" in e for e in broken(frames=[-1]))
    assert any("time_budget_ms must be" in e
               for e in broken(time_budget_ms=-5))
    assert any("version must be" in e
               for e in M.validate({"version": 99, "cases": []}))


def test_disabled_cases_are_skipped():
    pack = M.blank_pack()
    on = M.blank_case("on", "cases.scenes:BasicSquare")
    off = M.blank_case("off", "cases.scenes:BasicSquare")
    off["enabled"] = False
    pack["cases"] = [on, off]
    assert [c["id"] for c in M.enabled_cases(pack)] == ["on"]


def test_the_built_in_scenes_are_discoverable():
    import gui                                  # imports without a display

    scenes = gui.discover_scenes()
    assert "cases.scenes:BasicSquare" in scenes
    assert all(":" in spec for spec in scenes)
    # every discovered scene must survive validation as a case
    for spec in scenes:
        pack = M.blank_pack()
        pack["cases"].append(M.blank_case("probe", spec))
        assert M.validate(pack) == [], spec


def test_the_runner_resolves_a_discovered_scene():
    R = _load_runner("studio_run", os.path.join(STUDIO, "run.py"))

    cls = R.resolve_scene("cases.scenes:BasicSquare")
    assert isinstance(cls, type)
    try:
        R.resolve_scene("cases.scenes:NoSuchScene")
    except AttributeError:
        pass
    else:                                       # pragma: no cover
        raise AssertionError("an unknown class resolved")
