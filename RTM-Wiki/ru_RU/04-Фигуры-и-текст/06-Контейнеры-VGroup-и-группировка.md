# Контейнеры: VGroup и группировка

Все эти классы определены в `mobject/types/vectorized_mobject.py`. Для каждого из пяти классов приведён один пример, и каждый пример один раз изменяет все **настраиваемые параметры** этого класса.

Среди них `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` раньше «не имели собственного клипа», а на этот раз они рассмотрены.

> **`VGroup` хранит только векторные объекты**: `VGroup(Circle, ImageMobject("x.png"))` выбрасывает `TypeError: Only values of type VMobject can be added as submobjects of ...`. Чтобы держать вместе с фигурами не-векторные объекты, например изображения, используйте универсальный контейнер `Group` (он не ограничивает тип; см. сравнение примеров ниже).
> **`VDict` индексируется по ключу, а не по позиции**: `vd["c"]` работает, а `vd[2]` выбрасывает `KeyError: 2` — это словарь, а не список.

## Параметры

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | может быть пустым | векторные объекты для упаковки (может быть пустым, а `add` можно вызвать позже); не-`VMobject` (например, `ImageMobject`) выбрасывает `TypeError`, в этом случае используйте `Group` |

Часто используемые методы: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, позиционная индексация `vg[i]` (`-1` — последний) и стилизация всей группы (`set_color_by_gradient` и подобные действуют на все подобъекты).

#### Пример: конструктор / преобразование всей группы / `add`+`remove` / раскраска по индексу / градиент на всю группу

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— конструктор: упаковываем три фигуры вместе ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # параметр "*vmobjects"
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # метод "arrange(direction, buff)"
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— преобразование всей группы: весь набор движется вместе ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # сдвинуть всю группу вправо и увеличить

        # —— add / remove: добавляем и удаляем подобъекты в любой момент (подпись обновляется на месте, без наложения текста) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # метод "add(*vmobjects)"
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # метод "remove(*vmobjects)": убираем квадрат
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— индексация и раскраска по одному: vg[i] — это подобъект ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # позиционная индексация
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— стиль всей группы: действует сразу на все подобъекты ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: VDict —— контейнер с именами ==========================
```

Что делает этот код: сначала круг, квадрат и треугольник упаковываются в `VGroup` и выстраиваются горизонтально с помощью `arrange(RIGHT)`.

- Затем вся группа вместе подвергается `shift`+`scale`, показывая, что «группа ведёт себя как единое целое».
- Затем `add(Dot)` добавляет точку, а `remove(vg[1])` убирает квадрат, так что содержимое контейнера может меняться в любой момент.
- Вторая группа — семь точек, раскрашенных в красный/бирюзовый/золотой через `vg2[0]`, `vg2[3]` и `vg2[-1]` соответственно, а в конце вся группа получает `set_color_by_gradient`, чтобы показать общий эффект.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> Примечание: `arrange` **заново раскладывает** всю группу, а не только добавленный элемент, поэтому после `add` обычно нужно ещё раз вызвать `arrange`. Стиль всей группы меняет только стиль, но не относительные позиции.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | начальные пары ключ-значение: словарь или список `[("key", mob), ...]` (в примере используются оба варианта) |
| `show_keys` | `bool` | `False` | показывать ли каждый ключ текстом рядом с его подобъектом; в примере сравниваются `True`/`False` |

Часто используемые методы: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; получайте подобъекты по **ключу** (`vd["c"]`) — при использовании позиционного индекса возникает `KeyError: 2`.

#### Пример: словарная форма / форма списка / получение по ключу / три метода добавления и удаления

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— словарная форма + show_keys=True: ключ показывается рядом с каждым подобъектом ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # параметры "mapping_or_iterable / show_keys"
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— форма списка пар ключ-значение + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # параметр "mapping_or_iterable", передан итерируемый объект
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— получение по ключу: vd["c"] возвращает этот подобъект ——
        vd["c"].set_color(YELLOW)   # получить подобъект по индексу/ключу
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: добавляем и удаляем в любой момент (обратите внимание: по ключу, а не по индексу) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # метод "add(mapping)"
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # метод "add_key_value_pair(key, value)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # получение по ключу: vd3["s2"]
        vd3.remove("t")   # метод "remove(key)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: перечисляем подобъекты и двигаем их всех вместе ——
        subs = vd3.get_all_submobjects()   # метод "get_all_submobjects()"
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: DashedVMobject —— пунктир =================================
```

Что делает этот код: эта группа примеров показывает несколько способов использования `VDict`.

- Первый использует словарь `{"c": circle, "s": square}` с `show_keys=True`, и ключ каждой фигуры появляется рядом с ней на экране.
- Второй использует `[("tri", …), ("dot", …)]` с `show_keys=False`.
- Затем `vd["c"].set_color(YELLOW)` получает этот подобъект по ключу и перекрашивает его.
- Наконец `add({"s2": …})`, `add_key_value_pair("c2", …)` и `remove("t")` демонстрируют добавление и удаление, а количество из `get_all_submobjects()` выводится как показание.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> Примечание: текст с именем ключа, добавляемый при `show_keys=True`, тоже является подобъектом и `arrange`/`shift`-ится вместе с остальными, поэтому при анимации помните, что они тоже входят в группу. `get_all_submobjects()` также считает текст ключей, поэтому количество может быть больше, чем «число фигур».

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | обязателен | объект, который нужно сделать пунктирным (не только прямые линии; круги, прямоугольники и кривые тоже работают) |
| `num_dashes` | `int` | `15` | число штрихов; в примере сравниваются 10 / 40 |
| `dashed_ratio` | `float` | `0.5` | доля, которую занимает сплошная часть; при `0.1` получается пунктир из точек |
| `dash_offset` | `float` | `0` | начальное смещение (откуда на пути начинаются штрихи) |
| `color` | `ManimColor` | `WHITE` | цвет |
| `equal_lengths` | `bool` | `True` | равны ли сегменты по длине; при `False` деление идёт пропорционально длине дуги (длинные сегменты становятся длиннее) |

#### Пример: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / другая фигура

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— num_dashes: число штрихов (10 против 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # параметры "vmobject / num_dashes"
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: доля сплошной части (0.5 против 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # параметр "dashed_ratio"
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: начальное смещение (откуда на пути начинаются штрихи) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # параметр "dash_offset", по умолчанию 0
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: сегменты неравные (длинные по-прежнему следуют пропорции длины дуги) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # параметр "equal_lengths"
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— не только круги: пунктирным можно сделать любой векторный объект ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: VectorizedPoint —— невидимый якорь ====================
```

Что делает этот код: одна и та же дуга используется для демонстрации нескольких сравнений параметров подряд.

- `num_dashes` равно 10 и 40, чтобы показать число штрихов.
- `dashed_ratio` равно 0.5 и 0.1, причём последнее даёт точечную линию.
- `dash_offset` равно 0 и 0.5, что сдвигает штрихи целиком вдоль пути.
- `equal_lengths=False` делит пропорционально длине дуги, поэтому длинные сегменты становятся длиннее.
- Наконец, пунктирным делается и прямоугольник, что доказывает независимость от типа фигуры.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> Примечание: `dashed_ratio` — это «доля одного сегмента, которая является сплошной», поэтому `num_dashes=20, dashed_ratio=0.5` выглядит плотнее. `equal_lengths=False` не даёт разницы на объекте с равными длинами дуг, например на круге, и становится заметным только на эллипсе или изогнутом пути.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | положение точки |
| `color` | `ManimColor` | `BLACK` | цвет (по умолчанию чёрный, поэтому она почти не видна) |
| `fill_opacity` | `float` | `0` | непрозрачность заливки; в примере задаётся `1.0`, чтобы получилась маленькая видимая точка |
| `stroke_width` | `float` | `0` | ширина обводки; в примере задаётся `0` (только заливка) |
| `artificial_width` | `float` | `0.01` | **сообщаемая ширина** (влияет на `p.width` и математику выравнивания, а не на реально рисуемый размер); в примере используется `0.8` |
| `artificial_height` | `float` | `0.01` | сообщаемая высота; в примере используется `0.5` |

Методы: `get_location()`, `set_location(new_loc)`. Часто используется как якорь для позиционирования или ориентир для выравнивания.

#### Пример: невидима по умолчанию / раздувание сообщаемого размера / превращение в видимую точку / перемещение в качестве якоря

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— по умолчанию: полностью невидима, но занимает очень маленький "сообщаемый размер" ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # параметр "location"
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: раздуваем "сообщаемый размер" ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # параметры "artificial_width / artificial_height"
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: её можно нарисовать и как маленькую видимую точку ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # параметры "color / fill_opacity / stroke_width"
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: перемещаем её как якорь ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # метод "set_location(new_loc)"
        win.play(FadeIn(target), run_time=0.9)

        # —— используем якорь для позиционирования другого объекта: переносим прямоугольник туда, где он теперь ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # метод "get_location()"
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: CurvesAsSubmobjects —— разбиение на сегменты ============
```

Что делает этот код:

- Первая точка использует параметры по умолчанию, и на экране ничего не появляется, но серый прямоугольник, построенный из её `p.width`/`p.height`, отмечает её «сообщаемый размер» (0.01×0.01).
- У второй точки `artificial_width`/`artificial_height` увеличены до 0.8×0.5, и серый прямоугольник заметно больше — это показывает, что эти два параметра меняют только **сообщаемый размер**, а не изображение.
- Только когда у третьей точки включены `color=RED, fill_opacity=1`, она рисуется как маленькая видимая точка.
- Наконец `p.set_location(...)` перемещает первую точку в левый нижний угол, а `box.animate.move_to(p.get_location())` заставляет серый прямоугольник следовать за ней, демонстрируя «якорь + позиционирование через `get_location()`».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> Примечание: по умолчанию она и невидима, и имеет размер всего 0.01, поэтому когда вы добавляете её в `VGroup` и вызываете `arrange`, не ожидайте, что она создаст промежуток — чтобы получить промежуток, увеличьте `artificial_width/height`.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | обязателен | объект для разбиения; число получившихся подобъектов = число его сегментов подкривых (в примере печатается количество сегментов) |

Разбивает каждый сегмент подкривой составного объекта-пути на отдельный подобъект, что удобно для работы по сегментам (анимация по сегментам, раскраска по сегментам).

#### Пример: разбиение круга + раскраска по сегментам + перемещение по сегментам + цвет по сегментам у `Star`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— круг состоит из нескольких сегментов кривых Безье: после разбиения их можно пересчитать по одному ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # параметр "vmobject"
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— раскраска по сегментам: каждый сегмент — отдельный подобъект ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— анимация по сегментам: немного раздвигаем каждый сегмент, доказывая их независимость ——

        # —— разбиваем более сложный объект: многосегментные прямые линии `Star` тоже можно красить по сегментам ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # параметр "vmobject"
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— градиент на разбитых сегментах: раскраска по сегментам удобнее ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- Круг передаётся в `CurvesAsSubmobjects`, и подпись печатает число сегментов (8 сегментов кривых Безье у круга).
- Затем `cs[i].set_color(...)` красит каждый сегмент по-разному, а `cs[i].shift(...)` немного раздвигает их, доказывая независимость.
- Вторая группа разбивает `Star` (10 прямых сегментов), подпись так же печатает количество сегментов, и в конце разбитые сегменты получают градиент на всю группу.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> Примечание: разбитые подобъекты **остаются исходными сегментами кривой** (просто отдельными объектами), поэтому `shift` их всех вместе заставляет их распадаться — это и есть самый частый способ использования (для «разлетающихся сегментов / подсветки по сегментам»).

---

См. также: [Базовые фигуры](01-Базовые-фигуры-1-дуги-окружности-и-точки.md) · [Многоугольники и звёзды](03-Многоугольники-и-звёзды-1-семейство-Polygram.md) · [Стили VMobject](07-Стили-VMobject-1-заливка-обводка-и-стиль-всего-объекта.md)
