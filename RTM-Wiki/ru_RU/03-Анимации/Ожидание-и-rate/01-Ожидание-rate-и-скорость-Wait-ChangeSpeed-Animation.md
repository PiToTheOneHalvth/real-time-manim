# Ожидание, rate и скорость: Wait / ChangeSpeed / Animation

Классы, отнесённые к «ожиданию и rate»:

- `Wait`: чистое ожидание.
- `ChangeSpeed`: назначает множитель скорости любой анимации по процентному соотношению времени.
- `Animation`: базовый класс, создаваемый напрямую как заглушка.

Все три проверены на рендеринг (`Wait` использует собственную реализацию RTM; `ChangeSpeed` подключается через `window/patches.py` с помощью `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` (не в `compat.py`); `Animation` — базовый класс manim, рендерящийся через таймлайн). Также включено сравнение 8 `rate_func` в одной сцене.

## Параметры

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

Наследует `Wait(Animation)`. Это анимация «ничего не делать»: чистое ожидание длительностью `run_time` секунд.

`stop_condition` — функция без аргументов, вычисляемая каждый кадр; возврат истинного значения завершает ожидание досрочно; `frozen_frame` управляет тем, рендерится ли оно как неподвижный кадр (`None` позволяет сцене решить автоматически, а `False` всё равно запускает updater'ы). Создавать `Wait` явно нужно только тогда, когда вы хотите **поместить его на таймлайн `Succession`/`AnimationGroup`**.

Связанный API: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | секунды ожидания |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | условие завершения, проверяемое каждый кадр; завершает досрочно, когда истинно; **задание его вместе с `frozen_frame=True` вызывает `ValueError`** (та же ошибка, что и в manim). Собственный `Wait` RTM тоже поддерживает это, см. [Play и Wait (глава «Сцены»)](../../01-Сцены-и-Камеры/Сцены/03-Проигрывание-и-ожидание-семейство-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | замораживать ли кадр; `None` решает автоматически (замораживает, когда в сцене вообще нет updater, иначе выполняет шаги); при `True` updater'ы никогда не запускаются, и изображение заморожено |
| `rate_func` | `Callable` | `linear` | функция прогресса во время ожидания (обычно менять не нужно — во время ожидания на экране нечего интерполировать) |
| `**kwargs` | `Any` | — | общие параметры `Animation` |

> **Возвращает**: `Animation` (передайте в `play` или поместите на таймлайн `Succession`/`AnimationGroup`).

#### Пример: чистое ожидание `run_time` длительностью 1.7 секунды

Синий квадрат с `Wait(1.7)` просто останавливается на 1.7 секунды, появляясь и исчезая со сцены с `FadeIn`/`FadeOut` вокруг этого.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # синий квадрат во время ожидания
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # подсказка об ожидании
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # метка и квадрат появляются
        win.play(Wait(1.7))   # параметр "run_time": ждать 1.7 секунду, ничего не делая
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # вся группа исчезает для завершения
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: после появления метки `win.play(Wait(1.7))` останавливается на 1.7 секунды — `run_time` задаёт количество секунд остановки, изображение замирает и ничего не происходит, затем вся группа исчезает для завершения.

0.9-секундное появление и исчезновение вокруг ожидания дают результату «устояться» до и после.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

Наследует `ChangeSpeed(Animation)`, из `animation/speedmodifier.py`; на стороне RTM он подключается через **`window/patches.py`** (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` связывает собственные суб-анимации RTM с `ChangeSpeed` manim — **не в `compat.py`**).

**Добавление изменений скорости к другой анимации**: укажите разные множители скорости в узлах, заданных как проценты от `run_time` (`1` = обычная скорость, `0.1` = замедление, `0` = остановка), с плавными переходами между узлами. Внутри он переписывает `rate_func` суб-анимаций и пересчитывает общую длительность на новом таймлайне.

Одновременно может воспроизводиться только один `ChangeSpeed` с `affects_speed_updaters=True`, иначе `AssertionError`.

Статический метод `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: только updater'ы, добавленные с его помощью, реагируют на изменение скорости (если сигнатура функции принимает `dt`, передаётся `dt` с учётом изменения скорости).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | анимация, к которой применяется изменение скорости (`AnimationGroup` обрабатывается по суб-анимациям и пересобирается как есть) |
| `speedinfo` | `dict[float, float]` | — | `{time percentage: speed multiplier}`. **принимает**, например, `{0.3:1, 0.6:0.1, 1:1}`; отсутствующий `0` заполняется `1`, отсутствующая `1` — последним множителем |
| `rate_func` | `Callable \| None` | `None` | переопределяет rate function обёрнутой анимации (`None` использует её собственную) |
| `affects_speed_updaters` | `bool` | `True` | следуют ли updater'ы, добавленные через `ChangeSpeed.add_updater`, изменению скорости |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time` вычисляется внутри на новом таймлайне) |

> **Возвращает**: `Animation` (передайте в `play`).

#### Пример: speedinfo по процентам, две сталкивающиеся точки

Две сталкивающиеся точки каждая выполняют 1-секундное перемещение (`AnimationGroup` запускает их вместе), обёрнутое в `ChangeSpeed`, чтобы задать темп по проценту прогресса: обычная скорость первые 30%, замедление 0.25× в середине, ускорение 2× в конце.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка сигнатуры
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # метка и две сталкивающиеся точки появляются
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # параметр "speedinfo": обычная скорость первые 30%, 0.25x в середине, 2x в конце
            rate_func=linear,                      # параметр "rate_func"
            affects_speed_updaters=True))          # параметр "affects_speed_updaters"
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: красная и синяя точки перемещаются навстречу друг другу, а `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` задаёт темп по проценту прогресса — обычная скорость первые 30%, снижение до замедления 0.25× с 30% до 50% (заметная пауза), затем ускорение 2× после 50% до конца.

`rate_func=linear` сохраняет постоянную скорость внутри каждого сегмента без сглаживания.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### Пример: updater, прикреплённый через add_updater, следует за изменением скорости

Смещение жёлтой точки не проигрывается как анимация, а накапливается updater'ом, прикреплённым через `ChangeSpeed.add_updater`, в соответствии с `dt`; обёрнутое в `ChangeSpeed(Wait(2.5), ...)`, **даже updater следует за изменением скорости** — на среднем участке с 0.15× жёлтая точка почти останавливается.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка сигнатуры
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # метка и дорожка появляются
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # параметр "ChangeSpeed.add_updater": прикрепить updater, учитывающий скорость
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # параметр "speedinfo": замедление 0.15x в середине
                             affects_speed_updaters=True))
        m.clear_updaters()   # отсоединить updater
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: смещение жёлтой точки накапливается updater'ом, прикреплённым через `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))`, в соответствии с `dt`, обёрнутым в `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` — скольжение с обычной скоростью первые 30%, почти остановка на 0.15× в середине, затем возврат к обычной скорости до завершения.

После проигрывания `clear_updaters` отсоединяет его.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> Примечание:
>
> - Ключи `ChangeSpeed.speedinfo` — это **проценты прогресса** (0~1), а не секунды.
> - Одновременно может воспроизводиться только один `affects_speed_updaters=True`; при наложении нескольких возникает `AssertionError`.
> - Чтобы ваш собственный updater реагировал на изменение скорости, его нужно прикрепить через `ChangeSpeed.add_updater`; на `dt` обычного `add_updater` изменение скорости не влияет.

### `Animation` (базовый класс, используемый напрямую)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

Базовый класс всех анимаций, из `animation/animation.py`. При прямом создании он «**занимает `run_time` секунд, ничего не меняя**» (он интерполирует mobject обратно в себя каждый кадр), обычно используется как заглушка в `Succession`/`LaggedStartMap`.

Это также отправная точка для пользовательских анимаций: создайте подкласс и переопределите `interpolate_mobject()`, чтобы написать собственную анимацию.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, над которым выполняется действие |
| `lag_ratio` | `float` | `0.0` | доля запаздывания при объединении с другими анимациями |
| `run_time` | `float` | `1.0` | длительность (секунды) |
| `rate_func` | `Callable` | `smooth` | функция прогресса |
| `reverse_rate_function` | `bool` | `False` | обращать ли функцию прогресса |
| `name` | `str \| None` | `None` | имя анимации |
| `remover` | `bool` | `False` | удалять ли из сцены по завершении |
| `suspend_mobject_updating` | `bool` | `True` | приостанавливать ли собственный updater mobject во время воспроизведения |
| `introducer` | `bool` | `False` | добавлять ли в сцену перед воспроизведением |
| `use_override` | `bool` | `True` | использовать ли переопределение через `override_animation` |

> **Возвращает**: `Animation`. Голая `Animation` не меняет изображение; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` не дают видимого эффекта (см. «Не демонстрируется»).

#### Пример: заглушка базового класса на 2.0 секунды

Голая `Animation` занимает 2.0 секунды, ничего не меняя — зелёный квадрат вообще не двигается, именно так она и используется как заглушка на таймлайне.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # зелёный квадрат, остающийся на месте как заглушка
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # метка и квадрат появляются
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # параметр "mobject" / "run_time" / "rate_func": занимает 2.0 секунды
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `Animation(sq, run_time=2.0, rate_func=linear)` интерполирует зелёный квадрат обратно в себя каждый кадр — на экране ничего не происходит, а таймлайн действительно проходит 2.0 секунды.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## Rate-функции: краткий обзор

`rate_func` — общий параметр всех анимаций (синтаксис и значения по умолчанию см. в [Общих параметрах](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md)).

Одна и та же анимация перемещения сравнивается сразу с 8 наиболее часто используемыми rate-функциями: сначала запускается семейство из 4 сглаживающих/импульсных функций, затем те же точки сбрасываются и запускается семейство из 4 функций с возвратом/перелётом.

#### Пример: одна и та же анимация перемещения × 8 rate-функций

Четыре цветные точки выполняют **одну и ту же** анимацию перемещения `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)`, меняя только `rate_func`: первая партия — `linear` / `smooth` / `rush_into` / `rush_from`, а после сброса вторая партия — `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # метка появляется снизу
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # четыре дорожки занимают свои места
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # параметр "rate_func" x4: запускаются вместе, чтобы разнести позиции
        win.play(Wait(0.9))   # пауза, чтобы увидеть результат
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # заменить метку
        for d in dots1:   # вернуть их в начало без анимации: изменить атрибуты напрямую
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры второй партии
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # метка второй партии появляется
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # параметр "rate_func" x4: возврат / затухание / сжатие / колебание
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: четыре цветные точки на четырёх дорожках выполняют **одну и ту же** анимацию перемещения, меняя только `rate_func` и стартуя одновременно, поэтому позиции сразу расходятся:

- `linear` — постоянная скорость в середине;
- `smooth` — медленно на обоих концах;
- `rush_into` — медленно входит, быстро выходит;
- `rush_from` — быстро входит, медленно выходит.

Затем те же точки возвращаются в начало без анимации, и запускается вторая партия:

- `there_and_back` — возвращается в начало;
- `exponential_decay` — одним скачком доходит до конца;
- `squish_rate_func(linear, .35, .65)` — быстро в середине, медленно на обоих концах;
- `wiggle` — колеблется туда-сюда с перелётом.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> Примечание:
>
> - `squish_rate_func(linear, 0.35, 0.65)` — это идиома «вызов возвращает функцию»: сначала вызовите её, чтобы получить обёрнутую функцию, затем передайте её.
> - `rate_func` предназначен для **анимаций со смещением**; использование его на `Wait` не даёт видимого эффекта.

---

См. также: [параметры play и wait](../Общее/02-Параметры-Scene.play-wait-pause-wait_until.md) · [Succession](../Композиция/02-Succession-последовательное-воспроизведение.md) · [Анимации с updater](../Анимации-с-помощью-updater/01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md)
