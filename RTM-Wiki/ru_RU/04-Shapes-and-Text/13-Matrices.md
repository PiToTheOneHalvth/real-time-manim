# Матрицы

Рендерит двумерный список как матрицу со скобками (`mobject/matrix.py`): скобки отрисовываются через LaTeX, а элементы по умолчанию — через `MathTex`. По одному примеру на функцию, а пример `Matrix` перебирает **все параметры своего конструктора**.

> **`font_size` не является параметром матрицы**: `Matrix(..., font_size=40)` вызывает `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` (`**kwargs` в итоге доходит до `Mobject.__init__`).
> Чтобы изменить размер шрифта элементов, используйте `element_to_mobject_config={"font_size": …}`.
> Когда элементы — **числа**, не заменяйте `element_to_mobject` на `Text`/`MathTex` (они ожидают строки, а `Text(1.2)` вызывает `AttributeError: 'int' object has no attribute 'find'`); для числовых элементов используйте `DecimalNumber`/`Integer`.

## Параметры

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | двумерные данные; элементы задаются строками (по умолчанию рендерятся через `MathTex`) или числами |
| `v_buff` | `float` | `0.8` | межстрочный интервал; значение `1.6` в примере раздвигает строки для сравнения |
| `h_buff` | `float` | `1.3` | интервал между столбцами; в примере используется `2.6` |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | **горизонтальный** интервал между скобками и содержимым; в примере используется `0.8` |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | **вертикальный** интервал между скобками и содержимым; в примере используется `0.7` |
| `add_background_rectangles_to_entries` | `bool` | `False` | добавляет фоновый блок для **каждого элемента** |
| `include_background_rectangle` | `bool` | `False` | добавляет фон для **всей матрицы** |
| `element_to_mobject` | `class`/`callable` | `MathTex` | класс рендеринга элементов; если элементы матрицы — **числа**, используйте класс, принимающий числа (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | config, передаваемый классу рендеринга элементов (например, `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | угол выравнивания элемента внутри ячейки; в примере `UL` сравнивается со значением по умолчанию `DR` |
| `left_bracket` | `str` | `"["` | форма левой скобки; в примере она меняется на `"("` и `r"\langle"` |
| `right_bracket` | `str` | `"]"` | форма правой скобки; в паре с `r"\rangle"` |
| `stretch_brackets` | `bool` | `True` | растягиваются ли скобки вместе с высотой матрицы; при `False` скобки высокой узкой матрицы больше не увеличиваются |
| `bracket_config` | `dict` | `{}` | config стиля скобок; в примере используется `{"color": ORANGE}` |

Методы: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` возвращают соответствующие структуры; `set_row_colors(*colors)` / `set_column_colors(*colors)` задают цвет по строке/столбцу; `add_background_to_entries()` добавляет фон каждой ячейке после построения.

#### Пример: перебор двенадцати параметров конструктора + три метода

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        stage = VGroup()   # матрица + подпись предыдущего шага: исчезают перед следующим шагом, чтобы ничего не перекрывалось
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.25)
            stage = grp

        # —— параметры по умолчанию: целочисленная матрица 2x2 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: интервалы строк и столбцов ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: интервал между скобками и содержимым ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: замена форм скобок ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: скобки больше не растягиваются по высоте (заметно на высокой узкой матрице) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: замена класса рендеринга элементов ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: замена угла выравнивания внутри ячейки (видно, когда элементы разного размера) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: изменить только стиль скобок ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— методы: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.25)   # сначала очистить сравнение предыдущего шага
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=0.5)
        m.set_column_colors(RED, BLUE)   # метод "set_column_colors(*colors)"
        win.play(Write(m), run_time=0.3)
        win.play(FadeOut(m), run_time=0.25)
        m2.set_row_colors(GREEN, PURPLE)   # метод "set_row_colors(*colors)"
        m2.add_background_to_entries()   # метод "add_background_to_entries()"
        win.play(Write(m2), run_time=0.5)   # цвета строк + фоновый блок для каждой ячейки
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.3)   # методы "get_entries / get_rows / get_columns / get_brackets"
        win.play(Wait(0.4))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: DecimalMatrix —— матрица десятичных чисел ========================
```

«Что делает этот код»: он перебирает одну и ту же матрицу 2×2 по разделам.

- Сначала вид по умолчанию, затем по одному: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (круглые скобки, угловые скобки), `stretch_brackets`, два вида фонового блока, `element_to_mobject`, `element_alignment_corner` и `bracket_config`; под каждым разделом есть строка с подписью параметров.
- Последний раздел демонстрирует методы: `set_column_colors` задаёт цвет по столбцу, `set_row_colors` — по строке, `add_background_to_entries()` добавляет фон после построения, а затем длины `get_entries/get_rows/get_columns/get_brackets` выводятся одной строкой показаний.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> Примечание: `**kwargs` доходит вплоть до `Mobject.__init__`, поэтому такой ключ, как `font_size`, который «выглядит так, будто должен существовать», на самом деле вызывает `TypeError`. Скобки рисуются через LaTeX — `stretch_brackets=False` только останавливает растягивание, форма всё равно проходит через LaTeX — поэтому стиль скобок также можно окрасить через `bracket_config`.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | числовые данные (числа с плавающей точкой) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | класс рендеринга элементов. **Можно** указать `DecimalNumber` (по умолчанию) или другой класс, принимающий числа (например, `Integer`); не указывайте `Text`/`MathTex` — `Text(1.2)` вызывает `AttributeError` |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | config элементов; в примере по одному разу используются 1 / 3 / 0 знаков после запятой |

#### Пример: 1 знак / 3 знака / 0 знаков + переключение на рендеринг `Integer`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— по умолчанию: element_to_mobject=DecimalNumber, num_decimal_places=1 в config ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=0.6)   # по умолчанию 1 знак после запятой

        # —— element_to_mobject_config: изменить на 3 знака после запятой ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=0.6)   # оставить 3 знака

        # —— element_to_mobject_config: 0 знаков после запятой = округлённое отображение ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=0.6)   # 0 знаков = округлённое отображение

        # —— element_to_mobject: заменить весь класс (переключиться на рендеринг Integer, элементы станут целыми) ——
        # не подставляйте Text/MathTex: они ожидают строки, а элементы DecimalMatrix — числа с плавающей точкой,
        # поэтому Text(1.2) сразу вызывает AttributeError (проверено).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.8)
        win.play(FadeOut(d3), FadeOut(cap3), run_time=0.25)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=0.6)   # переключиться на рендеринг Integer (десятичные знаки исчезают)
        win.play(Wait(0.4))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: IntegerMatrix —— целочисленная матрица =======================
```

«Что делает этот код»: три десятичные матрицы отличаются только `num_decimal_places` внутри `element_to_mobject_config` — 1 знак (по умолчанию), 3 знака (сохраняется больше десятичных знаков) и 0 знаков (округлённое отображение). Матрица с 0 знаков размещена в том же месте, что и последняя с `element_to_mobject=Integer`, показывая, что обе отображаются одинаково.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> Примечание: `element_to_mobject_config` — это **полная замена**, а не слияние со значениями по умолчанию, поэтому при изменении количества знаков безопаснее также записать `font_size` (именно так и делает пример).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | числовые данные |
| `element_to_mobject` | `class`/`callable` | `Integer` | класс рендеринга элементов; в примере он заменяется на `DecimalNumber`, чтобы элементы набирались как десятичные числа (`Text`/`MathTex` вызывают ошибку на числовых элементах) |
| Другие | — | — | то же, что в `Matrix` (в примере используются `v_buff` / `h_buff`) |

#### Пример: по умолчанию / переключение на `DecimalNumber` / интервалы строк и столбцов

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— по умолчанию: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=0.6)

        # —— element_to_mobject: переключиться на рендеринг DecimalNumber (элементы набираются как десятичные) ——
        # не подставляйте Text/MathTex: они ожидают строки, а элементы матрицы — числа, поэтому Text(1)
        # вызывает AttributeError (проверено одинаково на обоих движках).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=0.6)

        # —— остальные параметры такие же, как у Matrix: v_buff / h_buff тоже работают ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: MobjectMatrix —— элементы — произвольные Mobject =====
```

«Что делает этот код»: слева значение по умолчанию (целочисленный рендеринг), а справа `element_to_mobject` заменяется на `DecimalNumber` с `num_decimal_places=1`, поэтому у элементов появляются десятичные точки; третья матрица 2×3 меняет `v_buff`/`h_buff`, доказывая, что остальные параметры полностью общие с `Matrix`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> Примечание: класс рендеринга по умолчанию у `IntegerMatrix` — `Integer` (самый естественный выбор для целочисленных элементов); чтобы показать десятичные числа, не используйте `IntegerMatrix`, а сразу берите `DecimalMatrix`.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | required | каждая ячейка — **готовый Mobject** (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | тождественная функция (`lambda m: m`) | функция преобразования элемента; в примере задаётся `lambda m: m.copy().scale(0.5)`, чтобы уменьшить всё вдвое |
| Другие | — | — | то же, что в `Matrix` (в примере используются `v_buff` / `h_buff`) |

#### Пример: размещение готовых объектов / уменьшение через функцию преобразования

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— element_to_mobject по умолчанию — тождественная функция: готовые объекты размещаются напрямую ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=0.9)

        # —— element_to_mobject: передать функцию преобразования (здесь она уменьшает всё вдвое) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # параметр "element_to_mobject"
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=0.9)
        win.play(Wait(0.5))   # подождать, чтобы сравнить две группы
        win.close()   # закрыть окно RTM


# ===== Пример 5: get_det_text —— заголовок определителя ======================
```

«Что делает этот код»: верхняя группа размещает четыре готовых объекта прямо как элементы матрицы, передавая только интервалы. Элементы нижней группы сначала делаются крупнее, а затем передаются в `element_to_mobject=lambda m: m.copy().scale(0.5)`; на экране обе группы одного размера — это показывает, что параметр является «функцией преобразования для объекта каждой ячейки» и может использоваться для единообразного масштабирования, перекрашивания или копирования.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> Примечание: внутри функции преобразования вызывайте `m.copy()` перед изменением; изменение переданного объекта напрямую также изменит тот объект, который держит вызывающая сторона.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | required | уже построенный объект матрицы (используется для чтения знака и размера) |
| `determinant` | `int \| str \| None` | `None` | значение определителя; при `None` записывается только `det(...)`, а если задано — `det(A) = value` |
| `background_rect` | `bool` | `False` | добавлять ли этому тексту фоновый прямоугольник |
| `initial_scale_factor` | `float` | `2` | начальный масштаб (в примере сравниваются `1.0` / `1.4`) |

#### Пример: только det / со значением / с фоном и увеличенный

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=0.5)   # сначала разместить матрицу

        # —— determinant=None: записывается только det(...) ——
        d0 = get_det_text(m, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # параметры "matrix / initial_scale_factor"
        win.play(FadeIn(d0), run_time=0.4)

        # —— determinant получает значение: записывается det(A) = value ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # параметр "determinant"
        win.play(FadeOut(d0), FadeIn(d1), run_time=0.4)

        # —— background_rect=True: добавляет этому тексту чёрный фон ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4).next_to(m, DOWN, buff=0.5)   # параметры "background_rect / initial_scale_factor"
        win.play(FadeOut(d1), FadeIn(d2), run_time=0.5)   # увеличенный текст с фоном
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 6: matrix_to_tex_string —— преобразование в строку LaTeX =====
```

«Что делает этот код»: после размещения матрицы 2×2 `get_det_text` вызывается три раза — в первый раз `determinant` не передаётся (только `det(...)`), во второй передаётся `-2` (записывается `det(A) = -2`), а в третий передаются и `background_rect=True`, и увеличенный `initial_scale_factor`, поэтому текст получает фон и больший размер шрифта.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> Примечание: функция возвращает `VGroup` (текст + необязательный фоновый блок), поэтому его можно сразу позиционировать через `next_to(matrix, DOWN)` и применять к нему `FadeIn`/`Transform` целиком.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | двумерные данные; возвращает **строку LaTeX без скобок** в виде голого массива |

#### Пример: преобразование двух размеров массива в строки и вывод их на экран

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— единственный параметр — двумерные данные; возвращается str (голый массив, без скобок) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # параметр "matrix"
            lbl = Text(s.replace(" ", ""), font_size=20, color=TEAL).move_to([0, 0.9 - i * 1.8, 0])
            cap = Text("matrix_to_tex_string(%d x %d)" % data.shape,
                       font_size=18, color=GREY_B).next_to(lbl, DOWN, buff=0.25)
            win.play(FadeIn(lbl), FadeIn(cap), run_time=0.5)   # вывести строку прямо на экран
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 7: matrix_to_mobject —— преобразование в объект MathTex ======
```

«Что делает этот код»: массивы 2×2 и 2×3 каждый преобразуются в строку LaTeX, и сама строка выводится прямо на экран (подпись указывает размер массива) — это низкоуровневая функция, к которой стоит обращаться, когда вы «хотите собрать LaTeX самостоятельно», сверх `MathTex(..., tex_to_color_map=...)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> Примечание: возвращаемая строка **не содержит скобок** (это не объект матрицы); если нужны скобки, напишите `\left[` / `\right]` самостоятельно или просто используйте `Matrix`.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | двумерные данные; возвращает `MathTex`, который можно сразу вывести на экран (тоже без скобок) |

#### Пример: преобразование целочисленного и десятичного массива в объекты

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— снова единственный параметр — двумерные данные; возвращается MathTex, который можно сразу вывести на экран / анимировать ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # параметр "matrix"
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=0.7)   # набор голого массива (без скобок)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=0.7)   # десятичные числа тоже набираются
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: два массива каждый становятся объектом `MathTex` и выводятся через `Write` — целочисленный отображается как есть, а десятичный набирается LaTeX; поскольку это обычные `MathTex`, с ними можно продолжать работать через `set_color_by_tex`, `Transform` и так далее.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> Примечание: единственное отличие от `matrix_to_tex_string` — возвращается строка или готовый объект; ни то, ни другое не содержит скобок, поэтому используйте `Matrix`, если нужны скобки.

---

См. также: [LaTeX](09-LaTeX.md) · [Числа и переменные](12-Numbers-and-Variables.md) · [Таблицы](14-Tables.md)