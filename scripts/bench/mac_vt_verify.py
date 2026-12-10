#!/usr/bin/env python3
"""Verify the macOS VideoToolbox recorder against the two defects round 2 found.

Both are invisible in a single successful recording, so they need a check that
looks at the *file*, not at the wall clock:

* **hold** -- a no-updater ``Wait(4.0)`` (VT repeat path).  ``#110`` broke it:
  ``Vulkan_VTRepeat`` appended indices 1..239 while capture #0 was still in a
  slot, ``Vulkan_VTFinish`` drained it last, and AVAssetWriter refused the
  non-monotonic PTS (``[vt] finish: The operation could not be completed``).
  Pass = 240 frames and no exception.
* **vt** -- VT present vs no-present decoded framemd5.  ``#111`` (no-present)
  held one swapchain image, so "Method A" wrote frame N's pixels under PTS
  N-1; with the blit recorder the shift showed up as a *different file* while
  a single run still looked fine.  ``#114`` keeps two images.  Pass = every
  aggregate identical across 1 present + N no-present runs.
* **pipe** -- the x264 pipe, present vs no-present, must stay *byte*-identical
  (the no-present change is native and paints both paths).

``all`` (the default) runs the three.  Everything is recorded in a child
process so each run starts from a clean native state, exactly like the bench
drivers do::

    python scripts/bench/mac_vt_verify.py              # all checks
    python scripts/bench/mac_vt_verify.py vt --runs 5  # more no-present reps
    python scripts/bench/mac_vt_verify.py pipe --keep out/mac_vt

Exit code 0 = every check passed, 1 = a check failed, 2 = not macOS / no ffmpeg.
The clips are deleted unless ``--keep`` names a directory.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS = 60
SECONDS = 4.0
FRAMES = int(SECONDS * FPS)


# ---------------------------------------------------------------------------
# scenes (child process only -- importing manim in the parent would be waste)
# ---------------------------------------------------------------------------

def _hold_scene():
    from real_time_manim import BLUE, Scene, Square, Wait
    from real_time_manim.vulkan_bind import MLWindow

    class Hold(Scene):
        """No updaters: the recorder's frozen-repeat path does all the work."""

        def construct(self):
            win = MLWindow(1920, 1080)
            win.scene = self
            self.add(Square(color=BLUE).set_fill(BLUE, 0.6))
            win.play(Wait(SECONDS))
            win.close()

    return Hold


def _text_scene():
    from real_time_manim import GREY, Scene, Text, WHITE, Wait
    from real_time_manim.vulkan_bind import MLWindow

    class TextMoving(Scene):
        """10 moving labels: every frame changes, so a shift is visible."""

        def construct(self):
            win = MLWindow(1920, 1080)
            win.scene = self
            self.always_update_mobjects = True
            for i in range(10):
                t = Text("the same rule, at every scale", font_size=24,
                         color=WHITE if i % 2 else GREY)
                t.move_to([-5.2 + (i % 2) * 5.2, 3.2 - (i // 2) * 1.4, 0])
                t.add_updater(lambda m, dt: m.shift([0, 0.004 * dt * 60, 0]))
                self.add(t)
            win.play(Wait(SECONDS))
            win.close()

    return TextMoving


def _rotating_scene():
    from real_time_manim import BLUE, Scene, Square, YELLOW, Rotate, TAU
    from real_time_manim.vulkan_bind import MLWindow

    class Rotating(Scene):
        """The bench `static` row: a big square turning, so nothing is frozen."""

        def construct(self):
            win = MLWindow(1920, 1080)
            win.scene = self
            for i in range(400):
                sq = Square(side_length=0.18, color=BLUE).set_fill(BLUE, 0.6)
                sq.move_to([-8.0 + (i % 40) * 0.41, 3.6 - (i // 40) * 0.4, 0])
                self.add(sq)
            big = Square(side_length=3.0, color=YELLOW).set_fill(YELLOW, 0.7)
            self.add(big)
            win.play(Rotate(big, angle=TAU, run_time=SECONDS))
            win.close()

    return Rotating


SCENES = {"hold": _hold_scene, "vt": _text_scene, "pipe": _rotating_scene}


def _record_child(kind, out_path):
    """Child entry point: record one clip and print ``RESULT <seconds> <path>``."""
    sys.path.insert(0, ROOT)
    from real_time_manim.record import fast_record_scene

    scene = SCENES[kind]()
    started = time.time()
    fast_record_scene(scene, out_path, overwrite=True, verbose=False)
    print("RESULT %.3f %s" % (time.time() - started, out_path))


# ---------------------------------------------------------------------------
# parent: spawn, hash, compare
# ---------------------------------------------------------------------------

def _require_macos():
    if sys.platform != "darwin":
        print("this check targets macOS (VideoToolbox); nothing to verify here")
        raise SystemExit(2)
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print("%s must be on PATH to verify the recordings" % tool)
            raise SystemExit(2)


def _record(kind, out_path, no_present, vt, timeout=300):
    env = dict(os.environ)
    # Explicitly both ways: VideoToolbox is the macOS default now, so popping
    # the variable would still record through VT for the pipe check.
    env["RTM_MAC_VT"] = "1" if vt else "0"
    env["RTM_NO_PRESENT"] = "1" if no_present else "0"
    started = time.time()
    proc = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "_record", kind, out_path],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
    wall = time.time() - started
    seconds = None
    for line in reversed((proc.stdout or "").splitlines()):
        if line.startswith("RESULT "):
            seconds = float(line.split()[1])
            break
    if proc.returncode != 0:
        tail = "\n".join(((proc.stdout or "") + (proc.stderr or "")).strip()
                         .splitlines()[-6:])
        raise RuntimeError("recording failed for %s (no-present=%s, vt=%s)\n%s"
                           % (kind, no_present, vt, tail))
    return seconds if seconds is not None else wall


def _frames(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return int(out or 0)


def _framemd5(path):
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "framemd5", "-"],
        capture_output=True, check=True).stdout
    return hashlib.md5(out).hexdigest()


def _file_md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def check_hold(out_dir):
    path = os.path.join(out_dir, "hold.mp4")
    try:
        seconds = _record("hold", path, no_present=True, vt=True)
    except RuntimeError as exc:
        print("  FAIL: the frozen hold raised (D2: #113 drain):\n%s" % exc)
        return False
    frames = _frames(path)
    ok = frames == FRAMES
    print("  %s: %d/%d frames, %.2f ms/frame  %s"
          % ("PASS" if ok else "FAIL", frames, FRAMES, seconds * 1e3 / FRAMES,
             "" if ok else "(AVAssetWriter did not finish the hold)"))
    return ok


def check_vt(out_dir, runs):
    present = os.path.join(out_dir, "vt_present.mp4")
    seconds = _record("vt", present, no_present=False, vt=True)
    reference = _framemd5(present)
    print("  present    %s  (%.1f ms/frame)" % (reference[:8], seconds * 1e3 / FRAMES))
    ok = True
    for i in range(runs):
        path = os.path.join(out_dir, "vt_nopresent_%d.mp4" % (i + 1))
        seconds = _record("vt", path, no_present=True, vt=True)
        got = _framemd5(path)
        same = got == reference
        ok = ok and same
        print("  no-present %d %s  (%.1f ms/frame)  %s"
              % (i + 1, got[:8], seconds * 1e3 / FRAMES, "== present" if same
                 else "!= present (D1: two images / #114)"))
    return ok


def check_pipe(out_dir):
    present = os.path.join(out_dir, "pipe_present.mp4")
    absent = os.path.join(out_dir, "pipe_nopresent.mp4")
    _record("pipe", present, no_present=False, vt=False)
    _record("pipe", absent, no_present=True, vt=False)
    want, got = _file_md5(present), _file_md5(absent)
    ok = want == got
    print("  present %s / no-present %s  %s"
          % (want[:8], got[:8], "byte-identical" if ok else "DIFFERENT"))
    return ok


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_record":
        _record_child(argv[1], argv[2])
        return 0
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("check", nargs="?", default="all",
                        choices=("all", "hold", "vt", "pipe"))
    parser.add_argument("--runs", type=int, default=3,
                        help="no-present repetitions for the vt check")
    parser.add_argument("--keep", default=None,
                        help="directory to keep the clips in (default: temp)")
    args = parser.parse_args(argv)

    _require_macos()
    out_dir = args.keep or tempfile.mkdtemp(prefix="rtm_mac_vt_verify_")
    os.makedirs(out_dir, exist_ok=True)
    print("macOS VT recorder verification -> %s" % out_dir)
    results = []
    try:
        if args.check in ("all", "hold"):
            results.append(("hold", check_hold(out_dir)))
        if args.check in ("all", "vt"):
            results.append(("vt", check_vt(out_dir, max(1, args.runs))))
        if args.check in ("all", "pipe"):
            results.append(("pipe", check_pipe(out_dir)))
    finally:
        if not args.keep:
            shutil.rmtree(out_dir, ignore_errors=True)
    failed = [name for name, ok in results if not ok]
    print("RESULT: %s" % ("PASS" if not failed else "FAIL (%s)" % ", ".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
