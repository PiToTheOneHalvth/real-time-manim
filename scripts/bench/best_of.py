"""Best-of-each RTM-vs-ManimCE comparison.

The published tables used to compare *defaults*.  This harness sweeps each
engine's tunables and reports the fastest run it managed, so the number next to
ManimCE is "the best CE can do here" rather than "CE's defaults":

* ManimCE -- ``config.max_inflight_encoders`` (how many partial movies encode
  while the scene keeps drawing).  CE pins ``crf=23`` and has no other knob.
* RTM -- ``jobs`` (frame-parallel worker *processes*, the only thing that uses
  more than one core).  Run at ``crf=23`` so both sides encode at the same rate
  factor; RTM's default is 18.

Both sides render the same four workloads (``scene_types_ce.py`` /
``scene_types_rtm.py``): vector, heavy, text, static.  Every configuration is
run ``--repeats`` times and the minimum wall time is kept -- on a laptop the
clock drifts, and "best" means best.

Usage::

    python scripts/bench/best_of.py                 # 4 s clips, 2 repeats
    python scripts/bench/best_of.py --seconds 12 --scenes heavy
    python scripts/bench/best_of.py --json out.json

The RTM runs need the native library on the loader path (``LD_LIBRARY_PATH`` /
``DYLD_LIBRARY_PATH`` pointing at ``dist/release``) and ffmpeg on ``PATH``;
the CE runs need ManimCE's own dependencies only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
CE = os.path.join(HERE, "scene_types_ce.py")
RTM = os.path.join(HERE, "scene_types_rtm.py")

CE_CONFIGS = [("inflight=1", {"CE_INFLIGHT": "1"}),
              ("inflight=4", {"CE_INFLIGHT": "4"})]
RTM_CONFIGS = [("jobs=none", {}),
               ("jobs=4", {"RTM_JOBS": "4"}),
               ("jobs=8", {"RTM_JOBS": "8"})]

LINE = re.compile(r"^\[(ce|rtm)\]\s+(\S+)\s+([0-9.]+) s")


def run_one(script, scene, env_extra, seconds, crf):
    env = dict(os.environ)
    env["BENCH_SECONDS"] = str(seconds)
    env["RTM_CRF"] = str(crf)
    env.update(env_extra)
    proc = subprocess.run([sys.executable, script, scene], cwd=ROOT, env=env,
                          capture_output=True, text=True)
    for line in proc.stdout.splitlines():
        m = LINE.match(line.strip())
        if m:
            return float(m.group(3))
    raise RuntimeError("%s %s failed:\n%s\n%s"
                       % (os.path.basename(script), scene,
                          proc.stdout[-800:], proc.stderr[-800:]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=4.0,
                    help="clip length per workload (default 4)")
    ap.add_argument("--scenes", nargs="*",
                    default=["vector", "heavy", "text", "static"])
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--crf", type=int, default=23,
                    help="rate factor for both sides (CE is fixed at 23)")
    ap.add_argument("--json", default=None)
    args = ap.parse_args(argv)

    results = {}
    for scene in args.scenes:
        results[scene] = {"ce": {l: float("inf") for l, _ in CE_CONFIGS},
                          "rtm": {l: float("inf") for l, _ in RTM_CONFIGS}}
        # Repeat-major and engine-interleaved: one CE configuration, then the
        # RTM ones, again -- so a clock/thermal drift inside a scene's sweep
        # lands on both engines instead of biasing whichever ran last.
        for _ in range(args.repeats):
            for label, extra in CE_CONFIGS:
                t = run_one(CE, scene, extra, args.seconds, args.crf)
                results[scene]["ce"][label] = min(results[scene]["ce"][label], t)
            for label, extra in RTM_CONFIGS:
                extra = dict(extra)
                extra.setdefault("RTM_CRF", str(args.crf))
                t = run_one(RTM, scene, extra, args.seconds, args.crf)
                results[scene]["rtm"][label] = min(results[scene]["rtm"][label], t)

    print("\n| scene | CE best | RTM best | CE / RTM |")
    print("| --- | ---: | ---: | ---: |")
    for scene in args.scenes:
        ce = min(results[scene]["ce"].items(), key=lambda kv: kv[1])
        rtm = min(results[scene]["rtm"].items(), key=lambda kv: kv[1])
        print("| %s | %.2f s (%s) | %.2f s (%s) | **%.2fx** |"
              % (scene, ce[1], ce[0], rtm[1], rtm[0], ce[1] / rtm[1]))

    print("\nAll configurations (wall seconds, best of %d):" % args.repeats)
    print("\n| scene | " + " | ".join(l for l, _ in CE_CONFIGS)
          + " | " + " | ".join(l for l, _ in RTM_CONFIGS) + " |")
    print("| --- |" + " ---: |" * (len(CE_CONFIGS) + len(RTM_CONFIGS)))
    for scene in args.scenes:
        row = ["%.2f" % results[scene]["ce"][l] for l, _ in CE_CONFIGS]
        row += ["%.2f" % results[scene]["rtm"][l] for l, _ in RTM_CONFIGS]
        print("| %s | %s |" % (scene, " | ".join(row)))

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"seconds": args.seconds, "crf": args.crf,
                       "repeats": args.repeats, "results": results},
                      fh, indent=2)
        print("\nwrote %s" % args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
