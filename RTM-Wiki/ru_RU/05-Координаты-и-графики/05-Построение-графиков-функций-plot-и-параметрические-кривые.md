# Построение графиков функций (plot и параметрические кривые)

Как рисовать два вида кривых — `y = f(x)` и параметрические уравнения: `ax.plot` производит выборку и строит график в системе координат (поддерживает `discontinuities` для объявления точек разрыва), `FunctionGraph` рисует напрямую без системы координат, а `plot_parametric_curve` рисует параметрические кривые, такие как фигуры Лиссажу. Площади и прямоугольники Римана описаны в [Площади и прямоугольники Римана](06-Площади-и-прямоугольники-Римана.md), а подписи графиков — в 05b/05c.

> Примечание: в исходном коде **нет** псевдонимов из старых руководств, таких как `ax.get_graph(...)` или `plot_area`; единственная точка входа — `ax.plot(...)`.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

Он производит выборку вдоль `x_range` и преобразует её в экранные точки через `coords_to_point`, возвращая `ParametricFunction`. `**kwargs` передаются в `ParametricFunction`; самые распространённые из них — последние 5 строк таблицы ниже.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | обязателен | например, `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = вся ось x | `[x_min, x_max]` или `[x_min, x_max, x_step]`; `x_step` — это **шаг выборки** (не деление), и чем он меньше, тем плавнее и медленнее |
| `use_vectorized` | `bool` | `False` | установите `True`, если функция принимает массив на входе; это даёт большое ускорение |
| `colorscale` | последовательность цветов / последовательность `(color, pivot)` \| `None` | `None` | градиентная раскраска по значению y; **должен передаваться вместе с `x_range`**, иначе возникает `TypeError` |
| `colorscale_axis` | `int` | `1` | ось, вдоль которой идёт градиент: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | цвет кривой (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | значения x точек разрыва, например `[-2, 2]`; без них через разрыв проводится вертикальная линия |
| `dt` | `float` | `1e-8` | допуск вокруг точки разрыва, обычно задают `0.1` |
| `use_smoothing` | `bool` | `True` | сглаживать ли (отключение даёт более правдивый результат, когда точек мало или функция очень крутая) |
| `stroke_width` | `float` | наследуется | ширина линии |

> **Возвращает**: `ParametricFunction`; `graph.underlying_function` (исходная функция), `graph.t_min`/`graph.t_max` (интервал выборки, используется в `get_area` и подобных методах).

#### Пример: объявление точек разрыва с помощью `discontinuities`/`dt`

Одна и та же функция с вертикальной асимптотой рисуется дважды: красный вариант без объявленных точек разрыва «соединяется» вертикальной линией в точках `-2` и `2` (неправильный способ), а зелёный вариант с `discontinuities=[-2, 2], dt=0.1` разрывается в точках разрыва (правильный способ).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # система координат с сеткой
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # вертикальные асимптоты в -2 и 2; сначала ограничить y до ±60: вблизи полюсов числа с плавающей точкой дают огромные значения порядка 1e14, которые невозможно нарисовать
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка с кратким описанием параметров
        win.play(Create(ax), run_time=1.3)   # нарисовать координатную сетку
        win.play(FadeIn(lab), run_time=0.8)   # метка с описанием появляется

        bad = ax.plot(f, color=RED)   # точки разрыва не объявлены: в -2 и 2 вертикальная линия «соединяет» их
        win.play(Create(bad), run_time=1.7)   # сначала посмотрим на неправильный вариант
        win.play(FadeOut(bad), run_time=0.9)   # убрать неправильный вариант

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # параметры "discontinuities"/"dt": объявить точки разрыва и допуск
                       color=GREEN, use_smoothing=False)   # параметр "use_smoothing": отключение сглаживания на крутых участках даёт более правдивый результат
        win.play(Create(good), run_time=2.0)   # теперь посмотрим на правильный вариант
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала рисуется красный вариант «без объявленных точек разрыва» — выборки положительны с одной стороны асимптоты и отрицательны с другой, и прямая линия соединяет их в вертикальную линию, пересекающую кадр, что является классическим неправильным способом. После того как `FadeOut` убирает его, рисуется зелёный вариант: `discontinuities=[-2, 2]` объявляет две точки разрыва, а `dt=0.1` задаёт допуск пропуска, поэтому кривая действительно разрывается в точках разрыва; вдобавок `use_smoothing=False` на крутых участках не даёт сглаживанию Безье скруглить острый угол.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> Примечание:
>
> - **у асимптотической функции должен быть верхний предел по значениям y** (`max(-60, min(60, ...))` в примере) — вблизи полюса числа с плавающей точкой дают огромные значения порядка `1e14`, и при прямом рисовании всегда получается неправильно.
> - значение `dt` по умолчанию `1e-8` слишком мало; на практике задавайте `0.1`.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

Он рисует `y = f(x)` напрямую без системы координат (по умолчанию на всю ширину экрана), что подходит для сцен, где не показываются оси, например для «сравнения двух функций».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | обязателен | например, `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | интервал выборки (третий элемент — шаг) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | цвет кривой |
| `**kwargs` | — | — | передаются в `ParametricFunction` (`discontinuities`, `use_smoothing`…) |

#### Пример: сравнение косинуса и синуса

Система координат не создаётся; два `FunctionGraph` накладываются напрямую: синий `cos(3t)` и зелёный `sin(3t)`, заметно сдвинутые по фазе на полклетки сетки.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # кривая косинуса
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # кривая синуса
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # метка с кратким описанием метода
        win.play(Create(g1), run_time=1.6)   # нарисовать кривую косинуса
        win.play(Create(g2), run_time=1.6)   # нарисовать кривую синуса (сдвиг по фазе на полклетки)
        win.play(FadeIn(lab), run_time=0.9)   # метка с описанием появляется
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `FunctionGraph` не нужна система координат — задайте функцию от `t` к `y`, и он нарисует линию; `x_range=[-4, 4]` ограничивает интервал выборки (без него используется вся ширина экрана). Две линии создаются одна за другой с помощью `Create` разными цветами, и разность фаз в полклетки сразу бросается в глаза.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> Примечание: `x_range` у `FunctionGraph` — это **интервал выборки**, а не координаты данных (он вообще ничего не знает о системе координат); для делений и сетки используйте `ax.plot`.

## ParametricFunction (только таблица)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

Базовый класс для параметрических кривых: `function(t) -> (x, y, z)`. Он может сам рисовать параметрические кривые, такие как фигуры Лиссажу, а также именно его возвращает `Axes.plot`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | обязателен | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` или `(t_min, t_max, step)`; если шаг не указан, он заполняется как `0.01` |
| `scaling` | `_ScaleBase` | `LinearBase()` | масштабирование параметра (логарифмическая ось автоматически наследует масштаб оси) |
| `dt` | `float` | `1e-8` | допуск для точек разрыва |
| `discontinuities` | `Iterable[float] \| None` | `None` | точки разрыва по параметру t |
| `use_smoothing` | `bool` | `True` | сглаживать ли |
| `use_vectorized` | `bool` | `False` | передавать ли весь массив t в функцию (форма выхода `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | передаются в `VMobject` (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

Рисует параметрическую кривую внутри системы координат: функция возвращает **координаты данных**, а `c2p` применяется внутри; используйте её для параметрических уравнений, таких как кардиоиды и фигуры Лиссажу.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | обязателен | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | поддерживает ли функция векторизацию |
| `**kwargs` | — | — | передаются в `ParametricFunction`; **`t_range` также передаётся здесь** (например, `t_range=[0, 2*PI]`) |

#### Пример: рисование кривой Лиссажу из параметрического уравнения с `t_range`

В системе координат с квадратной рамкой `np.array([sin(3t), sin(4t), 0])` рисует кривую Лиссажу, причём `t_range=[0, TAU]` передаётся через `**kwargs`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # квадратная рамка, чтобы фигура Лиссажу не искажалась
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": нарисовать кривую из параметрического уравнения
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # параметр "t_range" передаётся через **kwargs
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # метка с кратким описанием параметров
        win.play(Create(ax), run_time=1.2)   # нарисовать систему координат
        win.play(Create(curve), run_time=2.3)   # нарисовать кривую Лиссажу
        win.play(FadeIn(lab), run_time=0.9)   # метка с описанием появляется
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `x_length=y_length=6` вместе с диапазоном `[-2,2]²` делает масштабы x и y одинаковыми, что является ключом к тому, чтобы не искажать фигуру Лиссажу. Функция возвращает **координаты данных** `np.array([sin(3t), sin(4t), 0])`, а `plot_parametric_curve` применяет `c2p` внутри; `t_range=[0, TAU]` проходит через `**kwargs` и передаётся в `ParametricFunction`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> Примечание:
>
> - функция `plot_parametric_curve` возвращает **координаты данных** (трёхэлементный `np.array`), в отличие от `ParametricFunction`, который возвращает координаты сцены напрямую.
> - не записывайте `t_range` в параметры функции; передавайте его через `**kwargs`.

---

См. также: [2D-системы координат](02-Двумерная-система-координат-Axes.md) · [Подписи графиков и вспомогательные линии](05b-Подписи-графиков-и-вспомогательные-линии.md) · [Производные, первообразные и касательные](05c-Производные-первообразные-и-касательные.md) · [Площади и прямоугольники Римана](06-Площади-и-прямоугольники-Римана.md)
