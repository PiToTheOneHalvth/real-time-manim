# Трансформации на основе методов и функций

Вместо того чтобы вручную задавать целевой объект, вы превращаете «вызов некоторого метода / функции» прямо в анимацию: она копирует объект, выполняет вызов на копии, а затем интерполирует оригинал к ней. На один шаг меньше, чем у `Transform` («сначала задай целевой объект»).

## Параметры

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

Превращает «вызов метода mobject» в анимацию: внутри она копирует объект, выполняет `method(*args)` на копии, чтобы получить целевой объект, а затем интерполирует оригинал к нему. **Нужно передавать связанный метод, и метод должен возвращать mobject**; запись `sq.shift(RIGHT)` (уже вызванный метод) вызывает `ValueError`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `method` | `Callable` (связанный метод) | — (обязательный) | например, `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | any | — | позиционные аргументы, передаваемые методу; **в последнем слоте может стоять dict**, который трактуется как keyword-аргументы метода |
| `**kwargs` | … | — | передаются в `Transform`/`Animation` (`run_time`, `rate_func`, `path_arc`…) |

> **Возвращает**: экземпляр `ApplyMethod` (подкласс `ApplyMethod(Transform)`).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

Превращает любую **чистую функцию** `копия mobject -> mobject` в анимацию (больше свободы, чем у `ApplyMethod`); если возвращаемое значение не является `Mobject`, возникает `TypeError`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (обязательный) | принимает копию mobject и возвращает новый mobject |
| `mobject` | `Mobject` | — (обязательный) | объект, который трансформируется |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ApplyFunction` (подкласс `ApplyFunction(Transform)`).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

Применяет функцию `точка -> точка` к **каждой точке** (внутри вызывается `mobject.apply_function`) для искривления / деформации фигур.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (обязательный) | координата -> координата |
| `mobject` | `Mobject` | — (обязательный) | объект, который трансформируется |
| `run_time` | `float` | `3.0` | длительность (константа `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `ApplyPointwiseFunction` (подкласс `ApplyPointwiseFunction(ApplyMethod)` ← `Transform`).

## Примеры

#### Пример: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

Пример со страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) охватывает четыре варианта использования:

- `ApplyMethod`, два сегмента: связанный метод + позиционный аргумент + передача `run_time` / `path_arc` / `rate_func`; dict в последнем слоте `*args` как keyword-аргумент метода `{'about_edge': UP}`.
- `ApplyPointwiseFunction`, один сегмент: поточечная деформация в волну, `run_time=1.5` переопределяет значение по умолчанию 3.0.
- `ApplyFunction`, один сегмент: чистая функция, копия -> новый объект.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction отсутствуют в списке экспорта RTM;
# импортируйте их из real_time_manim (= встроенная нативная версия ManimCE); проверено, win.play их нормально воспроизводит
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: связанный метод + позиционный аргумент + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.1, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(m), run_time=0.5)
        win.play(                                   # «вызов метода», превращённый в анимацию
            ApplyMethod(m.shift, RIGHT * 4.5,       # параметры method + *args ✓ (связанный метод + позиционный аргумент)
                        run_time=1.1,               # параметр run_time ✓
                        path_arc=0.6,               # параметр path_arc ✓ (**kwargs передаются в Transform)
                        rate_func=smooth),          # параметр rate_func ✓
            run_time=1.1,
        )
        win.play(FadeOut(lab1), run_time=0.45)

        # --- 2. ApplyMethod: dict в последнем слоте *args трактуется как keyword-аргументы метода ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(                                   # масштабирование с фиксированным верхним краем (about_edge=UP применяется только к копии)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.0),
            run_time=1.0,
        )
        win.play(FadeOut(lab2), run_time=0.45)

        # --- 3. ApplyPointwiseFunction: каждая точка движется по-своему ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(                                   # каждая точка смещается по горизонтали на свою y-координату -> квадрат превращается в волну
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=1.5),    # параметр run_time ✓ (по умолчанию 3.0)
            run_time=1.5,
        )
        win.play(FadeOut(lab3), run_time=0.45)

        # --- 4. ApplyFunction: любая чистая функция (копия -> новый объект) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(                                   # чистая функция: принимает копию и возвращает новый объект
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.1),
            run_time=1.1,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=0.6)
        win.close()                                 # параметр win.close()
```

Что делает этот код: один и тот же синий квадрат «превращается в другую форму» четырьмя разными способами.

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` перемещает его вправо по дуге в 0.6 радиана.
- (2) затем `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` масштабирует его с фиксированным верхним краем (последний dict передаётся в `scale` как есть).
- (3) `ApplyPointwiseFunction` смещает каждую точку по горизонтали на её собственную y-координату, скручивая квадрат в волну.
- (4) наконец, чистая функция в `ApplyFunction` уменьшает копию до 0.6x и делает её зелёной.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> Примечание: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` **отсутствуют в списке экспорта RTM**; импортируйте их напрямую из `real_time_manim`, и `win.play(...)` нормально их воспроизводит при тестировании.
>
> - не записывайте аргумент `ApplyMethod` как `sq.shift(RIGHT)` — это уже вызванное возвращаемое значение, а не связанный метод, и это вызывает `ValueError`; правильная форма — `m.shift` (без скобок).
> - значение `run_time` по умолчанию у `ApplyPointwiseFunction` равно 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`), что заметно дольше, чем у других анимаций; в примере оно явно переопределено на 1.5.

См. также: [Core Transform](01-Transform-Core.md) · [More function-driven transforms](02b-More-Function-Driven.md) · [Saving state / in-place style](03-Saving-State-and-Style-Transform.md)