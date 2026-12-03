"""Homotopy must END on its deformed shape (ManimCE parity).

RTM's ``Homotopy.finish`` used to copy the begin-state points back onto the
mobject, so every homotopy snapped back to its start shape on the last frame.
Measured on the wiki sample ``03-动画/移动与旋转/02-沿路径与同态变换``
(``Homotopy(wave, rect, run_time=2.0, rate_func=linear)``): at t=3.13 s RTM
showed the undeformed rectangle where CE shows the wave, 3.03 % of the frame
visibly different -- the worst end-state pair in the whole wiki sweep.
"""
import numpy as np

from manim import Rectangle, YELLOW

from real_time_manim.animations.homotopy import Homotopy


def wave(x, y, z, t):
    return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)


def test_homotopy_keeps_its_deformation_after_finish():
    rect = Rectangle(width=4.4, height=1.6, color=YELLOW)
    anim = Homotopy(wave, rect, run_time=2.0, rate_func=lambda t: t)
    anim.begin(0.0)
    anim.interpolate(2.0)
    deformed = np.asarray(rect.points).copy()
    anim.finish()
    after = np.asarray(rect.points)
    assert np.allclose(after, deformed), (
        "finish() put the begin-state points back: the deformation vanished")
    # ...and the shape really is deformed (a flat rectangle has one y).
    ys = after[np.abs(after[:, 0]) <= 2.2][:, 1]
    assert ys.max() - ys.min() > 0.2, "the wave did not bend the rectangle"
