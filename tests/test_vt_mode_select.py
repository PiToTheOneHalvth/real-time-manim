"""The macOS zero-copy recorder is the macOS default and macOS-only.

The path itself needs a Mac (Metal + VideoToolbox), but the selection rule is
pure Python and must never change what the recorder does on other platforms.
"""
import sys

import pytest

from real_time_manim.window.recording import RecordingMixin


def _window():
    win = RecordingMixin.__new__(RecordingMixin)
    win.dll = None
    win._fast_record_path = "out.mp4"
    return win


def test_enabled_by_default_on_macos(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.delenv("RTM_MAC_VT", raising=False)
    assert _window()._vt_enabled() is True


def test_rtm_mac_vt_zero_opts_out(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setenv("RTM_MAC_VT", "0")
    assert _window()._vt_enabled() is False


@pytest.mark.parametrize("value", ["1", "true", ""])
def test_anything_but_zero_leaves_it_on(monkeypatch, value):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setenv("RTM_MAC_VT", value)
    assert _window()._vt_enabled() is True


def test_off_off_macos(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("RTM_MAC_VT", raising=False)
    assert _window()._vt_enabled() is False
    assert _window()._start_vt_record(1920, 1080, 60) is False


def test_env_alone_does_not_enable_it_off_macos(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("RTM_MAC_VT", "1")
    assert _window()._start_vt_record(1920, 1080, 60) is False


def test_missing_native_export_falls_back(monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.delenv("RTM_MAC_VT", raising=False)
    assert _window()._start_vt_record(1920, 1080, 60) is False
    assert "Vulkan_VTStart" in capsys.readouterr().out


class _Capture:
    """Stand-in for a ctypes function: settable restype/argtypes, callable."""

    def __init__(self, ok):
        self.ok = ok
        self.restype = None
        self.argtypes = None
        self.seen = []

    def __call__(self, index):
        self.seen.append(index)
        return 1 if self.ok else 0


class _Dll:
    def __init__(self, capture):
        self.Vulkan_VTCapture = capture


def _vt_window(capture):
    win = RecordingMixin.__new__(RecordingMixin)
    win.dll = _Dll(capture)
    win._vt_mode = True
    win._fast_record_frame_idx = 7
    return win


def test_capture_uses_the_frame_index():
    capture = _Capture(ok=True)
    assert _vt_window(capture)._capture_fast_frame() is None
    assert capture.seen == [7]


def test_capture_failure_names_the_frame():
    win = _vt_window(_Capture(ok=False))
    with pytest.raises(RuntimeError, match="frame 7"):
        win._capture_fast_frame()


class _Start:
    """Stand-in for Vulkan_VTStart (restype/argtypes settable)."""

    def __init__(self, ok=True):
        self.ok = ok
        self.restype = None
        self.argtypes = None

    def __call__(self, *args):
        return 1 if self.ok else 0


class _VtDll:
    def __init__(self, ok=True):
        self.Vulkan_VTStart = _Start(ok)


def _vt_window_for_start(hidden, monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.delenv("RTM_MAC_VT", raising=False)
    win = RecordingMixin.__new__(RecordingMixin)
    win.dll = _VtDll()
    win._fast_record_path = "out.mp4"
    win._fast_slot_bgra = None
    armed = []
    win._set_no_present = lambda enabled: armed.append(enabled)
    win._set_unpaced = lambda unpaced: None
    assert win._start_vt_record(1920, 1080, 60, hidden) is True
    return armed


def test_hidden_vt_record_skips_present(monkeypatch):
    assert _vt_window_for_start(True, monkeypatch) == [True]


def test_visible_vt_record_keeps_presenting(monkeypatch):
    assert _vt_window_for_start(False, monkeypatch) == []
