# Двумерная система координат Axes

`Axes` — это прямоугольная система координат, собранная из двух `NumberLine`: `x_range`/`y_range` задают диапазон данных, а `x_length`/`y_length` — длину на экране. `c2p`/`p2c` выполняют преобразование, `plot` рисует кривые, а `get_area` вычисляет площади (о преобразовании см. [Преобразование координат](03-Преобразование-координат-c2p-p2c-add_coordinates.md), о кривых см. [05 Графики функций](05-Построение-графиков-функций-plot-и-параметрические-кривые.md)).

## Параметры

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` определяют **диапазон данных и шаг делений**, тогда как `x_length`/`y_length` определяют **физическую длину на экране**; вместе они фиксируют масштаб (= `x_length / (x_max - x_min)`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; в кортеж из двух элементов `step=1` подставляется автоматически; `step` влияет только на плотность делений/подписей, но не на масштаб |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | то же, что выше |
| `x_length` | `float \| None` | `None` → выводится из ширины кадра (около 12) | длина оси x на экране (в единицах Manim) |
| `y_length` | `float \| None` | `None` → выводится из высоты кадра (около 6) | длина оси y на экране |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | общие параметры, передаваемые **обеим** `NumberLine` (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | применяется только к оси x, объединяется с `axis_config` (последний имеет более низкий приоритет) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | применяется только к оси y (по умолчанию повёрнута на 90°) |
| `tips` | `bool` | `True` | несут ли обе оси стрелку |
| `**kwargs` | — | — | передаются в `VGroup`/`CoordinateSystem` (`color`, `stroke_width`…) |

> **Возвращает**: экземпляр `Axes`. Ключевая семантика: когда 0 не входит в `[min, max]`, система координат автоматически смещается так, чтобы 0 (или ближайший конец) оказался в центре экрана, при этом `c2p` остаётся корректным. Частые атрибуты: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### Пример: базовое построение с `x_range`/`length`/`tips`/`axis_config`

Диапазон `[-4,4]×[-3,3]`, экран `8×5`, без стрелок на концах осей, уменьшенный шрифт на осях, затем номера делений, имена осей и парабола.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # parameters "x_range"/"y_range": data range and tick step
                  x_length=8, y_length=5,                   # parameters "x_length"/"y_length": on-screen physical length
                  tips=False, axis_config={"font_size": 24})   # parameter "tips": axis-end arrows; "axis_config": common parameters for both axes
        ax.add_coordinates()   # attach tick numbers to both axes
        labels = ax.get_axis_labels("x", "y")   # the two axis names x/y (you have to add them to the scene yourself)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # draw a parabola along the way (see page 05 for the parameters)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # parameter description label
        win.play(Create(ax), run_time=1.7)   # draw the coordinate system (including tick numbers)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # the axis names and the description label fade in
        win.play(Create(curve), run_time=1.7)   # draw the parabola
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

Что делает этот код: сначала он строит систему координат по «диапазон данных [-4,4]×[-3,3], экран 8×5», что фиксирует масштаб (1 единица Manim на единицу данных по x, около 0.83 по y). `tips=False` убирает стрелки на концах осей, а `axis_config={"font_size": 24}` уменьшает числа на обеих осях сразу.

`add_coordinates()` прикрепляет номера делений (0 по умолчанию исключён), `get_axis_labels("x", "y")` создаёт два имени осей (возвращённое значение нужно добавить в сцену самостоятельно), и наконец `plot` рисует параболу, демонстрируя «рисование функции прямо на системе координат».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> Примечание:
>
> - Возвращаемое значение `get_axis_labels(...)` **не попадает в сцену автоматически**; забудете `self.add`/`FadeIn` — и оно просто пусто.
> - Исключение 0 из номеров делений — это работа значения по умолчанию `numbers_to_exclude=[0]` в `axis_config`; чтобы показать 0, явно передайте `axis_config={"numbers_to_exclude": []}`.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

Добавляет на оси номера делений или собственные подписи, принимая аргументы по одному в порядке осей:

- без аргументов: каждая ось использует числа по умолчанию
- `None`: эта ось сохраняет значения по умолчанию
- `list`: показывать только эти значения
- `dict`: сопоставить значения произвольным подписям

Получить подписи можно через `ax.coordinate_labels` (это `VGroup`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | все `None` | задаются по одному в порядке осей (x, y, [z]); `None`=числа по умолчанию, `list`=заданные значения, `dict`=значение→подпись |
| `**kwargs` | — | — | передаются в `NumberLine.add_numbers`/`add_labels` (например, `font_size`) |

> **Возвращает**: `Self` (можно связывать в цепочку).

#### Пример: формы list / dict в `add_coordinates`

Ось x использует dict для сопоставления значений 1/2 с "Mon"/"Tue"; ось y использует список, чтобы показать только три числа -2/0/2; ось без аргумента сохраняет номера по умолчанию.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # default tips=True (arrows at the axis ends)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x axis dict value->label, y axis list shows only the given values
        labels = ax.get_axis_labels("x", "y")   # axis names
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # parameter description label
        win.play(Create(ax), run_time=1.6)   # draw the coordinate system (including arrows and custom labels)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # the axis names and the description label fade in
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

Что делает этот код: `add_coordinates` принимает аргументы по одному в порядке осей — ось x получает dict, поэтому значения 1/2 отображаются как "Mon"/"Tue" (у остальных делений подписи исчезают); ось y получает список `[-2, 0, 2]`, и числа вешаются только под этими тремя делениями. Чтобы всё было по умолчанию, не передавайте аргументов вовсе; чтобы оставить одну ось нетронутой, передайте `None`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> Примечание:
>
> - Значение `str` в dict отрисовывается через `MathTex` (математический курсив); для прямого начертания передайте объект `Tex`/`Text`.
> - `add_coordinates` **перезаписывает** уже имеющиеся на этой оси числа; перед повторным вызовом сначала удалите `ax.coordinate_labels`, иначе старые и новые подписи наложатся друг на друга.

### Геттеры осей: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (только таблица)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `index` | `int` | обязателен | `0`=x, `1`=y; `get_origin()` возвращает точку сцены для `(0,0)`, а `get_*_unit_size()` возвращает длину на экране 1 единицы данных (масштаб) |

### Подписи осей: get_axis_labels / get_x_axis_label / get_y_axis_label (только таблица)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

Создают подписи x/y одним вызовом (сохраняются в `ax.axis_labels`) или используют отдельные методы для точного управления положением; **возвращённые подписи требуют `self.add(...)` самостоятельно** (см. `FadeIn(labels)` в примере выше).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` отрисовываются через `MathTex`; можно также передать `Tex`/`Text` напрямую |
| `edge` | `Vector3D` | `UR` | край оси, к которому прилегает подпись |
| `direction` | `Vector3D` | см. сигнатуру | дополнительное направление размещения относительно `edge` |
| `buff` | `float` | `0.1` | расстояние до оси |
| `**kwargs` | — | — | передаются (версия `ThreeDAxes` также поддерживает `rotation`, `rotation_axis`) |

---

См. также: [Преобразование координат](03-Преобразование-координат-c2p-p2c-add_coordinates.md) · [Направляющие линии и линейные графики](02b-Направляющие-линии-и-линейные-графики.md) · [Построение графиков функций](05-Построение-графиков-функций-plot-и-параметрические-кривые.md) · [Числовая прямая NumberLine](01-Числовая-прямая-NumberLine.md)
