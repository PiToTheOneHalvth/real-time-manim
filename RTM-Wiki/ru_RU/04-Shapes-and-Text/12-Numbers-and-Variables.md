# Числа и переменные

Числовые дисплеи, счётчики и набор уравнений «переменная = значение» находятся в `mobject/text/numbers.py`. Часто они управляются `ValueTracker` (анимируемым числом, описанным в отдельном разделе руководства) вместе с обновлениями через `set_value()`.

Четыре класса, по одному примеру на каждый; каждый пример один раз меняет каждый из заполняемых параметров этого класса.

> **`Integer` и `DecimalNumber` — это одни и те же параметры с двумя разными значениями по умолчанию**: `Integer` — просто сокращённая версия с `num_decimal_places=0`, а все остальные параметры общие.
> `show_ellipsis=True` добавляет `...`, когда «число усекается округлением» (например, `3.14159` с 2 знаками после запятой → `3.14...`).
>
> **Особенность RTM: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — эквивалентный класс отображения, отрисовываемый через `Text`, который **не требует LaTeX**, для сцен, не зависящих от TeX.
> Он **не является заменой** `DecimalNumber`: у него нет `unit`/`edge_to_fix` и других параметров, а параметры конструктора — только `number`/`font_size`/`font`/`num_decimal_places`.
> В ManimCE 0.21 **этого класса нет**; его предоставляет только RTM.

## Параметры

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | начальное значение (в примере используются `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | количество знаков после запятой; в примере пробуются 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | класс, который отрисовывает число; в примере он переключается на `Text` (LaTeX не нужен) |
| `include_sign` | `bool` | `False` | показывать ли у положительных чисел также знак `+` |
| `group_with_commas` | `bool` | `True` | разделители тысяч (`1,234,567.89`); в примере сравниваются `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | коэффициент межцифрового интервала (масштабируется с размером шрифта); значение `0.06` в примере заметно раздвигает цифры |
| `show_ellipsis` | `bool` | `False` | добавлять `...`, когда число усекается округлением |
| `unit` | `str \| None` | `None` | суффикс единицы (строка проходит через LaTeX, в примере используется `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | интервал между единицей и числом; в примере используется `0.02` |
| `include_background_rectangle` | `bool` | `False` | собственный фоновый прямоугольник (улучшает читаемость в насыщенных сценах) |
| `edge_to_fix` | `array-like` | `LEFT` | какой край остаётся на месте при изменении значения (выравнивание по левому/правому краю, чтобы число не «дрожало») |
| `font_size` | `float` | `48` | размер шрифта |
| `stroke_width` | `float` | `0` | ширина обводки |
| `fill_opacity` | `float` | `1.0` | непрозрачность |

Методы: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` — читаемый и записываемый атрибут. `digit_to_depth` и `show_tractable_zeros`, которые встречаются в некоторых справочниках, **отсутствуют** в текущем исходном коде.

#### Пример: перебор 13 параметров конструктора + три метода

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок
        caps = VGroup()   # каждая подпись в этом разделе: исчезает вместе с числами при смене раздела, чтобы ничего не перекрывалось
        def c(text, mob, buff=0.3):
            m = cap(text, mob, buff)
            caps.add(m)
            return m

        # —— по умолчанию 2 знака после запятой / большее num_decimal_places / show_ellipsis с намёком на усечение ——
        d1 = DecimalNumber(3.14159).move_to([-5.2, 2.0, 0])   # параметр "number"
        d2 = DecimalNumber(3.14159, num_decimal_places=5).move_to([-2.2, 2.0, 0])   # параметр "num_decimal_places"
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True).move_to([1.2, 2.0, 0])   # параметр "show_ellipsis"
        win.play(Write(d1), FadeIn(c("default 2 places", d1)), run_time=0.5)
        win.play(Write(d2), FadeIn(c("num_decimal_places=5", d2)), run_time=0.5)
        win.play(Write(d3), FadeIn(c("show_ellipsis=True", d3)), run_time=0.5)

        # —— include_sign / group_with_commas: знак и разделители тысяч ——
        d4 = DecimalNumber(3.14, include_sign=True).move_to([-5.2, 0.6, 0])   # параметр "include_sign"
        d5 = DecimalNumber(1234567.89, group_with_commas=True).move_to([-2.0, 0.6, 0])   # параметр "group_with_commas=True"
        d6 = DecimalNumber(1234567.89, group_with_commas=False).move_to([2.0, 0.6, 0])
        win.play(Write(d4), FadeIn(c("include_sign=True", d4)), run_time=0.5)
        win.play(Write(d5), FadeIn(c("commas=True", d5)), run_time=0.5)
        win.play(Write(d6), FadeIn(c("commas=False", d6)), run_time=0.5)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06,
                           font_size=60).move_to([-5.0, -1.0, 0])   # параметры "digit_buff_per_font_unit / font_size"
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02).move_to([-1.6, -1.0, 0])   # параметры "unit / unit_buff_per_font_unit"
        win.play(Write(d7), FadeIn(c("digit_buff=0.06", d7)), run_time=0.5)
        win.play(Write(d8), FadeIn(c("unit=pi", d8)), run_time=0.5)

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text).move_to([2.0, -1.0, 0])   # параметр "mob_class"
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6,
                            color=ORANGE).move_to([4.6, -1.0, 0])   # параметры "include_background_rectangle / stroke_width / fill_opacity"
        win.play(Write(d9), FadeIn(c("mob_class=Text", d9)), run_time=0.5)
        win.play(Write(d10), FadeIn(c("bg rect + stroke + fill", d10)), run_time=0.5)
        win.play(FadeOut(VGroup(d1, d2, d3, d4, d5, d6, d7, d8, d9, d10)), FadeOut(caps), run_time=0.4)

        # —— edge_to_fix: какой край остаётся на месте при изменении значения (число не "дрожит") ——
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-3.2, 1.4, 0])   # параметр "edge_to_fix=LEFT"
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([1.6, 1.4, 0]).align_to([1.6, 0, 0], RIGHT)
        win.play(Write(left), Write(right),
                 FadeIn(cap("edge_to_fix=LEFT", left)), FadeIn(cap("edge_to_fix=RIGHT", right)), run_time=0.6)
        left.set_value(100.0)   # метод "set_value(number)"
        right.set_value(100.0)
        win.play(Write(left), Write(right), run_time=0.6)   # посмотреть, какой край не сдвинулся

        # —— get_value / increment_value ——
        n = DecimalNumber(5, num_decimal_places=0, font_size=60).move_to([-1.0, -1.6, 0])
        c7 = cap("get_value()=%s" % n.get_value(), n)
        win.play(FadeIn(n), FadeIn(c7), run_time=0.5)   # метод "get_value()"
        n.increment_value(3)   # метод "increment_value(delta_t)"
        c7.become(cap("increment_value(3) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        n.increment_value(-1)
        c7.become(cap("increment_value(-1) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: Integer —— целочисленный счётчик =========================
```

«Что делает этот код»: он по одному разделу проходит по параметрам и методам `DecimalNumber`.

- В верхней половине сначала выводятся четыре числа: значение по умолчанию с 2 знаками, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- В следующем ряду разделитель тысяч включается и выключается, а также показаны `digit_buff_per_font_unit` и `unit`+`unit_buff_per_font_unit`.
- Затем одно число отрисовывается с `mob_class=Text`, а другое получает фоновый прямоугольник, обводку и заливку.
- Затем отдельный блок сравнивает `edge_to_fix=LEFT` с `RIGHT`: оба меняются с `9.99` на `100.0`, и видно, что выровненное по левому краю число сохраняет левый край, а по правому — правый.
- Наконец, `get_value()` выводит показание, а `increment_value(3)` / `increment_value(-1)` заставляют число скакнуть дважды подряд.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Примечание:
>
> - `edge_to_fix` даёт эффект только когда **значение становится длиннее или короче** (`9.99 → 100.0`); если длина не меняется, ни один край не сдвигается.
> - `set_value`/`increment_value` **немедленно изменяют объект**; чтобы анимировать изменение, используйте `ValueTracker` с updater (см. следующий пример).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `number` | `int` | `0` | начальное целое число |
| `num_decimal_places` | `int` | `0` | количество знаков после запятой (в целочисленной версии фиксировано на 0; в примере оно стоит рядом с `DecimalNumber(5, num_decimal_places=2)`) |
| Others | — | — | все параметры `DecimalNumber` (в примере используются `font_size`, `color`, `include_sign`) |

Методы: `get_value()` (наследуется от `DecimalNumber`).

#### Пример: значение по умолчанию / отрицательное / `include_sign` / сравнение с десятичной версией / счёт с `ValueTracker`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— по умолчанию num_decimal_places=0: без десятичной точки ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # параметр "number"
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # остальные параметры общие с DecimalNumber
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=0.5)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=0.5)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=0.5)

        # —— для целочисленной версии num_decimal_places должен быть 0 (если указать 2, появятся десятичные знаки) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # параметр "num_decimal_places"
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=0.6)

        # —— в паре с ValueTracker для "счёта вверх": set_value внутри updater ——
        t = ValueTracker(0)   # анимируемое число
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # метод "set_value"
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=0.6)
        win.play(t.animate.set_value(100), run_time=2.0)   # число движется, и отображение следует за ним
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.4)   # метод "get_value()"
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: Variable —— "переменная = значение" ============================
```

«Что делает этот код»: три блока, демонстрируемые один за другим.

- Сначала три статических значения: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Затем `Integer(5)` и `DecimalNumber(5, num_decimal_places=2)` рядом, показывая, что «целочисленная версия» — это просто 0 знаков после запятой.
- Наконец, `ValueTracker(0)` подключён к `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`, так что `t.animate.set_value(100)` считает счётчик от 0 до 100, а в конце выводится `get_value()` как показание.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Примечание: `set_value` ожидает число, поэтому внутри updater лучше округлять в соответствии с тем, что должно отображаться (`int(...)`). Updater выполняется каждый кадр, поэтому не создавайте внутри него новые объекты, иначе мусор будет накапливаться.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `var` | `int \| float` | обязательный | начальное значение переменной |
| `label` | `str \| Tex \| Text \| MathTex` | обязательный | имя переменной; строка автоматически преобразуется в `MathTex` (в примере заданы `"v"` и `r"{a}_{i}"`), также можно передать `Text` напрямую |
| `var_type` | `class` | `DecimalNumber` | класс, который отрисовывает значение; в примере переключается на `Integer` |
| `num_decimal_places` | `int` | `2` | количество знаков после запятой; в примере используется `4` |

Возвращает `Variable` (это `VGroup`); атрибуты `variable.label` (подпись), `variable.value` (объект значения) и `variable.tracker` (`ValueTracker`), а `tracker.animate.set_value(x)` обновляет отображаемое значение.

#### Пример: по умолчанию / формульная подпись + знаки / `var_type=Integer` / обновление `tracker` / три атрибута

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— по умолчанию: var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.6, 0])   # параметры "var / label"
        win.play(Write(v1), FadeIn(cap('Variable(2.5, "v")', v1)), run_time=0.6)

        # —— num_decimal_places + формульная подпись ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.6, 0])   # параметры "label (LaTeX) / num_decimal_places"
        win.play(Write(v2), FadeIn(cap("num_decimal_places=4", v2)), run_time=0.6)

        # —— var_type: отрисовать значение через Integer; подпись также можно передать напрямую как Text ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.6, 0])   # параметр "var_type"
        win.play(Write(v3), FadeIn(cap("var_type=Integer", v3)), run_time=0.6)

        # —— tracker: анимировать отображаемое значение ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=1.2)   # атрибут "tracker": ValueTracker
        win.play(FadeIn(cap("v1.tracker.animate.set_value(8.75)", v1)), run_time=0.5)

        # —— три атрибута: label / value / tracker ——
        info = VGroup(cap("label=%s" % type(v1.label).__name__, v1, buff=1.0),
                      cap("value=%s" % type(v1.value).__name__, v1, buff=1.5),
                      cap("tracker=%s" % type(v1.tracker).__name__, v1, buff=2.0))
        win.play(FadeIn(info), run_time=0.6)
        win.play(FadeIn(cap("value.get_value()=%s" % v1.value.get_value(), v1, buff=2.5)), run_time=0.5)
        win.play(Wait(0.5))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: TextDecimalNumber —— числа без LaTeX (особенность RTM) ==
```

«Что делает этот код»: сначала три элемента «переменная = значение» рядом.

- `Variable(2.5, "v")`: по умолчанию 2 знака после запятой, с подписью `MathTex`.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: подпись LaTeX + 4 знака после запятой.
- `Variable(2024, Text("count"), var_type=Integer)`: подпись задана напрямую как `Text`, а значение отрисовывается как целое число.

Затем `v1.tracker.animate.set_value(8.75)` анимирует значение внутри уравнения, а в конце выводятся типы трёх атрибутов `v1.label` / `v1.value` / `v1.tracker` и `value.get_value()` как показания.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Примечание: анимировать нужно **`tracker`** (`v.tracker.animate.set_value(...)`), а не `value` — прямой вызов `v.value.set_value(...)` меняет его мгновенно, без перехода. Кроме того, строка подписи `Variable` проходит через LaTeX, поэтому нечто вроде `"{a}_{i}"` можно записывать напрямую.

### `TextDecimalNumber` — особенность RTM

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `number` | `float` | `0` | начальное значение (форматируется через `f"{number:.Nf}"` и передаётся в `Text`) |
| `font_size` | `float` | `48` | размер шрифта (часть ключа кэша) |
| `font` | `str` | `"Times New Roman"` | имя шрифта (проходит через Pango, в примере переключается на `"Arial"`) |
| `num_decimal_places` | `int` | `2` | количество знаков после запятой; в примере по одному разу используются 2 / 4 / 0 |
| `**kwargs` | — | — | остальное передаётся в `Text` (например, `color`) |

**В ManimCE 0.21 этого класса нет** (он есть только в `real_time_manim.animations.text`). Это подкласс `Text`, и его метод `set_value(number)` повторно использует глифы во внутреннем `_value_cache`, поэтому изменение значения не требует повторного набора.

Поскольку ему нужна строка, он **принимает только числа**; у него нет параметров `unit`/`edge_to_fix`/`include_sign` из `DecimalNumber`.

#### Пример: `number` / `num_decimal_places` / `font_size`+`font` / управление через `tracker` / родительский класс

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— number / num_decimal_places: начальное значение и количество знаков после запятой ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # параметр "number" (по умолчанию 2 знака после запятой)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # параметр "num_decimal_places"
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=0.5)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=0.5)

        # —— font_size / font: размер шрифта и шрифт (оба отрисовываются через Text, LaTeX не нужен) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # параметры "font_size / font"
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=0.5)

        # —— изменение значения: set_value меняет его сразу, анимирует только ValueTracker с updater ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # метод "set_value"
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=0.6)
        win.play(tracker.animate.set_value(9.5), run_time=1.6)   # число меняется непрерывно

        # —— это действительно Text: работают все атрибуты Text ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([4.4, 1.6, 0])
        win.play(FadeIn(t5), FadeIn(cap("parent = %s" % type(t5).__mro__[1].__name__, t5)), run_time=0.6)
        win.play(FadeIn(cap("accepts only number/font_size/font/num_decimal_places", t5, buff=0.8, size=16)), run_time=0.5)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: четыре раздела.

- Сначала `TextDecimalNumber(3.14159)` (по умолчанию 2 знака) и `num_decimal_places=4` (на два знака больше).
- Затем вместе задаются `font_size=72` и `font="Arial"`, показывая, что можно менять и размер шрифта, и шрифт, и что **LaTeX не нужен**.
- Затем `ValueTracker(0)` подключается к его `set_value`, непрерывно прокручивая число от 0 до 9.5 (внутри он подменяет кэшированные глифы вместо повторной компиляции LaTeX, поэтому прокрутка очень лёгкая).
- Наконец, на экран выводится имя родительского класса с подписью «accepts only `number/font_size/font/num_decimal_places`».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Примечание: это **не** замена `DecimalNumber` — цифры `DecimalNumber` проходят через LaTeX (математический шрифт, можно писать `unit`, можно `edge_to_fix`), тогда как здесь используется обычный текстовый набор. Для отображения чисел в среде без TeX это хороший вариант; для «математического вида» числа используйте `DecimalNumber`.

---

См. также: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Матрицы](13-Matrices.md)