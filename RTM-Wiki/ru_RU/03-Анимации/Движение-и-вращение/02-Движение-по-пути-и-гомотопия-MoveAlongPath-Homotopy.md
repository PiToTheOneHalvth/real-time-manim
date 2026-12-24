# Движение по пути и гомотопия (MoveAlongPath / Homotopy)

Два основных класса из разделов руководства «7.2 Движение по пути» и «7.3 Гомотопия (управляемая поточечной функцией)»: один продвигает объект пропорционально вдоль векторного пути, другой поточечно перестраивает всю форму с помощью `(x, y, z, t) -> (x', y', z')`.

Оба класса проверены на возможность рендеринга (они проходят через нативную реализацию RTM), и каждый из двух примеров имеет собственный видеоклип. Остальные три класса из того же раздела — в [Других классах гомотопии](02b-Остальные-гомотопические-классы-Smoothed-Complex-PhaseFlow.md).

## Параметры

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

Наследует `MoveAlongPath(Animation)` из `animation/movement.py`. Он продвигает объект **пропорционально вдоль пути другого VMobject** (на каждом кадре берёт `path.point_from_proportion(rate_func(alpha))` и выполняет `move_to`); это стандартный ответ для «точки, вычерчивающей траекторию» и «объекта, движущегося по кривой».

Примечание: он перемещает только позицию и не меняет ориентацию.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | перемещаемый объект |
| `path` | `VMobject` | — | путь. **принимает** только векторные объекты: `Line`, `Arc`, `Circle`, пользовательский `VMobject`… |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли работу updater (оставляйте `False`, когда пути нужны updater; если у пути их нет, `True`/`False` выглядят одинаково) |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time`, `rate_func`, `lag_ratio`…) |

> **Возвращает**: `Animation` (передайте в `play`, чтобы воспроизвести).

#### Пример: оранжевая точка совершает один круг по нарисованному круговому пути

Сначала рисуется серый круговой путь (чтобы траектория была видна), а оранжевая точка проходит по нему полный круг с постоянной скоростью.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # подпись сигнатуры
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # серый круговой путь
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # оранжевая точка в начальной точке
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # проявить подпись и точку
        win.play(Create(path, run_time=1.5, rate_func=linear))   # нарисовать путь (чтобы траектория была видна)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # параметры "path / run_time / rate_func"
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он с помощью `Create` рисует сам серый круговой путь, затем `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` перемещает оранжевую точку по траектории на каждом кадре, беря `path.point_from_proportion(alpha)` — меняется только позиция, ориентация не меняется. `rate_func=linear` делает полный круг равномерным.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> Примечание:
>
> - `rate_func` напрямую определяет кривую скорости вдоль пути: `linear` — постоянная скорость, `smooth` — медленно на обоих концах и быстро в середине.
> - Если изменить форму пути, следующая выбираемая точка тоже изменится — поэтому путь имеет смысл как видимая линия траектории.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Наследует `Homotopy(Animation)` из `animation/movement.py`. Он **поточечно перестраивает всю форму** с помощью заданной вами функции, `(x, y, z, t) -> (x', y', z')`, причём `t` изменяется от 0 до 1.

Он может создавать непрерывные деформации всего тела, например «блок, вдавленный в волну» или «текущую слизь».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | на вход получает старые координаты и время, на выходе даёт новые координаты. **принимает** любую функцию с четырьмя аргументами (например, `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | деформируемый объект (пересчитывается на каждом кадре из копии начального состояния) |
| `run_time` | `float` | `3` | длительность (в секундах) |
| `apply_function_kwargs` | `dict \| None` | `None` | параметры, передаваемые в `Mobject.apply_function` (например, `about_point` / `about_edge`). Уже принимаются и передаются (реализовано 2026-10-16, тест `tests/test_gap_transform_motion.py`): недопустимый ключ вызывает `TypeError` во время создания; если не передан, поведение побитово идентично прежнему |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`rate_func`…) |

> **Возвращает**: `Animation` (передайте в `play`, чтобы воспроизвести).

#### Пример: прямоугольник, поточечно перестроенный в волнистую полосу

Жёлтый прямоугольник покадрово перестраивается функцией `wave(x, y, z, t)` за 2 секунды в колеблющуюся волнистую полосу.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # подпись сигнатуры
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # жёлтый прямоугольник
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # проявить подпись и прямоугольник

        def wave(x, y, z, t):   # параметр "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # параметры "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` покадрово перестраивает каждую вершину прямоугольника с помощью `wave(x, y, z, t)` за 2 секунды — вдоль `y` добавляется синусоида, зависящая от `x` и времени, поэтому прямоугольник превращается в волнистую полосу, колеблющуюся туда-сюда.

`t` изменяется от 0 до 1, и функция не оставляет остаточного смещения, поэтому в конце форма возвращается к исходной.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> Примечание: `Homotopy` пересчитывает каждый кадр из **копии начального состояния**, поэтому не ожидайте, что по завершении он «остановится в промежуточном состоянии»; о сглаженной версии (которая вызывает `make_smooth()` каждый кадр) см. `SmoothedVectorizedHomotopy` в [Других классах гомотопии](02b-Остальные-гомотопические-классы-Smoothed-Complex-PhaseFlow.md).

---

См. также: [Анимации вращения](01-Анимации-вращения-Rotate-и-Rotating.md) · [Другие классы гомотопии](02b-Остальные-гомотопические-классы-Smoothed-Complex-PhaseFlow.md) · [Анимации с updater](../Анимации-с-помощью-updater/01-Анимации-updater-и-инструменты-updater-UpdateFromFunc-и-родственные-классы.md)
