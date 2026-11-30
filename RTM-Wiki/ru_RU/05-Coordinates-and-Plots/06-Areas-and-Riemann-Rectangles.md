# Площади и прямоугольники Римана

В этом разделе рассматриваются площадь под кривой и приближение интеграла:

- `get_area` создаёт залитую площадь от кривой до оси x (или до другой кривой);
- `get_riemann_rectangles` создаёт группу прямоугольников суммы Римана (выборка по левому / правому концу / средней точке).

Касательные и производные рассматриваются в разделе [Производные, первообразные и касательные](05c-Derivatives-Antiderivatives-and-Tangents.md).

> Примечание:
>
> - оба метода требуют, чтобы `graph` был возвращаемым значением `ax.plot`; внутренне они читают его функцию выборки и `t_min` / `t_max`.
> - знак площади обрабатывается автоматически — когда кривая находится ниже оси x, `get_riemann_rectangles` инвертирует цвет, чтобы показать отрицательную площадь.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

Возвращает `Polygon`, представляющий площадь под кривой в пределах `x_range` (или площадь между двумя кривыми).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязателен | целевая кривая |
| `x_range` | `tuple[float, float] \| None` | `None` → полный диапазон кривой | интервал x для площади |
| `color` | один цвет / последовательность цветов | `(BLUE, GREEN)` | список создаёт градиент вдоль x |
| `opacity` | `float` | `0.3` | непрозрачность заливки |
| `bounded_graph` | `ParametricFunction \| None` | `None` | верхняя граничная кривая; если задана, площадь считается **между** двумя кривыми |
| `**kwargs` | — | — | передаются в `Polygon` |

#### Пример: площадь под кривой с `get_area`

На параболе `0.5x²-0.5` поочерёдно демонстрируются два вида площади:

- сначала зелёная градиентная площадь от `[0,2]` до оси x;
- после её удаления добавляется линия `y=3` и демонстрируется площадь между двумя кривыми с помощью `bounded_graph`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # система координат с подписями делений
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # парабола
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка со сводкой параметров
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и метка появляются вместе
        win.play(Create(quad), run_time=0.7)   # нарисовать параболу

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": площадь от кривой до оси x
                           color=(GREEN_B, GREEN_D), opacity=1)   # параметры "color"/"opacity": один цвет, список для градиента и прозрачность
        win.play(FadeIn(area), run_time=0.6)   # зелёная градиентная площадь появляется
        win.play(FadeOut(area), run_time=0.3)   # удалить её, чтобы освободить место для демонстрации площади между двумя кривыми

        bound = ax.plot(lambda x: 3, color=RED)   # вторая кривая y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" вместе с "bounded_graph": площадь между двумя кривыми
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.4)   # нарисовать верхнюю граничную линию
        win.play(FadeIn(area2), run_time=0.6)   # площадь между двумя линиями появляется
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- первый вызов `get_area` не получает `bounded_graph`, поэтому площадь считается между кривой и осью x; передача списка цветов `color=(GREEN_B, GREEN_D)` создаёт градиент вдоль x, а `opacity=1` делает её непрозрачной.
- второй сначала рисует верхнюю границу `y=3`, затем `bounded_graph=bound` переключает область интегрирования на пространство между двумя кривыми (кривая снизу, линия сверху), а `opacity=0.6` сохраняет небольшую прозрачность.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> Примечание:
>
> - `bounded_graph` должен находиться **выше** `graph`, иначе площадь будет отрицательной и направление перевернётся.
> - `get_area` возвращает `Polygon`, который можно обернуть в анимации `FadeIn` / `Transform`.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

Создаёт группу прямоугольников суммы Римана (`VGroup`), разбитую на ячейки с шагом `dx`, с высотами, задаваемыми выборкой согласно `input_sample_type`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | обязателен | аппроксимируемая кривая |
| `x_range` | `Sequence[float] \| None` | `None` → полный диапазон кривой | интервал, на котором располагаются прямоугольники |
| `dx` | `float` | `0.1` | ширина прямоугольника (в единицах данных) |
| `input_sample_type` | `str` | `"left"` | точка выборки: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | ширина обводки прямоугольника |
| `stroke_color` | `ParsableManimColor` | `BLACK` | цвет обводки |
| `fill_opacity` | `float` | `1` | непрозрачность заливки |
| `color` | цвет / последовательность цветов | `(BLUE, GREEN)` | один цвет или градиент (интерполируется по положению) |
| `show_signed_area` | `bool` | `True` | инвертирует цвет, чтобы показать отрицательную площадь, когда кривая ниже оси x |
| `bounded_graph` | `ParametricFunction \| None` | `None` | прямоугольники Римана между двумя кривыми |
| `blend` | `bool` | `False` | смешивают ли соседние прямоугольники свои цвета |
| `width_scale_factor` | `float` | `1.001` | коэффициент точной настройки ширины прямоугольника (устраняет швы на обводке) |

#### Пример: приближение суммы Римана с `get_riemann_rectangles`

Для одной и той же параболы рисуются два варианта прямоугольников:

- `dx=0.25`, выборка по левому концу (жёлтый, отрицательная площадь автоматически инвертирует цвет);
- после их удаления — `dx=0.5`, выборка по средней точке + градиент `(BLUE, GREEN)`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # система координат с подписями делений
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # аппроксимируемая парабола
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка со сводкой параметров
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # система координат и метка появляются вместе
        win.play(Create(quad), run_time=0.7)   # нарисовать параболу

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": группа прямоугольников суммы Римана
                                          dx=0.25,   # параметр "dx": ширина прямоугольника
                                          input_sample_type="left",   # параметр "input_sample_type": выборка по левому концу
                                          color=YELLOW)   # параметр "color": одноцветная заливка (отрицательная площадь автоматически инвертирует цвет)
        win.play(FadeIn(rects), run_time=0.6)   # прямоугольники с выборкой по левому концу появляются
        win.play(FadeOut(rects), run_time=0.3)   # удалить их и переключиться на выборку по средней точке

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # шире, поэтому прямоугольников меньше
                                           input_sample_type="center",   # выборка по средней точке
                                           color=(BLUE, GREEN))   # список цветов: градиент создаётся автоматически
        win.play(FadeIn(rects2), run_time=0.6)   # прямоугольники со средней точкой и градиентом появляются
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- `dx=0.25` разбивает `[-2.5, 2.5]` на 20 прямоугольников; выборка по левому концу означает, что высота равна значению функции на **левом конце** каждого малого интервала — там, где кривая ниже оси x, высоты отрицательны, и `show_signed_area=True` автоматически инвертирует их цвет (сине-зелёный).
- второй вариант имеет `dx=0.5`, вдвое меньше прямоугольников, а `input_sample_type="center"` берёт среднюю точку (лучшее приближение); `color=(BLUE, GREEN)` задаёт переход цветов прямоугольников от синего к зелёному в зависимости от положения.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> Примечание:
>
> - чем меньше `dx`, тем лучше приближение, но чем больше прямоугольников, тем медленнее это работает.
> - `input_sample_type` должен быть записан полностью как `"left"` / `"right"` / `"center"`; сокращения не принимаются.
> - инвертированная отрицательная площадь контролируется параметром `show_signed_area`.

---

См. также: [Графики функций](05-Function-Graphs.md) · [Подписи графиков и вспомогательные линии](05b-Plot-Labels-and-Helper-Lines.md) · [Производные, первообразные и касательные](05c-Derivatives-Antiderivatives-and-Tangents.md)