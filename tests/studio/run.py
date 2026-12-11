"""Execute a case pack produced by the studio GUI.

    python tests/studio/run.py pack.json                 # run it
    python tests/studio/run.py pack.json --report r.json # + machine-readable report
    python tests/studio/run.py pack.json --update-baseline

Each case renders the frames it lists through ``FrameServer`` (frame-exact, no
ffmpeg) and runs the checks it asks for.  Exit code 0 = every check passed.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)

import manifest as M  # noqa: E402


def resolve_scene(spec):
    """``module:Class`` -> the class, with the repo root and the studio on path."""
    module_name, _, qual = spec.partition(":")
    if not module_name or not qual:
        raise M.ManifestError("scene %r is not 'module:Class'" % spec)
    module = importlib.import_module(module_name)
    obj = module
    for part in qual.split("."):
        obj = getattr(obj, qual and part)
    if not isinstance(obj, type):
        raise M.ManifestError("scene %r is not a class" % spec)
    return obj


def _note(result, name, ok, detail):
    """AND one frame's verdict into a check (a case passes only if every frame does)."""
    previous = result["checks"].get(name)
    if previous is None:
        result["checks"][name] = (bool(ok), detail)
    elif previous[0] and not ok:
        result["checks"][name] = (False, detail)


def _md5(raw):
    return hashlib.md5(bytes(raw)).hexdigest()


def _ink(raw, w, h):
    """Pixels that are not pure black, as a fraction of the frame."""
    view = memoryview(raw).cast("B")
    lit = 0
    for i in range(0, len(view), 4):
        if view[i] or view[i + 1] or view[i + 2]:
            lit += 1
    return lit / float(max(1, w * h))


def run_case(case, fps, update_baseline=False):
    """Run one case; returns ``(result, baseline_updates)``."""
    from real_time_manim.frames import FrameServer

    scene_cls = resolve_scene(case["scene"])
    checks = case.get("checks", [])
    wanted = sorted(set(int(f) for f in case["frames"]))
    frames = {}
    updates = {}
    grab_ms = 0.0
    result = {"id": case["id"], "scene": case["scene"], "checks": {},
              "frames": wanted, "error": None}

    server = FrameServer(scene_cls)
    try:
        times = server.frame_times(fps)
        if not times:
            raise M.ManifestError("the scene produced no frames")
        width, height = server.frame_size
        for index in wanted:
            if index >= len(times):
                result["checks"]["renders"] = (
                    False, "frame %d is past the end (%d frames)"
                    % (index, len(times)))
                continue
            grab_started = time.perf_counter()
            raw = server.grab_pixels(times[index])
            grab_ms += (time.perf_counter() - grab_started) * 1000.0
            frames[index] = raw
            result["checks"].setdefault("renders", (True, "ok"))
            if "deterministic" in checks:
                again = server.grab_pixels(times[index])
                same = _md5(raw) == _md5(again)
                _note(result, "deterministic", same,
                      "identical" if same
                      else "frame %d differs on a re-grab" % index)
            if "not_blank" in checks:
                frac = _ink(raw, width, height)
                _note(result, "not_blank", frac > 0.0005,
                      "%.4f%% ink" % (frac * 100.0))
            if "baseline_hash" in checks:
                digest = _md5(raw)
                recorded = (case.get("baseline") or {}).get(str(index))
                if update_baseline or not recorded:
                    updates[str(index)] = digest
                    _note(result, "baseline_hash", True,
                          "recorded %s" % digest[:8])
                else:
                    ok = recorded == digest
                    _note(result, "baseline_hash", ok,
                          digest[:8] if ok else "frame %d: %s != %s"
                          % (index, digest[:8], recorded[:8]))
    finally:
        server.close()

    # The budget is about the FRAME cost, not the scene build: a pack that
    # included construct() would fail on the first run of every heavy scene and
    # pass on the second (the SVG/TeX caches are warm), which is noise.
    if "time_budget" in checks:
        budget = float(case["time_budget_ms"])
        per_frame = grab_ms / float(max(1, len(frames)))
        result["checks"]["time_budget"] = (
            per_frame <= budget,
            "%.1f ms/frame (budget %.1f)" % (per_frame, budget))
    result["elapsed_ms"] = round(grab_ms, 1)
    return result, updates


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pack")
    ap.add_argument("--report", default=None)
    ap.add_argument("--update-baseline", action="store_true")
    ap.add_argument("--only", nargs="*", default=None,
                    help="case ids to run (default: every enabled case)")
    args = ap.parse_args(argv)

    pack = M.load(args.pack)
    cases = M.enabled_cases(pack)
    if args.only:
        cases = [c for c in cases if c["id"] in set(args.only)]
    if not cases:
        print("[studio] no cases to run")
        return 1

    results = []
    changed = False
    for case in cases:
        print("[studio] %-24s %s" % (case["id"], case["scene"]), flush=True)
        try:
            result, updates = run_case(case, pack.get("fps", 60),
                                       args.update_baseline)
        except Exception as exc:                     # a broken case must not stop the run
            result = {"id": case["id"], "scene": case["scene"], "checks": {},
                      "error": "%s: %s" % (type(exc).__name__, exc),
                      "elapsed_ms": 0.0, "frames": case.get("frames", [])}
            updates = {}
        if updates:
            case.setdefault("baseline", {}).update(updates)
            changed = True
        results.append(result)

    failed = 0
    print("\n| case | check | result | detail |")
    print("| --- | --- | --- | --- |")
    for result in results:
        if result["error"]:
            failed += 1
            print("| %s | run | **FAIL** | %s |"
                  % (result["id"], result["error"]))
            continue
        for name in ("renders", "not_blank", "deterministic",
                     "baseline_hash", "time_budget"):
            if name not in result["checks"]:
                continue
            ok, detail = result["checks"][name]
            if not ok:
                failed += 1
            print("| %s | %s | %s | %s |"
                  % (result["id"], name, "pass" if ok else "**FAIL**", detail))
    print("\n[studio] %d case(s), %d failing check(s)" % (len(results), failed))

    if changed:
        M.save(pack, args.pack)
        print("[studio] baselines written to %s" % args.pack)
    if args.report:
        import json
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump({"pack": args.pack, "results": results}, fh, indent=2)
            fh.write("\n")
        print("[studio] report written to %s" % args.report)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
