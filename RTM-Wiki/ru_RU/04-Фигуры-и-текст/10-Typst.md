# Typst

RTM имеет встроенный путь рендеринга через **Typst**: можно набирать формулы и текст без установки LaTeX. Три примера — это `Typst` (вёрстка целого блока содержимого), `TypstMath` (запись только математического выражения) и **автоматическая маршрутизация** `MathTex` (пишите LaTeX как обычно, а внутри он преобразуется в вёрстку Typst).

> **Только для RTM**: `Typst` / `TypstMath` — это классы вёрстки RTM; в ManimCE 0.21 **нет** `TypstMath`, поэтому все три примера в этом разделе — **только рендеры RTM** (аналога в ManimCE нет).
>
> **Первый рендер ждёт компилятор**: при холодном кэше компиляция Typst (или запасного LaTeX) занимает от нескольких сотен миллисекунд до одной-двух секунд; при видимом окне RTM показывает небольшое уведомление «compiling formula» (см. [Быстрый старт](../00-Начало-работы/02-Быстрый-старт.md)); это не зависание.

## Параметры

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `typst_code` | `str` | обязательный | исходный код Typst; математика заключается в `$...$` (например, `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 40 / 36 |
| `typst_preamble` | `str` | `""` | **определения, добавляемые перед** исходным кодом (`#set`, `#let` и т. п.); в примере с его помощью задаётся размер текста |
| `color` | `ManimColor \| None` | `None` | общий цвет; в примере используется `TEAL` |
| `stroke_width` | `float \| None` | `None` | толщина обводки; в примере используется `1` |
| `font_paths` | `list \| None` | `None` | дополнительные каталоги шрифтов (для пользовательских шрифтов) |
| `track_baselines` | `bool` | `False` | раскладывать ли по базовым линиям (полезно для многострочного текста) |
| `should_center` | `bool` | `True` | центрировать ли результат в начале координат; `False` в примере сохраняет исходное положение |
| `height` | `float \| None` | `None` | масштабировать до заданной высоты (альтернатива `font_size`) |

#### Пример: размер шрифта / цвет и обводка / preamble / без центрирования + height

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— по умолчанию: font_size=48, по центру; синтаксис Typst ($...$ содержит математику) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # параметр "typst_code / font_size"
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: общий цвет и обводка ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # параметры "color / stroke_width"
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: добавить определения перед всем блоком (здесь определяется цвет) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # параметр "typst_preamble"
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: без центрирования, масштаб по высоте ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # параметры "should_center / height"
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: TypstMath —— запись только математического выражения =============
```

Что делает этот код: четыре объекта `Typst`, каждый демонстрирует одну группу параметров.

- Первый — простейший текст Typst (`$pi r^2$` — это математика).
- Во втором добавлены `color=TEAL` и `stroke_width=1`.
- В третьем с помощью `typst_preamble` сначала записывается `#set text(size: 12pt)`, благодаря чему в теле начинает работать `#text(fill: hot)[hot]`.
- Справа вверху заданы `should_center=False` и `height=1.2`, поэтому показывается только масштабированный результат без возврата в начало координат.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> Примечание: математика Typst заключается в `$...$` (в отличие от LaTeX, где `$` нужно записывать в строке парами), а то, что определяется через `#let` (например, цвета), должно идти в `typst_preamble` или перед телом; если заданы и `height`, и `font_size`, побеждает `height`.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `math_expression` | `str` | обязательный | записывается только математическое выражение (внутри оно оборачивается в `$ ... $`); в примере используются `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` |
| `**kwargs` | `Any` | — | передаются в `Typst` (`font_size` / `color` / `stroke_width` …); в примере задан `color=ORANGE` |

#### Пример: сумма / интеграл / матрица / квадратный корень

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— по умолчанию: выражение записывается напрямую (оно автоматически оборачивается в $ ... $) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # параметр "math_expression"
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— остальные параметры передаются в Typst: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # параметр "**kwargs (color)"
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— дроби / квадратные корни / матрицы ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: автоматическая маршрутизация —— MathTex под RTM идёт через Typst =
```

Что делает этот код:

- Сверху — формула суммы (размер по умолчанию 44).
- В середине — определённый интеграл с `color=ORANGE` (переданные параметры).
- В нижнем ряду слева `mat(1, 2; 3, 4)` набирает матрицу, а справа `sqrt(2) approx 1.414`, демонстрируя синтаксис математических функций Typst (`mat` / `sqrt` / `integral` / `approx`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> Примечание: синтаксис математики Typst отличается от LaTeX (`sqrt(x)`, а не `\sqrt{x}`, дроби как `a/b`, матрицы как `mat(...)`); внутри `TypstMath` **не** пишите `$` самостоятельно, иначе получится два вложенных слоя.

### Автоматическая маршрутизация: `MathTex` пишет LaTeX как обычно

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # под RTM внутри преобразуется в вёрстку Typst
```

| Элемент | Описание |
| --- | --- |
| `MathTex` | записывается так же, как LaTeX (`\frac`, `\sqrt`…), а RTM внутри **преобразует это в Typst**, поэтому локально установка LaTeX не нужна |
| Интерфейс частей | раскрашивание / получение частей `MathTex` (`set_color_by_tex`, `get_part_by_tex` и т. п.) работает как обычно; см. [Методы частей](09b-Методы-частей-MathTex-списки-и-заголовки.md) |
| Аналог на `TypstMath` | та же формула, записанная в синтаксисе Typst (`a/b + sqrt(x)`), с той же формой и положением |

#### Пример: `MathTex` / `TypstMath` рядом на одной формуле / раскрашивание частей

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— MathTex пишет LaTeX как обычно; RTM внутри преобразует его в вёрстку Typst (локальный LaTeX не нужен) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # параметр "MathTex (автоматическая маршрутизация)"
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— та же формула, записанная через TypstMath, с той же формой и положением ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— раскрашивание частей MathTex и другие интерфейсы по-прежнему работают как обычно ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: сверху `MathTex(r"\frac{a}{b} + \sqrt{x}")` записывает LaTeX; ниже `TypstMath("a/b + sqrt(x)")` записывает то же выражение, и оба набираются почти одинаково — значит, под RTM синтаксис LaTeX преобразуется в Typst; наконец, `MathTex(r"E = mc^2")` с `mt2[0].set_color(YELLOW)` раскрашивает часть, показывая, что интерфейс частей по-прежнему работает.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> Примечание: автоматическая маршрутизация работает для **распространённых команд LaTeX**, но у очень немногих макросов (пользовательских `\newcommand`, сложных конструкций в стиле `tikz`) нет эквивалента; если что-то не набирается, переключитесь на `TypstMath` и пишите синтаксис Typst напрямую.

---

См. также: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Методы частей](09b-Методы-частей-MathTex-списки-и-заголовки.md)
