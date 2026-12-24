# Утилиты updater (уровень модуля)

Удобные функции уровня модуля, предоставляемые `manim.animation.updaters`: перерисовка в одну строку, равномерное перемещение/вращение и превращение анимации в updater.

## Параметры

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | вызываемый объект без параметров | — | фабричная функция, возвращающая новый `Mobject` |

> **Возвращает**: `Mobject` с уже прикреплённым updater (то есть первый результат `func()`); достаточно вызвать `self.add(...)`. Стандартный способ заставить `ValueTracker` управлять «фигурой, зависящей от текущего значения» — каждый кадр фабрика запускается заново, а её результат применяется через `become`.

#### Пример: точка на треке

`ValueTracker` движется по треку, а `always_redraw` каждый кадр перерисовывает точку по текущему значению — положение точки следует за числом в реальном времени.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        alpha = ValueTracker(0.0)   #трекер значения
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   #участок трека
        self.add(track)   #добавить в сцену
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   #перерисовывать точку по текущему значению каждый кадр
        self.add(bead)   #добавить в сцену (возвращаемое значение — объект с уже прикреплённым updater)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   #запустить трекер: точка равномерно движется по треку
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: серая линия трека идёт от `x=-3` до `x=+3`; пока `ValueTracker` анимируется от 0 до 6, `always_redraw(lambda: Dot(...))` создаёт совершенно новую точку **каждый кадр** — её положение вычисляется из `alpha.get_value()` и применяется к старой точке через `become`.

В результате красная точка равномерно скользит по треку: число меняется, а фигура всегда вычисляется и рисуется на месте. Это стандартный подход для «фигуры, зависящей от некоторого изменяющегося значения».

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> Примечание: фабричная функция должна возвращать **новый объект** и выполняется каждый кадр — поэтому не кладите в неё тяжёлую работу (например, создание `Text` каждый раз).
>
> Объект из `always_redraw` также можно сразу передать в анимацию `play` (например, `TransformFromCopy`); внутри это просто `add_updater` + `become`.

### always / f_always (функции уровня модуля)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `method` | связанный метод | — | должен быть методом экземпляра `Mobject`, иначе проверка-утверждение не проходит |
| `*args` | любой | — | фиксированные параметры, вычисляемые один раз при прикреплении (только для `always`) |
| `*arg_generators` | вызываемые объекты без параметров | — | генераторы аргументов, вызываемые раз в кадр и затем передаваемые целевому методу (только для `f_always`) |

> **Возвращает**: `Mobject`, которому принадлежит метод. Совпадает по имени со свойством `Mobject.always`, но это **другая вещь**; параметры `always` вычисляются один раз при прикреплении, а параметры `f_always` — каждый кадр; это единственное различие между ними.

#### Пример: по одной следящей метке на каждый объект

`always(tag.next_to, sq, UP, ...)` постоянно удерживает жёлтую метку над квадратом; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` использует генераторы аргументов, чтобы удерживать зелёную метку снизу.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   #синий квадрат
        self.add(sq)   #добавить в сцену
        tag = Text("always", font_size=24, color=YELLOW)   #верхняя метка
        always(tag.next_to, sq, UP, buff=0.3)   #always: параметры вычисляются один раз при прикреплении (ссылка продолжает работать)
        self.add(tag)   #добавить в сцену
        tag2 = Text("f_always", font_size=24, color=GREEN)   #нижняя метка
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   #f_always: генераторы аргументов заново вычисляются каждый кадр
        self.add(tag2)   #добавить в сцену
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #две метки, одна сверху и одна снизу, следуют всё время
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: жёлтая метка над синим квадратом прикрепляется через `always(tag.next_to, sq, UP, buff=0.3)` — параметр `sq` является ссылкой, поэтому его достаточно вычислить один раз при прикреплении (его положение заново читается при каждом запуске).

Зелёная метка снизу использует `f_always`, где ссылка записана как `lambda: sq`, а направление — как `lambda: DOWN`; каждая из них вызывается раз в кадр перед передачей.

За 0,8 с, пока квадрат движется вправо, обе метки следуют сверху и снизу всё это время — в повседневном использовании подходит любой вариант, но когда нужно «каждый кадр новую ссылку / направление», это умеет только `f_always`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> Примечание:
>
> - То, что принимает `always`, должно быть **связанным методом** (`tag.next_to`, а не `Tag.next_to`); при неправильной передаче `assert_is_mobject_method` возбуждает `AssertionError`.
> - Параметры сохраняют значение с момента прикрепления — для изменяющихся значений используйте `f_always`.
> - Это и свойство `Mobject.always` (см. [Updater'ы](08-Updaters-методы-Mobject.md)) — две отдельные реализации с почти одинаковым поведением.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, который перемещается / вращается |
| `direction` | вектор | `RIGHT` | направление перемещения (оно нормализуется, поэтому величина не имеет значения) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | расстояние перемещения в секунду / угол поворота в секунду |
| `**kwargs` | `Any` | — | только для `always_rotate`: передаётся в `Mobject.rotate` (например, `about_point=`) |

> **Возвращает**: этот объект. Каждая функция прикрепляет updater, основанный на времени, — объект равномерно движется/вращается, **сам об этом не зная**, не проходит через `play` и продвигается вместе со временем сцены; остановить его можно через `clear_updaters()`. Пример также демонстрирует `assert_is_mobject_method` (вспомогательную проверку аргумента, которая подтверждает, что передан связанный метод `Mobject`; возвращает `None`).

#### Пример: движение и вращение одновременно

Зелёный треугольник прикрепляет и `always_shift` (движение вправо на 1 в секунду), и `always_rotate` (90° в секунду), двигаясь и вращаясь одновременно в течение 1,2 с, а `clear_updaters()` останавливает оба updater вместе.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   #зелёный треугольник
        self.add(tri)   #добавить в сцену
        assert_is_mobject_method(tri.shift)   #вспомогательная проверка аргумента: убедиться, что это связанный метод Mobject (возвращает None)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   #равномерное смещение вправо: 1.0 единица в секунду
        always_rotate(tri, rate=PI / 2)   #равномерное собственное вращение: 90° в секунду
        win.play(Wait(2.0))   #одновременное движение и вращение
        tri.clear_updaters()   #остановить оба updater вместе
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: сплошной зелёный треугольник прикрепляет `always_shift(direction=RIGHT, rate=1.0)` и `always_rotate(rate=PI / 2)` — два **независимых** основанных на времени updater одновременно управляют им, поэтому за 1,2-секундный `Wait` он сдвигается на 1,2 единицы вправо, поворачиваясь примерно на 108° по часовой стрелке.

Никакого `play`, никаких классов анимаций — всё управляется циклом рендеринга каждый кадр; `clear_updaters()` останавливает оба. `assert_is_mobject_method(tri.shift)` демонстрирует проверку аргументов, которую эти функции используют внутри (возвращает `None`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> Примечание: несколько вызовов `always_*` складываются (каждый добавляет свой updater); `always_rotate` по умолчанию вращает вокруг собственного центра — добавьте `about_point=`, чтобы вращать вокруг другой точки.
>
> Для режима «двигаться некоторое время, потом остановиться» нужно самостоятельно прикреплять/очищать updater или перейти на анимацию `animate`.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | анимация, которую нужно превратить в updater (**она не проходит через `play`**) |
| `cycle` | `bool` | `False` | зацикливать ли навсегда (`cycle_animation` — сокращение для `cycle=True`) |
| `delay` | `float` | `0` | задержка в секундах перед запуском |

> **Возвращает**: `Mobject`, которому принадлежит анимация. Она не проходит через `play` и автоматически продвигается вместе со временем сцены, удаляя свой updater по завершении (при `cycle=True` она продолжается бесконечно, пока вы вручную не вызовете для неё `clear_updaters()`).

#### Пример: один полный оборот против бесконечного вращения

В левом блоке `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)` останавливается сам после одного полного оборота; в правом блоке `cycle_animation(...)` продолжает вращаться, пока его не остановят вручную.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   #слева: завершается после одного полного оборота
        self.add(sq)   #добавить в сцену
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   #превратить анимацию в updater: он продвигается со временем сцены
        win.play(Wait(1.6))   #наблюдать, как он самостоятельно завершает полный оборот
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   #справа: повторяется бесконечно
        self.add(sq2)   #добавить в сцену
        cycle_animation(Rotate(sq2, angle=TAU))   #сокращение для cycle=True: он продолжает вращаться бесконечно
        win.play(Wait(1.6))   #наблюдать, как он продолжает вращаться
        sq2.clear_updaters()   #остановить его
        win.play(Wait(1.6))   #подождать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: каждый из двух квадратов получает свою форму «превращения анимации в updater».

Анимация `Rotate` в левом блоке **не** передаётся в `play`; вместо этого `turn_animation_into_updater(...)` превращает её в updater — она вращается сама вместе со временем сцены и автоматически завершается после одного полного оборота (`TAU`). В правом блоке используется `cycle_animation(...)` (то есть `cycle=True`) для бесконечного повторения, поэтому за те же 0,9 с он успевает повернуться настолько, насколько успевает, а `clear_updaters()` в конце останавливает его вручную.

Подходит для эффектов вроде «продолжать вращаться/мигать в фоне», которые не должны занимать `play`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> Примечание: после того как объект анимации передан, **не запускайте его через `play` самостоятельно** (иначе он будет управляться дважды); анимацию с `cycle=True` нужно останавливать вручную.
>
> `delay=` позволяет разнести запуск нескольких updater анимаций.

---

См. также: [Updater'ы](08-Updaters-методы-Mobject.md) | [Анимации updater](09-Классы-анимаций-с-updater-проигрываются-напрямую-через-Scene.play.md) | [ValueTracker](10-ValueTracker-анимируемые-числа.md)
