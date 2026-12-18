# -*- coding: utf-8 -*-
"""`_frame_count` must read the mp4 header instead of decoding every frame."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import real_time_manim.record as record


class _Result:
    def __init__(self, out):
        self.stdout = out


def test_nb_frames_avoids_count_frames_decode(monkeypatch):
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return _Result("240\n")

    monkeypatch.setattr(record.subprocess, "run", fake_run)
    assert record._frame_count("clip.mp4") == 240
    assert len(calls) == 1
    assert "stream=nb_frames" in calls[0]
    assert "-count_frames" not in calls[0]


def test_missing_metadata_falls_back_to_packet_count(monkeypatch):
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        if "stream=nb_frames" in cmd:
            return _Result("N/A\n")
        return _Result("123\n")

    monkeypatch.setattr(record.subprocess, "run", fake_run)
    assert record._frame_count("clip.mkv") == 123
    assert any("-count_packets" in c for c in calls)
    assert not any("-count_frames" in c for c in calls)
