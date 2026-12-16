# -*- coding: utf-8 -*-
"""A clamped drawable must not shear the picture.

The live recorder asks the window manager for e.g. 1920x1080; on a HiDPI
laptop panel it handed back 1419x1713.  The old ffmpeg filter was a plain
``scale=1920:1080``, so a 1.8-unit square came out 254x118 in the mp4 -- the
"compressed" recording reported from the wiki sweep.

``_fit_capture_filter`` crops the 16:9 band the scene is actually drawn into
and scales that, so the geometry survives.  These are pure string/arithmetic
checks: no window, no ffmpeg.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.recording import _fit_capture_filter


def test_exact_drawable_needs_no_filter():
    assert _fit_capture_filter(1920, 1080, 1920, 1080) is None
    assert _fit_capture_filter(960, 540, 960, 540) is None


def test_taller_drawable_crops_the_frame_band():
    f = _fit_capture_filter(1419, 1713, 1920, 1080)
    # band = round(1419 / (16/9)) = 798, centred: (1713 - 798) // 2 = 457
    assert f == ("crop=1419:798:0:457,"
                 "scale=1920:1080:flags=lanczos,setsar=1")


def test_wider_drawable_keeps_the_full_height():
    f = _fit_capture_filter(2000, 900, 1920, 1080)
    # band = 900 (the drawable is wider than 16:9), nothing is cropped away
    assert f.startswith("crop=2000:900:0:0,")
    assert "scale=1920:1080" in f


def test_every_scale_keeps_the_requested_aspect():
    """No branch may emit a bare non-uniform scale again."""
    for cap in ((1419, 1713), (2000, 900), (1280, 720), (1920, 1081)):
        f = _fit_capture_filter(cap[0], cap[1], 1920, 1080)
        assert f is None or "crop=" in f
