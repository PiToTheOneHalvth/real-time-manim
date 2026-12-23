# -*- coding: utf-8 -*-
"""Full source for the four samples in 12-Numbers-and-Variables.md (identical to the code blocks in the page).

Usage: python 12-Numbers-and-Variables.py <sample names>...
With no arguments it renders every sample and concatenates the page's three sample videos (written to assets/RTM output/).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
OUT = os.path.join(HERE, "final",
                        os.path.splitext(os.path.basename(__file__))[0])
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)))

from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
# RTM-specific: TextDecimalNumber renders numbers with Text and needs no LaTeX; ManimCE has no
# such class, so this sample is RTM-only (the CE version does not produce this comparison clip).
from real_time_manim.animations.text import TextDecimalNumber


def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)


# ===== Sample 1: DecimalNumber —— numeric display =========================
class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.9)   # write the title

        def row(items, run_time=0.55):
            """Fade in one (number, caption) pair at a time, hold, then fade the row out together so nothing overlaps."""
            grp = VGroup(*[
                VGroup(mob, Text(text, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3))
                for mob, text in items
            ])
            grp.arrange(RIGHT, buff=1.2).move_to(UP * 0.35)
            for pair in grp:
                win.play(FadeIn(pair), run_time=run_time)
            win.play(Wait(0.75))
            win.play(FadeOut(grp), run_time=0.5)

        # —— default 2 decimal places / a longer num_decimal_places / show_ellipsis hinting at truncation ——
        d1 = DecimalNumber(3.14159)
        d2 = DecimalNumber(3.14159, num_decimal_places=5)
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True)
        row([(d1, "default 2 places"), (d2, "num_decimal_places=5"), (d3, "show_ellipsis=True")])

        # —— include_sign / group_with_commas: sign and thousands separators ——
        d4 = DecimalNumber(3.14, include_sign=True)
        d5 = DecimalNumber(1234567.89, group_with_commas=True)
        d6 = DecimalNumber(1234567.89, group_with_commas=False)
        row([(d4, "include_sign=True"), (d5, "commas=True"), (d6, "commas=False")])

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.02, font_size=60)
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02)
        row([(d7, "digit_buff=0.02"), (d8, "unit=pi")])

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text)
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6, color=ORANGE)
        row([(d9, "mob_class=Text"), (d10, "bg rect + stroke + fill")])

        # —— edge_to_fix: which edge stays put when the value changes (the number does not "jitter") ——
        head_edge = Text("edge_to_fix: which edge stays fixed", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-2.9, 0.9, 0])
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([2.9, 0.9, 0])
        cap_l = VGroup(
            Text("edge_to_fix=LEFT", font_size=22, color=GREY_B),
            Text("left edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(left, DOWN, buff=0.35)
        cap_r = VGroup(
            Text("edge_to_fix=RIGHT", font_size=22, color=GREY_B),
            Text("right edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(right, DOWN, buff=0.35)
        win.play(FadeIn(head_edge), FadeIn(left), FadeIn(right), FadeIn(cap_l), FadeIn(cap_r), run_time=0.9)
        win.play(Wait(0.8))
        left.set_value(100.0)   # the "set_value(number)" method
        right.set_value(100.0)
        win.play(Wait(1.2))   # see which edge did not move
        win.play(FadeOut(VGroup(head_edge, left, right, cap_l, cap_r)), run_time=0.6)

        # —— get_value / increment_value ——
        head_inc = Text("get_value / increment_value", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        n = DecimalNumber(5, num_decimal_places=0, font_size=72).move_to(UP * 0.4)
        cap_n = Text("get_value() = 5", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeIn(head_inc), FadeIn(n), FadeIn(cap_n), run_time=0.8)
        win.play(Wait(0.8))
        n.increment_value(3)   # the "increment_value(delta_t)" method
        cap_n2 = Text("increment_value(3) = 8", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n), FadeIn(cap_n2), run_time=0.6)
        win.play(Wait(0.9))
        n.increment_value(-1)
        cap_n3 = Text("increment_value(-1) = 7", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n2), FadeIn(cap_n3), run_time=0.6)
        win.play(Wait(1.4))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 2: Integer —— an integer counter =============================
class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.9)   # write the title

        # —— default num_decimal_places=0: no decimal point ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # the "number" parameter
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # the other parameters are shared with DecimalNumber
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=1.0)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=1.0)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=1.0)

        # —— num_decimal_places must be 0 for the integer version (writing 2 brings out decimal places) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # the "num_decimal_places" parameter
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=1.2)

        # —— pair it with a ValueTracker to "count up": set_value inside the updater ——
        t = ValueTracker(0)   # the animatable number
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # the "set_value" method
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=1.2)
        win.play(t.animate.set_value(100), run_time=3.2)   # the number moves and the display follows
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.9)   # the "get_value()" method
        win.play(Wait(1.6))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 3: Variable —— "variable = value" ============================
class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.9)   # write the title

        # —— default: var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.7, 0])   # the "var / label" parameters
        c1 = cap('Variable(2.5, "v")', v1, buff=0.35)
        win.play(FadeIn(v1), FadeIn(c1), run_time=0.9)

        # —— num_decimal_places + a formula label ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.7, 0])   # the "label (LaTeX) / num_decimal_places" parameters
        c2 = cap("num_decimal_places=4", v2, buff=0.35)
        win.play(FadeIn(v2), FadeIn(c2), run_time=0.9)

        # —— var_type: render the value with Integer; the label can also be given as a Text directly ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.7, 0])   # the "var_type" parameter
        c3 = cap("var_type=Integer", v3, buff=0.35)
        win.play(FadeIn(v3), FadeIn(c3), run_time=0.9)

        # —— tracker: animate the displayed value ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=2.0)   # the "tracker" attribute: a ValueTracker
        c4 = VGroup(
            Text("v1.tracker.animate", font_size=18, color=GREY_B),
            Text("set_value(8.75)", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.08).next_to(v1, DOWN, buff=0.35)
        win.play(FadeOut(c1), FadeIn(c4), run_time=0.7)

        # —— the three attributes: label / value / tracker (stacked at the bottom so they never overlap) ——
        info = VGroup(
            Text("label = %s" % type(v1.label).__name__, font_size=24, color=GREY_B),
            Text("value = %s" % type(v1.value).__name__, font_size=24, color=GREY_B),
            Text("tracker = %s" % type(v1.tracker).__name__, font_size=24, color=GREY_B),
            Text("value.get_value() = %s" % v1.value.get_value(), font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.2).move_to([0, -1.45, 0])
        win.play(FadeIn(info), run_time=1.0)
        win.play(Wait(1.5))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 4: TextDecimalNumber —— numbers without LaTeX (RTM-specific) ==
class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.9)   # write the title

        # —— number / num_decimal_places: initial value and decimal places ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # the "number" parameter (default 2 decimal places)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # the "num_decimal_places" parameter
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=1.0)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=1.0)

        # —— font_size / font: font size and font (both rendered with Text, no LaTeX needed) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # the "font_size / font" parameters
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=1.0)

        # —— changing the value: set_value changes it immediately, only a ValueTracker with an updater animates ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # the "set_value" method
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=1.2)
        win.play(tracker.animate.set_value(9.5), run_time=2.5)   # the number changes continuously

        # —— it really is a Text: RTM-only Text subclass, no LaTeX needed ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([3.6, 1.6, 0])
        c5a = Text("RTM-only: Text subclass, no LaTeX", font_size=18, color=GREY_B).next_to(t5, DOWN, buff=0.3)
        c5b = VGroup(
            Text("args: number / font_size", font_size=15, color=GREY_B),
            Text("font / num_decimal_places", font_size=15, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(c5a, DOWN, buff=0.15)
        win.play(FadeIn(t5), FadeIn(c5a), FadeIn(c5b), run_time=1.2)
        win.play(Wait(1.6))   # hold to see the result
        win.close()   # close the RTM window


SCENES = [
    ("decimal", DecimalNumberDemo),
    ("integer", IntegerDemo),
    ("variable", VariableDemo),
    ("textdecimal", TextDecimalDemo),   # RTM-only (ManimCE has no TextDecimalNumber)
]

PAIRS = [
    ("decimal", ["decimal"]),
    ("integer", ["integer"]),
    ("variable", ["variable"]),
    ("textdecimal", ["textdecimal"]),   # RTM-only
]

PAGE = "12-Numbers-and-Variables"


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
            dst = os.path.join(ASSETS, "RTM output", "%s-%s.mp4" % (PAGE, out_name))
            concat(names, dst)
            print("concat ->", dst, os.path.getsize(dst), "bytes")
