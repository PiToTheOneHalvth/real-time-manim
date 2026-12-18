# Стили VMobject (2): непрозрачность, блик и работа с путями

Продолжая [Стили VMobject (1)](07-Стили-VMobject-1-заливка-обводка-и-стиль-всего-объекта.md): оставшиеся методы стилей `VMobject` — непрозрачность, градиенты блика, сглаживание/обрезка путей, стили концов линий и так далее. Для каждого метода приведён один пример, и каждый пример один раз изменяет все **заполняемые параметры** этого метода.

## Параметры

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `opacity` | `float` | обязательный | от 0 до 1. **Принимает** любое число от 0 до 1; изменяет заливку и обводку одновременно (в примере сравниваются 0.25 / 0.6 / 1.0) |
| `family` | `bool` | `True` | изменять ли также субмобъекты. При `True` контейнер и его субмобъекты становятся прозрачнее; при `False` изменяется только сам контейнер, а субмобъекты сохраняют собственную непрозрачность (в примере сравниваются оба варианта рядом) |

#### Пример: три уровня непрозрачности + два значения `family`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        # —— три уровня непрозрачности: 0.25 / 0.6 / 1.0 (1.0, если не вызывать) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # параметр "opacity": заливка и обводка меняются вместе
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # рисуем по одному + подпись

        # —— family: на одном и том же VGroup True изменяет и субмобъекты, False — только контейнер ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # параметр "family=True": контейнер и субмобъекты становятся прозрачнее вместе
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # оба субмобъекта становятся прозрачнее

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # параметр "family=False": изменяется только контейнер
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # субмобъекты сохраняют свои 0.9
        win.play(Wait(1.6))   # пауза для сравнения двух групп
        win.close()   # закрываем окно RTM


# ===== Пример 2: set_sheen / set_sheen_direction —— градиент блика =======
```

Что делает этот код: три квадрата в первом ряду получают `opacity` 0.25 / 0.6 / 1.0, поэтому чем правее, тем плотнее.

Два `VGroup` ниже (квадрат + круг) оба используют 0.3, и единственное различие — `family`: слева `True` делает субмобъекты тоже прозрачными; справа `False` изменяет только сам контейнер, и два субмобъекта сохраняют свои 0.9, поэтому они по-прежнему выглядят плотными.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> Примечание: `set_opacity` изменяет заливку и обводку **одновременно**, чем и отличается от `set_fill(BLUE, 0.3)`. На листовом объекте `family` не даёт видимой разницы; только на контейнере (`VGroup`/`Text`) можно различить эти два значения.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `factor` | `float` | обязательный | сила блика. 0 отключает его (возврат к плоскому цвету); 0.2–1.5 — обычный диапазон; в примере используются 0.0 / 0.6 / 1.5 |
| `direction` | `array-like \| None` | `None` | направление градиента; если не указано, используется существующее `sheen_direction` объекта; в примере используются `UP` / `RIGHT` по одному разу |
| `family` | `bool` | `True` | применять ли к субмобъектам |
| `set_sheen_direction(direction, family=True)` | метод | — | изменяет только направление, используя последний `factor` для силы (в примере сначала вызывается `set_sheen(1.0, UP)`, а затем направление меняется на `DOWN`) |

#### Пример: три уровня силы + два направления + изменение направления отдельно

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        # —— три уровня factor ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # параметры "factor / direction=UP"
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 отключает / 0.6 / 1.5

        # —— направление переключено на RIGHT, поэтому блик идёт слева направо ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # параметр "direction=RIGHT"
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: изменяет только направление, используя последний factor для силы ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # сначала используем UP
        sq3.set_sheen_direction(DOWN)   # затем меняем только направление (family по умолчанию True)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # пауза, чтобы увидеть направление градиента
        win.close()   # закрываем окно RTM


# ===== Пример 3: make_smooth —— превращение ломаной в гладкую кривую ======
```

Что делает этот код: три синих квадрата выше различаются только `factor` — 0 даёт плоский цвет, 0.6 — слабый блик, а 1.5 почти превращается в градиент от белого к синему.

Два нижних демонстрируют направление отдельно: бирюзовый квадрат с `direction=RIGHT` становится градиентом слева направо; фиолетовый квадрат сначала вызывает `set_sheen(1.0, UP)`, а затем меняет направление с помощью `set_sheen_direction(DOWN)`, не передавая силу снова.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> Примечание: блик — это градиент **заливки**; обводка не участвует. `direction` задаёт направление градиента (блик находится на **противоположном** конце), поэтому `UP` выглядит как «ярко сверху, темно к низу». Можно рисовать и многоцветные пользовательские градиенты (движок берёт первую и последнюю остановки и запускает нативный линейный градиент).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

Без параметров; вызывается непосредственно у объекта. Превращает угловые точки текущего пути в гладкие опорные точки (эквивалентно `change_anchor_mode("smooth")`), для «превращения ломаной в кривую».

#### Пример: одна и та же ломаная, нетронутая и сглаженная, рядом

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # вершины ломаной
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # нетронутая (с углами)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # копия для сглаживания
        smoothed.make_smooth()   # превращаем угловые точки в гладкие опорные: ломаная становится кривой
        raw.shift(DOWN * 1.4)   # сверху: нетронутая
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # сначала смотрим на ломаную
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # затем тот же путь после сглаживания
        win.play(Wait(1.6))   # пауза для сравнения
        win.close()   # закрываем окно RTM


# ===== Пример 4: make_jagged —— превращение гладкой кривой обратно в ломаную ===
```

Что делает этот код: один и тот же набор вершин рисуется дважды — серый сохраняет углы, а зелёный вызывает `make_smooth()`. Два пути рисуются один за другим, и зелёный на каждом исходном углу становится дугой: это и есть «превращение ломаной в кривую»; количество и положение вершин не меняются, различается только режим опорных точек.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> Примечание: `make_smooth()` изменяет объект **на месте** (возвращает `self`, поэтому его можно объединять в цепочку); чтобы сохранить исходную ломаную, сделайте `poly.copy().make_smooth()`.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

Без параметров. Обратный к `make_smooth()`: превращает гладкие опорные точки обратно в углы (эквивалентно `change_anchor_mode("jagged")`).

#### Пример: один и тот же круг, нетронутый и в «полигональной версии»

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # круг изначально гладкий
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # превращаем гладкие опорные обратно в углы: круг становится многоугольником
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # сначала смотрим на круг
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # затем «полигональный круг» того же радиуса
        win.play(Wait(1.6))   # пауза для сравнения
        win.close()   # закрываем окно RTM


# ===== Пример 5: pointwise_become_partial —— обрезка участка вдоль пути ===
```

Что делает этот код: два круга одинакового радиуса; после того как правый вызывает `make_jagged()`, его контур становится многоугольником (количество точек не меняется, и сегменты больше не переходят плавно), что сразу показывает: он переключает режим опорных точек на том же наборе точек, а не действительно перестраивает многоугольник.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> Примечание: после `make_jagged` объект остаётся VMobject и по-прежнему доступен для заливки, только его контур больше не кривая; чтобы восстановить кривую, снова вызовите `make_smooth()`.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | обязательный | исходный объект (читается его путь) |
| `a` | `float` | обязательный | начальная доля от 0 до 1 (вдоль пути) |
| `b` | `float` | обязательный | конечная доля от 0 до 1; `[0, 1]` — весь путь |

#### Пример: четыре четвертных сегмента + весь путь

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        # —— один и тот же круг, обрезаем по одному участку [a, b] за раз, четыре раза ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # параметры "a / b"
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # исходный объект
            part = Circle(radius=0.9)   # объект, принимающий обрезанный результат
            part.pointwise_become_partial(src, a, b)   # параметры "vmobject / a / b"
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # четыре четвертных дуги

        # —— [0, 1] — это весь путь (та же длина, что и у исходного объекта) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: весь путь
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрываем окно RTM


# ===== Пример 6: get_stroke_width —— чтение текущей ширины обводки =======
```

Что делает этот код: круг того же радиуса служит источником, и четыре «принимающих объекта» вызывают `pointwise_become_partial(src, a, b)`, поэтому каждый получает только четвертную дугу, со своим `[a, b]` в подписи. Последний, `[0, 1]`, получает весь путь, с длиной дуги, идентичной исходному объекту — это основной метод для эффектов «показать только участок», таких как `ShowPassingFlash`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> Примечание: `a > b` не вызывает ошибку, но получается обратный (пустой / назад) путь; `a == b` вырождается в точку. При создании эффекта развёртки обычно фиксируют `b - a` и сдвигают это окно вдоль пути.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` читает текущую ширину обводки; `True` читает ширину фоновой обводки (0, если она никогда не задавалась) |

Возвращает `float`.

#### Пример: читаем ширину обводки → меняем → читаем снова

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # начальная ширина обводки равна 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # показание 4.0

        ln.set_stroke(width=14)   # меняем ширину обводки
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # линия становится толще
        win.play(FadeIn(info), run_time=0.8)   # показание становится 14.0

        # —— background=True: читает «ширину фоновой обводки» (0 по умолчанию и 0, если она никогда не задавалась) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # параметр "background=True"
        win.play(Wait(1.6))   # пауза, чтобы увидеть показания
        win.close()   # закрываем окно RTM


# ===== Пример 7: set_cap_style —— три стиля концов линий ============
```

Что делает этот код: сначала рисуется линия с `stroke_width=4`, и показание `get_stroke_width()` выводится в подписи (4.0); затем `set_stroke(width=14)` утолщает линию, и то же показание становится 14.0; последняя строка показывает показание `background=True` — это канал «фоновой обводки», который у этого объекта никогда не задавался, поэтому оно равно 0.0.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> Примечание: показание — это ровно то значение, которое вы задали при создании / в `set_stroke` (оно не меняется при `scale()`), поэтому при использовании его для компенсации ширины обводки нужно самостоятельно умножить на коэффициент масштаба.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | обязательный | стиль концов линий. Принимаемые значения: `CapStyleType.ROUND` (круглый) / `BUTT` (плоский, останавливается точно на конечной точке) / `SQUARE` (квадратный, выступает на половину ширины обводки за каждый конец) / `AUTO` (следует настройке обводки по умолчанию) |

#### Пример: три стиля концов, видимые только на толстой линии

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        from manim import CapStyleType   # перечисление трёх стилей концов
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # параметр "cap_style"
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # только на толстой линии концы становятся видимыми
            ln.set_cap_style(style)   # параметр "cap_style=CapStyleType.%s" % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # три конца появляются по очереди
        win.play(Wait(1.6))   # пауза для сравнения
        win.close()   # закрываем окно RTM


# ===== Пример 8: change_anchor_mode —— два режима, smooth / jagged ======
```

Что делает этот код: три линии одинаковой длины и толщины (`stroke_width=40`) получают `ROUND` / `BUTT` / `SQUARE` сверху вниз: круглый конец выступает полукругом с обеих сторон, плоский останавливается точно на конечной точке, а квадратный выступает на половину ширины обводки за каждую сторону (поэтому выглядит самым длинным). На тонкой линии эти три почти неразличимы, поэтому для демонстрации нужна толстая линия.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> Примечание: это свойство **обводки**, и оно влияет только на два конца открытого пути; у замкнутого пути (круг, прямоугольник) нет конечных точек, поэтому установка не даёт видимой разницы.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mode` | `str` | обязательный | принимает только два значения: `"smooth"` (гладкий) и `"jagged"` (угловой), которые являются именно тем переключателем, что лежит в основе `make_smooth`/`make_jagged` |

#### Пример: один и тот же набор вершин в гладком режиме и в угловом режиме

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # параметр "mode="smooth""
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # параметр "mode="jagged""
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # гладкий режим
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # угловой режим
        win.play(Wait(1.6))   # пауза для сравнения
        win.close()   # закрываем окно RTM


# ===== Пример 9: apply_function —— собственная деформация и опорная точка ===
```

Что делает этот код: один и тот же набор вершин рисуется дважды: один с `change_anchor_mode("smooth")`, другой с `"jagged"`, два режима один над другим — зелёный изогнут на углах, а оранжевый имеет жёсткие углы; `make_smooth()` / `make_jagged()` — всего лишь обёртки вокруг этих двух значений.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> Примечание: `mode` принимает только две строки `"smooth"`/`"jagged"` (запись `"corners"` из ранних документаций неверна и вызывает `ValueError`).

### `VMobject.apply_function` (`about_point` / `about_edge` не влияют в upstream)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `callable` | обязательный | функция, принимающая точку и возвращающая новую точку; **принимает** любое поточечное отображение (в примере приводятся четыре: волна, масштабирование, масштабирование + перенос и сжатие только по y) |
| `about_point` | `array-like \| None` | `None` | **не рассчитывайте на него**: `apply_function` в ManimCE 0.21 не читает этот параметр — передаёте вы его или нет, результат абсолютно одинаков (при тестировании все четыре варианта оказываются центрированными в одном и том же месте), тогда как RTM преобразует относительно опорной точки, поэтому **движки рисуют по-разному**, и поэтому пример это не демонстрирует |
| `about_edge` | `array-like \| None` | `None` | то же, что выше (также игнорируется в upstream) |

#### Пример: четыре поточечных отображения

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # пишем заголовок

        # —— поточечное искажение: синусоида, меняющая x ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # параметр "function": меняем x поточечно
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # параметр "function"
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # квадрат искривляется в волнистый край

        # —— масштабируем всё: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # параметр "function": равномерное масштабирование
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # весь квадрат увеличивается

        # —— масштаб + перенос: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # параметр "function": масштабируем, затем сдвигаем всё вверх
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # уменьшен и сдвинут вверх

        # —— меняем только одну координату: сжимаем y ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # параметр "function": сжимаем только y
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # квадрат сжат
        win.play(Wait(1.6))   # пауза для сравнения
        win.close()   # закрываем окно RTM
```

Что делает этот код: каждому из четырёх квадратов задаётся одна `function`.

- Синусоида превращает вертикальные края в волну;
- `p * 1.5` масштабирует всё;
- `p * 0.8 + UP * 0.4` уменьшает и сдвигает вверх;
- `p * [1, 0.5, 1]` сжимает только y вдвое.

Все четыре поточечно записывают новые координаты, поэтому квадрат действительно деформируется (это не перенос всего объекта), и `function` должна возвращать три числа `[x, y, z]`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> Примечание: `function` получает **абсолютные координаты** (не координаты относительно центра объекта), поэтому `p * 1.5` сдвигает объект от начала координат — чтобы масштабировать его на месте, нужно самостоятельно написать `center + (p - center) * 1.5` (сначала вычислите `center` и сохраните в переменной).

---

См. также: [Стили VMobject (1)](07-Стили-VMobject-1-заливка-обводка-и-стиль-всего-объекта.md) · [Базовые фигуры](01-Базовые-фигуры-1-дуги-окружности-и-точки.md) · [Линии и стрелки](02-Линии-и-стрелки-1-отрезки-штриховые-линии-и-стрелки.md)
