# Многоугольники и звёзды (2): прямоугольники и специальные многоугольники

Продолжаем с [Многоугольники и звёзды (1)](03-Polygons-and-Stars.md): семейство прямоугольников, скруглённые углы, вырезы и выпуклые оболочки. Каждый пример по одному разу меняет каждый из **параметров заливки** функции, они соединены в одном видео для сравнения.

## Параметры

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | цвет. **Принимает** любой цвет (`BLUE`, `"#33AADD"`, (r,g,b)); первый прямоугольник в примере меняет его |
| `height` | `float` | `2.0` | высота. **Принимает** любое положительное число; второй прямоугольник в примере использует `height=1.6` |
| `width` | `float` | `4.0` | ширина. **Принимает** любое положительное число; второй прямоугольник в примере использует `width=2.4` |
| `grid_xstep` | `float \| None` | `None` | **не изменяйте**: если его заполнить, внутри прямоугольника появляется группа под-объектов линий сетки (`submobjects` получает слой, и после этого `set_color` / `MoveToTarget` / `Create` ведут себя иначе, чем у чистого прямоугольника). Более контролируемый способ получить «прямоугольник с сеткой» — `VGroup(rectangle, hand-drawn lines)`; третий прямоугольник в примере заполняет его только чтобы продемонстрировать эффект |
| `grid_ystep` | `float \| None` | `None` | **не изменяйте**: то же, что выше |
| `mark_paths_closed` | `bool` | `True` | **не изменяйте**: флаг замкнутости пути; его изменение влияет на проверку заливки |
| `close_new_points` | `bool` | `True` | **не изменяйте**: замыкаются ли новые точки автоматически |

#### Пример: изменение цвета / ширины и высоты / добавление внутренней сетки

Три прямоугольника рядом: по умолчанию 4×2, с явными `width` / `height` и с внутренней сеткой через `grid_xstep` / `grid_ystep`. Значения параметров напечатаны на каждой подписи.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— по умолчанию 4x2 ——
        r1 = Rectangle(color=BLUE)   # параметр color: по умолчанию WHITE
        r1.move_to([-4.4, 1.4, 0])   # по умолчанию width=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=0.6)   # нарисовать прямоугольник по умолчанию + подпись

        # —— width / height заданы явно ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # параметры "width / height"
        r2.move_to([0, 1.4, 0])   # узкий и низкий
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=0.6)   # нарисовать пользовательский размер + подпись

        # —— grid_xstep / grid_ystep: нарисовать сетку внутри прямоугольника ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # параметры "grid_xstep / grid_ystep"
        r3.move_to([4.4, 1.4, 0])   # внутренняя область разбита на маленькие ячейки
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=0.6)   # нарисовать прямоугольник с сеткой + подпись
        win.play(Wait(0.4))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: Square —— side_length доступен для чтения и записи ============
```

Что делает этот код: все три прямоугольника рисуются через `Create`, у каждого есть строка подписи с его значениями параметров. Первый использует только `color` (размер берётся по умолчанию 4×2); второй явно меняет `width` / `height` на 2.4/1.6, так что сразу видно, что «ширина и высота — это ровно эти два числа»; третий задаёт и `grid_xstep=0.8`, и `grid_ystep=0.6`, поэтому внутри прямоугольника появляется дополнительный слой под-объектов сетки (именно поэтому в таблице сказано не изменять их). `mark_paths_closed` / `close_new_points` остаются со значениями по умолчанию.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> Примечание: `width` / `height` задают размер только при создании; чтобы изменить размер потом, используйте `scale()` / `stretch()`; только `grid_*step` добавляет под-объекты внутрь прямоугольника, и `get_vertices()`, `Create` и `set_color` тоже действуют на эти линии сетки.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | длина стороны. При создании можно передать любое положительное число; **это также атрибут, доступный для чтения и записи** — запись `sq.side_length = 2.6` после создания сразу масштабирует фигуру до новой длины стороны (через `scale()`, без перестроения объекта). Пример демонстрирует оба варианта |

#### Пример: передача `side_length` при создании / изменение `side_length` после

Один использует значение по умолчанию 2.0, второму при создании задают 1.2, а третий записывает `side_length = 2.6` сразу после отрисовки.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # side_length по умолчанию=2.0
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=0.6)   # нарисовать квадрат по умолчанию + подпись

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # параметр "side_length"
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=0.6)   # нарисовать маленький квадрат + подпись

        # —— side_length — атрибут, доступный для чтения и записи: присваивание сразу меняет фигуру ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=0.6)   # сначала нарисовать его размером по умолчанию
        sq3.side_length = 2.6   # по умолчанию 2.0; присваивание сразу меняет фигуру (без перестроения)
        win.play(Wait(0.5))   # удержать после присваивания, чтобы изменение было видно
        win.close()   # закрыть окно RTM


# ===== Пример 3: RoundedRectangle —— радиус угла (один / четыре разных) ==
```

Что делает этот код: первые два квадрата отличаются только `side_length` (значение по умолчанию 2.0 и 1.2), и рядом видно, что длина стороны — это ровно одно это число. Третий сначала рисуется размером по умолчанию, а после отрисовки записывается `sq3.side_length = 2.6` — в видео он увеличивается на месте, потому что сеттер внутри выполняет `scale()` на `value / current side length`. Так что оба пути — «задать при создании» и «изменить после» — хорошо видны в одном видео.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> Примечание: `side_length` читает **фактическое расстояние между двумя соседними точками**, которое остаётся корректным после 3D-поворота; запись эквивалентна `scale(new value / old value)`, поэтому заливка и ширина обводки тоже масштабируются пропорционально.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | радиус угла. **Принимает** одно число (все четыре угла с одинаковым радиусом) или список длиной 4 (в порядке верхний левый → верхний правый → нижний правый → нижний левый, по одному на угол); пример демонстрирует оба варианта |
| `width` / `height` | `float` | `4.0` / `2.0` | наследуются от `Rectangle`; в примере явно заданы 3.4×1.6 |

#### Пример: один радиус / разный радиус для каждого угла

Сверху — `corner_radius=0.5` (все четыре угла одинаковые), снизу — `corner_radius=[0.05, 0.35, 0.65, 1.0]` (постепенно более скруглённые от верхнего левого к нижнему левому).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # параметр "corner_radius=0.5"
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=0.6)   # все четыре угла с одинаковым радиусом + подпись

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # параметр "corner_radius=[четыре значения]"
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=0.6)   # разный радиус на каждом углу + подпись
        win.play(Wait(0.4))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: Cutout —— вырезание отверстий из основной фигуры ==============
```

Что делает этот код: два скруглённых прямоугольника одинакового размера 3.4×1.6, единственное различие — способ записи `corner_radius`. Сверху задано одно число 0.5, поэтому все четыре угла скруглены одинаковым радиусом; снизу задан список из четырёх элементов, и углы идут от 0.05 до 1.0, постепенно становясь более скруглёнными, что сразу показывает порядок списка: верхний левый → верхний правый → нижний правый → нижний левый.

Скруглённые углы — это настоящие дуги (построенные тесселяцией Безье, а не фаски); запись `Rectangle(..., corner_radius=0.3)` также преобразуется в этот класс.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> Примечание: когда радиус больше половины ширины / половины высоты, дуги двух соседних углов накладываются друг на друга и фигура вырождается в «капсулу»; чтобы ясно увидеть разницу между четырьмя углами, увеличьте `width` / `height` и попробуйте снова.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | обязательно | основная фигура. **Принимает** любой `VMobject`; в примере передаётся прямоугольник с заливкой |
| `*mobjects` | `VMobject...` | обязательно | фигуры для вырезания; **принимает** любое их количество; в примере вырезаются круглое отверстие + треугольное отверстие |

#### Пример: круглое отверстие + треугольное отверстие

Сначала рисуется основной прямоугольник, затем он заменяется на `Cutout(main, Circle, Triangle)` — каждая из трёх фигур сохраняет свой цвет / обводку (у отверстий задана только обводка).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # основная фигура (с заливкой)
        # параметры "main_shape / *mobjects": каждая следующая фигура вырезается из основной
        cut = Cutout(main,
                     Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0]),   # вырезать круглое отверстие
                     Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0]))   # и вырезать треугольное отверстие
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=0.5)   # сначала нарисовать основную фигуру
        win.play(Create(cut), FadeIn(cap), run_time=0.8)   # заменить на фигуру с отверстиями + подпись
        win.play(Wait(0.4))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: ConvexHull —— выпуклая оболочка семейства точек =======
```

Что делает этот код: сначала рисуется основной прямоугольник с заливкой, затем на втором шаге `Create(cut)` подставляет `Cutout(main, circle, triangle)` — `main_shape` — это основная фигура, а каждая следующая фигура объединяется с той же заливкой как **обратный подпуть**. В видео видно, что после замены внутри прямоугольника появляются два набора обводок — для круга и треугольника; количество `*mobjects` не ограничено, в примере переданы две.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> Примечание: то, «вырезано» ли отверстие, определяется только правилом заливки, а не «тем, где размещена фигура» — когда у фигур-отверстий задана только обводка (`fill_opacity=0`), заливка основной фигуры закрывает внутренность отверстий, и это выглядит просто как «нарисованный круг»; чтобы отверстия действительно показывали фон, включите `fill_opacity` и у отверстий или переключите всё на `Difference` (см. [Булевы операции](05-Boolean-Operations.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*points` | `array-like...` | обязательно | входной набор точек. **Принимает** любое количество точек (списки, массивы и `Dot` можно смешивать); порядок точек не важен, а внутренние точки отбрасываются |
| `tolerance` | `float` | `1e-05` | **не изменяйте**: допуск для проверки коллинеарности; при его увеличении почти коллинеарные точки могут считаться одним ребром |

#### Пример: выпуклая оболочка семи разбросанных точек

Сначала семь точек рисуются жёлтыми точками, затем поверх них накладывается минимальный выпуклый многоугольник из `ConvexHull(*pts)` (зелёный, полупрозрачный).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # семь нерегулярных точек
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # сначала нарисовать точки
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # параметры "*points / tolerance"
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=0.5)   # разбросанные точки
        win.play(FadeIn(hull), FadeIn(cap), run_time=0.8)   # выпуклая оболочка + подпись
        win.play(Wait(0.4))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: `pts` — это семь нерегулярно разбросанных точек; `FadeIn(dots)` сначала рисует точки, затем `FadeIn(hull)` накладывает `ConvexHull(*pts)` — зелёный многоугольник точно охватывает все точки: пять внешних точек становятся вершинами, а две средние остаются внутри. Порядок набора точек не важен, `tolerance` остаётся по умолчанию.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> Примечание: задавайте как минимум 3 точки, меньшее количество вырождается в отрезок / точку; `tolerance` — это допуск коллинеарности, поэтому не трогайте его, если только точек не очень много и вы не проверили вручную.

---

См. также: [Многоугольники и звёзды (1)](03-Polygons-and-Stars.md) · [Булевы операции](05-Boolean-Operations.md) · [Стили VMobject](07-VMobject-Styles.md)