# -*- coding: utf-8 -*-
"""``Line.animate.add_tip()`` / ``tip.animate.set_color`` must leave ONE tip.

Report: ``04-图形与文本/02b-箭头尖端-tips_base`` (4.2-5.5 s) drew two heads on
the red line: a red ghost at the original endpoint plus the yellow real tip
shifted left by one ``tip_length``.

Root cause: `_MethodAnimation` aligns a Line with no submobjects to its target
that has an ``ArrowTriangleFilledTip`` by padding the Line with a
``VectorizedPoint``.  During the animation the placeholder morphs into the
target tip (correct), but at ``finish()`` the method is re-applied to the
already-interpolated Line: ``add_tip()`` shortens the shaft a second time and
appends a real tip next to the now-solid placeholder.  The placeholder kept
``fill_rgbas`` alpha=1.0 copied from the target while its stale ``fill_opacity``
attribute still read 0, so the paint path drew it as a filled red triangle.

The fix drops the align padding before re-running the methods; the real target
tip then lines up with ``target_copy`` during the final interpolation.
"""
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import real_time_manim  # noqa: F401,E402  -- installs bundled manim + aliases
from manim import (  # noqa: E402
    Arc,
    ArrowTriangleFilledTip,
    Line,
    PI,
    RED,
    YELLOW,
)
from manim.mobject.types.vectorized_mobject import (  # noqa: E402
    VectorizedPoint,
)


def _run(anim):
    anim.begin()
    anim.interpolate(0.5)
    anim.interpolate(1.0)
    anim.finish()


def _line():
    return Line(
        [-5.5, 0.75, 0],
        [0.5, 0.75, 0],
        color=RED,
        stroke_width=7,
        tip_length=0.6,
    )


def test_line_animate_add_tip_has_single_tip_at_the_real_endpoint():
    line = _line()
    anim = line.animate.add_tip().build()
    anim.begin()
    # mid-animation padding is what draws the growing head -- keep it alive.
    assert any(isinstance(s, VectorizedPoint) for s in line.submobjects)
    anim.interpolate(0.5)
    assert any(isinstance(s, VectorizedPoint) for s in line.submobjects)
    anim.interpolate(1.0)
    anim.finish()

    assert len(line.submobjects) == 1, [
        type(s).__name__ for s in line.submobjects
    ]
    tip = line.submobjects[0]
    assert isinstance(tip, ArrowTriangleFilledTip)
    assert line.get_tip() is tip
    assert line.tip is tip and tip in line
    # The shaft stops at the tip base (-0.1); the tip apex is the line end 0.5.
    tpts = np.asarray(tip.points)
    assert float(tpts[:, 0].min()) == pytest.approx(-0.1, abs=1e-6)
    assert float(tpts[:, 0].max()) == pytest.approx(0.5, abs=1e-6)
    assert float(np.asarray(line.points)[:, 0].max()) == pytest.approx(
        -0.1, abs=1e-6)


def test_tip_animate_set_color_updates_the_single_tip_in_place():
    line = _line()
    _run(line.animate.add_tip().build())
    tip = line.get_tip()
    _run(tip.animate.set_color(YELLOW).build())

    assert len(line.submobjects) == 1
    assert line.submobjects[0] is tip and line.tip is tip
    assert tip.get_color() == YELLOW
    assert line.get_color() == RED
    # Correct tip geometry survives the colour animation.
    tpts = np.asarray(tip.points)
    assert float(tpts[:, 0].min()) == pytest.approx(-0.1, abs=1e-6)
    assert float(tpts[:, 0].max()) == pytest.approx(0.5, abs=1e-6)


def test_line_animate_add_tip_at_start_leaves_single_start_tip():
    line = _line()
    _run(line.animate.add_tip(at_start=True).build())

    assert len(line.submobjects) == 1
    assert isinstance(line.submobjects[0], ArrowTriangleFilledTip)
    assert line.has_start_tip()
    assert line.start_tip is line.submobjects[0]
    assert line.start_tip in line
    tpts = np.asarray(line.start_tip.points)
    assert float(tpts[:, 0].min()) == pytest.approx(-5.5, abs=1e-6)
    assert float(tpts[:, 0].max()) == pytest.approx(-4.9, abs=1e-6)
    assert float(np.asarray(line.points)[:, 0].min()) == pytest.approx(
        -4.9, abs=1e-6)


def test_arc_animate_add_tip_leaves_single_tip():
    arc = Arc(
        radius=1.1,
        start_angle=-PI / 4,
        angle=PI / 2,
        color=YELLOW,
        stroke_width=7,
    )
    _run(arc.animate.add_tip(tip_length=0.3).build())

    assert len(arc.submobjects) == 1, [
        type(s).__name__ for s in arc.submobjects
    ]
    assert isinstance(arc.submobjects[0], ArrowTriangleFilledTip)
    assert arc.get_tip() is arc.submobjects[0]


class _Recorder:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def _call(*args, **kwargs):
            self.calls.append((name, args))
            return 0
        return _call


def _capture(renderer, mob):
    rec = _Recorder()
    real = renderer.dll
    renderer.dll = rec
    try:
        renderer._send(mob)
    finally:
        renderer.dll = real
    return rec.calls


@pytest.fixture(scope="module")
def renderer():
    try:
        import real_time_manim.vulkan_bind as vb
    except Exception as exc:  # pragma: no cover - optional native lib
        pytest.skip("Vulkan binding unavailable: %s" % exc)
    try:
        win = vb.MLWindow(1920, 1080)
    except Exception as exc:  # pragma: no cover - no runtime display/GPU
        pytest.skip("Vulkan window unavailable: %s" % exc)
    yield win
    try:
        win.close()
    except Exception:
        pass


def test_padding_is_not_painted_as_a_second_filled_tip(renderer):
    """After finish only the real yellow tip is emitted, not the ghost padding.

    Before the fix the painted calls were AddLine x2 + AddPolygon (real yellow
    tip) + AddBezierPath (12-point ghost VectorizedPoint filled red).
    """
    line = _line()
    _run(line.animate.add_tip().build())
    tip = line.get_tip()
    _run(tip.animate.set_color(YELLOW).build())
    assert not any(isinstance(s, VectorizedPoint) for s in line.submobjects)

    calls = _capture(renderer, line)
    names = [name for name, _args in calls]
    assert names.count("AddPolygon") == 1, names
    assert "AddBezierPath" not in names, (
        "the align-padding VectorizedPoint was still painted as a filled "
        "shape: %s" % names)
    assert not any(isinstance(s, VectorizedPoint) for s in line.submobjects)
