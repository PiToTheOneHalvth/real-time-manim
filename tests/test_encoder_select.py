"""Encoder selection in the fast-record pipe (pure Python: no window, no GPU).

Encoder defaults stay those of the published numbers (x264 crf 18 preset fast);
MP4 outputs also get -movflags +faststart by default (RTM_FASTSTART=0 opts out),
and the environment override lets a hardware encoder be measured.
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
    # The buffer follows the rate (2x maxrate is x264's own rule) instead of
    # the old fixed 24M, which was only 1.2x at 20M.
    assert value_after(args, "-bufsize") == "40M"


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


# --------------------------------------------------------------------------
# encoder options (kwargs + environment)
# --------------------------------------------------------------------------

def _clear_encoder_env(monkeypatch):
    for name in ("RTM_VIDEO_ENCODER", "RTM_VIDEO_CRF", "RTM_VIDEO_PRESET",
                 "RTM_VIDEO_BITRATE", "RTM_VAAPI_DEVICE"):
        monkeypatch.delenv(name, raising=False)


def test_kwargs_override_x264_quality_and_preset(monkeypatch):
    _clear_encoder_env(monkeypatch)
    args = argv(crf=22, preset="veryfast")
    assert value_after(args, "-crf") == "22"
    assert value_after(args, "-preset") == "veryfast"


def test_env_supplies_the_quality_number(monkeypatch):
    _clear_encoder_env(monkeypatch)
    monkeypatch.setenv("RTM_VIDEO_CRF", "24")
    monkeypatch.setenv("RTM_VIDEO_PRESET", "medium")
    args = argv()
    assert value_after(args, "-crf") == "24"
    assert value_after(args, "-preset") == "medium"


def test_a_hardware_encoder_keeps_its_bitrate_unless_crf_is_asked_for(monkeypatch):
    _clear_encoder_env(monkeypatch)
    args = argv(encoder="h264_nvenc")
    assert value_after(args, "-b:v") == "12M"
    assert "-cq" not in args

    args = argv(encoder="h264_nvenc", crf=21)
    assert "-b:v" not in args
    assert value_after(args, "-cq") == "21"


def test_vaapi_gets_a_device_before_the_input_and_hwupload(monkeypatch):
    _clear_encoder_env(monkeypatch)
    args = argv(encoder="h264_vaapi", vaapi_device="/dev/dri/renderD999")
    assert args.index("-vaapi_device") < args.index("-i")
    assert value_after(args, "-vaapi_device") == "/dev/dri/renderD999"
    assert value_after(args, "-c:v") == "h264_vaapi"
    assert "hwupload" in value_after(args, "-vf")
    assert "format=nv12" in value_after(args, "-vf")
    # Hardware frames: no software pixel format for ffmpeg to convert to.
    assert "-pix_fmt" not in args
    assert value_after(args, "-b:v") == "12M"


def test_vaapi_qp_mode(monkeypatch):
    _clear_encoder_env(monkeypatch)
    args = argv(encoder="h264_vaapi", vaapi_device="/dev/dri/renderD999",
                crf=20)
    assert value_after(args, "-qp") == "20"
    assert "-b:v" not in args


def test_vaapi_without_a_device_explains_itself(monkeypatch):
    _clear_encoder_env(monkeypatch)
    monkeypatch.setattr("real_time_manim.window.recording.detect_vaapi_device",
                        lambda: None)
    with pytest.raises(ValueError, match="VAAPI"):
        argv(encoder="h264_vaapi")


def test_vaapi_device_from_the_environment(monkeypatch):
    _clear_encoder_env(monkeypatch)
    monkeypatch.setenv("RTM_VIDEO_ENCODER", "h264_vaapi")
    monkeypatch.setenv("RTM_VAAPI_DEVICE", "/dev/dri/renderD7")
    args = argv()
    assert value_after(args, "-vaapi_device") == "/dev/dri/renderD7"


def test_x264_bitrate_switches_off_crf(monkeypatch):
    _clear_encoder_env(monkeypatch)
    args = argv(bitrate="8M")
    assert value_after(args, "-b:v") == "8M"
    assert "-crf" not in args
    assert value_after(args, "-preset") == "fast"


def test_crf_out_of_range_is_rejected(monkeypatch):
    _clear_encoder_env(monkeypatch)
    with pytest.raises(ValueError, match="0 and 51"):
        argv(crf=90)


def test_crf_on_an_encoder_without_a_quality_knob_says_so(monkeypatch):
    _clear_encoder_env(monkeypatch)
    with pytest.raises(ValueError, match="no CRF-style"):
        argv(encoder="h264_videotoolbox", crf=20)
