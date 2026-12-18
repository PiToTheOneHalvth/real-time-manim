# -*- coding: utf-8 -*-
"""12-数字与变量.md 三个样例的完整源码（与页面里的代码块逐字一致）。

跑法：python 12-数字与变量.py <样例名>...
不带参数就渲染全部样例，并拼出页面里的三条样例视频（输出到 assets/RTM output/）。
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
# RTM 特有：TextDecimalNumber 用 Text 渲染数字，不需要 LaTeX；ManimCE 无此类，
# 所以这一条只有 RTM 单边样例（CE 版不生成这条对比片）。
from real_time_manim.animations.text import TextDecimalNumber


def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)


# ===== 样例 1：DecimalNumber —— 数值显示 ===================================
class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #创建一个 RTM 窗口
        win.scene = self   #将名为 “self” 的 manim 窗口，绑定给名为 “win” 的 RTM 窗口
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   #页面标题
        win.play(Write(title), run_time=0.9)   #写出标题

        def row(items, run_time=0.55):
            """依次淡入一组 (数字, 字幕)，停一下再整体淡出，避免上一段残留叠字。"""
            grp = VGroup(*[
                VGroup(mob, Text(text, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3))
                for mob, text in items
            ])
            grp.arrange(RIGHT, buff=1.2).move_to(UP * 0.35)
            for pair in grp:
                win.play(FadeIn(pair), run_time=run_time)
            win.play(Wait(0.75))
            win.play(FadeOut(grp), run_time=0.5)

        # —— 默认 2 位小数 / num_decimal_places 加长 / show_ellipsis 提示被截断 ——
        d1 = DecimalNumber(3.14159)
        d2 = DecimalNumber(3.14159, num_decimal_places=5)
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True)
        row([(d1, "默认 2 位"), (d2, "num_decimal_places=5"), (d3, "show_ellipsis=True")])

        # —— include_sign / group_with_commas：符号与千分位 ——
        d4 = DecimalNumber(3.14, include_sign=True)
        d5 = DecimalNumber(1234567.89, group_with_commas=True)
        d6 = DecimalNumber(1234567.89, group_with_commas=False)
        row([(d4, "include_sign=True"), (d5, "commas=True"), (d6, "commas=False")])

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06, font_size=60)
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02)
        row([(d7, "digit_buff=0.06"), (d8, "unit=pi")])

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text)
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6, color=ORANGE)
        row([(d9, "mob_class=Text"), (d10, "背景框 + stroke + fill")])

        # —— edge_to_fix：改值时固定哪条边（数字不“跳动”）——
        head_edge = Text("edge_to_fix：改值时固定哪条边", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-2.7, 0.9, 0])
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([2.7, 0.9, 0])
        cap_l = Text("edge_to_fix=LEFT（左边固定）", font_size=22, color=GREY_B).next_to(left, DOWN, buff=0.35)
        cap_r = Text("edge_to_fix=RIGHT（右边固定）", font_size=22, color=GREY_B).next_to(right, DOWN, buff=0.35)
        win.play(FadeIn(head_edge), FadeIn(left), FadeIn(right), FadeIn(cap_l), FadeIn(cap_r), run_time=0.9)
        win.play(Wait(0.8))
        left.set_value(100.0)   #方法 “set_value(number)”
        right.set_value(100.0)
        win.play(Wait(1.2))   #看哪条边没动
        win.play(FadeOut(VGroup(head_edge, left, right, cap_l, cap_r)), run_time=0.6)

        # —— get_value / increment_value ——
        head_inc = Text("get_value / increment_value", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        n = DecimalNumber(5, num_decimal_places=0, font_size=72).move_to(UP * 0.4)
        cap_n = Text("get_value() = 5", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeIn(head_inc), FadeIn(n), FadeIn(cap_n), run_time=0.8)
        win.play(Wait(0.8))
        n.increment_value(3)   #方法 “increment_value(delta_t)”
        cap_n2 = Text("increment_value(3) = 8", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n), FadeIn(cap_n2), run_time=0.6)
        win.play(Wait(0.9))
        n.increment_value(-1)
        cap_n3 = Text("increment_value(-1) = 7", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n2), FadeIn(cap_n3), run_time=0.6)
        win.play(Wait(1.4))   #停留看结果
        win.close()   #关闭 RTM 窗口


# ===== 样例 2：Integer —— 整数计数器 =======================================
class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #创建一个 RTM 窗口
        win.scene = self   #将名为 “self” 的 manim 窗口，绑定给名为 “win” 的 RTM 窗口
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   #页面标题
        win.play(Write(title), run_time=0.9)   #写出标题

        # —— 默认 num_decimal_places=0：不带小数点 ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   #参数 “number”
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   #其余参数与 DecimalNumber 通用
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=1.0)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=1.0)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=1.0)

        # —— num_decimal_places 写 0 才是整数版（写 2 会带出小数位）——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   #参数 “num_decimal_places”
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=1.2)

        # —— 配 ValueTracker 做“跳数”：updater 里 set_value ——
        t = ValueTracker(0)   #可动画数值
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   #方法 “set_value”
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker 驱动计数 0 -> 100", counter, buff=0.6)), run_time=1.2)
        win.play(t.animate.set_value(100), run_time=3.2)   #数值动起来，显示跟着变
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.9)   #方法 “get_value()”
        win.play(Wait(1.6))   #停留看结果
        win.close()   #关闭 RTM 窗口


# ===== 样例 3：Variable —— “变量 = 值” =====================================
class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #创建一个 RTM 窗口
        win.scene = self   #将名为 “self” 的 manim 窗口，绑定给名为 “win” 的 RTM 窗口
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   #页面标题
        win.play(Write(title), run_time=0.9)   #写出标题

        # —— 默认：var_type=DecimalNumber、num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.7, 0])   #参数 “var / label”
        c1 = cap('Variable(2.5, "v")', v1, buff=0.35)
        win.play(FadeIn(v1), FadeIn(c1), run_time=0.9)

        # —— num_decimal_places + 公式标签 ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.7, 0])   #参数 “label（LaTeX）/ num_decimal_places”
        c2 = cap("num_decimal_places=4", v2, buff=0.35)
        win.play(FadeIn(v2), FadeIn(c2), run_time=0.9)

        # —— var_type：值换成 Integer 渲染；标签也能直接给 Text ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.7, 0])   #参数 “var_type”
        c3 = cap("var_type=Integer", v3, buff=0.35)
        win.play(FadeIn(v3), FadeIn(c3), run_time=0.9)

        # —— tracker：动画更新显示值 ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=2.0)   #属性 “tracker”：ValueTracker
        c4 = VGroup(
            Text("v1.tracker.animate", font_size=18, color=GREY_B),
            Text("set_value(8.75)", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.08).next_to(v1, DOWN, buff=0.35)
        win.play(FadeOut(c1), FadeIn(c4), run_time=0.7)

        # —— 三个属性：label / value / tracker（统一排在下方，互不叠字）——
        info = VGroup(
            Text("label = %s" % type(v1.label).__name__, font_size=24, color=GREY_B),
            Text("value = %s" % type(v1.value).__name__, font_size=24, color=GREY_B),
            Text("tracker = %s" % type(v1.tracker).__name__, font_size=24, color=GREY_B),
            Text("value.get_value() = %s" % v1.value.get_value(), font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.25).move_to([0, -1.15, 0])
        win.play(FadeIn(info), run_time=1.0)
        win.play(Wait(1.5))   #停留看结果
        win.close()   #关闭 RTM 窗口


# ===== 样例 4：TextDecimalNumber —— 不依赖 LaTeX 的数字（RTM 特有）=========
class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #创建一个 RTM 窗口
        win.scene = self   #将名为 “self” 的 manim 窗口，绑定给名为 “win” 的 RTM 窗口
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   #页面标题
        win.play(Write(title), run_time=0.9)   #写出标题

        # —— number / num_decimal_places：初始值与小数位 ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   #参数 “number”（默认 2 位小数）
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   #参数 “num_decimal_places”
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=1.0)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=1.0)

        # —— font_size / font：字号与字体（都用 Text 渲染，不需要 LaTeX）——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   #参数 “font_size / font”
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=1.0)

        # —— 改值：set_value 立即改，ValueTracker 配 updater 才有动画 ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   #方法 “set_value”
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=1.2)
        win.play(tracker.animate.set_value(9.5), run_time=2.5)   #数字连续变化

        # —— 它其实是个 Text：RTM 特有子类，不依赖 LaTeX ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([3.6, 1.6, 0])
        c5a = Text("RTM 特有：Text 子类，无需 LaTeX", font_size=18, color=GREY_B).next_to(t5, DOWN, buff=0.3)
        c5b = VGroup(
            Text("参数：number / font_size", font_size=15, color=GREY_B),
            Text("font / num_decimal_places", font_size=15, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(c5a, DOWN, buff=0.15)
        win.play(FadeIn(t5), FadeIn(c5a), FadeIn(c5b), run_time=1.2)
        win.play(Wait(1.6))   #停留看结果
        win.close()   #关闭 RTM 窗口


SCENES = [
    ("decimal", DecimalNumberDemo),
    ("integer", IntegerDemo),
    ("variable", VariableDemo),
    ("textdecimal", TextDecimalDemo),   # RTM-only（ManimCE 无 TextDecimalNumber）
]

PAIRS = [
    ("decimal", ["decimal"]),
    ("integer", ["integer"]),
    ("variable", ["variable"]),
    ("textdecimal", ["textdecimal"]),   # RTM-only
]

PAGE = "12-数字与变量"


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
