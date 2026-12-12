# ThreeDScene (3D-сцена)

Сцена с управлением 3D-видом: она подменяет `Scene` на `ThreeDCamera` и позволяет в любой момент менять вид (`phi` / `theta` / `gamma`), масштаб (`zoom`) и центр кадра, а также включает фоновое вращение, «дрожание» для 3D-иллюзии, семейство фиксированных объектов, привязанных к экрану, и расширенный подкласс `SpecialThreeDScene`. Углы всегда в **радианах** (`70 * DEGREES` — это 70°).

Под RTM всё это рендерится и проверено в работе; обратите внимание, что оба конструкторских параметра «вида» лишь сохраняются и сами по себе не действуют (см. пример 1).

## Параметры

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | класс камеры. **Можно передать**: `ThreeDCamera` (по умолчанию); **не рекомендуется** подменять — все `phi`/`theta`/`gamma`/`zoom` ниже работают через свойства `ThreeDCamera` |
| `ambient_camera_rotation` | `dict \| None` | `None` | **сохраняется, но не используется**: имеет вид `{"theta": 0.15}`; upstream лишь вешает его на `self.ambient_camera_rotation`, во всей библиотеке его никто не читает, и в тестах кадр не сдвигается; чтобы вращать, вызывайте `begin_ambient_camera_rotation()` в `construct` (пример 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **сохраняется, используется только позже**: он также сначала сохраняется и читается и применяется лишь при вызове `set_to_default_angled_camera_orientation()` (пример 1); чтобы задать угол напрямую, используйте `set_camera_orientation` |
| `**kwargs` | `Any` | — | передаются в `Scene.__init__` (`random_seed` и т. п., см. [Scene Basics](../Сцены/01-Основы-сцены.md)) |

> **Возвращает**: ничего (создаёт экземпляр).

Сопутствующий метод (единственное место, читающее `default_angled_camera_orientation_kwargs`):

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

Он передаёт сохранённый словарь наклонного вида (`kwargs` может переопределить на месте, например `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) в `set_camera_orientation`; **возвращает**: ничего.

#### Пример: изменение параметров конструктора

Если ничего не передавать, стартовый вид на самом деле **прямой** (`phi=0°`, `theta=0°`; классический наклонный угол сам по себе не появляется). Оба конструкторских параметра вида сохраняются, но не используются — `default_angled_camera_orientation_kwargs` ждёт вызова `set_to_default_angled_camera_orientation()`, чтобы примениться, а `ambient_camera_rotation` в upstream просто никто не читает.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # методы сцены внутри вызывают self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.5).set_color(BLUE)   # синий куб как ориентир
        cap = Text("", font_size=30, color=YELLOW)   # текст верхней подписи (содержимое меняется позже)
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану, чтобы он смотрел на зрителя при любом повороте вида
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, cube, cap)   # добавить оси, куб и заголовок в сцену
        say(cap, "default phi=0° theta=0°")   # ничего не передано: старт — прямой вид
        win.play(FadeIn(cube), run_time=0.5)   # плавно показать куб
        win.play(Wait(1.4))   # пауза 1.4 с, чтобы увидеть вид по умолчанию
        self.set_to_default_angled_camera_orientation()   # применить сохранённый наклонный вид по умолчанию {phi:70°, theta:-135°}
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # перескок к классическому наклонному виду manim
        win.close()   # закрыть окно RTM


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # конструкторский параметр лишь сохраняется в self.default_angled_camera_orientation_kwargs; сам по себе никем не используется
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # методы сцены внутри вызывают self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.5).set_color(BLUE)   # синий куб как ориентир
        cap = Text("", font_size=30, color=YELLOW)   # текст верхней подписи (содержимое меняется позже)
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, cube, cap)   # добавить оси, куб и заголовок в сцену
        say(cap, "ctor kwarg stored ... view unchanged")   # параметр конструктора передан, но его никто не читает
        win.play(FadeIn(cube), run_time=0.5)   # плавно показать куб
        win.play(Wait(1.4))   # всё ещё прямой вид: передача параметра сама по себе ни на что не влияет
        self.set_to_default_angled_camera_orientation()   # только вызов этого метода читает и применяет его
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # на этот раз перескок к пользовательскому phi=60° theta=-45°
        win.close()   # закрыть окно RTM


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # этот конструкторский параметр также лишь сохраняется в self.ambient_camera_rotation; в библиотеке его никто не читает (в upstream так же)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # методы сцены внутри вызывают self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.5).set_color(BLUE)   # синий куб как ориентир
        cap = Text("", font_size=30, color=YELLOW)   # текст верхней подписи (содержимое меняется позже)
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, cube, cap)   # добавить оси, куб и заголовок в сцену
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # сначала задать наклонный вид, чтобы было видно, вращается ли он
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # плавно показать куб
        win.play(Wait(1.5))   # кадр не сдвигается: этот параметр никто не читает
        self.begin_ambient_camera_rotation(rate=0.15)   # фоновое вращение работает только через метод
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # теперь он начинает поворачиваться
        self.stop_ambient_camera_rotation()   # остановить
        win.play(Wait(0.3))   # пауза 0.3 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: три клипа подряд, все про параметры конструктора.

- Первый ничего не передаёт, стартует с прямого вида, затем вызывает `set_to_default_angled_camera_orientation()` и перескакивает к сохранённому классическому наклонному виду (70° / -135°).
- Второй передаёт при создании пользовательский `{phi: 60°, theta: -45°}`, и кадр **всё равно не двигается** (параметр сам по себе не используется), пока не будет вызван тот же метод, который перескакивает к пользовательскому углу.
- Третий передаёт `ambient_camera_rotation={"theta": 0.15}`, и кадр не сдвигается, затем переключается на вызов `begin_ambient_camera_rotation()`, и он начинает поворачиваться — контроль, доказывающий, что оба параметра «сохраняются, но не используются».

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> Примечание: недейственность конструкторских параметров — это существующее поведение upstream `manim` 0.21; командный рендеринг и RTM ведут себя совершенно одинаково, так что это не проблема RTM.
>
> В повседневном использовании самый прямой способ задать наклонный вид — `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` в `construct`; смысл `default_angled_camera_orientation_kwargs` в том, чтобы «задать один шаг заранее и в любой момент вернуться к нему».
>
> Параметр `ambient_camera_rotation` можно вообще игнорировать; правильный путь для фонового вращения — `begin_ambient_camera_rotation()` из примера 3.

### set_camera_orientation / move_camera

`set_camera_orientation` задаёт вид **мгновенно** (без анимации, перескок за один кадр); `move_camera` двигает **с анимацией** (внутри вызывает `self.play(...)`, поэтому под RTM сначала нужно задать `self.play = win.play`). Параметры в обоих означают одно и то же, и любой параметр, переданный как `None`, остаётся без изменений.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (без изменений) | полярный угол (радианы): `0` = прямо сверху спереди, `70 * DEGREES` ≈ классический наклонный вид; **принимает** любое значение в радианах |
| `theta` | `float \| None` | `None` (без изменений) | азимут (радианы): насколько повернуть вокруг вертикальной оси, классическое значение — `-135 * DEGREES` |
| `gamma` | `float \| None` | `None` (без изменений) | угол крена (радианы): кадр «наклоняет голову» вокруг оси вида; **не рекомендуется** делать его большим, иначе текст перевернётся |
| `zoom` | `float \| None` | `None` (без изменений, т. е. `1.0`) | коэффициент масштаба: `>1` приближает, `<1` отдаляет; **принимает** обычно `0.5` ~ `3`, слишком большой — и останется только чёрное |
| `focal_distance` | `float \| None` | `None` (без изменений) | фокусное расстояние (сила перспективы), обычно оставляйте пустым, настраивайте только вместе с `zoom` |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (центр кадра) | переместить центр кадра к какому-либо объекту или координате; **принимает** mobject или `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | только для `move_camera`: другие анимации, проигрываемые **одновременно** с движением камеры |
| `**kwargs` | `Any` | — | только для `move_camera`: передаются в `self.play` (например `run_time=1.2`); у `set_camera_orientation` нет анимации, поэтому передача ничего не делает |

> **Возвращает**: ничего.

#### Пример: изменение `set_camera_orientation` / `move_camera`

`set_camera_orientation` попадает туда за один шаг, а `move_camera` плавно скользит; один пример проходит через пять точек входа — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — и в конце всё сбрасывает.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.5).set_color(BLUE)   # синий куб как ориентир
        cap = Text("", font_size=30, color=YELLOW)   # текст верхней подписи (содержимое меняется позже)
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, cube, cap)   # добавить три объекта в сцену

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # мгновенно перескочить к новому виду, без анимации
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть результат

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # анимированно облететь к новым phi/theta
        win.play(Wait(0.3))   # пауза 0.3 с

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # накренить кадр на 25° вокруг оси вида
        win.play(Wait(0.3))   # пауза 0.3 с

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # приблизить в 1.8 раза
        win.play(Wait(0.3))   # пауза 0.3 с

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # переместить центр кадра на куб
        win.play(Wait(0.6))   # пауза 0.6 с

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # сбросить phi/theta/gamma/zoom за один шаг
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # пауза 0.5 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала `set_camera_orientation` за один кадр перескакивает к виду сверху `phi=30°`, затем `move_camera` плавно переводит к `70°/-45°`, а потом тот же `move_camera` по очереди демонстрирует три «локальных» параметра: `gamma` накреняет кадр на 25°, `zoom=1.8` приближает, а `frame_center=cube` перемещает центр кадра на куб (первые два не двигают центр, последний не меняет масштаб).

В конце один `set_camera_orientation` сбрасывает `phi`/`theta`/`gamma`/`zoom`/`frame_center` разом, и камера возвращается к классическому наклонному полному виду.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> Примечание: у `set_camera_orientation` нет анимации (перескок за один кадр); для плавного перехода используйте `move_camera`. `move_camera` внутри вызывает `self.play`, поэтому под RTM сначала нужно написать `self.play = win.play`, иначе камера не сдвинется. Углы все в радианах, поэтому `25 * DEGREES` — это 25°.
>
> При сбросе не забудьте `frame_center=ORIGIN` — с одними `phi/theta` перемещённый ранее центр кадра останется там, где был.
>
> Ещё: **конструкторский параметр** `zoom` работал всегда, но во время выполнения `move_camera(zoom=…)` / `set_zoom` реально начали действовать в RTM только 2026-10-17 (до этого `camera_state` читал `camera.zoom`, мёртвый атрибут `ThreeDCamera`, записываемый один раз, тогда как анимация управляла `zoom_tracker` / `get_zoom`), поэтому приближение `zoom=1.8` в этом клипе тогда не работало; эта запись появилась уже после исправления.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

Фоновое вращение устойчиво поворачивается вокруг оси (отрицательное значение меняет направление на обратное), и поворот продвигается только «во время воспроизведения», поэтому в паре с `Wait` получается привычный орбитальный переход; вращение 3D-иллюзии слегка покачивается вокруг текущего вида, создавая ощущение глубины.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (вращение иллюзии `1`) | радианы в секунду / скорость покачивания; **принимает** любое вещественное число, в примере используются `0.15`, `0.2`; отрицательное значение меняет направление |
| `about` | `str` | `"theta"` | вокруг какой оси вращать: одно из `"theta"` (облёт вокруг вертикальной оси), `"phi"` (наклон), `"gamma"` (крен) |
| `origin_phi` | `float \| None` | `None` (берётся текущее значение) | полярный угол, вокруг которого покачивается иллюзия, обычно оставляйте пустым |
| `origin_theta` | `float \| None` | `None` (берётся текущее значение) | азимут, вокруг которого покачивается иллюзия, обычно оставляйте пустым |

> **Возвращает**: ничего (`about` у `stop_*` и `begin_*` должны идти парами).

#### Пример: изменение фонового вращения / 3D-иллюзии

Фоновое вращение устойчиво поворачивается вокруг оси, и пока оно поворачивается, кадр должен быть «в воспроизведении» (под RTM это означает во время `win.play(Wait(...))`); 3D-иллюзия слегка покачивается вокруг текущего вида.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # методы сцены внутри вызывают self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.5).set_color(BLUE)   # синий куб как ориентир
        cap = Text("", font_size=30, color=YELLOW)   # текст верхней подписи (содержимое меняется позже)
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, cube, cap)   # добавить три объекта в сцену
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # сначала задать наклонный вид

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # устойчиво облетать вертикальную ось, 0.15 радиана в секунду
        win.play(Wait(1.6))   # продолжать ждать, пока он поворачивается, чтобы кадр вращался дальше
        self.stop_ambient_camera_rotation()   # остановить (about должен совпадать с переданным в begin)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # переключиться на вращение вдоль полярного угла
        win.play(Wait(1.6))   # продолжать ждать, пока он поворачивается
        self.stop_ambient_camera_rotation(about="phi")   # остановить

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # слегка покачивать вокруг текущего вида для ощущения глубины
        win.play(Wait(1.6))   # продолжать ждать, пока он покачивается
        self.stop_3dillusion_camera_rotation()   # остановить
        win.play(Wait(0.3))   # пауза 0.3 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он задаёт камере наклонный вид, затем запускает три сегмента вращения: первый устойчиво облетает вертикальную ось (`about="theta"`) за 1.6 секунды и останавливается; второй переключается на `about="phi"` и поворачивается в направлении наклона ещё 1.6 секунды, а `stop` получает тот же `about` обратно; третий запускает вращение 3D-иллюзии (`rate=1`), кадр слегка покачивается вокруг текущего вида, создавая ощущение глубины, и в конце оно останавливается и завершается.

Всё это время верхний заголовок остаётся обращённым к зрителю, поскольку прикреплён к экрану.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> Примечание: `about` у `stop_*` должен совпадать с переданным в `begin_*` (`theta` и `phi` останавливают каждый свой; передайте не тот — и оно не остановится).
>
> Вращение продвигается только «во время воспроизведения», что под RTM означает вращение во время ожиданий вроде `win.play(Wait(1.6))` — не переключайтесь на форму, которая не входит в цикл воспроизведения. У конструкторского параметра `ambient_camera_rotation` такого эффекта нет (см. пример 1); чтобы вращать, нужно вызывать метод.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` «прикрепляет» объект к экрану (и положение, и ориентация зафиксированы, поэтому он не движется, как бы ни поворачивалась камера — удобно для заголовков и формул в 3D-сцене); `add_fixed_orientation_mobjects` фиксирует только **ориентацию** (текст всегда смотрит на камеру, но его положение по-прежнему в 3D-пространстве, и он смещается вместе с перспективой камеры); `remove_*` снимает соответствующую блокировку.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | объекты для прикрепления (или освобождения); можно передать несколько сразу |
| `**kwargs` | `Any` | — | только для `add_fixed_orientation_mobjects`: `use_static_center_func: bool`, `center_func: Callable`, которые управляют алгоритмом центра для блокировки ориентации, обычно оставляйте пустыми |

> **Возвращает**: ничего.

#### Пример: изменение `add_fixed_in_frame_mobjects`

Два объекта в одной сцене: заголовок использует `fixed_in_frame` (зафиксированы и положение, и ориентация), а метка использует `fixed_orientation` (только ориентация); после одного облёта они освобождаются, и оба сразу снова становятся обычными 3D-объектами.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        axes = ThreeDAxes()   # 3D-оси по умолчанию
        cube = Cube(side_length=1.2).set_color(BLUE)   # синий куб как ориентир
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # заголовок, демонстрирующий прикрепление к экрану
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # метка, демонстрирующая блокировку ориентации
        tag.next_to(cube, UP)   # поставить метку над кубом в 3D-пространстве
        self.add_fixed_in_frame_mobjects(title)   # заголовок: и положение, и ориентация зафиксированы на экране
        title.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add_fixed_orientation_mobjects(tag)   # метка: зафиксирована только ориентация, положение по-прежнему в 3D-пространстве
        self.add(axes, cube, tag)   # добавить оси, куб и метку в сцену (заголовок уже прикреплён)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # задать наклонный вид
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть положение двух объектов

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # облететь на 90°: заголовок не двигается, метка смещается вместе с кубом в кадре
        win.play(Wait(0.4))   # пауза 0.4 с

        self.remove_fixed_in_frame_mobjects(title)   # снять прикрепление к экрану
        self.remove_fixed_orientation_mobjects(tag)   # снять блокировку ориентации
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # облететь ещё раз: оба объекта становятся обычными 3D-объектами и наклоняются вместе с видом
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он задаёт наклонный вид, чтобы увидеть начальное состояние двух объектов — жёлтый заголовок приклеен к верху экрана, зелёная метка висит над кубом в 3D-пространстве.

Первый `move_camera` облетает на 90°: заголовок не двигается (он прикреплён), а метка смещается в кадре вместе с кубом (потому что её положение по-прежнему в 3D-пространстве). Затем обе блокировки снимаются, и на втором облёте оба становятся обычными 3D-объектами и наклоняются вместе с видом, поворачиваясь к зрителю спиной.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> Примечание: `add_fixed_in_frame_mobjects` добавляет объект **сразу в сцену**, поэтому `self.add(...)` снова не нужен (именно поэтому заголовок не фигурирует среди аргументов `self.add` в примере); `remove_*` только снимает блокировку, а объект остаётся в сцене.
>
> Для текста, который должен «всегда смотреть на камеру, но всё же смещаться перспективой» (например, метка, прикреплённая к объекту), используйте `fixed_orientation`; для чего-то полностью неподвижного (заголовки, подписи) используйте `fixed_in_frame`.

### class SpecialThreeDScene

Улучшенный `ThreeDScene`: затенение и экспоненциальная проекция включены по умолчанию, и он приносит с собой параметры по умолчанию для набора 3D-осей и сферы.

Сопутствующие методы: `get_axes()` строит 3D-оси, `get_sphere(**kwargs)` строит сферу, `get_default_camera_position()` возвращает словарь вида по умолчанию, а `set_camera_to_default_position()` возвращает камеру к наклонному виду по умолчанию.

> У upstream `manim` 0.21 в этом подклассе **три бага** (он читает `self.renderer` во время конструирования, стандартный `three_d_axes_config` содержит удалённый `tick_frequency`, а `get_axes` использует удалённый `axis.tick_marks`); наследование как есть падает и при командном рендеринге.
>
> В примере приведены три обходных пути; скопируйте их — и рендеринг заработает.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | обрезать оси по радиусу сферы (вместо бесконечного продолжения); **принимает** `False`, чтобы оси проходили сквозь сферу |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | затенение + экспоненциальная проекция; обычно не трогайте |
| `three_d_axes_config` | `dict` | см. исходный код | параметры `get_axes()`; стандартное значение upstream содержит нерабочий `tick_frequency`, поэтому в примере подставляется собственный `AXIS_CFG` |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | параметры по умолчанию для `get_sphere()`, которые `get_sphere(**kwargs)` может переопределить на месте |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | собственный наклонный вид подкласса по умолчанию (обратите внимание: `-110°`, а не `-135°`, сохраняемый `ThreeDScene`) |
| `low_quality_config` | `dict` | см. исходный код | **не стоит возиться**: это переопределение, которое ManimCE готовит для уровня `-ql`, а у RTM уровней нет, поэтому поле не читается |
| `**kwargs` | `Any` | — | передаются в `ThreeDScene.__init__` |

> **Возвращает**: ничего (создаёт экземпляр).

#### Пример: изменение `SpecialThreeDScene`

`SpecialThreeDScene` приносит с собой обрезанные оси, полупрозрачную сферу и собственный вид по умолчанию; три обходных пути соответствуют трём багам upstream и прописаны в комментариях.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# баг 2 upstream manim 0.21: tick_frequency в стандартном three_d_axes_config
# больше не существует в NumberLine из 0.21, поэтому передача как есть вызывает TypeError; уберите эту запись
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # баг 1 upstream manim 0.21: SpecialThreeDScene читает self.renderer
        # до super().__init__(), поэтому подставьте заглушку, несущую только camera_config
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # подменить стандартный конфиг осей, несущий tick_frequency

    def get_axes(self):
        # баг 3 upstream manim 0.21: у NumberLine больше нет атрибута tick_marks,
        # поэтому используйте get_tick_marks(); остальное дословно из исходников manim
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        axes = self.get_axes()   # строятся из three_d_axes_config; оси обрезаны по радиусу сферы
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # по умолчанию sphere_config radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # верхний заголовок
        self.add_fixed_in_frame_mobjects(cap)   # прикрепить заголовок к экрану
        cap.to_edge(UP)   # переместить заголовок к верхнему краю кадра
        self.add(axes, sphere, cap)   # добавить оси, сферу и заголовок в сцену
        self.set_camera_to_default_position()   # вернуться к default_angled_camera_position (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # вывести вид по умолчанию в консоль
        win.play(Wait(0.8))   # пауза 0.8 с, чтобы увидеть наклонный вид по умолчанию
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # облететь, чтобы показать ощущение глубины
        win.play(Wait(0.4))   # пауза 0.4 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он обходит баги upstream тремя приёмами (заглушка `renderer`, отбрасывание `tick_frequency`, переопределение `get_axes`), затем строит оси «обрезанные по радиусу сферы» и полупрозрачную сферу из конфига и прикрепляет заголовок.

`set_camera_to_default_position()` возвращает к собственному наклонному виду подкласса по умолчанию (в консоль также выводится содержимое `get_default_camera_position()`), а после паузы в 0.8 секунды `move_camera` один раз облетает, чтобы показать ощущение глубины.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> Примечание: все три обходных пути обязательны (заглушка `self.renderer`, отбрасывание `tick_frequency`, `get_tick_marks()`); без любого из них происходит падение, так что просто скопируйте их — это не специфичные для RTM заплатки, и обычному командному рендерингу они тоже нужны.
>
> Вид по умолчанию у `SpecialThreeDScene` — `phi=70° theta=-110°`, что не совпадает с `-135°`, сохраняемым в конструкторе `ThreeDScene`, так что не путайте их.
>
> `low_quality_config` предназначен для низкокачественного уровня `-ql` в ManimCE; у RTM уровней нет, поэтому это поле никогда не читается.

---

См. также: [ThreeDCamera](../Камеры/03-ThreeDCamera-3D-камера.md), [MovingCameraScene](01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md), [Scene Basics](../Сцены/01-Основы-сцены.md)
