# -*- coding: utf-8 -*-
"""Fast-record pipe: overlap x264 with the next frame, byte-for-byte.

A fast record writes raw BGRA frames into ffmpeg's stdin.  On Linux the write
blocks for ~9 ms/frame at 1080p60 (-preset fast) once the encoder falls behind
the renderer, which serializes rendering and encoding.  `_AsyncPipeWriter`
feeds the same bytes from one background thread instead; the recorder only
turns it on after it has measured the pipe stalling, so platforms where the
write is already quick (macOS: ~1.2 ms) keep the synchronous path.

These tests pin the writer's contract and the switch decision without a GPU or
a real ffmpeg.
"""
import os
import sys
import threading
import time

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.recording import (  # noqa: E402
    RecordingMixin,
    _AsyncPipeWriter,
)


def test_writer_preserves_order_and_owns_its_bytes():
    """A borrowed readback view is copied before it can be reused."""
    wrote = []
    writer = _AsyncPipeWriter(wrote.append)
    buf = bytearray(b"A" * 64)
    writer.write(memoryview(buf))
    buf[:] = b"B" * 64                    # the next capture reuses the buffer
    writer.write(b"C" * 64)
    writer.close()
    assert wrote == [b"A" * 64, b"C" * 64]


def test_writer_waits_for_every_frame_before_close_returns():
    wrote = []

    def slow(frame):
        time.sleep(0.01)
        wrote.append(frame)

    writer = _AsyncPipeWriter(slow)
    for i in range(6):
        writer.write(bytes([i]))
    writer.close()
    assert wrote == [bytes([i]) for i in range(6)]


def test_writer_reraises_an_encoder_failure():
    def dead(frame):
        raise RuntimeError("ffmpeg stopped reading frames")

    writer = _AsyncPipeWriter(dead)
    writer.write(b"x")
    with pytest.raises(RuntimeError, match="stopped reading"):
        writer.close()


def test_writer_can_keep_a_caller_owned_ring_view():
    """The fast-record ring rotates private buffers, so copy=False is safe."""
    wrote = []
    writer = _AsyncPipeWriter(wrote.append)
    buf = bytearray(b"A" * 64)
    writer.write(memoryview(buf), copy=False)
    writer.close()
    assert bytes(wrote[0]) == b"A" * 64


def test_pipe_write_forwards_copy_false_to_a_compatible_writer():
    win = _Window()
    calls = []
    class W:
        def write(self, data, copy=True):
            calls.append((bytes(data), copy))
    win._fast_pipe_writer = W()
    win._pipe_write(b"frame", _copy=False)
    assert calls == [(b"frame", False)]


def test_writer_close_is_idempotent():
    wrote = []
    writer = _AsyncPipeWriter(wrote.append)
    writer.write(b"x")
    writer.close()
    writer.close()
    assert wrote == [b"x"]


class _FakeStdin:
    def __init__(self):
        self.frames = []

    def write(self, data):
        self.frames.append(bytes(data))


class _FakeProc:
    def __init__(self):
        self.stdin = _FakeStdin()


class _Window(RecordingMixin):
    def __init__(self):
        self._fast_pipe_writer = None
        self._fast_pipe_write_avg = 0.0
        self._fast_pipe_write_n = 0
        self._fast_record_pipe_mode = True
        self._fast_record_path = "out.mp4"
        self._ffmpeg_log = None
        self._ffmpeg = _FakeProc()
        self._started = 0

    def _start_fast_pipe_writer(self):
        # Stand in for the thread: the decision is what this test pins.
        self._started += 1
        self._fast_pipe_writer = object()


def test_a_stalled_pipe_turns_the_writer_on_after_a_few_frames():
    win = _Window()
    for _ in range(4):
        win._note_fast_pipe_write(0.009)
    assert win._started == 0               # first frames fill an empty pipe
    win._note_fast_pipe_write(0.009)
    assert win._started == 1


def test_a_fast_pipe_keeps_the_synchronous_path():
    win = _Window()
    for _ in range(50):
        win._note_fast_pipe_write(0.0012)  # macOS-scale write
    assert win._started == 0


def test_fast_record_writes_go_to_the_background_writer():
    win = _Window()
    seen = []
    win._fast_pipe_writer = type("W", (), {"write": lambda self, data: seen.append(bytes(data))})()
    win._pipe_write(b"frame")
    assert seen == [b"frame"]
    assert win._ffmpeg.stdin.frames == []


def test_live_record_writes_stay_synchronous():
    """The live recorder passes its own proc; it must never use the thread."""
    win = _Window()
    seen = []
    win._fast_pipe_writer = type("W", (), {"write": lambda self, data: seen.append(bytes(data))})()
    live = _FakeProc()
    win._pipe_write(b"live", proc=live)
    assert seen == []
    assert live.stdin.frames == [b"live"]
    assert win._fast_pipe_write_n == 0     # adaptive clock is untouched


def test_measure_never_blocks_the_caller_for_long():
    """Rendering proceeds while the writer is busy (the whole point)."""
    release = threading.Event()
    wrote = []

    def blocked(frame):
        release.wait(2.0)
        wrote.append(frame)

    writer = _AsyncPipeWriter(blocked)
    started = time.perf_counter()
    writer.write(b"x")
    writer.write(b"y")                     # queue has room; encoder is busy
    elapsed = time.perf_counter() - started
    assert elapsed < 0.5
    release.set()
    writer.close()
    assert wrote == [b"x", b"y"]
