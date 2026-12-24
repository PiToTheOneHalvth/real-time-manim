# Классы анимаций с updater (проигрываются напрямую через `Scene.play`)

Три анимации с updater, которые можно передать в `Scene.play`: анимации в стиле колбэков с началом и концом.

## Параметры

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | управляемый объект (он появляется в сцене во время анимации) |
| `update_function` | `Callable[[Mobject], Any]` | — | функция `f(mob)`, которая получает `mobject` на каждом кадре |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли **существующий** updater объекта во время анимации |
| `**kwargs` | `Any` | — | передаются в `Animation` (`run_time=`, `rate_func=`, …) |

> **Возвращает**: `Animation`. Он многократно вызывает `update_function(mobject)` на **всём протяжении** `play`. Отличие от `add_updater`: это **конечная анимация** (она останавливается, когда заканчивается `run_time`), тогда как updater остаётся установленным навсегда.

#### Пример: показание, следующее за точкой

Жёлтая точка пересекает экран. Во втором play точка движется обратно, а `UpdateFromFunc(lab, follow)` удерживает метку **прямо над точкой**, показывая её x-координату в реальном времени — колбэк останавливается, как только анимация заканчивается.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # жёлтая точка
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # метка-показание
        lab.to_edge(UP, buff=0.5)   # сначала поместить её наверх
        self.add(dot, lab)   # добавить в сцену

        def follow(m):   # вызывается каждый кадр во время анимации: прикрепить метку над точкой и показать x-координату точки
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # закрыть окно RTM
```

Что делает этот код: жёлтая точка сначала пересекает экран сама по себе (метка всё ещё прикреплена к верху и не движется).

Второй `play` запускает две анимации одновременно — точка движется обратно, а `UpdateFromFunc(lab, follow)` вызывает `follow` каждый кадр на **все 1.2 секунды**, перемещая метку над точкой и записывая её x-координату (число прокручивается в реальном времени).

Как только `run_time` истекает, колбэк останавливается автоматически, и метка остаётся там, где её оставил последний кадр.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> Примечание: выберите один из двух вариантов вместе с `add_updater` — для «следовать всегда» используйте updater, для «следовать только во время одной анимации» используйте `UpdateFromFunc`.
>
> Управляемый объект добавляется в сцену автоматически (не нужно вызывать `add` заранее); `suspend_mobject_updating=True` подавляет его собственный updater во время колбэка, чтобы они не конфликтовали.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | управляемый объект |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | сигнатура `func(mobject, alpha)`, где `alpha` — прогресс от 0→1 после `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли существующий updater объекта во время анимации |
| `**kwargs` | `Any` | — | передаются в `Animation` |

> **Возвращает**: `Animation`. Подкласс `UpdateFromFunc` для пользовательских анимаций, которые **интерполируют строго по прогрессу** — колбэк получает дополнительный `alpha`, поэтому может выполнять **детерминированные** преобразования, такие как градиенты цвета и отображение позиций.

#### Пример: интерполяция по прогрессу

Синий квадрат перемещается из центра вправо за 1 секунду, а его цвет интерполируется от синего к красному по `alpha` — сам прогресс приходит из аргумента `alpha` и является определённым значением на каждом кадре.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # синий квадрат
        self.add(sq)   # добавить в сцену
        start = sq.get_center().copy()   # запомнить начальную точку

        def morph(m, alpha):   # интерполировать по прогрессу: цвет синий→красный, движение вправо
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha идёт 0→1 после rate_func
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `alpha`, который получает `morph(m, alpha)` квадрата, — это **прогресс после `rate_func`** (по умолчанию ease-in-out, 0→1) — цвет интерполируется линейно через `interpolate_color(BLUE, RED, alpha)`, а позиция отображается линейно через `start + alpha * RIGHT * 3.0`.

Во время 1-секундной анимации оба параметра строго синхронны: на половине пути цвет ровно наполовину сдвинут к фиолетовому. Это самый короткий путь к «управлению несколькими атрибутами из одного колбэка».

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> Примечание:
>
> - `alpha` уже прошёл через `rate_func` — передайте `rate_func=linear` для постоянной скорости.
> - То, что делает колбэк, **должно быть чистой функцией от alpha** (один и тот же alpha даёт одно и то же состояние), иначе воспроизведение будет скакать между повторяющимися кадрами.
> - Инкрементальные преобразования (например, поворот на 5° за кадр) должны использовать `UpdateFromFunc` + `dt` или updater.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, чья относительная позиция сохраняется |
| `tracked_mobject` | `Mobject` | — | отслеживаемый опорный объект |
| `**kwargs` | `Any` | — | передаются в `Animation` |

> **Возвращает**: `Animation`. Сохраняет позицию `mobject` относительно `tracked_mobject` во время анимации (начальное смещение записывается и соблюдается на каждом кадре).

#### Пример: спутник и его опора

Маленький фиолетовый круг сначала расположен над зелёным квадратом; запуск `MaintainPositionRelativeTo(sat, ref)` вместе со сдвигом квадрата вправо сохраняет смещение, поэтому круг движется следом, как спутник.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # опорный квадрат
        sat = Circle(color=PURPLE, radius=0.35)   # спутник
        sat.next_to(ref, UP, buff=0.25)   # сначала прикрепить его над опорой: это и есть сохраняемая относительная позиция
        self.add(ref, sat)   # добавить в сцену
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # относительная позиция сохраняется: они движутся вместе
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: фиолетовый круг сначала с помощью `next_to` располагается прямо над зелёным квадратом — это начальное смещение и есть запоминаемая «относительная позиция».

В том же `play` квадрат смещается на 7 единиц вправо, а `MaintainPositionRelativeTo(sat, ref)` синхронизирует фиолетовый круг с этим смещением на каждом кадре, поэтому он выглядит как спутник, летящий вместе с квадратом. Когда `run_time` заканчивается, привязка снимается, и круг остаётся там, где он находится.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> Примечание: относительная позиция записывается **при запуске анимации** — задайте позиции до воспроизведения.
>
> После окончания анимации привязка снимается автоматически (это не постоянное следование); для постоянного следования используйте `add_updater(lambda m: m.move_to(ref.get_center() + offset))` или `always`.

---

См. также: [Updaters](08-Updaters-методы-Mobject.md) | [Updater Utilities](08b-Утилиты-updater-уровень-модуля.md) | [ValueTracker](10-ValueTracker-анимируемые-числа.md)
