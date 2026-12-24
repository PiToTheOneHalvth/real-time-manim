# StreamLines

Рассыпает «тестовые частицы» по сетке, интегрирует их траектории вдоль поля методом Эйлера и рисует их как плавные кривые, которые сразу показывают направление потока; цвета по умолчанию берутся из градиента в соответствии с напряжённостью поля. **Построение моделирует каждый полный след**, поэтому большее `virtual_time` замедляет построение. В RTM нет специального рендерера линий тока; рендеринг идёт через общий запасной механизм векторных полей. В тестах построчное создание, непрерывный поток и плавное затухание работают (см. примеры ниже).

## class StreamLines (общий запасной рендеринг векторных полей в RTM)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### Параметры

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable` | required | функция поля |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | same as `ArrowVectorField` | same as above | связанные с раскраской |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | **область порождения** частиц (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | трёхмерные линии тока |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | амплитуда случайного дрожания для каждой точки порождения (чтобы вид не был слишком регулярным) |
| `n_repeats` | `int` | `1` | сколько частиц порождать в каждой точке порождения |
| `dt` | `float` | `0.05` | шаг интегрирования; меньше — точнее траектории |
| `virtual_time` | `float` | `3` | моделируемая «длительность» каждой линии тока; больше — длиннее линии и медленнее построение |
| `max_anchors_per_line` | `int` | `100` | максимальное число опорных точек на линию; избыток прореживается (снижает сложность, но не длину) |
| `padding` | `float` | `3` | насколько частица может выйти за пределы бокса порождения до завершения |
| `stroke_width` | `float` | `1` | толщина линии |
| `opacity` | `float` | `1` | непрозрачность |
| `**kwargs` | - | - | передаются в `VectorField` |

**Возвращает** объект `StreamLines`; каждая линия тока хранится в атрибуте `stream_lines`.

### Методы анимации

| Сигнатура | Частота | Эффект |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | рисует линии тока по одной в **случайном порядке**; `run_time` по умолчанию равен `virtual_time`, `lag_ratio` по умолчанию равен `run_time/2/line count` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | запускает анимацию **непрерывного потока** (прикрепляет updater, без возвращаемого значения); `warm_up=True` сначала зажигает линии по одной, а `time_width` — доля каждой линии, видимая одновременно |
| `end_animation() -> AnimationGroup` | 🔴 | плавно гасит непрерывную анимацию (вызывает `ValueError`, если `start_animation` не вызывался); возвращает анимацию, готовую к проигрыванию |

#### Пример: create рисует линии по одной в случайном порядке

Поле `sx*sin + sy*cos` с сеткой порождения `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, шаг 0.9, сдвинутое вниз целиком, чтобы не пересекаться с заголовком. Однородный бирюзовый цвет, толщина линии 4, `padding=0.45`, ограничение опорных точек 50 и `virtual_time=3.0` дают более длинные, гладкие непрерывные линии тока; `sl.create(run_time=2.3)` рисует линии по одной в случайном порядке.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # подпись с сигнатурой
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # функция поля
        sl = StreamLines(
            func,                                   # параметр "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # нарисовать линии по одной в случайном порядке
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: во время построения траектория каждой линии тока уже полностью проинтегрирована. `virtual_time=3.0` моделирует 3 виртуальные секунды для более длинных траекторий, а `max_anchors_per_line=50` сохраняет гладкость дуг (больше опорных точек — медленнее построение); `padding=0.45` позволяет линиям выходить немного за пределы поля порождения, а не обрезаться по его краю.

Затем `sl.create(run_time=2.3)` рисует эти кривые по одной в **случайном порядке** — значение `lag_ratio` по умолчанию автоматически распределяет их как `run_time/2/line count`, придавая всему фрагменту ритм ступенчатого роста.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> Примечание:
>
> - `run_time` у `create()` **по умолчанию равен `virtual_time`** — если его опустить, отрисовка будет выглядеть как трёхсекундное ожидание.
> - Большее `virtual_time` замедляет построение (весь след интегрируется при создании); для больших полей сначала уменьшите его или уменьшите `max_anchors_per_line`.

#### Пример: start_animation / end_animation — непрерывный поток

Те же линии тока сначала рисуются с помощью `create`, затем `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` прикрепляет непрерывный поток, а через 3.2 секунды `win.play(sl.end_animation(), ...)` плавно его гасит.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # подпись с сигнатурой
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # функция поля
        sl = StreamLines(
            func,                                   # параметр "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # сначала нарисовать линии тока
        self.add(sl)   # поместить сам "sl" в сцену: updater живёт на нём, и без add всё поле будет чёрным
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # параметры "flow_speed" / "time_width"
        win.play(Wait(3.2))   # светящаяся точка продолжает течь вдоль линий 3.2 секунды
        win.play(sl.end_animation(), run_time=1.2)   # плавно погасить непрерывную анимацию
        win.close()   # закрыть окно RTM
```

Что делает этот код: `start_animation` **прикрепляет updater напрямую** (у него нет возвращаемого значения, и его нельзя проиграть через `play` отдельно), поэтому просто вызовите его перед `win.play(Wait(3.2))`.

Каждый из трёх параметров отвечает за одно:

- `flow_speed=1.5` определяет, как быстро движется светящаяся точка;
- `time_width=0.5` определяет, какая доля каждой линии освещена одновременно;
- `warm_up=False` пропускает «построчный разогрев» и поток начинается сразу.

Наконец `end_animation()` возвращает анимацию, готовую к проигрыванию, которая плавно гасит непрерывный эффект.

Строку `self.add(sl)` посередине нельзя опускать: `create` помещает в сцену только **каждую отдельную линию**; сама группа `sl` не находится в сцене, хотя updater живёт на `sl`. Без её добавления `begin()` уже обрезал линии до пустого состояния, а updater никогда не запускается, поэтому кадр получается полностью чёрным (на обоих движках измерено одинаково).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> Примечание:
>
> - `end_animation()` вызывает `ValueError`, если `start_animation` **никогда не вызывался**; наоборот, один только `start_animation` без гашения тоже рендерится нормально (кадр просто остаётся в состоянии потока), но эта пара должна появляться вместе, чтобы правильно объяснить этот API-дуэт.
> - Во время непрерывной анимации светящиеся точки продолжают двигаться через `Wait`, поэтому содержимое кадра отличается от кадра к кадру; фаза светящихся точек может немного различаться между двумя движками — это нормально.
> - **Самый смертельный подводный камень — забыть `self.add(sl)`** — симптом в том, что всё поле линий тока исчезает, как только начинается поток, без какой-либо ошибки.

---

См. также: [Vector Fields and Streamlines](02-Векторные-поля-ArrowVectorField-и-VectorField.md) · [Graph and DiGraph](01-Теория-графов-Graph-и-DiGraph.md) · [Graph Editing and Layout](01b-Редактирование-графа-и-преобразования-компоновки.md)
