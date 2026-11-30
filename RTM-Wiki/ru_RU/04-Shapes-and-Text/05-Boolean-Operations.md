# Булевы операции

Эти классы определены в `mobject/geometry/boolean_ops.py`; и вход, и выход — `VMobject`; пути фигур должны быть замкнутыми и допускать заливку.

Для каждой из четырёх функций приведён один пример; каждый пример рисует «входные фигуры → результат» рядом и по ходу один раз меняет стилевые `**kwargs`.

> **Результат — новый объект**: все четыре функции возвращают **совершенно новый** `VMobject`, то есть контур объединения / разности / пересечения / симметричной разности. Исходные переданные объекты не изменяются — в каждом примере исходные `a`/`b` снова выводятся на экран без изменений для сравнения.
>
> Стилевые `**kwargs` (`color`, `stroke_width`, `.set_fill(...)` и т. п.) действуют непосредственно на возвращаемое значение.

## Параметры

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | обязательно | фигуры, участвующие в объединении (не менее 2); в примере показаны случаи с 2 и 3 фигурами |
| `**kwargs` | — | — | стиль, передаваемый результирующему `VMobject`; в примере используются `color=GOLD, stroke_width=6` и `.set_fill(GOLD, 0.85)` |

Union: объединяет несколько фигур в один контур, сохраняя только один слой там, где они перекрываются.

#### Пример: 2 фигуры / 3 фигуры / стилевые kwargs / исходные объекты не изменены

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        # —— объединение двух фигур: перекрытие сохраняет только один слой контура ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # параметр "*vmobjects"
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=0.5)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=0.6)

        # —— объединение трёх фигур: по-прежнему только один контур ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.6)

        # —— стилевые kwargs: объединение — тоже обычный VMobject ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # параметр "**kwargs"
        win.play(FadeIn(src2), run_time=0.4)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.6)

        # —— исходные объекты не изменены: снова выложить a / b как было, для сравнения ——
        originals = VGroup(a.copy(), b.copy()).move_to([2.7, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(0.4))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: Difference — разность ===============================
```

Что делает этот код: на экране располагаются четыре блока сравнения.

- Вверху слева сначала выводятся участвующие круг и квадрат (с бледной заливкой для сравнения), а справа располагается результат `Union(a, b, color=GREEN)`.
- Затем `Union(c, d, e)` применяется к трём фигурам, и у результата по-прежнему только один внешний контур.
- Внизу слева применяются и `color=GOLD, stroke_width=6`, и `.set_fill(GOLD, 0.85)`, что доказывает: возвращаемое значение — обычный `VMobject`.
- Наконец, исходные `a`/`b` снова выводятся на экран, и их формы полностью не изменены.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> Примечание:
>
> - Участвующие фигуры должны быть **замкнутыми**; `Circle`/`Square`/`Polygon` подходят; с незамкнутым объектом вроде `Line` результат ненадёжен.
> - Число контурных путей в объединении равно числу «видимых границ», поэтому это не простое «наложение слоёв» фигур.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `subject` | `VMobject` | обязательно | основная фигура, из которой вычитают |
| `clip` | `VMobject` | обязательно | фигура, которой вычитают (вырезают её из основной фигуры) |
| `**kwargs` | — | — | стиль результата; в примере используются `color=PURPLE, stroke_width=6` |

Difference: вычитает из `subject` часть, перекрывающуюся с `clip`. **У вычитания есть направление**, поэтому перестановка двух параметров даёт другой результат.

#### Пример: круг минус квадрат / квадрат минус круг / стилевые kwargs / вырезание отверстия для кольца

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        # —— subject минус clip: квадрат выкусывает кусок из круга ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # параметры "subject / clip"
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=0.7)

        # —— переставлено: квадрат минус круг (у вычитания есть направление) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=0.7)

        # —— стилевые kwargs ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # параметр "**kwargs"
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=0.7)

        # —— вырезание: когда clip полностью внутри subject, результат — "дырка" ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([2.7, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([2.7, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # внутренний круг остаётся пустым = кольцо
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: Intersection — пересечение ===========================
```

Что делает этот код: четыре примера по очереди показывают ключевые моменты разности.

- Первый — «квадрат выкусывает кусок из круга».
- Второй меняет параметры местами (квадрат минус круг), и полученная фигура явно отличается — это показывает, что порядок важен.
- Третий применяет `color`/`stroke_width`/`.set_fill`.
- Четвёртый помещает `clip` целиком внутрь `subject`, вырезая отверстие размером с внутренний круг — получается ровно кольцо.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> Примечание:
>
> - `Difference` выполняет одно булево вычитание и не «превращает» автоматически фигуру в кольцо; кольцо — естественный результат того, что «внутренний круг вырезан полностью».
> - Чтобы вырезать несколько отверстий, вычитайте несколько раз или переключитесь на `Exclusion` для симметричной разности.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | обязательно | фигуры, участвующие в пересечении (не менее 2); в примере используются 2 и 3 |
| `**kwargs` | — | — | стиль результата; в примере используются `color=ORANGE, stroke_width=6` |

Intersection: сохраняет только общую область, где перекрываются все фигуры.

#### Пример: два круга / три круга / стилевые kwargs / полностью разнесённый пустой результат

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        # —— две фигуры: сохранить только общую область ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # параметр "*vmobjects"
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=0.7)

        # —— три фигуры: общая область меньше ——
        c = Circle(radius=0.85, color=TEAL).move_to([2.1, 1.4, 0])
        d = Circle(radius=0.85, color=GREEN).move_to([3.3, 1.4, 0])
        e = Circle(radius=0.85, color=PURPLE).move_to([2.7, 0.4, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8).move_to([2.7, 1.3, 0])
        win.play(FadeIn(three), FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.7)

        # —— стилевые kwargs ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # параметр "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.7)

        # —— если перекрытия нет, пересечение пусто: дать небольшую подсказку (пустой результат ничего не рисует) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=0.5)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=0.5)
        win.play(Wait(0.4))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: Exclusion — симметричная разность ======================
```

Что делает этот код: четыре примера рисуют по одному случаю.

- Два круга слева дают область-«линзу» посередине.
- Три круга справа вверху пересекаются, и общая область меньше.
- Внизу слева используются квадрат и круг, а также применяется стиль.
- Внизу справа два круга размещены полностью порознь; в пересечении ничего нет, поэтому на экране остаётся только строка пояснения — так что отсутствие новой фигуры на картинке — **нормальный результат**, а не сбой рендеринга.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> Примечание:
>
> - Когда фигуры вообще не пересекаются, результат — пустой объект: он всё равно возвращает `VMobject`, просто у него нет видимых точек.
> - При написании анимации не ждите, пока выполните `Create`/`Write` для него, чтобы обнаружить, что там «ничего нет», — сначала убедитесь, что две фигуры действительно перекрываются.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `subject` | `VMobject` | обязательно | основная фигура |
| `clip` | `VMobject` | обязательно | фигура, с которой берётся симметричная разность с основной фигурой |
| `**kwargs` | — | — | стиль результата; в примере используются `color=PURPLE, stroke_width=6` |

Симметричная разность (XOR): сохраняет части `subject` и `clip`, которые **не** перекрываются, а перекрытие вырезает.

#### Пример: круг и квадрат / круг и круг (два полумесяца) / стилевые kwargs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        # —— круг и квадрат: сохранить только неперекрывающиеся части (вырезать перекрытие) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # параметры "subject / clip"
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=0.7)

        # —— два круга: получаются два полумесяца (XOR) ——
        c = Circle(radius=0.85, color=ORANGE).move_to([2.2, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([3.2, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.6, 1.2, 0])
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2),
                 FadeIn(Text("Exclusion(circle, circle) = two crescents", font_size=18, color=GREY_B).next_to(ex2, DOWN, buff=0.25)), run_time=0.7)

        # —— стилевые kwargs ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # параметр "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: три примера.

- Первый берёт симметричную разность круга и квадрата, и перекрывающаяся область вырезается.
- Второй берёт симметричную разность двух пересекающихся кругов и даёт два полумесяца, слева и справа — так XOR выглядит на практике.
- Третий применяет `color`/`stroke_width`/`.set_fill`, показывая, что возвращаемое значение — обычный `VMobject`, как и у трёх других функций.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> Примечание: `Exclusion(a, b)` и `Union(a, b)` — точные дополнения: один сохраняет только неперекрывающиеся части, другой — только контур объединения.
>
> Эту пару часто используют вместе для «вырезающей подсветки»: сначала рисуют `Union`, затем накладывают `Exclusion`, и визуально получается «общий контур + вырезанное пересечение».

---

См. также: [Многоугольники и звёзды](03-Polygons-and-Stars.md) · [Прямоугольники и особые многоугольники](03b-Rectangles-and-Special-Polygons.md) · [Стили VMobject](07-VMobject-Styles.md)