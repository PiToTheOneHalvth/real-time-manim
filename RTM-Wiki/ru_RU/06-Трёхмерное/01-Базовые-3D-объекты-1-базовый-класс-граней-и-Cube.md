# Базовые 3D-объекты (1): базовый класс граней и Cube

Чтобы трёхмерный объект отобразился в объёмном виде, его нужно добавить в `ThreeDScene` и настроить вид камеры (`set_camera_orientation(phi=..., theta=...)`).

На этой странице рассматриваются базовый класс трёхмерных векторных граней `ThreeDVMobject`, а также три распространённых примитива — `Cube`, `Prism` и `Dot3D`.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

Трёхмерный вариант `VMobject` и базовый класс каждой трёхмерной векторной грани; для него применяется трёхмерное освещение (именно из-за него возникает эффект «светлая передняя сторона / тёмная боковая»). В повседневной работе вы обычно сразу используете его подклассы (грани `Cube`, трёхмерный `Polygon` и т. п.) и редко создаёте его напрямую.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | участвует ли объект в трёхмерном освещении; при `False` он затеняется как обычный плоский объект (все шесть граней одинаково яркие, трёхмерный эффект пропадает) |
| `**kwargs` | `Any` | — | передаются в `VMobject.__init__` (`stroke_width`, `fill_color`, …) |

> **Возвращает**: ничего (создаёт экземпляр). У базового класса нет собственного примера видео; эффект освещения напрямую виден в примере с `Cube` ниже (грани двух кубов освещены с разной яркостью).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

Куб, состоящий из 6 граней `Square` (подкласс `VGroup`); по умолчанию полупрозрачный синий без обводки.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | длина ребра; **принимает** любое положительное число |
| `fill_opacity` | `float` | `0.75` | непрозрачность заливки (0–1); если уменьшить, сквозь передние грани будут видны задние |
| `fill_color` | `ParsableManimColor` | `BLUE` | цвет заливки; **принимает** любую цветовую константу или hex-код |
| `stroke_width` | `float` | `0` | толщина обводки граней; **принимает** любое неотрицательное число; по умолчанию обводки нет |
| `**kwargs` | `Any` | — | передаются в `VGroup`/`Mobject` |

#### Пример: варианты `Cube`

Полупрозрачный синий куб по умолчанию сравнивается с маленьким непрозрачным зелёным кубом с более толстой обводкой; `move_camera` поворачивает камеру на 90°, чтобы показать другую сторону.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране, чтобы он всегда был обращён к зрителю
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # значения по умолчанию: длина стороны 2, полупрозрачный синий, без обводки
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # непрозрачный зелёный, более толстая обводка
        b.next_to(a, RIGHT, buff=1.2)   # разместить справа от куба по умолчанию
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 0,8 с, чтобы увидеть трёхмерный эффект
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # анимировать поворот на 90°, чтобы увидеть другую сторону
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала открывается окно RTM, сцена привязывается к нему, а заголовок примера закрепляется на экране.

Затем размещаются два куба: слева — со значениями по умолчанию (длина стороны 2, полупрозрачный синий, без обводки), справа — изменённый (длина стороны 1.2, непрозрачный зелёный, обводка 6); у каждого есть подпись на «полу».

`set_camera_orientation` мгновенно переводит камеру в наклонный вид за один кадр и делает паузу 1.5 с; затем `move_camera` анимирует поворот на 90°, и видно, как при вращении меняется яркость боковых граней куба — так работает трёхмерное освещение.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> Примечание:
>
> - `move_camera` внутри вызывает `self.play`; в RTM сначала нужно написать `self.play = win.play`, иначе камера не будет двигаться.
> - По умолчанию у `Cube` `fill_opacity=0.75` (полупрозрачность), поэтому задние грани слегка просвечивают; передайте `1.0`, чтобы получить непрозрачный куб.
> - Подписи — это обычный трёхмерный текст (лежащий на «полу»), и они наклоняются вместе с видом — именно это доказывает, что они находятся в трёхмерном пространстве.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

Обобщение `Cube`: прямоугольный параллелепипед, растянутый до трёх длин сторон `[x, y, z]`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | три длины сторон `[x, y, z]`; **принимает** любые три положительных числа |
| `**kwargs` | `Any` | — | как у `Cube` (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### Пример: варианты `Prism`

Плоский параллелепипед `[3, 2, 1]` по умолчанию сравнивается с высокой тонкой красной призмой `[1, 1, 3]`; камера поворачивается на 90°, чтобы показать соотношение трёх сторон.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        a = Prism(dimensions=[3, 2, 1])   # длины сторон по умолчанию [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # высокая тонкая красная призма
        b.next_to(a, RIGHT, buff=1.2)   # разместить справа от призмы по умолчанию
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 0,8 с, чтобы увидеть разницу длин сторон
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: размещаются две призмы: слева — призма по умолчанию `[3, 2, 1]` (широкая и плоская), справа — `[1, 1, 3]`, перекрашенная в полупрозрачный красный (тонкая и высокая); у каждой есть подпись на «полу» с длинами сторон. После паузы 1.5 с в наклонном виде камера поворачивается на 90°, и при взгляде сбоку хорошо видно, что `[1, 1, 3]` стоит как «высокая колонна».

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> Примечание: `Prism` — это просто `Cube`, масштабированный по трём сторонам; `dimensions` задаются в порядке `[x, y, z]` (z — вертикальная ось), поэтому не перепутайте их. Если передать `[1, 1, 1]`, получится `Cube` с длиной стороны 1.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

Частный случай `Sphere`: маленькая сфера с низким разрешением, используемая для отметки точки в трёхмерном пространстве (трёхмерный аналог двумерного `Dot`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | центр сферы; **принимает** `[x, y, z]` или вектор направления, например `UR` |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | радиус; **принимает** любое положительное число; в примере используются `0.4` / `0.5`, чтобы сферу было легче увидеть |
| `color` | `ParsableManimColor` | `WHITE` | цвет |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | количество выборок по u/v; чем больше, тем глаже и медленнее; в примере используется `(4, 2)`, чтобы показать гранёный вид |
| `**kwargs` | `Any` | — | передаются в `Sphere` |

#### Пример: варианты `Dot3D`

Три увеличенные сферы: большая красная отмечает точку, а две зелёные сравнивают гладкость очень низкого разрешения `(4, 2)` с разрешением по умолчанию `(8, 8)`.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # большая красная сфера, отмечающая трёхмерную точку
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # очень низкое разрешение: резкие грани
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # по умолчанию (8, 8): немного глаже
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # закрыть окно RTM
```

Что делает этот код: размещает три увеличенные сферы в трёхмерном пространстве.

- Большая красная сфера справа вверху (`radius=0.5`), показывающая, как отметить точку по координатам.
- Зелёная сфера слева внизу с `resolution=(4, 2)`: очень мало граней и резкие ребра.
- Зелёная сфера справа внизу с разрешением по умолчанию `(8, 8)`: заметно глаже.

При повороте на 90° рядом с гладкой поверхностью сферы с высоким разрешением видны «многогранные края» сферы с низким разрешением.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> Примечание:
>
> - По умолчанию у `Dot3D` `radius=0.08` — это очень мало; в ролике радиус увеличен до 0,4–0,5 только для наглядности. Когда отмечаете реальные точки, выбирайте радиус под масштаб сцены.
> - Чем ниже `resolution`, тем меньше время рендеринга; для отметки точек этого вполне достаточно.

---

См. также: [Базовые 3D-объекты (2)](01b-Базовые-3D-объекты-2-отрезки-стрелки-и-тела-вращения.md) · [Поверхности](02-3D-поверхности-Surface-Sphere-Torus.md)
