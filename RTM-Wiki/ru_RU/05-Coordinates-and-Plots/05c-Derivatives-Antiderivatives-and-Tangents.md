# Производные, первообразные и касательные

В этом разделе рассматриваются преобразование координат на кривой и трио математического анализа:

- `input_to_graph_point` / `input_to_graph_coords` превращают значение x в экранную точку / координаты данных на кривой;
- `plot_derivative_graph` численно дифференцирует и рисует `f'`;
- `plot_antiderivative_graph` численно интегрирует и рисует `F`;
- `slope_of_tangent` / `angle_of_tangent` дают наклон и угол касательной в любой точке.

Неявные кривые и группы секущих находятся в [Подписи на графиках и вспомогательные линии](05b-Plot-Labels-and-Helper-Lines.md).

> Примечание: все это **численные** методы — производная использует конечные разности, а первообразная — правило трапеций; символьного дифференцирования нет. Параметр `graph` должен быть возвращаемым значением `ax.plot`, потому что методы внутренне читают его функцию выборки.

## Axes.input_to_graph_point (псевдоним i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

Он возвращает **экранную точку** (координаты сцены) при x на кривой; обычно используется для размещения `Dot` или вычисления расстояний.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательно | входное значение x |
| `graph` | `ParametricFunction \| VMobject` | обязательно | возвращаемое значение `ax.plot` |

#### Пример: получение точек на кривой с помощью `i2gp` / `i2gc`

Нарисуйте `y=x²` на `NumberPlane` с сеткой:

- `input_to_graph_point(x=PI)` получает экранную точку и размещает жёлтую точку и подпись;
- `input_to_graph_coords(x=2.0)` получает координаты данных, считывает их обратно и отображает `(2.0, 4.0)`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # система координат с сеткой
                         background_line_style={"stroke_opacity": 0.4})   # приглушить линии сетки, чтобы они не перетягивали внимание
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # парабола y=x²
        lab = Text("i2gp(x) -> screen point   i2gc(x) -> data coords",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка с кратким описанием методов
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и метка появляются вместе
        win.play(Create(curve), run_time=0.8)   # нарисовать параболу

        pos = ax.input_to_graph_point(x=PI, graph=curve)   # "input_to_graph_point" (псевдоним i2gp): экранная точка при x
        dot = Dot(pos, color=YELLOW)   # когда экранная точка получена, сразу размещаем Dot
        tag = Text("i2gp(PI)", font_size=24, color=YELLOW).next_to(dot, UR, buff=0.2)
        win.play(FadeIn(dot), FadeIn(tag), run_time=0.4)   # жёлтая точка и подпись проявляются

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (псевдоним i2gc): координаты данных при x
        tag2 = Text("i2gc(2.0)=(%.1f, %.1f)" % coords,   # показать считанные координаты данных
                    font_size=24, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.4)   # считанные координаты данных проявляются
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- `i2gp(PI)` «прикрепляет точку» напрямую на кривой — внутренне он берёт выборочное значение кривой при `PI` и пропускает его через `c2p`, чтобы получить экранные координаты; возвращаемое значение можно передать в `Dot` / `next_to`.
- `i2gc(2.0)` работает в обратном направлении, преобразуя экранную точку обратно в **координаты данных** `(2, 4)`; пример форматирует их с помощью `%.1f` и показывает рядом с точкой, подтверждая `2²=4`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> Примечание: `i2gp` возвращает координаты сцены (можно сразу делать `Dot(pos)`), а `i2gc` возвращает координаты данных (кортеж `(x, y)`); не путайте их.

## Axes.input_to_graph_coords (псевдоним i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

Он возвращает **координаты данных** `(x, y)` при x на кривой (не экранную точку), чтобы считывать истинные значения на кривой.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательно | входное значение x |
| `graph` | `ParametricFunction` | обязательно | возвращаемое значение `ax.plot` |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

Он численно дифференцирует кривую и возвращает кривую производной (в том же обрамлении, что и исходная кривая).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязательно | кривая, которую дифференцируют |
| `color` | `ParsableManimColor` | `GREEN` | цвет кривой производной |
| `**kwargs` | — | — | передаётся в `ParametricFunction` |

#### Пример: кривые производной и первообразной

В одной системе координат рисуются три линии:

- исходная функция `x²` (фиолетовая);
- численная производная `2x` (зелёная, прямая через начало координат);
- численная первообразная `x³/3` (оранжевая, правило трапеций с интегрированием от 0 до x, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # обрамление, охватывающее три кривые
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # исходная кривая y=x²
        lab = Text("f=x^2   f'=2x   F=x^3/3 (y_intercept=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка с кратким описанием методов
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и метка появляются вместе
        win.play(Create(c1), run_time=0.7)   # нарисовать исходную кривую

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": численное дифференцирование, рисует 2x
        win.play(Create(c2), run_time=0.7)   # нарисовать производную (прямую через начало координат)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": правило трапеций с интегрированием от 0 до x
                                           color=ORANGE)   # параметр "y_intercept": постоянная интегрирования (пересечение с осью y)
        win.play(Create(c3), run_time=0.9)   # нарисовать первообразную x³/3
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- `plot_derivative_graph(c1)` выполняет центральную разность `(f(x+h)-f(x-h))/2h` по точкам выборки `c1`; производная `x²` — это в точности прямая через начало координат, `2x`.
- `plot_antiderivative_graph(c1, y_intercept=0)` интегрирует от 0 до каждого x по правилу трапеций. `y_intercept` — это постоянная интегрирования; измените её на `0.5`, и вся оранжевая линия параллельно сместится вверх на 0.5.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> Примечание:
>
> - производная и первообразная — оба **численные** результаты, поэтому есть погрешности там, где кривая крутая или имеет разрыв.
> - интегрирование в `plot_antiderivative_graph` всегда начинается с минимального x; `y_intercept` только сдвигает результат по вертикали.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

Он численно интегрирует кривую по правилу трапеций и возвращает кривую первообразной.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязательно | кривая, которую интегрируют |
| `y_intercept` | `float` | `0` | постоянная интегрирования (пересечение с осью y) |
| `samples` | `int` | `50` | количество выборок интегрирования; чем больше, тем точнее и медленнее |
| `use_vectorized` | `bool` | `False` | установите `True` для ускорения, когда функция принимает массив на входе |
| `**kwargs` | — | — | передаётся в `ParametricFunction` |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

Он возвращает наклон касательной при x на кривой (численную разность), который можно сразу передать в `Line`, чтобы нарисовать касательную.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательно | x точки касания |
| `graph` | `ParametricFunction` | обязательно | целевая кривая |
| `**kwargs` | — | — | передаётся в базовую разность (например, `dx`) |

#### Пример: динамическая касательная с помощью `slope_of_tangent` + `angle_of_tangent`

Три касательные рисуются при x=-2/0/2 на пологой параболе `f=0.25x²+1`:

- `slope_of_tangent` даёт наклон, две конечные точки экстраполируются с полудлиной 1.6 и соединяются в зелёный отрезок касательной;
- значение `angle_of_tangent` (в радианах) показывается рядом с точкой касания вместе с наклоном.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # обрамление для пологой параболы
        f = lambda x: 0.25 * x**2 + 1   # более пологая парабола, чтобы касательные не были слишком крутыми
        curve = ax.plot(f, color=PURPLE_B)   # исходная кривая
        lab = Text("slope_of_tangent(x) + angle_of_tangent(x)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка с кратким описанием методов
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и метка появляются вместе
        win.play(Create(curve), run_time=0.8)   # нарисовать кривую

        for x0, side in ((-2, DL), (0, UP), (2, DR)):   # нарисовать касательную в трёх положениях
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": наклон касательной, численно
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": угол между касательной и осью x (радианы)
            p = ax.c2p(x0, f(x0))   # точка касания
            half = 1.6   # половина длины касательной (в единицах данных)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # экстраполировать две конечные точки по наклону
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # отрезок касательной
            tag = Text("x=%+d  slope=%.1f  ang=%.2frad" % (x0, s, ang),   # показать наклон и угол вместе
                       font_size=20, color=GREY_B).next_to(p, side, buff=0.25)
            win.play(Create(tline), FadeIn(tag), run_time=0.5)   # касательная и показания появляются
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: отрезок касательной **строится вручную**. После того как `slope_of_tangent` даёт наклон `s`, код экстраполирует влево и вправо от точки касания на `half=1.6` в координатах данных (`y = f(x0) + s·Δx`), затем преобразует в экранные точки с помощью `c2p` и соединяет их в `Line`; `angle_of_tangent` возвращает радианы (`atan(s)`) и вместе с наклоном встраивается в текст показаний.

При x=0 наклон равен 0, и касательная горизонтальна; при x=±2 две касательные симметричны и противоположны.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> Примечание:
>
> - `slope_of_tangent` возвращает **наклон в данных** (dy/dx); его можно напрямую использовать для экстраполяции координат данных, но не используйте его как экранный наклон (он искажается, когда масштабы x/y различаются).
> - `angle_of_tangent` выражается в радианах.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

Он возвращает угол (в радианах) между касательной к кривой при x и осью x, `atan(slope_of_tangent(x))`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательно | x точки касания |
| `graph` | `ParametricFunction` | обязательно | целевая кривая |
| `dx` | `float` | `1e-8` | шаг разности |

---

См. также: [Графики функций](05-Function-Graphs.md) · [Подписи на графиках и вспомогательные линии](05b-Plot-Labels-and-Helper-Lines.md) · [Площади и прямоугольники Римана](06-Areas-and-Riemann-Rectangles.md)