# Аннотации фигурными скобками

Семейство аннотаций для «нарисовать фигурную скобку рядом с объектом + подпись»: определено в `mobject/svg/brace.py`; запись в руководстве — `BraceText` (`BraceWithText` не существует). По одному примеру на класс, и каждый пример один раз изменяет каждый из **настраиваемых параметров** этого класса.

> **kwargs методов `get_text` / `get_tex` передаются только в `put_at_tip`**: внутри `Brace.get_text(*text, **kwargs)` все `**kwargs` передаются в `put_at_tip(mob, **kwargs)` (что в итоге превращается в `mob.next_to(..., **kwargs)`), поэтому `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` вызывают `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'`.
> Размер шрифта/цвет нужно задавать **после получения объекта обратно**: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; напрямую можно передавать только параметры `next_to`, такие как `buff` и `aligned_edge`.

## Параметры

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | обязательно | аннотируемый объект (скобка автоматически принимает его положение и длину) |
| `direction` | `array-like` | `DOWN` | ориентация скобки; в примере показаны все четыре направления `DOWN`/`UP`/`LEFT`/`RIGHT` |
| `buff` | `float` | `0.2` | отступ от объекта; в примере значение `0.9` сравнивается со значением по умолчанию |
| `sharpness` | `float` | `2` | насколько острым является угол; в примере используется `6` (более острый кончик, более резкий переход) |
| `stroke_width` | `float` | `0` | ширина обводки; в примере используется `2` |
| `fill_opacity` | `float` | `1.0` | непрозрачность заливки; в примере используется `0.5` |
| `background_stroke_width` | `float` | `0` | ширина фоновой обводки; в примере используется `10` (более толстое внешнее кольцо) |
| `background_stroke_color` | `ManimColor` | `BLACK` | цвет фоновой обводки; в примере используется `RED` |

Методы: `get_text(*text, **kwargs)` (помещает `Tex` на кончик и возвращает его), `get_tex(*tex, **kwargs)` (то же самое, но с `MathTex`), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (координаты кончика), `get_direction()` (вектор ориентации).

#### Пример: четыре направления / `buff` + `sharpness` / обводка и заливка / пять методов

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— direction: с какой стороны объекта находится скобка ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # параметр "direction"
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # параметры "mobject / direction"
            lbl = br.get_text(name, buff=0.06)   # метод "get_text": kwargs передаются только в put_at_tip (т.е. в buff у next_to)
            lbl.scale(0.55).set_color(GREY_B)   # размер шрифта/цвет Tex нужно задавать после (get_text не принимает эти kwargs)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # четыре направления появляются одно за другим
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: отступ от объекта, острота угла ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # параметры "buff / sharpness"
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # метод "get_text"
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # параметры "stroke_width / fill_opacity / background_*"
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # метод "get_text" (Tex работает в математическом режиме: не добавляйте подчёркивания в строку)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— методы: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # метод "get_tex": переключиться на подпись MathTex
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # метод "get_tip()": получить координаты кончика
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # метод "get_direction()": получить вектор ориентации
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # подпись кончика и подпись get_tex занимают одну позицию; сначала уберите старую
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # метод "put_at_tip(mob)": поместить объект на кончик
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: BraceText —— скобка + обычный текст за один шаг ==========
```

Что делает этот код: четыре раздела.

- Первый раздел рисует по одной скобке на одном и том же квадрате для каждого из четырёх значений `direction` и пишет название направления на каждой скобке с помощью `get_text`.
- Во втором `buff` увеличивается до 0.9, а `sharpness` — до 6; скобка заметно дальше, а кончик острее.
- Третий добавляет скобку к горизонтальной линии и одновременно меняет `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) и `background_stroke_color` (RED).
- Последний раздел демонстрирует методы: `get_tex` для подписи-формулы, `get_tip()` для получения координат кончика и рисования жёлтой точки, `get_direction()` для вывода вектора ориентации в виде показания и `put_at_tip()` для размещения другого объекта на кончике.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> Примечание: когда `sharpness` слишком мал (например, 1), кончик становится тупым и выглядит как дуга; `background_stroke_*` рисует толстую границу на **внешнем** кольце скобки (`stroke_width` — это внутреннее кольцо), поэтому два слоя могут быть разных цветов.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `obj` | `Mobject` | обязательно | аннотируемый объект |
| `text` | `str \| Mobject` | обязательно | текст аннотации |
| `label_constructor` | `class` | `Text` | класс отрисовки текста; в примере он переключается на `MathTex` для сравнения (`MathTex` проходит через LaTeX, поэтому формулы выглядят аккуратнее) |
| `brace_direction` | `array-like` | `DOWN` | ориентация скобки; в примере используются `RIGHT` / `UP` |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | размер шрифта подписи; в примере используются `24` / `60` |
| `buff` | `float` | `0.2` | отступ между скобкой и объектом; в примере используется `0.7` |
| `brace_config` | `dict \| None` | `None` | стиль, передаваемый внутреннему `Brace`; в примере используется `{"color": ORANGE}` |

Это версия `BraceLabel` с `Text`: она за один раз создаёт «скобку + обычный текст», причём текст автоматически размещается сразу за кончиком.

#### Пример: по умолчанию / переключение на `MathTex` / направление + отступ + стиль / крупный шрифт

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— по умолчанию: label_constructor=Text, скобка снизу ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # параметры "obj / text"
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # текст автоматически размещается сразу за кончиком

        # —— label_constructor: переключить подпись на MathTex ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # параметр "label_constructor"
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: направление, отступ, стиль скобки ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # параметры "brace_direction / buff / brace_config"
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— скобка сверху, с более крупным шрифтом ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # параметр "font_size"
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: BraceLabel —— подпись MathTex по умолчанию + четыре метода =======
```

Что делает этот код: четыре квадрата, каждый с `BraceText`.

- Первый — по умолчанию: подпись `Text`, скобка снизу.
- Во втором `label_constructor` переключается на `MathTex`, а подпись получает `a^2`.
- В третьем задаются `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`.
- В четвёртом `font_size` увеличивается до 60, а скобка направлена вверх.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> Примечание: `**kwargs` из `BraceText` передаются в `BraceLabel`, поэтому здесь доступны все параметры `BraceLabel` (`brace_direction`, `font_size`, `buff`, `brace_config`).

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `obj` | `Mobject` | обязательно | аннотируемый объект |
| `text` | `str \| Mobject` | обязательно | содержимое подписи (строка проходит через LaTeX, поэтому по умолчанию формулы можно писать напрямую) |
| `brace_direction` | `array-like` | `DOWN` | ориентация скобки; в примере используется `LEFT` |
| `label_constructor` | `class` | `MathTex` | класс отрисовки подписи (`BraceText` — это тот же класс, переключённый на `Text`) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | размер шрифта подписи; в примере используется `30` |
| `buff` | `float` | `0.2` | отступ |
| `brace_config` | `dict \| None` | `None` | стиль скобки; в примере используется `{"color": TEAL}` |

Методы: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (группа анимаций, которая одновременно вводит скобку и подпись), `change_label(*text)` (изменить только подпись), `change_brace_label(obj, *text)` (изменить объект + подпись), `shift_brace(obj)` (заново прикрепить скобку к объекту).

#### Пример: по умолчанию / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— по умолчанию: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # параметры "obj / text"
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # метод "creation_anim"

        # —— change_label: заменить текст подписи ——
        old_label = bl.label   # входная анимация добавляет старую подпись в сцену отдельно: при смене подписи её тоже нужно убрать
        bl.change_label(r"\sqrt{2}")   # метод "change_label(*text)"
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: переместить скобку на другую сторону (текст следует за ней) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # параметры "brace_direction / font_size / brace_config"
        bl.shift_brace(sq)   # метод "shift_brace(obj)": заново прикрепить к объекту
        win.play(GrowFromCenter(bl2), run_time=0.6)   # ещё одна слева для сравнения

        # —— change_brace_label: изменить объект + подпись ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # метод "change_brace_label(obj, *text)"
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: BraceBetweenPoints —— отметка расстояния между двумя точками
```

Что делает этот код: он задаёт квадрату `BraceLabel` по умолчанию (подпись `MathTex` `2 \times 2`) и сразу вводит её с помощью `creation_anim()`, затем по очереди демонстрирует три метода.

- `change_label(r"\sqrt{2}")` заменяет текст.
- Для сравнения создаётся ещё один экземпляр, направленный влево, с бирюзовой скобкой, а между делом один раз вызывается `shift_brace(sq)`, чтобы продемонстрировать «заново прикрепить к объекту».
- Наконец, экземпляр подписи перемещается на другой зелёный квадрат с помощью `change_brace_label(sq2, "moved")`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> Примечание: `change_label` / `change_brace_label` / `shift_brace` все **сразу изменяют объект** (это не анимации); чтобы увидеть процесс, затем выполните `win.play(bl.creation_anim())` или отдельно примените `Write`/`Transform` к `bl.label`.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point_1` | `array-like` | обязательно | конечная точка 1 |
| `point_2` | `array-like` | обязательно | конечная точка 2 |
| `direction` | `array-like` | `ORIGIN` | ориентация (при `ORIGIN` автоматически выбирается направление, перпендикулярное соединительной линии); в примере используются `DOWN` / `UP` / `LEFT` |

Он не зависит от Mobject и рисует скобку прямо между двумя точками, что удобно для аннотирования «расстояния между двумя точками / некоторого интервала»; его также можно подписать с помощью `get_text` / `get_tex`.

#### Пример: горизонтальные `DOWN`/`UP` + подпись-формула + вертикальный `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— direction=DOWN: под двумя горизонтальными точками ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # параметры "point_1 / point_2 / direction"
        lbl = bb.get_text("distance")   # метод "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: над той же парой точек ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # параметр переключён на UP
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: использовать формулу как подпись; тот же объект может просто получить подпись ——
        lbl2 = bb2.get_tex(r"\Delta x")   # метод "get_tex"
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— две вертикальные точки + направление LEFT ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: ArcBrace —— изогнутая скобка ===============================
```

Что делает этот код: он рисует скобки между двумя синими точками слева и справа, по одному разу для каждого из трёх направлений.

- Сначала снизу (`direction=DOWN`), с подписью `get_text("distance")`.
- Затем одна над той же парой точек (`direction=UP`), с переключением на `get_tex(r"\Delta x")`.
- Наконец, одна слева от двух вертикально расположенных точек с `direction=LEFT`, с подписью `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> Примечание: когда `direction` равен `ORIGIN` (значение по умолчанию), скобка сама находит направление «перпендикулярно соединительной линии»; но если сама линия наклонная, результат может быть менее интуитивным, чем при явном указании направления, поэтому для наклонных линий лучше явно задавать `UP`/`DOWN`.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | аннотируемая дуга; при `None` используется **единичная окружность** (это демонстрирует последний раздел примера) |
| `direction` | `array-like` | `RIGHT` | ориентация скобки (снаружи/внутри дуги); в примере используются `RIGHT` / `LEFT` |

Изогнутая скобка, рисуемая вдоль дуги; используется для аннотирования угла/сегмента дуги; её также можно подписать с помощью `get_text`.

#### Пример: два направления `RIGHT`/`LEFT` + пользовательская дуга + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— добавить скобку к дуге: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # параметры "arc / direction"
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: переходит на другую сторону дуги ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # параметр переключён на LEFT
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— с собственной дугой: более крупная дуга + подпись ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # метод "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: по умолчанию единичная окружность ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # параметр "arc=None"
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: три блока.

- К дуге 90° слева добавляется скобка (`direction=RIGHT`), затем на той же дуге для сравнения добавляется ещё одна с `direction=LEFT`.
- Справа рисуется ещё одна дуга 90° со скобкой, а угол подписывается с помощью `get_text("90 deg")`.
- Наконец, в `arc` ничего не передаётся, и получается скобка, охватывающая единичную окружность, с подписью `arc=None (unit circle)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> Примечание: радиус скобки у `ArcBrace` следует за дугой, поэтому чем короче дуга, тем более плоской будет скобка; при аннотировании угла обычно задают `direction` с внешней стороны дуги (значение по умолчанию `RIGHT` является внешним).

---

См. также: [Углы и выносные блоки](04-Angles-and-Callout-Boxes.md) · [Подписанные аннотации](04b-Labeled-Annotations.md) · [Изображения и SVG](15-Images-and-SVG.md)