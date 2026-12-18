# -*- coding: utf-8 -*-
"""Per-glyph animated opacity must reach a Text root's glyphs.

TransformMatchingShapes' default mismatch branch (and FadeTransformPieces on
Text parts) parks fade opacity on the glyph leaves inside detached wrappers.
The Text paint branch passed only the root alpha to each glyph, so unmatched
source words stayed fully opaque while the target faded in over them (wiki
03-动画/匹配变换/01-匹配变换-shapes_default).  These tests pin both text send
paths: plain glyphs and the `_letter_alphas` Write path.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pytest

import real_time_manim  # noqa: F401
from manim import Text
from real_time_manim.animations.base import set_anim_opacity
from real_time_manim.animations.transform_matching_shapes import (
    TransformMatchingShapes,
)
from real_time_manim.vulkan_bind import MLWindow


class _Recorder:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def call(*args):
            self.calls.append((name, args))
            return 0
        return call


@pytest.fixture(autouse=True)
def _no_viewport():
    from real_time_manim import camera_state
    camera_state.set_viewport(None)
    yield
    camera_state.set_viewport(None)


def _text_window():
    win = MLWindow.__new__(MLWindow)
    win.win_w, win.win_h = 1920, 1080
    win.dll = _Recorder()
    win._text_baseline_for = lambda mob: 0.0
    return win


def test_plain_text_path_multiplies_glyph_anim_opacity():
    text = Text("ab", font_size=30)
    set_anim_opacity(text.submobjects[0], 0.5)
    win = _text_window()
    sent = []
    win._cached_vmobject_leaf = (
        lambda sub, a, w, h, rot, parent_offset, is_text=False:
        sent.append((sub, a)))
    win._send_impl(text, angle=0.0, parent_alpha=1.0)
    assert [a for _sub, a in sent] == [pytest.approx(0.5), pytest.approx(1.0)]


def test_write_text_path_multiplies_glyph_anim_opacity():
    text = Text("ab", font_size=30)
    set_anim_opacity(text.submobjects[0], 0.5)
    win = _text_window()
    win._send_text_write(text, {0: 1.0, 1: 1.0}, 1920, 1080, 1.0)
    fills = [a for name, a in win.dll.calls
             if name == "AddBezierPath" and a[12] == 1]
    assert len(fills) == 2
    assert [a[13] for a in fills] == [pytest.approx(0.5), pytest.approx(1.0)]


def test_transform_matching_shapes_fades_unmatched_text_source():
    src = Text("abcdef", font_size=44)
    tar = Text("uvwxyz", font_size=44).move_to(src)
    anim = TransformMatchingShapes(src, tar, run_time=4.0)
    anim.begin(0.0)
    anim.interpolate(2.0)          # halfway through the crossfade
    win = _text_window()
    sent = []
    win._cached_vmobject_leaf = (
        lambda sub, a, w, h, rot, parent_offset, is_text=False:
        sent.append(a))
    win._send_impl(src, angle=0.0, parent_alpha=1.0)
    assert sent and all(a < 0.75 for a in sent), (
        "mismatched source glyphs are still fully opaque during the fade: %r"
        % sent)
