# -*- coding: utf-8 -*-
"""A frozen wait must encode one frame, not redraw the scene per frame.

ManimCE renders a lone static ``Wait`` once (``freeze_current_frame``) and
hands the same PNG to the encoder ``duration * fps`` times.  RTM used to call
``render_at`` for every output frame, so a static clip cost a full scene draw
per frame -- 2000 circles + 320 labels measured 12.8 s of play+encode versus
1.0 s once the captured frame is repeated.

Pure Python: a stub timeline and a stub fast-record window, no DLL, no GPU.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Wait as ManimWait  # noqa: E402

from real_time_manim.timeline import ce_frame_count  # noqa: E402
from real_time_manim.window.play import PlayMixin  # noqa: E402

FPS = 60


class _Scene:
    def __init__(self):
        self.mobjects = []
        self.updaters = []


class _Timeline:
    """Counts draws; the frozen path must not call it more than once."""

    def __init__(self, duration):
        self.duration = duration
        self._entries = []
        self.draws = 0

    def render_at(self, t, readback=False):
        self.draws += 1
        return True


class _Window(PlayMixin):
    """The fast-record surface ``_run_timeline`` touches, minus ffmpeg."""

    def __init__(self):
        self.scene = _Scene()
        self._fast_record = True
        self._fast_record_fps = FPS
        self._fast_record_frame_idx = 0
        self._fast_record_pipe_mode = True
        self._fast_record_count_only = False
        self._fast_record_segment = None
        self._fast_record_sim_time = 0.0
        self._last_frame_time = 0.0
        self._fast_record_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "no_video.mp4")
        self.frames = []
        self.captures = 0

    def _capture_screenshot_to_pipe(self):
        self.captures += 1
        data = b"frame-%d" % self.captures
        self._pipe_write(data)
        return data

    def _fast_drain_slot(self):
        pass

    def _read_frame_bytes(self):
        return b"frozen-frame"

    def _pipe_write(self, data):
        self.frames.append(bytes(data))

    def tick(self):
        return True


def _run(wait, run_time):
    win = _Window()
    tl = _Timeline(run_time)
    win._run_timeline(tl, anims=[wait])
    return win, tl


def test_a_frozen_wait_draws_once_and_encodes_every_frame():
    wait = ManimWait(0.5, frozen_frame=True)
    win, tl = _run(wait, 0.5)
    n = ce_frame_count([wait], 0.5, FPS)

    assert n == 30
    assert tl.draws == 1, tl.draws          # one draw for the whole hold
    assert win.captures == 0, win.captures  # captured once, outside the slots
    assert len(win.frames) == n             # ...but still n encoded frames
    assert win.frames == [b"frozen-frame"] * n


def test_a_dynamic_wait_still_draws_every_frame():
    wait = ManimWait(0.5)
    wait.is_static_wait = False             # updaters request stepping
    win, tl = _run(wait, 0.5)
    n = ce_frame_count([wait], 0.5, FPS)

    assert tl.draws == n, tl.draws
    assert len(win.frames) == n


def test_a_segment_render_repeats_the_first_bmp_file(tmp_path):
    """Segment BMP mode writes one file, then copies it for the hold."""
    wait = ManimWait(0.5, frozen_frame=True)
    win = _Window()
    win._fast_record_pipe_mode = False
    win._fast_record_segment = (0, 10)
    win._fast_record_path = str(tmp_path)
    tl = _Timeline(0.5)

    def screenshot(path):
        with open(path, "wb") as fh:
            fh.write(b"bmp-frame")
        win.frames.append(path)

    win.screenshot = screenshot
    win._run_timeline(tl, anims=[wait])

    assert tl.draws == 1, tl.draws
    assert len(win.frames) == 1             # one real screenshot
    for k in range(10):
        with open(tmp_path / ("frame_%06d.bmp" % k), "rb") as fh:
            assert fh.read() == b"bmp-frame"


def test_count_only_probe_still_walks_every_frame():
    wait = ManimWait(0.5, frozen_frame=True)
    win = _Window()
    win._fast_record_count_only = True
    tl = _Timeline(0.5)

    win._run_timeline(tl, anims=[wait])
    n = ce_frame_count([wait], 0.5, FPS)
    assert tl.draws == n, tl.draws
    assert win.frames == []
