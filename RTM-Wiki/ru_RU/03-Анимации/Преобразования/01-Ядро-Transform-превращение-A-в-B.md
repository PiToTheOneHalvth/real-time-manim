# Ядро Transform: превращение A в B

Есть три основных способа интерполировать один объект в другой:

- морфинг всего объекта `Transform`
- передающий `ReplacementTransform`
- «сначала измените цель, затем воспроизводите» `MoveToTarget`

О способах, в которых цель не задаётся вручную, см. [Трансформации на основе методов и функций](02-Трансформации-на-основе-методов-и-функций.md).

## Параметры

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

**Интерполирует** точечное множество `mobject` в `target_mobject` (при необходимости автоматически дополняя количество точек / подмобъектов). По завершении `mobject` остаётся в сцене и уже выглядит как цель; `target_mobject` по умолчанию не добавляется в сцену.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | исходный объект, который морфится (изменяется на месте) |
| `target_mobject` | `Mobject` | — (**обязательный, без значения по умолчанию**) | цель морфинга. В собственной версии `Transform` от RTM **должен передаваться явно** (значения по умолчанию `=None` нет) |
| `path_func` | `Callable \| None` | `None` | пользовательская функция пути `(start_pts, end_pts, alpha) -> pts`, см. `manim.utils.paths` |
| `path_arc` | `float` | `0` | угол дуги (радианы); `>0` — против часовой стрелки |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | ось вращения дуги (используется в 3D); когда `None`, внутри трактуется как `[0,0,1]` |
| `path_arc_centers` | `Point3DLike \| None` | `None` | центры дуг; если заданы, а `path_func` — нет, путь `path_along_circles` создаётся автоматически |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: по завершении заменить `mobject` на `target_mobject` (цель остаётся в сцене) |
| `**kwargs` | … | — | общие параметры `Animation` (`run_time`, `rate_func`…) |

> **Возвращает**: экземпляр `Transform` (подкласс `Transform(Animation)`).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

Тот же морфинг, что и `Transform`, но с `replace_mobject_with_target_in_scene`, зафиксированным в `True`: **по завершении исходный объект исчезает, а цель занимает сцену**. Первый выбор для вывода формул / замены концепции.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | исходный объект морфинга |
| `target_mobject` | `Mobject` | — (обязательный) | цель морфинга; по завершении остаётся в сцене |
| `**kwargs` | … | — | все передаются в `Transform` (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — явная передача переопределяет значение по умолчанию `True` — и общие параметры `Animation`) |

> **Возвращает**: экземпляр `ReplacementTransform` (подкласс `ReplacementTransform(Transform)`).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

Морфит `mobject` в `mobject.target` — копию, которую вы изменили вручную после `generate_target`; синтаксис `.animate` — это синтаксический сахар для него.

**Обе версии терпят неудачу, когда `target` отсутствует, но делают это по-разному**:

- Версия ManimCE выбрасывает `ValueError` во время конструирования.
- Собственная версия RTM проверяет `hasattr(mobject, "target")`, а `Mobject` **поставляется с атрибутом `.target`, значение которого — `None`**. Если вы не вызвали `generate_target`, при чтении возвращается `None`, поэтому конструирование не выбрасывает исключение — но `begin` выбрасывает `AttributeError: 'NoneType' object has no attribute 'copy'`.

**Вызовите `generate_target` перед воспроизведением**, и обе версии будут стабильны.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | сначала нужно вызвать `generate_target()` и настроить `mobject.target` |
| `**kwargs` | … | — | передаёт общие параметры `Transform` / `Animation` |

> **Возвращает**: экземпляр `MoveToTarget` (подкласс `MoveToTarget(Transform)`).

## Примеры

#### Пример: Transform / ReplacementTransform / MoveToTarget

Пример для этой страницы (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): по одному сегменту для дугового пути `path_arc` у `Transform` и пользовательского `path_func`, для «исходный объект исчезает, цель занимает его место» у `ReplacementTransform` и для потока `generate_target()` у `MoveToTarget`. Исходный объект и цель различаются по форме / положению / цвету, поэтому вы можете точно увидеть, что меняется на каждом шаге.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: все документированные параметры переданы явно; исходный объект и цель различаются по форме / положению / цвету ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # интерполяция точечного множества плюс дуговой путь
            Transform(sq, circ,                                     # параметры mobject / target_mobject ✓
                      path_func=None,                               # параметр path_func=None ✓ (на следующем шаге подставляется пользовательская функция)
                      path_arc=PI / 2,                              # параметр path_arc ✓ (не значение по умолчанию 0: следует по дуге 90°)
                      path_arc_axis=OUT,                            # параметр path_arc_axis ✓ (в 2D всегда ось z)
                      path_arc_centers=None,                        # параметр path_arc_centers ✓ (см. «Не продемонстрировано»)
                      replace_mobject_with_target_in_scene=False,   # параметр ✓ (по умолчанию; по завершении исходный объект остаётся в сцене)
                      run_time=2.4),                                # параметр run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. path_func у Transform: пользовательский путь интерполяции ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # интерполированные точки поднимаются по дуге вдоль пользовательского пути, затем возвращаются вниз
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: по завершении исходный объект исчезает, а цель занимает сцену ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # сначала добавить исходный объект в сцену
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: сначала вызовите generate_target(), чтобы настроить .target, затем воспроизводите ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # параметр mobject.target ✓ (сначала настроить целевое состояние)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # параметр win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

«Что делает этот код»: четыре сегмента.

- Первый сегмент морфит синий квадрат по дуге 90° в зелёный круг (`path_arc=PI/2`; форма / положение / цвет меняются, и по завершении квадрат остаётся на месте, приняв форму круга).
- Второй сегмент подставляет пользовательский `path_func=arc_up`: когда квадрат превращается в треугольник, каждая интерполированная точка поднимается по дуге вверх, а затем обратно вниз.
- Третий сегмент использует `ReplacementTransform`, чтобы превратить текст `left` слева в текст `right` справа — исходный объект просто исчезает, а цель занимает его место.
- Четвёртый сегмент вызывает `generate_target()`, чтобы настроить целевое состояние (сдвиг на три единицы вправо, масштаб 1,6x, зелёная заливка), затем воспроизводит `MoveToTarget` за один раз.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> Примечание: в примере `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` импортируются из `real_time_manim.vulkan_bind` — RTM имеет собственную реализацию этой основной группы трансформаций; `FadeIn` / `FadeOut` / `Create` и `Wait` (версия RTM) также берутся из `vulkan_bind`, а обычные классы анимации — из `real_time_manim`.
>
> - когда `Transform` завершается, исходный объект всё ещё находится в сцене, только теперь он выглядит как цель.
> - чтобы получить эффект «замены», либо явно передайте `replace_mobject_with_target_in_scene=True`, либо просто используйте `ReplacementTransform` напрямую.

См. также: [Трансформации на основе методов и функций](02-Трансформации-на-основе-методов-и-функций.md) · [Трансформации замены / копирования](04-Трансформации-обмена-копирования.md) · [Трансформации с исчезновением / появлением](05-Трансформации-затухания-появления.md)
