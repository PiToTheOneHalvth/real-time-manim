# Измерение: чтение размеров и позиций

Чтение размеров ограничивающего прямоугольника и координат различных критических точек — основа размещения, выравнивания и написания updater'ов. Все они представляют собой запросы только для чтения (кроме трёх свойств вроде `width`) и не изменяют состояние объекта.

## Параметры

### width / height / depth (свойства, чтение/запись)

```python
mob.width / mob.height / mob.depth -> float
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (чтение) | `float` | — | возвращает ширину / высоту / глубину ограничивающего прямоугольника; `depth` равно `0` для плоского объекта |
| (присваивание) | `float` | — | присваивание эквивалентно `scale_to_fit_width(...)` и т. п. — **равномерному** масштабированию до целевого размера; оператор ничего не возвращает |

> **Возвращает**: при чтении — `float`. Для «ширина становится x без искажений» используйте `stretch_to_fit_width` (см. [04b-Scaling-Rotation-and-Stretching-Advanced](04b-Scaling-Rotation-and-Stretching-Advanced.md)).

#### Пример: чтение и присваивание

Прямоугольник 4×2: сначала печатаются три размера, затем `width` присваивается 2.0 (высота равномерно масштабируется до 1.0), затем `height` присваивается 3.0 (ширина равномерно масштабируется до 6.0).

```python
from real_time_manim import Scene, Rectangle, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # прямоугольник 4×2
        self.add(rect)   # добавить его в сцену
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=0.6)   # присваивание "width" = равномерное масштабирование
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: высота тоже масштабируется равномерно
        win.play(rect.animate.set(height=3.0), run_time=0.6)   # присваивание "height": равномерное увеличение
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(0.4))   # пауза 0.4с
        win.close()   # закрыть окно RTM
```

Что делает этот код: на экране появляется прямоугольник 4×2, сначала печатается `width=4.0 height=2.0 depth=0.0`; проигрывание `set(width=2.0)` делает ширину равной 2 — обратите внимание, что высота масштабируется **равномерно** до 1.0, так что соотношение сторон не меняется; затем проигрывание `set(height=3.0)` увеличивает ширину вместе с ней до 6.0. Две строки в консоли — доказательство того, что «присваивание — это равномерное масштабирование».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> Примечание: присваивание свойства — это **равномерное** масштабирование (внутри оно проходит через `scale_to_fit_*`); чтобы расширить только в ширину, не меняя высоту, используйте `stretch_to_fit_width` или `stretch`. Чтение всегда даёт размер ограничивающего прямоугольника — `Text` тоже учитывает межстрочный интервал, так что будьте внимательны при плотной компоновке.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right такой же формы
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (все не принимают аргументов) | — | — | — |

> **Возвращает**: `np.ndarray` формы `(3,)`. Координаты центра ограничивающего прямоугольника и четырёх середин его сторон соответственно; в паре с `next_to(..., UP, buff=0)` — для плотного прилегания.

#### Пример: отметка центра и четырёх середин сторон

Квадрат 2.4 на 2.4; пять красных точек отмечают `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`, а координаты также печатаются.

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    BLUE, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # квадрат 2.4 на 2.4
        self.add(sq)   # добавить его в сцену
        marks = VGroup()   # маркеры критических точек
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # центр и четыре середины сторон
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # поставить красную точку на критическую точку
            print(name, "=", p.round(2))   # напечатать координату для проверки
        self.add(marks)   # добавить маркеры в сцену
        win.play(FadeIn(marks), run_time=0.5)   # проявить пять красных точек
        win.play(Wait(0.5))   # пауза 0.5с
        win.close()   # закрыть окно RTM
```

Что делает этот код: на каждой из пяти критических точек квадрата 2.4 на 2.4 — в середине, середине верхней стороны, середине нижней стороны, середине левой стороны и середине правой стороны — ставится красная точка, так что сразу видно, какую позицию возвращает каждый метод; в консоль также печатаются координаты (например, `top = [0. 1.2 0.]`), подтверждая рамку.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> Примечание: это середины сторон **ограничивающего прямоугольника**, а не точки на контуре фигуры — для окружности `get_top()` — точка касания в самом верху, что нормально, но для наклонной линии `get_left()` — это середина левой стороны прямоугольника, а не левый конец линии (для концов используйте `get_start` / `get_end`, см. [11b-Misc-APIs](11b-Misc-APIs.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z такой же формы
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `direction` | vector | `ORIGIN` (обязателен для `get_corner` и т. п.) | **знаки** компонентов выбирают критическую точку (нулевой компонент даёт среднее значение), например `UR`=правый верхний угол, `DOWN`=середина нижней стороны |
| `dim` | `int` | — | **только** `0`=x, `1`=y, `2`=z (только для `get_coord`) |

> **Возвращает**: `get_x` / `get_y` / `get_z` / `get_coord` возвращают `float`; последние три возвращают `np.ndarray`. `get_corner` / `get_edge_center` — семантические псевдонимы `get_critical_point` (та же реализация); `get_coord` — общая версия `get_x` / `get_y` / `get_z`. Однокомпонентные чтения вроде `get_x()` — самые частые при написании updater'ов.

#### Пример: чтение отдельных координат и угловых точек

Квадрат, сдвинутый вправо на 1.5: печатает `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord`, затем ставит красные точки в `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)`.

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    GREEN, RED, UR, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # квадрат, сдвинутый вправо на 1.5
        self.add(sq)   # добавить его в сцену
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # x угла UR
        marks = VGroup()   # маркеры критических точек
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # угол / середина стороны / общая критическая точка
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # поставить красную точку на критическую точку
            print(name, "=", p.round(2))   # напечатать координату для проверки
        self.add(marks)   # добавить маркеры в сцену
        win.play(FadeIn(marks), run_time=0.5)   # проявить красные точки
        win.play(Wait(0.4))   # пауза 0.4с
        win.close()   # закрыть окно RTM
```

Что делает этот код: квадрат со стороной 2 сдвинут вправо на 1.5, поэтому его центр находится при x=1.5, а левый край — при x=0.5 — `get_x()` без аргументов читает центр, `get_x(direction=LEFT)` читает левый край, что в точности является обратным чтением для `set_x(..., direction=...)`. Затем три красные точки попадают в правый верхний угол, середину нижней стороны и середину левой стороны, причём `get_corner` / `get_edge_center` / `get_critical_point` — каждая на своём месте; `get_coord(0, UR)` эквивалентно `get_x(UR)`, напечатано для проверки.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> Примечание: `direction` смотрит только на знак, а не на величину; `UR` и `UP + RIGHT` — одно и то же; `get_critical_point` — нижележащая общая версия, а `get_corner` / `get_edge_center` — просто запоминающиеся псевдонимы без разницы в производительности. `get_z` всегда равно 0 для плоских объектов и полезно только в 3D-сцене.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `dim` | `int` | — | **только** `0` ширина, `1` высота, `2` глубина |

> **Возвращает**: `length_over_dim` возвращает длину вдоль данного измерения (нижележащая реализация `width` / `height`), а `0` для пустого объекта; `get_all_points` возвращает массив формы `(N, 3)` — вершины собственные и **всех потомков**, объединённые в порядке обхода в глубину, возможно с дубликатами.

#### Пример: длины измерений и облако точек

Окружность радиуса 1.2: печатаются три длины измерений (2.4 / 2.4 / 0.0), затем на каждой из 32 вершин `get_all_points()` ставится маленькая красная точка — распределение управляющих точек Безье видно отчётливо.

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    YELLOW, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        circ = Circle(radius=1.2, color=YELLOW)   # окружность радиуса 1.2
        self.add(circ)   # добавить её в сцену
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # все вершины собственные и всех потомков
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.03).move_to(p) for p in pts])   # маленькая красная точка на каждой вершине
        self.add(cloud)   # добавить облако точек в сцену
        win.play(FadeIn(cloud), run_time=0.6)   # проявить облако точек: управляющие точки Безье
        win.play(Wait(0.4))   # пауза 0.4с
        win.close()   # закрыть окно RTM
```

Что делает этот код: для окружности радиуса 1.2 `length_over_dim` по трём измерениям даёт ширину 2.4, высоту 2.4, глубину 0.0 (плоский объект); `get_all_points()` извлекает все 32 управляющие точки Безье окружности (форма `(32, 3)`), и на каждой ставится маленькая красная точка — на экране видно, что опорные точки ложатся на окружность, а ручки лежат чуть снаружи неё, — вот что на самом деле означают «вершины».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> Примечание: `get_all_points` объединяет вершины **всего семейного дерева** (включая потомков), поэтому N сильно растёт при глубокой вложенности объектов; если вам нужен только размер, используйте `width` / `length_over_dim`, а не вычисляйте ограничивающий прямоугольник из массива. Управляющие точки ≠ точки на обводке; чтобы получить положение на кривой, используйте `point_from_proportion` (см. [11b-Misc-APIs](11b-Misc-APIs.md)).

### Центр масс, семейство граничных точек и низкоуровневая статистика

```python
def get_center_of_mass() -> Point3D   # среднее вершин
def get_midpoint() -> Point3D          # точка на 50% пути
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # центр грани OUT / IN в 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `direction` | vector | — | только для `get_boundary_point`: самая дальняя вершина вдоль направления |
| `array_attr` | `str` | — | строка с именем атрибута, например `"points"`, объединяющая этот массив по семейному дереву |
| `points` | массив точек или `None` | `None` | набор точек для использования; `None` — использовать собственные точки |
| `dim` | `int` | `0` | измерение |
| `key` | `int` | `0` | `1` максимум, `-1` минимум, `0` медиана |
| `reduce_func` | callable | — | функция свёртки, например `max` |

> **Возвращает**: первые несколько возвращают `np.ndarray` (`get_midpoint` равен `point_from_proportion(0.5)`); `get_points_defining_boundary` по умолчанию совпадает с `get_all_points` в базовом классе, а семейство `VMobject` берёт только точки контура (для окружности 16 против 32 в сумме); `get_extremum_along_dim` / `reduce_across_dimension` возвращают `float` (`None` для пустого объекта). **Большинству пользователей никогда не нужно вызывать их напрямую** (`get_top` / `length_over_dim` уже оборачивают их).

#### Пример: центр масс, граничные точки и статистика

Окружность радиуса 1.4: пять красных точек отмечают среднее вершин, середину пути, самую дальнюю точку в направлении UR, зенит и опорную точку сортировки; затем в консоль печатаются значения `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary`.

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    BLUE, RED, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        c = Circle(radius=1.4, color=BLUE)   # окружность радиуса 1.4
        self.add(c)   # добавить её в сцену
        marks = VGroup()   # маркеры критических точек
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # центр масс и семейство граничных точек (зенит плоского объекта попадает в центр)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # поставить красную точку на критическую точку
            print(name, "=", p.round(2))   # напечатать координату для проверки
        self.add(marks)   # добавить маркеры в сцену
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # самый правый / самый левый x
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # свёртка max по x
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # объединение вершин семейства
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # точки контура
        win.play(FadeIn(marks), run_time=0.5)   # проявить красные точки
        win.play(Wait(0.4))   # пауза 0.4с
        win.close()   # закрыть окно RTM
```

Что делает этот код: на окружность радиуса 1.4 ставятся пять красных точек — `get_center_of_mass` (среднее вершин, попадает в центр окружности), `get_midpoint` (точка на 50% пути, попадает на **окружность**, отличается от предыдущей!), `get_boundary_point(UR)` (самая дальняя вершина в направлении UR), `get_zenith` (у плоского объекта нет z-толщины, поэтому попадает в центр) и `get_z_index_reference_point` (опорная точка сортировки, тоже центр). Затем консоль печатает четыре низкоуровневых статистики: самый правый/самый левый x, максимум, свёрнутый по x, форму объединения семейства для массива `points` (32, 3) и форму точек контура (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> Примечание:
>
> - `get_center_of_mass` — это **среднее вершин**, а `get_midpoint` — **середина пути**; для окружности одна находится в центре, а другая на окружности, так что не путайте их.
> - `get_zenith` / `get_nadir` имеют смысл только для 3D-объектов.
> - `get_extremum_along_dim` / `reduce_across_dimension` — это то, что лежит в основе таких методов, как `get_top`; для пустого объекта они возвращают `None`, а не 0, поэтому перед использованием в арифметике проверяйте на пустоту.

---

См. также: [Positioning](02-Positioning.md) · [Updaters](08-Updaters.md)