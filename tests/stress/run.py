"""Run one stress profile and judge it against its ceilings.

    python tests/stress/run.py --profile many_mobjects --count 4000 --frames 120
    python tests/stress/run.py --profile degenerate
    python tests/stress/run.py --list

Renders through ``FrameServer`` (frame-exact, no ffmpeg) and reports mean
ms/frame and peak RSS.  Exit 0 when both stay under the profile's ceilings.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)

import profiles as P  # noqa: E402


def _rss_mb():
    """Peak resident set size in MiB (Linux: KiB, macOS: bytes)."""
    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return raw / 1024.0 if sys.platform != "darwin" else raw / (1024.0 * 1024.0)


def run(profile_plan, fps=60):
    """Render the profile; returns the measurement dict."""
    from real_time_manim.frames import FrameServer

    scene_cls = P.build(profile_plan)
    frames = int(profile_plan["params"].get("frames", 60))
    rss_before = _rss_mb()
    started = time.perf_counter()
    server = FrameServer(scene_cls)
    try:
        times = server.frame_times(fps)
        if not times:
            raise RuntimeError("the profile produced no frames")
        take = min(frames, len(times))
        grab_started = time.perf_counter()
        for index in range(take):
            server.grab_pixels(times[index])
        grab_ms = (time.perf_counter() - grab_started) * 1000.0
    finally:
        server.close()
    wall = time.perf_counter() - started
    return {
        "profile": profile_plan["name"],
        "params": profile_plan["params"],
        "frames_rendered": take,
        "frames_expected": len(times),
        "frames_wanted": frames,
        "grab_ms_per_frame": round(grab_ms / max(1, take), 2),
        "wall_s": round(wall, 2),
        "rss_before_mb": round(rss_before, 1),
        "rss_peak_mb": round(_rss_mb(), 1),
        "ceilings": profile_plan["ceilings"],
    }


def judge(measurement):
    """``(ok, {name: (passed, detail)})`` against the profile's ceilings."""
    checks = {}
    ceil = measurement["ceilings"]
    per_frame = measurement["grab_ms_per_frame"]
    checks["ms_per_frame"] = (
        per_frame <= ceil["ms_per_frame"],
        "%.1f ms/frame (ceiling %.1f)" % (per_frame, ceil["ms_per_frame"]))
    peak = measurement["rss_peak_mb"]
    checks["rss_mb"] = (
        peak <= ceil["rss_mb"],
        "%.0f MB peak (ceiling %.0f)" % (peak, ceil["rss_mb"]))
    wanted = measurement.get("frames_wanted", measurement["frames_expected"])
    expected = min(wanted, measurement["frames_expected"])
    checks["frames"] = (
        measurement["frames_rendered"] == expected,
        "%d/%d frames" % (measurement["frames_rendered"], expected))
    return all(ok for ok, _ in checks.values()), checks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", default=None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--count", type=int, default=None)
    ap.add_argument("--depth", type=int, default=None)
    ap.add_argument("--fanout", type=int, default=None)
    ap.add_argument("--per-frame", dest="per_frame", type=int, default=None)
    ap.add_argument("--plays", type=int, default=None)
    ap.add_argument("--report", default=None)
    args = ap.parse_args(argv)

    if args.list or not args.profile:
        print("%-16s %-56s %s" % ("profile", "what", "defaults"))
        for name, spec in sorted(P.PROFILES.items()):
            print("%-16s %-56s %s" % (name, spec["what"], spec["default"]))
        return 0

    overrides = {k: getattr(args, k) for k in
                 ("frames", "count", "depth", "fanout", "per_frame", "plays")
                 if getattr(args, k) is not None}
    plan = P.plan(args.profile, **overrides)
    print("[stress] %s: %s" % (plan["name"], plan["what"]))
    print("[stress] params %s" % plan["params"])
    measurement = run(plan)
    ok, checks = judge(measurement)

    print("\n| check | result | detail |")
    print("| --- | --- | --- |")
    for name, (passed, detail) in checks.items():
        print("| %s | %s | %s |" % (name, "pass" if passed else "**FAIL**", detail))
    print("\n[stress] %s in %.1f s (rss %.0f MB -> %.0f MB)"
          % ("PASS" if ok else "FAIL", measurement["wall_s"],
             measurement["rss_before_mb"], measurement["rss_peak_mb"]))

    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump({"measurement": measurement,
                       "checks": {k: list(v) for k, v in checks.items()}},
                      fh, indent=2)
            fh.write("\n")
        print("[stress] report written to %s" % args.report)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
