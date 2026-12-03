# -*- coding: utf-8 -*-
"""A cold seek must not let an ended animation's finish() win over a running one."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Animation as ManimAnimation, VMobject  # noqa: E402

from real_time_manim.timeline import Timeline  # noqa: E402


class _Scene:
    def __init__(self):
        self.mobjects = []
        self.foreground_mobjects = []


class _Shared:
    value = None


class _Writer(ManimAnimation):
    """Writes a shared value from interpolate_mobject (like a camera write)."""

    def __init__(self, shared, value, run_time):
        super().__init__(VMobject(), run_time=run_time)
        self.shared = shared
        self.value = value

    def interpolate_mobject(self, alpha):
        self.shared.value = self.value


def test_cold_seek_keeps_the_running_entry_after_finish():
    shared = _Shared()
    tl = Timeline(window=object(), scene=_Scene())
    tl.add(_Writer(shared, "ended", 1.0), 0.0)
    tl.add(_Writer(shared, "running", 2.0), 0.5)
    tl.finalize()
    tl.finish_hooks = True
    tl.evaluate(1.5, drive=False)
    assert shared.value == "running"
