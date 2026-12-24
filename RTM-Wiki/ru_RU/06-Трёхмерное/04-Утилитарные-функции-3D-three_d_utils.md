# Утилитарные функции 3D (three_d_utils)

`mobject/three_d/three_d_utils.py` — это набор служебных функций уровня модуля, которые извлекают координаты начального/конечного углов `VMobject`, начальную/конечную точки градиента и единичную нормаль в любом якоре; все они импортируются напрямую через `from manim import ...`.

Эти функции имеют смысл только для **одной 3D-грани** (одного `VMobject`): передача оболочки `VGroup`, такой как `Cube` или `Sphere`, вырождается (углы возвращаются к `ORIGIN`, нормали — к `UP`), поэтому сначала возьмите подгрань, например `cube[i]`, а затем запрашивайте её.

## Начальный/конечный углы и начальная/конечная точки градиента

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

Четыре функции запроса углов/конечных точек: координаты начального угла (индекс в `points` всегда 0) и конечного угла (индекс `((len(points)-1)//6)*3`), сам этот индекс, а также начальная/конечная точки градиента (совпадают с начальным/конечным углами — для градиентов `set_stroke`/`set_fill`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | 3D-векторная грань для запроса (одна грань, а не оболочка `VGroup`) |

> **Возвращает**: функции, возвращающие координаты, возвращают `Point3D` (`np.ndarray`); `get_3d_vmob_end_corner_index` возвращает индекс `int`; для пустого `vmob` функции углов возвращают `ORIGIN`. Также есть `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`, который всегда возвращает 0 — см. «Не показано» в конце страницы.

#### Пример: начальный/конечный углы и маркеры нормалей

Берёт одну грань полупрозрачного куба, отмечает её начальный угол (красная сфера) и конечный угол (жёлтая сфера), а также выводит в консоль конечные точки градиента и начальную/конечную нормали.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # полупрозрачный куб
        face = cube[0]   # взять одну грань (одиночный VMobject; эти функции имеют смысл только для неё)
        p0 = get_3d_vmob_start_corner(face)   # координаты начального угла (индекс всегда 0)
        p1 = get_3d_vmob_end_corner(face)   # координаты конечного угла
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # начальная/конечная точки градиента = начальный/конечный углы
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # единичная нормаль в начальном угле
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # единичная нормаль в конечном угле
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # вывести результаты запроса в консоль
        print("gradient:", g0, g1)   # начальная/конечная точки градиента — это просто начальный/конечный углы
        print("normals:", n0, n1)   # единичные нормали в начальном/конечном углах
        d0 = Dot3D(p0, radius=0.09, color=RED)   # красная сфера отмечает начальный угол
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # жёлтая сфера отмечает конечный угол
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # стрелка нормали в начальном угле
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # стрелка нормали в конечном угле
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 0,8 с, чтобы увидеть маркеры
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: он строит полупрозрачный куб, берёт его первую грань через `cube[0]` (одиночный `VMobject`), находит начальный угол `p0`, конечный угол `p1`, начальную/конечную точки градиента и единичные нормали в начале/конце и выводит их в консоль.

На экране красная сфера отмечает начальный угол, жёлтая — конечный, а из каждого угла вдоль его нормали нарисована зелёная стрелка. Поворот на 90° показывает, что обе стрелки нормалей всегда направлены перпендикулярно наружу от грани — интуитивный смысл «нормали, локальной для грани».

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> Примечание:
>
> - В выводе консоли `end idx: 6` — индекс конечного угла вычисляется по массиву `points` (`((len-1)//6)*3`), а не является номером грани/вершины, поэтому не используйте его как `faces[6]`.
> - Две координаты, возвращаемые начальной/конечной точками градиента, — это в точности начальный/конечный углы (`g0 == p0`); это удобная точка входа, подготовленная для интерфейсов вроде «градиентная заливка вдоль направления start→end».

## Запросы единичной нормали

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

Ищет единичную нормаль в любой позиции по индексу якоря; две обёртки для начала/конца эквивалентны передаче 0 / индекса конечного угла. Нормаль берётся из 3D-нормали затенения грани в этой точке и возвращается к `UP`, когда `vmob` пуст.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | одиночная 3D-грань для запроса |
| `point_index` | `int` | required (только `get_3d_vmob_unit_normal`) | индекс якоря в массиве `points` |

> **Возвращает**: `Vector3D` (единичный вектор направления, `np.ndarray`).

#### Пример: `get_3d_vmob_unit_normal` по индексу якоря

Берёт начальный / средний / конечный якоря боковой грани куба и рисует в каждом зелёную стрелку нормали, перпендикулярную грани.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутри вызывает self.play, поэтому сначала подключите его к окну
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепить заголовок на экране
        face = Cube(side_length=2)[1]   # использовать другую грань (боковую), чтобы проверить несколько якорей
        end_idx = get_3d_vmob_end_corner_index(face)   # индекс конечного угла в points
        idxs = [0, end_idx // 2, end_idx]   # три якоря: начало / середина / конец
        arrows = VGroup()
        for i in idxs:   # нарисовать стрелку нормали в каждом якоре
            p = face.points[i]   # координаты якоря
            n = get_3d_vmob_unit_normal(face, i)   # найти единичную нормаль по индексу якоря
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # вставить три индекса в подпись
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задать наклонный вид
        win.play(Wait(1.5))   # пауза 0,8 с, чтобы увидеть три стрелки нормалей
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # анимировать поворот на 90°
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: он берёт только одну боковую грань куба (без всего куба), использует `get_3d_vmob_end_corner_index`, чтобы вычислить индекс конечного угла, затем берёт начальный / средний / конечный якоря, находит единичную нормаль в каждом и рисует зелёную стрелку, а три индекса выводит в подписи. Все три стрелки перпендикулярны одной и той же плоскости и направлены одинаково; поворот на 90° в сторону подтверждает, что они действительно «прикреплены к грани» и поворачиваются вместе с ней.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> Примечание:
>
> - Индекс для `face.points[i]` и `point_index` у `get_3d_vmob_unit_normal` — это один и тот же индекс в массиве `points`; выход за границы или нечётные индексы (управляющие точки Безье) могут дать геометрически бессмысленную нормаль.
> - На одной плоской грани начальная/средняя/конечная нормали почти одинаковы (нормаль плоскости постоянна); чтобы увидеть изменение нормали, нужна грань с искривлённой поверхностью.

Не показано:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — она всегда возвращает `0`, нет параметра для изменения и нет кадра, который меняется; даже в консоли это просто один 0, поэтому видео того не стоит.
- Эта группа функций — чистое вычисление (на входе `VMobject`, на выходе `ndarray`); красная/жёлтая сферы и зелёные стрелки в кадре — это нарисованный результат их возвращаемых значений — сами функции не участвуют в рендеринге.
- Прямой вызов их на оболочке `VGroup`, такой как целый `Cube` или `Sphere`, вырождается: у `VGroup` нет собственных `points`, поэтому углы возвращаются к `ORIGIN`, а нормали — к `UP` — сначала нужно взять одну грань вроде `cube[i]`, как делают примеры.

---

См. также: [Многогранники](03-Многогранники-семейство-Polyhedron-и-выпуклые-оболочки.md) · [Поверхности](02-3D-поверхности-Surface-Sphere-Torus.md)
