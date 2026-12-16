# Стиль на месте: ShrinkToCenter / FadeToColor

Две обёртки анимации «в стиле на месте»: `ShrinkToCenter`, которая сжимает объект к его центру, пока он не исчезнет, и `FadeToColor`, которая плавно переводит цвет в заданный цвет.

## Параметры

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

Сжимает объект до 0 (схлопывая его к центру, пока он не исчезнет). **Примечание**: это не средство удаления — по завершении объект по-прежнему находится в сцене (просто невидим); чтобы действительно удалить его, вызовите `self.remove(m)` после этого или переключитесь на `FadeOut` / `Uncreate`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, который сжимается |
| `**kwargs` | … | — | внутри фиксирует `scale_factor=0`; остальные — общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ShrinkToCenter` (подкласс `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

**Плавно переводит** цвет объекта в заданный цвет (эквивалентно `ApplyMethod(m.set_color, color)`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, цвет которого изменяется |
| `color` | `str \| ManimColor` | — (обязательный) | целевой цвет |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `FadeToColor` (подкласс `FadeToColor(ApplyMethod)` ← `Transform`).

## Примеры

#### Пример: ShrinkToCenter / FadeToColor

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): после того как `ShrinkToCenter` схлопывает объект к центру, сразу следует строка `self.remove(word)` (показывая, что это не средство удаления); `FadeToColor` переводит один и тот же фрагмент текста в два разных целевых цвета (белый → красный → жёлтый).

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor отсутствуют в списке экспорта RTM; импортируйте их из real_time_manim вместе с поставляемым ManimCE; проверено и работает
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: сжатие до 0, схлопывание к центру ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # параметр ShrinkToCenter ✓
        self.remove(word)      # примечание: ShrinkToCenter не является средством удаления; по завершении объект по-прежнему в сцене (просто невидим)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: плавный перевод цвета в заданный цвет (показаны два разных целевых цвета) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # параметр color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # параметр color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # параметр win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Что делает этот код: первый сегмент пишет `Bye`, затем проигрывает `ShrinkToCenter` — текст сжимается до 0 относительно собственного центра и исчезает; следующая строка `self.remove(word)` демонстрирует, что «это не средство удаления»: без этой строки объект по-прежнему занимал бы место в сцене.

Второй сегмент берёт `Hello World!` и переводит его в красный с помощью `FadeToColor`, затем в жёлтый — оба перехода являются плавной сменой цвета (а не мгновенной заменой цвета), причём целевой цвет записан прямо в аргументе.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> Примечание: по завершении `ShrinkToCenter` объект **по-прежнему в сцене** (`points` сжаты до 0, невидим). Если позже вы захотите анимировать его или плавно скрыть всю сцену, не забудьте сначала вызвать `self.remove`, или переключитесь на настоящее средство удаления (`FadeOut` / `Uncreate`).
>
> Ни один из этих двух классов не входит в список экспорта RTM; просто импортируйте их из `real_time_manim`.

Не продемонстрировано: ничего — каждый видимый параметр двух классов на этой странице показан явно.

См. также: [Сохранение состояния / масштабирование на месте](03-Сохранение-состояния-стиль-на-месте-Restore-ScaleInPlace.md) · [Преобразования с затуханием и появлением](05-Трансформации-затухания-появления.md) · [Базовый Transform](01-Ядро-Transform-превращение-A-в-B.md)
