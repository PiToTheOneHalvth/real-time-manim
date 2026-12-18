# -*- coding: utf-8 -*-
"""Full source for the samples in 03-Paths-and-Windows.md (identical to the code blocks in the page).

Usage: python 03-Paths-and-Windows.py <clip names>...
With no arguments it renders every clip and concatenates the page's comparison videos.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "final",
                        os.path.splitext(os.path.basename(__file__))[0])
os.makedirs(OUT, exist_ok=True)
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6)))

from real_time_manim import Scene, Text, MathTex, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, RIGHT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene


def arrow_row(left, right, font_size=30, color=GREY_B):
    # left/right stay in Text's code font; the arrow uses MathTex(r"\to"), auto-routed to Typst (no LaTeX needed)
    return VGroup(
        Text(left, font_size=font_size, color=color),
        MathTex(r"\to", font_size=font_size, color=color),
        Text(right, font_size=font_size, color=color),
    ).arrange(RIGHT, buff=0.35)


# ===== Sample: config_to_rtm ===============================================
class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        title = arrow_row("config", "RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            arrow_row("media_dir / video_dir", "out_path = my.mp4"),
            arrow_row("window_size / window_position", "MLWindow(w, h)"),
            arrow_row("fullscreen / force_window", "hidden"),
            arrow_row("preview", "hidden=False"),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)   # lay out the four rows
        self.add(title)   # put the title into the scene
        win.play(Write(title), run_time=1.3)   # write the title
        for row in rows:   # bring the correspondence rows onto the screen one by one
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.9)   # fade in one row
        win.play(Wait(1.6))   # wait for 1.0s
        win.close()   # close the RTM window


SCENES = [
    ("config_to_rtm", ConfigToRtmDemo),
]

OUTPUTS = [
    ("03-Paths-and-Windows-config_to_rtm", ["config_to_rtm"]),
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
        for out_name, names in OUTPUTS:
            dst = os.path.join(ASSETS, "RTM output", out_name + ".mp4")
            concat(names, dst)
            print("concat ->", dst, os.path.getsize(dst), "bytes")
