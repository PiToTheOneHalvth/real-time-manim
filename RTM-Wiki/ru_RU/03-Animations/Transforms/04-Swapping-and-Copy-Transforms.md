# Трансформации обмена / копирования

На этой странице рассматриваются три вида трансформаций:

- «копирующая» трансформация, которая оставляет оригинал нетронутым (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, которые меняют местами два объекта вдоль дуги
- `CyclicReplace` / `Swap`, которые вращают несколько объектов в слоты друг друга

## Параметры

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**Оставляет оригинал неподвижным** и заставляет `target_mobject` сначала выровняться по форме оригинала, а затем интерполироваться обратно к своей собственной форме и положению; визуально это выглядит как «копия вырастает из оригинала». Целевой объект, которого нет в сцене, добавляется автоматически.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | исходный объект, **остаётся без изменений** |
| `target_mobject` | `Mobject` | — (обязательный) | целевой объект; добавляется в сцену и морфится |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `TransformFromCopy` (подкласс `TransformFromCopy(Transform)`).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

Заставляет точки перемещаться к целевой позиции вдоль **полудуги по часовой стрелке / против часовой стрелки** (углы дуги по умолчанию `-π` / `+π`), поэтому два объекта «обмениваются местами по кругу», а не пересекаются по прямой. Оба класса принимают совершенно одинаковые параметры; отличается только значение `path_arc` по умолчанию.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | исходный объект |
| `target_mobject` | `Mobject` | — (обязательный) | целевой объект |
| `path_arc` | `float` | По часовой: `-np.pi` / Против часовой: `+np.pi` | угол дуги; можно изменить |
| `**kwargs` | … | — | параметры `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) и общие параметры `Animation` |

> **Возвращает**: экземпляр соответствующего класса (оба являются подклассами `Transform`).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

Заставляет несколько объектов **вращаться через слоты друг друга**: первый перемещается на позицию второго, второй — на позицию третьего, … а последний — обратно на позицию первого, по умолчанию следуя дуге 90°; с двумя объектами это просто «обмен местами». У `Swap` нет собственного конструктора — это то же самое под более простым именем.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` или несколько `Mobject` | — (обязательный) | если передан один `Group`, он используется напрямую; иначе код внутренне создаёт `Group(*mobjects)` |
| `path_arc` | `float` | `90 * DEGREES` | угол дуги, по которой происходит вращение |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр соответствующего класса (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## Примеры

#### Пример: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap` меняет местами две буквы, используя нестандартный `path_arc=180 * DEGREES`;
- `TransformFromCopy` использует формулы MathTex, чтобы показать, что оригинал остаётся на месте;
- `Clockwise` / `Counterclockwise` меняют местами две точки вдоль полудуг ±π;
- `CyclicReplace` вращает три числа через слоты друг друга.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# Пять классов ниже отсутствуют в списке экспорта RTM; импортируйте их из real_time_manim вместе с поставляемым ManimCE; проверено и работает
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. Swap: два объекта меняются местами вдоль дуги ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=1.2), run_time=1.2)   # параметры *mobjects / path_arc ✓
        # примечание: в RTM объекты, добавленные в сцену через self.add, нужно
        #     выводить через FadeOut по отдельности (затухание VGroup затрагивает только элементы, добавленные анимацией win.play), поэтому здесь они выводятся по одному.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=0.5)

        # --- 2. TransformFromCopy: оригинал остаётся, целевой объект появляется ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Write(eq1), run_time=0.6)
        win.play(TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth), run_time=1.2)   # параметр ✓ (оригинал остаётся)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=0.5)

        # --- 3. ClockwiseTransform: точка меняется местами вдоль полудуги по часовой стрелке ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=1.2), run_time=1.2)   # параметр path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=0.5)

        # --- 4. CounterclockwiseTransform: обмен вдоль полудуги против часовой стрелки (противоположное направление к (3)) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=1.2), run_time=1.2)   # параметр ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=0.5)

        # --- 5. CyclicReplace: три объекта вращаются в слоты друг друга ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.4)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=1.4), run_time=1.4)   # параметр ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=0.6)
        win.close()                                 # параметр win.close()
```

«Что делает этот код»: пять сегментов, показывающих пять видов «обмена / копирования».

- (1) `Swap(a, b, path_arc=180°)` заставляет A и B поменяться местами вдоль полудуги.
- (2) `TransformFromCopy` «копирует» из оригинала `x = 1` и развивает из него `x^2 = 1`, при этом оригинал остаётся на месте слева.
- (3) (4) две точки летят вдоль полудуги по часовой стрелке / против часовой стрелки к позициям друг друга (противоположные направления, симметричные пути).
- (5) `CyclicReplace` отправляет 1 -> на позицию 2, 2 -> на позицию 3, а 3 обратно на позицию 1, при этом все три одновременно вращаются вдоль дуги 90°.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> Примечание: ни один из этих пяти классов не входит в список экспорта RTM; просто импортируйте их из `real_time_manim` — в тестах они проигрываются нормально.
>
> В примере также есть два предостережения, связанных с RTM:
>
> - объекты, добавленные в сцену через `self.add`, должны **выводиться через `FadeOut` по отдельности** (затухание VGroup затрагивает только элементы, добавленные анимацией `win.play`; объекты, добавленные напрямую через `self.add`, не будут затухать, даже если обернуть их в один VGroup).
> - чтобы изменить направление дуги у `Clockwise` / `CounterclockwiseTransform`, просто измените `path_arc`; в примере явно передаётся документированное значение по умолчанию ±π, чтобы дуга была видна глазу.

См. также: [Базовые трансформации](01-Transform-Core.md) · [Компромиссы между копированием и fade-through, см. страницу fade-through](05-Fade-Through-Transforms.md) · [Семейство Grow](../Growth/01-The-Grow-Family.md)