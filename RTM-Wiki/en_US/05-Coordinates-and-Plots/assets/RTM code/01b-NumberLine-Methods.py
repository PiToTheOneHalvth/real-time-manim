# -*- coding: utf-8 -*-
"""Full source for the three samples in 01b-NumberLine-Methods.md (identical to the code blocks in the page).

Usage: python 01b-NumberLine-Methods.py <scene names>...
With no arguments it renders every scene and concatenates the page's three videos.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "final",
                        os.path.splitext(os.path.basename(__file__))[0])
ASSETS = os.path.dirname(HERE)
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)))

from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene


# ===== Sample 1: n2p / p2n two-way conversion =============================
class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10).shift(UP * 0.5)   # half-unit-step number line with room below for captions
        line.add_numbers(x_values=[-2, 0, 2])   # only label -2/0/2
        legend = Text("n2p: value -> point      p2n: point -> value", font_size=24,
                      color=GREY_B).next_to(title, DOWN, buff=0.3)   # both directions explained
        win.play(Create(line), FadeIn(legend), run_time=1.5)   # draw the number line and the two-way legend

        # fixed bottom step caption and readout, so they never overlap the moving callouts
        step = Text("n2p(1.5): value 1.5 -> red dot on the line", font_size=24,
                    color=YELLOW).to_edge(DOWN, buff=1.45)
        readout = Text("p2n(red point) = %.2f" % line.p2n(line.n2p(1.5)),
                       font_size=28, color=GREEN).next_to(step, UP, buff=0.35)

        # —— (1) n2p(1.5): value -> scene point ——
        red = Dot(line.n2p(1.5), color=RED, radius=0.1)   # "n2p": value 1.5 -> scene point
        tag1 = Text("n2p(1.5)", font_size=24, color=RED).next_to(red, UP, buff=1.05)
        arrow1 = Arrow(tag1.get_bottom(), red.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)   # arrow points at the red dot
        callout1 = VGroup(tag1, arrow1)
        win.play(FadeIn(red), FadeIn(callout1), FadeIn(step), FadeIn(readout), run_time=0.9)
        win.play(Wait(1.4))   # hold 1.4s to read the n2p result and the p2n read-back

        # —— (2) n2p(-1.5): move the red dot to the point for -1.5, then read it back with p2n ——
        dest = Dot(line.n2p(-1.5))
        tag2 = Text("n2p(-1.5)", font_size=24, color=RED).next_to(dest, UP, buff=1.05)
        arrow2 = Arrow(tag2.get_bottom(), dest.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)
        callout2 = VGroup(tag2, arrow2)
        step_move = Text("n2p(-1.5): value -1.5 -> red dot moves", font_size=24,
                         color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_move)
        win.play(FadeOut(callout1), FadeOut(readout),
                 red.animate.move_to(line.n2p(-1.5)), run_time=1.7)   # move the red dot to -1.5
        readout2 = Text("p2n(red point) = %.2f" % line.p2n(red.get_center()),
                        font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        step_inv = Text("p2n(red point) = %.2f: point -> value (inverse of n2p)"
                        % line.p2n(red.get_center()), font_size=24,
                        color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_inv)
        win.play(FadeIn(callout2), FadeIn(readout2), run_time=0.8)   # new callout and read-out
        win.play(Wait(1.4))   # hold 1.4s to see the read-back result -1.50

        # —— (3) line @ 3: sugar equivalent to n2p(3) ——
        yel = Dot(line @ 3, color=YELLOW, radius=0.1)   # the "@" form: equivalent to n2p(3)
        tag3 = Text("line @ 3 == n2p(3)", font_size=24, color=YELLOW)
        tag3.next_to(yel, UP, buff=1.0)
        arrow3 = Arrow(tag3.get_bottom(), yel.get_top() + UP * 0.06, buff=0.05,
                       color=YELLOW, stroke_width=4, tip_length=0.18)
        step_at = Text("line @ 3 == n2p(3): value 3 -> yellow dot", font_size=24,
                       color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_at)
        win.play(FadeIn(yel), FadeIn(tag3), FadeIn(arrow3), run_time=0.9)
        win.play(Wait(1.6))   # wait for 0.6 s
        win.close()   # close the RTM window

# ===== Sample 2: add_numbers / add_labels =================================
class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # half-unit-step number line
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": label only the given values, keeping one decimal place
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": replace values with arbitrary text labels
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # method description label
        win.play(Create(line), run_time=1.5)   # draw the number line
        win.play(FadeIn(lab), run_time=0.9)   # the label fades in
        win.play(Wait(1.6))   # wait for 0.6 s
        win.close()   # close the RTM window


# ===== Sample 3: tick methods and rotate-about-a-value ====================
class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False).shift(UP * 0.5)   # no ticks at first; lift it to leave room to rotate
        line.add_ticks()   # "add_ticks": fill in the ticks afterwards from x_range
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": grab all ticks and recolor them at once
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B)   # method description label
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": the on-screen length of 1 value unit
                    font_size=26, color=GREEN)
        labels = VGroup(lab1, lab2).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.85)   # fixed at the bottom, clear of the rotating line
        win.play(Create(line), run_time=1.5)   # draw the number line (including the added yellow ticks)
        win.play(FadeIn(labels), run_time=0.9)   # the two label lines fade in
        win.play(Wait(0.9))   # pause to look at the tick color
        win.play(line.animate(run_time=1.7).rotate(0.5, about_point=line.n2p(0)))   # rotate the whole axis about the point for the value 0
        win.play(Wait(1.6))   # wait for 0.6 s
        win.close()   # close the RTM window


SCENES = [
    ("01b-NumberLine-Methods-n2p_p2n", N2PP2NDemo),
    ("01b-NumberLine-Methods-addnumbers", AddNumbersLabelsDemo),
    ("01b-NumberLine-Methods-ticks", TicksRotateDemo),
]

PAIRS = [
    ("01b-NumberLine-Methods-n2p_p2n", ["01b-NumberLine-Methods-n2p_p2n"]),
    ("01b-NumberLine-Methods-addnumbers", ["01b-NumberLine-Methods-addnumbers"]),
    ("01b-NumberLine-Methods-ticks", ["01b-NumberLine-Methods-ticks"]),
]


def concat(names, dst):
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    lst = os.path.join(HERE, "concat.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        for n in names:
            fh.write("file '%s'\n" % os.path.join(OUT, n + ".mp4"))
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", lst, "-c", "copy", dst],
        check=True)
    return dst


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for name, cls in SCENES:
        if only and name not in only:
            continue
        print("=" * 30, name)
        try:
            fast_record_scene(cls, out_path=os.path.join(OUT, name + ".mp4"),
                              verbose=True)
        except Exception:
            import traceback
            traceback.print_exc()

    if not only:
        for out_name, names in PAIRS:
            dst = os.path.join(ASSETS, "RTM output", out_name + ".mp4")
            concat(names, dst)
            print("concat ->", dst, os.path.getsize(dst), "bytes")
