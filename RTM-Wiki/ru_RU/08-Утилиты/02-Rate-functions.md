# Rate functions

Rate function сопоставляет прогресс анимации `t ∈ [0, 1]` фактическому прогрессу `f(t)`; передайте её через `play(..., rate_func=...)` — одно и то же перемещение с другой кривой ощущается совершенно иначе.

Общие функции экспортируются на верхнем уровне (`rate_func=smooth`); стандартные easing-функции `ease_*` **не экспортируются**, поэтому нужно писать `rate_func=rate_functions.ease_out_bounce`. Близкие родственники вроде `smoothstep` / `smootherstep` и семейство `ease_*` проходят через общий fallback, который RTM рендерит с поточечным вычислением (`use_vectorized=False`; скалярная реализация столь же безопасна).

Три примера рисуют соответственно «четыре общие кривые», «четыре декорированные кривые» и «одно перемещение × четыре rate function»; все они отрендерены в RTM.

> **Обновление от 2026-10-17 (унифицированный подсчёт)**: в manim 0.21 модуль `manim.utils.rate_functions` **определяет 50 имён** = **47 rate functions** (`__all__` явно перечисляет 17 + полное семейство `ease_*` из 30, взятое как атрибуты модуля) + 2 декоратора (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`) — что пункт в пункт соответствует четырём разделам этой страницы 12 + 5 + 30 + 3 = 50. `real_time_manim` экспортирует **17** из них на верхнем уровне (12 общих + 5 специальных/фабричных); 30 `ease_*`, а также декораторы/`Protocol` не находятся на верхнем уровне и требуют префикса `rate_functions.`.

## `rate_func` (параметр анимации для `play`)

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | Может быть: общая функция верхнего уровня (`linear`, `smooth`, `rush_into`, …), результат фабрики (`squish_rate_func(smooth, 0.2, 0.8)`) или стандартная easing-функция `rate_functions.ease_*`; на входе `t ∈ [0, 1]`, на выходе фактический прогресс (**может выходить за пределы 0-1** — это нормально для перемещения, но не используйте функции с перелётом для свойств типа `set_opacity`) |

#### Пример: одно перемещение × четыре rate function

Четыре дорожки рисуют один и тот же трек перемещения; в маленьком прямоугольнике слева от каждой дорожки находится миниатюра кривой скорости этой дорожки, а четыре точки одного цвета стартуют вместе — отличается только `rate_func`, и их позиции сразу расходятся; точка с `there_and_back` в конце даже возвращается к старту.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        names = ["linear", "smooth", "rush_into", "there_and_back"]   #одна rate function на дорожку
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   #начало и конец трека перемещения (одинаковы для всех четырёх)
        mx0, mx1 = -5.0, -3.0   #горизонтальный размер маленького прямоугольника с кривой слева
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   #y-координата каждой дорожки
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   #пустой маленький прямоугольник как область графика
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   #название дорожки слева от прямоугольника с кривой

            def g(u, f=f):   #нарисовать rate function этой дорожки в прямоугольнике (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   #ограничить значения вне диапазона краем прямоугольника
                return y + (v - 0.5) * 0.8   #f=0 → низ прямоугольника, f=1 → верх прямоугольника

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   #миниатюра кривой скорости этой дорожки
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   #трек перемещения (полупрозрачная серая линия)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   #стартовая точка того же цвета, что и кривая
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   #примечание внизу
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=1.0)   #четыре дорожки и примечание занимают свои места
        self.add(*[d for d, _, _ in dots])   #добавить четыре точки в сцену (все стартуют с левого конца трека)
        win.play(*[d.animate(run_time=2.5, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   #параметр "rate_func": одно перемещение × четыре rate function, стартующие вместе
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: у четырёх дорожек одинаковые треки, стартовые точки и длительности; единственная переменная — `rate_func`, переданная в `animate`:

- `linear` проходит путь с постоянной скоростью;
- `smooth` — медленная на обоих концах и быстрая в середине;
- `rush_into` стартует крайне медленно и ускоряется к концу;
- `there_and_back` доходит до конца и возвращается к старту.

Кривая того же цвета в каждом маленьком прямоугольнике — это форма `f(t)` для этой дорожки; текущая позиция точки покадрово соответствует высоте кривой.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> Примечание:
>
> - `rate_func` принимает функцию **прогресс→прогресс**, а не временную метку easing.
> - Такие функции, как `there_and_back` / `wiggle`, возвращаются к нулю в конце анимации, что для перемещения проявляется как «возврат к старту»; использовать их для свойств со строгим диапазоном 0-1, например `set_fill(opacity=...)`, некорректно.

## Общие rate functions (доступны напрямую на верхнем уровне) (12)

| Функция | RTM | Частота | Форма кривой |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | тождественная прямая `y = t`, постоянная скорость |
| `smooth` | — | 🔴 | S-образная сигмоида (`inflection=10`), плавный старт и финиш — **значение по умолчанию в Manim для большинства анимаций** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, первая производная равна 0 на концах, классический SmoothStep |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, первая и вторая производные равны 0 на концах, мягче, чем smoothstep |
| `smoothererstep` | — | ⚪ | версия с гладкостью третьего порядка (третья производная равна нулю), самая мягкая S-форма |
| `there_and_back` | — | 🔴 | туда и обратно: 0→1→0, максимум скорости в середине, подходит для «отскока и сброса» |
| `there_and_back_with_pause` | — | 🟡 | как выше, но задерживается на дальнем конце на `pause_ratio=1/3` времени перед возвратом |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: почти мгновенно доходит до конца, затем долго сходится; подходит для «влететь и стабилизироваться» |
| `rush_into` | — | 🟡 | ускоряющаяся кривая: очень медленный старт, резкий рывок к концу (внезапная остановка) |
| `rush_from` | — | 🟡 | замедляющаяся кривая: резкий старт, мягкое завершение |
| `slow_into` | — | ⚪ | четверть окружности `sqrt(1−(1−t)²)`: стартует на полной скорости, затухает до 0 (без ease-in) |
| `double_smooth` | — | ⚪ | `smooth` на каждой половине; короткая «пауза» около середины |

#### Пример: кривые четырёх общих rate functions

В системе координат, где по оси x отложен прогресс `t`, а по оси y — фактический прогресс `f(t)`, по одной рисуются четыре кривые `linear`, `smooth`, `rush_into`, `rush_from`, а справа появляется легенда того же цвета — когда `f(t)` выше диагонали, анимация опережает время, когда ниже — отстаёт.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        x0, x1, y0, y1 = -4.25, 2.45, -2.95, 0.45   #область графика: t слева направо, f(t) снизу вверх
        lo, hi = -0.05, 1.05   #вертикальный диапазон отображения (по 5% запаса с каждого конца)

        def plot(f, color):   #нарисовать rate function как кривую: перевести экранный x обратно в t, затем отобразить f(t) в область графика
            def g(u):
                t = (u - x0) / (x1 - x0)   #экранный x → прогресс t
                y = f(t)   #фактический прогресс, заданный rate function
                if y < lo:
                    y = lo   #ограничить значения вне диапазона (wiggle в примере 2 выходит за пределы 0-1)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   #отобразить в y-координату сцены
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #ось x: прогресс t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #ось y: фактический прогресс f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #название оси x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #название оси y
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   #отметка начала координат
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #отметка t=1
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   #отметка f(t)=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.9)   #сначала размещаются оси

        names = ["linear", "smooth", "rush_into", "rush_from"]   #четыре общие rate functions
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #i-я кривая
            lab = Text(nm, font_size=17, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #нарисовать каждую кривую по очереди
            win.play(FadeIn(lab), run_time=0.7)   #затем добавить её название
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала создаётся система координат «t по горизонтали, f(t) по вертикали», затем по одной рисуются четыре общие rate functions:

- серая `linear` — это диагональ (постоянная скорость);
- синяя `smooth` — S-образная кривая, пологая на концах и крутая в середине;
- зелёная `rush_into` всё время остаётся ниже диагонали (медленный старт, догоняет позже);
- красная `rush_from` — наоборот (быстрый старт, отставание в конце).

Все четыре кривые используют одну обёртку `plot`: экранная координата x переводится обратно в `t`, после чего `f(t)` линейно отображается в область графика. Система координат сужена до `(-4.25..2.45) × (-2.95..0.45)`, а правая легенда выровнена единообразно с зазором от концов кривых, поэтому вся композиция центрирована и больше не касается краёв и не лежит на кривых.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> Примечание:
>
> - 12 общих функций, таких как `linear` / `smooth`, экспортируются напрямую на верхнем уровне `manim`; работают оба варианта: `from manim import linear` или `from manim.utils.rate_functions import linear`.
> - Семейство `smoothstep`, если оно не перечислено отдельно, проходит через общий fallback с поточечным вычислением (`use_vectorized=False`); форма кривой идентична, но оно не использует векторизованный быстрый путь.

## Специальные и фабричные функции (5)

| Функция | RTM | Частота | Форма кривой и применение |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | сначала немного тянет **назад**, затем устремляется к концу — пружинистое ощущение «предвкушения» |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, колеблется между 0 и 1 `wiggles` раз |
| `lingering` | — | ⚪ | линейно на `[0, 0.8]`, затем стоит на месте последние 20% (затянутый финиш) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **фабрика**: достигает только `proportion` × результата `func`, всегда «не совсем там» |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **фабрика**: сжимает `func` во временной интервал `[a, b]`, удерживая 0 до и 1 после |

#### Пример: кривые фабрик / туда-обратно / стандартных easing

Четыре «декорированные» rate function в одной системе координат:

- `squish_rate_func(smooth, 0.2, 0.8)` сжимает S-кривую в 0.2-0.8;
- `wiggle(t, 3)` колеблется три раза;
- `lingering` задерживается в конце;
- `rate_functions.ease_out_bounce` — это мяч, отскакивающий при приземлении.

Эта группа выходит за пределы 0-1, поэтому диапазон оси y расширен до −1.1-1.4.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import rate_functions
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        x0, x1, y0, y1 = -4.85, 1.85, -2.95, 0.45   #область графика
        lo, hi = -1.1, 1.4   #эта группа выходит за пределы 0-1 (wiggle колеблется, ease тянет назад), поэтому диапазон расширен

        def ypos(v):   #преобразовать значение f в y-координату сцены (для подписей отметок)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   #аналогично нарисовать rate function как кривую
            def g(u):
                t = (u - x0) / (x1 - x0)   #экранный x → прогресс t
                y = f(t)   #фактический прогресс, заданный rate function
                if y < lo:
                    y = lo   #ограничить границами отображения
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #ось x: прогресс t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #ось y: фактический прогресс f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #название оси x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #название оси y
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   #три отметки оси y: 1.7 сверху, 0 посередине, -1.7 снизу
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #отметка t=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.9)   #сначала размещаются оси

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   #четыре «декорированные» rate functions
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #i-я кривая
            lab = Text(nm, font_size=16, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #нарисовать каждую кривую по очереди
            win.play(FadeIn(lab), run_time=0.7)   #затем добавить её название
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: каждая из четырёх кривых — это одна «декорация».

- фиолетовая — результат работы фабрики `squish_rate_func(smooth, 0.2, 0.8)`: S-кривая, которая раньше занимала весь диапазон, сжата в 0.2-0.8 (горизонтальна на обоих концах);
- красная `wiggle(t, 3)` качается туда-обратно три раза между 0 и 1;
- жёлтая `lingering` проходит 80% и затем остаётся на месте;
- бирюзовая `ease_out_bounce` — это отскок при приземлении среди стандартных easing-функций: она перелетает за 1 и отскакивает назад.

Вместе четыре кривые показывают, что rate function не обязана быть предопределённым именем: её можно собрать на месте с помощью фабрики, и она может даже выходить за пределы 0-1. Компоновка аналогично перецентрирована под более длинные правые имена (`(-4.85..1.85) × (-2.95..0.45)`), имена выровнены по левому краю и отделены зазором от концов кривых, так что ничто не перекрывает кривую и не уходит за экран.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> Примечание:
>
> - `squish_rate_func` — это **фабрика**, её нужно вызывать (`squish_rate_func(smooth, 0.2, 0.8)` возвращает новую функцию); запись `rate_func=squish_rate_func` передаёт саму фабрику и падает только во время выполнения.
> - `ease_out_bounce` не экспортируется на верхнем уровне; пишите полное имя `rate_functions.ease_out_bounce`.

## Стандартные easing-функции `rate_functions.ease_*` (30, из easings.net)

> 10 семейств × 3 вида (`_in` ease-in / `_out` ease-out / `_in_out` оба конца), **все должны иметь префикс `rate_functions.`**; в примере 2 уже есть `ease_out_bounce` (отскок при приземлении), а остальные из этого семейства рисуются точно так же.

| Семейство | Ease-in `ease_in_*` | Ease-out `ease_out_*` | Ease-in-out `ease_in_out_*` | Характер семейства |
| --- | --- | --- | --- | --- |
| `_sine` | синусоидальное ускорение с медленным стартом | синусоидальное замедление с медленным финишем | медленно на обоих концах, быстро в середине | самое мягкое, без перелёта |
| `_quad` | квадратичный старт с ускорением | квадратичное замедление к концу | квадратичное, медленно на обоих концах | базовое ощущение ускорения |
| `_cubic` | кубический старт (сначала почти не движется) | кубический финиш | кубическое, медленно на обоих концах | чем выше степень, тем резче середина |
| `_quart` | старт четвёртой степени | финиш четвёртой степени | четвёртой степени, медленно на обоих концах | как выше, но экстремальнее |
| `_quint` | старт пятой степени | финиш пятой степени | пятой степени, медленно на обоих концах | полином с самым вялым стартом среди 10 семейств |
| `_expo` | экспоненциальный: почти не движется первые 90% | экспоненциальный: мгновенно доходит, затем точно подстраивается | почти неподвижно на обоих концах | самый сильный контраст |
| `_circ` | ease-in по дуге окружности | ease-out по дуге окружности | по дуге окружности, медленно на обоих концах | заметное ощущение прямого угла на границе |
| `_back` | тянет назад, перелетает, затем возвращается | перелетает цель, затем один раз отскакивает | по одному откату на каждом конце | **есть откат/перелёт** |
| `_elastic` | пружинное растяжение-колебание в начале (может быть отрицательным) | пружинный отскок-колебание в конце | колеблется на обоих концах | самое выраженное колебание, может выходить за [0,1] |
| `_bounce` | обратный отскок (как при воспроизведении приземления назад) | мяч, несколько раз отскакивающий при приземлении | отскакивает на обоих концах | ступенчатый отскок |

> Примечание: промежуточные значения `_back`, `_elastic` и `_bounce` выходят за `[0, 1]`; это нормально для анимаций перемещения, но не используйте их для свойств со строгим диапазоном 0-1, таких как `set_opacity`.

## Декораторы и протокол (редко используются, 3)

> Эти 3 имени **не** экспортируются на верхнем уровне `manim` и требуют префикса `rate_functions.`; ни одно из них не встроено в RTM (общий fallback).

| Имя | Вид | Значение |
| --- | --- | --- |
| `unit_interval(func)` | декоратор | гарантирует `t<0 → 0`, `t>1 → 1`, вызывая исходную функцию только внутри интервала; применяется ко всем rate functions «нормального прогресса» |
| `zero(func)` | декоратор | гарантирует, что `t` вне `[0,1]` возвращает 0; используется в `there_and_back`, `wiggle` для «сброса в конце» |
| `RateFunction` | класс Protocol | для аннотаций типов: `def __call__(self, t: float, *args, **kwargs) -> float` |

Не демонстрируются: `unit_interval` / `zero` / `RateFunction` — декораторы оборачивают другие функции, а Protocol существует только для типов, поэтому отдельный клип был бы покадрово идентичен исходной функции (кривые в примере 1 уже представляют собой окончательную форму после применения `unit_interval`).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` и другие S-образные варианты, а также оставшиеся 29 `ease_*`, рисуются точно как в примерах 1/2 (с использованием того же `plot`); различия форм приведены в таблице выше.

`running_start` / `not_quite_there` и другие не перечисленные отдельно проходят через общий fallback; их формы см. в таблице.

---

См. также: [Цвета](01-Цвета-1-объект-ManimColor-и-преобразования-цвета.md) | [Направления и константы](03-Направления-и-математические-константы.md)
