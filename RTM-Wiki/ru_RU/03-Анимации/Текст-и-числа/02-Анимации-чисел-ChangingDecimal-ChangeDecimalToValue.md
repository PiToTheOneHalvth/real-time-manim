# Анимации чисел: ChangingDecimal / ChangeDecimalToValue

Два класса анимаций, которые управляют изменением отображаемого значения `DecimalNumber`: один берёт значение из произвольной функции, другой линейно переходит от текущего значения к целевому.

## Параметры

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

Непрерывно изменяет число, отображаемое `DecimalNumber`, в соответствии с заданной вами функцией `f(alpha) -> value` (на каждом кадре выполняется `set_value(f(rate_func(alpha)))`), поэтому может реализовать любое отображение времени в значение. Входной объект, не являющийся `DecimalNumber`, вызывает `TypeError`. **Наследует** `ChangingDecimal(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | анимируемый объект числа (должен быть `DecimalNumber`) |
| `number_update_func` | `Callable[[float], float]` | — | принимает прогресс `alpha` и возвращает отображаемое значение |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли updater'ы (по умолчанию не приостанавливаются, поэтому анимация может сосуществовать с `ValueTracker`) |
| `**kwargs` | … | — | общие параметры `Animation` (`run_time`, `rate_func`, …) |

> **Возвращает**: экземпляр `ChangingDecimal`.

Короткий пример:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**Линейно интерполирует `DecimalNumber` от текущего значения к целевому** (внутри — `lambda a: interpolate(start, target, a)`); это самый распространённый приём «счётчик прыгает к X». **Наследует** `ChangeDecimalToValue(ChangingDecimal)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | анимируемый объект числа |
| `target_number` | `int` | — | целевое значение; в исходном коде аннотировано как `int`, но фактически значение проходит через `interpolate`, поэтому передача float работает так же хорошо |
| `**kwargs` | … | — | `suspend_mobject_updating=False` из `ChangingDecimal` и общие параметры `Animation` (например, `run_time=3`) |

> **Возвращает**: экземпляр `ChangeDecimalToValue`.

Короткий пример:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> Совет: чтобы **следовать за `ValueTracker`**, отображающим значение в **долгосрочной перспективе**, лучше подойдёт updater: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — это в точности третий сегмент клипа на этой странице.
>
> В этом разделе руководства рассматриваются только два класса выше. RTM также экспортирует `TextDecimalNumber` (уже поддерживается, `real_time_manim.animations.text`), но в руководстве не описана его сигнатура, поэтому здесь она не рассматривается.

#### Пример: ChangingDecimal / ChangeDecimalToValue / следование за ValueTracker

Клип на странице демонстрирует ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater именно в таком порядке, по одному сегменту на каждый, при этом каждый параметр подписан на экране.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется в __main__ в конце файла


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   #заголовок использует только ASCII: резервный шрифт надёжно работает в обоих движках
        win.play(Write(title), run_time=1.5)

        # —— шаг 1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # параметр decimal_mob ✓ (должен быть DecimalNumber)
                lambda a: 5 * a,                      # параметр number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # параметр suspend_mobject_updating=False ✓ (может сосуществовать с ValueTracker)
                run_time=3.7,                         # параметр **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # параметр **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— шаг 2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # параметр decimal_mob ✓
                10,                                   # параметр target_number=10 ✓ (в исходнике аннотировано int; float тоже подойдёт)
                run_time=3.7,                         # параметр **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # параметр **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # параметр **kwargs: унаследован от ChangingDecimal ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— шаг 3: «совет» со страницы — используем ValueTracker + updater для долгосрочного слежения ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: все три сегмента — это «число, которое меняется».

- Сегмент 1: синий `DecimalNumber` использует `ChangingDecimal` с `lambda a: 5 * a`, чтобы равномерно подняться с 0.00 до 5.00 (`rate_func=linear`, 2.4 с).
- Сегмент 2: красное число использует `ChangeDecimalToValue`, чтобы сразу перескочить с текущего значения к 10.00.
- Сегмент 3 демонстрирует приём долгосрочного слежения — `ValueTracker` продвигается с 0 до 7.5, а `num.add_updater(...)` заставляет зелёное число считывать его значение каждый кадр (по завершении `clear_updaters()` отвязывает его).

Первые два сегмента — «одноразовые» анимации, а третий — «привязка»; это самый полезный урок на этой странице.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> **Примечание**:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` принимают только `DecimalNumber`; передача другого типа вызывает `TypeError`.
> - Это **одноразовые** анимации: по завершении число останавливается в конечной точке; не ожидайте, что оно продолжит следование.
> - Для «числа, которое всегда следует за некоторой величиной» используйте приём с `add_updater` из третьего сегмента и не забудьте про `clear_updaters()` перед отвязкой; иначе последующие операции, такие как `FadeOut`, всё равно будут оттягиваться updater'ом обратно к старому значению.

См. также: [Анимации updater'ов](../Анимации-с-помощью-updater/01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md) · [Написание и стирание](01-Посимвольное-написание-и-стирание-AddTextLetterByLetter-и-компания.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-анимируемые-числа.md)
