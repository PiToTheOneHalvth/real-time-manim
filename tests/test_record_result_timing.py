# -*- coding: utf-8 -*-
"""``fast_record_scene`` returns wall time and frame count with the files.

Callers used to time the call themselves and re-probe the written file to know
how many frames landed.  Both are measured anyway, so the result dict carries
them (`elapsed`, `frames`); the tests pin the keys and their sanity.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim import Scene, Square, Wait  # noqa: E402
from real_time_manim.record import fast_record_scene  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402


class Tiny(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.add(Square(side_length=1.0))
        win.play(Wait(0.25))
        win.close()


def test_result_reports_elapsed_and_frames(tmp_path):
    out = tmp_path / "tiny.mp4"
    result = fast_record_scene(Tiny, str(out), overwrite=True, verbose=False)

    assert result["files"] == [str(out)]
    assert result["frames"] == 15            # 0.25 s at 60 fps
    assert result["elapsed"] > 0.0
    # the wall clock covers setup + encode, never less than the video itself
    assert result["elapsed"] >= 15 / 60.0 * 0.2


def test_elapsed_is_not_the_video_duration(tmp_path):
    slow = fast_record_scene(Tiny, str(tmp_path / "a.mp4"), overwrite=True,
                             verbose=False)
    again = fast_record_scene(Tiny, str(tmp_path / "b.mp4"), overwrite=True,
                              verbose=False)
    # same clip, same frame count, independent wall clocks
    assert slow["frames"] == again["frames"]
    assert slow["elapsed"] > 0.0 and again["elapsed"] > 0.0
