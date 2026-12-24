# Методы Table

Четыре метода экземпляра [Таблицы](14-Таблицы.md): добавление блока подсветки в ячейку, извлечение ячейки, получение «уже подсвеченного» фонового блока и собственная упорядоченная анимация появления таблицы. По одному примеру на метод.

> **Позиция `pos` задаётся как `(row, column)` и отсчитывается с 1**: `(1, 1)` — это верхняя левая ячейка; в отличие от индексации Python (которая начинается с 0), все четыре метода используют одну и ту же систему координат.

## Параметры

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | позиция ячейки `(row, column)`, отсчёт с 1; в примере добавляются блоки в `(1, 2)` и `(2, 1)` |
| `color` | `ManimColor` | `YELLOW` | цвет блока подсветки; в примере используются `YELLOW` / `BLUE` |
| `**kwargs` | `Any` | — | передаётся в фоновый блок (`BackgroundRectangle`); в примере используется `fill_opacity=0.4` |

Добавляет **фоновую подсветку** к таблице на месте и возвращает саму таблицу (поэтому вызов можно объединять в цепочку); затем блок подсветки трансформируется вместе с таблицей.

#### Пример: две ячейки, два цвета, добавление `fill_opacity`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # вывести заголовок

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos задаёт позицию через (row, column) (с отсчётом от 1), color — цвет блока подсветки ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # параметры "pos / color"
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs передаётся в фоновый блок (например, fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # параметр "**kwargs"
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: get_cell / get_highlighted_cell —— извлечение ячейки =====
```

Что делает этот код: сначала размещается таблица 2×2, затем `add_highlighted_cell((1, 2), color=YELLOW)` подсвечивает верхнюю правую ячейку. Затем `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` подсвечивает нижнюю левую ячейку и делает её полупрозрачной — `**kwargs` попадает прямо в фоновый блок.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> **Примечание**: блок подсветки является **подобъектом таблицы**, поэтому последующие `scale`/`shift`/`set_row_colors` таблицы перемещают его вместе с ней; при повторном вызове для одной и той же ячейки добавляется новый фоновый блок (старый не заменяется).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | позиция ячейки `(row, column)`, отсчёт с 1; в примере используется `(1, 2)` |
| `**kwargs` | `Any` | — | передаётся в возвращаемый `Polygon` (например, `color=`, `fill_opacity=`) |

Возвращает **полигон** ячейки (`Polygon`), который можно отдельно окрашивать или анимировать — удобно для «подсветки только рамки/заливки этой ячейки».

#### Пример: извлечение ячейки и её отдельное окрашивание

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # вывести заголовок

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: получить полигон ячейки и отдельно изменить его стиль ——
        cell = t.get_cell((1, 2))   # параметр "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: напрямую получить "уже подсвеченный" фоновый блок ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # параметры "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: create —— упорядоченная анимация появления таблицы ========
```

Что делает этот код: создаётся таблица 2×2, `cell = t.get_cell((1, 2))` извлекает полигон верхней правой ячейки, а `cell.animate.set_fill(RED, 0.45)` окрашивает только эту ячейку в красный. Затем `get_highlighted_cell((2, 2), TEAL)` напрямую получает фоновый блок нижней правой ячейки и проявляет его.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> **Примечание**: `get_cell` возвращает **полигон ячейки** (с видимой обводкой), и это не то же самое, что **фоновый прямоугольник** из `get_highlighted_cell`; для «ячейки с цветным фоном» проще второй вариант (он сам обрабатывает `buff`/`fill_opacity` у `BackgroundRectangle`).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | позиция ячейки `(row, column)`, отсчёт с 1; в примере используется `(2, 2)` |
| `color` | `ManimColor` | `YELLOW` | цвет фонового блока; в примере используется `TEAL` |
| `**kwargs` | `Any` | — | передаётся в `BackgroundRectangle` (например, `fill_opacity=`, `buff=`) |

Возвращает объект **фонового прямоугольника** (он не добавляется в таблицу сам; выполните `FadeIn`/`add` самостоятельно), удобно, когда нужно сначала получить его, а потом решить, когда показывать.

#### Пример: получение фонового блока и его появление

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # вывести заголовок

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: получить полигон ячейки и отдельно изменить его стиль ——
        cell = t.get_cell((1, 2))   # параметр "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: напрямую получить "уже подсвеченный" фоновый блок ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # параметры "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: create —— упорядоченная анимация появления таблицы ========
```

Что делает этот код: это вторая половина той же сцены, что и в предыдущем пункте — `hl = t.get_highlighted_cell((2, 2), color=TEAL)` получает фоновый блок нижней правой ячейки, затем `win.play(FadeIn(hl))` показывает его. Поскольку возвращается обычный mobject, можно также сначала выполнить `hl.set_opacity(0)`, а анимировать позже.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> **Примечание**: возвращаемый объект **не** добавляется в таблицу автоматически — чтобы подсветка трансформировалась вместе с таблицей, выполните `t.add(hl)`; чтобы просто показать её временно, используйте `FadeIn` напрямую.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | коэффициент задержки между группами (линии / метки / ячейки); значение `0.15` в примере заставляет их появляться почти одновременно |
| `line_animation` | `class` | `Create` | анимация появления линий сетки; в примере заменяется на `Write` |
| `label_animation` | `class` | `Write` | анимация появления меток строк и столбцов |
| `element_animation` | `class` | `Create` | анимация появления содержимого ячеек |
| `entry_animation` | `class` | `FadeIn` | анимация появления целых ячеек |
| `**kwargs` | `Any` | — | передаётся во внутренний `AnimationGroup` (например, `run_time=`) |

Возвращает **`AnimationGroup`**, который можно сразу передать в `win.play(...)` — это даёт более выраженное ощущение слоёв «сначала линии, затем текст», чем `Create(table)`.

#### Пример: `create()` по умолчанию и `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # вывести заголовок

        # —— create() по умолчанию: линии Create, метки Write, элементы Create, целые ячейки FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation можно заменить ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # параметры "lag_ratio / line_animation"
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: для первой таблицы просто вызывается `win.play(t1.create())`, что показывает порядок по умолчанию «линии → метки → ячейки». Для второй таблицы используется `t2.create(lag_ratio=0.15, line_animation=Write)` — при уменьшенном `lag_ratio` группы стартуют почти одновременно, а линии приобретают эффект письма, характерный для `Write`; контраст между ними очень заметен.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> **Примечание**: `create()` возвращает **группу анимаций**, а не саму таблицу — объект таблицы всё равно нужно сначала создать (не добавляйте таблицу в сцену через `add` до `win.play`, иначе она появится дважды).

---

См. также: [Таблицы](14-Таблицы.md) · [Матрицы](13-Матрицы.md) · [Text](08-Text.md)
