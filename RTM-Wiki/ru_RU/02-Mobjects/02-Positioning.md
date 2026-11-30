# Позиционирование

Разместите объект там, где вам нужно, в кадре: перемещайте, выравнивайте, привязывайте к краю или к углу. Все методы ниже возвращают `self` и могут быть объединены в цепочку.

## Параметры

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / кортеж координат | — | вектор(ы) смещения. **Принимает** комбинации векторных констант, таких как `RIGHT * 2`, `UP + LEFT`; **принимает несколько**, суммируются внутри в одно перемещение |

> **Возвращает**: `self`. Действует на себя и всех детей (фактически перемещается набор вершин в `family_members_with_points()`). Это самый базовый метод размещения; `next_to` / `to_edge` и остальные в конечном счёте сводятся к нему.

#### Пример: `shift` с одним вектором и с несколькими

Квадрат сначала движется вправо по одному вектору, затем ему задаются два вектора сразу (суммируются внутри, чтобы переместиться влево на 4 и вверх на 1.2), и наконец он перемещается на один шаг мгновенно, без `animate`.

```python
from real_time_manim import Scene, Square, \
    BLUE, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # синий квадрат
        self.add(sq)   # добавить его в сцену
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=0.5)   # перемещение по одному вектору: вправо 2
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=0.6)   # несколько векторов: суммируются внутри, сдвиг влево 4 и вверх 1.2
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # без "animate" перемещение мгновенное: вниз 2.4 + вправо 1.2
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: синий квадрат сначала плавно скользит вправо по `RIGHT * 2`; затем `shift(UP * 1.2, LEFT * 4.0)` передаёт два вектора сразу и складывает их внутри (что эквивалентно `LEFT * 4 + UP * 1.2`) перед перемещением; на последнем шаге нет `.animate` — мгновенное прямое перемещение. Каждый шаг начинается там, где закончился предыдущий, — `shift` задаёт относительное движение, поэтому повторные вызовы накапливаются.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> Примечание: `shift` — **относительная** величина: `shift(RIGHT * 2)` означает «ещё на 2 вправо», а не «в x=2»; для абсолютных координат используйте `move_to` или `set_x` / `set_y`. Несколько векторных аргументов эквивалентны одному вектору `a + b`; выбирайте тот вариант, который читается лучше.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point_or_mobject` | координаты точки / `Mobject` | — | целевая точка. **Принимает** координаты, такие как `[2, 1, 0]`, `RIGHT * 2`, или другой объект (использует его критическую точку) |
| `aligned_edge` | вектор | `ORIGIN` | какая **собственная** критическая точка выравнивается: `ORIGIN`=центр, `UR`=верхний правый угол, `UP`=середина верхнего края, … |
| `coor_mask` | вектор | `[1, 1, 1]` | действуют только оси, у которых маска равна 1. **Принимает** такие значения, как `np.array([1, 0, 0])` (выравнивание только по x) |

> **Возвращает**: `self`. Общая точка входа для «выравнивания по чему-либо»: переместить критическую точку в `aligned_edge` объекта self в целевую точку, затем отфильтровать оси, которые не нужно двигать, с помощью `coor_mask`.

#### Пример: три способа выравнивания с помощью `move_to`

Квадрат нацеливается на точку в верхнем левом углу: сначала по умолчанию центр-в-центр, затем выравнивание его верхнего правого угла по целевой точке в верхнем правом углу, и наконец `coor_mask`, выравнивающий только x, при этом y остаётся на месте.

```python
import numpy as np

from real_time_manim import Scene, Square, Dot, \
    RED, YELLOW, UP, DOWN, LEFT, RIGHT, UR
from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        dot = Dot(color=YELLOW, radius=0.12)   # целевая точка
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # поместить целевую точку в верхний левый угол
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # квадрат для перемещения
        self.add(dot, sq)   # добавить оба в сцену
        win.play(sq.animate.move_to(dot), run_time=0.6)   # по умолчанию центр-в-центр
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=0.6)   # выровнять его собственный верхний правый угол по целевой точке
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=0.6)   # выровнять только x, y остаётся на месте
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: маленькая жёлтая точка размещается в верхнем левом углу кадра в качестве цели, а красный квадрат перемещается в три шага. Первый, `move_to(dot)`, ничего не добавляет, поэтому **центр** квадрата перемещается в целевую точку; второй, `aligned_edge=UR`, вместо этого выравнивает **верхний правый угол** квадрата по целевой точке в верхнем правом углу, поэтому квадрат оказывается слева-снизу от целевой точки; третий, `coor_mask=np.array([1, 0, 0])`, маскирует ось y, поэтому, хотя целевая точка находится ниже, квадрат движется только по x и сохраняет свою высоту.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> Примечание: `aligned_edge` использует **собственную** критическую точку (`UR` = поместить свой верхний правый угол в цель), и только когда передаётся `Mobject`, используется критическая точка другого объекта. `coor_mask` — это маска-множитель по осям; `[1, 0, 0]` означает «только x», что удобно для эффектов вроде «x следует, y остаётся на месте».

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / координаты точки | — | ориентир. **Принимает** другой объект или точку |
| `direction` | вектор | `RIGHT` | с какой стороны от ориентира находиться. **Принимает** `UP` / `DOWN` / `LEFT` / `RIGHT` и диагональные направления |
| `buff` | `float` | `0.25` | отступ между двумя объектами |
| `aligned_edge` | вектор | `ORIGIN` | какой собственный критический угол прикреплять. Сопоставляются «критическая точка ориентира `aligned_edge+direction`» и «собственная критическая точка `aligned_edge-direction`» — например, `aligned_edge=DOWN` + `direction=RIGHT` приставляет собственный нижний левый угол к нижнему правому углу ориентира (нижние края выровнены) |
| `submobject_to_align` | `Mobject` или `None` | `None` | указать одного из **собственных** детей для выравнивания; родитель перемещается целиком |
| `index_of_submobject_to_align` | `int` или `None` | `None` | выравнивать по «собственному i-му ребёнку» по индексу; когда ориентир — `Mobject`, его i-й ребёнок **также** берётся как цель |
| `coor_mask` | вектор | `[1, 1, 1]` | действуют только оси, у которых маска равна 1 |

> **Возвращает**: `self`. Самый распространённый метод для подписей и компоновки: внутри он вычисляет смещение как «критическая точка ориентира - собственная критическая точка + buff×direction» и передаёт его в `shift`.

#### Пример: направление, отступ и выравнивание с помощью `next_to`

Синий квадрат находится в середине, и каждая сторона демонстрирует один вид выравнивания: правый сосед получает `buff=0.3` (вертикально центрирован), верхний сосед — `direction=UP` (горизонтально центрирован), а ещё один правый сосед использует `aligned_edge=DOWN`, чтобы показать выравнивание по нижнему краю. Группа слева использует `submobject_to_align`, чтобы прикрепиться своим вторым ребёнком; внизу демонстрируется `index_of_submobject_to_align`, при этом у обеих сторон берётся ребёнок с одинаковым индексом.

```python
from real_time_manim import Scene, Square, VGroup, \
    BLUE, RED, GREEN, PURPLE, ORANGE, TEAL, YELLOW, WHITE, \
    UP, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # ориентир
        self.add(box)   # добавить его в сцену
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # направление / отступ: вертикально центрирован справа
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: горизонтально центрирован сверху
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: нижние края выровнены, не вертикальное центрирование
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # два маленьких квадрата как одна группа
        duo.arrange(DOWN, buff=0.2)   # расположить их вертикально
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # прикрепиться своим вторым ребёнком
        self.add(right, up, low, duo)   # добавить четырёх соседей в сцену
        win.play(FadeIn(right), FadeIn(up), run_time=0.5)   # проявить правого и верхнего соседей
        win.play(FadeIn(low), FadeIn(duo), run_time=0.5)   # проявить выровненного по нижнему краю и левую группу
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # опорная группа: двое детей
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # поместить её внизу
        self.add(ref)   # добавить её в сцену
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # двухчастный маркер
        tag.arrange(RIGHT, buff=0.1)   # выстроить их в ряд
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # и self, и ориентир выравниваются по своему 2-му ребёнку
        self.add(tag)   # добавить его в сцену
        win.play(FadeIn(ref), FadeIn(tag), run_time=0.5)   # проявить опорную группу и маркер
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: синий квадрат помещается в середину как ориентир, и вокруг него демонстрируются параметры `next_to`.

- Правому красному квадрату заданы только `direction` и `buff`, и он вертикально центрирован относительно ориентира.
- Верхний зелёный квадрат имеет `direction=UP` и горизонтально центрирован.
- Оранжевый квадрат также привязывается справа, но ему задан `aligned_edge=DOWN`, поэтому его **нижний край** выравнивается по ориентиру, а не вертикальное центрирование.
- Левая группа из двух маленьких квадратов использует `submobject_to_align=duo[1]`, прикрепляясь своим **вторым ребёнком**, и вся группа сдвигается вместе с ним.

У опорной группы внизу двое детей, и `index_of_submobject_to_align=1` заставляет и группу-маркер, и ориентир взять своего 2-го ребёнка для сопоставления, поэтому жёлто-белый маркер оказывается прямо над правой половиной опорной группы.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> Примечание:
>
> - `aligned_edge` — не так просто, как «какой угол self прикрепляется» — фактические точки сопоставления: у ориентира `aligned_edge+direction`, у self `aligned_edge-direction`, поэтому направление участвует; проработайте эту формулу перед тем, как писать, иначе результат будет неверным.
> - `submobject_to_align` имеет приоритет над `index_of_submobject_to_align`.
> - `index_of_submobject_to_align` использует **одинаковый индекс** и у self, и у ориентира, поэтому при несовпадении числа детей легко выбрать неверный слот.
> - `buff` — это отступ вдоль `direction`; когда направление диагональное, отступ тоже измеряется вдоль диагонали.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `edge` | вектор | `LEFT` | **допускаются только** `UP` / `DOWN` / `LEFT` / `RIGHT` |
| `corner` | вектор | `DL` | **допускаются только** `UL` / `UR` / `DL` / `DR` |
| `buff` | `float` | `0.5` | отступ от края/угла |

> **Возвращает**: `self`. `to_edge` изменяет только координату оси этого края, оставляя другую ось нетронутой (внутри это `align_on_border`, см. [02b-Positioning-Advanced](02b-Positioning-Advanced.md)).

#### Пример: привязка к краям и углам с помощью `to_edge` / `to_corner`

Четыре маленьких квадрата привязываются к верхнему, нижнему и левому краям и к верхнему правому углу; привязываемый влево сначала поднимается на 1.2, чтобы проверить, что его координата y не изменяется.

```python
from real_time_manim import Scene, Square, ScreenRectangle, \
    RED, BLUE, GREEN, YELLOW, GREY, UP, LEFT, DOWN, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        frame = ScreenRectangle(height=6.8, color=GREY)   # намёк на границу кадра
        self.add(frame)   # добавить его в сцену
        top = Square(color=RED, side_length=0.9)   # квадрат на верхнем краю
        bottom = Square(color=BLUE, side_length=0.9)   # квадрат на нижнем краю
        side = Square(color=GREEN, side_length=0.9)   # квадрат на левом краю
        corner = Square(color=YELLOW, side_length=0.9)   # квадрат в верхнем правом углу
        top.to_edge(UP, buff=0.3)   # привязать к верхнему краю, отступ 0.3
        bottom.to_edge(DOWN, buff=0.3)   # привязать к нижнему краю
        side.shift(UP * 1.2)   # сначала немного поднять
        side.to_edge(LEFT, buff=0.3)   # привязать к левому краю: координата y не затрагивается
        corner.to_corner(UR, buff=0.5)   # привязать к верхнему правому углу, отступ 0.5
        self.add(top, bottom, side, corner)   # добавить их все в сцену
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner), run_time=0.6)   # проявить четыре квадрата
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: рисуется серый `ScreenRectangle`, чтобы намекнуть на границу кадра (на самом деле квадраты привязываются к краю всего кадра, а не к этому прямоугольнику), затем четыре маленьких квадрата занимают свои места — красный на верхнем краю, синий на нижнем краю, жёлтый в верхнем правом углу, каждый смещён на величину отступа; зелёный сначала **поднимается на 1.2**, а затем выполняется `to_edge(LEFT)`, и видно, что после привязки к левому краю он сохраняет поднятую высоту, что доказывает: `to_edge` перемещает только координату оси этого края.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> Примечание: привязка к краю относится к **кадру** (ширина/высота кадра из `config`), а не к видоискателю вроде `self.camera.frame` — когда MovingCamera сдвигает кадр, объекты, привязанные к краю, закреплены на экране в мировых координатах и могут выйти из кадра при движении камеры. Для эффекта «закреплено на экране» нужно прикрепить их к кадру камеры (см. [01-MovingCameraScene](../01-Scenes-and-Cameras/Special-Scenes/01-MovingCameraScene.md)).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (`center` не принимает аргументов) | — | — | перемещает центр в начало координат `(0, 0, 0)` |
| `mobject_or_point` | `Mobject` / координаты точки | — | цель выравнивания |
| `direction` | вектор | `ORIGIN` | корректируются только оси **ненулевых компонент** этого направления: `UP`/`DOWN` выравнивают y, `LEFT`/`RIGHT` выравнивают x, `ORIGIN` полностью совмещает |

> **Возвращает**: `self`. `align_to` — это «выровнять вровень по заданному направлению»: `mob1.align_to(mob2, UP)` делает их верхние края вровень, перемещая только ось y.

#### Пример: возврат к центру с помощью `center` и выравнивание вровень с помощью `align_to`

Синий квадрат возвращается из верхнего левого угла в начало координат; жёлтый квадрат становится вровень с верхним краем большого красного квадрата через `align_to(big, UP)`, сохраняя свою координату x неизменной.

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # синий квадрат
        sq.shift(LEFT * 3.2 + UP * 1.4)   # сначала переместить его в верхний левый угол
        self.add(sq)   # добавить его в сцену
        win.play(sq.animate.center(), run_time=0.6)   # center: вернуться в начало координат (0, 0, 0)
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # большой опорный квадрат
        big.shift(RIGHT * 3.2)   # поместить его справа
        small = Square(color=YELLOW, side_length=1.0)   # маленький квадрат для выравнивания
        small.shift(RIGHT * 3.2 + UP * 1.8)   # сначала разместить его немного выше
        self.add(big, small)   # добавить их в сцену
        win.play(small.animate.align_to(big, UP), run_time=0.6)   # align_to: верхние края вровень, x не двигается
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он перемещает синий квадрат в верхний левый угол, затем проигрывает `center()`, чтобы вернуть его в середину кадра — где бы он ни был, `center` сбрасывает его в центр за один шаг. Большой красный квадрат и маленький жёлтый квадрат справа начинают на разной высоте, и `align_to(big, UP)` корректирует только y маленького квадрата, чтобы он стал вровень с верхним краем большого квадрата, полностью оставляя x нетронутым; в этом и разница между `align_to` и `move_to`: он перемещает только те оси, которые ненулевые в `direction`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> Примечание: `center()` означает **середину кадра**, а не «собственный центр» — собственный центр объекта всегда остаётся его собственным центром, и его не нужно двигать. Чтобы выровнять несколько осей с помощью `align_to`, передайте диагональное направление, например `align_to(other, UR)` выравнивает и x, и y по верхнему правому углу.

---

См. также: [Позиционирование (продвинутое)](02b-Positioning-Advanced.md) · [Измерение](03-Measurement.md)