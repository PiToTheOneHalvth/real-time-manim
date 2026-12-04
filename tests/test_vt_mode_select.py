"""The macOS zero-copy recorder is opt-in and macOS-only.

The path itself needs a Mac (Metal + VideoToolbox), but the selection rule is
pure Python and must never change what the default recorder does.
"""
import sys

import pytest

from real_time_manim.window.recording import RecordingMixin


def _window():
    win = RecordingMixin.__new__(RecordingMixin)
    win.dll = None
    win._fast_record_path = "out.mp4"
    return win


def test_off_without_the_env(monkeypatch):
    monkeypatch.delenv("RTM_MAC_VT", raising=False)
    assert _window()._start_vt_record(1920, 1080, 60) is False


@pytest.mark.skipif(sys.platform == "darwin",
                    reason="on macOS this would try to load the native export")
def test_env_alone_does_not_enable_it_off_macos(monkeypatch):
    monkeypatch.setenv("RTM_MAC_VT", "1")
    assert _window()._start_vt_record(1920, 1080, 60) is False


def test_missing_native_export_falls_back(monkeypatch, capsys):
    monkeypatch.setenv("RTM_MAC_VT", "1")
    monkeypatch.setattr(sys, "platform", "darwin")
    assert _window()._start_vt_record(1920, 1080, 60) is False
    assert "Vulkan_VTStart" in capsys.readouterr().out
