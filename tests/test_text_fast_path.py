# -*- coding: utf-8 -*-
"""Unit tests for the plain-Text fast path and updater-aware root cache.

The fast path collects a Text root's glyph fills straight into packed arrays
for ``AddBezierRunPacked``; a VGroup with several Text children must emit every
child's pack in order, and any non-plain glyph must still fall back to the
per-glyph path without leaving stale packed data behind.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pytest  # noqa: E402
from manim import BLACK, WHITE, Text, VGroup  # noqa: E402

from real_time_manim.animations.base import set_anim_opacity  # noqa: E402
from real_time_manim.camera_state import get_viewport, set_viewport  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402

W, H = 1920, 1080


class _PackRecorder:
    """Stub native DLL recording the packed glyph-run calls."""

    def __init__(self):
        self.packs = []
        self.alphas = []

    def AddBezierRunPacked(self, count, pts, counts, scale, ax, ay,
                           offx, offy, bdy, fill, stroke, alpha):
        self.packs.append([counts[i] for i in range(count)])
        self.alphas.append([alpha[i] for i in range(count)])

    def __getattr__(self, name):
        def _call(*args, **kwargs):
            return 0
        return _call


class _FakeWindow(MLWindow):
    """An MLWindow with only the paint fields the glyph-run code touches."""

    def __init__(self, rec):
        self.dll = rec
        self._native_dll = rec
        self._add_bezier_run = lambda *a: None
        self._add_bezier_run_packed = rec.AddBezierRunPacked
        self.win_w = W
        self.win_h = H


def _window():
    rec = _PackRecorder()
    win = _FakeWindow(rec)
    return win, rec


def test_multiple_text_children_keep_every_pack_in_order():
    old_vp = get_viewport()
    set_viewport(None)
    try:
        win, rec = _window()
        t1 = Text("hello", font_size=24, color=WHITE)
        t2 = Text("world", font_size=24, color=WHITE)
        win._glyph_run_begin()
        assert win._send_text_glyphs_fast(t1, 1.0, W, H, None, 0.0)
        assert win._send_text_glyphs_fast(t2, 1.0, W, H, None, 0.0)
        # A legacy glyph added while fast packs are pending must decline so
        # the slow path flushes the packs first instead of reordering them.
        assert win._glyph_run_add(None, 0, 0, 0, 0, 0, 0, 0,
                                  None, None, 1.0) is False
        win._glyph_run_end()
        assert len(rec.packs) == 2
        assert len(rec.packs[0]) == len(t1.submobjects)
        assert len(rec.packs[1]) == len(t2.submobjects)
    finally:
        set_viewport(old_vp)


def test_non_plain_glyph_declines_without_publishing_a_pack():
    old_vp = get_viewport()
    set_viewport(None)
    try:
        win, rec = _window()
        t = Text("hello", font_size=24, color=BLACK)
        win._glyph_run_begin()
        assert win._send_text_glyphs_fast(t, 1.0, W, H, None, 0.0) is False
        assert "_glyph_run_fast" not in win.__dict__
        win._glyph_run_end()
        assert rec.packs == []
    finally:
        set_viewport(old_vp)


def test_root_updater_detection_covers_children():
    plain = VGroup(Text("a"), Text("b"))
    assert MLWindow._root_has_updaters(plain) is False

    child = Text("c")
    child.add_updater(lambda m, dt: None)
    assert MLWindow._root_has_updaters(VGroup(Text("a"), child)) is True

    root = Text("d")
    root.add_updater(lambda m, dt: None)
    assert MLWindow._root_has_updaters(root) is True


def test_fast_path_applies_per_glyph_anim_opacity():
    old_vp = get_viewport()
    set_viewport(None)
    try:
        win, rec = _window()
        t = Text("ab", font_size=24, color=WHITE)
        assert len(t.submobjects) == 2
        set_anim_opacity(t.submobjects[0], 0.5)
        win._glyph_run_begin()
        assert win._send_text_glyphs_fast(t, 1.0, W, H, None, 0.0)
        win._glyph_run_end()
        assert len(rec.alphas) == 1
        assert rec.alphas[0] == [pytest.approx(0.5), pytest.approx(1.0)]
    finally:
        set_viewport(old_vp)


def test_fast_path_skips_zero_opacity_glyphs():
    old_vp = get_viewport()
    set_viewport(None)
    try:
        win, rec = _window()
        t = Text("ab", font_size=24, color=WHITE)
        set_anim_opacity(t.submobjects[0], 0.0)
        win._glyph_run_begin()
        assert win._send_text_glyphs_fast(t, 1.0, W, H, None, 0.0)
        win._glyph_run_end()
        assert rec.alphas == [[pytest.approx(1.0)]]
    finally:
        set_viewport(old_vp)
