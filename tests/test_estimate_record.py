# -*- coding: utf-8 -*-
"""``estimate_record``: frames and a wall-clock guess before rendering.

The estimate prepares the scene once (the probe a ``jobs=N`` split already
pays), samples one contiguous block of frames mid-clip and encodes the sample,
then models the wall clock.  It reports the measured evaluation / drawing /
encoding costs so a caller can see which half dominates.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim import Scene, Square, Wait  # noqa: E402
from real_time_manim.estimate import estimate_record  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402


class Tiny(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.add(Square(side_length=1.0))
        win.play(Wait(0.25))
        win.close()


def test_estimate_reports_frames_and_costs():
    info = estimate_record(Tiny)
    assert info["frames"] == 15                 # 0.25 s at 60 fps
    assert info["seconds"] > 0.0
    assert info["construct_s"] >= 0.0
    for key in ("eval_ms", "draw_ms", "encode_ms"):
        assert info[key] >= 0.0, key
    # the per-frame model is at least the render half
    assert info["seconds"] >= info["eval_ms"] * info["frames"] / 1000.0


def test_the_split_estimate_carries_the_worker_count():
    info = estimate_record(Tiny, workers=4)
    assert info["workers"] == 4
    # a lower bound: evaluation is repeated by every worker, drawing splits
    assert info["seconds_parallel"] > 0.0
    assert info["seconds_parallel"] >= info["eval_ms"] * info["frames"] / 1000.0


def test_fps_changes_the_frame_count():
    # a lone Wait is CE's frozen frame: int(duration * fps), not round()
    assert estimate_record(Tiny, fps=30)["frames"] == 7
    assert estimate_record(Tiny, fps=120)["frames"] == 30
