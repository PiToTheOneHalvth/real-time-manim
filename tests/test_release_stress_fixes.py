# -*- coding: utf-8 -*-
"""Regression locks for the release-stress fixes (2026-10-19).

Every test here corresponds to a defect found by the external stress suite in
``Desktop/RTM-StressTest``.  They are deliberately small and mostly avoid a
window except the two play-path tests at the end.
"""
from __future__ import annotations

import types

import numpy as np
import pytest

from manim import BLUE, RED, Circle, Scene, Square, VGroup

from real_time_manim.animations import (
    Animation,
    Create,
    DrawBorderThenFill,
    FadeIn,
    FadeOut,
    FadeTransformPieces,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Indicate,
    SpinInFromNothing,
    Uncreate,
    Unwrite,
    Write,
)
from real_time_manim.animations.base import color_to_rgb
from real_time_manim.record import fast_record_scene
from real_time_manim.vulkan_bind import MLWindow


def _filled(color=BLUE):
    return Square(side_length=1.0, color=color).set_fill(color, 0.5)


def _run(anim, t=0.5):
    anim.begin(0.0)
    anim.interpolate(t)
    anim.finish()


@pytest.mark.parametrize("factory", [
    lambda m: GrowFromCenter(m),
    lambda m: GrowFromCenter(m, point_color=RED),
    lambda m: GrowFromEdge(m, [0, -1, 0]),
    lambda m: GrowFromPoint(m, [0, 0, 0]),
    lambda m: SpinInFromNothing(m),
])
def test_grow_family_handles_filled_mobjects(factory):
    """GrowFrom* used lists where GrowArrow.finish expects id()-keyed dicts."""
    _run(factory(_filled()))


def test_spin_in_removes_rotation_channel_on_finish():
    mob = _filled()
    _run(SpinInFromNothing(mob, angle=np.pi / 2))
    assert not hasattr(mob, "_grow_rot")


def test_indicate_keeps_explicit_run_time():
    anim = Indicate(_filled(), run_time=3.0)
    assert anim.run_time == 3.0


def test_create_and_uncreate_stamp_lag_ratio():
    group = VGroup(_filled(), _filled())
    for cls in (Create, Uncreate):
        anim = cls(group, lag_ratio=0.25)
        anim.begin(0.0)
        anim.interpolate(0.5)
        assert abs(group._vulkan_lag_ratio - 0.25) < 1e-9
        anim.finish()


def test_draw_border_then_fill_applies_and_restores_stroke():
    mob = Circle(radius=0.7, color=BLUE).set_fill(BLUE, 0.5)
    original_width = float(mob.stroke_width)
    original_rgb = np.array(mob.stroke_rgbas[0][:3], dtype=float)
    anim = DrawBorderThenFill(mob, stroke_width=17, stroke_color=RED)
    anim.begin(0.0)
    anim.interpolate(0.25)
    assert abs(float(mob.stroke_width) - 17.0) < 1e-6
    got = np.array(mob.stroke_rgbas[0][:3], dtype=float)
    assert np.allclose(got, color_to_rgb(RED), atol=1e-3)
    anim.finish()
    assert abs(float(mob.stroke_width) - original_width) < 1e-6
    assert np.allclose(np.array(mob.stroke_rgbas[0][:3], dtype=float),
                       original_rgb, atol=1e-6)
    assert not any(getattr(fm, "_write_active", False)
                   for fm in mob.family_members_with_points())


def test_remover_flags_match_ce():
    assert Uncreate(_filled()).remover is True
    assert Uncreate(_filled(), remover=False).remover is False
    assert Unwrite(_filled()).remover is True


def test_ce_keyword_spellings_are_accepted():
    mob = _filled()
    Create(vmobject=mob)
    Uncreate(vmobject=mob)
    DrawBorderThenFill(vmobject=mob)
    Write(vmobject=mob)
    Unwrite(vmobject=mob)
    FadeIn(mobject=mob)
    GrowFromCenter(mobject=mob)
    GrowFromCenter(arrow=mob)          # RTM's old spelling still works


def test_play_without_bound_scene_raises():
    stub = types.SimpleNamespace(scene=None)
    with pytest.raises(RuntimeError, match="before the scene was bound"):
        MLWindow.play(stub, Create(_filled()))


def test_play_rejects_a_bare_mobject_like_ce():
    stub = types.SimpleNamespace(scene=object())
    with pytest.raises(TypeError, match="Unexpected argument"):
        MLWindow.play(stub, _filled())


def test_gradient_flat_shape_uses_the_bezier_filler():
    from real_time_manim.window.paint import _gradient_flat_shape

    plain = Square(side_length=1, color=BLUE).set_fill(BLUE, 0.8)
    sheen = Square(side_length=1, color=BLUE).set_fill(BLUE, 0.8).set_sheen(0.8)
    assert _gradient_flat_shape(plain) is False
    assert _gradient_flat_shape(sheen) is True


class _StubWindow:
    """Enough window for Timeline.render_at (no native DLL behind it)."""

    _fast_record = False
    _fast_record_fps = None

    def sync(self, scene):
        pass

    def tick(self):
        return True

    def request_readback(self):
        pass


def test_timeline_forward_walk_runs_finish_hooks():
    """jobs=2 / FrameServer walks must apply finish(), exactly like play()."""
    from real_time_manim.timeline import Timeline

    class _Probe(Animation):
        finished = False

        def __init__(self, mobject):
            super().__init__(mobject, run_time=0.5)

        def interpolate(self, t):
            pass

        def finish(self):
            type(self).finished = True
            super().finish()

    _Probe.finished = False
    scene = Scene()
    mob = Square(side_length=1)
    scene.add(mob)
    anim = _Probe(mob)
    tl = Timeline(_StubWindow(), scene)
    tl.add(anim, 0.0)
    tl.finalize()

    # raw render_at keeps manim's pure update semantics by default
    tl.render_at(0.6)
    assert _Probe.finished is False

    tl.finish_hooks = True
    tl2 = Timeline(_StubWindow(), scene)
    anim2 = _Probe(mob)
    tl2.add(anim2, 0.0)
    tl2.finalize()
    tl2.finish_hooks = True
    tl2.render_at(0.0)
    assert _Probe.finished is False
    tl2.render_at(0.6)
    assert _Probe.finished is True


# ---------------------------------------------------------------------------
# play-path integration: finish() and scene-membership cleanup
# ---------------------------------------------------------------------------
_STATE = {}


class _FinishProbe(Animation):
    finished = False

    def __init__(self, mobject):
        super().__init__(mobject, run_time=0.1)

    def finish(self):
        type(self).finished = True
        super().finish()


def test_play_runs_finish_and_removes_removers(tmp_path):
    _FinishProbe.finished = False
    _STATE.clear()

    class S(Scene):
        def construct(self):
            win = MLWindow(1920, 1080)
            win.scene = self
            a = _filled()
            self.add(a)
            win.play(_FinishProbe(a), run_time=0.1)
            _STATE["finish_ran"] = _FinishProbe.finished

            win.play(FadeOut(a), run_time=0.1)
            _STATE["after_fadeout"] = list(self.mobjects)

            c = _filled()
            d = Circle(radius=0.5, color=RED).set_fill(RED, 0.5)
            self.add(c)
            win.play(FadeTransformPieces(VGroup(c), VGroup(d)), run_time=0.1)
            _STATE["after_pieces"] = list(self.mobjects)
            win.close()

    fast_record_scene(S, out_path=str(tmp_path / "play_path.mp4"),
                      verbose=False)

    assert _STATE["finish_ran"] is True
    assert _STATE["after_fadeout"] == []
    assert len(_STATE["after_pieces"]) == 1
    assert isinstance(_STATE["after_pieces"][0], VGroup)
