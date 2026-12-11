"""The stress plans, without a GPU.

A plan is data, and ``build`` only creates a class (the window is opened in
``construct``), so everything except the actual render is testable here.
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRESS = os.path.join(REPO, "tests", "stress")
if STRESS not in sys.path:
    sys.path.insert(0, STRESS)

import profiles as P  # noqa: E402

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



def test_every_profile_has_a_plan_and_a_builder():
    for name in P.PROFILES:
        plan = P.plan(name)
        assert plan["name"] == name
        assert plan["params"], name
        assert plan["ceilings"]["ms_per_frame"] > 0
        assert plan["ceilings"]["rss_mb"] > 0


def test_overrides_only_touch_known_parameters():
    plan = P.plan("many_mobjects", count=10, frames=5)
    assert plan["params"]["count"] == 10
    assert plan["params"]["frames"] == 5
    # an override that the profile does not use is ignored, not an error
    plan = P.plan("degenerate", count=99)
    assert "count" not in plan["params"]


def test_an_unknown_profile_is_an_error():
    with pytest.raises(KeyError):
        P.plan("no_such_profile")


def test_build_returns_a_scene_subclass_for_every_profile():
    from real_time_manim import Scene

    for name in P.PROFILES:
        cls = P.build(P.plan(name))
        assert isinstance(cls, type) and issubclass(cls, Scene), name
        assert cls.__name__


def test_the_plans_scale_with_their_parameters():
    small = P.build(P.plan("deep_nesting", depth=2, fanout=2))
    large = P.build(P.plan("deep_nesting", depth=4, fanout=2))
    assert small is not large
    # the plan is carried into the class, so a report can name what ran
    assert P.plan("many_mobjects", count=1234)["params"]["count"] == 1234


def test_the_runner_judges_against_the_ceilings():
    R = _load_runner("stress_run", os.path.join(STRESS, "run.py"))

    good = {"profile": "p", "params": {}, "frames_rendered": 10,
            "frames_expected": 10, "grab_ms_per_frame": 1.0,
            "wall_s": 1.0, "rss_before_mb": 100.0, "rss_peak_mb": 110.0,
            "ceilings": {"ms_per_frame": 80.0, "rss_mb": 2048.0}}
    ok, checks = R.judge(good)
    assert ok, checks

    slow = dict(good, grab_ms_per_frame=999.0)
    ok, checks = R.judge(slow)
    assert not ok and checks["ms_per_frame"][0] is False

    fat = dict(good, rss_peak_mb=99999.0)
    ok, checks = R.judge(fat)
    assert not ok and checks["rss_mb"][0] is False

    short = dict(good, frames_rendered=9)
    ok, checks = R.judge(short)
    assert not ok and checks["frames"][0] is False
