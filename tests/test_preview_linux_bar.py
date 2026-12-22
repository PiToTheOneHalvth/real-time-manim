# -*- coding: utf-8 -*-
"""Linux preview bar: geometry and frame mapping, without a display.

`LinuxBar` is a pyglet window, so it cannot be opened in the test suite.  What
decides where the widgets are, which frame a click selects and whether the bar
is selected at all is pure and pinned here.
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.preview import (  # noqa: E402
    LinuxBar,
    _bar_class,
    linux_bar_buttons,
    linux_bar_field_box,
    linux_bar_frame_at,
    linux_bar_metrics,
)


@pytest.mark.skipif(not sys.platform.startswith("linux"),
                    reason="the Linux bar is Linux-only")
def test_linux_selects_the_linux_bar():
    assert _bar_class() is LinuxBar


def test_track_and_buttons_stay_inside_the_window():
    for width, height in ((320, 48), (700, 62), (1200, 108), (2400, 140)):
        m = linux_bar_metrics(width, height)
        assert m["pad"] <= m["track_x0"] < m["track_x1"] <= m["w"]
        assert m["track_y"] >= 0
        assert m["track_y"] + m["track_h"] <= m["h"]
        assert m["track_h"] >= 6
        buttons = linux_bar_buttons(width, height)
        for name in ("save", "quit"):
            left, top, right, bottom = buttons[name]
            assert 0 <= left < right <= m["w"], (width, name, buttons[name])
            assert 0 <= top < bottom <= m["h"], (width, name, buttons[name])
        # Save sits left of Quit and they must not overlap.
        assert buttons["save"][2] <= buttons["quit"][0]
        # The track ends before the buttons start (they never cover the knob).
        assert m["track_x1"] <= buttons["save"][0]


def test_field_box_sits_between_logo_and_jump():
    box = linux_bar_field_box(1200, 108, logo_width=60)
    m = linux_bar_metrics(1200, 108, logo_width=60)
    buttons = linux_bar_buttons(1200, 108, 3)
    assert box[0] == m["track_x0"]
    assert box[2] < buttons["jump"][0]
    assert box[3] > box[1]


def test_input_mode_has_jump_save_and_quit():
    boxes = linux_bar_buttons(1200, 108, 3)
    assert set(boxes) == {"jump", "save", "quit"}
    for name in ("jump", "save", "quit"):
        left, top, right, bottom = boxes[name]
        assert 0 <= left < right <= 1200 and 0 <= top < bottom <= 108
    assert boxes["jump"][2] <= boxes["save"][0]
    assert boxes["save"][2] <= boxes["quit"][0]
    # The text field lives between the logo and the Jump button.
    m = linux_bar_metrics(1200, 108, logo_width=60)
    assert boxes["jump"][0] > m["track_x0"]


def test_logo_reserves_room_before_the_track():
    plain = linux_bar_metrics(1200, 108)
    with_logo = linux_bar_metrics(1200, 108, logo_width=80)
    gap = max(8, round(108 * 0.09))
    assert with_logo["track_x0"] == plain["track_x0"] + 80 + gap
    assert with_logo["track_x1"] >= with_logo["track_x0"] + 20
    assert linux_bar_frame_at(with_logo["track_x0"], 1200, 600,
                              logo_width=80) == 0


def test_a_taller_bar_gets_a_taller_track_and_bigger_text():
    small = linux_bar_metrics(1200, 62)
    large = linux_bar_metrics(1200, 140)
    assert large["track_h"] > small["track_h"]
    assert large["font"] > small["font"]


def test_click_maps_to_the_expected_frame():
    n = 600
    m = linux_bar_metrics(1200, 108)
    assert linux_bar_frame_at(m["track_x0"], 1200, n) == 0
    assert linux_bar_frame_at(m["track_x1"], 1200, n) == n - 1
    mid = (m["track_x0"] + m["track_x1"]) / 2
    assert abs(linux_bar_frame_at(mid, 1200, n) - (n - 1) / 2) <= 1


def test_clicks_outside_the_track_clamp_to_the_scene():
    assert linux_bar_frame_at(-5000, 1200, 600) == 0
    assert linux_bar_frame_at(99999, 1200, 600) == 599
    assert linux_bar_frame_at(600, 1200, 1) == 0


def test_bar_renderer_is_monochrome_with_logo_and_both_modes():
    from real_time_manim.preview import (
        PREVIEW_BAR_COLORS, _preview_logo_image, render_preview_bar,
    )
    logo = _preview_logo_image()
    assert logo is not None and logo.mode == "RGBA"
    for controls in ("slider", "input"):
        im = render_preview_bar(1200, 64, controls,
                                "Frame 300 / 569  ·  t = 5.000 s",
                                300, 570, edit_text="180" if controls == "input" else "",
                                field_focus=(controls == "input"), logo=logo)
        assert im.size == (1200, 64)
        px = im.convert("RGB").getdata()
        # Palette is strictly achromatic (black / white / grey only).
        assert all(r == g == b for r, g, b in px)
        # The white RTM mark is present before the scrubber/field.
        logo_box = im.crop((22, 12, 63, 52)).convert("L")
        assert logo_box.getextrema()[1] > 180


def test_bar_layout_has_logo_before_control_and_monochrome_tokens():
    from real_time_manim.preview import PREVIEW_BAR_COLORS, PREVIEW_BAR_HEIGHT
    assert PREVIEW_BAR_HEIGHT == 64
    for name, color in PREVIEW_BAR_COLORS.items():
        assert color[0] == color[1] == color[2], name
    m = linux_bar_metrics(1200, 64, logo_width=41)
    assert m["track_x0"] == 22 + 41 + 10


def test_bar_shows_where_save_png_writes():
    from real_time_manim.preview import (
        _preview_logo_image,
        preview_save_dir_label,
        preview_save_dir_path,
        render_preview_bar,
    )
    out = "/mnt/example/Desktop/FramePreview-saves"
    assert preview_save_dir_path(out) == out
    assert preview_save_dir_path("frames").endswith("/frames")
    assert preview_save_dir_label(out) == "SAVE → " + out
    logo = _preview_logo_image()
    for controls in ("slider", "input"):
        plain = render_preview_bar(
            1200, 64, controls, "Frame 326 / 443  ·  t = 5.433 s", 326, 444,
            edit_text="180" if controls == "input" else "", logo=logo)
        with_dir = render_preview_bar(
            1200, 64, controls, "Frame 326 / 443  ·  t = 5.433 s", 326, 444,
            edit_text="180" if controls == "input" else "", logo=logo,
            save_dir=out)
        assert with_dir.size == (1200, 64)
        # The save destination is drawn in the bottom-right area.
        box = (700, 38, 1190, 63)
        assert plain.crop(box).tobytes() != with_dir.crop(box).tobytes()
        # Still strictly achromatic and survives very narrow bars.
        px = with_dir.convert("RGB").getdata()
        assert all(r == g == b for r, g, b in px)
        narrow = render_preview_bar(
            360, 64, controls, "Frame 1 / 2  ·  t = 0.000 s", 1, 2,
            logo=logo, save_dir=out)
        assert narrow.size == (360, 64)
        # LinuxBar carries the raw dir to the shared renderer.
        bar = LinuxBar(lambda *_: None, lambda: None, lambda: None,
                       seek=lambda *_: None, controls=controls, n_frames=2,
                       save_dir=out)
        assert bar._save_dir == out
