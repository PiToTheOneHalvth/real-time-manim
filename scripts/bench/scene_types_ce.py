"""ManimCE side of the RTM-vs-CE speed comparison (separate process)."""
from __future__ import annotations

import os
import sys
import time

import numpy as np
from manim import (
    BLUE, DOWN, GREY, ORIGIN, RED, UP, WHITE, YELLOW,
    Circle, Rotate, Scene, Square, Text, config, tempconfig,
)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "bench", "scene_types", "ce")
# Clip length: `BENCH_SECONDS` (default 4 s = 240 frames at 60 fps).
SECONDS = float(os.environ.get("BENCH_SECONDS", "4"))


def make_vector():
    class Vector(Scene):
        def construct(self):
            self.always_update_mobjects = True
            for i in range(120):
                sq = Square(side_length=0.45, color=BLUE).set_fill(BLUE, 0.55)
                sq.move_to([-6.2 + (i % 20) * 0.66, 2.4 - (i // 20) * 1.05, 0])
                sq.add_updater(lambda m, dt: m.rotate(dt * 0.9))
                self.add(sq)
            title = Text("vector workload", font=os.environ.get("BENCH_FONT", "Cambria"), font_size=34, color=WHITE)
            title.to_corner([-1, 1, 0], buff=0.5)
            cap = Text("120 squares, 20 labels", font=os.environ.get("BENCH_FONT", "Cambria"), font_size=22, color=GREY)
            cap.to_corner([-1, -1, 0], buff=0.5)
            self.add(title, cap)
            self.wait(SECONDS)
    return Vector


def make_heavy():
    class Heavy(Scene):
        def construct(self):
            self.always_update_mobjects = True
            for i in range(800):
                c = Circle(radius=0.06, color=YELLOW).set_fill(YELLOW, 0.8)
                r = 0.35 + 0.028 * (i % 40)
                a = i * 0.618 * 2 * np.pi
                c.move_to([r * np.cos(a), r * np.sin(a), 0])
                c.add_updater(lambda m, dt: m.rotate(dt * 0.7))
                self.add(c)
            cap = Text("800 circles", font=os.environ.get("BENCH_FONT", "Cambria"), font_size=22, color=GREY)
            cap.to_corner([-1, -1, 0], buff=0.5)
            self.add(cap)
            self.wait(SECONDS)
    return Heavy


def make_text():
    class TextLoad(Scene):
        def construct(self):
            self.always_update_mobjects = True
            words = ["the same rule, at every scale",
                     "z_{n+1} = (|x| + i|y|)^2 + c",
                     "magnification  x 128",
                     "c = -1.75250 -0.02400 i"]
            for i in range(10):
                t = Text(words[i % len(words)], font=os.environ.get("BENCH_FONT", "Cambria"), font_size=24,
                         color=WHITE if i % 2 else GREY)
                t.move_to([-5.2 + (i % 2) * 5.2, 3.2 - (i // 2) * 1.4, 0])
                t.add_updater(lambda m, dt: m.shift([0, 0.004 * dt * 60, 0]))
                self.add(t)
            self.wait(SECONDS)
    return TextLoad


def render_ce(cls, name):
    """Render one workload with CE's best settings.

    ``CE_INFLIGHT`` (default 1) is ``config.max_inflight_encoders``: how many
    partial movies may encode concurrently while the scene keeps drawing --
    CE's only tunable that buys wall-clock time.  CE pins its rate factor at 23
    (``scene_file_writer`` hardcodes ``crf=23``), so RTM is measured at
    ``RTM_CRF=23`` to keep the two encodes comparable.
    """
    media = os.path.join(OUT, name)
    os.makedirs(media, exist_ok=True)
    inflight = int(os.environ.get("CE_INFLIGHT", "1"))
    t0 = time.time()
    with tempconfig({
        "pixel_width": 1920,
        "pixel_height": 1080,
        "frame_rate": 60,
        "media_dir": media,
        "output_file": name,
        "format": "mp4",
        "write_to_movie": True,
        "disable_caching": True,
        "preview": False,
        "progress_bar": "none",
        "verbosity": "ERROR",
        "max_inflight_encoders": inflight,
    }):
        cls().render()
    dt = time.time() - t0
    print("[ce] %-8s %.2f s  (%.0f ms/frame, %.0f frames)" % (name, dt, dt / (SECONDS * 60) * 1000, SECONDS * 60))
    return dt


def make_static():
    class StaticHeavy(Scene):
        def construct(self):
            # typical 3b1b frame: a dense static backdrop, one thing moving
            for i in range(1200):
                sq = Square(side_length=0.16, color=BLUE).set_fill(
                    BLUE if i % 3 else YELLOW, 0.55)
                sq.move_to([-6.6 + (i % 40) * 0.335, 3.5 - (i // 40) * 0.31, 0])
                self.add(sq)
            for i in range(8):
                t = Text("label %d" % i, font=os.environ.get("BENCH_FONT", "Cambria"), font_size=22,
                         color=GREY if i % 2 else WHITE)
                t.move_to([-5.6 + (i % 2) * 6.0, 3.1 - (i // 2) * 1.9, 0])
                self.add(t)
            big = Square(side_length=2.4, color=RED).set_fill(RED, 0.5)
            self.add(big)
            self.play(Rotate(big, angle=2 * np.pi, run_time=SECONDS))
    return StaticHeavy


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = {"vector": make_vector, "heavy": make_heavy, "text": make_text,
            "static": make_static}
    for name in ("vector", "heavy", "text", "static"):
        if which not in ("all", name):
            continue
        render_ce(jobs[name](), name)
