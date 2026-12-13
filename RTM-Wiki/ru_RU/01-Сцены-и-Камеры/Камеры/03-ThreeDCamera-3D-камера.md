# ThreeDCamera (3D-камера)

3D-камера: вид хранится в пяти `ValueTracker` (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`), поэтому можно как `set`/`get` всё целиком, так и напрямую анимировать трекеры; освещение, затенение и режим проекции также находятся в её ведении.

Обычно вид задаётся через `set_camera_orientation` / `move_camera` у `ThreeDScene` (см. [ThreeDScene](../Специальные-сцены/02-ThreeDScene-3D-сцена.md)), а эта страница посвящена **собственным** параметрам конструктора и методам камеры.

## Параметры

### class ThreeDCamera (параметры конструктора)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | фокусное расстояние; **принимает** любое положительное число, чем больше, тем более плоская перспектива; используйте `set_focal_distance` во время выполнения |
| `shading_factor` | `float` | `0.2` | сила затенения (свет/тень); **не передавайте**: в 0.21 он сохраняется, но не используется (ничто в кодовой базе его не читает), поэтому никакое значение не изменит картинку |
| `default_distance` | `float` | `5.0` | расстояние по умолчанию; **не передавайте**: как выше, сохраняется, но не используется |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | положение источника света; **принимает** любые координаты — переместите его на противоположную сторону, и светлые/тёмные грани куба поменяются местами (сегмент 2 примера) |
| `should_apply_shading` | `bool` | `True` | применять ли затенение к 3D-объектам; **принимает** `True`/`False`, изменение атрибута во время выполнения тоже работает (сегмент 3 примера) |
| `exponential_projection` | `bool` | `False` | использовать экспоненциальную проекцию, чтобы уменьшить искажения на расстоянии; **принимает** `True`/`False` (пример см. в разделе `project_*`) |
| `phi` | `float` | `0` | начальный полярный угол (угол с осью Z, в радианах); **принимает** радианы (действует так, как передан в конструкторе, сегмент 1 примера) |
| `theta` | `float` | `-90 * DEGREES` | начальный азимут (вокруг оси Z, в радианах); как выше |
| `gamma` | `float` | `0` | начальный угол крена (в радианах); как выше |
| `zoom` | `float` | `1` | начальный коэффициент масштабирования; как выше |
| `**kwargs` | `Any` | — | передаётся в `Camera.__init__` (см. [Camera](01-Camera-базовая-камера-Cairo.md)) |

**Возвращает**: ничего (создаёт экземпляр).

Как передать параметры конструктора: `camera_class` у `Scene` принимает только **класс**, а рендерер создаёт камеру вызовом `camera_class()` без аргументов — чтобы передать параметры конструктора, нужно использовать `functools.partial(ThreeDCamera, ...)` или подкласс, переопределяющий значения по умолчанию (в примерах используется `partial`).

Также обратите внимание на различие: параметр «ориентация камеры по умолчанию с наклоном» в конструкторе `ThreeDScene` (`default_angled_camera_orientation_kwargs`) **сохраняется, но не используется** (оба движка рендерят вид спереди, см. страницу [ThreeDScene](../Специальные-сцены/02-ThreeDScene-3D-сцена.md)), поэтому не путайте его с собственными `phi`/`theta` у `ThreeDCamera`.

#### Пример: class ThreeDCamera (параметры конструктора)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #"camera_class" принимает только класс (рендерер вызывает его без аргументов, чтобы создать камеру),
        #параметры конструктора нужно обернуть в functools.partial, чтобы передать их
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #заголовок вверху
        self.camera.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране, чтобы он не поворачивался вместе с камерой
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cube, cap)   #добавить оси, куб и заголовок в сцену
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением: вид уже наклонён
        win.play(Wait(1.2))   #держать 1.2 с: начальный вид из параметров конструктора применяется сразу
        win.close()   #закрыть окно RTM


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #также передать "light_source_start_point" в конструктор через partial: свет переворачивается на верхне-правую-переднюю сторону
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #заголовок вверху
        self.camera.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cube, cap)   #добавить оси, куб и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно вернуть вид к углу предыдущего сегмента, чтобы сравнить только освещение
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением: его светлые/тёмные грани противоположны предыдущему сегменту
        win.play(Wait(1.0))   #держать 1.0 с
        win.close()   #закрыть окно RTM


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #заголовок вверху
        self.camera.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cube, cap)   #добавить оси, куб и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением: грани имеют разную яркость
        win.play(Wait(0.7))   #держать 0.7 с
        self.camera.should_apply_shading = False   #отключить затенение: все грани становятся одного цвета
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #соответственно заменить текст заголовка
        win.play(Wait(1.0))   #держать 1.0 с, чтобы увидеть однотонный цвет
        win.close()   #закрыть окно RTM
```

Что делает этот код: три контрастных сегмента.

- сегмент 1 использует только параметр конструктора `partial(ThreeDCamera, phi=70°, theta=-60°)`, чтобы задать наклонный вид, — при этом **ни одного** вызова `set_camera_orientation` нет, картинка наклонена с самого начала, что доказывает: параметры вида конструктора `ThreeDCamera` действительно работают.
- сегмент 2 переворачивает источник света со стандартного «нижне-левого-заднего» на «верхне-правый-передний» (`9*UP + 7*RIGHT + 10*OUT`), явным вызовом возвращает вид к тому же углу и сравнивает только освещение: светлые/тёмные грани куба полностью меняются местами.
- сегмент 3 демонстрирует `should_apply_shading`: в первой половине грани имеют разную яркость (затенение включено), а после отключения на середине все грани становятся одного синего цвета (плоский цвет).

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> Примечание:
>
> - вывод, проверенный извлечением кадров: собственные параметры конструктора `ThreeDCamera` `phi`/`theta`/`gamma`/`zoom` **все работают** в RTM и ManimCE (сегмент 1); действительно «сохраняются, но не используются» `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` на стороне `ThreeDScene`.
> - даже так в повседневном использовании всё же лучше явно вызывать `self.set_camera_orientation(...)` в `construct` — это не зависит от цепочки конструктора и является самым прямым и простым в изменении.
> - `shading_factor`/`default_distance` — мёртвые параметры в 0.21, так что не стоит тратить время на их настройку.
> - `MLWindow(w, h)` — сколько запросили, столько и вышло; допустимая, но непроверенная комбинация печатает одну строку-подсказку.

### Параметры вида ThreeDCamera (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| Параметр / Возвращаемое значение | Тип | Описание |
| --- | --- | --- |
| `value` (пять `set_*`) | `float` | **принимает** любое число: `set_phi`/`set_theta`/`set_gamma` в радианах (часто с `DEGREES`), `set_zoom` — множитель, `set_focal_distance` — единица длины; все применяются **сразу** (без анимации) |
| пять `get_*` | `float` | считывают текущий вид, возвращают `float` |
| `get_value_trackers()` | `list[ValueTracker]` | возвращает 5 трекеров `[phi, theta, focal_distance, gamma, zoom]`; анимация трекера через `animate` — это анимированное изменение вида |

#### Пример: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #заголовок вверху
        cam.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #показания пяти параметров вида
        cam.add_fixed_in_frame_mobjects(info)   #закрепить показания на экране тоже
        self.add(axes, cube, cap, info)   #добавить оси, куб, заголовок и показания в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением
        cam.set_focal_distance(18.0)   #изменить фокусное расстояние: применяется сразу
        cam.set_zoom(1.15)   #изменить масштаб: применяется сразу
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #обновить показания
        win.play(Wait(1.2))   #держать 1.2 с, чтобы увидеть приближённую картинку
        win.close()   #закрыть окно RTM


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #заголовок вверху
        cam.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cube, cap)   #добавить оси, куб и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        trackers = cam.get_value_trackers()   #5 ValueTracker: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #анимировать трекер theta: камера совершает облёт
        win.play(Wait(0.6))   #держать 0.6 с и завершить
        win.close()   #закрыть окно RTM


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.5).set_color(BLUE)   #синий куб для ориентира
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #заголовок вверху
        cam.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cube, cap)   #добавить оси, куб и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        win.play(FadeIn(cube), run_time=0.5)   #куб появляется с растворением
        cam.set_phi(0.6)   #изменить полярный угол: применяется сразу, более пологий вид сверху
        cam.set_gamma(0.25)   #изменить угол крена: применяется сразу, картинка вращается вокруг оси вида
        win.play(Wait(1.2))   #держать 1.2 с, чтобы увидеть вид после скачка
        win.close()   #закрыть окно RTM
```

Что делает этот код: каждый сегмент демонстрирует один из способов использования.

- сегмент 1 считывает пять параметров вида на экран; две строки `set_focal_distance(18.0)` + `set_zoom(1.15)` **сразу** приближают картинку — показания синхронно обновляются до `zoom=1.15 focal=18.0`.
- сегмент 2 работает с трекерами: `get_value_trackers()` возвращает 5 `ValueTracker` в порядке `[phi, theta, focal_distance, gamma, zoom]`; анимация трекера с индексом 1 (theta) заставляет камеру плавно облетать сцену.
- сегмент 3 демонстрирует мгновенный скачок вида: `set_phi(0.6)` заставляет камеру смотреть более полого, а `set_gamma(0.25)` вращает картинку вокруг оси вида; обе строки срабатывают одним шагом, без переходной анимации.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> Примечание:
>
> - все `set_*` — это мгновенные скачки; для плавного перехода либо анимируйте трекер (сегмент 2), либо используйте `move_camera` у `ThreeDScene` (см. страницу [ThreeDScene](../Специальные-сцены/02-ThreeDScene-3D-сцена.md)).
> - трекер — обычный `ValueTracker`, его также можно поместить в `AnimationGroup` и проигрывать вместе с другими анимациями.
> - углы всегда в радианах — напишете ли вы `0.6` вручную или `70 * DEGREES`, оба значения являются радианными.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | объекты, которые нужно зафиксировать (или снять фиксацию) |
| `use_static_center_func` | `bool` | `False` | только для `add_fixed_orientation_mobjects`: закрепить центр вращения в центре на момент вызова (экономит одно вычисление `get_center` на кадр) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | только для `add_fixed_orientation_mobjects`: пользовательский центр вращения для фиксации ориентации |

**Возвращает**: ни один из них ничего не возвращает. `add_fixed_in_frame_mobjects` **закрепляет объект на экране** (и положение, и ориентация блокируются, и он не двигается, как бы ни поворачивалась камера; удобно для заголовков и формул в 3D-сцене); `add_fixed_orientation_mobjects` блокирует только **ориентацию** (объект всё ещё находится в 3D-пространстве и следует перспективе, но не переворачивается полностью, как обычный 3D-объект); `remove_*` отменяет это.

#### Пример: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #move_camera внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        cube = Cube(side_length=1.2).set_color(BLUE)   #синий куб для ориентира
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #заголовок, демонстрирующий закрепление на экране
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #метка, демонстрирующая фиксацию ориентации
        tag.next_to(cube, UP)   #разместить метку в 3D-пространстве над кубом
        cam.add_fixed_in_frame_mobjects(title)   #заголовок: и положение, и ориентация привязаны к экрану
        title.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        cam.add_fixed_orientation_mobjects(tag)   #метка: зафиксирована только ориентация, положение остаётся в 3D-пространстве
        self.add(axes, cube, tag, title)   #добавить четыре объекта в сцену: add_fixed_* камеры только регистрирует режим отрисовки, но не добавляет объект за вас
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #явно задать вид
        win.play(Wait(0.8))   #держать 0.8 с, чтобы увидеть положение двух объектов
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #облёт на 90°: заголовок не сдвигается, метка движется вместе с кубом по картинке
        win.play(Wait(0.4))   #держать 0.4 с
        cam.remove_fixed_in_frame_mobjects(title)   #отменить закрепление на экране
        cam.remove_fixed_orientation_mobjects(tag)   #отменить фиксацию ориентации
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #ещё один облёт: оба объекта становятся обычными 3D-объектами
        win.play(Wait(0.4))   #держать 0.4 с и завершить
        win.close()   #закрыть окно RTM
```

Что делает этот код: он помещает зелёную метку в 3D-пространстве над кубом и закрепляет жёлтый заголовок в верхней части экрана, затем `move_camera` совершает облёт на 90°: заголовок не сдвигается, а метка движется вместе с кубом по картинке, сохраняя ориентацию и не опрокидываясь.

Затем `remove_fixed_*` снимает обе блокировки и происходит ещё один облёт — на этот раз оба текста становятся обычными 3D-объектами и наклоняются вместе с видом. Разница между заблокированным и незаблокированным состоянием очевидна.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> Примечание:
>
> - **`add_fixed_*` камеры только регистрирует режим отрисовки; он не добавляет объект в сцену за вас** — забудьте `self.add`, и объект вообще не появится (именно поэтому в примере заголовок намеренно также помещён в `self.add`); у `ThreeDScene` есть одноимённые методы сцены, и та версия добавляет объект попутно, поэтому выбирайте один из двух вариантов.
> - положение объекта с зафиксированной ориентацией всё ещё находится в 3D-пространстве, и перспективное искажение слегка его наклоняет; это нормально.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | 3D-точка(и) для проецирования (одна координата или массив координат) |

**Возвращает**: экранные координаты, спроецированные согласно **текущему виду** (массив `[x, y, z]`; `project_points` возвращает по одной строке на точку). Часто используется для преобразования 3D-позиции в экранные координаты для аннотаций.

#### Пример: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #заголовок вверху
        cam.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, cap)   #добавить оси и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        p1 = cam.project_point(ORIGIN)   #спроецированная координата начала координат
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #спроецированные координаты трёх точек
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #вывести результат проекции на экран
        cam.add_fixed_in_frame_mobjects(info)   #закрепить показания на экране
        self.add(info)   #добавить показания в сцену
        win.play(Wait(1.2))   #держать 1.2 с, чтобы увидеть значения проекции
        win.close()   #закрыть окно RTM


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутренне вызывает self.play, поэтому сначала подключите его к окну
        cam = self.camera   #встроенная ThreeDCamera сцены ThreeDScene
        axes = ThreeDAxes()   #стандартные 3D-оси
        near = Cube(side_length=1.2).set_color(BLUE)   #ближний куб
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #дальний куб
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #заголовок вверху
        cam.add_fixed_in_frame_mobjects(cap)   #закрепить заголовок на экране
        cap.to_edge(UP)   #переместить заголовок к верхнему краю изображения
        self.add(axes, near, far, cap)   #добавить оси, два куба и заголовок в сцену
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #явно задать вид
        cam.set_focal_distance(6.0)   #уменьшить фокусное расстояние: перспектива сильнее, поэтому разница между двумя проекциями заметнее
        win.play(FadeIn(near, far), run_time=0.5)   #два куба появляются с растворением
        win.play(Wait(0.8))   #держать 0.8 с, чтобы увидеть обычную проекцию
        cam.exponential_projection = True   #переключиться на экспоненциальную проекцию: дальние объекты больше не увеличиваются чрезмерно
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #соответственно заменить текст заголовка
        win.play(Wait(1.0))   #держать 1.0 с для сравнения
        win.close()   #закрыть окно RTM
```

Что делает этот код: сегмент 1 проецирует начало координат и два единичных вектора `RIGHT` и `UP` в экранные координаты и выводит их — обратите внимание, что проекция вычисляется для **текущего вида**, поэтому спрашивать имеет смысл только после установки наклонного вида.

Сегмент 2 уменьшает фокусное расстояние до 6.0, чтобы усилить перспективу; первая половина — обычная проекция (линейная перспектива, где дальний зелёный куб чрезмерно увеличивается), а на середине `exponential_projection` переключается на `True`, и дальний объект сразу уменьшается до нормального размера — в этом и разница между двумя формулами проекции.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> Примечание:
>
> - `project_*` возвращает координаты в рамках текущей матрицы проекции, и значения меняются сразу после поворота вида — показания и картинка всегда согласованы.
> - `exponential_projection` применяется сразу после присваивания во время выполнения, и чем меньше фокусное расстояние (чем сильнее перспектива), тем очевиднее разница между двумя проекциями; стандартной линейной проекции обычно достаточно, а экспоненциальную стоит рассматривать только для очень широких глубоких сцен.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | объекты для захвата |
| `**kwargs` | `Any` | — | передаются в `get_mobjects_to_display` |

**Возвращает**: ничего. Семантика оригинала: сначала обновить матрицу поворота для текущего вида, затем «снять» объекты в массив пикселей камеры.

**Без видео**: это точка входа конвейера захвата пикселей Cairo; RTM использует векторный рендеринг Vulkan и не имеет массива пикселей, в который можно было бы «снимать», как и семейство `capture_*` на странице [Camera](01-Camera-базовая-камера-Cairo.md).

Среди прочих низкочастотных методов `get_rotation_matrix` (текущая матрица поворота 3×3) и `project_*` выше — чистые вычисления и всегда доступны; о `add_fixed_*` см. соответствующие разделы.

---

См. также: [ThreeDScene](../Специальные-сцены/02-ThreeDScene-3D-сцена.md), [Camera](01-Camera-базовая-камера-Cairo.md), [MovingCamera](02-MovingCamera-подвижная-камера.md), [Основы сцены](../Сцены/01-Основы-сцены.md)
