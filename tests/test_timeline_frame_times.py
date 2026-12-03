"""Regression: a whole-scene schedule writes exactly what ``play()`` writes.

``Timeline.frame_times`` reproduces the play-by-play grid: every play on its
own ``k / fps`` grid, counted with ``ce_frame_count``'s frozen-vs-stepped rule.
Before it existed, ``render_mp4`` / the parallel workers / the preview sampled
ONE global grid over the total duration, so the frame count changed whenever a
play's duration was not a frame multiple (``FadeIn(1.0) + Wait(0.11)``: 67
frames instead of 66, and every later play shifted off its own grid).

Also pins the ``Scene.play`` forwarding shim: with an ``MLWindow`` bound to the
scene, ``self.play`` / ``self.wait`` must reach that window instead of manim's
Cairo renderer.
"""
import pytest

from manim import FadeIn, Scene, Square
from manim import Wait as ManimWait

from real_time_manim.timeline import Timeline, ce_frame_count

FPS = 60


def _timeline(*pairs):
    """A finalized Timeline; ``pairs`` are ``(animation, start)`` tuples."""
    tl = Timeline(None, Scene())
    for anim, start in pairs:
        tl.add(anim, start)
    tl.finalize()
    return tl


def _frozen_wait(duration):
    wait = ManimWait(duration)
    wait.is_static_wait = True            # what resolve_static_wait decides
    return wait


def test_single_play_matches_ce_frame_count():
    anims = [FadeIn(Square(), run_time=1.0), FadeIn(Square(), run_time=0.7)]
    tl = _timeline(*[(anim, 0.0) for anim in anims])
    # one play -> max(run_time) = 1.0 -> exactly what _run_timeline writes
    assert len(tl.frame_times(FPS)) == ce_frame_count(anims, 1.0, FPS)


def test_a_frozen_wait_counts_int_frames():
    tl = _timeline((_frozen_wait(0.11), 0.0))
    assert len(tl.frame_times(FPS)) == 6          # int(0.11 * 60), not ceil


def test_every_play_keeps_its_own_grid():
    first = FadeIn(Square(), run_time=1.0)
    tl = _timeline((first, 0.0), (_frozen_wait(0.11), 1.0))
    times = tl.frame_times(FPS)

    assert len(times) == 60 + 6                   # NOT ceil(1.11 * 60) = 67
    assert times[59] == pytest.approx(59 / 60)
    assert times[60] == pytest.approx(1.0)        # second play starts on its start
    assert times[-1] == pytest.approx(1.0 + 5 / 60)


def test_three_frozen_waits_add_up():
    tl = _timeline(*[(_frozen_wait(0.11), i * 0.11) for i in range(3)])
    times = tl.frame_times(FPS)
    assert len(times) == 18
    assert times[0] == pytest.approx(0.0)
    assert times[6] == pytest.approx(0.11)
    assert times[12] == pytest.approx(0.22)


def test_empty_schedule_still_writes_one_frame():
    tl = Timeline(None, Scene())
    tl.finalize()
    assert tl.frame_times(FPS) == [0.0]


def test_scene_play_and_wait_forward_to_the_bound_window():
    from real_time_manim.window import MLWindow

    scene = Scene()
    calls = []

    class Window:
        def __init__(self):
            self.scene = scene

        def play(self, *args, **kwargs):
            calls.append(kwargs)

    window = Window()
    MLWindow._registry.append(window)
    try:
        scene.play(FadeIn(Square()))
        scene.wait(0.01)                 # Scene.wait -> self.play(Wait(...))
    finally:
        MLWindow._registry.remove(window)

    assert len(calls) == 2, calls
