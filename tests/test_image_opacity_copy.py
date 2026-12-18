"""ImageMobject opacity style state survives copies and drives the quad.

Report E19: the wiki's ``d.set_opacity(0.5)`` followed by ``FadeIn(d)`` came
out fully opaque in RTM.  ``Mobject.__deepcopy__`` drops every ``_rtm_*``
attribute so texture caches stay per-object; ImageMobject's scalar opacity
(``_rtm_tex_opacity``) and its uniform-alpha flag are style, not cache.  The
FadeIn starting/target copies lost them, interpolated 0 -> 1 by default, and
finished at alpha 1.  These tests keep the copy and the submitted quad honest.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np
import pytest

try:
    from manim import FadeIn, ImageMobject
    from real_time_manim.render.image import send_image
except Exception as e:  # pragma: no cover - import guard
    pytest.skip("manim/RTM unavailable: %s" % e, allow_module_level=True)


def _image():
    arr = np.full((8, 8, 3), 120, dtype=np.uint8)
    return ImageMobject(arr)


def test_copy_keeps_scalar_opacity_state():
    d = _image().set_opacity(0.5)
    c = d.copy()
    assert c._rtm_tex_opacity == pytest.approx(127.0 / 255.0)
    assert c._rtm_uniform_alpha is True
    # Cache/revision attributes must still stay per-object.
    assert not any(k in c.__dict__ for k in (
        "_rtm_tex_cache", "_rtm_tex_token", "_rtm_alpha_rev"))


def test_fade_in_interpolation_ends_at_set_opacity():
    d = _image().set_opacity(0.5)
    anim = FadeIn(d)
    starting = anim.create_starting_mobject()
    target = anim.create_target()
    assert starting._rtm_tex_opacity == pytest.approx(0.0)
    assert target._rtm_tex_opacity == pytest.approx(127.0 / 255.0)

    target_copy = target.copy()
    d.interpolate(starting, target_copy, 0.5)
    assert d._rtm_tex_opacity == pytest.approx(0.5 * 127.0 / 255.0)
    d.interpolate(starting, target_copy, 1.0)
    assert d._rtm_tex_opacity == pytest.approx(127.0 / 255.0)
    assert d.stroke_opacity == pytest.approx(0.5)


class _RecorderDLL(object):
    def __init__(self):
        self.quads = []

    def AddImageQuad(self, token, key, buf, w, h, xy8, opacity):
        self.quads.append((int(w), int(h), float(opacity)))


class _StubWindow(object):
    win_w = 640
    win_h = 360

    def __init__(self):
        self.dll = _RecorderDLL()


def test_send_image_submits_scalar_opacity():
    d = _image().set_opacity(0.5)
    win = _StubWindow()
    assert send_image(win, d)
    assert len(win.dll.quads) == 1
    w, h, opacity = win.dll.quads[0]
    assert (w, h) == (8, 8)
    assert opacity == pytest.approx(127.0 / 255.0)
