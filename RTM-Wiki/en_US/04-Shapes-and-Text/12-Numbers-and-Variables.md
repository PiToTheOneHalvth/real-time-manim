# Numbers and variables

Numeric displays, counters, and "variable = value" equation typesetting all live in `mobject/text/numbers.py`. They are often driven by a `ValueTracker` (an animatable number, covered in its own section in the manual) together with `set_value()` updates.

Four classes, one sample each; every sample changes each of that class's **fillable parameters** once.

> **`Integer` and `DecimalNumber` are the same parameters with two different defaults**: `Integer` is just the shortcut version with `num_decimal_places=0`, and every other parameter is shared.
> `show_ellipsis=True` appends a `...` when "the number is truncated by rounding" (e.g. `3.14159` with 2 decimal places → `3.14...`).
>
> **RTM-specific: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — an equivalent display class rendered with `Text`, which **does not need LaTeX**, for scenes that do not depend on TeX.
> It is **not** a replacement for `DecimalNumber`: it has no `unit`/`edge_to_fix` and other parameters, and its constructor parameters are only `number`/`font_size`/`font`/`num_decimal_places`.
> ManimCE 0.21 **does not have** this class; only RTM provides it.

## Parameters

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | initial value (the sample uses `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | decimal places; the sample tries 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | the class that renders the number; the sample switches it to `Text` (no LaTeX needed) |
| `include_sign` | `bool` | `False` | whether positive numbers also show a `+` sign |
| `group_with_commas` | `bool` | `True` | thousands separators (`1,234,567.89`); the sample compares `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | digit-spacing factor (scales with the font size); the sample's `0.02` pulls them clearly apart |
| `show_ellipsis` | `bool` | `False` | append `...` when the number is truncated by rounding |
| `unit` | `str \| None` | `None` | unit suffix (the string goes through LaTeX, the sample uses `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | spacing between the unit and the number; the sample uses `0.02` |
| `include_background_rectangle` | `bool` | `False` | a background rectangle of its own (improves readability in busy scenes) |
| `edge_to_fix` | `array-like` | `LEFT` | which edge stays put when the value changes (left/right aligned, so the number does not "jitter") |
| `font_size` | `float` | `48` | font size |
| `stroke_width` | `float` | `0` | stroke width |
| `fill_opacity` | `float` | `1.0` | opacity |

Methods: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` is a readable and writable attribute. `digit_to_depth` and `show_tractable_zeros`, which appear in some references, **do not exist** in the current source.

#### Sample: cycling through the 13 constructor parameters + three methods

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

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
```

What this code does: it walks through the parameters and methods of `DecimalNumber` one section at a time.

- The top half lays out four numbers first: the default 2 places, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- The next row puts the thousands separator on and off, plus `digit_buff_per_font_unit` and `unit`+`unit_buff_per_font_unit`.
- Then one number is rendered with `mob_class=Text`, and another gets a background rectangle plus stroke and fill.
- Then a separate block compares `edge_to_fix=LEFT` against `RIGHT`: both change from `9.99` to `100.0`, and you can see that the left-aligned one keeps its left edge and the right-aligned one keeps its right edge.
- Finally `get_value()` prints the reading, and `increment_value(3)` / `increment_value(-1)` make the number jump twice in a row.

<video src="assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Note:
>
> - `edge_to_fix` only shows an effect when the **value gets longer or shorter** (`9.99 → 100.0`); when the length does not change, neither edge moves.
> - `set_value`/`increment_value` **change the object immediately**; to animate the change, use a `ValueTracker` with an updater (see the next sample).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `number` | `int` | `0` | initial integer |
| `num_decimal_places` | `int` | `0` | decimal places (the integer version fixes this at 0; the sample puts it side by side with `DecimalNumber(5, num_decimal_places=2)`) |
| Others | — | — | all of `DecimalNumber`'s parameters (the sample uses `font_size`, `color`, `include_sign`) |

Methods: `get_value()` (inherited from `DecimalNumber`).

#### Sample: default / negative / `include_sign` / compared with the decimal version / counting with `ValueTracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)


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
```

What this code does: three blocks demonstrated one after another.

- First three static values: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Then `Integer(5)` and `DecimalNumber(5, num_decimal_places=2)` side by side, showing that the "integer version" is just 0 decimal places.
- Finally a `ValueTracker(0)` wired to `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`, so that `t.animate.set_value(100)` counts the counter up from 0 to 100, and at the end `get_value()` is printed as a reading.

<video src="assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Note: `set_value` expects a number, so inside the updater it is best to round according to what should be displayed (`int(...)`). The updater runs every frame, so do not create new objects inside it, or garbage keeps piling up.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `var` | `int \| float` | required | initial value of the variable |
| `label` | `str \| Tex \| Text \| MathTex` | required | variable name; a string is converted to `MathTex` automatically (the sample gives `"v"` and `r"{a}_{i}"`), and a `Text` can also be passed directly |
| `var_type` | `class` | `DecimalNumber` | the class that renders the value; the sample switches it to `Integer` |
| `num_decimal_places` | `int` | `2` | decimal places; the sample uses `4` |

Returns a `Variable` (a `VGroup`); the attributes `variable.label` (the label), `variable.value` (the value object) and `variable.tracker` (a `ValueTracker`), and `tracker.animate.set_value(x)` updates the displayed value.

#### Sample: default / formula label + places / `var_type=Integer` / `tracker` update / the three attributes

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)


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
```

What this code does: first three "variable = value" pieces side by side.

- `Variable(2.5, "v")`: the default 2 decimal places, with a `MathTex` label.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: a LaTeX label + 4 decimal places.
- `Variable(2024, Text("count"), var_type=Integer)`: the label is given directly as a `Text`, and the value is rendered as an integer.

Then `v1.tracker.animate.set_value(8.75)` animates the value inside the equation, and at the end the types of the three attributes `v1.label` / `v1.value` / `v1.tracker` and `value.get_value()` are printed as readings.

<video src="assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Note: the thing to animate is the **`tracker`** (`v.tracker.animate.set_value(...)`), not `value` — calling `v.value.set_value(...)` directly changes it instantly with no transition. Also, `Variable`'s label string goes through LaTeX, so something like `"{a}_{i}"` can be written directly.

### `TextDecimalNumber` RTM-specific

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `number` | `float` | `0` | initial value (formatted with `f"{number:.Nf}"` and handed to `Text`) |
| `font_size` | `float` | `48` | font size (part of the cache key) |
| `font` | `str` | `"Times New Roman"` | font name (goes through Pango, the sample switches it to `"Arial"`) |
| `num_decimal_places` | `int` | `2` | decimal places; the sample does 2 / 4 / 0 once each |
| `**kwargs` | — | — | the rest is handed to `Text` (such as `color`) |

**ManimCE 0.21 does not have this class** (it only lives in `real_time_manim.animations.text`; this clip therefore has no byte-comparable official ManimCE counterpart, and compatibility shims in other versions may differ in font or parent class — trust the RTM output here). It is a subclass of `Text`, and its method `set_value(number)` reuses the glyphs in the internal `_value_cache`, so changing the value does not re-typeset.

Because what it needs is a string, it **only accepts numbers**; it has none of `DecimalNumber`'s `unit`/`edge_to_fix`/`include_sign` parameters.

#### Sample: `number` / `num_decimal_places` / `font_size`+`font` / driven by a `tracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.animations.text import TextDecimalNumber

def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)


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
```

What this code does: four sections (this is an RTM-only class — ManimCE has no `TextDecimalNumber`, so this section is a one-sided sample).

- First `TextDecimalNumber(3.14159)` (the default 2 places) and `num_decimal_places=4` (two places more).
- Then `font_size=72` and `font="Arial"` are given together, showing that both the font size and the font can be changed and that **no LaTeX is needed**.
- Then a `ValueTracker(0)` is wired to its `set_value`, rolling the number continuously from 0 to 9.5 (internally it swaps cached glyphs rather than recompiling LaTeX, so the roll is very light).
- Finally `12.5` is shown with a note that it is a `Text` subclass needing no LaTeX, and that its parameters are only `number/font_size/font/num_decimal_places`.

<video src="assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Note: it is **not** a replacement for `DecimalNumber` — `DecimalNumber`'s digits go through LaTeX (math font, can write `unit`, can `edge_to_fix`), while this is ordinary text typesetting. To display numbers in an environment without TeX it is a good fit; for a "mathematical flavour" of number, use `DecimalNumber`.

---

See also: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Matrices](13-Matrices.md)
