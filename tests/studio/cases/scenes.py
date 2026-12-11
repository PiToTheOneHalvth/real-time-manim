"""The built-in case scenes.

Small on purpose: each one isolates a different part of the pipeline, so a pack
built from them covers geometry, text, transforms and updaters without needing
the user's own scene.
"""
import numpy as np

from real_time_manim import (
    BLUE, GREY, WHITE, YELLOW, Circle, Create, FadeIn, FadeOut, Scene, Square,
    Text, Transform, VGroup, Wait, Write,
)
from real_time_manim.vulkan_bind import MLWindow


class BasicSquare(Scene):
    """One filled square drawn with Create: the smallest useful frame."""

    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        sq = Square(side_length=3.0, color=BLUE).set_fill(BLUE, 0.6)
        win.play(Create(sq), run_time=1.0)
        win.play(FadeOut(sq), run_time=0.4)
        win.close()


class ShapeGrid(Scene):
    """A grid of mixed shapes: exercises the batch senders."""

    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        shapes = []
        for i in range(36):
            if i % 3 == 0:
                m = Square(side_length=0.8, color=BLUE).set_fill(BLUE, 0.5)
            elif i % 3 == 1:
                m = Circle(radius=0.45, color=YELLOW).set_fill(YELLOW, 0.7)
            else:
                m = Text("rtm", font_size=20, color=WHITE)
            m.move_to([-5.5 + (i % 6) * 2.2, 2.6 - (i // 6) * 1.1, 0])
            shapes.append(m)
        group = VGroup(*shapes)
        win.play(FadeIn(group), run_time=1.0)
        win.play(Wait(0.2), run_time=0.2)
        win.close()


class CaptionScene(Scene):
    """A caption written on: the text path, including the glyph batch."""

    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        title = Text("the same rule, at every scale", font_size=36, color=WHITE)
        title.to_edge([0, 1, 0], buff=0.8)
        win.play(Write(title), run_time=1.2)
        cap = Text("RTM test studio", font_size=24, color=GREY)
        cap.to_edge([0, -1, 0], buff=0.6)
        win.play(FadeIn(cap), run_time=0.6)
        win.close()


class TransformScene(Scene):
    """A transform chain: exercises the timeline and the interpolators."""

    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        a = Square(side_length=2.0, color=BLUE).set_fill(BLUE, 0.5)
        b = Circle(radius=1.1, color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(Create(a), run_time=0.6)
        win.play(Transform(a, b), run_time=1.0)
        win.play(FadeOut(a), run_time=0.4)
        win.close()


class UpdaterScene(Scene):
    """Many updaters: the evaluation path (rotate memo, per-frame dispatch)."""

    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.always_update_mobjects = True
        for i in range(120):
            c = Circle(radius=0.12, color=YELLOW).set_fill(YELLOW, 0.8)
            r = 0.6 + 0.05 * (i % 30)
            ang = i * 0.618 * 2 * np.pi
            c.move_to([r * np.cos(ang), r * np.sin(ang), 0])
            c.add_updater(lambda m, dt: m.rotate(dt * 0.7))
            self.add(c)
        win.play(Wait(1.0), run_time=1.0)
        win.close()
