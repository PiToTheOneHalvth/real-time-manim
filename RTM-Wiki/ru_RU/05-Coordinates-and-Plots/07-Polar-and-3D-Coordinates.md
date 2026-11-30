# Полярные и 3D-координаты

Этот раздел посвящён не-декартовым координатам и 3D:

- `PolarPlane` — полярная плоскость (`plot_polar_graph` рисует линию для `r=f(θ)`);
- `ThreeDAxes` — 3D система координат (преобразование `c2p(x,y,z)`, `move_camera` поворачивает вид);
- `Axes.plot_surface` — параметрические поверхности.

Все три примера действительно рендерятся (`surface` рассматривается в последнем разделе).

> Примечание: 3D-сцена должна использовать `ThreeDScene`, и перед `move_camera` нужно связать `self.play = win.play`. `move_camera` внутри вызывает `self.play`, поэтому если связывание не выполнено, будет ошибка или картинка замрёт.

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

Полярная плоскость: концентрические окружности = деления радиуса, радиальные линии = деления угла; поддерживает `add_coordinates()` (числа радиуса + подписи углов).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | максимальный радиус |
| `size` | `float \| None` | `None` | диаметр плоскости (если задан, переопределяет автоматическое масштабирование от радиуса) |
| `radius_step` | `float` | `1` | расстояние между концентрическими окружностями |
| `azimuth_units` | `str` | `"PI radians"` | единица подписи угла: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | шаг радиальных линий (количество долей π) |
| `azimuth_direction` | `str` | `"CCW"` | положительное направление угла (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | размер шрифта подписи угла |
| `background_line_style` | `dict \| None` | `None` | стиль концентрических окружностей и радиальных линий (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | плотность бледных вспомогательных линий (`0` отключает их) |

#### Пример: `plot_polar_graph` рисует розу с пятью лепестками

`PolarPlane(size=6)` подписывает углы в долях π, `add_coordinates()` добавляет числа делений; `plot_polar_graph(lambda th: 2*sin(5θ))` рисует розу с пятью лепестками.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        plane = PolarPlane(size=5,   #параметр "size": диаметр плоскости
                           azimuth_units="PI radians",   #параметр "azimuth_units": подписывать азимутальные углы в долях π
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #стиль концентрических окружностей и радиальных линий
                           ).add_coordinates()   #"add_coordinates": числа радиуса + подписи углов
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": рисуем полярную кривую r=f(θ)
                                      theta_range=[0, TAU], color=ORANGE)   #роза с пятью лепестками
        lab = Text("plot_polar_graph(2*sin(5*theta))",
                   font_size=18, color=GREY_B).to_edge(DOWN, buff=0.3)   #подпись-комментарий к параметру
        win.play(Create(plane), FadeIn(lab), run_time=1.0)   #полярная плоскость (с подписями) и подпись появляются вместе
        win.play(Create(rose), run_time=1.2)   #рисуем кривую-розу
        win.play(Wait(0.6))   #ждём 0.6с
        win.close()   #закрываем окно RTM


# ===== Пример 2: 3D система координат ThreeDAxes ==========================
```

Что делает этот код:

- Концентрические окружности и радиальные линии `PolarPlane` — это сетка, единообразно оформляемая `background_line_style`.
- `plot_polar_graph` принимает скалярную функцию `r(θ)` (не вектор `(x,y)`), сэмплирует её на `theta_range=[0, TAU]` и преобразует в декартовы точки для соединения; `2*sin(5θ)` — классическая роза с пятью лепестками.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> Примечание:
>
> - Функция, передаваемая в `plot_polar_graph`, возвращает **радиус** (скаляр), а не координаты.
> - RTM и CE немного различаются порядком отрисовки промежуточных кадров `Create(PolarPlane)` (итоговая картинка идентична); при покадровом сравнении ориентируйтесь на финальный кадр.

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

3D система координат (3D-версия `Axes`): оси x/y/z + 3D-преобразование `c2p(x, y, z)`, `add_coordinates(x, y, z)` добавляет деления для каждой оси.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | диапазон данных и шаг делений каждой оси |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | длина каждой оси на экране |
| `z_axis_config` | `dict \| None` | `None` | стиль оси z |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | ориентация оси z |
| `gloss` | `float` | `0.5` | **Параметр из upstream; путь рендеринга Vulkan в RTM его не читает (визуального эффекта нет)** — он встречается только в собственных OpenGL-шейдерах manim (`manim/renderer/shaders/**/*.glsl`); RTM не идёт по этому пути, поэтому изменение значения ни на что не влияет |

#### Пример: `ThreeDAxes` + `move_camera` чтобы увидеть глубину

После настройки делений на `ThreeDAxes` разместим две точки пространства `c2p(1,1,2)` / `c2p(-2,2,-3)`; `move_camera(theta=-0.6, phi=1.1)` поворачивает в 3D-вид, и разница глубин между точками сразу становится видна.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #move_camera внутри вызывает self.play, поэтому сначала связываем
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #диапазон данных трёх осей
                        x_length=7, y_length=7, z_length=5)   #длина каждой оси на экране
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": заданные деления для x/z, по умолчанию для y
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": 3D координаты данных -> точка сцены
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = Text("ThreeDAxes + c2p(1,1,2) / c2p(-2,2,-3)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #подпись-комментарий к методу
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #3D оси и подпись появляются вместе
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.4)   #две точки пространства проявляются
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #"move_camera": поворачиваем в 3D-вид, чтобы показать глубину
        win.play(Wait(0.6))   #ждём 0.6с
        win.close()   #закрываем окно RTM


# ===== Пример 3: параметрическая поверхность Axes.plot_surface =====================
```

Что делает этот код:

- `self.play = win.play` связывает `self.play` manim с окном RTM (`move_camera` вызывает его внутри).
- `c2p(1,1,2)` преобразует 3D координаты данных в точку сцены, которая сразу передаётся в `Dot`.
- `move_camera(theta=-0.6, phi=1.1)` поворачивает камеру — в начальном виде наложение красной и зелёной точек скрывает глубину, но после поворота расстояние по z сразу раскрывается.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> Примечание:
>
> - **Порядок** таков: сначала `win.scene = self`, затем `self.play = win.play`, чтобы `move_camera` сработала.
> - Три аргумента `add_coordinates` соответствуют осям x/y/z (`None` = деления по умолчанию).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` сэмплирует `f(u, v)` в параметрическую поверхность (`resolution=(сегментов по u, сегментов по v)`) и возвращает `Surface`. С ней можно делать `FadeIn` / `Create` / преобразования, как с обычным mobject.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | обязателен | параметрическая функция высоты `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | два интервала параметров |
| `resolution` | `Sequence[int]` | `(32,32)` | на сколько сегментов разбить по u/v (меньше сегментов — грубее грани) |

#### Пример: `plot_surface(sin(u)·cos(v))` чтобы увидеть волнообразность поверхности

Рисуем `sin(u)*cos(v)` на тех же `ThreeDAxes`; `resolution=(12, 12)` сохраняет грани хорошо различимыми; в конце `move_camera` поворачивает в 3D-вид, чтобы показать волнообразность.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #move_camera внутри вызывает self.play, поэтому сначала связываем
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #диапазон данных трёх осей
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": параметрическая поверхность
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #диапазоны u/v и разрешение сетки
        lab = Text("plot_surface(sin(u)*cos(v))",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #подпись-комментарий к методу
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   #оси и подпись появляются вместе
        win.play(FadeIn(surf), run_time=0.6)   #поверхность проявляется
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #поворачиваем в 3D-вид, чтобы показать волнообразность поверхности
        win.play(Wait(0.6))   #ждём 0.6с
        win.close()   #закрываем окно RTM
```

Что делает этот код: `plot_surface` сначала разбивает `u_range × v_range` на параметрическую сетку согласно `resolution`; для каждой ячейки сетки берутся четыре угла `c2p(u, v, f(u,v))` и соединяются в одну грань, затем всё передаётся рендереру.

`resolution=(12, 12)` даёт в сумме 144 грани; после `FadeIn` каждая грань затеняется по своей нормали, поэтому после поворота вида видны пики и впадины `sin(u)·cos(v)`. Это **параметрическая поверхность** — `u` / `v` не проходят через `c2p`; они передаются напрямую в собственную функцию высоты `plot_surface`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> Примечание:
>
> - `plot_surface` — это **параметрическая поверхность** (`(u,v) → f(u,v)`), а не то же самое, что `plot` (`x → f(x)`).
> - `resolution` считает **сегменты**, а не точки: `(12, 12)` даёт 12×12 = 144 грани; слишком малое число сегментов делает поверхность многоугольной.
>
> Версия RTM на этой странице покадрово совпадает с версией ManimCE (198 кадров / 3.30с, `frames>4.0: 0`, покрыто `tests/test_plot_surface.py`).

---

См. также: [Двумерная система координат](02-Axes.md) · [Сетки и комплексная плоскость](04-Grids-and-Complex-Plane.md) · [Построение графиков функций](05-Function-Graphs.md)