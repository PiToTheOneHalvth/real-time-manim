# Функции-утилиты updater и автоматически изменяющиеся объекты: 12.1 + changing.py

Эта страница охватывает две вещи: функции-утилиты updater из 12.1 (функции уровня модуля, а не классы анимации) и объекты, которые автоматически изменяются со временем (`changing.py`).

Первые возвращают **mobject с прикреплённым updater**; вторые — **Mobject, который несёт собственный updater (не Animation)**. Оба используются одинаково: сначала вызвать, затем `self.add(...)`; `play` не нужен.

Всё отрендерено и проверено (`override_animation` подключён, но видимой разницы в параметрах нет; см. конец страницы). Классы анимации см. в [01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы](01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md).

## Параметры

### 12.1 Функции-утилиты updater (функции уровня модуля, а не классы анимации)

**Назначение**: удобные способы прикрепить updater к объекту. **Возвращает**: mobject, получивший updater (просто добавьте его через `self.add(...)`).

| Функция (источник `mobject_update_utils.py`) | Сигнатура | Назначение |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | **пересоздаёт** объект каждый кадр с помощью `func()` (`mob.become(func())`); классический приём — в паре с `ValueTracker` рисовать «касательную / вспомогательную окружность, которая меняется с параметром» |
| `always` | `always(method, *args, **kwargs) -> Mobject` | вызывает `method(*args, **kwargs)` каждый кадр (`method` должен быть связанным методом mobject), например `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | то же, что `always`, но аргументы — **функции-генераторы**, пересчитываемые каждый кадр, например `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | сдвигает на `rate` единиц вдоль `direction` в секунду с постоянной скоростью |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | вращает на `rate` радиан в секунду (`**kwargs` передаются в `rotate`, например `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | превращает любую анимацию **в updater на этом mobject**: без `play`; он продвигается автоматически со временем сцены; `delay` — задержка в секундах |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, бесконечный цикл |
| `override_animation` | `override_animation(animation_class) -> decorator` | декорирует метод подкласса `Mobject`, чтобы заданный класс анимации был **переопределён** на этом mobject (источник `animation/animation.py`). Теперь подключено: `Animation.__new__` в RTM обращается к реестру переопределений, `animation_override_for` поддерживает резервный поиск по тому же имени между пространствами имён, `use_override=False` сохраняет исходный класс, и это работает в обе стороны; видимой разницы в параметрах нет, поэтому он не демонстрируется |

Быстрый старт:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # без play; записывается автоматически со временем
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**Записывает путь, прочерчиваемый функцией точки, и рисует его как линию**: каждый кадр он вызывает `traced_point_func()` (функцию без аргументов, обычно `dot.get_center`) и добавляет новую точку к себе. Когда задан `dissipating_time`, след **рассеивается сегмент за сегментом** через указанное число секунд, создавая эффект шлейфа. **Наследует** `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | функция без аргументов, возвращающая отслеживаемую точку (например, `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | ширина линии следа |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | цвет следа |
| `dissipating_time` | `float \| None` | `None` | длительность рассеивания; `None` = след сохраняется навсегда |
| `**kwargs` | … | — | другие параметры `VMobject` (`stroke_opacity=[0,1]` даёт полупрозрачный след, `fill_opacity`, …) |

> **Возвращает**: экземпляр `TracedPath` (это `VMobject`; просто добавьте его через `self.add(...)`).

Быстрый старт:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

Оборачивает объект в **границу, которая постоянно меняет цвет и рисуется туда-обратно**, автоматически циклически меняясь; хорошо подходит, чтобы текст непрерывно привлекал внимание. Граница состоит из двух копий контура: одна «рисуется», другая «затухает». **Наследует** `AnimatedBoundary(VGroup)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | объект, вокруг которого рисуется граница |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | последовательность цветов, используемая циклически |
| `max_stroke_width` | `float` | `3` | максимальная толщина обводки |
| `cycle_rate` | `float` | `0.5` | множитель скорости цикла |
| `back_and_forth` | `bool` | `True` | `True` — рисование туда-обратно, `False` — цикл в одном направлении |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | rate function для рисования / затухания |
| `**kwargs` | … | — | параметры `VGroup` |

> **Возвращает**: экземпляр `AnimatedBoundary` (это `VGroup`; просто добавьте его через `self.add(...)`).

Быстрый старт:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### Пример: утилиты 12.1 / TracedPath / AnimatedBoundary по пунктам

Готовый клип для этой страницы демонстрирует по одному сегменту в порядке always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary, причём каждый параметр подписан на экране.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   # заголовок использует только ASCII: резервный шрифт двух движков стабильнее
        win.play(Write(title), run_time=1.5)

        # —— Шаг 1: always_redraw(func) —— пересоздавать объект из func() каждый кадр ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # параметр func: пересоздаётся каждый кадр ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Шаг 2: always / f_always —— вызывать связанный метод каждый кадр / пересчитывать аргументы каждый кадр ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # параметр method(*args): фиксированные аргументы, вызывается каждый кадр ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # параметр method(*функции-генераторы): пересчитываются каждый кадр ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Шаг 3: always_shift / always_rotate —— без play, изменяется автоматически со временем ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # параметр direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # параметр rate=PI ✓ (по умолчанию 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Шаг 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # параметр animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # параметр cycle=False / delay=0.3 ✓
        cycle_animation(                                    # параметр animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # сама анимация не проигрывается; updater продвигается со временем
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Шаг 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— записать путь точки и нарисовать его как линию ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # параметр traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # параметр stroke_width=5 ✓ (по умолчанию 2)
            stroke_color=YELLOW,                            # параметр stroke_color=YELLOW ✓ (по умолчанию WHITE)
            dissipating_time=0.6,                           # параметр dissipating_time=0.6 ✓ (след рассеивается)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Шаг 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # параметр vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # параметр colors ✓ (по умолчанию [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # параметр max_stroke_width=4 ✓ (по умолчанию 3)
            cycle_rate=3,                                   # параметр cycle_rate=3 ✓ (по умолчанию 0.5)
            back_and_forth=True,                            # параметр back_and_forth=True ✓ (рисует туда-обратно)
            draw_rate_func=smooth,                          # параметр draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # параметр fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: шесть сегментов «движется без play».

- Сегмент 1: `always_redraw` пересоздаёт синюю точку каждый кадр по углу из `ValueTracker`; прогоните `alpha` от 0 до π, и увидите, как точка бежит по дуге.
- Сегмент 2: `always` заставляет оранжевый квадрат каждый кадр выполнять `next_to(красная точка, DOWN)`; `f_always` заставляет подпись прилипать к красной точке с помощью **пересчитываемого** `dot2.get_center`. Красная точка сдвигается на 5 единиц вправо.
- Сегмент 3: `always_shift` + `always_rotate` заставляют треугольник одновременно подниматься и вращаться; вы только `Wait(1.5)`, а время идёт само.
- Сегмент 4: `turn_animation_into_updater(Write(...))` автоматически пишет «Welcome» после задержки 0.3 с, а `cycle_animation(ApplyWave(...))` бесконечно зацикливает волну; во время `Wait(2.0)` двигаются только updater'ы.
- Сегмент 5: `TracedPath` рисует траекторию начальной точки вращающейся окружности как жёлтый след (`dissipating_time=0.6`; он рассеивается по мере рисования).
- Сегмент 6: `AnimatedBoundary` оборачивает «So shiny!» в границу, которая ходит туда-обратно и циклически меняет красный/зелёный/синий.

Каждый сегмент заканчивается `clear_updaters()` перед очисткой сцены, чтобы updater не пережил переход к следующему сегменту.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> Примечание:
>
> - Эти «автоматически изменяющиеся» объекты двигаются только потому, что **время сцены продвигается**. В RTM нужно `win.play(Wait(...))` (или другой play), чтобы время шло; просто `self.add` и ожидание ничего не дают.
> - `turn_animation_into_updater` / `cycle_animation` теперь соединены с собственными классами анимации RTM (`t = origin + alpha*run_time` — нормализованное управление, удаляется в конце; анимации manim по-прежнему проходят через свои исходные функции), и можно подавать оба источника; примеры на этой странице остаются с нативными классами manim (демо не перерендеривалось).
> - `method` в `always`/`f_always` должен быть **связанным методом** mobject.
> - Не забывайте `clear_updaters()` перед переключением сегментов, иначе объект продолжит тянуться старым updater.

См. также: [Анимации updater](01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md) · [Updater (методы Mobject)](../../02-Mobject/08-Updaters-методы-Mobject.md) · [Функции-утилиты updater (Mobject)](../../02-Mobject/08b-Утилиты-updater-уровень-модуля.md)
