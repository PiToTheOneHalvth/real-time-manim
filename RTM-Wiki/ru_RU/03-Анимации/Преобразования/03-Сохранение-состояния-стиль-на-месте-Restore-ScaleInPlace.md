# Сохранение состояния / стиль на месте (Restore, ScaleInPlace)

Пара `save_state()` + `Restore` для «испортить, а потом вернуть как было», плюс `ScaleInPlace` — анимация масштабирования на месте, смысл которой читается наиболее очевидно.

## Параметры

### Restore

```python
Restore(mobject, **kwargs)
```

Возвращает объект в **состояние, сохранённое последним вызовом `save_state()`** (позиция, размер, цвет, прозрачность…), часто в сочетании с `.animate` для «испортить, а потом вернуть как было».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | вы **должны были вызвать** `mobject.save_state()` заранее, иначе объект вернётся в состояние по умолчанию |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `Restore` (подкласс `Restore(ApplyMethod)` ← `Transform`).

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

Обёртка-анимация для масштабирования на месте (эквивалентна `ApplyMethod(m.scale, factor)`); её смысл читается понятнее, чем `.animate.scale()`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, который масштабируется |
| `scale_factor` | `float` | — (обязательный) | коэффициент масштабирования |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ScaleInPlace` (подкласс `ScaleInPlace(ApplyMethod)` ← `Transform`).

## Примеры

#### Пример: Restore / ScaleInPlace

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): сначала `sq.save_state()`, затем с помощью `.animate` квадрат становится фиолетовым и увеличивается, а `Restore` с `run_time` / `rate_func` возвращает его обратно; `ScaleInPlace` использует два нестандартных коэффициента 1.8 / 0.6, чтобы показать увеличение и уменьшение на месте.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace отсутствуют в списке экспорта RTM; импортируйте их из real_time_manim вместе с поставляемым ManimCE; проверено и работает
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate, чтобы всё испортить ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # параметр save_state() ✓ (предварительное условие для Restore)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # параметр .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: возврат к последнему save_state() ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # параметр Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: масштабирование на месте, коэффициент читается явно ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # параметр scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # параметр scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # параметр win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Что делает этот код: сначала создаётся синий квадрат и вызывается `save_state()`, пока он ещё «нормальный»; затем с помощью `.animate` он становится фиолетовым и увеличивается в 1.8 раза (фаза порчи); после чего один вызов `Restore(sq)` возвращает квадрату его сохранённые размер, цвет и позицию. В третьем фрагменте используется `ScaleInPlace` на зелёном тексте: сначала он увеличивается в 1.8 раза, а затем уменьшается до 0.6 — коэффициент записывается прямо в аргумент, так что целевой размер вычислять вручную не нужно.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> Примечание: `Restore` возвращает **самый последний** снимок `save_state()` — `save_state()` можно вызывать многократно, каждый раз перезаписывая предыдущий; если забыть вызвать `save_state()` и вызвать `Restore` напрямую, объект вернётся в состояние по умолчанию, что выглядит так, будто «ничего не произошло».
>
> `Restore` / `ScaleInPlace` отсутствуют в списке экспорта RTM; просто импортируйте их из `real_time_manim` — при тестировании они работают нормально.

Не продемонстрировано: ничего — каждый видимый параметр обоих классов на этой странице показан явно.

См. также: [Уменьшение и перекраска](03b-Стиль-на-месте-ShrinkToCenter-FadeToColor.md) · [Преобразования через методы и функции](02-Трансформации-на-основе-методов-и-функций.md) · [Основы Transform](01-Ядро-Transform-превращение-A-в-B.md)
