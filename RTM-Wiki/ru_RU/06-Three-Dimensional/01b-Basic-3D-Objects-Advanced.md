# Базовые 3D-объекты (2): отрезки, стрелки и тела вращения

Продолжая предыдущую страницу, здесь рассматриваются толстый 3D-отрезок `Line3D`, 3D-стрелка `Arrow3D` и два тела вращения `Cone` / `Cylinder`, построенные на основе заметаемой поверхности.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

Цилиндр с толщиной, используемый как «линия» в 3D-пространстве; `Arrow3D` — его подкласс. Методы класса `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` строят параллельный/перпендикулярный отрезок.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start` | `Point3DLike` или `Mobject` | `LEFT` | начальная точка; **принимает** `[x, y, z]` или другой mobject (его центр берётся автоматически) |
| `end` | `Point3DLike` или `Mobject` | `RIGHT` | конечная точка |
| `thickness` | `float` | `0.02` | радиус цилиндра (толщина линии); **принимает** любое положительное число, в примере используется `0.06`, чтобы было лучше видно |
| `color` | `ParsableManimColor \| None` | `None` | цвет; `None` сохраняет белый по умолчанию |
| `resolution` | `int \| tuple[int,int]` | `24` | int = количество точек выборки; передача `(u, v)` также управляет количеством ячеек шахматного узора |
| `**kwargs` | `Any` | — | передаются в `Cylinder` (`stroke_width`, `fill_opacity`, …) |

#### Пример: вариации `Line3D`

Более толстый жёлтый основной отрезок, нарисованный по частям с помощью `Create`, с двумя опорными отрезками, построенными методами класса `parallel_to` / `perpendicular_to`, и поворотом на 90°, показывающим пространственное соотношение.

```python
from real_time_manim import ThreeDScene, Line3D, Text, \
    GREY_B, YELLOW, UP, DOWN, DEGREES, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала привяжите его к окну (в этом примере Create идёт через win.play и не требует привязки)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # более толстый жёлтый основной отрезок
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # отрезок через заданную точку, параллельный основному отрезку
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # отрезок через заданную точку, перпендикулярный основному отрезку
        self.add(para, perp)   # сначала добавить два опорных отрезка в сцену
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Create(line), run_time=0.8)   # нарисовать основной отрезок по частям
        win.play(Wait(0.5))   # пауза 0.5 с, чтобы увидеть соотношение параллельности/перпендикулярности
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # анимировать поворот на 90°
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он размещает два опорных отрезка.

- Один строится с помощью `Line3D.parallel_to(main segment, point=..., length=4)`, проходит через заданную точку и параллелен основному отрезку.
- Другой строится с помощью `perpendicular_to` и перпендикулярен основному отрезку.

Затем `Create` рисует жёлтый основной отрезок по частям от начала до конца; после паузы 0.5 с выполняется поворот на 90°, подтверждая сбоку, что соотношение параллельности/перпендикулярности трёх отрезков сохраняется в 3D-пространстве.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> Примечание:
>
> - `Create` работает в RTM (`Line3D` поддерживает отрисовку по частям).
> - **Проверено 2026-10-17**: в этом примере единственное, что действительно требует привязки `self.play = win.play`, — это `move_camera` (он внутренне вызывает `self.play`, поэтому без привязки поворот не будет двигаться); `Create` воспроизводится напрямую как `win.play(Create(...))`, минуя `Scene.play`, поэтому он рисуется даже без привязки.
> - Значение по умолчанию `thickness=0.02` очень тонкое; в ролике оно увеличено до 0.06, чтобы его было видно.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

3D-стрелка, состоящая из цилиндрического стержня + конического наконечника (подкласс `Line3D`), используется для векторов осей, направлений силы/скорости; `get_end()` возвращает координаты наконечника.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | начальная точка |
| `end` | `Point3DLike` | `RIGHT` | конечная точка (расположение наконечника стрелки) |
| `thickness` | `float` | `0.02` | радиус стержня |
| `height` | `float` | `0.3` | высота конуса; **принимает** любое положительное число |
| `base_radius` | `float` | `0.08` | радиус основания конуса |
| `color` | `ParsableManimColor` | `WHITE` | цвет всей стрелки |
| `resolution` | `int \| tuple[int,int]` | `24` | количество точек выборки стержня |
| `**kwargs` | `Any` | — | передаются в `Line3D`/`Cone` |

#### Пример: вариации `Arrow3D`

Белая стрелка по умолчанию в сравнении с красной стрелкой с «большим конусом» (`height=0.6`, `base_radius=0.18`), с сопровождающей меткой, созданной из координат наконечника, считанных через `get_end()`.

```python
from real_time_manim import ThreeDScene, Arrow3D, Text, \
    GREY_B, RED, YELLOW, UP, UR, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала привяжите его к окну
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # белая 3D-стрелка по умолчанию
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # красная стрелка: увеличенный конус
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # отформатировать координаты наконечника в метку
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # разместить рядом с наконечником стрелки
        self.add_fixed_orientation_mobjects(tip)   # зафиксировать только ориентацию: текст смотрит на камеру, но остаётся в 3D-пространстве
        self.add(a, b, tip)   # добавить две стрелки и метку в сцену
        print("arrow tip:", a.get_end())   # также вывести копию в консоль
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # задать наклонный вид
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть две стрелки
        self.move_camera(theta=-150 * DEGREES, run_time=1.2)   # анимировать поворот на 90°
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: он размещает две 3D-стрелки.

- Белая использует все значения по умолчанию.
- Красная делает стержень толще (`thickness=0.08`) и увеличивает конус (`height=0.6`, `base_radius=0.18`), показывая с первого взгляда, что конус можно настраивать отдельно.

Затем `a.get_end()` считывает координаты наконечника белой стрелки и форматирует их в текстовую метку, закреплённую рядом с наконечником (`add_fixed_orientation_mobjects` фиксирует только ориентацию, поэтому текст всегда смотрит на камеру). При повороте на 90° метка следует за наконечником по кадру.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> Примечание: `end` — это расположение **наконечника стрелки**, а не конец стержня, поэтому конус немного выступает за `end` (на высоту конуса `height`). Чтобы направить стрелку «из A в B», передайте координаты B непосредственно как `end`.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

Конус, задаваемый радиусом основания и высотой (подкласс `Surface`), с вершиной вдоль `direction`; `set_direction()` меняет ориентацию, а `get_start()/get_end()` возвращают центр основания / вершину.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | радиус основания; **принимает** любое положительное число |
| `height` | `float` | `1` | высота от основания до вершины |
| `direction` | `Vector3DLike` | `Z_AXIS` | направление вершины (конус поворачивается вдоль него) |
| `show_base` | `bool` | `False` | рисовать ли диск основания; **принимает** `True` / `False` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | диапазон азимута; можно вырезать конус в форме веера (например, `(0, PI)` для половины оборота) |
| `u_min` | `float` | `0` | радиус у вершины (>0 даёт «усечённый» конус) |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | цвета шахматного узора; `False` означает однотонный цвет |
| `**kwargs` | `Any` | — | передаются в `Surface` (`fill_color`, `resolution`, …) |

#### Пример: вариации `Cone`

Слева стандартный конус с диском основания (`show_base=True`); справа конус в форме веера, вырезанный с помощью `u_min=0.5` (усечённая вершина) + `v_range=(0, PI)` (только половина оборота).

```python
from real_time_manim import ThreeDScene, Cone, Text, \
    GREEN, GREY_B, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала привяжите его к окну
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        a = Cone(base_radius=1, height=2, show_base=True)   # стандартный конус с диском основания
        a.shift(LEFT * 2.5)   # разместить слева
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # усечённая вершина + только половина оборота
        b.set_color(GREEN)   # перекрасить: параметр "color=" у подкласса Surface не действует; вызывайте set_color после создания
        b.shift(RIGHT * 2.5)   # разместить справа
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # метка слева внизу
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN)   # метка справа внизу
        self.add(a, b, tag1, tag2)   # добавить два конуса и метки в сцену
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # задать наклонный вид
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть разницу форм
        self.move_camera(theta=-120 * DEGREES, run_time=1.2)   # анимировать поворот на 90°
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: слева он размещает стандартный конус с `show_base=True`, его основание закрыто диском; правый изменяет три вещи сразу:

- `u_min=0.5` срезает вершину, превращая конус в усечённый.
- `v_range=(0, PI)` создаёт только половину оборота по азимуту, получается «разрезанный пополам конус».
- и он перекрашивается в зелёный с помощью `.set_color(GREEN)` (параметр `color=` не действует; см. примечание ниже).

Поворот на 90° в сторону показывает срезанное сечение и уплощённую вершину.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> Примечание:
>
> - `u_min > 0` усекает вершину конуса, оставляя сверху круглое отверстие радиусом `u_min`.
> - После обрезки `v_range` конус становится «открытым», и внутрь видно напрямую.
> - `direction` по умолчанию равно `Z_AXIS` (вершина вверх); если передать `RIGHT`, конус ложится набок.
> - Для перекрашивания **не** пишите `Cone(..., color=GREEN)` — подкласс `Surface` поглощает `color=` во время создания до генерации граней, поэтому цвет не действует (поведение вышестоящей библиотеки, одинаково в обоих движках); правильная форма — вызвать `.set_color(...)` после создания (как в примере) или передать `checkerboard_colors=False, fill_color=...`.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

Цилиндр с `direction` в качестве центральной оси (подкласс `Surface`), по умолчанию с верхней и нижней крышками; это базовый класс `Line3D`. Обычно используются `set_direction()` и `add_bases()`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | радиус |
| `height` | `float` | `2` | высота вдоль центральной оси |
| `direction` | `Vector3DLike` | `Z_AXIS` | направление центральной оси; **принимает** векторы направления, такие как `Z_AXIS`, `RIGHT` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | диапазон азимута; возможен полуцилиндр (например, `(0, PI)`) |
| `show_ends` | `bool` | `True` | рисовать ли верхнюю/нижнюю крышки; **принимает** `True` / `False` |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | разрешение выборки |
| `**kwargs` | `Any` | — | передаются в `Surface` |

#### Пример: вариации `Cylinder`

Слева цилиндр по умолчанию (с верхней и нижней крышками); справа `show_ends=False` + `v_range=(0, PI)` половина оборота стенки + `direction=RIGHT`, уложенный горизонтально.

```python
from real_time_manim import ThreeDScene, Cylinder, Text, \
    GREY_B, RED, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала привяжите его к окну
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        a = Cylinder(radius=0.8, height=2.5)   # цилиндр по умолчанию с верхней и нижней крышками
        a.shift(LEFT * 2.5)   # разместить слева
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # без крышек + половина оборота стенки
                     direction=RIGHT)   # сделать центральную ось горизонтальной
        b.set_color(RED)   # перекрасить: параметр "color=" у подкласса Surface не действует; вызывайте set_color после создания
        b.shift(RIGHT * 2.5 + UP * 0.4)   # разместить справа, немного выше
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # метка слева внизу
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN)   # метка справа внизу
        self.add(a, b, tag1, tag2)   # добавить два цилиндра и метки в сцену
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть разницу форм
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # анимировать поворот на 90°
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: слева цилиндр с настройками по умолчанию (`show_ends=True`, закрыт сверху и снизу, сплошная труба); правый изменяет три вещи:

- `show_ends=False` убирает крышки.
- `v_range=(0, PI)` оставляет только половину оборота стенки, получается полуцилиндр в форме желоба.
- `direction=RIGHT` переводит центральную ось из вертикального положения в горизонтальное.

Наконец, `.set_color(RED)` перекрашивает его в красный. Поворот на 90° показывает внутреннюю сторону стенки с открытой стороны.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> Примечание:
>
> - `direction` меняет **направление центральной оси**: после передачи `RIGHT` высота `height` отсчитывается вдоль оси x, поэтому не стоит продолжать считать её вертикальной высотой.
> - `Cylinder` — базовый класс `Line3D`, поэтому все параметры `Line3D` (`thickness` на самом деле `radius`) наследуются отсюда.
> - Перекрашивание такое же, как у `Cone`: параметр `color=` не действует (он перезаписывается гранями шахматного узора, поведение вышестоящей библиотеки); вызывайте `.set_color(...)` после создания.

---

См. также: [Базовые 3D-объекты (1)](01-Basic-3D-Objects.md) · [Поверхности](02-Surfaces.md)