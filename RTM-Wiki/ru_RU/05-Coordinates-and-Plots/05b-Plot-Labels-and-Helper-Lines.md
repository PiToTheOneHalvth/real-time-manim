# Подписи графиков и вспомогательные линии

В этом разделе описано, как аннотировать и поддерживать кривую, нарисованную с помощью `ax.plot`:

- `plot_implicit_curve` рисует неявную кривую `f(x,y)=0`;
- `get_graph_label` / `get_T_label` размещают подписи и треугольные маркеры на кривой;
- `get_vertical_lines_to_graph` проводит вертикальные штриховые линии от оси x вверх до кривой;
- `get_secant_slope_group` строит группу Δx / Δy / секущей.

Касательные и производные рассматриваются в разделе [Производные, первообразные и касательные](05c-Derivatives-Antiderivatives-and-Tangents.md).

> Примечание: все эти методы относятся к `Axes` (и подклассам, таким как `NumberPlane`), поэтому сначала должна существовать система координат. Кроме того, параметр `graph` должен быть возвращаемым значением `ax.plot(...)`, поскольку методы внутренне читают его функцию выборки.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

Он находит кривую уровня `f(x, y) = 0` и возвращает `ImplicitFunction`. Quadtree рекурсивно подразделяет область выборки; `min_depth` — минимальная глубина рекурсии, а `max_quads` — максимальное число подразделяемых блоков.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | обязательно | например, `lambda x, y: x**2 + y**2 - 4`, чтобы найти кривую нулевого уровня |
| `min_depth` | `int` | `5` | минимальная глубина quadtree; чем меньше, тем быстрее и грубее |
| `max_quads` | `int` | `1500` | максимальное число подразделяемых блоков, чтобы патологическая функция не привела к взрывному росту |
| `**kwargs` | — | — | передаются в кривую (`color`, `stroke_width`…) |

#### Пример: рисование неявной окружности с помощью `plot_implicit_curve`

Рамка системы координат соответствует радиусу 2 (`x_range=[-3,3]`, `y_range=[-2,2]`), а кривая уровня `x²+y²-4=0` — это окружность радиуса 2.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # диапазон соответствует радиусу 2
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": кривая уровня f(x,y)=0
                                        color=TEAL)   # x²+y²=4, то есть окружность радиуса 2
        lab = Text("plot_implicit_curve(x^2+y^2-4=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # сводная подпись с параметрами
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и подпись появляются вместе
        win.play(Create(circle), run_time=1.2)   # нарисовать неявную окружность
        win.play(Wait(0.6))   # подождать 0,6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `plot_implicit_curve` не требует диапазона x. Внутри области рамки он выполняет quadtree-разбиение `f(x,y)`, деля пополам блоки, где меняется знак, вплоть до `min_depth`, а затем соединяет граничные точки в кривую уровня. Учтите, что рамка (`x_range` / `y_range`) должна охватывать всю кривую, иначе будет нарисована только видимая часть.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> Примечание:
>
> - `plot_implicit_curve` вычисляет значения только внутри области рамки системы координат; часть кривой за пределами рамки не рисуется.
> - он возвращает `ImplicitFunction`, который **нельзя** передать в такие методы, как `get_area` / `plot_derivative_graph`, требующие аналитической функции.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

Размещает подпись в заданной точке `x_val` на кривой (по умолчанию отрисовывается через `MathTex`), при необходимости одновременно добавляя точку на кривой.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязательно | возвращаемое значение `ax.plot` |
| `label` | `float \| str \| VMobject` | `"f(x)"` | содержимое подписи (строка отрисовывается через `MathTex`) |
| `x_val` | `float \| None` | `None` → середина кривой | x, на котором находится подпись |
| `direction` | `Sequence[float]` | `RIGHT` | направление подписи относительно точки, например `DL` (вниз-влево) |
| `buff` | `float` | `MED_SMALL_BUFF` | отступ между подписью и точкой |
| `color` | `ParsableManimColor \| None` | `None` → цвет кривой | цвет подписи |
| `dot` | `bool` | `False` | добавлять ли также точку на кривой |
| `dot_config` | `dict \| None` | `None` | конфигурация точки (`radius`, `color`…) |

#### Пример: подписи кривой с `get_graph_label` + `get_T_label`

На параболе `y=x²` демонстрируются два вида аннотаций:

- `get_graph_label(x_val=-2, direction=DL, dot=True)` ставит подпись «x²» в левом нижнем углу и добавляет точку;
- `get_T_label(x_val=4, label="x-value")` строит группу маркера из треугольника + вертикальной линии + текста при x=4.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-4, 4, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # рамка параболы
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # парабола y=x²
        lab = Text("get_graph_label(x_val=-2) + get_T_label(x_val=4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # сводная подпись с параметрами
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и подпись появляются вместе
        win.play(Create(curve), run_time=0.8)   # нарисовать параболу

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": разместить подпись при x=-2 на кривой
                                   direction=DL, dot=True)   # параметр "dot": также добавить точку на кривой
        win.play(FadeIn(label), run_time=0.5)   # подпись и точка проявляются

        t_label = ax.get_T_label(x_val=4, graph=curve,   # "get_T_label": группа маркера при x=4
                                 label="x-value")   # треугольник + вертикальная линия + текстовая подпись
        win.play(FadeIn(t_label), run_time=0.5)   # группа T-маркера проявляется
        win.play(Wait(0.6))   # подождать 0,6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: обе аннотации сначала создаются, а затем воспроизводятся.

- `get_graph_label` создаёт подпись через `MathTex("x^2")`, а затем применяет `next_to` к точке при x=-2 на кривой; `direction=DL` задаёт направление размещения, а `dot=True` дополнительно закрепляет точку на кривой.
- `get_T_label` возвращает `VGroup` (треугольник + вертикальная линия, проведённая от оси x до кривой, + текст), и один `FadeIn` выводит всю группу на экран.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> Примечание:
>
> - `label` у `get_graph_label` проходит через `MathTex` (по умолчанию настоящий LaTeX; компилируется бэкендом Typst, если установлен extra `real-time-manim[typst]` и не задан `RTM_TYPST=0`), поэтому пишите `x^2`, а не `x²`.
> - треугольник `get_T_label` сидит на оси x, а текст — рядом с линией; их `color` задаются отдельно и управляются через `triangle_color` / `label_color`.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

Строит всю группу маркера «треугольник на оси x + вертикальная линия + текстовая подпись»; обычно используется, чтобы указать на точку кривой, соответствующую значению x.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_val` | `float` | обязательно | x, на котором находится маркер |
| `graph` | `ParametricFunction` | обязательно | кривая, до которой проводится вертикальная линия |
| `label` | `float \| str \| Mobject \| None` | `None` → без текста | текстовая подпись (строка проходит через `MathTex`) |
| `label_color` | `ParsableManimColor \| None` | `None` | цвет текста |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | размер треугольника |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | цвет треугольника |
| `line_func` | `type[Line]` | `Line` | тип вертикальной линии; можно переключить на `DashedLine` |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | цвет вертикальной линии |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

В точке `(x, f(x))` строит группу: горизонтальный отрезок Δx + вертикальный отрезок Δy + необязательные текстовые подписи + секущая; используйте её напрямую, когда объясняете «наклон секущей = Δy/Δx».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательно | начальный x секущей |
| `graph` | `ParametricFunction` | обязательно | целевая кривая |
| `dx` | `float \| None` | `None` → 10% длины оси x | приращение по горизонтали |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | цвет отрезка Δx |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → совпадает с `dx` | цвет отрезка Δy |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | текстовые подписи рядом с отрезками |
| `include_secant_line` | `bool` | `True` | включать ли саму секущую |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | цвет секущей |
| `secant_line_length` | `float` | `10` | длина секущей (в единицах сцены) |

#### Пример: `get_vertical_lines_to_graph` + группа секущей

Сначала `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` проводит 9 равномерно расположенных серых вертикальных штриховых линий до кривой, показывая позиции выборки; затем `FadeOut` убирает их, и наконец при x=2 строится группа секущей с Δx=1.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-1, 5, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # рамка параболы
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # парабола y=x²
        lab = Text("get_vertical_lines_to_graph(9) + secant(dx=1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # сводная подпись с параметрами
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и подпись появляются вместе
        win.play(Create(curve), run_time=0.8)   # нарисовать параболу

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 4],   # "get_vertical_lines_to_graph": равномерно провести вертикальные штриховые линии до кривой
                                                num_lines=9, color=GREY)   # параметр "num_lines": число штриховых линий
        win.play(Create(vlines), run_time=0.6)   # нарисовать группу вертикальных штриховых линий
        win.play(FadeOut(vlines), run_time=0.3)   # убрать штриховые линии, чтобы освободить место для группы секущей

        group = ax.get_secant_slope_group(x=2.0, graph=curve, dx=1.0,   # "get_secant_slope_group": горизонтальная линия Δx + вертикальная линия Δy + секущая как одна группа
                                          dx_label="dx", dy_label="dy",   # параметры "dx_label"/"dy_label": подписи рядом с линиями
                                          secant_line_color=GREEN, secant_line_length=4)   # параметры "secant_line_color"/"secant_line_length": стиль секущей
        win.play(FadeIn(group), run_time=0.8)   # группа секущей проявляется
        win.play(Wait(0.6))   # подождать 0,6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- `get_vertical_lines_to_graph` берёт `num_lines=9` линий с равным шагом в пределах `x_range=[0,4]`, каждая из которых вертикально проводится от оси x до кривой (`**kwargs` передаёт стиль, например `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)` строит `VGroup` — горизонтальный отрезок [2,3], вертикальный отрезок [f(2),f(3)], текст "dx"/"dy" и зелёную секущую — а `FadeIn` выводит всю группу на экран.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> Примечание:
>
> - `secant_line_length` у `get_secant_slope_group` задаётся в **единицах сцены**, а не в единицах данных; задавайте небольшое значение (например, 4), чтобы линия не выходила за пределы экрана.
> - `dx_label` / `dy_label` проходят через `MathTex`.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

Равномерно проводит вертикальные штриховые линии от оси x до кривой, чтобы отметить позиции выборки.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязательно | целевая кривая |
| `x_range` | `Sequence[float] \| None` | `None` → полный диапазон кривой | `[x_min, x_max]`, интервал, по которому распределяются отрезки |
| `num_lines` | `int` | `20` | число линий |
| `**kwargs` | — | — | передаются в каждую `DashedLine` (`color`, `stroke_width`…) |

---

См. также: [Графики функций](05-Function-Graphs.md) · [Производные, первообразные и касательные](05c-Derivatives-Antiderivatives-and-Tangents.md) · [Площади и прямоугольники Римана](06-Areas-and-Riemann-Rectangles.md)