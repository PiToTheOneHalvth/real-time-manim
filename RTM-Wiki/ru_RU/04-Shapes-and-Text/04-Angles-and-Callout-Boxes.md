# Углы и выносные рамки (1): углы и рамки выделения

`Angle`/`RightAngle` находятся в `line.py`, классы выносных рамок — в `shape_matchers.py`. Каждый пример один раз изменяет каждый из **заполняемых параметров** функции, последовательно соединяя изменения в одном видео для сравнения.

## Параметры

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `line1` | `Line` | обязательный | первая сторона. **Принимает** любую `Line`/`Arrow` (в примере обе стороны начинаются из одной точки) |
| `line2` | `Line` | обязательный | вторая сторона. Один объект можно использовать для отметки только одного угла; чтобы отметить два угла, передайте две копии |
| `radius` | `float \| None` | `None` | радиус дуги отметки. **Принимает** любое положительное число; если не указан, вычисляется по двум сторонам (в примере используются значения от 0.45 до 1.5 в трёх случаях) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | выбор одного из четырёх квадрантов: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; в примере нарисованы все четыре |
| `other_angle` | `bool` | `False` | нарисовать другую сторону (рефлекторный угол). В примере для `True` даётся большая красная дуга |
| `dot` | `bool` | `False` | добавить точку внутри дуги (чтобы указать «размер угла») |
| `dot_radius` | `float \| None` | `None` | радиус точки; если не указан, равен 1/10 радиуса дуги |
| `dot_distance` | `float` | `0.55` | относительное положение точки: 0 в вершине, 1 на дуге |
| `dot_color` | `ManimColor` | `WHITE` | цвет точки (в примере используется жёлтая точка) |
| `elbow` | `bool` | `False` | использовать прямой угол-«локоть» вместо дуги (самый простой способ нарисовать прямой угол) |
| `get_value(degrees=False)` | метод | — | **не использовать**: ошибка в upstream ManimCE 0.21 — у `Angle` нет атрибута `angle_value`, поэтому оба движка падают. Чтобы прочитать угол, используйте разность `get_angle()` двух сторон (именно это делает последний блок примера) |

#### Пример: radius / четыре квадранта / рефлекторный угол / точка / прямой угол-«локоть»

Четыре значения `quadrant` в одном ряду, затем по очереди `other_angle=True`, семейство `dot` и `elbow=True`, каждая ячейка с подписью параметра.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— четыре значения quadrant: один и тот же угол, дуга отметки рисуется в разных квадрантах ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # параметр "quadrant"
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # параметр "line1"
            l2 = Line(ORIGIN, UP * 1.6)   # параметр "line2"
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # параметры "radius / quadrant"
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.5, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=0.5)   # рисовать углы по одному + подписи квадрантов

        # —— other_angle (рефлекторный угол) + семейство dot: добавить точку внутри дуги и изменить её радиус/положение/цвет ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # параметр "other_angle=True"
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.6, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # рефлекторный угол + подпись

        l1b = Line(ORIGIN, RIGHT * 1.6)   # ещё одна копия второй стороны (один объект может отмечать только один угол)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # параметры "dot / dot_radius / dot_distance / dot_color"
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.6, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # с точкой + подпись

        # —— elbow=True: использовать прямой угол-«локоть» вместо дуги; get_value() считывает значение угла ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # параметр "elbow=True"
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() сломан в upstream ManimCE 0.21 (у Angle нет атрибута angle_value,
        # оба движка падают), поэтому здесь мы читаем то же значение из разности углов направления двух сторон
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # разность двух углов направления = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=0.6)   # «локоть» + считанное значение угла
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: Angle.from_three_points —— угол по трём точкам ======
```

Что делает этот код: первый ряд — четыре группы с одинаковыми двумя сторонами, меняется только `quadrant`, поэтому дуги отметки четырёх квадрантов появляются одна за другой — с первого взгляда видно, что этот параметр выбирает, «с какой стороны рисуется дуга». После этого:

- `other_angle=True` рисует красный рефлекторный угол с другой стороны;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` помещают точку внутри дуги, причём её положение, размер и цвет можно настраивать;
- в конце `elbow=True` заменяет дугу прямым углом-«локтём» и выводит `90.0` из разности углов направления двух сторон в подпись (`get_value()` сам по себе сломан в upstream, см. таблицу параметров).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> Примечание: если `radius` не указан, он вычисляется по двум сторонам; при очень коротких сторонах дуга отметки прилегает к вершине, поэтому передавайте радиус явно, если нужен фиксированный размер; `quadrant` и `other_angle` — разные вещи: первый выбирает квадрант, второй — «сторону дополнительного угла»; вместе они покрывают все способы рисования четырёх направлений.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | обязательный | конечная точка первой стороны (не вершина) |
| `B` | `Point3DLike` | обязательный | **вершина**: угол отмечается в B, а стороны — это B→A и B→C |
| `C` | `Point3DLike` | обязательный | конечная точка второй стороны |
| `**kwargs` | — | — | остальные параметры такие же, как у `Angle` (в примере заданы `radius=0.7, color=GOLD`) |

#### Пример: отметка угла по трём точкам

Три белые точки задают A/B/C на экране, и угол отмечается в средней точке B — сначала рисовать `Line` не нужно.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # параметр "A": начальная точка
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # параметр "B": вершина
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # параметр "C": конечная точка
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # отметить три вершины маленькими точками
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # угол по трём точкам (B — вершина)
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), run_time=0.4)   # сначала показать точки
        win.play(Create(ang), FadeIn(cap), run_time=0.7)   # затем нарисовать угол
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: RightAngle —— длина и цвет отметки прямого угла =====
```

Что делает этот код: `a`/`b`/`c` — три экранные координаты; сначала `FadeIn(dots)` рисует три точки (чтобы можно было проверить положения), затем `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — обратите внимание, **угол отмечается в средней точке B**, а стороны — это B→A и B→C. `**kwargs` точно такой же, как у `Angle`, поэтому радиус, цвет, `dot` и прочее по-прежнему работают.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> Примечание: порядок трёх точек — A (точка на одной стороне) → B (вершина) → C (точка на другой стороне), поэтому вершину ставьте в середину; поменяйте порядок, и угол будет отмечен в другой точке, что сразу будет видно на картинке.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `line1` | `Line` | обязательный | первая сторона |
| `line2` | `Line` | обязательный | вторая сторона |
| `length` | `float \| None` | `None` | длина стороны маленького квадратного уголка. **Принимает** любое положительное число; если не указан, вычисляется по двум сторонам (в примере используются 0.25 / 0.6 / без указания) |
| `**kwargs` | — | — | общие параметры, например цвет (в примере используются красный/зелёный/синий) |

#### Пример: маленький квадратный уголок 0.25 / 0.6 / по умолчанию

Три одинаковых прямых угла, изменяются только `length` и цвет: `0.25`, `0.6` и без передачи (авто).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— length задан явно как 0.25 / 0.6, с разными цветами ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # параметр "length=0.25"
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # маленькая отметка прямого угла + подпись

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # параметр "length=0.6"
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # большая отметка прямого угла + подпись

        # —— length не указан: вычисляется по двум сторонам ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # не передавать length (по умолчанию None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=0.5)   # автоматическая длина + подпись
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: SurroundingRectangle —— цвет / buff / радиус скругления ======
```

Что делает этот код: три прямых угла рядом; `length` меняется от 0.25 к 0.6 и затем к отсутствию, маленький квадратный уголок растёт вместе с параметром и в конце принимает размер, вычисленный по двум сторонам; цвета — красный/зелёный/синий, чтобы подтвердить, что `**kwargs` тоже работает как обычно. Это сокращение для `Angle(..., elbow=True)`, и рисовать прямой угол так проще, чем вручную подбирать радиус дуги.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> Примечание: `length` — это **длина стороны** двух коротких рёбер квадратного уголка (не радиус); если сделать её слишком большой, она превысит длину самих сторон, и будет выглядеть так, будто уголок «обхватывает» угол; когда две стороны особенно короткие, передайте меньшее явное значение.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | обязательный | объекты, которые нужно обвести; **принимает** любое количество; при нескольких объектах берётся **общая ограничивающая рамка** (в примере передаются один и два объекта по одному разу) |
| `color` | `ManimColor` | `PURE_YELLOW` | цвет рамки (в примере используются красный/бирюзовый по одному разу) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | расстояние от объекта; также можно передать пару `(по горизонтали, по вертикали)` |
| `corner_radius` | `float` | `0.0` | радиус скругления углов; 0 означает острые углы |

#### Пример: один объект / большой buff со скруглёнными углами / два объекта

Слева направо: стандартная рамка, `buff=0.45` со скруглёнными углами и «обводка двух объектов вместе» (общая ограничивающая рамка).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— один объект: стандартный ярко-жёлтый, buff 0.1, без скругления углов ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # параметр "*mobjects" только с одним объектом
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)   # сначала нарисовать обводимый объект
        win.play(Create(f1), FadeIn(cap), run_time=0.5)   # затем добавить стандартную рамку + подпись

        # —— увеличенный buff + скруглённые углы + другой цвет ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # параметры "color / buff / corner_radius"
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(f2), FadeIn(cap2), run_time=0.5)   # широкая скруглённая рамка + подпись

        # —— несколько объектов: берётся общая ограничивающая рамка ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # параметр "*mobjects" с двумя объектами: общая ограничивающая рамка
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.4)
        win.play(Create(f3), FadeIn(cap3), run_time=0.5)   # общая ограничивающая рамка + подпись
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: BackgroundRectangle —— подложка / обводка / непрозрачность / buff ===
```

Что делает этот код: три рамки появляются по очереди.

- Первая ничего не передаёт и получает стандартный ярко-жёлтый цвет, buff 0.1 и острые углы.
- Вторая увеличивает `buff` до 0.45, задаёт `corner_radius` равным 0.25 и переключается на красный, поэтому рамка явно дальше от объекта и имеет скруглённые углы.
- Третья передаёт сразу два объекта (треугольник + точку), и рамка охватывает оба — сколько бы объектов ни собрал `*mobjects`, используется их общая ограничивающая рамка.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> Примечание: `buff` также может быть парой `(по горизонтали, по вертикали)`, чтобы настроить два направления отдельно; рамка рисует только обводку (без заливки), поэтому при наложении на объект она не перекрывает содержимое — если действительно нужно перекрыть, используйте вместе с `z_index` или переключитесь на `BackgroundRectangle`.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | обязательный | объекты, для которых создаётся подложка; можно несколько (подложка строится как одна ограничивающая рамка) |
| `color` | `ManimColor \| None` | `None` (считается чёрным) | цвет подложки; если не указан, подложка чёрная, что хорошо для улучшения читаемости на тёмном изображении |
| `stroke_width` | `float` | `0` | ширина обводки блока подложки; 0 означает отсутствие обводки |
| `stroke_opacity` | `float` | `0` | непрозрачность обводки |
| `fill_opacity` | `float` | `0.75` | непрозрачность заливки; 0.75 = сквозь подложку просвечивает 25% фона |
| `buff` | `float \| tuple[float, float]` | `0` | насколько подложка больше объекта |

#### Пример: стандартная чёрная подложка / цветная с обводкой / увеличенный buff

Три подложки: стандартная (75% чёрного), фиолетовая с полупрозрачной обводкой и бирюзовая с увеличенным `buff` — кольцо больше текста.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— по умолчанию: чёрная подложка с непрозрачностью 75% под белым текстом ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # значения параметров по умолчанию: color=None (считается чёрным), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.4)   # сначала положить подложку
        win.play(FadeIn(t1), run_time=0.4)   # затем добавить текст

        # —— изменить цвет + добавить обводку + настроить непрозрачность ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # параметры "color / stroke_width / stroke_opacity / fill_opacity"
        win.play(FadeIn(b2), run_time=0.4)
        win.play(FadeIn(t2), run_time=0.4)

        # —— увеличенный buff: подложка — кольцо больше текста ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # параметр "buff=0.35"
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.4)
        win.play(FadeIn(t3), run_time=0.4)   # подложка — кольцо больше текста
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 6: Cross / Underline —— два способа отрицания ====================
```

Что делает этот код: каждый блок — это «сначала `FadeIn` блока подложки, затем `FadeIn` текста», и этот порядок является порядком наложения.

- Первый ничего не передаёт: чёрная подложка с непрозрачностью 75% (на тёмной картинке она не обязательно видна, но станет очевидной, если переключиться на более светлый цвет или добавить обводку).
- Второй переключается на фиолетовый, добавляет обводку 4px и снижает заливку до 0.5.
- Третий задаёт `buff` равным 0.35, поэтому блок подложки — кольцо больше текста со всех сторон.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> Примечание: подложка — **независимый mobject**, поэтому чтобы перекрыть что-то уже находящееся в сцене, нужно сделать так, чтобы она сортировалась позже (порядок `add` или `z_index`); стандартное `color=None` считается чёрным и почти невидимо на чисто чёрном фоне — в этом и состоит его применение для «улучшения читаемости» на тёмной картинке.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | объект, который нужно зачеркнуть: положение и размер креста следуют за ним; если не указан, получается крест стандартного размера |
| `Cross.stroke_color` | `ManimColor` | `RED` | цвет креста |
| `Cross.stroke_width` | `float` | `6.0` | ширина обводки |
| `Cross.scale_factor` | `float` | `1.0` | масштаб относительно зачёркиваемого объекта |
| `Underline.mobject` | `Mobject` | обязательный | объект, который нужно подчеркнуть: длина линии автоматически равна его ширине |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | вертикальное расстояние от объекта |

#### Пример: цвет / ширина / масштаб креста + два значения buff для подчёркивания

Слева два креста (стандартный и толстый жёлтый с масштабом 1.4x), справа два подчёркивания (вплотную к тексту и далеко от него).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— Cross: положение и размер определяются зачёркиваемым объектом ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # параметр "mobject=sq": крест располагается на квадрате, а его размер следует за квадратом
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)
        win.play(Create(x1), FadeIn(cap1), run_time=0.5)

        # —— другой цвет / ширина / масштаб ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # параметры "stroke_color / stroke_width / scale_factor"
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(x2), FadeIn(cap2), run_time=0.5)

        # —— Underline: задать только ширину и buff (длина следует за шириной объекта) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # параметр "buff=0.08"
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.4)
        win.play(Create(u1), FadeIn(cap3), run_time=0.5)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # параметр "buff=0.5": дальше от текста
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.4)
        win.play(Create(u2), FadeIn(cap4), run_time=0.5)
        win.play(Wait(0.5))   # удержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: крест `Cross(sq)` автоматически заполняет квадрат; второй крест переключается на жёлтый с шириной обводки 14 и `scale_factor=1.4`, он явно больше и толще, чем круг. `Underline` принимает только объект и `buff` — длина линии всегда равна ширине объекта, поэтому `buff=0.08` прилегает к тексту, а `buff=0.5` располагается далеко от него; рядом друг с другом они делают параметр buff очевидным с первого взгляда.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> Примечание: `scale_factor` у `Cross` задаётся относительно размера **зачёркиваемого объекта**, а не является абсолютной длиной; чтобы изменить цвет/ширину `Underline`, просто используйте `**kwargs` (`color=`, `stroke_width=`), а длину не трогайте.

---

См. также: [Углы и выносные рамки (2)](04b-Labeled-Annotations.md) · [Линии и стрелки](02-Lines-and-Arrows.md) · [Стили VMobject](07-VMobject-Styles.md)