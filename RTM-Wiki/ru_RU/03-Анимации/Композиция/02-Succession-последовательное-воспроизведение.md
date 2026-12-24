# Succession: последовательное воспроизведение

Вторая половина главы «8. Composing animations» справочника: последовательная композиция, в которой одна анимация завершается до начала следующей, и одновременно выполняется только одна дочерняя анимация. Используется собственная реализация RTM, проверено, что рендеринг работает; `Wait` можно использовать напрямую как дочернюю анимацию, чтобы оставить пустой промежуток.

## Параметры

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

Наследует `Succession(AnimationGroup)`, исходный файл `animation/composition.py`. **Одна завершается до начала следующей** (`lag_ratio` по умолчанию фиксирован на `1`, т.е. 100% последовательности), используется для задания повествовательного порядка: ожидание → добавление → ожидание → трансформация… сбор нескольких действий в один `play`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | дочерние анимации (списки/генераторы автоматически разворачиваются; каждая проходит через `prepare_animation`). **Что можно передать**: любую анимацию, конструктор `.animate` и `Wait` |
| `lag_ratio` | `float` | `1` | фиксированное значение по умолчанию — 100% последовательности; задайте меньше 1, чтобы соседние анимации перекрывались. Собственный `Succession` RTM теперь наследует `AnimationGroup` RTM, поэтому этот параметр действует |
| `**kwargs` | `Any` | — | то же, что у `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` и общие параметры `Animation`; `run_time` теперь принимается: если он не `None`, он пропорционально растягивает всю последовательную ось (`None` = сумма `run_time` дочерних анимаций) |

> **Возвращает**: `Animation` (передаётся в `play`).

> `Wait` (уже поддерживается) можно сразу поместить в таймлайн `Succession` как дочернюю анимацию, чтобы оставить пустой промежуток между двумя действиями; базовый класс `Animation` также можно инстанцировать напрямую в качестве заполнителя (см. [Wait, rate and speed](../Ожидание-и-rate/01-Ожидание-rate-и-скорость-Wait-ChangeSpeed-Animation.md)).
>
> Измеренные выводы по `AnimationGroup` и `LaggedStart`/`LaggedStartMap` см. в [01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap](01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap.md).

#### Пример: move → move → пауза → перекраска, четыре сегмента, запланированные в одном play

Три квадрата выстраиваются в ряд, и один `play` планирует все четыре сегмента «move → move → `Wait` пауза → перекраска» в последовательный таймлайн.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=1.0)   #write out the title

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #signature labels
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   #blue square
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   #green square
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   #grey square
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   #labels and squares fade in
        win.play(Succession(                                      #param "*animations" (4 child animations)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            #param "*animations" (Wait used directly as an empty segment)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   #hold to see the result
        win.close()   #close the RTM window
```

Что делает этот код: синий квадрат перемещается на позицию зелёного квадрата (1 секунда), затем зелёный квадрат перемещается на позицию серого квадрата (1 секунда), затем `Wait(0.6)` оставляет пустой промежуток на 0.6 секунды, и наконец серый квадрат становится красным за 0.8 секунды.

Четыре сегмента собираются в один `play`; в каждый момент движется только один небольшой сегмент, поэтому порядок абсолютно надёжен (в противоположность параллельному/перекрывающемуся поведению `AnimationGroup`). Если `run_time` уровня группы не передан, общая длительность равна сумме `run_time` дочерних анимаций.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> Примечание: если `Succession` не получает `run_time` уровня группы, общая длительность = **сумме** `run_time` дочерних анимаций; передача `run_time` пропорционально растягивает всю последовательную ось. `Wait` можно просто передать как дочернюю анимацию. Если нужно, чтобы дочерние анимации **перекрывались**, задайте `lag_ratio` меньше 1 или переключитесь на `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`.

#### Пример: rate_func=smooth, применённый ко всей последовательной оси

Два круга поднимаются один за другим; `rate_func=smooth` уровня группы применяется ко всей последовательной оси.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=1.0)   #write out the title

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #signature labels
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   #red circle
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   #blue circle
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   #labels and circles fade in
        win.play(Succession(                                      #param "rate_func" (applied to the whole serial timeline)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   #hold to see the result
        win.close()   #close the RTM window
```

Что делает этот код: два круга поднимаются один за другим, и `smooth` действует как **групповой** `rate_func` на всей последовательной оси — начало и конец всего процесса плавно ускоряются и замедляются, а стык в середине тоже плавный, вместо того чтобы каждая дочерняя анимация отдельно делала по одному сглаживанию.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> Примечание: групповой `rate_func` действует на **всю последовательную ось** (сглаживание в начале/конце, гладкость на стыках); чтобы настроить ритм одной дочерней анимации, запишите `rate_func` в конструктор самой этой дочерней анимации.

### Отличие от коэффициентов задержки

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| Ритм по умолчанию | `lag_ratio=1`, полностью последовательный | `lag_ratio=0`, полностью параллельный | `lag_ratio=0.05`, небольшое смещение |
| В любой момент | только одна дочерняя анимация | все / перекрывающиеся по коэффициенту | в основном перекрывающиеся |
| Типичное использование | повествовательный порядок, пошаговое объяснение | параллельные действия, общая композиция | последовательное появление один за другим |

Не продемонстрировано: `lag_ratio` — поддерживается, здесь не демонстрируется; `run_time` — поддерживается (если он не `None`, пропорционально растягивает всю последовательную ось), здесь не демонстрируется (в примерах он не передаётся, поэтому по умолчанию используется сумма `run_time` дочерних анимаций).

---

См. также: [AnimationGroup and lag ratios](01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap.md) · [Wait, rate and speed](../Ожидание-и-rate/01-Ожидание-rate-и-скорость-Wait-ChangeSpeed-Animation.md) · [Updater animations](../Анимации-с-помощью-updater/01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md)
