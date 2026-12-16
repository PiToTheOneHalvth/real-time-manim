"""Write on a container: nested Text keeps its outline; family leaves are not cut twice.

A ``Write(Table(...))`` / ``Write(VGroup(Text(...), ...))`` is the bundled
ManimCE ``DrawBorderThenFill`` on a multi-family container:

* CE tags every point-bearing family member ``_write_active`` and interpolates
  the real stroke width 2 -> 0 while the fill ramps in.  RTM's ``is_text``
  branch used to suppress that stroke as soon as fill appeared, so table /
  matrix cells went flat grey during the second half instead of thinning
  outline + fill.  The ``_write_active`` guard in ``_send_vmobject`` and the
  exact-width stroke keep them identical to CE.
* CE cuts each family member's points in phase 1; RTM's container stagger also
  writes ``_vulkan_progress`` on direct children.  A Table's ``Line`` members
  were therefore cut a second time / hidden (missing borders), so multi-family
  DrawBorderThenFill tags its family members ``_vulkan_points_partial`` while
  the root keeps the raw-alpha stagger driver.
* A standalone Text root goes through ``_send_text_write``; CE has already cut
  its glyph points, so the sender must not apply its progressive cut again
  (the visible pen lag at the start of every Write).
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pytest

import real_time_manim  # noqa: F401  (claims `manim` for the bundled copy)
from manim import Table, Text, Write
from real_time_manim.render.hooks import install_hooks
from real_time_manim.render.util import point_path_bounds
from real_time_manim.vulkan_bind import MLWindow


class _RecordingDLL:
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


def _table():
    return Table(
        [["a", "b"], ["c", "d"]],
        include_outer_lines=True,
        element_to_mobject=Text,
        element_to_mobject_config={"font_size": 40},
    ).scale(0.6)


def _write_at(mob, alpha, run_time=1.0):
    anim = Write(mob, run_time=run_time)
    anim.begin()
    install_hooks(anim)
    anim.interpolate(alpha)
    return anim


def test_table_write_tags_family_leaves_but_keeps_root_driver():
    table = _table()
    _write_at(table, 0.375)
    assert not table.__dict__.get("_vulkan_points_partial", False)
    assert float(table._vulkan_progress) == pytest.approx(0.375)

    members = list(table.family_members_with_points())
    lines = [m for m in members if type(m).__name__ == "Line"]
    glyphs = [m for m in members if type(m).__name__ == "VMobjectFromSVGPath"]
    assert lines and glyphs
    for member in lines + glyphs:
        assert member.__dict__.get("_vulkan_points_partial") is True, (
            "%s was cut by manim but not tagged partial" % type(member).__name__)

    # Even if the container split stamps a progress on the Line, its path is
    # the whole geometry manim already cut.
    lines[0]._vulkan_progress = 0.1
    assert point_path_bounds(lines[0]) == (0.0, 1.0)


def test_nested_text_keeps_fractional_stroke_while_fill_ramps():
    table = _table()
    _write_at(table, 0.375)
    # cell 'b': sub_alpha .85 -> fill .7 and the CE outline thinned to .6
    glyph = table.get_entries()[1].submobjects[0]
    assert glyph.get_fill_opacity() == pytest.approx(0.7, abs=1e-6)
    assert glyph.get_stroke_width() == pytest.approx(0.6, abs=1e-6)
    assert glyph.__dict__.get("_write_active") is True

    win = MLWindow.__new__(MLWindow)
    win.win_w, win.win_h = 1920, 1080
    win.dll = _RecordingDLL()
    win._send_vmobject(glyph, 1.0, 1920, 1080, is_text=True)
    calls = win.dll.calls
    strokes = [a for n, a in calls if n in ("AddLineStripF", "AddLineStrip")]
    fills = [a for n, a in calls if n == "AddBezierPath" and a[12] == 1]
    assert strokes, "nested Text glyph lost its outline while filling"
    assert fills, "nested Text glyph lost its fill"
    exact = [a for n, a in calls if n == "AddLineStripF"]
    assert exact and all(float(a[3]) == pytest.approx(0.81, abs=1e-3)
                         for a in exact), (
        "the thinning outline must use the exact fractional width, not a "
        "rounded-up 1-2 px stroke: %r" % [a[3] for a in exact])


def test_standalone_text_outline_is_not_cut_twice():
    text = Text("ab", font_size=70)
    _write_at(text, 0.175, run_time=2.0)
    assert text.__dict__.get("_letter_alphas_precut") is True
    assert text.submobjects[0].__dict__.get("_vulkan_points_partial") is True

    win = MLWindow.__new__(MLWindow)
    win.win_w, win.win_h = 1920, 1080
    win.dll = _RecordingDLL()
    win._send_text_write(text, text._letter_alphas, 1920, 1080, 1.0)
    strokes = [a for n, a in win.dll.calls
               if n == "AddBezierPath" and a[11] == 1]
    assert strokes
    for a in strokes:
        assert float(a[10]) == pytest.approx(1.0), (
            "manim already cut the glyph path; sender cut it again "
            "(progress=%r)" % (a[10],))
        # 2 manim stroke units at 1080p = 2.7 px; native adds 1 px.
        assert float(a[5]) == pytest.approx(1.7, abs=1e-6)


def test_rtm_own_write_keeps_progressive_cut():
    from real_time_manim.animations.write import Write as RtmWrite
    text = Text("ab", font_size=70)
    _write_at(text, 0.175, run_time=2.0)
    assert text.__dict__.get("_letter_alphas_precut") is True
    rtm = RtmWrite(text, run_time=2.0)
    rtm.begin(0.0)
    rtm._apply_two_phase(0.175)
    assert "_letter_alphas_precut" not in text.__dict__
