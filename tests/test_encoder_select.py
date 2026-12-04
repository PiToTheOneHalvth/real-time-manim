"""Encoder selection in the fast-record pipe (pure Python: no window, no GPU).

The default must stay byte-identical to the argv every published number was
recorded with; the environment override exists so a hardware encoder can be
measured without changing that default.
"""
import os

import pytest

from real_time_manim.window.recording import fast_pipe_ffmpeg_args

BASE = dict(width=1920, height=1080, fps=60, pix_fmt="bgra",
            out_path="out.mp4")


def argv(**over):
    return fast_pipe_ffmpeg_args(**BASE, **over)


def value_after(args, flag):
    return args[args.index(flag) + 1]


def test_default_keeps_x264_crf18(monkeypatch):
    monkeypatch.delenv("RTM_VIDEO_ENCODER", raising=False)
    monkeypatch.delenv("RTM_VIDEO_BITRATE", raising=False)
    args = argv()
    assert value_after(args, "-c:v") == "libx264"
    assert value_after(args, "-crf") == "18"
    assert value_after(args, "-preset") == "fast"
    assert "-b:v" not in args
    # The full-range fix and the raw pipe stay in place.
    assert value_after(args, "-vf") == "scale=out_range=pc"
    assert value_after(args, "-pixel_format") == "bgra"
    assert value_after(args, "-color_range") == "pc"


@pytest.mark.parametrize("encoder", ["h264_videotoolbox", "h264_qsv",
                                     "h264_nvenc", "hevc_videotoolbox"])
def test_encoder_override_drops_x264_only_flags(monkeypatch, encoder):
    monkeypatch.setenv("RTM_VIDEO_ENCODER", encoder)
    monkeypatch.delenv("RTM_VIDEO_BITRATE", raising=False)
    args = argv()
    assert value_after(args, "-c:v") == encoder
    assert "-crf" not in args
    assert "-preset" not in args
    assert value_after(args, "-b:v") == "12M"
    assert value_after(args, "-pix_fmt") == "yuv420p"
    assert value_after(args, "-vf") == "scale=out_range=pc"


def test_bitrate_override(monkeypatch):
    monkeypatch.setenv("RTM_VIDEO_ENCODER", "h264_videotoolbox")
    monkeypatch.setenv("RTM_VIDEO_BITRATE", "20M")
    args = argv()
    assert value_after(args, "-b:v") == "20M"
    assert value_after(args, "-maxrate") == "20M"
    assert value_after(args, "-bufsize") == "24M"


@pytest.mark.parametrize("encoder", ["", "  ", "libx264"])
def test_blank_or_x264_is_the_default(monkeypatch, encoder):
    monkeypatch.setenv("RTM_VIDEO_ENCODER", encoder)
    args = argv()
    assert value_after(args, "-c:v") == "libx264"
    assert value_after(args, "-crf") == "18"


def test_capture_filter_is_kept_for_a_visible_window(monkeypatch):
    monkeypatch.delenv("RTM_VIDEO_ENCODER", raising=False)
    args = argv(video_filter="scale=1920:1080")
    # The range fix is appended to the caller's scale chain.
    assert value_after(args, "-vf") == "scale=1920:1080,scale=out_range=pc"
