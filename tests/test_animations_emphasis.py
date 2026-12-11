# -*- coding: utf-8 -*-
"""The custom emphasis / reveal animations: geometry and opacity over time.

These classes are driven by ``begin(t)`` + ``interpolate(t)`` (absolute time),
so they can be evaluated without a window or a GPU.  The tests pin the
behaviour the scenes rely on: the scale pulse of ``Indicate``, the on/off grid
of ``Blink``, the subset cut of ``ShowIncreasingSubsets``, the spiral path of
``SpiralIn``, and the delegation of the three thin wrappers.
"""
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import (LEFT, ORIGIN, RIGHT, UP, Line, Square, VGroup,  # noqa: E402
                   PURE_YELLOW)
from real_time_manim.animations.blink import Blink  # noqa: E402
from real_time_manim.animations.indicate import Indicate  # noqa: E402
from real_time_manim.animations.move_along_path import MoveAlongPath  # noqa: E402
from real_time_manim.animations.move_to_target import MoveToTarget  # noqa: E402
from real_time_manim.animations.replacement_transform import (  # noqa: E402
    ReplacementTransform,
)
from real_time_manim.animations.show_increasing_subsets import (  # noqa: E402
    ShowIncreasingSubsets,
)
from real_time_manim.animations.spiral_in import SpiralIn  # noqa: E402
from real_time_manim.state import get_anim_opacity  # noqa: E402


def _square(x=0.0, y=0.0, side=0.5):
    return Square(side_length=side).move_to([x, y, 0.0])


def _fill_alpha(mob):
    return float(np.asarray(mob.fill_rgbas)[0][3])


# ---------------------------------------------------------------------------
# Indicate
# ---------------------------------------------------------------------------

def test_indicate_keeps_the_callers_run_time():
    anim = Indicate(_square(), run_time=3.0)
    assert anim.run_time == 3.0


def test_indicate_pulses_to_scale_factor_and_back():
    sq = _square()
    anim = Indicate(sq, scale_factor=1.4, run_time=2.0)
    anim.begin(0.0)

    anim.interpolate(0.0)
    assert sq._grow_scale == pytest.approx(1.0)

    anim.interpolate(1.0)                       # rate_func peaks at the middle
    assert sq._grow_scale == pytest.approx(1.4)

    anim.interpolate(2.0)
    assert sq._grow_scale == pytest.approx(1.0)


def test_indicate_tints_toward_the_indicate_colour_and_back():
    sq = _square()
    sq.set_fill("#123456", 1.0)
    anim = Indicate(sq, color=PURE_YELLOW, run_time=1.0)
    anim.begin(0.0)
    start = np.array(sq.fill_rgbas[0][:3], dtype=float)

    anim.interpolate(0.5)                       # peak
    peak = np.array(sq.fill_rgbas[0][:3], dtype=float)
    assert np.allclose(peak, [1.0, 1.0, 0.0], atol=0.02)

    anim.interpolate(1.0)
    assert np.allclose(np.array(sq.fill_rgbas[0][:3], dtype=float), start,
                       atol=0.02)


def test_indicate_without_a_colour_leaves_the_fill_alone():
    sq = _square()
    sq.set_fill("#204060", 1.0)
    anim = Indicate(sq, color=None, run_time=1.0)
    anim.begin(0.0)
    before = np.array(sq.fill_rgbas, dtype=float)
    anim.interpolate(0.5)
    assert np.allclose(np.array(sq.fill_rgbas, dtype=float), before)


# ---------------------------------------------------------------------------
# Blink
# ---------------------------------------------------------------------------

def test_blink_duration_follows_its_phases():
    on, off, blinks = 0.25, 0.5, 2
    anim = Blink(_square(), time_on=on, time_off=off, blinks=blinks)
    assert anim.run_time == pytest.approx(blinks * (on + off) + on)

    hidden_end = Blink(_square(), time_on=on, time_off=off, blinks=blinks,
                       hide_at_end=True)
    assert hidden_end.run_time == pytest.approx(blinks * (on + off))


def test_blink_hides_during_the_off_phase():
    sq = _square()
    anim = Blink(sq, time_on=0.5, time_off=0.5, blinks=1)
    anim.begin(0.0)
    assert _fill_alpha(sq) == pytest.approx(1.0)

    anim.interpolate(0.25)                     # inside time_on
    assert _fill_alpha(sq) == pytest.approx(1.0)

    anim.interpolate(0.75)                     # inside time_off
    assert _fill_alpha(sq) == pytest.approx(0.0)


def test_blink_hide_at_end_leaves_the_mobject_hidden():
    sq = _square()
    anim = Blink(sq, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=True)
    anim.begin(0.0)
    anim.interpolate(anim.run_time)
    anim.finish()
    assert _fill_alpha(sq) == pytest.approx(0.0)


def test_blink_visible_at_end_by_default():
    sq = _square()
    anim = Blink(sq, time_on=0.5, time_off=0.5, blinks=1)
    anim.begin(0.0)
    anim.interpolate(anim.run_time - 1e-6)
    anim.finish()
    assert _fill_alpha(sq) == pytest.approx(1.0)


def test_blink_finish_restores_a_mobj_hidden_by_a_phase_boundary():
    sq = _square()
    anim = Blink(sq, time_on=0.5, time_off=0.5, blinks=1)
    anim.begin(0.0)
    anim.interpolate(anim.run_time)             # exactly on the boundary
    anim.finish()
    assert _fill_alpha(sq) == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# ShowIncreasingSubsets
# ---------------------------------------------------------------------------

def _group(n=4):
    return VGroup(*[_square(0.6 * i) for i in range(n)])


def test_show_increasing_subsets_starts_hidden():
    group = _group(4)
    ShowIncreasingSubsets(group, run_time=2.0)
    assert all(get_anim_opacity(m) == pytest.approx(0.0)
               for m in group.submobjects)


def test_show_increasing_subsets_reveals_floor_of_alpha_times_n():
    group = _group(4)
    anim = ShowIncreasingSubsets(group, run_time=2.0)
    anim.begin(0.0)

    anim.interpolate(0.0)
    assert [get_anim_opacity(m) for m in group.submobjects] == [0, 0, 0, 0]

    anim.interpolate(1.0)                      # alpha 0.5 -> 2 of 4
    assert [get_anim_opacity(m) for m in group.submobjects] == [1, 1, 0, 0]

    anim.interpolate(2.0)                      # alpha 1.0 -> all
    assert [get_anim_opacity(m) for m in group.submobjects] == [1, 1, 1, 1]


def test_show_increasing_subsets_honours_a_custom_int_func():
    group = _group(4)
    anim = ShowIncreasingSubsets(group, int_func=lambda x: 1, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(1.0)
    assert [get_anim_opacity(m) for m in group.submobjects] == [1, 0, 0, 0]


def test_show_increasing_subsets_finish_reveals_everything():
    group = _group(3)
    anim = ShowIncreasingSubsets(group, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(0.0)
    anim.finish()
    assert all(get_anim_opacity(m) == pytest.approx(1.0)
               for m in group.submobjects)


# ---------------------------------------------------------------------------
# SpiralIn
# ---------------------------------------------------------------------------

def _spiral_group():
    centre = _square(0.0)
    a = _square(1.0)
    b = _square(-1.0, 0.5)
    return VGroup(centre, a, b)


def test_spiral_in_starts_outside_and_transparent():
    group = _spiral_group()
    centre = np.array(group.get_center(), dtype=float)
    anim = SpiralIn(group, scale_factor=4.0, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(0.0)

    for shape, data in zip(group.submobjects, anim.shapes_data):
        assert get_anim_opacity(shape) == pytest.approx(0.0)
        # scaled away from the group centre by `scale_factor`
        expected = data["final_position"] + (
            data["final_position"] - centre) * 4.0
        assert np.allclose(shape.get_center(), expected, atol=1e-6)


def test_spiral_in_finish_restores_positions_and_opacity():
    group = _spiral_group()
    final = [np.array(s.get_center(), dtype=float) for s in group.submobjects]
    anim = SpiralIn(group, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(0.0)
    anim.finish()

    for shape, pos in zip(group.submobjects, final):
        assert np.allclose(shape.get_center(), pos, atol=1e-6)
        assert get_anim_opacity(shape) == pytest.approx(1.0)


def test_spiral_in_fades_in_during_the_first_fraction():
    group = _spiral_group()
    anim = SpiralIn(group, fade_in_fraction=0.5, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(0.0)
    anim.interpolate(0.25)                     # half of the fade-in window
    shape = group.submobjects[1]
    assert 0.0 < get_anim_opacity(shape) < 1.0


# ---------------------------------------------------------------------------
# Thin wrappers
# ---------------------------------------------------------------------------

def test_move_along_path_follows_the_path():
    mob = _square()
    path = Line(LEFT, RIGHT)
    anim = MoveAlongPath(mob, path, run_time=1.0)
    anim.begin(0.0)

    anim.interpolate(0.0)
    assert np.allclose(mob.get_center(), path.point_from_proportion(0.0),
                       atol=1e-6)
    anim.interpolate(0.5)
    assert np.allclose(mob.get_center(), path.point_from_proportion(0.5),
                       atol=1e-6)
    anim.interpolate(1.0)
    assert np.allclose(mob.get_center(), path.point_from_proportion(1.0),
                       atol=1e-6)


def test_move_to_target_ends_on_the_target():
    mob = _square()
    mob.target = _square(2.0, 1.0)
    target = np.array(mob.target.get_center(), dtype=float)
    anim = MoveToTarget(mob, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(1.0)
    assert np.allclose(mob.get_center(), target, atol=1e-6)


def test_move_to_target_without_a_target_raises_a_clear_error():
    # manim leaves ``Mobject.target`` as None, not absent, so CE's
    # hasattr()-based check never fired and ``None`` crashed inside begin().
    mob = _square()
    assert getattr(mob, "target", "missing") is None
    with pytest.raises(ValueError, match="generate_target"):
        MoveToTarget(mob, run_time=1.0)


def test_move_to_target_after_generate_target_works():
    mob = _square()
    mob.generate_target()
    mob.target.shift(RIGHT * 2)
    anim = MoveToTarget(mob, run_time=1.0)
    anim.begin(0.0)
    anim.interpolate(1.0)
    assert np.allclose(mob.get_center(), [2.0, 0.0, 0.0], atol=1e-6)


def test_replacement_transform_replaces_in_the_scene():
    src, dst = _square(), _square(1.0)
    anim = ReplacementTransform(src, dst, run_time=1.0)
    assert anim.replace_mobject_with_target_in_scene is True
    anim.begin(0.0)
    anim.interpolate(1.0)
    assert np.allclose(src.get_center(), [1.0, 0.0, 0.0], atol=1e-6)
