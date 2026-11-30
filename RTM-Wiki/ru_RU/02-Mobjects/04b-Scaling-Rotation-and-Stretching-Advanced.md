# Масштабирование, вращение и растяжение (продвинутый уровень)

Подгонка под целевой размер и пользовательские преобразования для каждой точки — задайте размер mobject по метрике, например «width = 7», или примените собственное отображение к каждой вершине. Все методы ниже возвращают `self`.

## Параметры

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `length` | `float` | — | целевая длина |
| `dim` | `int` | — | **только** `0`=ширина, `1`=высота, `2`=глубина |
| `stretch` | `bool` | `False` | `False` масштабирует пропорционально этой длине; `True` растягивает только это измерение до этой длины (искажает) |
| `**kwargs` | `Any` | — | передаются в нижележащие `scale` / `stretch` (например, `about_point=`) |

> **Возвращает**: self. Это общая точка входа для «**длины одного измерения**» — шесть методов `scale_to_fit_*` / `stretch_to_fit_*` являются лишь синтаксическим сахаром для него.

#### Пример: `rescale_to_fit` — пропорционально или с растяжением

Квадрат 1×1 сначала получает ширину 4 (`stretch=False`, пропорционально, поэтому высота тоже становится 4), затем его высота принудительно устанавливается в 1 (`stretch=True`, ширина остаётся 4).

```python
from real_time_manim import Scene, Square, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #квадрат 1×1
        self.add(sq)   #добавить в сцену
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=0.6)   #установить ширину 4.0: stretch=False, пропорционально
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=0.6)   #принудительно задать высоту 1.0: сжать только это измерение
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(0.4))   #подождать 0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: квадрат 1×1 сначала вызывает `rescale_to_fit(4.0, 0)` — `dim=0` означает целевую ширину 4, а `stretch=False`, поэтому масштабирование пропорциональное, превращающее квадрат в большой квадрат 4×4 (консоль `4.0 4.0`); затем `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` задаёт целевую высоту 1, `stretch=True` сжимает только это измерение, давая плоскую полосу 4×1 (консоль `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> Примечание: при `stretch=False` (по умолчанию) масштабирование пропорционально вдоль этого измерения, а два других следуют за ним; `dim=2` (глубина) не влияет на плоские объекты и используется только в 3D. Для повседневного «сделать ширину 5» удобнее напрямую написать `stretch_to_fit_width(5)` или `scale_to_fit_width(5)` — см. следующий раздел.

### scale_to_fit_* / stretch_to_fit_* (шесть методов)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | целевой размер |
| `**kwargs` | `Any` | — | передаются дальше (например, `about_point=`) |

> **Возвращает**: self. **`scale_*` сохраняет соотношение сторон** (эквивалентно `rescale_to_fit(..., stretch=False)`), а **`stretch_*` искажает** (изменяет только это измерение, эквивалентно `stretch=True`). `*_depth` — безопасная пустая операция для 2D-объектов.

#### Пример: `scale_to_fit` против `stretch_to_fit`

Два прямоугольника 1×1: левый использует `scale_to_fit_*` (пропорционально; второй вызов отменяет первый и возвращает к 1×1), правый использует `stretch_to_fit_*` (с искажением; в итоге 3×1).

```python
from real_time_manim import Scene, Rectangle, \
    BLUE, RED, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #слева: пара, сохраняющая соотношение сторон
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #справа: пара, которая искажает
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #добавить в сцену
        win.play(a.animate.scale_to_fit_width(3.0), run_time=0.6)   #пропорционально: ширина 3 делает высоту тоже 3
        a.scale_to_fit_height(1.0)   #пропорционально: высота 1 возвращает ширину к 1
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=0.6)   #растянуть только ширину, высота без изменений
        b.stretch_to_fit_height(1.0)   #сжать только высоту
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(0.4))   #подождать 0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: два прямоугольника 1×1 рядом проходят через одинаковые два вызова «подгонки под размер» для сравнения. Синий слева использует `scale_to_fit_*`: установка ширины 3 делает его 3×3, потому что **соотношение сторон сохраняется**, а затем установка высоты 1 сжимает всё обратно до 1×1; красный справа использует `stretch_to_fit_*`: установка ширины 3 растягивает только ширину (плоская полоса 3×1), а установка высоты 1 оставляет его как было. Консоль выводит `1.0 1.0` и `3.0 1.0` — один сохраняет пропорции, другой сохраняет одно измерение.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> Примечание: **названия двух семейств отличаются одной буквой**, и опечатка исказит ваш объект: используйте `scale_to_fit_*`, чтобы сохранить форму, и `stretch_to_fit_*`, чтобы точно управлять одним измерением. `*_depth` безопасен для 2D-объектов (`length_over_dim(2)` равно 0, поэтому деления на ноль нет — проверенная пустая операция).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | передаются в `rotate` (например, `about_point=`) |

> **Возвращает**: self. Эквивалентно `rotate(TAU / 14, RIGHT + UP, **kwargs)` — поворот на 360°/14 ≈ 25,7° вокруг диагональной оси, «естественный угол отображения» для 3D-объектов.

#### Пример: придание позы с помощью `pose_at_angle`

Треугольник, повёрнутый на 25,7° вокруг диагональной оси (его ограничивающий прямоугольник уменьшается после косой проекции); серый треугольник справа остаётся на месте для сравнения.

```python
from real_time_manim import Scene, Triangle, \
    YELLOW, GREY, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #треугольник, которому придаём позу
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #эталон без позы
        self.add(tri, flat)   #добавить в сцену
        print("before pose: width =", round(tri.width, 2))   #ширина до придания позы
        win.play(tri.animate.pose_at_angle(), run_time=0.7)   #эквивалентно rotate(TAU/14, RIGHT + UP)
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #меньше после косой проекции
        win.play(Wait(0.4))   #подождать 0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: жёлтый треугольник проигрывает `pose_at_angle()` — поворот на 25,7° вокруг диагональной оси `RIGHT + UP`, который наклоняет объект и на 2D-канве выглядит как косое сжатие; консоль выводит ширину, уменьшающуюся с 2.08 до 1.98. Серый треугольник справа остаётся как есть для сравнения, и разница между двумя контурами на экране — ровно этот угол.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> Примечание: название немного вводит в заблуждение — метод «хорошо выглядит только при 3D-ракурсе». На 2D-канве он просто косо сжимает объект; его настоящее предназначение — задавать 3D-объектам, таким как кубы и сферы, угол по умолчанию. Ось — `RIGHT + UP` (диагональ вправо-вверх), а угол фиксирован как `TAU / 14`; чтобы изменить угол, используйте `rotate` напрямую.

### apply_function / apply_matrix / apply_complex_function (и два варианта для позиции)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | вызываемый объект | — | отображение точка-в-точку `f(point) -> point` (`apply_matrix` принимает матрицу; `apply_complex_function` рассматривает `(x, y)` как комплексное число) |
| `about_point` | point или `None` (ключевой аргумент) | `None` | опорная точка преобразования; если не указана, по умолчанию используется **начало координат**. В чистом ManimCE 0.21 `VMobject.apply_function` / `apply_complex_function` **молча игнорируют** её (ошибка вышестоящего проекта); внутри процесса RTM она **учитывается** (встроенная копия передаёт её, плюс патч времени выполнения в `homotopy.py` — см. примечание). Все примеры деформируют относительно начала координат, чтобы покадрово сравниваться с непатченным CE |
| `about_edge` | vector или `None` (ключевой аргумент) | `None` | опорный край преобразования |

> **Возвращает**: self. Первые три действуют на **каждую вершину** (настоящая деформация); последние два перемещают только **центры** (`apply_function_to_position` перемещает собственный центр mobject, `apply_function_to_submobject_positions` перемещает центр каждого submobject) и не меняют форму.

#### Пример: пять преобразований точек / позиций

Три круга по очереди демонстрируют сдвиг по точкам (`apply_function`), матричный сдвиг (`apply_matrix`) и комплексное отображение (`apply_complex_function`) — **все деформируют относительно начала координат**, а затем перемещаются; две точки ниже демонстрируют два варианта для позиции, которые перемещают только центр.

```python
import numpy as np

from real_time_manim import Scene, Circle, Dot, VGroup, \
    BLUE, RED, GREEN, YELLOW, TEAL, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #первый круг: сначала деформируем в начале координат
        self.add(c1)   #добавить в сцену
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=0.6)   #отображение по точкам: y растёт с x = сдвиг
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.4)   #после деформации переместить в верхний левый угол
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #второй круг: тоже сначала в начале координат
        self.add(c2)   #добавить в сцену
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=0.6)   #линейное преобразование: сдвиг
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.4)   #после деформации переместить в верхний центр
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #третий круг: тоже сначала в начале координат
        self.add(c3)   #добавить в сцену
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=0.6)   #комплексное отображение: круг становится формой фасолины
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.4)   #после деформации переместить в верхний правый угол
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #точка, у которой перемещается только центр
        self.add(d1)   #добавить в сцену
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=0.5)   #переместить только её собственный центр
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #два submobject
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #добавить в сцену
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=0.5)   #сдвинуть центр каждого submobject на его собственную величину
        win.play(Wait(0.4))   #подождать 0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: все три круга **сначала деформируются в начале координат, затем перемещаются** — `apply_function` синего круга поднимает y каждой точки на её x (круг скашивается в сдвиг), `apply_matrix` красного круга выполняет сдвиг матрицей 3×3 (тот же скос, записанный более математически), а `apply_complex_function` зелёного круга рассматривает `(x, y)` как комплексное число и применяет отображение `0.5·e^{z}` (круг становится формой фасолины); затем каждый одним `move_to` размещается в верхнем левом углу / верхнем центре / верхнем правом углу. В нижнем ряду `apply_function_to_position` жёлтой точки перемещает только её собственный центр (у точки нет формы для деформации), а пара бирюзовых точек использует `apply_function_to_submobject_positions`, чтобы поднять центр каждого submobject на 0.8, сохраняя расстояние между ними.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> Примечание: **ошибка вышестоящего проекта в чистом ManimCE 0.21; исправлена на стороне RTM**.
>
> Реализация `VMobject.apply_function` отбрасывает `about_point` / `about_edge` (внутри она вызывает только `super.apply_function(function)`), поэтому **в чистом CE** `apply_function` и `apply_complex_function` для векторных объектов, таких как `Circle` / `Square` / `Text`, **не дают эффекта, даже если передать `about_point`** — они всегда используют начало координат (в тестах объект полностью улетает); `apply_matrix` и `apply_points_function_about_point` не затронуты и нормально учитывают опорную точку.
>
> **В процессе RTM это не так**: встроенная копия `real_time_manim/manim/mobject/types/vectorized_mobject.py` уже передаёт опорную точку в `super`, а идемпотентный патч времени выполнения в `animations/homotopy.py` также исправляет случай, когда **сначала был импортирован внешний manim**, поэтому под RTM `apply_function(about_point=)` учитывается. Примеры сохраняют обходной приём «**переместить объект в начало координат, затем деформировать**» только чтобы покадрово сравниваться с непатченным CE.
>
> Две функции «позиции» меняют центр **мгновенно**; переход вы получите только в сочетании с `.animate`. Они не меняют форму — чтобы изменить форму, используйте первые три.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | вызываемый объект | — | функция, обрабатывающая **массив точек** целиком: `f(points) -> points`, где `points` имеет форму `(N, 3)` |
| `about_point` | point или `None` | `None` | опорная точка преобразования |
| `about_edge` | vector или `None` | `None` | опорный край преобразования |

> **Возвращает**: self. Внутри выполняются три шага — «перенести к опорной точке → применить `func` → перенести обратно» — и это **общая основа** почти всех геометрических преобразований, таких как `scale` / `rotate` / `stretch`. В повседневной работе достаточно `scale` / `rotate`; обращайтесь к нему напрямую, только если нужно изменить сразу целый блок точек.

#### Пример: обработка массива точек целиком

Горизонтальная линия сначала умножает свой массив точек на 1.6 относительно собственного центра (увеличивая всё целиком), затем перемещает всё вниз на 1.4.

```python
import numpy as np

from real_time_manim import Scene, Line, \
    BLUE, UP, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #горизонтальный отрезок
        ln.shift(UP * 1.5)
        self.add(ln)   #добавить в сцену
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=0.6)   #обработать точки целиком: масштаб 1.6 относительно центра
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=0.6)   #массовый перенос: сдвинуть всё вниз
        win.play(Wait(0.4))   #подождать 0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: горизонтальная линия сначала вызывает `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` — умножение **всего массива точек** (формы `(N, 3)`) на 1.6; поскольку опорная точка — собственный центр линии, эффект представляет собой пропорциональное масштабирование относительно этого центра. Второй вызов передаёт `lambda pts: pts + [0, -1.4, 0]`, чтобы сдвинуть весь блок точек вниз на 1.4 (перенос не зависит от опорной точки). `func` получает весь массив сразу, вычисляя все точки за один проход — быстрее, чем цикл по каждой точке с `f(point)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> Примечание: `func` принимает и возвращает массив `(N, 3)` и **должна возвращать ту же форму**; изменение числа точек искажает рендеринг. Его отличие от `apply_function` — «весь блок точек сразу» против «обратного вызова для каждой точки»: первый удобнее для масштабирования/переноса всего объекта, второй — для вычислений от позиции каждой точки. Для «пользовательского преобразования» сначала предпочтите готовые методы `scale` / `stretch`.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `count` | `int` | — | сколько раз повторяется последовательность вершин (только `repeat`) |

> **Возвращает**: self. `repeat(n)` копирует последовательность вершин n раз как есть — **внешний вид не меняется**, а количество точек удваивается, что может сделать некоторые анимации перехода плавнее; `reverse_points()` меняет местами начало и конец пути (обычно внешний вид тоже не меняется, но `get_start` / `point_from_proportion` меняются на противоположные). Оба действуют на всё дерево объектов.

#### Пример: `reverse_points` меняет направление, `repeat` удваивает количество точек

Незамкнутая дуга: красная точка отмечает точку 25% пути, и после `reverse_points()` она перескакивает на другой конец дуги, поскольку направление меняется; затем `repeat(2)` увеличивает количество точек с 32 до 64.

```python
from real_time_manim import Scene, Arc, Dot, \
    YELLOW, RED, TAU
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #незамкнутая дуга: начало и конец явно различаются
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #маркер в точке 25% пути
        self.add(arc, mark)   #добавить в сцену
        arc.reverse_points()   #обратить направление пути: начало и конец меняются местами (внешний вид дуги не меняется)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=0.5)   #точка 25% перескакивает на другой конец вместе с направлением
        print("points before repeat =", len(arc.points))   #количество точек после обращения
        arc.repeat(2)   #повторить последовательность вершин дважды: внешний вид не меняется
        print("points after repeat =", len(arc.points))   #удвоено
        win.play(Wait(0.5))   #подождать 0.5 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: на жёлтой дуге 252° красная точка отмечает позицию «25% пути от начала» (верхняя правая часть дуги). `reverse_points()` меняет местами начало и конец пути — форма дуги совсем не меняется, но «25%» теперь отсчитываются от **нового начала** (старого конца), поэтому красная точка перескакивает в нижнюю левую часть дуги: визуальное доказательство смены направления. Затем `repeat(2)` вставляет последовательность вершин ещё раз как есть, дуга выглядит идентично, а консоль выводит количество точек, меняющееся с 32 до 64.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> Примечание: `repeat` / `reverse_points` меняют **последовательность точек**, а не внешний вид, поэтому не ожидайте изменения картинки (примеры проверяют это, выводя количество точек и позицию точки). После обращения `get_start()` / `get_end()` меняются местами, а `point_from_proportion` / `proportion_from_point`, которые зависят от направления пути, вычисляются вдоль нового направления; после `repeat` смысл доли, передаваемой в `point_from_proportion`, тоже меняется (путь теперь удвоен), поэтому помните, что старые доли больше нельзя использовать как привязки.

---

См. также: [Масштабирование, вращение и растяжение](04-Scaling-Rotation-and-Stretching.md) | [Измерение](03-Measurement.md)