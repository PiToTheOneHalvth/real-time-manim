"""Repeat a scene ``N`` times in one process and look for growth.

    python tests/leak/run.py --profile many_mobjects --count 50 --cycles 8

Each cycle opens a window, builds the scene, renders a few frames and closes --
so a retained window, a cached mobject or an encoder that never finished shows
up as RSS that keeps climbing.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, HERE, os.path.join(REPO, "tests", "stress")):
    if path not in sys.path:
        sys.path.insert(0, path)

import probe as L  # noqa: E402
import profiles as P  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", default="many_mobjects")
    ap.add_argument("--count", type=int, default=50)
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--cycles", type=int, default=8)
    ap.add_argument("--growth", type=float, default=L.DEFAULT_GROWTH_MB)
    ap.add_argument("--report", default=None)
    args = ap.parse_args(argv)

    plan = P.plan(args.profile, count=args.count, frames=args.frames)
    scene_cls = P.build(plan)

    from real_time_manim.frames import FrameServer

    def one_cycle():
        server = FrameServer(scene_cls)
        try:
            times = server.frame_times(60)
            for index in range(min(args.frames, len(times))):
                server.grab_pixels(times[index])
        finally:
            server.close()

    samples = []
    started = time.perf_counter()
    for cycle in range(args.cycles):
        one_cycle()
        import gc
        gc.collect()          # see probe.cycles(): cycles, not retention
        rss = L.current_rss_mb()
        samples.append(rss if rss is not None else L.peak_rss_mb())
        print("[leak] cycle %2d  rss %.0f MB" % (cycle + 1, samples[-1]), flush=True)
    elapsed = time.perf_counter() - started

    ok, checks = L.judge(samples, args.growth)
    print("\n| check | result | detail |")
    print("| --- | --- | --- |")
    for name, (passed, detail) in checks.items():
        print("| %s | %s | %s |" % (name, "pass" if passed else "**FAIL**", detail))
    print("\n[leak] %s in %.1f s (%d cycles)" % ("PASS" if ok else "FAIL",
                                                 elapsed, args.cycles))
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump({"profile": args.profile, "samples_mb": samples,
                       "checks": {k: list(v) for k, v in checks.items()},
                       "elapsed_s": round(elapsed, 2)}, fh, indent=2)
            fh.write("\n")
        print("[leak] report written to %s" % args.report)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
