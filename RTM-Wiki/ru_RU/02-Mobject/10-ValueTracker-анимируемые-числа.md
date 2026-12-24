# ValueTracker: анимируемые числа

`ValueTracker` — это **невидимый** «контейнер чисел», который кодирует значение в координатах вершин, поэтому его можно анимировать через `.animate` и считывать с помощью updater.

Это центральный узел, подключающий изменяющиеся параметры к анимациям.

## Параметры

### Конструктор ValueTracker

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` | `float` | `0` | начальное значение |
| `**kwargs` | `Any` | — | передаются в `Mobject.__init__` |

> **Возвращает**: новый экземпляр `ValueTracker`.
>
> **Примечания по использованию**: чтобы управлять им с помощью updater, вы **должны вызвать `self.add(tracker)`** (иначе сцена не будет его продвигать); чтобы изменить значение через воспроизведение, используйте `win.play(tracker.animate.set_value(...))`; также можно изменить его мгновенно с помощью `tracker += 1.5` (без анимации). Сам по себе он ничего не отображает — чтобы нарисовать число, используйте `DecimalNumber` + updater или `always_redraw`.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` | `float` | — | целевое значение (только для `set_value`) |
| `d_value` | `float` | — | приращение, может быть отрицательным (только для `increment_value`) |

> **Возвращает**: `get_value` возвращает `float`; два других возвращают сам объект и могут быть объединены в цепочку. Чтение / установка / прибавление к текущему значению.

#### Пример: установка значений, арифметика и ловушка `+=`

Показатель в верхней части экрана отображает значение трекера в реальном времени: анимация 0→5, анимация -2, `+= 2` для мгновенного изменения; затем выводятся результаты различных арифметических операций (все они — **новые объекты**).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # initial value 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # tracker must be added to the scene to be driven
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # animated value change: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # animated increment: -2
        tracker += 2.0   # change the value in place instantly (the += in-place version)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → a new object, the original is unchanged
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #each arithmetic operator → a new ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool is equivalent to bool(get_value())
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: показатель вызывает `get_value()` каждый кадр, чтобы отображать текущее значение, поэтому две анимации (0→5, затем -2) выглядят как прокручивающееся число; затем `tracker += 2.0` изменяет значение **на месте** мгновенно — число перескакивает с 3.0 на 5.0 в пределах одного кадра. Вывод в консоль подтверждает арифметику: `tracker * 3`, `tracker - 1`, `/ // % **` — все возвращают **новый** `ValueTracker` (исходный по-прежнему содержит 5.0), а `bool(tracker)` эквивалентно `bool(get_value())`.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> Примечание: `tracker += 1.5` и `tracker = tracker + 1.5` означают совершенно разные вещи: первое изменяет исходный объект **на месте** (прикреплённый updater по-прежнему ссылается на него), второе подставляет новый объект — старые ссылки продолжают читать старое значение, что является наиболее частой аварией «число не двигается».
>
> Самый распространённый идиом — `tracker += dt` внутри updater, основанного на времени.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | начальное / конечное состояние (обычно временные `ValueTracker`) |
| `alpha` | `float` | — | 0 = начало, 1 = конец |
| `path_func` | callable | `straight_path()` | путь интерполяции |

> **Возвращает**: сам объект. Переопределяет `Mobject.interpolate` и интерполирует только **массив точек** (`ValueTracker` не имеет понятия цвета).

#### Пример: мгновенное получение интерполированного состояния

После анимации до 4, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` мгновенно устанавливает значение в 1.0 (середина между 0 и 2) — показатель перескакивает в пределах одного кадра.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # number tracker
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # add to the scene
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # animate to 4.0 first
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # take the interpolation of 0 and 2 at 0.5 directly (instant)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: показатель сначала прокручивается от 0 до 4.0 вместе с анимацией.

Затем `interpolate` использует два временных `ValueTracker` (0 и 2), чтобы вычислить середину при `alpha=0.5`, и **мгновенно** устанавливает значение этого объекта в 1.0 — число перескакивает с 4.0 на 1.0 в пределах одного кадра.

Именно это `Transform` делает внутренне при преобразовании двух `ValueTracker`; ручной вызов подходит для случая «просто задать промежуточное значение напрямую».

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> Примечание: `interpolate` — это мгновенная функция; для непрерывного перехода передайте `animate` в `Transform`.
>
> Два временных объекта `ValueTracker(0)` / `ValueTracker(2)` отбрасываются после создания; используются только их массивы точек.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | начальное комплексное значение |

> **Возвращает**: новый `ComplexValueTracker`. Он отслеживает **комплексный** параметр, храня значение внутренне как `[real, imaginary, 0]`, поэтому `dot.move_to(ct.points)` может использовать его как геометрическую позицию. Переопределяет `get_value -> complex` и `set_value(value) -> Self`.
>
> Унаследованные арифметические операторы **проверенно неработоспособны** на 0.21 (`tracker * 1j` / `tracker + 1` оба вызывают `TypeError: float argument must be a string or a real number, not 'complex'`), что согласуется с поведением upstream на обоих движках.

#### Пример: комплексное число как координата

Начиная с `ComplexValueTracker(-2 + 1j)`, синяя точка следует за `ct.points` напрямую с помощью updater; `animate.set_value(3 + 2j)` плавно перемещает точку из (-2, 1) в (3, 2).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        ct = ComplexValueTracker(-2 + 1j)   # complex tracker: the value is stored internally as [real, imaginary, 0]
        cdot = Dot(color=BLUE, radius=0.12)   # blue dot
        cdot.add_updater(lambda x: x.move_to(ct.points))   # the dot follows the internal coordinate directly
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # stop following
        print("ct.get_value() =", ct.get_value())   #3+2j
        #cannot be demonstrated: arithmetic like ct * 1j / ct + 1
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: `ComplexValueTracker(-2 + 1j)` хранит своё значение в координатах точек как `[real, imaginary, 0]`, а updater синей точки вызывает `move_to(ct.points)` напрямую — комплексное число буквально является экранной координатой.

`ct.animate.set_value(3 + 2j)` тянет вещественную часть от -2 к 3, а мнимую часть от 1 к 2 за 1.7 секунды, и синяя точка плавно летит вверх и вправо по прямой линии; после завершения изменения значения слежение останавливается и выводится `ct.get_value()` (`3+2j`).

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> Не демонстрируется: арифметика `ComplexValueTracker` `ct * 1j` / `ct + 1` / `ct * 2` — **поведение upstream**: `TypeError: float argument must be a string or a real number, not 'complex'` (комплексный скаляр, хранящийся в вещественных координатах точек, считывается обратно как float).
>
> `set_value` / `get_value` / `.animate` работают нормально, и все остальные параметры на этой странице были отрендерены; если вам нужна комплексная арифметика, возьмите `get_value`, выполните вычисления самостоятельно и верните результат через `set_value`.

---

См. также: [Updaters](08-Updaters-методы-Mobject.md) | [Updater Utilities](08b-Утилиты-updater-уровень-модуля.md)
