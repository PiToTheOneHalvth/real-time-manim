# Трансформации затухания / появления

Трансформация «замены объектов», при которой источник затухает, а цель появляется — хорошо подходит, когда формы сильно различаются и `Transform` привёл бы к размазыванию в кашу. На этой странице также рассматривается `TransformAnimations`, который интерполирует **две анимации сами по себе** друг в друга.

## Параметры

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**Источник затухает, а цель появляется**, при этом цель растягивается / масштабируется до размера источника, а затем восстанавливается; по завершении источник возвращается к исходной форме и удаляется, а цель присоединяется к сцене.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | источник (восстанавливается и удаляется из сцены по завершении) |
| `target_mobject` | `Mobject` | — (обязательно) | цель (добавляется в сцену по завершении) |
| `stretch` | `bool` | `True` | растягивать ли цель до размера источника |
| `dim_to_match` | `int` | `1` | используется при `stretch=False`: `0/1/2` — соответствие длины по x/y/z соответственно |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `FadeTransform` (подкласс `FadeTransform(Transform)`).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

То же, что и `FadeTransform`, но **перекрёстно затухает посубъектно (submobject за submobject)** (submobjects с обеих сторон сопоставляются один к одному), а не заменяет всё целиком — для случаев, когда «общая структура сохраняется, заменяется только каждый фрагмент». При создании сначала вызывается `align_submobjects`, чтобы выровнять количество с обеих сторон.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | источник (восстанавливается и удаляется из сцены по завершении) |
| `target_mobject` | `Mobject` | — (обязательно) | цель (добавляется в сцену по завершении) |
| `stretch` | `bool` | `True` | растягивать ли цель до размера источника |
| `dim_to_match` | `int` | `1` | используется при `stretch=False`: `0/1/2` — соответствие длины по x/y/z соответственно |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `FadeTransformPieces`. **С 2026-10-16 конструктор поддерживает `run_time=`** (`AnimationGroup` получил параметры `run_time=` / `group=`), поэтому `run_time` / `rate_func` можно указывать в **конструкторе** или на **уровне play**. Пример на этой странице сохраняет форму с указанием на уровне play (отрендеренные клипы соответствуют этой версии), а комментарии в коде фиксируют эту историю.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

Интерполирует **две анимации сами по себе** друг в друга (он запускает `start_anim` и `end_anim` одновременно и преобразует наборы точек их двух mobject'ов друг в друга). В исходном коде помечен `TODO, this may be deprecated`; когда нужен «переход между анимациями», обычно лучше переключиться на `AnimationGroup` + `lag_ratio` или `Succession`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (обязательно) | начальная анимация |
| `end_anim` | `Animation` | — (обязательно) | конечная анимация |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | кривая скорости, сжимающая прогресс к середине |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | если не указано, берётся большее из двух значений длительности анимаций |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `TransformAnimations` (подкласс `TransformAnimations(Transform)`).

## Примеры

#### Пример: FadeTransform / FadeTransformPieces / TransformAnimations

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- две комбинации `FadeTransform`: по умолчанию `stretch=True`; и `stretch=False + dim_to_match=0` для соответствия длины только по x.
- `FadeTransformPieces` сопоставляет submobjects по фрагментам (в примере `run_time` / `rate_func` передаются на уровне play — после 2026-10-16 также поддерживается `run_time=` в конструкторе, поэтому обе формы эквивалентны).
- `TransformAnimations` интерполирует две нативные субанимации `MCreate` / `MFadeOut` друг в друга (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations — это нативная анимация ManimCE (RTM её не переписывал; она экспортируется вместе с RTM);
# и ей нужны нативные субанимации (она вызывает set_run_time / starting_mobject), поэтому субанимации импортируются под нативными псевдонимами
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. FadeTransform: источник затухает, а цель появляется (и растягивается до размера источника) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # сначала помещаем исходный объект в сцену
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # параметры stretch / dim_to_match ✓
                          run_time=1.2),                               # параметр run_time ✓
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=0.5)

        # --- 2. FadeTransform: dim_to_match действует только при stretch=False (0 = соответствие по x) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # параметры stretch=False / dim_to_match=0 ✓
                          run_time=1.2),
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=0.5)

        # --- 3. FadeTransformPieces: submobjects сопоставляются по одному и перекрёстно затухают ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        # примечание: пример сохраняет старую форму — FadeTransformPieces в RTM является AnimationGroup,
        #     поэтому run_time / rate_func указываются на уровне play (с 2026-10-16 конструктор также принимает run_time; работают оба варианта).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # параметры stretch / dim_to_match ✓
                 run_time=1.5,                                                    # параметр run_time ✓ (уровень play)
                 rate_func=smooth)                                               # параметр rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=0.5)

        # --- 4. TransformAnimations: две анимации сами интерполируются друг в друга ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=1.5,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.6)
        win.play(                                   # две анимации сами интерполируются друг в друга
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # параметры start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # параметр rate_func ✓ (не по умолчанию)
                                run_time=1.5),                      # параметр run_time ✓ (не по умолчанию)
            run_time=1.5,
        )

        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(title, lab4)), run_time=0.6)
        win.close()                                 # параметр win.close()
```

Что делает этот код: четыре сегмента.

- (1) синий прямоугольник перекрёстно затухает в зелёный круг — затухание источника и появление цели происходят одновременно, при этом цель сначала растягивается до размера источника, а затем восстанавливается (`stretch=True`).
- (2) при переключении на `stretch=False + dim_to_match=0` целевой треугольник соответствует длине только по x и сохраняет свои пропорции высоты.
- (3) `FadeTransformPieces` заменяет «квадрат + круг» на «круг + треугольник» по фрагментам — каждый submobject сопоставляется и перекрёстно затухает индивидуально, а не заменяет всю группу (`run_time` / `rate_func` указываются на уровне `play`, см. комментарии в примере).
- (4) `TransformAnimations` интерполирует сами анимации `Create` и `FadeOut` друг в друга: квадрат прорисовывается, пока затухает, а прогресс сжимается к середине с помощью `squish_rate_func`.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> Примечание: `FadeTransform` / `FadeTransformPieces` импортируются из `real_time_manim.vulkan_bind` (собственная реализация RTM; перекрёстное затухание нормально работает при тестировании).
>
> `TransformAnimations` — это нативная анимация ManimCE (RTM её не переписывал; она экспортируется вместе с `real_time_manim`), и её субанимации должны использовать нативную версию (им нужны `set_run_time` / `starting_mobject`), поэтому в примере `MCreate` / `MFadeOut` импортируются под псевдонимами.

См. также: [Базовая трансформация](01-Transform-Core.md) · [Замена / копирование трансформаций](04-Swapping-and-Copy-Transforms.md) · [Стиль на месте: ShrinkToCenter / FadeToColor](03b-Shrink-and-Recolor.md)