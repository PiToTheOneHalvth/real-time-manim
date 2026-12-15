# Анимации updater и инструменты updater: UpdateFromFunc и родственные классы

Все три класса анимации управляют состоянием объекта во время воспроизведения с помощью покадрового колбэка.

Они происходят из собственного файла manim `animation/updaters/update.py` — их нет в списке экспорта `vulkan_bind` RTM, но хуки рендеринга RTM, как обычно, берут управление на себя. Отрисовано и проверено; два движка совпадают покадрово.

О 12.1 вспомогательных функциях updater и объектах, которые изменяются автоматически, см. [01b-Функции-утилиты-updater-и-автоматически-изменяющиеся-объекты-12.1-changing.py](01b-Функции-утилиты-updater-и-автоматически-изменяющиеся-объекты-12.1-changing.py.md).

## Параметры

### `UpdateFromFunc` 

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Во время воспроизведения он **вызывает `update_function(mobject)` каждый кадр**, чтобы управлять состоянием объекта; подходит для случая «состояние одного объекта зависит от другого движущегося объекта» (например, линия, которая всегда соединяет две движущиеся точки).

Его `rate_func` не передаётся в функцию; то, что она делает, определяется самой функцией. **Наследует** `UpdateFromFunc(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, которым управляют |
| `update_function` | `Callable[[Mobject], Any]` | — | вызывается каждый кадр; аргумент — этот mobject |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли его собственный updater (**оставьте `False`**, чтобы он мог сосуществовать с этой анимацией) |
| `**kwargs` | … | — | общие параметры `Animation` (`run_time` нужно задавать явно, иначе вызовы прекратятся через 1 секунду) |

> **Возвращает**: экземпляр `UpdateFromFunc`.

Быстрый старт:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc` 

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

То же, что выше, но callback получает дополнительный **аргумент прогресса**: `update_function(mobject, rate_func(alpha))`. `alpha` монотонно возрастает от 0 до 1; подходит для «интерполяции к некоторому состоянию по прогрессу». **Наследует** `UpdateFromAlphaFunc(UpdateFromFunc)` — **у него нет собственного `__init__`**; он переопределяет только способ интерполяции.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, которым управляют |
| `update_function` | `Callable[[Mobject, float], Any]` | — | второй аргумент — прогресс после `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли встроенный updater |
| `**kwargs` | … | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `UpdateFromAlphaFunc`.

Быстрый старт:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo` 

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

Во время воспроизведения он сохраняет **относительное смещение на старте** между `mobject` и `tracked_mobject` неизменным: когда последний движется, первый следует за ним. Docstring отсутствует; собрано из исходного кода. **Наследует** `MaintainPositionRelativeTo(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ведомый объект |
| `tracked_mobject` | `Mobject` | — | объект, за которым следят |
| `**kwargs` | … | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `MaintainPositionRelativeTo`.

Быстрый старт:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### Пример: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo по пунктам

Готовый клип для этой страницы демонстрирует по одному сегменту в порядке UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo, с подписью каждого параметра на экране.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # title использует только ASCII: резервный шрифт двух движков стабильнее
        win.play(Write(title), run_time=1.5)

        # —— Шаг 1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # параметры mobject=dot + управляет label каждый кадр
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # параметр mobject ✓
                lambda l: l.next_to(dot, UP),        # параметр update_function ✓ (вызывается каждый кадр)
                suspend_mobject_updating=False,      # параметр suspend_mobject_updating=False ✓
                run_time=3.7,                        # параметр **kwargs: run_time=2.4 ✓ (нужно задавать явно)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— Шаг 2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # параметр mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # параметр update_function ✓ (получает дополнительный аргумент прогресса)
                suspend_mobject_updating=False,       # параметр suspend_mobject_updating=False ✓
                run_time=3.2,                         # параметр **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— Шаг 3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # параметры mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # параметр mobject (ведомый объект) ✓
                a,                                   # параметр tracked_mobject (отслеживаемый объект) ✓
                run_time=3.4,                        # параметр **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: все три сегмента — «покадровые callback».

- Сегмент 1: красная точка проходит 7 единиц слева направо, а `UpdateFromFunc` заставляет метку «hi» заново выполнять `next_to(dot, UP)` каждый кадр, так что она приклеивается к точке — callback получает только объект; что он делает, определяется им самим.
- Сегмент 2: зелёный квадрат использует `UpdateFromAlphaFunc`, чтобы сделать заливку красной по прогрессу `a` (`opacity=a` плавно переходит от прозрачности к непрозрачности).
- Сегмент 3: зелёная точка движется, а фиолетовая следует за ней с `MaintainPositionRelativeTo`, сохраняя начальное относительное смещение.

Все три callback используют `suspend_mobject_updating=False`, сосуществуя со встроенными updater объектов.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> Примечание:
>
> - `UpdateFromFunc`'s `run_time` **нужно задавать явно**. Если этого не сделать, внутреннее значение по умолчанию в 1 секунду прекратит вызов callback, и ваш объект застрянет на полпути.
> - Оставляйте `suspend_mobject_updating` равным `False`. Передача `True` приостанавливает и собственный updater объекта, что ломает «покадровое управление».
> - Callback `UpdateFromAlphaFunc` получает дополнительный аргумент прогресса (уже обработанный `rate_func`); неправильная сигнатура вызовет ошибку на первом кадре.

См. также: [Вспомогательные функции updater и автоматически изменяющиеся объекты](01b-Функции-утилиты-updater-и-автоматически-изменяющиеся-объекты-12.1-changing.py.md) · [Updaters (методы Mobject)](../../02-Mobject/08-Updaters-методы-Mobject.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-анимируемые-числа.md)
