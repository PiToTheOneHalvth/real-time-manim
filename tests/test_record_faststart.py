# -*- coding: utf-8 -*-
"""MP4s recorded by RTM must be faststart by default (moov before mdat).

A browser/Windows preview cannot report the duration or seek a clip whose
index is at EOF: it shows 0:00 until the whole file is fetched.  ``ffmpeg``
writes the index last when fed a raw frame pipe, so the recorder now passes
``-movflags +faststart`` for mp4/mov outputs.  ``RTM_FASTSTART=0`` preserves
the historical byte-for-byte layout used by the frozen benchmark baselines.
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


@pytest.fixture(autouse=True)
def _default_faststart(monkeypatch):
    monkeypatch.delenv("RTM_FASTSTART", raising=False)


def test_fast_pipe_args_request_faststart_for_mp4():
    from real_time_manim.window.recording import fast_pipe_ffmpeg_args

    args = fast_pipe_ffmpeg_args(1280, 720, 30, "bgra", "out.mp4")
    assert "-movflags" in args
    assert args[args.index("-movflags") + 1] == "+faststart"


def test_fast_pipe_args_skip_non_mov_containers():
    from real_time_manim.window.recording import fast_pipe_ffmpeg_args

    args = fast_pipe_ffmpeg_args(1280, 720, 30, "bgra", "out.mkv")
    assert "-movflags" not in args


def test_faststart_can_be_disabled_for_byte_frozen_baselines(monkeypatch):
    from real_time_manim.window.recording import fast_pipe_ffmpeg_args

    monkeypatch.setenv("RTM_FASTSTART", "0")
    args = fast_pipe_ffmpeg_args(1920, 1080, 60, "bgra", "out.mp4")
    assert "-movflags" not in args


def test_concat_and_audio_mux_keep_faststart(monkeypatch):
    import real_time_manim.audio_track as audio_track
    import real_time_manim.record as record

    calls = []

    class Dummy:
        returncode = 1

    def fake_run(cmd, *args, **kwargs):
        calls.append(list(cmd))
        return Dummy()

    monkeypatch.setattr(record.subprocess, "run", fake_run)
    monkeypatch.setattr(record, "_require_ffmpeg", lambda *a, **k: None)
    record._concat_segments(["seg_a.mp4"], "/tmp/out.mp4")
    concat = calls[-1]
    assert concat[concat.index("-movflags") + 1] == "+faststart"

    monkeypatch.setattr(audio_track.subprocess, "run", fake_run)
    audio_track.mux_audio("/tmp/out.mp4", "/tmp/out.wav")
    mux = calls[-1]
    assert mux[mux.index("-movflags") + 1] == "+faststart"


def _box_order(path):
    import struct
    size = os.path.getsize(path)
    pos = 0
    order = []
    with open(path, "rb") as fh:
        while pos + 8 <= size:
            fh.seek(pos)
            header = fh.read(8)
            if len(header) < 8:
                break
            length = struct.unpack(">I", header[:4])[0]
            kind = header[4:8]
            if length == 1:
                length = struct.unpack(">Q", fh.read(8))[0]
            elif length == 0:
                length = size - pos
            if length < 8:
                break
            order.append(kind)
            pos += length
    return order


def test_fast_record_output_has_moov_before_mdat(tmp_path, monkeypatch):
    """End-to-end: a normal fast_record_scene clip is faststart."""
    import shutil

    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg not on PATH")
    monkeypatch.delenv("RTM_FASTSTART", raising=False)
    from real_time_manim import BLUE, Create, Scene, Square
    from real_time_manim.record import fast_record_scene
    from real_time_manim.vulkan_bind import MLWindow

    class Tiny(Scene):
        def construct(self):
            win = MLWindow(640, 360)
            win.scene = self
            win.play(Create(Square(color=BLUE)), run_time=0.3)
            win.close()

    out = tmp_path / "tiny.mp4"
    try:
        fast_record_scene(Tiny, str(out), overwrite=True, verbose=False)
    except FileNotFoundError as exc:
        pytest.skip(str(exc))
    except RuntimeError as exc:
        msg = str(exc).lower()
        if any(w in msg for w in ("display", "vulkan", "vulkan_core", "not found")):
            pytest.skip(str(exc))
        raise
    order = _box_order(str(out))
    assert order.index(b"moov") < order.index(b"mdat"), order
