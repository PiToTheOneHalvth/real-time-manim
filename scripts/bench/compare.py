#!/usr/bin/env python3
"""Run the RTM-vs-ManimCE rows interleaved and print one ratio table.

The table on wiki page 09 is a median of three runs per side, but the two
engines used to be measured in separate batches.  On a laptop that drifts
(thermals, background load) that favours whichever side ran during the quiet
window.  This driver alternates ``RTM -> CE`` for every case in every
repetition, so both engines see the same machine state, and reports the
median plus the CE/RTM ratio.

    python scripts/bench/compare.py                 # rows 1-6
    python scripts/bench/compare.py --reps 5
    python scripts/bench/compare.py --cases text,static --reps 3

Both engines need their own interpreter only if they cannot coexist; these
scripts run one engine per process, so one Python with ``real-time-manim`` and
``manim==0.21.0`` installed is enough.  Use ``--rtm-python`` / ``--ce-python``
to point at separate virtualenvs.

Rows 7-8 (the 9,800-face surfaces) are not part of this driver: the CE side is
a multi-minute ``manim`` render, not a 240-frame record.  Run those with
``surface_*.py`` as described in README.md.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "bench")

SCENE_CASES = ("vector", "heavy", "text", "static")
IMAGE_CASES = ("img", "img_scrim")
DEFAULT_CASES = SCENE_CASES + IMAGE_CASES

LINE = re.compile(r"\[(rtm|ce)\]\s+(\S+)\s+[\d.]+ s\s+\((\d+) ms/frame")


def run(cmd, timeout):
    started = time.time()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                          timeout=timeout)
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out, time.time() - started


def measure_scene(engine, case, python, timeout):
    script = os.path.join("scripts", "bench", "scene_types_%s.py" % engine)
    code, out, wall = run([python, script, case], timeout)
    match = LINE.search(out)
    if code or not match:
        tail = "\n".join(out.strip().splitlines()[-8:])
        raise RuntimeError("%s %s failed (exit %s)\n%s" % (engine, case, code, tail))
    return int(match.group(3)), wall


def measure_images(engine, python, timeout):
    script = os.path.join("scripts", "bench", "images_%s.py" % engine)
    code, out, wall = run([python, script], timeout)
    found = {m.group(2): int(m.group(3)) for m in LINE.finditer(out)}
    missing = [name for name in IMAGE_CASES if name not in found]
    if code or missing:
        tail = "\n".join(out.strip().splitlines()[-8:])
        raise RuntimeError("%s images failed (exit %s, missing %s)\n%s"
                           % (engine, code, missing, tail))
    return found, wall


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--cases", default=",".join(DEFAULT_CASES))
    ap.add_argument("--rtm-python", default=sys.executable)
    ap.add_argument("--ce-python", default=sys.executable)
    ap.add_argument("--timeout", type=int, default=3600,
                    help="per-run timeout in seconds (default 3600)")
    ap.add_argument("--json", default=None,
                    help="write the raw medians here (default out/bench/compare.json)")
    args = ap.parse_args()

    wanted = [c.strip() for c in args.cases.split(",") if c.strip()]
    unknown = [c for c in wanted if c not in DEFAULT_CASES]
    if unknown:
        print("unknown case(s): %s (choose from %s)"
              % (", ".join(unknown), ", ".join(DEFAULT_CASES)))
        return 2

    image_cases = [c for c in wanted if c in IMAGE_CASES]
    if image_cases:
        print("preparing the 1600x900 keyframe for the image rows ...")
        code, out, _ = run([args.rtm_python, os.path.join("scripts", "bench",
                                                          "make_keyframe.py")],
                           args.timeout)
        if code:
            print(out.strip()[-800:])
            print("make_keyframe.py failed")
            return 1

    results = {case: {"rtm": [], "ce": []} for case in wanted}
    for rep in range(1, args.reps + 1):
        print("\nrepetition %d/%d" % (rep, args.reps))
        for case in wanted:
            if case in IMAGE_CASES:
                continue
            for engine, python in (("rtm", args.rtm_python), ("ce", args.ce_python)):
                ms, wall = measure_scene(engine, case, python, args.timeout)
                results[case][engine].append(ms)
                print("  %-3s %-8s %5d ms/frame  (%.1f s)" % (engine, case, ms, wall))
        if image_cases:
            for engine, python in (("rtm", args.rtm_python), ("ce", args.ce_python)):
                found, wall = measure_images(engine, python, args.timeout)
                for name in image_cases:
                    results[name][engine].append(found[name])
                print("  %-3s %-8s %s  (%.1f s)"
                      % (engine, "images",
                         ", ".join("%s %d ms/f" % (n, found[n]) for n in image_cases),
                         wall))

    print("\n%-10s %8s %8s %10s" % ("case", "RTM", "ManimCE", "CE/RTM"))
    print("-" * 40)
    summary = {}
    missing = False
    for case in wanted:
        rtm = results[case]["rtm"]
        ce = results[case]["ce"]
        if not rtm or not ce:
            print("%-10s %8s %8s %10s" % (case, "?", "?", "?"))
            missing = True
            continue
        r, c = statistics.median(rtm), statistics.median(ce)
        summary[case] = {"rtm_ms_per_frame": r, "ce_ms_per_frame": c,
                         "ce_over_rtm": round(c / r, 2),
                         "reps": min(len(rtm), len(ce))}
        print("%-10s %8.0f %8.0f %9.2fx" % (case, r, c, c / r))

    payload = {
        "host": platform.node(),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "reps": args.reps,
        "cases": summary,
    }
    path = args.json or os.path.join(OUT, "compare.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
    print("\nwrote %s" % path)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
