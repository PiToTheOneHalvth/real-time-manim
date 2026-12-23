# -*- coding: utf-8 -*-
"""Interactive any-frame preview: a still window + a native input bar.

Nothing plays when it opens.  Type a frame, press Enter, and the window shows
that frame -- no pre-render, no replay: ``Timeline.render_at`` is O(1) in ``t``
(see the 2.0 time-addressable design notes), so a seek costs ~10 ms no matter
where it lands.

    python -m real_time_manim.preview my_scene:Hello           # module:Class
    python -m real_time_manim.preview my_scene:Hello --at 120
    python -m real_time_manim.preview my_scene:Hello --no-bar  # terminal input

A bare number (``1``) selects an entry from the development tree's demo
table; that table is not part of the installed package.

One-off cost
------------
Preparing the scene runs ``construct()`` **once**, with scheduling on: ``play``
records what each animation does instead of drawing it (``FrameServer``), which
is what makes every later seek O(1).  No frame is rendered ahead of time -- the
first picture you see is only drawn when the window appears.

Caveat: a seek replays **animation** state, not accumulated *updater* state, so
a scene whose mobjects are only driven by custom updaters / ``TracedPath`` is
exact when you step forward and approximate when you jump backwards.  Making
those time-replayable is P3 in the 2.0 time-addressable design notes.

Input bar
---------
On Windows and macOS the bar is native -- no GUI toolkit needed.  It comes in
two flavours (``controls=``):

``"slider"`` (default)
    a real progress bar you can drag (the scrubber) + *Save PNG* / *Quit*.
``"input"``
    a text field + *Jump* / *Save PNG* / *Quit*, for typing an exact frame.

The two modes share one hard-edged monochrome 64 px design: the RTM mark
before the square scrubber/field, a white primary action, square dark
secondary buttons, and one uppercase status row (`Frame x / y · t = ...`) that
also shows where SAVE PNG writes (`SAVE → <out_dir>`).  Accepted input:

    123 / 123f   frame 123            (frame numbers are the default unit)
    1.5 / 1.5s   time 1.5 s
    +1 / -10     step N frames from the current one
    s            save the current frame as PNG (into --out)
    p            play forward from here (any input stops it)
    ?            help
    q            quit

On Windows the bar is Win32 and lives in a bar window docked under the video.
On macOS it is Cocoa through the same bundled dylib: a separate native window
docked under the video as well, kept clear of an auto-hiding Dock.  On Linux it
is a resizable X11 window built from pyglet + Pillow (both already dependencies
of the package), so a tiling compositor can place it in the layout instead of
covering other windows.  If pyglet/Pillow cannot open a window (headless
session, missing GL/X11 libraries, ``--no-bar``), the same input is read from
the terminal.
"""
from __future__ import annotations

import argparse
import collections
import ctypes
import os
import queue
import re
import sys
import threading
import time

from real_time_manim.frames import FrameServer
from real_time_manim.window import win32
from real_time_manim.window.win32 import force_foreground

Command = collections.namedtuple("Command", "kind value")

HELP = (
    "123 (frame) | 1.5s (time) | +10 -1 (step) | s (save PNG) | "
    "p (play from here) | ? (help) | q (quit)"
)

# ---------------------------------------------------------------------------
# Shared preview-bar design tokens (FramePreview controls= input / slider)
# ---------------------------------------------------------------------------
# One dark, compact 64 px monochrome bar shared by the Linux, Windows and macOS
# backends.  Keep these RGB values byte-identical across the three renderers.
PREVIEW_BAR_HEIGHT = 64
PREVIEW_LOGO_HEIGHT = 26

PREVIEW_BAR_COLORS = {
    "bg": (0, 0, 0),             # #000000
    "field": (18, 18, 18),       # #121212
    "surface": (17, 17, 17),     # #111111
    "surface_hi": (28, 28, 28),  # #1C1C1C
    "track": (20, 20, 20),       # #141414
    "border": (58, 58, 58),      # #3A3A3A
    "border_soft": (42, 42, 42), # #2A2A2A
    "top_line": (58, 58, 58),    # #3A3A3A
    "text": (242, 242, 242),     # #F2F2F2
    "muted": (155, 155, 155),    # #9B9B9B
    "dim": (110, 110, 110),      # #6E6E6E
    "white": (255, 255, 255),    # #FFFFFF
    "ink": (5, 5, 5),            # #050505
}

PREVIEW_BAR_LABELS = {
    "jump": "JUMP",
    "save": "SAVE PNG",
    "quit": "QUIT",
    "placeholder": "FRAME / TIME / ±STEP  ·  ENTER TO JUMP",
    "slider_hint": "DRAG TO SCRUB  ·  ←/→ STEP  ·  SPACE PLAY  ·  S SAVE  ·  Q QUIT",
    "save_to": "SAVE → ",
}

_PREVIEW_LOGO_CACHE = {"loaded": False, "path": None, "image": None}
_PREVIEW_FONT_CACHE = {}


def preview_logo_path():
    """Path to the bundled transparent-white RTM mark used in the preview bar."""
    if _PREVIEW_LOGO_CACHE["loaded"]:
        return _PREVIEW_LOGO_CACHE["path"]
    here = os.path.dirname(os.path.abspath(__file__))
    path = None
    for candidate in (
            os.path.join(here, "assets", "rtm-logo-mark.png"),
            os.path.join(os.path.dirname(here), "assets",
                         "rtm-logo-mark.png")):
        if os.path.exists(candidate):
            path = candidate
            break
    _PREVIEW_LOGO_CACHE["loaded"] = True
    _PREVIEW_LOGO_CACHE["path"] = path
    return path


def _preview_logo_image():
    """The transparent-white RTM mark as a tightly-cropped RGBA image."""
    if _PREVIEW_LOGO_CACHE["image"] is not None:
        return _PREVIEW_LOGO_CACHE["image"]
    path = preview_logo_path()
    if not path:
        return None
    try:
        from PIL import Image
        src = Image.open(path).convert("RGBA")
        # The supplied transparent-white icon has ±1 channel rounding in its
        # antialiased edge pixels; normalise it to neutral white so the whole
        # bar stays strictly achromatic.
        alpha = src.getchannel("A")
        im = Image.new("RGBA", src.size, (255, 255, 255, 255))
        im.putalpha(alpha)
        bbox = im.getchannel("A").getbbox()
        if bbox:
            im = im.crop(bbox)
        _PREVIEW_LOGO_CACHE["image"] = im
    except Exception:
        _PREVIEW_LOGO_CACHE["image"] = None
    return _PREVIEW_LOGO_CACHE["image"]


def preview_logo_height(height):
    """Drawn RTM mark height in pixels for a bar/control-row height."""
    return max(11, int(round(PREVIEW_LOGO_HEIGHT * (float(height) / 64.0))))


def preview_logo_width(height, logo=None):
    """Drawn RTM mark width in pixels, preserving its aspect ratio."""
    logo = logo if logo is not None else _preview_logo_image()
    if logo is None:
        return 0
    lh = preview_logo_height(height)
    return max(1, int(round(lh * float(logo.width) / float(logo.height))))


def _preview_font(size, bold=False):
    key = (max(1, int(round(size))), bool(bold))
    cached = _PREVIEW_FONT_CACHE.get(key)
    if cached is not None:
        return cached
    from PIL import ImageFont
    path = _find_system_font(bold)
    try:
        if path:
            font = ImageFont.truetype(path, key[0])
        else:
            font = ImageFont.load_default(size=key[0])
    except Exception:
        try:
            font = ImageFont.load_default(size=key[0])
        except Exception:          # Pillow < 10.1 has no size kwarg
            font = ImageFont.load_default()
    _PREVIEW_FONT_CACHE[key] = font
    return font


# ---------------------------------------------------------------------------
# input parsing + layout (pure -- unit tested)
# ---------------------------------------------------------------------------

def clamp_frame(frame, n_frames):
    """``n_frames`` counts renderable frames, so the range is 0 .. n-1."""
    return max(0, min(max(1, int(n_frames)) - 1, int(frame)))


def time_of_frame(frame, fps):
    return float(frame) / float(fps)


def frame_of_time(t, fps):
    return int(round(float(t) * float(fps)))


def _round_half_up(value):
    """Round half away from zero -- ``round()`` is banker's (0.5 -> 0)."""
    value = float(value)
    return int(value + 0.5) if value >= 0 else -int(-value + 0.5)


def parse_spec(text, fps, current_frame, n_frames):
    """Turn one line of input into a :class:`Command`.

    A bare integer is a **frame** (the default unit here); a bare float is a
    **time in seconds**; ``f``/``s`` suffixes force either.  Seeks are clamped
    to the scene, so ``+99`` on the last frame is harmless.
    """
    raw = (text or "").strip()
    if not raw:
        return Command("noop", None)
    low = raw.lower()
    if low in ("q", "quit", "exit"):
        return Command("quit", None)
    if low in ("s", "save"):
        return Command("save", None)
    if low in ("p", "play"):
        return Command("play", None)
    if low in ("?", "h", "help"):
        return Command("help", None)

    if raw[0] in "+-" and len(raw) > 1:
        try:
            step = float(raw)          # keeps the sign: "+1" == +1, "-10" == -10
        except ValueError:
            return Command("error", "expected a step like +1 or -10: %r" % raw)
        return Command("seek", clamp_frame(current_frame + _round_half_up(step),
                                           n_frames))

    unit = raw[-1].lower()
    core = raw[:-1] if unit in ("f", "s") else raw
    try:
        value = float(core)
    except ValueError:
        return Command("error", "cannot read %r -- try 120, 2.5s, +1, s, q"
                       % raw)

    if unit == "f":
        frame = _round_half_up(value)
    elif unit == "s":
        frame = frame_of_time(value, fps)
    elif core.lstrip("+-").isdigit():
        frame = int(value)                  # bare integer -> frame number
    else:
        frame = frame_of_time(value, fps)   # bare float -> seconds
    return Command("seek", clamp_frame(frame, n_frames))


def bar_geometry(win_rect, bar_height, gap=4):
    """``(x, y, w, h)`` for a bar docked under ``win_rect`` (l, t, r, b)."""
    left, _top, right, bottom = win_rect
    return (int(left), int(bottom) + int(gap),
            max(360, int(right) - int(left)), int(bar_height))


# ---------------------------------------------------------------------------
# Linux bar geometry (pure, so it is testable without a display)
# ---------------------------------------------------------------------------

def preview_bar_metrics(width, height, logo_width=0):
    """Widget rectangles for a ``width`` x ``height`` preview control bar.

    The bar is a resizable strip (default 1200x64): top row for the circular
    RTM mark + interactive control (scrubber or input field) + buttons, bottom
    row for the status caption and keyboard hint.  Every coordinate is derived
    from the bar size so the Linux window, Windows DPI-scaled client and the
    macOS point layout share the same proportions.
    """
    w = max(260, int(width))
    h = max(48, int(height))
    s = h / 64.0
    pad = max(14, min(int(round(22 * s)), int(round(w * 0.018))))
    btn_gap = max(8, int(round(8 * s)))
    btn_w = max(56, min(int(round(77 * s)), int(round(w * 0.064))))
    save_w = max(84, min(int(round(103 * s)), int(round(w * 0.086))))
    btn_h = max(24, min(h - 24, int(round(h * 0.50))))
    ctrl_y = max(3, (h - btn_h - max(9, int(round(12 * s)))) // 2)
    track_x0 = pad
    if logo_width:
        logo_gap = max(10, int(round(h * 0.09)))
        track_x0 += int(logo_width) + logo_gap
    # Right edge of the scrubber: before Save PNG + Quit, with one gap on each
    # side of the control column.
    track_x1 = max(track_x0 + 20, w - pad - btn_w - save_w - 2 * btn_gap)
    font = max(10, int(round(h * 0.1875)))
    small = max(8, int(round(h * 0.140625)))
    status_font = max(9, int(round(h * 0.171875)))
    track_h = max(6, int(round(h * 0.125)))
    track_y = max(0, min(h - track_h, ctrl_y + (btn_h - track_h) // 2))
    label_y = max(0, min(h - status_font - 2,
                         ctrl_y + btn_h + max(2, int(round(2 * s)))))
    return {
        "w": w, "h": h, "pad": pad, "gap": btn_gap,
        "btn_w": btn_w, "save_w": save_w,
        "btn_h": btn_h, "btn_y": ctrl_y, "ctrl_h": btn_h, "ctrl_y": ctrl_y,
        "track_x0": track_x0, "track_x1": track_x1,
        "track_y": track_y, "track_h": track_h,
        "label_y": label_y, "small": small, "font": font,
        "status_font": status_font,
    }


def preview_bar_buttons(width, height, count=3):
    """Button rectangles in window pixels.

    ``count=2`` is slider mode (Save PNG, Quit); ``count=3`` is input mode
    (Jump, Save PNG, Quit).  Quit is always flush right; Save PNG is wider so
    its label never ellipsizes.
    """
    m = preview_bar_metrics(width, height)
    names = ("jump", "save", "quit") if int(count) == 3 else ("save", "quit")
    widths = {"jump": m["btn_w"], "save": m["save_w"], "quit": m["btn_w"]}
    boxes = {}
    right = m["w"] - m["pad"]
    top, bottom = m["ctrl_y"], m["ctrl_y"] + m["ctrl_h"]
    for name in reversed(names):
        w = widths[name]
        boxes[name] = (right - w, top, right, bottom)
        right -= w + m["gap"]
    return boxes


def preview_bar_field_box(width, height, logo_width=0):
    """The input-mode text field: between the logo/left edge and Jump."""
    m = preview_bar_metrics(width, height, logo_width=logo_width)
    buttons = preview_bar_buttons(width, height, 3)
    right = max(m["track_x0"] + 40, buttons["jump"][0] - m["gap"])
    return (m["track_x0"], m["ctrl_y"], right, m["ctrl_y"] + m["ctrl_h"])


def preview_bar_frame_at(x, width, n_frames, logo_width=0, height=108):
    """Frame selected by a pointer at ``x`` on the scrubber of ``width``."""
    m = preview_bar_metrics(width, height, logo_width=logo_width)
    span = max(1, m["track_x1"] - m["track_x0"])
    frac = (float(x) - m["track_x0"]) / span
    return clamp_frame(_round_half_up(frac * (max(1, int(n_frames)) - 1)),
                       n_frames)


# Historical Linux names used by tests and LinuxBar.
linux_bar_metrics = preview_bar_metrics
linux_bar_buttons = preview_bar_buttons
linux_bar_field_box = preview_bar_field_box
linux_bar_frame_at = preview_bar_frame_at


def _fit_bar_text(draw, text, font, max_width):
    if max_width <= 0 or not text:
        return ""
    if draw.textlength(text, font=font) <= max_width:
        return text
    ell = "…"
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if draw.textlength(text[:mid] + ell, font=font) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return (text[:lo].rstrip() + ell) if lo else ell


def _tracked_width(draw, text, font, spacing=0.0):
    if not text:
        return 0.0
    total = sum(draw.textlength(ch, font=font) for ch in text)
    return total + float(spacing) * max(0, len(text) - 1)


def _fit_tracked(draw, text, font, max_width, spacing=0.0):
    if max_width <= 0 or not text:
        return ""
    if _tracked_width(draw, text, font, spacing) <= max_width:
        return text
    ell = "…"
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        trial = text[:mid].rstrip() + ell
        if _tracked_width(draw, trial, font, spacing) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return (text[:lo].rstrip() + ell) if lo else ell


def preview_save_dir_path(save_dir):
    """Display path for the ``Save PNG`` destination (absolute, ``~`` home)."""
    if not save_dir:
        return ""
    raw = os.path.expanduser(str(save_dir))
    path = os.path.abspath(raw)
    home = os.path.expanduser("~")
    if home and home not in ("/", "\\"):
        try:
            rel = os.path.relpath(path, home)
        except ValueError:                  # different Windows drive
            rel = None
        if rel == ".":
            path = "~"
        elif rel and rel != ".." and not rel.startswith(".." + os.sep):
            path = "~/" + rel.replace(os.sep, "/")
    return path.replace(os.sep, "/") if os.sep == "\\" else path


def preview_save_dir_label(save_dir):
    """Full ``SAVE → <path>`` text shown in the preview bar."""
    path = preview_save_dir_path(save_dir)
    if not path:
        return ""
    return PREVIEW_BAR_LABELS["save_to"] + path


def _fit_path_tail(draw, path, font, max_width, spacing=0.0):
    """Fit a path to ``max_width`` by keeping its meaningful tail."""
    if max_width <= 0 or not path:
        return ""
    if _tracked_width(draw, path, font, spacing) <= max_width:
        return path
    ell = "…"
    lo, hi = 0, len(path)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        trial = ell + path[len(path) - mid:]
        if _tracked_width(draw, trial, font, spacing) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    if lo <= 0:
        return ell
    suffix = path[len(path) - lo:]
    # Prefer a clean directory boundary when truncating the head.
    for sep in ("/", "\\"):
        cut = suffix.find(sep)
        if 0 <= cut < len(suffix) - 1:
            suffix = suffix[cut:]
            break
    return ell + suffix


def _draw_tracked(draw, x, y, text, font, fill, spacing=0.0,
                  align="left"):
    if not text:
        return 0.0
    total = _tracked_width(draw, text, font, spacing)
    if align == "center":
        x -= total / 2.0
    elif align == "right":
        x -= total
    start = x
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill, anchor="lm")
        x += draw.textlength(ch, font=font) + spacing
    return start + total


def _caption_parts(caption):
    """Split a ``Frame x / y · t = ...`` caption into (prefix, time)."""
    text = str(caption or "")
    low = text.lower()
    pos = low.rfind("t =")
    if pos < 0:
        pos = low.rfind("t=")
    if pos < 0:
        return text, ""
    prefix = text[:pos].rstrip(" ·|")
    return prefix, text[pos:]


def render_preview_bar(width, height, controls="slider", caption="", position=0,
                       n_frames=1, *, edit_text="", field_focus=False,
                       hover=None, logo=None, placeholder=True,
                       show_edit_text=True, save_dir=""):
    """Render one preview-bar strip to a Pillow RGB image.

    Shared by the Linux backend and the Win32 backend (DIB upload) so both
    show the exact same monochrome 64 px design; the Cocoa backend mirrors the
    same palette and geometry in native AppKit code.
    """
    from PIL import Image, ImageDraw
    c = PREVIEW_BAR_COLORS
    w, h = max(260, int(width)), max(48, int(height))
    s = h / 64.0
    input_mode = normalize_controls(controls) == "input"
    logo_h = preview_logo_height(h) if logo is not None else 0
    logo_w = preview_logo_width(h, logo) if logo is not None else 0
    m = preview_bar_metrics(w, h, logo_width=logo_w)
    pad = m["pad"]
    im = Image.new("RGB", (w, h), c["bg"])
    d = ImageDraw.Draw(im)
    # 1 px outer frame + lighter top edge, matching the HTML design.
    d.rectangle([0, 0, w - 1, h - 1], outline=c["border_soft"])
    d.line([(1, 0), (w - 2, 0)], fill=c["top_line"], width=1)

    body_font = _preview_font(m["font"], bold=True)
    small_font = _preview_font(m["small"], bold=True)
    status_font = _preview_font(m["status_font"], bold=True)
    btn_font = _preview_font(max(9, int(round(11 * s))), bold=True)
    tag_font = _preview_font(max(9, int(round(10 * s))), bold=True)

    # Circular RTM mark at the left of the top row, before the scrubber/field.
    if logo is not None:
        lx = pad
        ly = m["ctrl_y"] + (m["ctrl_h"] - logo_h) // 2
        mark = logo.resize((logo_w, logo_h), Image.LANCZOS)
        im.paste(mark, (lx, ly), mark)

    buttons = preview_bar_buttons(w, h, 3 if input_mode else 2)
    edge = max(1, int(round(1 * s)))

    # ---- top row: square scrubber or input field + square buttons ----
    if not input_mode:
        x0, x1 = m["track_x0"], m["track_x1"]
        y, th = m["track_y"], m["track_h"]
        d.rectangle([x0, y, x1, y + th], fill=c["track"],
                    outline=c["border"], width=edge)
        last = max(1, int(n_frames) - 1)
        frac = min(1.0, max(0.0, float(position) / float(last)))
        fill_w = int(round(frac * (x1 - x0)))
        if fill_w > 1:
            d.rectangle([x0, y, x0 + fill_w, y + th], fill=c["text"])
        cx = x0 + frac * (x1 - x0)
        cy = y + th / 2.0
        tw = max(6, int(round(10 * s)))
        thh = max(10, int(round(20 * s)))
        outer = max(2, int(round(3 * s)))
        inner = max(1, int(round(2 * s)))
        d.rectangle([cx - tw / 2 - outer, cy - thh / 2 - outer,
                     cx + tw / 2 + outer, cy + thh / 2 + outer],
                    fill=(106, 106, 106))
        d.rectangle([cx - tw / 2 - inner, cy - thh / 2 - inner,
                     cx + tw / 2 + inner, cy + thh / 2 + inner],
                    fill=c["bg"])
        d.rectangle([cx - tw / 2, cy - thh / 2,
                     cx + tw / 2, cy + thh / 2], fill=c["white"])
    else:
        box = preview_bar_field_box(w, h, logo_width=logo_w)
        focused = bool(field_focus)
        d.rectangle(box, fill=c["field"],
                    outline=c["text"] if focused else c["border"],
                    width=max(1, int(round(2 * s))) if focused else edge)
        tx = box[0] + int(round(12 * s))
        ty = (box[1] + box[3]) / 2.0
        max_w = max(20, (box[2] - box[0]) - int(round(24 * s)))
        if show_edit_text:
            if edit_text:
                shown = _fit_bar_text(d, str(edit_text), body_font, max_w - 8)
                _draw_tracked(d, tx, ty, shown, body_font, c["text"],
                              spacing=max(0.3, 0.5 * s))
                if focused:
                    cxp = tx + _tracked_width(d, shown, body_font,
                                              max(0.3, 0.5 * s)) + 2 * s
                    half = m["font"] * 0.62
                    d.rectangle([cxp, ty - half, cxp + max(1, round(2 * s)),
                                 ty + half], fill=c["white"])
            elif placeholder:
                ph_sp = max(0.3, 0.6 * s)
                ph = _fit_tracked(d, PREVIEW_BAR_LABELS["placeholder"],
                                  body_font, max_w - 4 * s, ph_sp)
                _draw_tracked(d, tx, ty, ph, body_font, c["dim"],
                              spacing=ph_sp)
                if focused:
                    half = m["font"] * 0.62
                    d.rectangle([tx - max(1, round(2 * s)), ty - half,
                                 tx, ty + half], fill=c["white"])

    if input_mode:
        labels = ((PREVIEW_BAR_LABELS["jump"], buttons["jump"], "jump", True),
                  (PREVIEW_BAR_LABELS["save"], buttons["save"], "save", False),
                  (PREVIEW_BAR_LABELS["quit"], buttons["quit"], "quit", False))
    else:
        labels = ((PREVIEW_BAR_LABELS["save"], buttons["save"], "save", True),
                  (PREVIEW_BAR_LABELS["quit"], buttons["quit"], "quit", False))
    btn_sp = max(0.5, 0.85 * s)
    for label, box, key, primary in labels:
        hovered = (hover == key)
        if primary:
            fill = (216, 216, 216) if hovered else c["white"]
            ink = c["ink"]
            outline = fill
        else:
            fill = c["surface_hi"] if hovered else c["surface"]
            ink = c["text"] if (key != "quit" or hovered) else c["muted"]
            outline = c["text"] if hovered else c["border"]
        d.rectangle(box, fill=fill, outline=outline, width=edge)
        _draw_tracked(d, (box[0] + box[2]) / 2.0,
                      (box[1] + box[3]) / 2.0 - 0.5,
                      label.upper(), btn_font, ink, spacing=btn_sp,
                      align="center")

    # ---- bottom row: uppercase caption + keyboard hint + save destination ----
    status_y = m["label_y"] + m["status_font"] * 0.55
    prefix, time_txt = _caption_parts(caption or "Frame 0 / 0  ·  t = 0.000 s")
    prefix = prefix.upper()
    time_txt = time_txt.upper()
    cap_sp = max(0.4, 0.7 * s)
    sep = "  ·  " if time_txt else ""
    gap_bottom = int(round(14 * s))
    avail = w - pad - pad
    hint_txt = ""
    hint_sp = max(0.4, 0.65 * s)
    dir_sp = max(0.4, 0.65 * s)
    dir_prefix = PREVIEW_BAR_LABELS["save_to"]
    dir_path_full = preview_save_dir_path(save_dir)
    dir_path = ""
    dir_w = 0
    if dir_path_full:
        max_dir_w = max(70 * s, w * 0.36)
        prefix_w = _tracked_width(d, dir_prefix, small_font, dir_sp)
        dir_path = _fit_path_tail(d, dir_path_full, small_font,
                                  max(20.0, max_dir_w - prefix_w), dir_sp)
        dir_w = prefix_w + _tracked_width(d, dir_path, small_font, dir_sp)
        avail -= dir_w + gap_bottom
    if not input_mode and w >= int(round(760 * s)) - 20:
        min_caption = max(180.0, 280.0 * s)
        room_for_hint = avail - min_caption - gap_bottom
        hint_max = min(max(120 * s, w * 0.42), room_for_hint)
        if hint_max >= 80 * s:
            hint = _fit_tracked(d, PREVIEW_BAR_LABELS["slider_hint"],
                                small_font, hint_max, hint_sp)
            hint_w = _tracked_width(d, hint, small_font, hint_sp)
            if hint_w >= 40 * s:
                hint_txt = hint
                avail -= hint_w + gap_bottom
    if prefix:
        prefix_fit = _fit_tracked(d, prefix, status_font, max(20, avail),
                                  cap_sp)
        _draw_tracked(d, pad, status_y, prefix_fit, status_font, c["text"],
                      spacing=cap_sp)
        cx = pad + _tracked_width(d, prefix_fit, status_font, cap_sp)
    else:
        cx = pad
    if time_txt and avail - (cx - pad) > 30:
        _draw_tracked(d, cx, status_y, sep, status_font, c["dim"],
                      spacing=cap_sp)
        cx += _tracked_width(d, sep, status_font, cap_sp)
        time_fit = _fit_tracked(d, time_txt, status_font,
                                max(10, avail - (cx - pad)), cap_sp)
        _draw_tracked(d, cx, status_y, time_fit, status_font, c["muted"],
                      spacing=cap_sp)
    if hint_txt:
        _draw_tracked(d, w - pad - dir_w - (gap_bottom if dir_w else 0),
                      status_y, hint_txt, small_font, c["dim"],
                      spacing=hint_sp, align="right")
    if dir_path:
        dir_x = w - pad - dir_w
        end_x = _draw_tracked(d, dir_x, status_y, dir_prefix, small_font,
                              c["dim"], spacing=dir_sp)
        _draw_tracked(d, end_x, status_y, dir_path, small_font, c["muted"],
                      spacing=dir_sp)
    return im


CONTROL_ALIASES = {
    "input": "input", "box": "input", "text": "input", "edit": "input",
    "slider": "slider", "bar": "slider", "progress": "slider",
    "progressbar": "slider", "scrub": "slider",
}


def normalize_controls(value):
    """Map whatever the caller called it to ``"input"`` or ``"slider"``.

    ``"slider"`` is the default: a draggable scrubber (a progress bar you can
    drag).  ``"input"`` is the text field for typing an exact frame.
    """
    key = str(value or "slider").strip().lower().replace("_", "").replace("-", "")
    if key not in CONTROL_ALIASES:
        raise ValueError("controls must be 'input' or 'slider', got %r"
                         % (value,))
    return CONTROL_ALIASES[key]


def parse_position(value):
    """``"X,Y"`` -> ``(x, y)``; ``None``/``""`` -> ``None``.

    Used to place the video window, so several previews do not land on top of
    each other (the native window is created with ``CW_USEDEFAULT``, which
    Windows does not cascade for a WS_OVERLAPPEDWINDOW created per process).

    Lenient about the spelling on purpose: shells love to rewrite
    ``100,80`` -- PowerShell hands over ``(100, 80)`` -- so the two numbers are
    just regex-extracted from whatever form arrived.
    """
    if value is None:
        return None
    if isinstance(value, (tuple, list)):
        if len(value) != 2:
            raise ValueError("position must be two numbers, got %r" % (value,))
        return (int(value[0]), int(value[1]))
    text = str(value).strip()
    if not text:
        return None
    nums = re.findall(r"-?\d+(?:\.\d+)?", text)
    if len(nums) != 2:
        raise ValueError("position must look like '100,200', got %r" % (value,))
    return (int(float(nums[0])), int(float(nums[1])))


# ---------------------------------------------------------------------------
# terminal input (fallback: no GUI toolkit needed)
# ---------------------------------------------------------------------------

class TerminalInput:
    """Reads lines from stdin on a thread and hands them to ``on_line``."""

    def __init__(self, on_line, prompt="frame> "):
        self._on_line = on_line
        self._prompt = prompt
        self._alive = True
        self._thread = threading.Thread(target=self._run, name="rtm-preview-stdin",
                                        daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._alive = False

    def _run(self):
        while self._alive:
            try:
                line = input(self._prompt)
            except EOFError:
                # A detached launch has no interactable stdin.  Do NOT send
                # "q": the preview window is still usable, and quitting here
                # killed it before the first frame.  Ctrl-C still quits;
                # normal users close the window.
                self._alive = False
                return
            except KeyboardInterrupt:
                self._on_line("q")
                return
            if not self._alive:
                return
            self._on_line(line)


def stdin_is_tty():
    """True when a terminal can service ``TerminalInput``.

    Detached launches (double-click, ``Start-Process``, a parent with no
    console) have a stdin that is not a TTY; ``input()`` then raises EOF
    immediately, which used to send "q" and kill the preview before the window
    could be used.  In that case the window stays open on its own.
    """
    stream = getattr(sys, "stdin", None)
    try:
        return bool(stream is not None and stream.isatty())
    except Exception:
        return False


# ---------------------------------------------------------------------------
# the native input bar (Win32, ctypes -- no extra dependency)
# ---------------------------------------------------------------------------

if sys.platform == "win32":  # pragma: no cover - platform dependent
    import ctypes
    import ctypes.wintypes as wt

    _LRESULT = ctypes.c_ssize_t
    _WPARAM = ctypes.c_size_t
    _LPARAM = ctypes.c_ssize_t
    _WNDPROC = ctypes.WINFUNCTYPE(_LRESULT, wt.HWND, ctypes.c_uint,
                                  _WPARAM, _LPARAM)

    class _WNDCLASSEXW(ctypes.Structure):
        _fields_ = [
            ("cbSize", ctypes.c_uint), ("style", ctypes.c_uint),
            ("lpfnWndProc", _WNDPROC), ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HINSTANCE),
            ("hIcon", wt.HICON), ("hCursor", wt.HANDLE),
            ("hbrBackground", wt.HBRUSH), ("lpszMenuName", wt.LPCWSTR),
            ("lpszClassName", wt.LPCWSTR), ("hIconSm", wt.HICON),
        ]

    class _MSG(ctypes.Structure):
        _fields_ = [
            ("hwnd", wt.HWND), ("message", ctypes.c_uint),
            ("wParam", _WPARAM), ("lParam", _LPARAM),
            ("time", ctypes.c_uint), ("pt", wt.POINT),
        ]

    # A private user32 handle.  ``render_wait`` installs prototypes on the
    # shared ``win32.user32`` for its own private structure classes, and ctypes
    # then rejects this module's ``byref(WNDCLASSEXW)`` ("expected
    # LP__WNDCLASSEXW instance instead of pointer to _WNDCLASSEXW") whenever a
    # visible window compiled a formula first.  Separate DLL objects keep each
    # module's argtypes to itself.
    _u = ctypes.WinDLL("user32", use_last_error=True)
    _k = win32.kernel32
    _g = win32.gdi32
    for _fn, _res, _args in (
            ("CreateWindowExW", wt.HWND,
             [ctypes.c_uint, wt.LPCWSTR, wt.LPCWSTR, ctypes.c_uint,
              ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
              wt.HWND, wt.HMENU, wt.HINSTANCE, ctypes.c_void_p]),
            ("DefWindowProcW", _LRESULT,
             [wt.HWND, ctypes.c_uint, _WPARAM, _LPARAM]),
            ("DestroyWindow", wt.BOOL, [wt.HWND]),
            ("MoveWindow", wt.BOOL,
             [wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
              wt.BOOL]),
            ("SetWindowTextW", wt.BOOL, [wt.HWND, wt.LPCWSTR]),
            ("GetWindowTextW", ctypes.c_int,
             [wt.HWND, wt.LPWSTR, ctypes.c_int]),
            ("SendMessageW", _LRESULT,
             [wt.HWND, ctypes.c_uint, _WPARAM, _LPARAM]),
            ("PostMessageW", wt.BOOL,
             [wt.HWND, ctypes.c_uint, _WPARAM, _LPARAM]),
            ("SetFocus", wt.HWND, [wt.HWND]),
            ("SetForegroundWindow", wt.BOOL, [wt.HWND]),
            ("ShowWindow", wt.BOOL, [wt.HWND, ctypes.c_int]),
            ("UpdateWindow", wt.BOOL, [wt.HWND]),
            ("IsWindowVisible", wt.BOOL, [wt.HWND]),
            ("RegisterClassExW", wt.ATOM, [ctypes.POINTER(_WNDCLASSEXW)]),
            ("UnregisterClassW", wt.BOOL, [wt.LPCWSTR, wt.HINSTANCE]),
            ("LoadCursorW", wt.HANDLE, [wt.HINSTANCE, wt.LPCWSTR]),
            ("SetWindowLongPtrW", ctypes.c_void_p,
             [wt.HWND, ctypes.c_int, ctypes.c_void_p]),
            ("CallWindowProcW", _LRESULT,
             [ctypes.c_void_p, wt.HWND, ctypes.c_uint, _WPARAM, _LPARAM]),
            ("LoadImageW", wt.HANDLE,
             [wt.HINSTANCE, wt.LPCWSTR, ctypes.c_uint,
              ctypes.c_int, ctypes.c_int, ctypes.c_uint]),
            ("GetDpiForWindow", ctypes.c_uint, [wt.HWND]),
            ("AdjustWindowRectEx", wt.BOOL,
             [ctypes.POINTER(wt.RECT), ctypes.c_uint, wt.BOOL, ctypes.c_uint]),
            ("GetDpiForSystem", ctypes.c_uint, []),
            ("PeekMessageW", wt.BOOL,
             [ctypes.POINTER(_MSG), wt.HWND, ctypes.c_uint, ctypes.c_uint,
              ctypes.c_uint]),
            ("TranslateMessage", wt.BOOL, [ctypes.POINTER(_MSG)]),
            ("DispatchMessageW", _LRESULT, [ctypes.POINTER(_MSG)])):
        _f = getattr(_u, _fn, None)
        if _f is not None:
            _f.restype = _res
            _f.argtypes = _args

    _WS_POPUP, _WS_CAPTION, _WS_SYSMENU = 0x80000000, 0x00C00000, 0x00080000
    _WS_VISIBLE = 0x10000000
    _WS_CHILD, _WS_TABSTOP = 0x40000000, 0x00010000
    _ES_AUTOHSCROLL = 0x0080
    _BS_DEFPUSHBUTTON = 0x0001
    _SW_SHOW = 5
    _WM_CLOSE, _WM_DESTROY, _WM_COMMAND, _WM_SETFOCUS = 0x0010, 0x0002, 0x0111, 0x0007
    _WM_HSCROLL = 0x0114
    _WM_LBUTTONDOWN = 0x0201
    _GWLP_WNDPROC = -4
    _WM_SETFONT = 0x0030
    _DEFAULT_GUI_FONT = 17
    _LTGRAY_BRUSH = 1        # GetStockObject: WHITE 0, LTGRAY 1, GRAY 2, BLACK 4
    _IDC_ARROW = 32512
    _ICC_BAR_CLASSES = 0x0004
    _TBM_GETPOS, _TBM_SETPOS, _TBM_SETRANGE = 0x0400, 0x0405, 0x0406
    _TBM_SETTICFREQ = 0x0414
    _TRACKBAR_CLASS = "msctls_trackbar32"
    _TBS_AUTOTICKS, _TBS_TOOLTIPS = 0x0001, 0x0100
    _ID_EDIT, _ID_GO, _ID_SAVE, _ID_QUIT, _ID_SLIDER = 1001, 1002, 1003, 1004, 1005
    _PROC_REFS = []          # keep the WNDPROC alive for Windows
    _BARS = {}               # hwnd -> Win32Bar
    _CLASS_REGISTERED = False

    class _INITCOMMONCONTROLSEX(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("dwICC", wt.DWORD)]

    def _bar_wnd_proc(hwnd, msg, wparam, lparam):
        bar = _BARS.get(hwnd)
        if bar is not None:
            reply = bar._on_message(hwnd, msg, wparam, lparam)
            if reply is not None:
                return reply
        return _u.DefWindowProcW(hwnd, msg, wparam, lparam)

    _bar_wnd_proc_ptr = _WNDPROC(_bar_wnd_proc)
    _PROC_REFS.append(_bar_wnd_proc_ptr)


if sys.platform == "win32":  # pragma: no cover - Windows only
    _WM_PAINT = 0x000F
    _WM_SIZE = 0x0005
    _WM_ERASEBKGND = 0x0014
    _WM_KEYDOWN = 0x0100
    _WM_MOUSEMOVE = 0x0200
    _WM_LBUTTONDOWN = 0x0201
    _WM_LBUTTONUP = 0x0202
    _WM_CTLCOLOREDIT = 0x0133
    _EN_SETFOCUS = 0x0100
    _EN_KILLFOCUS = 0x0200
    _EM_SETCUEBANNER = 0x1501
    _VK_RETURN, _VK_ESCAPE = 0x0D, 0x1B
    _VK_LEFT, _VK_RIGHT, _VK_SPACE = 0x25, 0x27, 0x20

    class _BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wt.DWORD), ("biWidth", wt.LONG),
            ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
            ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
            ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
            ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
            ("biClrImportant", wt.DWORD),
        ]

    _gdi = ctypes.WinDLL("gdi32", use_last_error=True)
    for _fn, _res, _args in (
            ("GetDC", ctypes.c_void_p, [wt.HWND]),
            ("ReleaseDC", ctypes.c_int, [wt.HWND, ctypes.c_void_p]),
            ("InvalidateRect", wt.BOOL, [wt.HWND, ctypes.c_void_p, wt.BOOL]),
            ("ValidateRect", wt.BOOL, [wt.HWND, ctypes.c_void_p]),
            ("GetClientRect", wt.BOOL,
             [wt.HWND, ctypes.POINTER(wt.RECT)]),
            ("SetCapture", wt.HWND, [wt.HWND]),
            ("ReleaseCapture", wt.BOOL, [])):
        _f = getattr(_u, _fn, None)
        if _f is not None:
            _f.restype = _res
            _f.argtypes = _args
    for _fn, _res, _args in (
            ("CreateSolidBrush", ctypes.c_void_p, [wt.DWORD]),
            ("DeleteObject", wt.BOOL, [ctypes.c_void_p]),
            ("SetTextColor", wt.DWORD, [ctypes.c_void_p, wt.DWORD]),
            ("SetBkColor", wt.DWORD, [ctypes.c_void_p, wt.DWORD]),
            ("CreateFontW", ctypes.c_void_p,
             [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
              ctypes.c_int, wt.DWORD, wt.DWORD, wt.DWORD, wt.DWORD,
              wt.DWORD, wt.DWORD, wt.DWORD, wt.DWORD, wt.LPCWSTR])):
        _f = getattr(_gdi, _fn, None)
        if _f is not None:
            _f.restype = _res
            _f.argtypes = _args
    _stretch_dibits = getattr(_gdi, "StretchDIBits", None)
    if _stretch_dibits is not None:
        _stretch_dibits.restype = ctypes.c_int
        _stretch_dibits.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
        ]
    _DIB_RGB_COLORS, _SRCCOPY = 0, 0x00CC0020
    _BG_BRUSH = None


class Win32Bar:  # pragma: no cover - needs a Windows desktop
    """The docked monochrome preview bar under the video window.

    The whole 64 px strip (circular mark, scrubber/input field, buttons,
    caption and hint) is drawn by the same Pillow renderer as :class:`LinuxBar`
    and blitted with ``StretchDIBits``; an inline native EDIT control provides
    robust text input/IME in input mode.  Mouse, keyboard and docking all stay
    in this small window's own thread; the main thread only feeds strings and
    positions.
    """

    CLASS_NAME = "RTMPreviewBar"

    def __init__(self, submit, save, quit_, seek=None, controls="slider",
                 n_frames=1, title="RTM frame preview", save_dir=""):
        self._submit, self._save, self._quit = submit, save, quit_
        self._seek = seek
        self.controls = normalize_controls(controls)
        self._n_frames = max(1, int(n_frames))
        self._title = title
        self._save_dir = str(save_dir) if save_dir else ""
        self._hwnd = None
        self._edit = None
        self._edit_focus = False
        self._edit_old_proc = None
        self._edit_proc_obj = None
        self._edit_brush = None
        self._edit_font = None
        self._cue = None
        self._alive = True
        self._ready = threading.Event()
        self._caption = ""
        self._position = 0
        self._hover = None
        self._dragging = False
        self._client_w = 900
        self._client_h = PREVIEW_BAR_HEIGHT
        self._outer_h = 0
        self._video = None
        self._thread = None
        self._scale = 1.0

    # -- lifecycle ----------------------------------------------------------
    def start(self, video_hwnd, timeout=5.0):
        self._video = video_hwnd
        self._thread = threading.Thread(target=self._run, name="rtm-preview-bar",
                                        daemon=True)
        self._thread.start()
        self._ready.wait(timeout)
        return self._hwnd is not None

    def stop(self):
        if self._hwnd:
            _u.PostMessageW(self._hwnd, _WM_CLOSE, 0, 0)
        self._alive = False

    def set_caption(self, text):
        """Thread-safe: store the caption and repaint when idle."""
        self._caption = str(text)
        if self._hwnd:
            _u.InvalidateRect(self._hwnd, None, True)

    def set_position(self, frame):
        """Thread-safe: move the scrubber to ``frame`` (slider mode)."""
        self._position = int(frame)
        if self._hwnd:
            _u.InvalidateRect(self._hwnd, None, True)

    # -- worker thread ------------------------------------------------------
    def _run(self):
        try:
            self._create()
        finally:
            self._ready.set()
        if self._hwnd:
            self._loop()
        _BARS.pop(self._hwnd, None)

    def _create(self):
        global _CLASS_REGISTERED, _BG_BRUSH
        hinst = _k.GetModuleHandleW(None)
        if not _CLASS_REGISTERED:
            if _BG_BRUSH is None:
                _BG_BRUSH = _gdi.CreateSolidBrush(0x00000000)
            wc = _WNDCLASSEXW()
            wc.cbSize = ctypes.sizeof(_WNDCLASSEXW)
            wc.style = 0
            wc.lpfnWndProc = _bar_wnd_proc_ptr
            wc.hInstance = hinst
            wc.hCursor = _u.LoadCursorW(None, wt.LPCWSTR(_IDC_ARROW))
            wc.hbrBackground = _BG_BRUSH
            wc.lpszClassName = self.CLASS_NAME
            _icon = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "logo.ico")
            if getattr(_u, "LoadImageW", None) is not None and os.path.exists(_icon):
                _LR_LOADFROMFILE, _LR_DEFAULTSIZE = 0x10, 0x40
                _IMAGE_ICON = 1
                try:
                    wc.hIcon = _u.LoadImageW(
                        None, wt.LPCWSTR(_icon), _IMAGE_ICON, 0, 0,
                        _LR_LOADFROMFILE | _LR_DEFAULTSIZE)
                    wc.hIconSm = wc.hIcon
                except Exception:
                    pass
            _u.RegisterClassExW(ctypes.byref(wc))
            _CLASS_REGISTERED = True

        self._scale = self._dpi_scale()
        scale = self._scale
        style = _WS_POPUP | _WS_CAPTION | _WS_SYSMENU
        self._client_h = int(round(PREVIEW_BAR_HEIGHT * scale))
        rect = wt.RECT(0, 0, int(900 * scale), self._client_h)
        _u.AdjustWindowRectEx(ctypes.byref(rect), style, False, 0)
        outer_w = int(rect.right - rect.left)
        self._outer_h = int(rect.bottom - rect.top)
        self._hwnd = _u.CreateWindowExW(
            0, self.CLASS_NAME, self._title, style | _WS_VISIBLE,
            0, 0, outer_w, self._outer_h, None, None, hinst, None)
        if not self._hwnd:
            return
        _BARS[self._hwnd] = self

        if self.controls == "input":
            self._edit_brush = _gdi.CreateSolidBrush(0x00121212)
            self._edit = _u.CreateWindowExW(
                0, "EDIT", "", _WS_CHILD | _WS_VISIBLE | _WS_TABSTOP |
                _ES_AUTOHSCROLL, 0, 0, 100, 20, self._hwnd, _ID_EDIT,
                hinst, None)
            if self._edit:
                self._edit_proc_obj = _WNDPROC(self._edit_proc)
                self._edit_old_proc = _u.SetWindowLongPtrW(
                    self._edit, _GWLP_WNDPROC,
                    ctypes.cast(self._edit_proc_obj, ctypes.c_void_p))
                self._edit_font = _gdi.CreateFontW(
                    -max(10, int(round(12 * scale))), 0, 0, 0, 400, 0, 0, 0,
                    1, 0, 0, 5, 0, "Segoe UI")
                if self._edit_font:
                    _u.SendMessageW(self._edit, _WM_SETFONT,
                                    int(self._edit_font or 0), 1)
                self._cue = ctypes.create_unicode_buffer(
                    PREVIEW_BAR_LABELS["placeholder"])
                try:
                    _u.SendMessageW(self._edit, _EM_SETCUEBANNER, 0,
                                    ctypes.addressof(self._cue))
                except Exception:
                    pass

        self._layout_child()
        self._dock()
        _u.ShowWindow(self._hwnd, _SW_SHOW)
        _u.UpdateWindow(self._hwnd)
        force_foreground(self._hwnd)
        if self._edit:
            _u.SetFocus(self._edit)
        else:
            _u.SetFocus(self._hwnd)

    def _dpi_scale(self):
        dpi = 96
        for probe in (lambda: _u.GetDpiForWindow(self._hwnd),
                      lambda: _u.GetDpiForSystem()):
            try:
                value = int(probe())
            except Exception:
                continue
            if value:
                dpi = value
                break
        return max(1.0, dpi / 96.0)

    def _client_rect(self):
        rect = wt.RECT()
        if self._hwnd and _u.GetClientRect(self._hwnd, ctypes.byref(rect)):
            w = int(rect.right - rect.left)
            h = int(rect.bottom - rect.top)
            if w > 0 and h > 0:
                self._client_w, self._client_h = w, h
        return self._client_w, self._client_h

    def _logo_w(self, height):
        return preview_logo_width(height, _preview_logo_image())

    def _layout_child(self):
        w, h = self._client_rect()
        if not self._edit:
            return
        lw = self._logo_w(h)
        box = preview_bar_field_box(w, h, logo_width=lw)
        s = h / 64.0
        ix = max(6, int(round(10 * s)))
        iy = max(4, int(round(6 * s)))
        _u.MoveWindow(self._edit, box[0] + ix, box[1] + iy,
                      max(24, box[2] - box[0] - 2 * ix),
                      max(16, box[3] - box[1] - 2 * iy), True)

    def _dock(self):
        hw = self._video
        if not (hw and _u.IsWindow(hw)):
            hw = win32.find_video_hwnd()
        rect = win32.window_rect(hw)
        if not rect or not self._hwnd:
            return
        x, y, w, h = bar_geometry(rect, self._outer_h or self._client_h)
        _u.MoveWindow(self._hwnd, x, y, w, h, True)
        self._layout_child()

    def _loop(self):
        msg = _MSG()
        last_dock = 0.0
        while self._alive:
            if _u.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):
                _u.TranslateMessage(ctypes.byref(msg))
                _u.DispatchMessageW(ctypes.byref(msg))
                continue
            now = time.perf_counter()
            if now - last_dock > 0.2:
                last_dock = now
                self._dock()
            time.sleep(0.01)

    # -- painting -----------------------------------------------------------
    def _invalidate(self):
        if self._hwnd:
            _u.InvalidateRect(self._hwnd, None, True)

    def _paint(self, hdc):
        w, h = self._client_rect()
        img = render_preview_bar(
            w, h, self.controls, self._caption, self._position,
            self._n_frames, edit_text="", field_focus=self._edit_focus,
            hover=self._hover, logo=_preview_logo_image(),
            placeholder=False, show_edit_text=False,
            save_dir=self._save_dir)
        rgba = img.convert("RGBA")
        try:
            bits = rgba.tobytes("raw", "BGRA")
        except Exception:
            raw = rgba.tobytes()
            ba = bytearray(len(raw))
            ba[0::4], ba[1::4], ba[2::4], ba[3::4] = (
                raw[2::4], raw[1::4], raw[0::4], raw[3::4])
            bits = bytes(ba)
        bmi = _BITMAPINFOHEADER()
        bmi.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
        bmi.biWidth = w
        bmi.biHeight = -h
        bmi.biPlanes = 1
        bmi.biBitCount = 32
        bmi.biCompression = 0
        if _stretch_dibits is not None:
            _stretch_dibits(
                hdc, 0, 0, w, h, 0, 0, w, h, bits,
                ctypes.cast(ctypes.byref(bmi), ctypes.c_void_p),
                _DIB_RGB_COLORS, _SRCCOPY)

    # -- hit testing --------------------------------------------------------
    def _metrics(self):
        w, h = self._client_rect()
        return w, h, preview_bar_metrics(w, h, logo_width=self._logo_w(h))

    def _button_at(self, x, y):
        w, h = self._client_rect()
        count = 3 if self.controls == "input" else 2
        for name, box in preview_bar_buttons(w, h, count).items():
            if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                return name
        return None

    def _press(self, name):
        if name == "jump":
            self._pressed(self._submit)
        elif name == "save":
            self._pressed(self._save)
        elif name == "quit":
            self._pressed(self._quit)

    def _seek_x(self, x):
        w, h = self._client_rect()
        frame = preview_bar_frame_at(
            x, w, self._n_frames, logo_width=self._logo_w(h), height=h)
        self._position = frame
        if self._seek is not None:
            self._seek(frame)
        self._invalidate()

    # -- window messages ----------------------------------------------------
    def _on_message(self, hwnd, msg, wparam, lparam):
        if msg == _WM_ERASEBKGND:
            return 1
        if msg == _WM_PAINT:
            hdc = _u.GetDC(hwnd)
            if hdc:
                try:
                    self._paint(hdc)
                finally:
                    _u.ReleaseDC(hwnd, hdc)
            _u.ValidateRect(hwnd, None)
            return 0
        if msg == _WM_SIZE:
            self._layout_child()
            self._invalidate()
            return 0
        if msg == _WM_CTLCOLOREDIT:
            if self._edit_brush:
                hdc = wparam
                _gdi.SetTextColor(hdc, 0x00F2F2F2)
                _gdi.SetBkColor(hdc, 0x00121212)
                return int(self._edit_brush)
            return None
        if msg == _WM_COMMAND:
            cid = int(wparam) & 0xFFFF
            note = (int(wparam) >> 16) & 0xFFFF
            if cid == _ID_EDIT and note == _EN_SETFOCUS:
                self._edit_focus = True
                self._invalidate()
                return 0
            if cid == _ID_EDIT and note == _EN_KILLFOCUS:
                self._edit_focus = False
                self._invalidate()
                return 0
            return None
        if msg == _WM_SETFOCUS:
            if self._edit:
                _u.SetFocus(self._edit)
            return 0
        if msg == _WM_LBUTTONDOWN:
            x = ctypes.c_short(lparam & 0xFFFF).value
            y = ctypes.c_short((lparam >> 16) & 0xFFFF).value
            name = self._button_at(x, y)
            if name:
                self._press(name)
                return 0
            if self.controls == "input":
                w, h = self._client_rect()
                lw = self._logo_w(h)
                box = preview_bar_field_box(w, h, logo_width=lw)
                if (box[0] <= x <= box[2] and box[1] <= y <= box[3]) and self._edit:
                    _u.SetFocus(self._edit)
                    self._invalidate()
                return 0
            _u.SetFocus(hwnd)
            w, h, m = self._metrics()
            hit = max(8, int(round(14 * h / 64.0)))
            if (m["track_x0"] - hit <= x <= m["track_x1"] + hit
                    and m["track_y"] - hit <= y
                    <= m["track_y"] + m["track_h"] + hit):
                _u.SetCapture(hwnd)
                self._dragging = True
                self._seek_x(x)
            return 0
        if msg == _WM_MOUSEMOVE:
            x = ctypes.c_short(lparam & 0xFFFF).value
            y = ctypes.c_short((lparam >> 16) & 0xFFFF).value
            if self._dragging and self.controls == "slider":
                self._seek_x(x)
                return 0
            hover = self._button_at(x, y)
            if hover != self._hover:
                self._hover = hover
                self._invalidate()
            return 0
        if msg == _WM_LBUTTONUP:
            if self._dragging:
                self._dragging = False
                _u.ReleaseCapture()
            return 0
        if msg == _WM_KEYDOWN and self.controls == "slider":
            if wparam == _VK_ESCAPE or wparam == ord("Q"):
                self._pressed(self._quit)
            elif wparam == _VK_LEFT:
                self._position = max(0, self._position - 1)
                if self._seek:
                    self._seek(self._position)
                self._invalidate()
            elif wparam == _VK_RIGHT:
                self._position = min(self._n_frames - 1, self._position + 1)
                if self._seek:
                    self._seek(self._position)
                self._invalidate()
            elif wparam == _VK_SPACE:
                self._submit("p")
            elif wparam == ord("S"):
                self._pressed(self._save)
            return 0
        if msg == _WM_CLOSE:
            self._alive = False
            _u.DestroyWindow(hwnd)
            return 0
        if msg == _WM_DESTROY:
            self._alive = False
            return 0
        return None

    def _edit_proc(self, hwnd, msg, wparam, lparam):
        if msg == _WM_KEYDOWN:
            if wparam == _VK_RETURN:
                self._pressed(self._submit)
                return 0
            if wparam == _VK_ESCAPE:
                self._pressed(self._quit)
                return 0
        return _u.CallWindowProcW(self._edit_old_proc, hwnd, msg,
                                  wparam, lparam)

    def _pressed(self, action):
        text = self._text()
        if action is self._submit:
            action(text)
        else:
            action()
        if self._edit:
            _u.SetWindowTextW(self._edit, "")
            _u.SetFocus(self._edit)

    def _text(self):
        if not self._edit:
            return ""
        buf = ctypes.create_unicode_buffer(256)
        _u.GetWindowTextW(self._edit, buf, 256)
        return buf.value


# ---------------------------------------------------------------------------
# the native input bar (Cocoa, through the same dylib -- no extra dependency)
# ---------------------------------------------------------------------------

_MAC_BAR_NONE = 0
_MAC_BAR_SUBMIT = 1
_MAC_BAR_SAVE = 2
_MAC_BAR_QUIT = 3
_MAC_BAR_SEEK = 4


class MacBar:
    """The Cocoa control bar docked below the preview window (macOS).

    It mirrors :class:`Win32Bar` exactly -- same ``controls`` looks, same
    widgets, same callbacks::

    ``"input"`` (default)
        ``[ frame ] [Jump] [Save PNG] [Quit]`` -- type a frame number.

    ``"slider"``
        ``[========|===== ] [Save PNG] [Quit]`` -- drag the scrubber.

    Like Win32Bar it is a window of its own, docked just below the video
    window.  The difference in threading follows: AppKit only runs on the main
    thread, which is also where ``FramePreview._loop`` already is, so the
    native side queues clicks/keystrokes and :meth:`poll` turns them into the
    same ``("text"|"seek"|"save"|"quit", payload)`` items Win32Bar pushes into
    the preview queue.  There is no bar thread and no Python callback from
    inside AppKit.
    """

    def __init__(self, submit, save, quit_, seek=None, controls="input",
                 n_frames=1, title="RTM frame preview", dll=None,
                 save_dir=""):
        self._submit, self._save, self._quit = submit, save, quit_
        self._seek = seek
        self.controls = normalize_controls(controls)
        self._n_frames = max(1, int(n_frames))
        self._title = title
        self._dll = dll
        self._save_dir = preview_save_dir_label(save_dir)
        self._started = False
        self._caption = None
        self._position = None
        self._create = self._poll = None
        self._set_caption = self._set_position = self._destroy = None
        self._set_logo = self._set_save_dir = None

    # -- lifecycle ----------------------------------------------------------
    def _bind(self):
        dll = self._dll
        if dll is None:
            return False
        try:
            create = dll.Vulkan_CreatePreviewBar
            poll = dll.Vulkan_PollPreviewBar
            caption = dll.Vulkan_SetPreviewBarCaption
            position = dll.Vulkan_SetPreviewBarPosition
            destroy = dll.Vulkan_DestroyPreviewBar
        except AttributeError:      # older dylib -> terminal fallback
            return False
        create.restype = ctypes.c_int
        create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_char_p]
        poll.restype = ctypes.c_int
        poll.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_char_p,
                         ctypes.c_int]
        caption.restype = None
        caption.argtypes = [ctypes.c_char_p]
        position.restype = None
        position.argtypes = [ctypes.c_int]
        destroy.restype = None
        destroy.argtypes = []
        logo = getattr(dll, "Vulkan_SetPreviewBarLogo", None)
        if logo is not None:
            logo.restype = None
            logo.argtypes = [ctypes.c_char_p]
        save_dir = getattr(dll, "Vulkan_SetPreviewBarSaveDir", None)
        if save_dir is not None:
            save_dir.restype = None
            save_dir.argtypes = [ctypes.c_char_p]
        self._create, self._poll = create, poll
        self._set_caption, self._set_position = caption, position
        self._destroy = destroy
        self._set_logo = logo
        self._set_save_dir = save_dir
        return True

    def start(self, video_window=None, timeout=5.0):
        """Create the bar on the current (main) thread.  False -> fall back."""
        (video_window, timeout)        # parity with Win32Bar.start's signature
        if not self._bind():
            return False
        mode = 1 if self.controls == "slider" else 0
        if self._set_logo is not None:
            logo_path = preview_logo_path()
            if logo_path:
                try:
                    self._set_logo(logo_path.encode("utf-8"))
                except Exception:
                    pass
        if not self._create(self._n_frames, mode, self._title.encode("utf-8")):
            return False
        self._started = True
        if self._set_save_dir is not None and self._save_dir:
            try:
                self._set_save_dir(self._save_dir.encode("utf-8"))
            except Exception:
                pass
        return True

    def stop(self):
        if self._started:
            self._destroy()
            self._started = False
        self._caption = None
        self._position = None

    # -- feedback (main thread) --------------------------------------------
    def set_caption(self, text):
        """Set the title-bar text (the window's own loop used to do this)."""
        if not self._started:
            return
        text = str(text)
        if text != self._caption:
            self._caption = text
            self._set_caption(text.encode("utf-8"))

    def set_position(self, frame):
        """Move the scrubber without emitting a seek event (slider mode)."""
        if not self._started or self.controls != "slider":
            return
        frame = int(frame)
        if frame != self._position:
            self._position = frame
            self._set_position(frame)

    # -- events -------------------------------------------------------------
    def poll(self):
        """Drain the native event queue into preview-queue items.

        Returns at most the events that arrived since the last call; callers
        put them on ``FramePreview._queue`` so ``_dispatch`` stays the single
        place that acts on input.
        """
        if not self._started:
            return []
        events = []
        value = ctypes.c_int(0)
        buf = ctypes.create_string_buffer(256)
        while True:
            kind = self._poll(ctypes.byref(value), buf, len(buf))
            if kind == _MAC_BAR_NONE:
                break
            if kind == _MAC_BAR_SUBMIT:
                events.append(("text", buf.value.decode("utf-8", "replace")))
            elif kind == _MAC_BAR_SAVE:
                events.append(("save", None))
            elif kind == _MAC_BAR_QUIT:
                events.append(("quit", None))
            elif kind == _MAC_BAR_SEEK:
                events.append(("seek", int(value.value)))
            # Unknown codes are ignored: forward compatibility.
        return events


def _linux_content_height(height):
    """Height of the drawn strip; a tall tiling column keeps a 64 px bar."""
    h = int(height)
    return h if h <= 96 else PREVIEW_BAR_HEIGHT


class LinuxBar:  # pragma: no cover - needs a Linux desktop
    """The preview control bar for Linux, as one resizable X11 window.

    Same dark 64 px design and callbacks as :class:`Win32Bar` /
    :class:`MacBar`, built from pyglet (already a dependency of
    ``moderngl-window``) plus Pillow (a direct dependency): the whole bar is
    one RGB image uploaded as a texture, so no extra GUI toolkit is needed and
    resizes are handled by re-rendering.

    It is deliberately **not** a tiny fixed-size always-on-top window: a
    resizable window can be tiled by the compositor (niri/sway), which is how a
    Linux user expects a helper window to behave, while a floating WM still
    leaves it a normal window that can be moved.  If pyglet or Pillow cannot
    open a window (headless session, missing GL/X11 libraries), ``start``
    returns False and ``FramePreview`` falls back to terminal input.

    ``controls``:

    ``"slider"`` (default)
        track + accent knob + *Save PNG* / *Quit*; drag to scrub, arrows step.
    ``"input"``
        a dark rounded text field for ``120`` / ``1.5s`` / ``+10``; Enter jumps.
    """

    DEFAULT_WIDTH = 1200
    DEFAULT_HEIGHT = PREVIEW_BAR_HEIGHT
    TITLE = "RTM frame preview"

    def __init__(self, submit, save, quit_, seek=None, controls="input",
                 n_frames=1, title=None, save_dir=""):
        self._submit, self._save, self._quit = submit, save, quit_
        self._seek = seek
        self.controls = normalize_controls(controls)
        self._n_frames = max(1, int(n_frames))
        self._title = title or self.TITLE
        self._save_dir = str(save_dir) if save_dir else ""
        self._win = None
        self._sprite = None
        self._pyglet = None
        self._logo = None
        self._logo_aspect = 1.0
        self._font_cache = {}
        self._caption = ""
        self._position = 0
        self._edit = ""
        self._drag = False
        self._field_focus = False
        self._hover = None
        self._dirty = True
        self._size = (0, 0)

    # -- lifecycle ----------------------------------------------------------
    def start(self, video_window=None, timeout=5.0):
        """Open the bar on the main thread.  False -> terminal fallback."""
        (video_window, timeout)        # parity with Win32Bar.start's signature
        if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
            return False
        try:
            import pyglet
            from PIL import Image, ImageDraw, ImageFont  # noqa: F401
        except Exception:              # no pyglet / no Pillow -> no bar
            return False
        try:
            self._win = pyglet.window.Window(
                self.DEFAULT_WIDTH, self.DEFAULT_HEIGHT, caption=self._title,
                resizable=True)
        except Exception:              # no X server / no GL -> terminal
            return False
        self._pyglet = pyglet
        self._win.push_handlers(
            on_mouse_press=self._on_press, on_mouse_drag=self._on_drag,
            on_mouse_release=self._on_release, on_mouse_motion=self._on_motion,
            on_key_press=self._on_key, on_close=self._on_close,
            on_resize=self._on_resize, on_deactivate=self._on_deactivate)
        # No activate(): opening a preview must not steal keyboard focus from
        # the editor the user is working in.  Clicking the bar still focuses it.
        self._upload()
        return True

    def stop(self):
        win = self._win
        self._win = None
        if win is not None:
            try:
                win.close()
            except Exception:
                pass
        self._sprite = None

    def _logo_width(self, content_h):
        return preview_logo_width(content_h, _preview_logo_image())

    # -- feedback (main thread) --------------------------------------------
    def set_caption(self, text):
        text = str(text)
        if text != self._caption:
            self._caption = text
            self._dirty = True
            if self._win is not None:
                self._win.set_caption(self._title + " — " + text)

    def set_position(self, frame):
        if self.controls != "slider":
            return
        frame = int(frame)
        if frame != self._position:
            self._position = frame
            self._dirty = True

    # -- events -------------------------------------------------------------
    def poll(self):
        """Pump X events and repaint.  Callbacks already enqueued the input."""
        if self._win is None:
            return []
        try:
            self._win.dispatch_events()
            self._draw()
        except Exception:              # window went away / GL context lost
            self._closed()
        return []

    def _closed(self):
        if self._win is not None:
            self._win = None
            self._quit()

    def _on_resize(self, width, height):
        self._dirty = True
        return True

    def _on_close(self):
        self._closed()

    def _on_deactivate(self):
        if self._field_focus:
            self._field_focus = False
            self._dirty = True

    def _on_motion(self, x, y, dx, dy):
        if self._win is None:
            return True
        w, h = self._win.width, self._win.height
        content_h = _linux_content_height(h)
        top = h - y
        buttons = linux_bar_buttons(
            w, content_h, 3 if self.controls == "input" else 2)
        hover = None
        for name, box in buttons.items():
            if _inside(box, x, top):
                hover = name
                break
        if hover != self._hover:
            self._hover = hover
            self._dirty = True
        return True

    def _on_press(self, x, y, button, mods):
        if self._win is None:
            return True
        w, h = self._win.width, self._win.height
        content_h = _linux_content_height(h)
        logo_w = self._logo_width(content_h)
        m = preview_bar_metrics(w, content_h, logo_width=logo_w)
        input_mode = self.controls == "input"
        buttons = preview_bar_buttons(w, content_h, 3 if input_mode else 2)
        top = h - y                          # top-down, window origin
        if input_mode and _inside(buttons["jump"], x, top):
            self._field_focus = True
            if self._edit:
                self._submit(self._edit)
                self._edit = ""
                self._dirty = True
        elif _inside(buttons["save"], x, top):
            self._field_focus = False
            self._save()
        elif _inside(buttons["quit"], x, top):
            self._field_focus = False
            self._quit()
        elif input_mode:
            field = preview_bar_field_box(w, content_h, logo_width=logo_w)
            if _inside(field, x, top):
                self._field_focus = True
                self._dirty = True
            else:
                self._field_focus = False
                self._dirty = True
        else:
            hit = max(8, int(round(14 * content_h / 64.0)))
            if (m["track_x0"] - hit <= x <= m["track_x1"] + hit
                    and m["track_y"] - hit <= top
                    <= m["track_y"] + m["track_h"] + hit):
                self._drag = True
                if self._seek is not None:
                    self._seek(preview_bar_frame_at(
                        x, w, self._n_frames, logo_width=logo_w,
                        height=content_h))
        return True

    def _on_drag(self, x, y, dx, dy, buttons, mods):
        if (self._drag and self._win is not None and self._seek is not None):
            content_h = _linux_content_height(self._win.height)
            logo_w = self._logo_width(content_h)
            self._seek(preview_bar_frame_at(
                x, self._win.width, self._n_frames, logo_width=logo_w,
                height=content_h))
        return True

    def _on_release(self, x, y, button, mods):
        self._drag = False
        return True

    def _on_key(self, symbol, mods):
        key = self._pyglet.window.key
        if symbol in (key.Q, key.ESCAPE):
            self._quit()
        elif self.controls == "input":
            # In input mode "s" is the seconds suffix, not the Save shortcut;
            # the Save PNG button still works.
            if not self._field_focus:
                self._field_focus = True
                self._dirty = True
            if symbol == key.RETURN:
                if self._edit:
                    self._submit(self._edit)
                    self._edit = ""
                    self._dirty = True
            elif symbol == key.BACKSPACE:
                self._edit = self._edit[:-1]
                self._dirty = True
            else:
                char = _key_char(symbol)
                if char:
                    self._edit += char
                    self._dirty = True
        elif symbol == key.S:
            self._save()
        elif symbol == key.SPACE:
            self._submit("p")
        elif symbol in (key.LEFT, key.RIGHT):
            step = -1 if symbol == key.LEFT else 1
            self._seek(max(0, min(self._n_frames - 1,
                                  self._position + step)))
            self._dirty = True
        return True

    # -- painting -----------------------------------------------------------
    def _font(self, size, bold=False):
        key = (int(size), bool(bold))
        cached = self._font_cache.get(key)
        if cached is not None:
            return cached
        from PIL import ImageFont
        path = _find_system_font(bold)
        try:
            if path:
                font = ImageFont.truetype(path, int(size))
            else:
                font = ImageFont.load_default(size=int(size))
        except Exception:
            try:
                font = ImageFont.load_default(size=int(size))
            except Exception:          # Pillow < 10.1 has no size kwarg
                font = ImageFont.load_default()
        self._font_cache[key] = font
        return font

    @staticmethod
    def _fit(draw, text, font, max_width):
        if max_width <= 0:
            return ""
        if draw.textlength(text, font=font) <= max_width:
            return text
        ell = "…"
        lo, hi = 0, len(text)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if draw.textlength(text[:mid] + ell, font=font) <= max_width:
                lo = mid
            else:
                hi = mid - 1
        return (text[:lo].rstrip() + ell) if lo else ell

    def _render(self):
        from PIL import Image
        w, h = self._win.width, self._win.height
        content_h = _linux_content_height(h)
        strip = render_preview_bar(
            w, content_h, self.controls, self._caption, self._position,
            self._n_frames, edit_text=self._edit,
            field_focus=self._field_focus, hover=self._hover,
            logo=_preview_logo_image(), save_dir=self._save_dir)
        if h == content_h:
            return strip
        full = Image.new("RGB", (w, h), PREVIEW_BAR_COLORS["bg"])
        full.paste(strip, (0, 0))
        return full

    def _upload(self):
        im = self._render()
        data = self._pyglet.image.ImageData(
            im.width, im.height, "RGB", im.tobytes(), pitch=-im.width * 3)
        if self._sprite is None:
            self._sprite = self._pyglet.sprite.Sprite(data, x=0, y=0)
        else:
            self._sprite.image = data
        self._size = (self._win.width, self._win.height)
        self._dirty = False

    def _draw(self):
        win = self._win
        if win is None or self._sprite is None:
            return
        if self._dirty or self._size != (win.width, win.height):
            self._upload()
        win.switch_to()
        win.clear()
        self._sprite.draw()
        win.flip()


def _inside(box, x, y):
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def _find_system_font(bold=False):
    """A real TTF for the bar labels, via fontconfig when available."""
    import subprocess
    try:
        pattern = "sans:bold" if bold else "sans"
        out = subprocess.run(["fc-match", "-f", "%{file}", pattern],
                             capture_output=True, text=True, timeout=2)
        path = (out.stdout or "").strip()
        if path and os.path.exists(path):
            return path
    except Exception:
        pass
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
    ]
    windir = os.environ.get("WINDIR") or "C:\\Windows"
    if bold:
        candidates += [
            os.path.join(windir, "Fonts", "segoeuib.ttf"),
            os.path.join(windir, "Fonts", "seguisb.ttf"),
        ]
    else:
        candidates += [
            os.path.join(windir, "Fonts", "segoeui.ttf"),
        ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _key_char(symbol):
    """Printable character for a pyglet key symbol (numbers and ``+-.fs``)."""
    table = {
        "MINUS": "-", "PLUS": "+", "PERIOD": ".", "COMMA": ",",
        "F": "f", "S": "s", "SPACE": " ",
    }
    name = None
    for candidate in table:
        if getattr(__import__("pyglet").window.key, candidate, None) == symbol:
            name = candidate
            break
    if name:
        return table[name]
    if 48 <= symbol <= 57:
        return chr(symbol)
    return ""


def _bar_class():
    """The native input bar for this platform, or ``None`` (terminal only)."""
    if sys.platform == "win32":
        return Win32Bar
    if sys.platform == "darwin":
        return MacBar
    if sys.platform.startswith("linux") or sys.platform.startswith("freebsd"):
        return LinuxBar
    return None


def _reserve_bar_space(window, enabled=True):
    """Reserve room below the video for the macOS bar before it is revealed.

    The native window is revealed before the bar exists, so the platform layer
    cannot see it yet.  On a display whose visible frame is exactly the video's
    aspect ratio, the bar would otherwise land against the screen edge, where
    an auto-hidden Dock intercepts its clicks.  A dylib without the export is
    simply left alone.
    """
    reserve = getattr(getattr(window, "dll", None),
                      "Vulkan_SetPreviewBarReserve", None)
    if reserve is None:
        return False
    reserve.restype = None
    reserve.argtypes = [ctypes.c_int]
    reserve(1 if enabled else 0)
    return True


# ---------------------------------------------------------------------------
# the preview itself
# ---------------------------------------------------------------------------

class FramePreview:
    """A still window plus an input bar; every seek is a single O(1) draw."""

    def __init__(self, scene_cls, fps=60, out_dir="frames", use_bar=True,
                 width=None, height=None, verbose=True, controls="slider",
                 position=None, device=None):
        self.fps = int(fps)
        self.out_dir = out_dir
        self.verbose = verbose
        self.controls = normalize_controls(controls)
        self.position = parse_position(position)
        self._queue = queue.Queue()
        self.use_bar = bool(use_bar) and _bar_class() is not None
        self._log = (lambda *a: print("[rtm]", *a)) if verbose else (lambda *a: None)
        self._print = print if verbose else (lambda *a: None)

        kwargs = {}
        if width:
            kwargs["width"] = int(width)
        if height:
            kwargs["height"] = int(height)
        if device is not None:
            kwargs["device"] = device
        t0 = time.perf_counter()
        self.server = FrameServer(scene_cls, hidden=True, **kwargs)
        self.prepare_seconds = time.perf_counter() - t0

        self.window = self.server.window
        self.duration = float(self.server.duration)
        # Frame indices follow the play-by-play grid (`Timeline.frame_times`),
        # so frame N is the same picture a recording writes at N -- a frozen
        # wait's int() frames included.
        self._times = self.server.frame_times(self.fps)
        self.n_frames = max(1, len(self._times))
        self.current = 0
        self.running = False
        self.saved = []
        self._bar = None
        self._term = None
        self._playing = False

    # -- public -------------------------------------------------------------
    @property
    def last_frame(self):
        return self.n_frames - 1

    def time_of(self, frame):
        frame = clamp_frame(frame, self.n_frames)
        times = getattr(self, "_times", None)
        if times and frame < len(times):
            return float(times[frame])
        return time_of_frame(frame, self.fps)

    def frame_of(self, t):
        return clamp_frame(frame_of_time(t, self.fps), self.n_frames)

    def run(self, start_frame=0):
        """Show the window on ``start_frame``, then serve the input bar."""
        self.running = True
        try:
            if _bar_class() is MacBar:
                _reserve_bar_space(self.window, enabled=self.use_bar)
            self._seek(start_frame)
            self.server.show_frame(self.time_of(self.current))  # reveal it
            self._log("prepared in %.2fs (construct ran once, nothing rendered); "
                      "%d frames / %.2fs" % (self.prepare_seconds,
                                             self.n_frames, self.duration))
            if self.position:
                self._place(self.position)
            # A terminal behind a maximized editor cannot hand us the
            # foreground, so the window would open *under* it: claim it.
            force_foreground(self.window.hwnd)
            submit, save, quit_ = self._input_callbacks()
            if self.use_bar:
                bar_cls = _bar_class()
                kwargs = {}
                if bar_cls is MacBar:
                    kwargs["dll"] = self.window.dll
                self._bar = bar_cls(
                    submit, save, quit_,
                    seek=lambda frame: self._queue.put_nowait(("seek", frame)),
                    controls=self.controls, n_frames=self.n_frames,
                    save_dir=os.path.abspath(self.out_dir), **kwargs)
                if not self._bar.start(self.window.hwnd):
                    self._bar = None
            if self._bar is None:
                self._log(HELP)
                if stdin_is_tty():
                    self._term = TerminalInput(submit)
                    self._term.start()
                else:
                    self._log("no native control bar and stdin is not a TTY; "
                              "the preview window stays open (close it to quit)")
            self._status()
            self._loop()
        finally:
            self.close()
        return 0

    def _place(self, position):
        """Move the video window (the docked bar follows within 0.2 s)."""
        from real_time_manim.window import win32

        hwnd = self.window.hwnd
        rect = win32.window_rect(hwnd)
        if not rect:
            return
        left, top, right, bottom = rect
        # `win32.user32`'s MoveWindow has no prototypes; pass the HWND through
        # the private handle so it is not truncated to c_int on 64-bit.
        _u.MoveWindow(hwnd, int(position[0]), int(position[1]),
                      right - left, bottom - top, True)

    def _input_callbacks(self):
        """``(submit, save, quit)`` for the input widgets.

        They *only* enqueue: rendering has to stay on the main thread (one
        swapchain, not thread-safe), so the bar's and the terminal's own threads
        must never touch the timeline.
        """
        return (lambda text: self._queue.put_nowait(("text", text)),
                lambda: self._queue.put_nowait(("save", None)),
                lambda: self._queue.put_nowait(("quit", None)))

    def close(self):
        self.running = False
        for closer in (self._bar.stop if self._bar else None,
                       self._term.stop if self._term else None):
            if closer:
                closer()
        self._bar = None
        self._term = None
        try:
            self.server.close()
        except Exception:
            pass

    # -- main loop ----------------------------------------------------------
    def _pump_bar(self):
        """Move native bar events into the queue.

        Win32Bar pushes from its own thread; MacBar queues in AppKit and has to
        be polled here, on the main thread.  Either way ``_dispatch`` is the
        only code that touches the timeline.
        """
        bar = self._bar
        poll = getattr(bar, "poll", None) if bar is not None else None
        if poll is None:
            return
        for kind, payload in poll():
            self._queue.put_nowait((kind, payload))

    def _loop(self):
        while self.running:
            self._pump_bar()
            try:
                kind, payload = self._queue.get(timeout=0.02)
            except queue.Empty:
                # Keep the OS window alive: this pumps its messages, redraws the
                # last submitted frame and handles resize.  It returns False once
                # the user closed the window.
                if not self.window.tick():
                    break
                self._pump_bar()
                continue
            self._dispatch(kind, payload)

    def _dispatch(self, kind, payload):
        """Act on one queued item.

        A scrubber drag queues one ``seek`` per pixel, so a burst of seeks is
        collapsed to the newest before drawing -- and anything else that was
        queued behind them (a save, a typed line, quit) is still run, in order.
        """
        if kind == "quit":
            self.running = False
        elif kind == "save":
            self._save()
        elif kind == "text":
            self._handle(parse_spec(payload, self.fps, self.current,
                                    self.n_frames))
        elif kind == "seek":
            deferred = []
            frame = payload
            while True:
                try:
                    k2, p2 = self._queue.get_nowait()
                except queue.Empty:
                    break
                if k2 == "seek":
                    frame = p2
                else:
                    deferred.append((k2, p2))
            self._seek(frame)
            self._status()
            for k2, p2 in deferred:
                self._dispatch(k2, p2)

    def _handle(self, cmd):
        if cmd.kind == "quit":
            self.running = False
        elif cmd.kind == "seek":
            self._seek(cmd.value)
            self._status()
        elif cmd.kind == "save":
            self._save()
        elif cmd.kind == "play":
            self._play()
        elif cmd.kind == "help":
            self._print(HELP)
            self._status()
        elif cmd.kind == "error":
            self._print("[rtm] " + cmd.value)
            self._status(cmd.value)
        elif cmd.kind != "noop":
            self._status()

    # -- actions ------------------------------------------------------------
    def _seek(self, frame):
        frame = clamp_frame(frame, self.n_frames)
        self.server.render_frame(self.time_of(frame))
        self.current = frame
        return frame

    def _save(self):
        os.makedirs(self.out_dir, exist_ok=True)
        path = os.path.join(self.out_dir, "f_%04d.png" % self.current)
        self.server.save_frame(self.time_of(self.current), path)
        self.saved.append(path)
        self._log("saved %s" % os.path.abspath(path))
        self._status("saved %s" % os.path.basename(path))

    def _play(self):
        """Play forward from here at ``fps``; any input stops it."""
        self._playing = True
        frame = self.current
        deadline = time.perf_counter()
        while self._playing and self.running and frame < self.n_frames:
            self._pump_bar()
            try:
                kind, payload = self._queue.get_nowait()
            except queue.Empty:
                pass
            else:
                self._playing = False
                self._dispatch(kind, payload)
                return
            if not self.server.timeline.render_at(self.time_of(frame)):
                self._playing = False
                self.running = False
                return
            self.current = frame
            if frame % 15 == 0:
                self._status()
            frame += 1
            deadline += 1.0 / self.fps
            delay = deadline - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            else:
                deadline = time.perf_counter()      # fell behind: re-anchor
        self._playing = False
        self._status("played to frame %d" % self.current)

    # -- feedback -----------------------------------------------------------
    def _status(self, message=None):
        text = "Frame %d / %d  ·  t = %.3f s" % (
            self.current, self.last_frame, self.time_of(self.current))
        if message:
            text = "%s  ·  %s" % (message, text)
        if self._bar is not None:
            self._bar.set_caption(text)
            self._bar.set_position(self.current)      # slider mode
        elif self.verbose:
            # No bar (--no-bar, or a platform without one): terminal feedback.
            self._print("[rtm] " + text)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _resolve_scene(token):
    from real_time_manim.frames import _resolve_scene as resolve
    try:
        return resolve(token)
    except ImportError:
        raise SystemExit(
            "cannot resolve %r: run this from the repository root, or pass "
            "'module:Class'" % token)


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="python -m real_time_manim.preview",
        description="Show any frame of a scene instantly (no pre-render).")
    ap.add_argument("scene", help="'module:Class' (a demo number needs the "
                               "development-only demo table)")
    ap.add_argument("--fps", type=int, default=60, help="frame numbering rate")
    ap.add_argument("--at", type=int, default=0, help="first frame to show")
    ap.add_argument("--out", default="frames", help="where 's' writes PNGs")
    ap.add_argument("--controls", default="slider", metavar="{slider,input}",
                    help="docked bar: 'slider' = drag a progress bar (default), "
                         "'input' = type a frame")
    ap.add_argument("--pos", default=None, metavar="X,Y",
                    help="place the window (keeps several previews apart)")
    ap.add_argument("--no-bar", action="store_true",
                    help="type in the terminal instead of the docked bar")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])

    cls = _resolve_scene(args.scene)
    try:
        controls = normalize_controls(args.controls)
        position = parse_position(args.pos)
    except ValueError as exc:
        raise SystemExit("error: %s" % exc)
    preview = FramePreview(cls, fps=args.fps, out_dir=args.out,
                           use_bar=not args.no_bar, controls=controls,
                           position=position, verbose=not args.quiet)
    return preview.run(start_frame=args.at)


if __name__ == "__main__":
    raise SystemExit(main())
