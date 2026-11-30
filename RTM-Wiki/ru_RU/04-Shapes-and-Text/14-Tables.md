# Таблицы

Создаёт таблицу с линиями из двумерного списка; определён в `mobject/table.py`. По одному примеру на класс, причём пример `Table` перебирает **все свои параметры конструктора**; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` раньше были «не сняты отдельно», а теперь добавлены.

> **Класс рендеринга ячеек решает, «что можно поместить внутрь»**:
>
> - `Table` по умолчанию использует `Paragraph` (обычный текст)
> - `MathTable` по умолчанию использует `MathTex` (проходит через LaTeX)
> - `MobjectTable` по умолчанию использует тождественную функцию (размещает готовые объекты напрямую)
> - `IntegerTable`/`DecimalTable` по умолчанию используют `Integer`/`DecimalNumber` (**числа**)
>
> Если тип элемента не соответствует классу рендеринга, возникает ошибка (числовой элемент, переданный в `Text`/`MathTex`, вызывает `AttributeError` — та же ловушка, что и в [Матрицах](13-Matrices.md)).
>
> **`Table` наследуется от `VGroup`**: поэтому работают все общие приёмы `VGroup` (`arrange`, `scale`, раскрашивание целиком, индексация элементов); см. [Методы Table](14b-Table-Methods.md) для трёх специфичных для таблиц методов `get_cell` / `add_highlighted_cell` / `create`.

## Параметры

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `table` | `list[list]` | обязательно | двумерное содержимое (элементы должны быть допустимы для `element_to_mobject`) |
| `row_labels` | `list[Mobject] \| None` | `None` | метки строк (в примере заданы два `Text`) |
| `col_labels` | `list[Mobject] \| None` | `None` | метки столбцов |
| `top_left_entry` | `Mobject \| None` | `None` | верхняя левая ячейка; **используется только когда заданы и метки строк, и метки столбцов** |
| `v_buff` | `float` | `0.8` | расстояние между строками; в примере используется `1.6` |
| `h_buff` | `float` | `1.3` | расстояние между столбцами; в примере используется `2.6` |
| `include_outer_lines` | `bool` | `False` | рисовать ли самые внешние линии рамки; в примере сравнивается в сочетании с `include_inner_lines` |
| `include_inner_lines` | `bool` | `True` | рисовать ли внутренние линии сетки |
| `add_background_rectangles_to_entries` | `bool` | `False` | добавить фон **каждой ячейке** |
| `entries_background_color` | `ManimColor` | `BLACK` | цвет фона каждой ячейки; в примере используется `TEAL` |
| `include_background_rectangle` | `bool` | `False` | добавить один фон для **всей таблицы** |
| `background_rectangle_color` | `ManimColor` | `BLACK` | цвет фона всей таблицы; в примере используется `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | класс рендеринга ячеек; в примере заменяется на `Text` |
| `element_to_mobject_config` | `dict` | `{}` | config, передаваемый классу рендеринга (например, `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | config компоновки сетки; в примере используется `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | стиль линий; в примере используется `{"stroke_width": 4, "color": YELLOW}` |

Методы: `get_rows()` / `get_columns()` / `get_entries()` (возвращают подструктуры), `get_horizontal_lines()` / `get_vertical_lines()` (возвращают объекты линий), `set_row_colors(*colors)` / `set_column_colors(*colors)` (раскрашивают по строкам/столбцам), `add_background_to_entries(color)` (добавляет фон каждой ячейке после создания).

#### Пример: перебор 15 параметров конструктора + шесть методов

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        stage = VGroup()   # таблица + подпись текущей секции: сначала убрать предыдущую секцию, чтобы ничего не перекрывалось
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— по умолчанию: рисуются только внутренние линии сетки, ячейки рендерятся через Paragraph ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # параметр "table"
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: внешняя рамка и внутренние линии ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # параметры "include_outer_lines / include_inner_lines"
        show(t2, "outer=True inner=False")

        # —— line_config: стиль линий ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # параметр "line_config"
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # параметр "row_labels"
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # параметр "col_labels"
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # параметр "top_left_entry"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # параметры "v_buff / h_buff"
                   arrange_in_grid_config={"cell_alignment": UP},   # параметр "arrange_in_grid_config"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— два вида фона: фон каждой ячейки + фон всей таблицы ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # параметры "add_background_rectangles_to_entries / entries_background_color"
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # параметры "include_background_rectangle / background_rectangle_color"
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.2)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— методы: чтение строк/столбцов/ячеек, раскраска строк и столбцов, рамка и внутренние сегменты, добавление фона afterwards ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # методы "get_rows / get_columns / get_entries"
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # методы "get_horizontal_lines / get_vertical_lines"
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=0.5)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.3)
        t7.set_column_colors(RED, BLUE)   # метод "set_column_colors(*colors)"
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # метод "set_row_colors(*colors)"
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # метод "add_background_to_entries(color)"
        win.play(Write(t7), run_time=0.5)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: MathTable —— таблица формул =============================
```

Что делает этот код: он меняет один параметр или одну группу параметров за раз, каждая секция сопровождается строкой подписи.

- По умолчанию: только внутренние линии сетки, ячейки проходят через `Paragraph`.
- `include_outer_lines=True` + `include_inner_lines=False`: только внешняя рамка.
- `line_config` изменён на толстые жёлтые линии.
- `row_labels`/`col_labels`/`top_left_entry` заданы вместе.
- `v_buff`/`h_buff` разнесены, плюс `arrange_in_grid_config={"cell_alignment": UP}`.
- Продемонстрирован «фон каждой ячейки `TEAL`».
- Продемонстрирован «фон всей таблицы `GREEN`».
- В последней секции выполняются методы: счётчики из `get_rows/get_columns/get_entries` и `get_horizontal_lines/get_vertical_lines` выводятся как показания, затем по очереди вызываются `set_column_colors`, `set_row_colors` и `add_background_to_entries(TEAL)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> **Примечание:** `top_left_entry` показывается только когда заданы **и** метки строк, **и** метки столбцов (таблица должна оставить для него место в верхнем левом углу); `set_row_colors`/`set_column_colors` — это «кисть раскраски по строке/столбцу», и более поздний вызов перезаписывает цвет более раннего на тех же ячейках.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | обязательно | текст ячеек (проходит через математический режим LaTeX, поэтому можно напрямую писать `r"\frac{a}{b}"`) |
| `element_to_mobject` | `class` | `MathTex` | класс рендеринга ячеек; в примере заменяется на `Text` (переход к обычной текстовой вёрстке) |
| Others | — | — | в точности как в `Table` (в примере используются метки, `line_config`, `v_buff`/`h_buff`, фон каждой ячейки) |

#### Пример: формулы в ячейках / переключение на `Text` / метки + стиль линий + расстояния + фон

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— по умолчанию: ячейки рендерятся через MathTex (математический режим LaTeX) ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True)   # параметр "table"
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: переключение на Text (имеет смысл только для ячеек, которые можно прочитать как текст) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # параметр "element_to_mobject"
                        include_outer_lines=True)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=0.7)

        # —— остальные параметры такие же, как у Table: метки, линии, расстояния, фон ——
        self.clear()   # очистить сцену: убрать таблицу и подпись предыдущей секции вместе
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: MobjectTable —— фигуры в ячейках =====================
```

Что делает этот код: три блока.

- Слева четыре формулы рендерятся с помощью `MathTex` (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), показывая вёрстку математического режима LaTeX.
- Справа `element_to_mobject` заменён на `Text`, и то же содержимое ячеек вёрстается как обычный текст.
- Внизу — полная конфигурация: метки строк и столбцов + `top_left_entry`, все с `MathTex`, толстый оранжевый `line_config`, разнесённые `v_buff`/`h_buff` и фон каждой ячейки `BLUE`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> **Примечание:** строки ячеек `MathTable` **должны быть корректным LaTeX** (неэкранированный символ подчёркивания, `%` и т. п. не компилируются); чтобы вставить обычный текст, используйте `Text` или `element_to_mobject=Text`.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | обязательно | каждая ячейка — готовый Mobject (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | тождественная функция | функция преобразования элементов; в примере задаётся `lambda m: m.copy().scale(0.5)`, чтобы равномерно уменьшить |
| Others | — | — | как в `Table` (в примере используются `v_buff`/`h_buff`/`line_config`) |

#### Пример: размещение готовых объектов / уменьшение с помощью функции преобразования / смешивание фигур и текста

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— element_to_mobject по умолчанию — тождественная функция: разместить готовые объекты напрямую ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # параметр "table"
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=0.9)

        # —— element_to_mobject: единообразное преобразование (здесь каждый объект уменьшается вдвое) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # параметр "element_to_mobject"
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=0.9)

        # —— фигуры + текст смешаны: одна ячейка — объект, другая — текст ——
        self.clear()   # очистить сцену: убрать таблицу и подпись предыдущей секции вместе
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: IntegerTable —— таблица целых чисел ========================
```

Что делает этот код: три блока.

- Слева четыре фигуры размещены напрямую (круг, квадрат, точка, звезда).
- Справа элементы сначала делаются крупнее, а затем передаются в `element_to_mobject=lambda m: m.copy().scale(0.5)`; на экране обе группы одного размера, что показывает, что этот параметр — «функция преобразования для объекта каждой ячейки».
- Внизу текст и фигуры смешаны в одной таблице: одна ячейка — текст, другая — фигура.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> **Примечание:** внутри функции преобразования вызывайте `m.copy()` перед изменением; изменение переданного объекта напрямую также меняет объект, который держит вызывающий код. Линии таблицы — **отдельные объекты** и не масштабируются вместе с ячейками.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | обязательно | целочисленные данные |
| `element_to_mobject` | `class` | `Integer` | класс рендеринга ячеек; в примере заменяется на `DecimalNumber` (числовые элементы принимаются, с `num_decimal_places=0`) |
| Others | — | — | как в `Table` (в примере используются метки строк и столбцов + `color`) |

#### Пример: по умолчанию / переключение на `DecimalNumber` / с метками и цветом

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— по умолчанию: ячейки рендерятся через Integer ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # параметр "table"
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: переключение на DecimalNumber (принимается любой числовой элемент) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # параметры "element_to_mobject / config"
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=0.8)

        # —— остальные параметры такие же, как у Table: метки строк и столбцов + цвет ——
        self.clear()   # очистить сцену: убрать таблицу и подпись предыдущей секции вместе
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: DecimalTable —— таблица десятичных чисел =========================
```

Что делает этот код: три блока.

- Слева целочисленная таблица 2×3, отрисованная стандартным `Integer`.
- Справа она переключена на `DecimalNumber` с `element_to_mobject_config={"num_decimal_places": 0}`, визуально идентична целочисленной версии, что доказывает их эквивалентность.
- Внизу добавлены метки строк и столбцов, разнесены `v_buff`/`h_buff`, и всей таблице задан `color=TEAL`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> **Примечание:** не переключайте числовые элементы на `Text`/`MathTex` (они ожидают строки); вместо этого переключайтесь на другой числовой класс; `color` действует одновременно на ячейки и линии сетки.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | обязательно | десятичные данные |
| `element_to_mobject` | `class` | `DecimalNumber` | класс рендеринга ячеек; в примере заменяется на `Integer` (округлённое отображение) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | config ячеек; в примере используются 3 знака после запятой и `{"font_size": 40}` |
| Others | — | — | как в `Table` |

#### Пример: по умолчанию 1 знак / 3 знака / переключение на `Integer`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # написать заголовок

        # —— по умолчанию num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # параметр "table"
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 3 знака после запятой ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # параметр "element_to_mobject_config"
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: переключение на Integer (принимается любой числовой элемент; здесь выполняется округление) ——
        self.clear()   # очистить сцену: убрать таблицу и подпись предыдущей секции вместе
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # параметр "element_to_mobject"
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=0.8)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: три блока.

- Слева — стандартный 1 знак после запятой.
- Справа `element_to_mobject_config` изменён на `{"num_decimal_places": 3}`, данные сохраняют больше знаков.
- Внизу `element_to_mobject` заменён на `Integer` с `{"font_size": 40}`, поэтому ячейки становятся округлёнными — это показывает, что данный класс таблицы решает только «как числа отображаются по умолчанию».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> **Примечание:** `element_to_mobject_config` — это **полная замена** (не объединение со значениями по умолчанию), поэтому при изменении числа знаков надёжнее также указать `font_size` (именно так и делает пример).

---

См. также: [Методы Table](14b-Table-Methods.md) · [Матрицы](13-Matrices.md) · [Текст](08-Text.md)