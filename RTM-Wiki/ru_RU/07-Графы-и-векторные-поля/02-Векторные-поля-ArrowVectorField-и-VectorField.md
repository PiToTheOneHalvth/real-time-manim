# Векторные поля: ArrowVectorField и VectorField

Все три наследуются от `VectorField`: передайте ему `func(point) -> vector`, и он обработает раскраску, сгенерирует видимые элементы и будет толкать mobject вдоль поля.

Модульная константа `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` — палитра по умолчанию для «градиента по величине»; она не экспортируется на верхнем уровне, поэтому импортируйте её так: `from manim.mobject.vector_field import ...`.

В RTM нет отдельного рендерера векторных полей; используется общий резервный механизм отрисовки векторов. В тестах работают сетка стрелок, один шаг RK4, непрерывное течение через updater и групповой дрейф submobject (см. примеры ниже).

## ArrowVectorField — представление векторного поля сеткой стрелок

### class ArrowVectorField (универсальный резервный рендеринг векторов RTM)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

Сэмплирует `func` на регулярной сетке и рисует целое поле стрелок `Vector`; по умолчанию **цвет стрелок градиентно меняется по `colors` в зависимости от величины** (если задан `color`, всё поле одноцветное), а длины сжимаются с помощью `length_func`, чтобы они не становились слишком длинными. **Возвращает** `ArrowVectorField` (это `VGroup`, который можно напрямую передать в `self.add`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | обязательный | функция поля: позиция → вектор |
| `color` | `ParsableManimColor \| None` | `None` | если задан, всё поле одноцветное, а раскраска по позиции отключена |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | отображение вектор → скаляр; по умолчанию `np.linalg.norm` (величина) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | диапазон скаляров, отображаемых в первый/последний цвет градиента |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | список цветов градиента |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]`; по умолчанию — диапазон кадра, шаг по умолчанию 0.5 |
| `three_dimensions` | `bool` | `False` | 3D-сэмплирование; автоматически становится `True`, если задан `z_range` |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | фактическая величина → отображаемая длина (по умолчанию насыщающее сжатие) |
| `opacity` | `float` | `1.0` | непрозрачность стрелок |
| `vector_config` | `dict \| None` | `None` | передаётся в конструктор `Vector` (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | передаётся в `VectorField` |

Другой публичный метод ⚪: `get_vector(point)` — строит одну стрелку по функции поля и раскраске (обычно вызывается автоматически).

#### Пример: параметры конструктора ArrowVectorField

Одно и то же поле отрисовано дважды. В первом варианте используется раскраска и функция длины по умолчанию: стрелки получают градиент синий→зелёный→жёлтый→красный по величине; во втором используются `color=RED` для одного цвета, `length_func=lambda x: x/3` для постоянной линейной длины и `vector_config={"stroke_width": 2}` для более тонких древков.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False использует раскраску и функцию длины по умолчанию; True переключает на один цвет + линейную длину

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # показать текущие параметры конструктора
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # функция поля: позиция -> вектор
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # параметр "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # сетка сэмплирования
                color=RED,                              # параметр "color": всё поле одноцветное
                length_func=lambda x: x / 3,            # параметр "length_func": постоянная линейная длина
                vector_config={"stroke_width": 2},      # параметр "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # параметр "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # сетка сэмплирования
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # всё поле стрелок появляется с растворением
        win.play(Wait(1.6))   # подождать 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он строит функцию поля «позиция→вектор» с помощью `sin/cos` и сэмплирует по одной стрелке на каждую 1 единицу на сетке по `x∈[-4,4]`, `y∈[-2.5,2.5]`; `vf.shift(DOWN * 0.75)` сдвигает всё поле вниз, чтобы верхний ряд стрелок оставлял зазор под заголовком.

В первом варианте используется поведение конструктора по умолчанию: стрелки получают градиент синий-зелёный-жёлтый-красный по величине, а длины сжимаются сигмоидой.

Во втором варианте одновременно меняются три параметра:

- всё поле красное;
- длина становится линейной `x/3`, поэтому стрелки с большей величиной заметно длиннее;
- древка утончаются до ширины 2.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> Примечание:
>
> - `color` и `colors` / `color_scheme` взаимно исключают друг друга по эффекту: как только задан `color`, всё поле становится одного цвета; чтобы вернуть градиент по позиции, оставьте `color` как `None`.
> - `length_func` получает **нормализованную величину**, и её возвращаемое значение напрямую используется как длина стрелки; задайте ей константную функцию, чтобы рисовать стрелки одинаковой длины.

## VectorField — базовый класс векторного поля (ничего не рисует, только задаёт правила движения)

### class VectorField (универсальный резервный рендеринг векторов RTM)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

Общий базовый класс `ArrowVectorField` и `StreamLines`; сам по себе он не создаёт видимых элементов. Он предоставляет весь набор методов для «движения mobject вдоль поля» плюс механизм раскраски по позиции; параметры такие же, как в таблице выше (без параметров сетки).

### Публичные методы

| Сигнатура | Частота | Эффект |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | толкает `mob` на один шаг вдоль поля с помощью RK4; больший `dt` перемещает дальше, больший `substeps` точнее; `pointwise=True` толкает поточечно (что искажает) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | возвращает updater; передайте его в `mob.add_updater(...)`, чтобы mobject непрерывно двигался вдоль поля |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | толкает каждый собственный submobject на один шаг |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | прикрепляет updater, чтобы все submobject непрерывно двигались; повторный вызов заменяет старый updater |
| `stop_submobject_movement() -> VectorField` | 🟡 | останавливает предыдущий updater |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | статический помощник: возвращает `lambda p: func(p - shift_vector)`, сдвигая область определения функции поля |
| `scale_func(func, scalar) -> Callable` | 🟡 | статический помощник: возвращает `lambda p: func(p * scalar)`, масштабируя область определения функции поля |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | преобразует опорные точки поля в заданную систему координат (**вызывать только один раз**; преобразует на месте) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | строит растровое изображение с раскраской по позиции (`StreamLines` использует его внутри для раскраски); для одноцветного поля выдаёт ошибку |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | векторизованная функция градиента «массив скаляров → массив RGBA» (используется рендерером OpenGL) |

### nudge / get_nudge_updater — толчок за один шаг и непрерывное течение

`vf.nudge(dot, dt=1, substeps=20)` толкает красную точку на один большой шаг вдоль поля с помощью RK4 (**она сразу оказывается на месте**, без анимации — сопроводите это аннотацией `Line`, чтобы смещение было видно); после того как `dot.add_updater(vf.get_nudge_updater(speed=1))` переключает её на непрерывный updater, красная точка продолжает течь вдоль линий поля.

#### Пример: nudge за один шаг и непрерывный updater

Полупрозрачное поле как фон; красная точка сначала толкается в новую позицию одним шагом RK4 (оранжевая линия отмечает смещение этого шага), затем прикрепляется `get_nudge_updater`, чтобы точка текла вдоль поля 2 секунды, и наконец `clear_updaters` останавливает её.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # двухстрочная подпись с сигнатурой
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # функция поля
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # полупрозрачное поле как фон
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # поле и красная точка появляются с растворением
        start = dot.get_center().copy()   # запомнить начальную точку
        vf.nudge(dot, dt=1, substeps=20)   # параметры "dt" / "substeps": один большой шаг RK4 (мгновенно, без анимации)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # нарисовать смещение этого шага
        win.play(Create(step), run_time=0.9)   # оранжевый отрезок отмечает смещение за один шаг
        win.play(Wait(0.8))   # подождать 0,4.6 с
        dot.add_updater(vf.get_nudge_updater(speed=1))   # параметр "speed": переключиться на непрерывное течение вдоль поля
        win.play(Wait(2.0))   # красная точка течёт вдоль поля 3.2 секунды
        dot.clear_updaters()   # отсоединить updater; точка останавливается
        win.play(Wait(1.6))   # подождать 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: стрелочная сетка с `opacity=0.4` служит фоном, сдвинутая вниз с `y_range=[-3.3, 0.7, 0.8]`, чтобы оставить место для трёх строк заголовка; красная точка находится в `[1.5, -2.2]`, где стрелки устойчиво указывают вверх-влево, так что за потоком легко следить.

`vf.nudge(dot, dt=1, substeps=20)` работает **однократно**: точка сразу прыгает по стрелкам в новую позицию вверху слева, поэтому вручную рисуется оранжевый отрезок от начальной точки, отмечающий смещение этого шага.

Затем `add_updater(vf.get_nudge_updater(speed=1))` переключает режим на непрерывный; красная точка продолжает двигаться вверх-влево вдоль тех же линий поля (в соответствии с направлением стрелок и не выходя за кадр), и один вызов `clear_updaters()` замораживает её.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> Примечание:
>
> - `nudge` сам по себе **не создаёт анимацию** (точка телепортируется); если нужно увидеть процесс, добавьте собственную аннотацию `Line` или переключитесь на updater.
> - При `substeps=1` RK4 вырождается в один сэмпл; большой `dt` легко проскакивает, поэтому в анимациях обычно используют `dt=1, substeps=20` — «большой быстрый толчок».
> - После прикрепления непрерывного updater **точка движется, пока продолжает рендериться кадр** — всегда помните о `clear_updaters()`.

### start_submobject_movement / stop_submobject_movement — групповой дрейф

Вызовите `start_submobject_movement(speed=...)` для `ArrowVectorField` целиком (`StreamLines` ведёт себя так же), и каждая его стрелка начнёт дрейфовать вдоль поля индивидуально; `stop_submobject_movement()` замораживает их в текущих позициях. В примере поле сдвинуто вниз и используется `speed=0.6`, чтобы дрейф оставался ниже подписей и внутри кадра.

#### Пример: групповой дрейф submobject

Слегка более разреженная сетка зелёных стрелок (`y_range=[-2.6, 0.4, 1.0]`, сдвинутая вниз целиком): после `start_submobject_movement(speed=0.6)` все стрелки дрейфуют вдоль поля вместе в течение 2 секунд, затем `stop_submobject_movement()` замораживает их.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # подпись с сигнатурой
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # функция поля
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # слегка более разреженная сетка зелёных стрелок
        win.play(FadeIn(vf), run_time=1.0)   # всё поле стрелок появляется с растворением
        vf.start_submobject_movement(speed=0.6)   # параметр "speed": все стрелки дрейфуют вдоль поля вместе
        win.play(Wait(2.0))   # дрейф в течение 3.2 секунд
        vf.stop_submobject_movement()   # остановиться в текущей позиции
        win.play(Wait(2.8))   # подождать 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он увеличивает шаг сетки до 1.5 и делает всё поле зелёным, получая разреженный массив стрелок. `start_submobject_movement(speed=0.6)` прикрепляет updater вдоль поля к **каждой стрелке**, поэтому за 2 секунды всё поле дрейфует синхронно, как будто его сдувает ветром, а один вызов `stop_submobject_movement()` замораживает их все.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> Примечание:
>
> - Этот метод перемещает собственные submobject объекта поля (каждый `Vector`); он **не** заставляет произвольный mobject следовать за полем — чтобы толкать что-то другое, используйте `nudge` / `get_nudge_updater`.
> - Повторный вызов заменяет старый updater; остановить его можно только через `stop_submobject_movement()`, а `clear_updaters()` на него не влияет.

---

См. также: [StreamLines](02b-StreamLines.md) · [Graph and DiGraph](01-Теория-графов-Graph-и-DiGraph.md) · [Редактирование и компоновка графов](01b-Редактирование-графа-и-преобразования-компоновки.md)
