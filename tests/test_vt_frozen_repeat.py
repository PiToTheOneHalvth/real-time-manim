# -*- coding: utf-8 -*-
"""VT frozen waits repeat the captured frame instead of re-rendering it.

The pipe path already repeats `frozen_bytes` for a lone static `Wait`; the
VideoToolbox path used to fall through and re-render/capture every frame of the
hold (measured 10.2 vs 3.9 ms/frame on the M4).  These tests pin the Python
half: capture marks a frame present, repeat calls the native export.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.recording import RecordingMixin  # noqa: E402


class _Fn:
    def __init__(self, log, result=1):
        self._log = log
        self._result = result
        self.restype = None
        self.argtypes = None

    def __call__(self, *args):
        self._log.append(tuple(args))
        return self._result


class _Dll:
    def __init__(self):
        self.repeat_calls = []
        self.capture_calls = []
        self.Vulkan_VTRepeat = _Fn(self.repeat_calls)
        self.Vulkan_VTCapture = _Fn(self.capture_calls)


class _Window(RecordingMixin):
    def __init__(self):
        self.dll = _Dll()
        self._vt_mode = True
        self._vt_has_frame = False
        self._fast_record_frame_idx = 7


def test_repeat_passes_the_current_frame_index():
    win = _Window()
    win._vt_repeat()
    assert win.dll.repeat_calls == [(7,)]


def test_capture_records_that_a_frame_exists():
    win = _Window()
    win._capture_fast_frame()
    assert win.dll.capture_calls == [(7,)]
    assert win._vt_has_frame is True


def test_repeat_reports_a_native_failure():
    import pytest

    win = _Window()
    win.dll.Vulkan_VTRepeat = _Fn([], result=0)
    with pytest.raises(RuntimeError, match="repeat failed"):
        win._vt_repeat()
