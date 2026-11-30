# Направляющие линии и линейные графики

Методы `Axes` для аннотации «чтение графика» и для «линейных графиков по дискретным данным»: добавление горизонтальных и вертикальных направляющих к кривой/точке (`get_vertical_line` и т. д.) и построение линейного графика по дискретным точкам данных (`plot_line_graph`).

## Методы

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

Рисует направляющую от оси x / оси y к точке сцены (`DashedLine` по умолчанию); самая распространённая аннотация при «чтении графика»; `get_lines_to_point` сразу даёт и горизонтальную, и вертикальную линию.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | required | целевая точка (обычно из `ax.c2p(...)`) |
| `**kwargs` | — | — | передаются в `get_line_from_axis_to_point`: `line_func` (например, `Line`), `line_config` (например, `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **Возвращает**: `Line` / `VGroup` (передайте в `play` или `add` на сцену).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

Общая версия, лежащая в основе двух методов выше: рисует линию от оси с номером `index` к `point` с настраиваемым классом линии.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `index` | `int` | required | `0`=ось x, `1`=ось y |
| `point` | `Point3DLike` | required | целевая точка |
| `line_func` | `type[Line]` | `DashedLine` | класс линии, например `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | параметры, передаваемые в `line_func` |
| `color` | `ParsableManimColor \| None` | цвет mobject по умолчанию | цвет линии |
| `stroke_width` | `float` | `2` | ширина обводки |

> **Возвращает**: `Line`.

#### Пример: вертикальная пунктирная линия / обе линии / общая версия с выбранным классом линии

Три вида направляющих, нарисованных одна за другой в одной системе координат: синяя вертикальная пунктирная линия от оси x к точке, серая пара горизонтальной и вертикальной линий и зелёная **сплошная** линия от оси y к точке (общая версия с `line_func=Line`).

```python
from real_time_manim import Scene, Axes, Dot, Line, Text, \
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # система координат с подписями делений
        p = ax.c2p(2, 1.5)   # целевая точка: координаты данных (2, 1.5)
        dot = Dot(p, color=RED)   # точка-маркер целевой точки
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": вертикальная пунктирная линия от оси x к точке
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": сразу и горизонтальная, и вертикальная направляющая
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": общая версия с выбранным классом линии
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # тянем сплошную линию от оси y (index=1) к точке
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # подпись с описанием метода
        win.play(Create(ax), run_time=0.8)   # рисуем систему координат
        win.play(FadeIn(lab), run_time=0.3)   # подпись с описанием проявляется
        win.play(FadeIn(dot), run_time=0.3)   # целевая точка проявляется
        win.play(Create(vline), run_time=0.6)   # синяя вертикальная пунктирная линия вырастает от оси x к точке
        win.play(Create(both), run_time=0.6)   # серые горизонтальная и вертикальная направляющие
        win.play(Create(solid), run_time=0.6)   # зелёная сплошная линия соединяет ось y с точкой
        win.play(Wait(0.6))   # ждём 0,6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: красная точка закреплена в координате данных (2, 1.5), и `get_vertical_line` опускает пунктирную линию вверх от **оси x**; `get_lines_to_point` сразу даёт горизонтальную и вертикальную линии в (-3, -1); наконец, общая версия `get_line_from_axis_to_point(1, ...)` тянет **сплошную** линию (`line_func=Line`) от **оси y** (`index=1`) к (3, -2). Результаты всех трёх методов — обычные объекты семейства `Line`, которые `Create` может рисовать напрямую.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> Примечание:
>
> - Точка привязки направляющей — это **точка сцены**, а не координата данных: сначала вызовите `ax.c2p(...)`, затем передайте результат.
> - `get_vertical_line` всегда начинается от оси x; чтобы начать от оси y, используйте общую версию с `index=1`.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

Строит линейный график по **дискретным точкам данных** (не по выборке из функции): каждая точка преобразуется через `c2p` и затем соединяется прямыми отрезками, а по умолчанию в каждой вершине ставится `Dot`. Возвращает `VDict`; ломаная — это `line_graph["line_graph"]`, а точки — `line_graph["vertex_dots"]`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | required | данные по x |
| `y_values` | `Iterable[float]` | required | данные по y (должны совпадать по длине с x) |
| `z_values` | `Iterable[float] \| None` | `None` (все 0) | трёхмерные данные |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | цвет ломаной |
| `add_vertex_dots` | `bool` | `True` | рисовать ли точки вершин |
| `vertex_dot_radius` | `float` | `0.08` | радиус точек |
| `vertex_dot_style` | `dict \| None` | `None` | стиль, передаваемый в `Dot` |
| `**kwargs` | — | — | передаются в `VGroup` ломаной (например, `stroke_width=4`) |

> **Возвращает**: `VDict` (ключ `"line_graph"` — ломаная, `"vertex_dots"` — точки).

#### Пример: дискретный линейный график через `plot_line_graph`

Четыре дискретные точки данных, соединённые золотой ломаной (ширина обводки 4), затем проявляются точки вершин — «угол» между двумя отрезками и есть сама точка данных.

```python
from real_time_manim import Scene, Axes, Text, \
    YELLOW, GREY_B, UP, DOWN, GOLD_E, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # система координат в первой четверти
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": соединяет дискретные точки данных (не выборку из функции)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # параметры "line_color"/"stroke_width": цвет и ширина обводки ломаной
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # подпись с описанием параметров
        win.play(Create(ax), run_time=0.7)   # рисуем систему координат
        win.play(FadeIn(lab), run_time=0.3)   # подпись с описанием проявляется
        win.play(Create(lg["line_graph"]), run_time=1.0)   # сама ломаная (ключ "line_graph" возвращённого VDict)
        win.play(FadeIn(lg["vertex_dots"]), run_time=0.5)   # точки вершин (ключ "vertex_dots")
        win.play(Wait(0.6))   # ждём 0,6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: `plot_line_graph` берёт четыре точки данных `(0,1) (1.5,3) (2.8,4) (4,2.5)`, преобразует каждую через `c2p` и соединяет их прямыми отрезками — он рисует **дискретную ломаную** и не выполняет интерполяцию между точками, поэтому «углы» — это сами точки данных. Возвращаемое значение — `VDict`: ломаную берут из `lg["line_graph"]`, а точки вершин — из `lg["vertex_dots"]`, и обе части можно анимировать отдельно (в примере сначала рисуется линия, а затем загораются точки).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> Примечание: `x_values`/`y_values` должны иметь одинаковую длину (внутри используется `zip(strict=True)`, при несовпадении возникает `ValueError`); для плавной кривой используйте [`ax.plot`](05-Function-Graphs.md).

---

См. также: [Двумерная система координат](02-Axes.md) · [Преобразование координат](03-Coordinate-Conversion.md) · [Подписи графиков и вспомогательные линии](05b-Plot-Labels-and-Helper-Lines.md)