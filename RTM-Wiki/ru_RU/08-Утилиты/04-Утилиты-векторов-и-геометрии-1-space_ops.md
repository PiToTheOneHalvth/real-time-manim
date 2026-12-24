# Утилиты векторов и геометрии (1): space_ops

`utils/space_ops.py` предоставляет геометрические утилиты для поворота векторов, углов, нормализации, центроидов, взаимного преобразования с комплексными числами и многого другого; всё доступно через `from manim import ...`. RTM напрямую переиспользует реализацию manim с побитово идентичными вычислениями numpy.

Три примера на этой странице демонстрируют поворот вектора вокруг оси, угол и центроид, а также площадь по формуле шнурков для вершин правильного многоугольника; все они отрендерены в RTM. Остальные функции собраны в сводной таблице во второй половине страницы.

## Ловушки в именах (прочитайте в первую очередь)

В исходном коде **отсутствуют** следующие имена, распространённые в других форках/руководствах Manim — не вызывайте их напрямую:

| Может встречаться в руководствах | Правильная форма в этой версии (0.21.0) |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | соберите сами: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` — метод 2D-объекта `Line` |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — поворот вектора вокруг оси

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

Поворачивает вектор на `angle` радиан вокруг `axis`, возвращая новый вектор (исходный не изменяется); самый частый инструмент для «вычисления новой позиции по углу», например `rotate_vector(RIGHT, TAU/8)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | обязательный | вектор для поворота (2D автоматически дополняется z=0; >3 измерений вызывает `ValueError`) |
| `angle` | `float` | обязательный | угол поворота (радианы, против часовой стрелки — положительный) |
| `axis` | `Vector3DLike` | `OUT` | ось поворота |

> **Возвращает**: `Vector3D` (`np.ndarray`).

#### Пример: один и тот же вектор, повёрнутый на 45° и 90°

Начиная с `RIGHT`, рисуется серая стрелка; `rotate_vector(RIGHT, PI / 4)` даёт жёлтую стрелку на 45°, а `rotate_vector(RIGHT, PI / 2)` — зелёную стрелку на 90° (попадающую точно в `UP`), при этом две дуги отмечают углы поворота.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #выводим заголовок

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #начало координат
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #базовый вектор: сам RIGHT
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #сначала рисуем базовую стрелку

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #поворот на 45° против часовой стрелки вокруг оси по умолчанию OUT
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #дуга от 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #результат поворота на 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #поворот на 90°: RIGHT становится точно UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #дуга от 0 → 90° (больший размах)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #результат поворота на 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #нижнее примечание: исходный вектор не изменяется
        win.play(FadeIn(note), run_time=0.8)   #примечание появляется
        win.play(Wait(1.6))   #ждём 1.6 с
        win.close()   #закрываем окно RTM
```

Что делает этот код: серая стрелка `RIGHT` — это неповёрнутый вектор, жёлтая — результат на 45°, зелёная — результат на 90° (`RIGHT`, повёрнутый на 90°, становится точно `UP`, направленным строго вверх). Две дуги имеют разные радиусы и не перекрываются, что наглядно показывает: `angle` измеряется против часовой стрелки вокруг оси `OUT`, нормальной к экрану; после поворота исходный `RIGHT` не затронут — функция возвращает **новый** вектор.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> Примечание:
>
> - `angle` задаётся в **радианах**, а не в градусах (`45°` — это `PI / 4` или `45 * DEGREES`).
> - Чтобы повернуть «вокруг произвольной оси», передайте третий аргумент `axis`; в 3D чаще всего используются `X_AXIS` / `Y_AXIS`.
> - Для матричной формы используйте `rotation_matrix(angle, axis)`.

## Угол, полярный угол и центр: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| Сигнатура | Значение |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | угол между двумя векторами, **всегда в `[0, π]`** (формула половинного угла через arctan2, численно устойчива) |
| `angle_of_vector(vector) -> float` | полярный угол вектора, спроецированного на плоскость xy (`atan2`, `(-π, π]`); также принимает набор точек `(2, n)` и возвращает массив углов по каждой точке |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | арифметическое среднее точек (центроид с равными весами) |
| `midpoint(point1, point2)` | середина двух точек (сахар для `center_of_mass([p1, p2])`) |

#### Пример: угол между двумя векторами и центроид неправильного четырёхугольника

Справа рисуются два вектора — красный и синий — и `angle_between_vectors` измеряет угол между ними, отмечая его дугой (значение показано рядом); слева внизу четыре точки соединяются по порядку в неправильный четырёхугольник, `center_of_mass` ставит золотую точку центроида, а `midpoint` нижнего ребра — зелёную точку середины.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #выводим заголовок

        a = Vector([2.6, 0.9, 0], color=RED)   #вектор 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #вектор 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #угол между двумя векторами, всегда в [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #их полярные углы, используются для размещения дуги
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #дуга между двумя стрелками
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #значение угла
        win.play(Create(a), FadeIn(la), run_time=1.0)   #сначала рисуем v1
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #затем рисуем v2
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #измеряем угол

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #четыре точки слева внизу (неправильный четырёхугольник)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #соединяем точки по порядку в четырёхугольник
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #четыре вершины
        com = center_of_mass(pts)   #центроид = арифметическое среднее точек
        star = Dot(com, radius=0.12, color=GOLD)   #точка центроида
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #середина нижнего ребра
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #неправильный четырёхугольник
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #маркер центроида
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #маркер середины
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #нижнее примечание появляется
        win.play(Wait(1.6))   #ждём 1.6 с
        win.close()   #закрываем окно RTM
```

Что делает этот код: после отрисовки двух векторов справа `angle_between_vectors` даёт значение в радианах (`0.808 rad` на экране; подпись перенесена в промежуток между векторами, поэтому больше не перекрывает дугу, вектор `v1` и подписи), а начальный и конечный углы дуги размещаются с помощью `angle_of_vector`, измеряющего полярный угол каждого вектора — угол всегда лежит в `[0, π]`, поэтому порядок неважен. Четыре красные точки слева внизу соединяются в неправильный четырёхугольник; золотой `center_of_mass` попадает в «центр тяжести» (арифметическое среднее четырёх точек, подпись в промежутке слева от четырёхугольника), а зелёный `midpoint` находится точно посередине нижнего ребра (подпись вынесена наружу, под фигуру) — центроид работает и для неправильных фигур.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> Примечание:
>
> - Все эти функции принимают **массивы numpy** — для таких mobject-объектов, как `Vector`, сначала вызовите `.get_end()`, чтобы получить координаты.
> - `angle_of_vector` рассматривает только плоскость xy (компонента z игнорируется); для 3D-угла всегда используйте `angle_between_vectors`.

## Многоугольники: `regular_vertices` / `shoelace` / `shoelace_direction`

| Сигнатура | Значение |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | генерирует `n` равномерно распределённых вершин на окружности радиуса `radius`, возвращая `(массив вершин, начальный угол)`; при `start_angle=None` чётное `n` начинается с 0, нечётное — с 90° |
| `shoelace(x_y) -> float` | формула шнурков для **знаковой** площади; на вход должен подаваться `np.array`, реализация — `np.trapezoid(y, x)` — она **не добавляет замыкающее ребро автоматически**, поэтому для замкнутого многоугольника добавьте первую точку снова сами |
| `shoelace_direction(x_y) -> str` | направление обхода `"CW"` или `"CCW"` (соглашение upstream: положительная площадь → `"CW"`) |

#### Пример: площадь правильного пятиугольника и квадрат с обходом по часовой стрелке

Слева `regular_vertices(5, radius=1.4, start_angle=PI / 2)` получает вершины пятиугольника и соединяет их; после ручного замыкания контура `shoelace` даёт знаковую площадь (показано `-4.660`), а `shoelace_direction` — `CCW`. Справа квадрат, упорядоченный по часовой стрелке «нижний левый → верхний левый → верхний правый → нижний правый», аналогично даёт `4.0` и `CW` — при смене порядка вершин знак площади меняется на противоположный.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #выводим заголовок

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #вершины правильного пятиугольника радиуса 1.4 + начальный угол
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #левая половина: правильный пятиугольник
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #точки на пяти вершинах
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #заголовок левой фигуры
        area = shoelace(np.array(list(verts) + [verts[0]]))   #формула шнурков: знаковая площадь (подаём np.array, добавляем первую точку для замыкания)
        dire = shoelace_direction(np.array(verts))   #направление обхода: "CW" или "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #значение площади
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #направление
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #появляется весь пятиугольник
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #строки площади и направления

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #правая половина: квадрат с обходом по часовой стрелке
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(нижний левый → верхний левый → верхний правый → нижний правый)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #заголовок правой фигуры
        sarea = shoelace(np.array(sq + [sq[0]]))   #порядок по часовой стрелке + замкнутая первая точка → знаковая площадь положительна
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #квадрат с обходом по часовой стрелке
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #его площадь и направление
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #нижнее примечание: должен быть замкнут, должен быть np.array
        win.play(Wait(1.6))   #ждём 1.6 с
        win.close()   #закрываем окно RTM
```

Что делает этот код: слева `regular_vertices` выдаёт пять вершин пятиугольника; после их соединения добавление первой точки снова позволяет `shoelace` вычислить полную площадь (`-4.660`, ровно отрицание `½·n·r²·sin(2π/n)`). Справа квадрат намеренно получает вершины в порядке по часовой стрелке, поэтому площадь становится положительной `4.0`, а `shoelace_direction` помечается как `CW`. Вместе два примера дают вывод: **абсолютное значение** площади — это размер многоугольника, а **знак** определяется направлением обхода. Строки площади/направления в обеих колонках выровнены по общей базовой линии ниже, а нижнее примечание находится внутри безопасного поля, поэтому две строки `shoelace_direction` и примечание больше не перекрываются.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> Примечание: в примере наступают на обе ловушки.
>
> - Если подать `shoelace` обычный питоновский `list`, возникает `TypeError` (нужен именно `np.array`), и функция **не замыкает автоматически** (первую точку нужно добавить в конец вручную, иначе вклад последнего ребра теряется).
> - `shoelace_direction` смотрит только на знак, поэтому неважно, подана ли замыкающая точка.

## Другие функции `space_ops` (сводная таблица)

Включая матрицы поворота, выравнивание по оси Z, взаимное преобразование с комплексными числами и низкочастотные инструменты (параметры и значения по умолчанию свёрнуты в сигнатуры и описания):

| Сигнатура | Значение |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | матрица поворота 3×3 вокруг произвольной оси (использует scipy `Rotation.from_rotvec`); при `homogeneous=True` возвращает однородную форму 4×4, `axis` сначала нормализуется |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | возвращает SO(3)-матрицу `M`, для которой `M @ [0,0,1] = normalize(vector)`; ориентирует «Z-по-умолчанию» грани/окружности/конусы в любом положении, используется внутри `Cube.generate_points` для размещения его 6 граней |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | нормализует до единичного вектора; для нулевого вектора возвращает `fall_back` (по умолчанию все нули) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | поворачивает `start_vect` каждый раз на `TAU/n`, получая `n` равномерно распределённых направлений (по умолчанию 4 = вверх, вправо, вниз, влево) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | комплексное число → 3D-точка: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | 3D-точка → комплексное число (только первые две компоненты) |
| `complex_func_to_R3_func(complex_func) -> Callable` | оборачивает комплексную функцию в 3D-функцию, напрямую пригодную для `ParametricFunction`/`Surface` (удобно для построения графиков `e^z`, `z²`) |
| `norm_squared(v) -> float` | квадрат длины вектора (без квадратного корня) |
| `cross(v1, v2) -> Vector3D` | 3D-векторное произведение (рукописная версия `np.cross`) |
| `rotation_about_z(angle) -> np.ndarray` | матрица поворота 3×3 вокруг Z |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | транспонирование (обратный поворот) матрицы поворота |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | кватернион → матрица поворота |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | кватернион → транспонированная матрица поворота |
| `normalize_along_axis(array, axis) -> np.ndarray` | нормализация на месте вдоль заданной оси |
| `quaternion_mult(*quats)` | произведение Гамильтона кватернионов; без аргументов возвращает единичный `[1,0,0,0]` |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | угол + ось → кватернион |
| `angle_axis_from_quaternion(quaternion)` | кватернион → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | сопряжение кватерниона (смена знака мнимой части) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | единичная нормаль плоскости двух векторов; `DOWN` при вырожденном случае |
| `line_intersection(line1, line2) -> np.ndarray` | пересечение двух прямых в **плоскости xy** (каждая задаётся двумя точками); параллельные прямые или наличие компоненты z вызывают исключение |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | ближайшие точки двух пространственных прямых (или лучей); поддерживает пакетные массивы |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | две конечные точки серединного перпендикуляра к прямой, заданной двумя точками (нормаль можно указать) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` — азимут, `phi` — полярный) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | число оборотов многоугольника вокруг начала координат (1 = содержит начало координат) |
| `cross2d(a, b)` | 2D-векторное произведение/определитель; поддерживает пакеты `(n,2)` |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | генерирует ленточную матрицу 0/1 (единицы вблизи диагонали) |
| `earclip_triangulation(verts, ring_ends) -> list` | индексы триангуляции отсечением ушей для многоугольников с отверстиями (внутренний алгоритм, для заливок/мешей) |

Не продемонстрированы: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / семейство кватернионов / `normalize` / `norm_squared` / `cross` / `cross2d` и другие чисто numpy-матричные функции — их вывод представляет собой числа или массивы, побитово соответствующие примеру с поворотом и тригонометрической таблице, без отдельной визуализации.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — визуально идентичны «двум прямым и одной точке пересечения», значения считываются прямо из координат.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — взаимные преобразования систем координат; визуально эквивалентны «точка остаётся на месте».

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — внутренние алгоритмы или низкочастотные инструменты без самостоятельной визуальной семантики.

---

См. также: [Утилиты путей и последовательностей](04b-Пути-преобразования-и-утилиты-последовательностей-paths-simple_functions-iterables.md) | [Направления и константы](03-Направления-и-математические-константы.md)
