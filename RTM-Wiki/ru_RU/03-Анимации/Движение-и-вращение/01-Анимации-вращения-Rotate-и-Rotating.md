# Анимации вращения: Rotate и Rotating

В разделе руководства «7.1 Rotation» есть два класса: `Rotate` поворачивает объект на `angle` **за один раз** (RTM-версия выполняет настоящий покадровый поворот, если задана явная опорная точка или ось, отличная от z); `Rotating` — это непрерывное вращение, которое «действительно поворачивает кадр за кадром».

Оба класса проверены на возможность рендеринга (`Rotate`/`Rotating` используют RTM-реализацию), и у каждого из трёх примеров есть свой клип.

## Параметры

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

Наследует `Rotate(Animation)` (RTM-реализация, `real_time_manim/animations/rotate.py`; **не** подкласс `Transform`). Он поворачивает объект на `angle` радиан **за один раз** (по умолчанию `PI`).

RTM использует **покадровое запекание** — когда задан явный `about_point`/`about_edge` (или ось, отличная от z), каждый кадр применяет настоящий поворот набора точек / движение по орбите вокруг опорной точки, и конечное состояние совпадает с CE точка в точку; когда вращение происходит только вокруг центра самого объекта с осью, параллельной z, используется скалярный канал отрисовки рендерера (самый дешёвый).

Если `about_point` не задан, используется центр объекта; `about_edge` позволяет краю ограничивающего прямоугольника выступать в роли центра вращения (например, `about_edge=UP`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, который поворачивается |
| `angle` | `float` | `PI` | угол поворота (радианы). **принимает** значения в радианах, такие как `PI`, `2*PI/3`, `90 * DEGREES` |
| `axis` | `Vector3DLike` | `OUT` | ось вращения (в 2D это ось z). Уже реализовано (завершено 2026-10-16, тест `tests/test_gap_transform_motion.py`): при оси, параллельной ±z, используется скалярный канал отрисовки и угол меняет знак в зависимости от знака оси (`axis=IN` вращает в другую сторону, что раньше вообще ничего не делало); другие оси проходят покадровый 3D-поворот Родрига (в 2D-сцене это проявляется как перспективное сжатие, в 3D-сцене — как полный поворот). **Примечание по использованию**: `axis` по сути является 3D-параметром, поэтому его изменение в 2D обычно не даёт видимого эффекта (при параллельности z он эквивалентен зеркальному отражению/обращению) |
| `about_point` | `Point3DLike \| None` | `None` | центр вращения; `None` использует `mobject.get_center()`; **принимает** координатную точку |
| `about_edge` | `Vector3DLike \| None` | `None` | если `about_point` равен `None`, край ограничивающего прямоугольника может заменить центр (например, `UP`). Уже реализовано (завершено 2026-10-16): приоритет `about_point` > `about_edge` (берётся `get_critical_point(about_edge)`) > если ни один не задан, сохраняется центр самого объекта по умолчанию |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time`, `rate_func`…). RTM-реализация `Rotate` не является подклассом `Transform`, поэтому два kwargs `path_arc`/`path_func` по-прежнему проглатываются в `Rotate` — дуговой путь требует использования `Transform` (см. [Ядро Transform](../Преобразования/01-Ядро-Transform-превращение-A-в-B.md)) |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы воспроизвести).

#### Пример: поворот на 120° вокруг оранжевой неподвижной точки

Оранжевая точка — центр вращения; синий квадрат совершает вокруг неё оборот на 120°; `rate_func=smooth` обеспечивает плавное ускорение и замедление.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись с сигнатурой
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # центр вращения
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # синий квадрат
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # плавно показать подпись и фигуры
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # параметр "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # параметр "run_time / rate_func"
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: RTM-реализация `Rotate` при явно заданном `about_point` **запекает настоящий поворот на каждом кадре** — каждая точка синего квадрата облетает оранжевую точку на 120°; только если `about_point` не задан, происходит возврат к вращению вокруг центра самого объекта.

Поворот на 120° занимает 1,6 секунды, а `rate_func=smooth` обеспечивает плавное ускорение и замедление.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> Примечание:
>
> - `Rotate` поворачивает к **интерполированному конечному состоянию**; но RTM-версия при явно заданных `about_point`/`about_edge` (как в примере) **запекает настоящий поворот/орбиту на каждом кадре**, поэтому конечное состояние совпадает с CE точка в точку. Только когда вращение идёт вокруг центра самого объекта с осью, параллельной z, используется скалярный канал рендерера.
> - `axis`/`about_edge` уже реализованы на стороне RTM (отмечено в таблице параметров, тест `tests/test_gap_transform_motion.py`). В 2D `axis` даёт видимый эффект только при параллельности ±z (`axis=IN` вращает в другую сторону); для непрерывного вращения, которое «действительно поворачивает каждый кадр», см. два примера `Rotating` ниже.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

Наследует `Rotating(Animation)` (**не** подкласс `Rotate` и не подкласс `Transform`) из `real_time_manim/animations/rotating.py`. Это анимация **непрерывного вращения**: каждый кадр объект сбрасывается в начальное состояние, а затем поворачивается на `rate_func(alpha)*angle` (при явном `about_point`/`about_edge` или оси, отличной от z, на каждом кадре запекается настоящий 3D-поворот / поворот вокруг опорной точки).

Поэтому оно «действительно вращает» и не искажается из-за интерполяции. По умолчанию за 5 секунд совершается полный оборот с постоянной скоростью, что подходит для шестерёнок, стрелок часов и 3D-объектов.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект, который поворачивается |
| `angle` | `float` | `TAU` | общий угол поворота (радианы). **принимает** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | по умолчанию в сигнатуре RTM-реализации — **`None`** (семантически эквивалентно `OUT`: `_is_3d_axis()` трактует `None` как не-3D-ось, а `interpolate` обрабатывает его как `OUT`); **в сигнатуре ManimCE по умолчанию указано `OUT`** — ведут себя одинаково, различается только написание значения по умолчанию. **принимает** `OUT` (вперёд) и `IN` (обратное вращение в 2D-кадре) |
| `about_point` | `Point3DLike \| None` | `None` | центр вращения; `None` использует центр объекта. Передача явного значения запекает настоящую орбиту на каждом кадре |
| `about_edge` | `Vector3DLike \| None` | `None` | если `about_point` равен `None`, край ограничивающего прямоугольника выступает в роли опорной точки (например, `UP` = верхний край как шарнир) |
| `run_time` | `float` | `5` | общая длительность (секунды) |
| `rate_func` | `Callable` | `linear` | функция прогресса. **принимает** `linear` (постоянная скорость), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | общие параметры `Animation`. Не подкласс `Transform`, поэтому `path_arc`/`path_func` проглатываются и ничего не делают |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы воспроизвести).

#### Пример: axis=IN меняет направление вращения в 2D-кадре

Золотая стрелка непрерывно поворачивается на 180° с помощью `Rotating`, а `axis=IN` меняет направление вращения в 2D-кадре.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись с сигнатурой
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # золотая стрелка
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # плавно показать подпись и стрелку
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # параметр "angle / axis=IN" (обратное вращение в 2D-кадре)
                          run_time=2.3, rate_func=linear))       # параметр "run_time / rate_func"
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: `Rotating` каждый кадр сбрасывает объект в начальное состояние, а затем поворачивает его на `rate_func(alpha)*angle`, поэтому оно «действительно вращает» и не искажается из-за интерполяции; `linear` — постоянная скорость. При том же `angle=180*DEGREES` переключение `axis` со значения по умолчанию `OUT` на `IN` меняет направление вращения в 2D-кадре.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### Пример: about_edge переворачивает на 90° с верхним краем в роли шарнира

Бирюзовый треугольник переворачивается на 90° вокруг своего верхнего края как шарнира.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись с сигнатурой
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # бирюзовый треугольник
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # плавно показать подпись и треугольник
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # параметр "about_edge=UP" (верхний край как шарнир)
                          run_time=2.5, rate_func=rush_into))       # параметр "run_time / rate_func"
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: `about_edge=UP` при незаданном `about_point` использует верхний край ограничивающего прямоугольника как опорную точку — треугольник перекидывается, как шарнирно подвешенный за верхний край; `rate_func=rush_into` сначала медленный, затем быстрый, с чётким завершением.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

Не продемонстрировано: `axis` / `about_edge` у `Rotate` — уже реализованы (завершено 2026-10-16, тест `tests/test_gap_transform_motion.py` покрывает обратное вращение при `axis=IN`, приоритет опорной точки `about_edge` и 3D-путь Родрига для осей, отличных от z), но на этой странице пока нет отдельного клипа. Одноимённые параметры `Rotating` показаны в двух примерах выше.

---

См. также: [Вдоль пути и гомотопия](02-Движение-по-пути-и-гомотопия-MoveAlongPath-Homotopy.md) · [Ожидание, темп и скорость](../Ожидание-и-rate/01-Ожидание-rate-и-скорость-Wait-ChangeSpeed-Animation.md) · [Масштабирование, вращение и растяжение (методы Mobject)](../../02-Mobject/04-Масштабирование-вращение-и-растяжение.md)
