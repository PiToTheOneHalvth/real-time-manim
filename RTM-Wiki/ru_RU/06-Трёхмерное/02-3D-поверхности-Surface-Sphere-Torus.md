# 3D-поверхности: Surface, Sphere, Torus

`Surface` — общая точка входа для параметрических поверхностей; `Sphere` / `Torus` (а также [Cone / Cylinder](01b-Базовые-3D-объекты-2-отрезки-стрелки-и-тела-вращения.md)) — все его подклассы. Для перекраски любого подкласса `Surface` на этой странице нужно вызывать **`.set_color(...)` после создания** — параметр конструктора `color=` перехватывается выше по стеку и не даёт эффекта (см. примечание в каждом разделе).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

Поверхность задаётся формулой `func(u, v) -> (x, y, z)`; она разбивается на `resolution` ячеек шахматного узора. Вместе с осями обычно пишут `lambda u, v: axes.c2p(...)`.

Для раскраски обычно используются два метода: `set_fill_by_checkerboard(*colors, opacity=None)` циклически перебирает цвета по `(u_index + v_index) % n`, а `set_fill_by_value` задаёт градиент по значению координаты.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | обязательный | параметрическое уравнение, возвращающее 3D-координату |
| `u_range` | `tuple[float,float]` | `(0, 1)` | интервал для u |
| `v_range` | `tuple[float,float]` | `(0, 1)` | интервал для v |
| `resolution` | `int \| Sequence[int]` | `32` | int задаёт и u, и v; передача `(u_res, v_res)` задаёт их по отдельности; **не рекомендуется** задавать большим — число граней растёт как `u_res × v_res`, а вместе с ним и время рендеринга |
| `surface_piece_config` | `dict` | `{}` | дополнительный config для каждой грани |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | цвет заливки грани (перекрывается `checkerboard_colors`; чтобы использовать его, сначала отключите шахматный узор) |
| `fill_opacity` | `float` | `1.0` | непрозрачность |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | чередующиеся цвета шахматного узора; передайте `False`, чтобы отключить шахматный узор |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | цвет обводки каждой грани |
| `stroke_width` | `float` | `0.5` | ширина обводки |
| `should_make_jagged` | `bool` | `False` | переключает опорные точки Безье с гладких на полилинию (зубчатый вид) |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | масштабный коэффициент опорных точек выборки (не трогать) |
| `**kwargs` | `Any` | — | передаётся в `VGroup`; здесь `color=` перехватывается (см. примечание) |

#### Пример: вариации `Surface`

Параметрическая поверхность в виде спирального пандуса, по умолчанию — синий шахматный узор; на середине `set_fill_by_checkerboard` перекрашивает её в зелёно-жёлтую схему на месте, после чего она совершает поворот на 90°.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # параметрическое уравнение спирального пандуса
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u делает полный оборот, v задаёт внутренний/внешний радиус
                       resolution=(16, 8))   # низкое разрешение: снижает время рендеринга, при этом грани остаются читаемыми
        self.add(surf)   # добавить поверхность в сцену
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть синий шахматный узор по умолчанию
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # метод: перекрасить шахматный узор на месте
        win.play(Wait(1.2))   # пауза 1.2 с, чтобы увидеть новые цвета
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: он задаёт спиральный пандус через `lambda u, v` — `u` делает полный оборот, задавая азимут, а высота растёт как `u * 0.5`; `v` задаёт длину «спицы» от внутреннего радиуса 0.3 до внешнего 1.8. При `resolution=(16, 8)` поверхность разбивается на ячейки низкого разрешения, поэтому ячейки хорошо читаются, а рендеринг остаётся быстрым.

Он делает паузу 1.5 с, чтобы показать синий шахматный узор по умолчанию, затем `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` перекрашивает его в зелёно-жёлтую чередующуюся схему на месте (с паузой 1.2 с), и в конце совершает поворот на 90°, показывая 3D-форму пандуса.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> Примечание:
>
> - `resolution` — главный рычаг времени рендеринга: число граней = `u_res × v_res`, каждая ячейка — независимый полигон. Иллюстративной поверхности при `(16, 8)` (128 ячеек) достаточно, чтобы прочитать структуру; значение по умолчанию `32` (1024 ячейки) заметно медленнее.
> - **Не** полагайтесь на `Surface(..., color=...)` для перекраски: `Mobject.__init__` применяет `color=` первым, а грани шахматного узора генерируются после, поэтому цвет перезаписывается (поведение выше по стеку, одинаковое в обоих движках); перекрашивайте через `set_fill_by_checkerboard(...)` или `.set_fill(...)`.

### Параметры set_fill_by_value

Раскрашивает поверхность по значению координаты (градиент); в примерах не демонстрируется (нужен `ThreeDAxes`, чтобы перевести обратно в координаты данных — продвинутое использование):

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | обязательный | используется для обратного перевода координат точек в координаты данных |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | цветовая схема; форма с кортежами позволяет настроить опорные точки |
| `axis` | `int` | `2` | по значению какой оси раскрашивается поверхность: 0=x, 1=y, 2=z |
| `colors` | (псевдоним `**kwargs`) | - | эквивалентно `colorscale`; можно передать только один из двух |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

Стандартная сфера; изменяйте `u_range` (азимут) / `v_range` (полярный угол), чтобы вырезать сферический сегмент, полусферу и т. п.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | центр |
| `radius` | `float` | `1` | радиус |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | разрешение выборки; как у `Surface`, **не рекомендуется** задавать большим |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | диапазон азимута |
| `v_range` | `tuple[float,float]` | `(0, PI)` | диапазон полярного угла (0 — направление на северный полюс); `v_range=(0, PI/2)` вырезает верхнюю полусферу |
| `**kwargs` | `Any` | — | передаётся в `Surface`; `color=` не действует, перекрашивайте через `.set_color(...)` (`Dot3D` внутри делает именно так) |

#### Пример: вариации `Sphere`

Полная сфера против верхней полусферы (сферического сегмента), вырезанной через `v_range=(0, PI/2)`, с поворотом на 90°, показывающим границу среза.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        full = Sphere(radius=1, resolution=(24, 12))   # полная сфера: u — полный оборот, v — от северного до южного полюса
        full.shift(LEFT * 2.5)   # разместить слева
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range вырезает верхнюю полусферу
        half.set_color(RED)   # перекраска: параметр "color=" у подкласса Surface не действует; вызывайте set_color после создания
        half.shift(RIGHT * 2.5)   # разместить справа
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть форму сферического сегмента
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: слева полная сфера (`v_range` по умолчанию `(0, PI)`, от северного полюса до южного за один проход); у правой `v_range` сужен до `(0, PI/2)` — полярный угол доходит только до экватора, давая красную верхнюю полусферу (сферический сегмент), открытое дно которой слабо показывает внутренность. При повороте на 90° граница среза (окружность экватора) хорошо видна.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> Примечание: 0 в `v_range` — это направление на **северный полюс**; `(0, PI/2)` — верхняя полусфера, `(PI/2, PI)` — нижняя. `Sphere(..., color=RED)` не действует (`color=` перехватывается выше по стеку, одинаково в обоих движках) — вызывайте `.set_color(RED)` после создания, что `Dot3D` внутри и делает.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

Кольцо/тор в форме спасательного круга; `major_radius` — радиус кольца, `minor_radius` — радиус трубки.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | большой радиус (радиус кольца) |
| `minor_radius` | `float` | `1` | малый радиус (радиус трубки) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | диапазон угла вокруг кольца (обрезав сегмент, получите «изогнутую трубку») |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | диапазон угла вокруг трубки (разрезав пополам, получите полутрубку) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | разрешение выборки; как у `Surface`, **не рекомендуется** задавать большим |
| `**kwargs` | `Any` | — | передаётся в `Surface`; `color=` не действует, перекрашивайте через `.set_color(...)` |

#### Пример: вариации `Torus`

Полное кольцо против полутрубки, вырезанной через `v_range=(0, PI)` (разрезано пополам по сечению трубки), с поворотом на 90°, показывающим сечение.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        full = Torus(major_radius=1.6, minor_radius=0.5)   # полное кольцо по умолчанию: радиус кольца 1.6, радиус трубки 0.5
        full.shift(LEFT * 2.5)   # разместить слева
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range вырезает половину трубки
        half.set_color(GREEN)   # перекраска: параметр "color=" у подкласса Surface не действует; вызывайте set_color после создания
        half.shift(RIGHT * 2.5)   # разместить справа
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть сечение полутрубки
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: слева уменьшенный полный тор (радиус кольца 1.6, радиус трубки 0.5); у правого `v_range=(0, PI)` уменьшает вдвое угол вокруг трубки, открывая зелёную трубку вдоль её продольного сечения, так что видно сечение стенки трубки. Поворот на 90° в сторону делает разницу между двумя формами очевидной.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> Примечание:
>
> - У `Torus` `u` идёт вокруг кольца, а `v` — вокруг трубки: обрезка `u_range` даёт «изогнутый сегмент трубки», обрезка `v_range` — «разрезанную трубку» — не путайте их местами.
> - Значение по умолчанию `major_radius=3` шире кадра; при реальном использовании уменьшите его под свою сцену.
> - Перекраска такая же, как у `Sphere`: работает только `.set_color(...)`.

## Глубинная сетка: `MeshBatch` (продвинутое)

Грани `Surface` по умолчанию рисуются в порядке художника. Этот порядок не позволяет корректно отобразить поверхность, пересекающую саму себя, или край, проходящий сквозь грань. Вместо этого `MeshBatch` пропускает четырёхугольники через буфер глубины GPU.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # открыть окно RTM
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), мировые координаты
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # отправляется каждый кадр
        win.play(Wait(0.8))
        win.close()
```

Оранжевый четырёхугольник находится на `z = 0.6`, а синий — на `z = -0.6`; проверка глубины заставляет оранжевый перекрывать синий. Чтобы использовать это с `Surface`, поместите четыре угла каждой грани в `quads`.

### `MeshBatch`

| Элемент | Назначение |
| --- | --- |
| `MeshBatch()` | пустой пакет |
| `append(quads, colors)` | добавить четырёхугольники; возвращает self |
| `quads` | `(Q, 4, 3)` float, четыре угла в мировых координатах |
| `colors` | `(Q, 4, 4)` float, RGBA на угол в диапазоне 0–1 |
| `build_vertices(viewport, width, height)` | вызывается окном каждый кадр; проецирует в NDC + глубину (редко вызывается вручную) |

Вместо ручного написания четырёхугольников можно запечь плоскую `Surface`:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # сетка несёт плоские цвета
surf.set_stroke(width=0)             # сетка не обводит грани
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| Элемент | Назначение |
| --- | --- |
| `MeshBatch.from_surface(surface)` | запекает каждую грань в один индексированный пакет; возвращает новый `MeshBatch` |
| `append_indexed(vertices, quads, colors=None)` | уникальные вершины `(N, 3)` + индексы `(Q, 4)`; общие углы проецируются один раз |
| `mark_geometry_dirty()` | сбрасывает кэшированную проекцию после правки приватных массивов вершин |
| `len(mesh)` / `mesh.quad_count` | количество четырёхугольников |

`from_surface` принимает непрозрачные грани с плоской заливкой и 3–4 углами. Грань с освещением (`shade_in_3d=True`), полупрозрачная заливка или видимая обводка вызывают `ValueError` с индексом проблемной грани; передайте `ignore_strokes=True`, чтобы намеренно отбросить обводки (одно предупреждение). Запекание — это снимок: оно не следует за последующими трансформациями или изменениями цвета `Surface` — пересоберите его либо отредактируйте массивы и вызовите `mark_geometry_dirty()`.

Сетка заменяет отрисовщик для этой поверхности, поэтому не делайте ещё и `self.add(surf)`. Чтобы перемещать или анимировать геометрию, используйте `MeshMobject` ниже: это mobject сцены, поэтому `shift`/`rotate`/`.animate` редактируют сетку. Для обычной затенённой `Surface` используется `MeshMobject.from_surface(surf, shade=True)`.

### Анимация сетки: `MeshMobject`

`MeshBatch` — это снимок: `shift`/`rotate`/`scale` для запечённой `Surface` до него никогда не доходят. `MeshMobject` помещает сетку в сцену как mobject, поэтому обычные трансформации manim (и `.animate`) редактируют её, а окно отправляет её каждый кадр:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # win.set_mesh не нужен
self.play(mesh.animate.shift(RIGHT * 2))
```

| Элемент | Назначение |
| --- | --- |
| `MeshMobject.from_surface(surface)` | запекает плоскую `Surface` в mobject сцены |
| `MeshMobject.from_surface(surface, shade=True)` | дополнительно запекает освещение граней `shade_in_3d` |
| `MeshMobject.from_surface(surface, lit=True)` | сохраняет базовые цвета и несёт нормали для `win.set_mesh_light` |
| `MeshMobject(vertices, quads, colors=None)` | явные уникальные вершины + индексы `(Q, 4)` + RGBA на угол |
| `mesh.quad_count` | количество четырёхугольников |
| `mesh.to_mesh_batch()` | `MeshBatch` текущего кадра, обновлённый после трансформации |

- Добавляйте `MeshMobject` в сцену; не добавляйте ещё и запечённую `Surface`.
- Каждый `MeshMobject` в сцене (в том числе вложенный в `Group`) и пакет, явно переданный в `win.set_mesh(...)`, объединяются в единую нативную сетку кадра. Объединённый итог по-прежнему ограничен `MeshBatch.MAX_QUADS`.
- Сетка записывается до примитивов отрисовщика, поэтому 2D-наложения остаются сверху; другие 3D-mobject рисуются после сетки независимо от глубины (см. «Ограничения»).
- `Transform` между двумя `MeshMobject`, меняющий цвета по углам, интерполирует их; трансформация только геометрии сохраняет кэш проекции.
- `shade=True` принимает грани с `shade_in_3d=True` по умолчанию и запекает двухступенчатое освещение граней manim: мировой свет считывается на первом кадре с 3D-камерой, две ступени затенения раскладываются по четырём углам четырёхугольника, а затем сетка интерполирует их так же, как градиент отрисовщика по грани. Трансформации, применённые до этого кадра (`shift`/`rotate`/`scale`), учитываются — касательные затенения пересобираются из текущих углов, поэтому результат совпадает с запеканием уже трансформированной поверхности. Освещение обновляется при изменении вершин сетки или мирового света, так что последующие трансформации и перемещения света тоже учитываются; трансформация только цвета сохраняет интерполированные цвета, а одно лишь перемещение камеры не вызывает повторного затенения (затенение не зависит от камеры). Без 3D-камеры грань сохраняет свой плоский цвет заливки.

Подключение к окну:

| Метод | Назначение |
| --- | --- |
| `win.set_mesh(mesh)` | отправить сетку этого кадра (`MeshBatch`, `MeshGroup` или список пакетов); `None` то же самое, что `clear_mesh()` |
| `win.clear_mesh()` | отсоединить сетку и вернуться к отрисовщику |
| `MeshGroup(*batches)` | несколько пакетов, нарисованных как одна сетка, в порядке списка |

`MeshGroup` позволяет независимым частям владеть своей геометрией, не дописывая её в массивы друг друга:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # или win.set_mesh([terrain, markers])
```

Порядок списка — это порядок отрисовки, что важно для полупрозрачных четырёхугольников; непрозрачные четырёхугольники разрешаются попиксельно буфером глубины.

### Освещённые сетки (`lit=True`)

Путь `shade=True` выше запекает освещение manim в цвета вершин на CPU. Нативный путь сохраняет базовые цвета и отправляет нормали граней на GPU, поэтому материал может добавить блик, следующий за камерой:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| Параметр | По умолчанию | Назначение |
| --- | --- | --- |
| `direction` | `None` | направление к источнику света в пространстве камеры; `None` следует за `light_source` камеры |
| `ambient` | 0.35 | равномерный свет повсюду |
| `diffuse` | 0.75 | член Ламберта |
| `specular` | 0.0 | блик Блинна-Фонга |
| `shininess` | 32 | показатель степени блика |

Для геометрии, собранной вручную, `MeshBatch(lit=True)` вычисляет одну плоскую нормаль на четырёхугольник; `append(quads, colors, normals=...)` и `append_indexed(vertices, quads, colors, normals=...)` принимают явные нормали (`(N, 3)` на уникальную вершину для гладкого затенения или `(Q, 4, 3)` на угол для плоских граней). Нормали задаются в мировом пространстве и при отправке поворачиваются в пространство камеры. Шейдер разворачивает нормаль к наблюдателю, поэтому открытые двусторонние поверхности освещены с обеих сторон. `ambient=1, diffuse=0, specular=0` попиксельно идентично неосвещённому пути; `shade=True` и `lit=True` нельзя сочетать на одной сетке.

### Глубина относительно сетки

Сетка пишет буфер глубины; примитивы отрисовщика (векторы, текст, изображения) проходят проверку глубины относительно него **без записи глубины**. По умолчанию текст и 2D-наложения остаются спереди, точно как раньше. 3D-вектор или изображение участвует, если вы его пометите:

```python
label.set_shade_in_3d(True)     # или label.shade_in_3d = True
img.set_shade_in_3d(True)
```

Его глубина в paint-единицах (тот же ключ в пространстве камеры, которым manim сортирует 3D-содержимое) отображается в диапазон `[0, 1]` сетки, поэтому часть за сеткой скрывается, а часть вне её силуэта всё равно рисуется. Единицы без флага отображаются в глубину 0 и остаются сверху.

### Ограничения

- Только четырёхугольники; разбивайте на треугольники сами либо используйте `MeshBatch.from_surface` / `MeshMobject.from_surface` / автоматический путь `Surface`.
- На кадр: `MAX_MESH_VERTS = 524288` вершин — до 131072 четырёхугольников через путь индексированной отправки (`MeshBatch.MAX_QUADS`). Добавление сверх этого вызывает `ValueError` вместо обрезки нативной сетки; обрезаются (с одним `RuntimeWarning`) только массивы, выращенные напрямую.
- Более старые нативные сборки без `AddMeshIndexed` используют резервный путь с развёрнутыми шестью вершинами: 87381 четырёхугольников.
- Несколько пакетов делят этот единый бюджет кадра; `MeshGroup` меняет владение и порядок, но не ёмкость.
- `append` дописывает; `win.set_mesh` отправляет текущий пакет каждый кадр и не накапливает вызовы.
- Сетка рисуется первой, а 2D — после, поэтому текст, формулы и изображения всегда сверху. `MeshMobject` сам ничего не рисует: отрисовщик его пропускает, а окно вносит его пакет.
- Перекрывающиеся полупрозрачные четырёхугольники остаются приближением; попиксельной сортировки нет.
- Индексированный пакет проецирует каждую уникальную вершину один раз, а затем собирает четыре угловые вершины на четырёхугольник (шесть индексов) для нативного пути; проекция и индексный буфер переиспользуются, пока не изменится вид или геометрия (18k четырёхугольников: ~4.5 мс на пересборку, ~0.04 мс из кэша). Пакет `append` по-прежнему перепроецируется каждый кадр. На нативной сборке без `AddMeshIndexed` вместо этого используется резервный путь с развёрнутыми шестью вершинами.
- `Surface` с тысячами граней, остающаяся на отрисовщике, выдаёт один `RuntimeWarning` со ссылкой на `MeshBatch.from_surface` (`RTM_AUTO_DEPTH=1` — автоматическая альтернатива).

### Автоматическая глубина (экспериментально)

Начиная с RTM 2.0.3 подходящая `Surface` может использовать буфер глубины без ручного написания `MeshBatch`:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

Условия: 3D-камера, `Surface` верхнего уровня, непрозрачные грани, `shade_in_3d=False`, цвет обводки равен заливке и никакой другой освещённой 3D-геометрии в кадре.

Это исправляет окклюзию; это не убирает затраты Python на `set_fill` / `set_stroke` для каждой грани. При большом числе граней обновляйте цвета одной записью в массив или используйте `MeshBatch`.

---

См. также: [Базовые 3D-объекты (1)](01-Базовые-3D-объекты-1-базовый-класс-граней-и-Cube.md) · [Многогранники](03-Многогранники-семейство-Polyhedron-и-выпуклые-оболочки.md)
