# -*- coding: utf-8 -*-
"""``Timeline._local_time``: the frame-grid snap behind exact seeks.

The live recorder evaluates each play on its own local grid (``k / fps``) while
a timeline walk samples global times (``start + k / fps``) and subtracts the
start.  That subtraction is not bit-identical to ``k / fps``, and the last bit
reaches the framebuffer: the paint truncates ``rgb * alpha * 255`` to 8 bits, so
a 1e-16 alpha difference flips that truncation on a few frames per clip (the
``jobs=N`` vs ``jobs=None`` two-frame difference of #126, and the same class of
drift in `render_mp4` / `FrameServer`).
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.timeline import Timeline  # noqa: E402


def _bare(step):
    """A Timeline with only ``_frame_duration`` filled in."""
    tl = object.__new__(Timeline)
    tl._frame_duration = lambda: step
    return tl


def test_a_global_time_snaps_back_onto_the_local_grid():
    step = 1.0 / 60.0
    tl = _bare(step)
    for start in (0.3, 1.0, 2.5):
        for k in range(0, 40):
            assert tl._local_time(start + k * step, start) == k * step


def test_the_snap_is_bit_exact_not_merely_close():
    step = 1.0 / 60.0
    tl = _bare(step)
    local = tl._local_time(0.3 + 7 * step, 0.3)
    # a non-snapped subtraction differs in the last bit
    assert local == 7 * step
    assert (0.3 + 7 * step) - 0.3 != 7 * step


def test_a_true_sub_frame_seek_is_left_alone():
    step = 1.0 / 60.0
    tl = _bare(step)
    t, start = 0.3 + 7 * step + 0.004, 0.3
    assert tl._local_time(t, start) == pytest.approx(t - start, abs=0.0)
    assert tl._local_time(t, start) == t - start


def test_a_zero_start_needs_no_snapping():
    step = 1.0 / 60.0
    tl = _bare(step)
    t = 7 * step
    assert tl._local_time(t, 0.0) == t


def test_an_unknown_frame_duration_returns_the_raw_difference():
    tl = _bare(0.0)
    assert tl._local_time(0.42, 0.3) == pytest.approx(0.12, abs=1e-12)
    tl = _bare(None)
    assert tl._local_time(0.42, 0.3) == pytest.approx(0.12, abs=1e-12)


def test_a_staggered_start_off_the_grid_survives():
    # LaggedStart-style offsets are not frame multiples; they must not move.
    step = 1.0 / 60.0
    tl = _bare(step)
    start = 0.3 + step / 3.0
    t = start + 5 * step
    assert tl._local_time(t, start) == pytest.approx(5 * step, abs=1e-12)
