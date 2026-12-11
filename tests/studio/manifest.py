"""The case-pack schema behind the RTM Test Studio.

A pack is one JSON file: a list of cases, each naming a ``Scene`` and the
checks to run against it.  The GUI edits it, ``run`` executes it, and
``tests/test_studio_manifest.py`` pins the schema without a GPU or a display.

Design rules:

* **A pack is data, not code.**  It names scenes by ``module:Class`` so a pack
  stays valid when the scene file is edited, and it never imports anything
  itself.
* **Checks are independent.**  A case lists the ones it wants; a missing or
  unknown name is a validation error rather than a silent skip.
* **Baselines are optional.**  ``baseline_hash`` only runs for frames that have
  a recorded hash, so a fresh pack starts green and grows its baselines as the
  user accepts them.
"""
from __future__ import annotations

import json
import os
import time

VERSION = 1

#: Every check a case may ask for.  ``run`` implements exactly these.
CHECKS = (
    "renders",        # the frame draws without raising
    "not_blank",      # the frame has ink (not an empty stage)
    "deterministic",  # the same frame twice is bit-identical
    "time_budget",    # mean ms/frame within ``time_budget_ms``
    "baseline_hash",  # md5 matches ``baseline[frame]``
)

#: Checks that need a value in the case to mean anything.  ``baseline_hash`` is
#: deliberately absent: an empty baseline is the normal starting state -- the
#: first ``--update-baseline`` run records it.
NEEDS_VALUE = {"time_budget": "time_budget_ms"}


class ManifestError(ValueError):
    """A pack that cannot be run as written."""


def blank_case(cid="case", scene=""):
    """A case with the safe defaults (draws, has ink, is reproducible)."""
    return {
        "id": cid,
        "scene": scene,
        "enabled": True,
        "checks": ["renders", "not_blank", "deterministic"],
        # Mid-clip, not frame 0: a Create/FadeIn scene is still empty on its
        # first frame, and `not_blank` would (correctly) fail on a blank stage.
        "frames": [30, 45],
        "time_budget_ms": None,
        "baseline": {},
        "notes": "",
    }


def blank_pack(name="rtm-case-pack"):
    return {
        "version": VERSION,
        "name": name,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "fps": 60,
        "cases": [],
    }


def validate(pack):
    """Every problem with ``pack``, as human sentences (empty list = valid)."""
    errors = []
    if not isinstance(pack, dict):
        return ["the pack must be a JSON object"]
    if pack.get("version") != VERSION:
        errors.append("version must be %d (got %r)" % (VERSION, pack.get("version")))
    fps = pack.get("fps", 60)
    if not isinstance(fps, int) or fps <= 0:
        errors.append("fps must be a positive integer")
    cases = pack.get("cases")
    if not isinstance(cases, list):
        return errors + ["cases must be a list"]
    seen = set()
    for i, case in enumerate(cases):
        where = "case %d" % i
        if not isinstance(case, dict):
            errors.append("%s must be an object" % where)
            continue
        cid = case.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append("%s has no id" % where)
        elif cid in seen:
            errors.append("duplicate case id %r" % cid)
        else:
            seen.add(cid)
            where = "case %r" % cid
        scene = case.get("scene")
        if not isinstance(scene, str) or ":" not in scene:
            errors.append("%s: scene must be 'module:Class'" % where)
        checks = case.get("checks", [])
        if not isinstance(checks, list) or not checks:
            errors.append("%s: checks must be a non-empty list" % where)
        else:
            for name in checks:
                if name not in CHECKS:
                    errors.append("%s: unknown check %r" % (where, name))
                elif name in NEEDS_VALUE and not case.get(NEEDS_VALUE[name]):
                    errors.append("%s: check %r needs %s"
                                  % (where, name, NEEDS_VALUE[name]))
        frames = case.get("frames", [])
        if not isinstance(frames, list) or not frames:
            errors.append("%s: frames must be a non-empty list" % where)
        else:
            for f in frames:
                if not isinstance(f, int) or f < 0:
                    errors.append("%s: frame %r is not a non-negative int"
                                  % (where, f))
        budget = case.get("time_budget_ms")
        if budget is not None and (not isinstance(budget, (int, float))
                                   or budget <= 0):
            errors.append("%s: time_budget_ms must be a positive number" % where)
        baseline = case.get("baseline", {})
        if not isinstance(baseline, dict):
            errors.append("%s: baseline must be an object" % where)
    return errors


def save(pack, path):
    """Write ``pack`` after validating it; refuses to emit a broken pack."""
    errors = validate(pack)
    if errors:
        raise ManifestError("; ".join(errors))
    pack = dict(pack)
    pack["version"] = VERSION
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(pack, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return path


def load(path):
    """Read and validate a pack; raises :class:`ManifestError` when invalid."""
    with open(path, encoding="utf-8") as fh:
        pack = json.load(fh)
    errors = validate(pack)
    if errors:
        raise ManifestError("; ".join(errors))
    return pack


def enabled_cases(pack):
    """The cases ``run`` should execute, in pack order."""
    return [c for c in pack.get("cases", []) if c.get("enabled", True)]
