# Многогранники: семейство Polyhedron и выпуклые оболочки

Все многогранники наследуют `Polyhedron` (`VGroup`): внутри `.faces` — это полигоны граней, плюс `.graph`, вершины которого — `Dot3D`; они связаны через updater — перетащите `polyhedron.graph[v]`, и всё тело деформируется вместе с ней.

Эта страница охватывает пользовательский многогранник `Polyhedron`, четыре платоновых тела `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron` и автоматическую выпуклую оболочку `ConvexHull3D`.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

Выпуклый многогранник, задаваемый «таблицей координат вершин + таблицей индексов граней» (идея, лежащая в основе файлов OFF): вершины каждой грани автоматически замыкаются от первой к последней в порядке списка.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | required | список координат вершин; индекс — это номер вершины |
| `faces_list` | `list[list[int]]` | required | какие индексы вершин образуют каждую грань |
| `faces_config` | `dict` | `{}` | параметры построения для `Polygon` граней; по умолчанию подставляется `{"fill_opacity": 0.5, "shade_in_3d": True}` |
| `graph_config` | `dict` | `{}` | параметры построения для `Graph` вершин; по умолчанию подставляется `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` |

> **Возвращает**: ничего (создаёт экземпляр). Вы можете напрямую обращаться к `.faces` (`VGroup` граней) и `.graph` (`Graph`), а также к `.layout` и `.edges`.

#### Пример: вариации `Polyhedron`

Вручную заданная квадратная пирамида из 5 вершин (4 боковые грани + 1 основание); 3-я боковая грань окрашена в жёлтый, а вершина — в красный, затем `graph[4].animate` перетаскивает вершину — updater переносит деформацию всего тела.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # страховочная связка: animate проигрывается напрямую через win.play (только методы сцены, такие как move_camera, действительно вызывают self.play)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепляем заголовок на экране
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 вершины основания + 1 вершина
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 боковые грани + 1 основание
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # config граней: полупрозрачный синий
        )
        pyramid.shift(LEFT * 2)   # сдвигаем влево целиком, чтобы оставить место для деформации
        pyramid.faces[2].set_color(YELLOW)   # перекрашиваем 3-ю грань (боковую)
        pyramid.graph[4].set_color(RED)   # окрашиваем вершину
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # подтверждаем структуру в консоли
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задаём косой вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть окрашенную грань и вершину
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # тянем вершину: updater деформирует всё тело
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрываем окно RTM
```

Что делает этот код: сначала он строит полупрозрачную синюю квадратную пирамиду из таблиц вершин и граней и сдвигает её влево, чтобы оставить место для деформации; он окрашивает `faces[2]` в жёлтый, а `graph[4]` (вершину) — в красный, и выводит в консоль количество граней и вершин для подтверждения структуры. После паузы 1.5 с в косом виде `graph[4].animate.shift(...)` тянет вершину вниз-вправо в течение 1.7 с — поскольку грани следуют за вершинами через updater, вся пирамида в реальном времени оседает в скошенный конус.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> Примечание:
>
> - **Проверено 2026-10-17**: анимация `.animate`, такая как `graph[4].animate.shift(...)`, строится `_AnimationBuilder` и проигрывается напрямую через `win.play(builder)`; она **не** вызывает обратно `self.play` — `self.play = win.play` в первой строке является страховочной связкой (на самом деле `self.play` вызывает метод сцены вроде `move_camera`, который в этом примере не используется).
> - Индексы в `faces_list` ссылаются на порядок `vertex_coords`; при ошибке вы получите самопересекающиеся сломанные грани.
> - `fill_color` задаётся через `faces_config` (параметр `Polygon`), а не через ловушку `set_color` у Surface.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

Четыре платоновых тела (4 / 8 / 20 / 12 граней) — все являются пресетами `Polyhedron`; они так же поддерживают доступ к `.graph` / `.faces` и деформацию вершин.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | длина ребра |
| `**kwargs` | `Any` | — | передаются в `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Пример: четыре платоновых тела

Тетраэдр / октаэдр / икосаэдр / додекаэдр в ряд, одна вершина октаэдра окрашена в красный, а одна грань — в жёлтый, с орбитой на 90°, показывающей четыре формы.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала связываем его с окном
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепляем заголовок на экране
        solids = VGroup(
            Tetrahedron(edge_length=1),      # тетраэдр с 4 гранями
            Octahedron(edge_length=1),       # октаэдр с 8 гранями
            Icosahedron(edge_length=0.9),    # икосаэдр с 20 гранями
            Dodecahedron(edge_length=0.7),   # додекаэдр с 12 гранями
        ).arrange(RIGHT, buff=1.2)   # выстраиваем слева направо в ряд
        solids.to_edge(DOWN, buff=1.4)   # опускаем немного, чтобы оставить место для заголовка
        octa = solids[1]   # берём октаэдр для демонстрации доступа к атрибутам
        octa.graph[0].set_color(RED)   # окрашиваем одну вершину (graph — это Graph вершин)
        octa.faces[2].set_color(YELLOW)   # окрашиваем одну грань (faces — это VGroup граней)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # задаём косой вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть четыре тела
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # анимируем орбиту на 90°
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрываем окно RTM
```

Что делает этот код: он выстраивает четыре платоновых тела в ряд вдоль нижнего края кадра с убывающей длиной ребра и добавляет нижнюю подпись; затем берёт второе (октаэдр) для демонстрации доступа к структуре — `graph[0]` окрашивается в красный, а `faces[2]` — в жёлтый. После паузы 1.5 с в косом виде он совершает орбиту на 90°, показывая почти сферическую форму икосаэдра и сдвиг затенения больших пятиугольных граней додекаэдра при повороте.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> Примечание: при одинаковом `edge_length` четыре тела сильно различаются по визуальному размеру (разное число вершин), поэтому в примере оно уменьшается для их баланса. `graph` — это `Graph`, а `faces` — `VGroup`, доступ по целочисленному индексу; вершины по умолчанию — `Dot3D`, а рёбра по умолчанию не имеют обводки (`stroke_opacity: 0`), поэтому окраска видна только на точках и гранях.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

По заданному набору 3D-точек автоматически вычисляет выпуклую оболочку как `Polyhedron` (вершины + грани + рёбра полностью определены), для визуализации «формы, ограниченной разбросанными точками».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*points` | `Point3D` | required | точки, участвующие в оболочке (позиционные аргументы, не список) |
| `tolerance` | `float` | `1e-5` | численный допуск quickhull |
| `**kwargs` | `Any` | — | передаются в `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Пример: `ConvexHull3D` вычисляет выпуклую оболочку

6 разбросанных точек (отмечены маленькими красными сферами), автоматически заключённых в полупрозрачную зелёную выпуклую оболочку, с орбитой на 90°, показывающей оболочку.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # move_camera внутренне вызывает self.play, поэтому сначала связываем его с окном
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # заголовок примера
        self.add_fixed_in_frame_mobjects(title)   # закрепляем заголовок на экране
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 3D-точек
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # автоматически вычисляем выпуклую оболочку как многогранник
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # отмечаем исходные точки маленькими красными сферами
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # задаём косой вид
        win.play(Wait(1.5))   # пауза 1.5 с, чтобы увидеть оболочку
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # анимируем орбиту на 90°
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрываем окно RTM
```

Что делает этот код: он разбрасывает 6 точек в пространстве и отмечает их маленькими красными сферами; `ConvexHull3D(*pts)` за один шаг вычисляет оболочку, охватывающую их все (полупрозрачная зелёная, с видимыми внутренними красными точками), плюс нижнюю подпись. После паузы 1.5 с в косом виде он совершает орбиту на 90°, и сбоку видно, как оболочка «облегает» самые внешние точки и выдаётся наружу, а внутренние точки оказываются за полупрозрачными гранями.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> Примечание:
>
> - `ConvexHull3D` принимает позиционные аргументы (`ConvexHull3D(*pts)`); не передавайте единый список.
> - При менее чем 4 точках или если все точки компланарны, твёрдая оболочка не вычисляется и происходит вырождение; оставляйте `tolerance` по умолчанию, если только набор точек не является численно плохо обусловленным.

---

См. также: [Surfaces](02-3D-поверхности-Surface-Sphere-Torus.md) · [3D Utilities](04-Утилитарные-функции-3D-three_d_utils.md)
