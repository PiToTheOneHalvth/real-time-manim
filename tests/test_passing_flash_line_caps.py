# -*- coding: utf-8 -*-
"""Windowed lines (ShowPassingFlash / Flash rays) must use true butt caps.

Native ``AddLine`` always extends a square cap half a stroke past both
endpoints.  For a static line that is the historical calibrated layout, but a
ShowPassingFlash line's ends are the moving pen tip and fading tail: CE (Cairo,
cap_style AUTO) draws butt ends.  The square cap added a whole stroke width on
Flash rays, making the start ring fat and leaving blobs at the tail that popped
off instead of shrinking smoothly (human-check 144, 01-强调与闪烁 step 2).  The
windowed line is now submitted as an exact-width 2-point AddLineStripF, which
has butt ends and MSAA coverage.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pytest

import real_time_manim  # noqa: F401
from manim import Line, ShowPassingFlash
from real_time_manim import camera_state
from real_time_manim.render.hooks import install_hooks
from real_time_manim.vulkan_bind import MLWindow


class _Rec:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def call(*args):
            self.calls.append((name, args))
            return 0
        return call


@pytest.fixture(autouse=True)
def _no_viewport():
    camera_state.set_viewport(None)
    yield
    camera_state.set_viewport(None)


def _win():
    win = MLWindow.__new__(MLWindow)
    win.win_w, win.win_h = 1920, 1080
    win.dll = _Rec()
    return win


def test_windowed_line_uses_exact_butt_strip():
    line = Line([-3, 0, 0], [3, 0, 0], stroke_width=5)
    anim = ShowPassingFlash(line, time_width=1.5, run_time=2.0)
    anim.begin()
    install_hooks(anim)
    anim.interpolate(0.05)

    win = _win()
    win._send_line(line, 1.0, 1920, 1080, 0.0, None)
    names = [n for n, _a in win.dll.calls]
    assert "AddLineStripF" in names, names
    assert "AddLine" not in names, "windowed AUTO line fell back to square caps"
    args = [a for n, a in win.dll.calls if n == "AddLineStripF"][0]
    coords, _alphas, npts, width = args[0], args[1], args[2], args[3]
    assert npts == 2
    # 5 manim units at 1080p = 6.75 px, exact (no +1 native round-up).
    assert float(width) == pytest.approx(6.75, abs=1e-6)
    # The segment ends are the window endpoints on the pristine line, with no
    # half-stroke square-cap overhang.
    sx = [coords[0], coords[2]]
    assert sx[1] - sx[0] > 0.0
    full_len = line.get_length() * 135.0
    sub = anim.get_sub_alpha(0.05, 0, 1)
    lo, hi = anim._get_bounds(sub)
    assert (sx[1] - sx[0]) / full_len == pytest.approx(hi - lo, abs=1e-3)


def test_unwindowed_line_keeps_historical_square_cap_path():
    line = Line([-3, 0, 0], [3, 0, 0], stroke_width=5)
    win = _win()
    win._send_line(line, 1.0, 1920, 1080, 0.0, None)
    names = [n for n, _a in win.dll.calls]
    assert "AddLine" in names and "AddLineStripF" not in names
