# Дополнительные преобразования на основе функций (центр / комплексная функция / матрица)

Продвинутые варианты в семействе функций: перепозиционирование только путём перемещения центральной точки, конформное отображение комплексной функцией и линейное преобразование матрицей.

## Параметры

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

Применяет функцию `center -> center` только к **центральной точке**, затем выполняет `move_to` для всего объекта к результату — подходит для анимаций, которые «перепозиционируют по правилу», не меняя форму.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (обязательно) | центр -> новый центр |
| `mobject` | `Mobject` | — (обязательно) | преобразуемый объект |
| `**kwargs` | … | — | включает `run_time=3.0` и общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ApplyPointwiseFunctionToCenter` (подкласс `ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

Применяет комплексную функцию `z -> f(z)` к каждой точке объекта (внутри вызывается `mobject.apply_complex_function`); подходит для конформных отображений, таких как `exp`, поворот и масштабирование. Также автоматически задаёт дугу пути поворота из `log(f(1)).imag`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (обязательно) | отображение из комплексной плоскости в комплексную плоскость |
| `mobject` | `Mobject` | — (обязательно) | преобразуемый объект |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ApplyComplexFunction` (подкласс `ApplyComplexFunction(ApplyMethod)` ← `Transform`).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

Применяет матрицу линейного преобразования к объекту (`2x2` или `3x3`; `2x2` автоматически дополняется до `3x3`, другие размеры вызывают `ValueError("Matrix has bad dimensions")`); подходит для сдвига, растяжения и отражения. Формула: `p' = (p - about_point) @ matrix.T + about_point`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (обязательно) | матрица линейного преобразования 2x2 или 3x3 |
| `mobject` | `Mobject` | — (обязательно) | преобразуемый объект |
| `about_point` | `np.ndarray` | `ORIGIN` | точка, относительно которой выполняется преобразование |
| `**kwargs` | … | — | включает `run_time=3.0` и общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ApplyMatrix` (подкласс `ApplyMatrix(ApplyPointwiseFunction)`).

## Примеры

#### Пример: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): по одному сегменту на класс, с всегда явно передаваемым `run_time`:

- перепозиционирование центра: `lambda c: c + UP * 2.2`, форма остаётся на месте.
- конформное отображение комплексной функцией: `lambda z: np.exp(z)`.
- матрица сдвига 2x2: `[[1, 1], [0, 2 / 3]]` плюс нестандартная точка привязки `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
)
# Три класса ниже отсутствуют в списке экспорта RTM; импортируйте их из real_time_manim вместе с поставляемым ManimCE; проверено и работает
# (__init__ ApplyPointwiseFunctionToCenter исправляется real_time_manim.compat при импорте)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. ApplyPointwiseFunctionToCenter: изменяется только центральная точка, форма остаётся на месте ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(d), run_time=0.4)
        win.play(                                   # центральная точка перемещается по заданному правилу
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=1.2),   # параметр run_time ✓ (по умолчанию 3.0)
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=0.5)

        # --- 2. ApplyComplexFunction: конформное отображение комплексной функцией (относительно ORIGIN) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.5)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # параметры function + mobject ✓
                                      run_time=1.5), run_time=1.5)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=0.5)

        # --- 3. ApplyMatrix: линейное преобразование 2x2 относительно заданной точки привязки ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(Write(txt), run_time=0.6)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # параметр matrix ✓ (2x2 автоматически дополняется до 3x3)
                        about_point=DOWN * 2.6,      # параметр about_point ✓ (не по умолчанию ORIGIN)
                        run_time=1.4),               # параметр run_time ✓ (по умолчанию 3.0)
            run_time=1.4,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=0.6)
        win.close()                                 # параметр win.close()
```

Что делает этот код: три сегмента, по одному виду «функционально-управляемого» преобразования в каждом.

- (1) центральная точка жёлтой точки перемещается по правилу `c + UP * 2.2` — сама точка не масштабируется и не деформируется, она просто целиком смещается вверх.
- (2) зелёный квадрат подвергается конформному отображению `exp(z)` относительно ORIGIN: прямые края изгибаются в дуги, и всё целиком распространяется вверх и вправо.
- (3) текст `Hello` преобразуется матрицей сдвига `[[1, 1], [0, 2/3]]` — сдвигается вправо по горизонтали, сжимается по вертикали — с точкой привязки внизу кадра (`about_point=DOWN * 2.6`), поэтому текст сдвигается относительно своего низа, а не центра.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> Примечание: ни один из этих трёх классов не входит в список экспорта RTM; просто импортируйте их из `real_time_manim`.
>
> **`ApplyPointwiseFunctionToCenter` имеет баг в конструкторе в вышестоящем ManimCE 0.21** (`super().__init__` не передаёт `mobject`, поэтому при прямом использовании возникает `TypeError`); RTM исправляет это автоматически при импорте `real_time_manim.compat` — поэтому в комментарии к примеру сказано "исправляется real_time_manim.compat при импорте".
>
> `ApplyMatrix` принимает только 2x2 / 3x3; любой другой размер вызывает `ValueError("Matrix has bad dimensions")`.

Не продемонстрировано: нет — каждый видимый параметр трёх классов на этой странице показан явно.

См. также: [Преобразования на основе методов и функций](02-Method-and-Function-Driven.md) · [Базовое преобразование](01-Transform-Core.md) · [Сохранение состояния / стиль на месте](03-Saving-State-and-Style-Transform.md)