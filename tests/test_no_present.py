# -*- coding: utf-8 -*-
"""Hidden fast-record can skip the swapchain present (macOS default)."""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.recording import RecordingMixin  # noqa: E402


class _Fn:
    def __init__(self, log):
        self._log = log
        self.restype = None
        self.argtypes = None

    def __call__(self, value):
        self._log.append(int(value))


class _Dll:
    def __init__(self):
        self.calls = []
        self.Vulkan_SetNoPresent = _Fn(self.calls)


class _Window(RecordingMixin):
    def __init__(self):
        self.dll = _Dll()


def test_set_no_present_passes_the_flag_through():
    win = _Window()
    win._set_no_present(True)
    win._set_no_present(False)
    assert win.dll.calls == [1, 0]


def test_default_is_macos_only(monkeypatch):
    monkeypatch.delenv("RTM_NO_PRESENT", raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    assert RecordingMixin._no_present_enabled(True) is True
    monkeypatch.setattr(sys, "platform", "linux")
    assert RecordingMixin._no_present_enabled(True) is False
    assert RecordingMixin._no_present_enabled(False) is False


def test_env_override_wins(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("RTM_NO_PRESENT", "1")
    assert RecordingMixin._no_present_enabled(True) is True
    monkeypatch.setenv("RTM_NO_PRESENT", "0")
    assert RecordingMixin._no_present_enabled(True) is False
