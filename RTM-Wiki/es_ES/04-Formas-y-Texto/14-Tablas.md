# Tablas

Genera una tabla con líneas a partir de una lista 2D; definida en `mobject/table.py`. Un ejemplo por clase, y el ejemplo de `Table` recorre **todos sus parámetros de constructor**; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` solían ser "no filmados por separado" y ahora se han añadido.

> **La clase de renderizado de celdas decide "qué puede ir dentro"**:
>
> - `Table` usa `Paragraph` por defecto (texto plano)
> - `MathTable` usa `MathTex` por defecto (pasa por LaTeX)
> - `MobjectTable` usa la función identidad por defecto (coloca objetos ya hechos directamente)
> - `IntegerTable`/`DecimalTable` usan `Integer`/`DecimalNumber` por defecto (**números**)
>
> Si el tipo de un elemento no coincide con la clase de renderizado, se produce un error (un elemento numérico entregado a `Text`/`MathTex` lanza `AttributeError`, la misma trampa que en [Matrices](13-Matrices.md)).
>
> **`Table` hereda de `VGroup`**: por lo tanto, todas las técnicas generales de `VGroup` (`arrange`, `scale`, colorear todo el conjunto, indexación por subíndices) funcionan; véase [Métodos de Table](14b-Métodos-de-Table.md) para los tres métodos específicos de tabla `get_cell` / `add_highlighted_cell` / `create`.

## Parámetros

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `table` | `list[list]` | obligatorio | contenido 2D (los elementos deben ser aceptables para `element_to_mobject`) |
| `row_labels` | `list[Mobject] \| None` | `None` | etiquetas de fila (el ejemplo da dos `Text`) |
| `col_labels` | `list[Mobject] \| None` | `None` | etiquetas de columna |
| `top_left_entry` | `Mobject \| None` | `None` | la celda superior izquierda; **solo se puede usar cuando se dan tanto las etiquetas de fila como las de columna** |
| `v_buff` | `float` | `0.8` | espaciado entre filas; el ejemplo usa `1.6` |
| `h_buff` | `float` | `1.3` | espaciado entre columnas; el ejemplo usa `2.6` |
| `include_outer_lines` | `bool` | `False` | si se dibujan las líneas del marco exterior; el ejemplo lo compara en combinación con `include_inner_lines` |
| `include_inner_lines` | `bool` | `True` | si se dibujan las líneas internas de la cuadrícula |
| `add_background_rectangles_to_entries` | `bool` | `False` | añadir un fondo a **cada celda** |
| `entries_background_color` | `ManimColor` | `BLACK` | color de fondo por celda; el ejemplo usa `TEAL` |
| `include_background_rectangle` | `bool` | `False` | añadir un fondo para **toda la tabla** |
| `background_rectangle_color` | `ManimColor` | `BLACK` | color de fondo de toda la tabla; el ejemplo usa `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | clase de renderizado de celdas; el ejemplo la cambia a `Text` |
| `element_to_mobject_config` | `dict` | `{}` | la config que se pasa a la clase de renderizado (p. ej. `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | config de disposición en cuadrícula; el ejemplo usa `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | estilo de línea; el ejemplo usa `{"stroke_width": 4, "color": YELLOW}` |

Métodos: `get_rows()` / `get_columns()` / `get_entries()` (devuelven las subestructuras), `get_horizontal_lines()` / `get_vertical_lines()` (devuelven los objetos de línea), `set_row_colors(*colors)` / `set_column_colors(*colors)` (colorear por fila/columna), `add_background_to_entries(color)` (añadir un fondo a cada celda después).

#### Ejemplo: recorrido por los 15 parámetros del constructor + seis métodos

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        stage = VGroup()   # tabla + pie de foto de la sección actual: desvanecer primero la sección anterior para que nada se superponga
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— predeterminado: solo se dibujan las líneas internas de la cuadrícula, las celdas se renderizan con Paragraph ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # el parámetro "table"
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: marco exterior y líneas internas ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # los parámetros "include_outer_lines / include_inner_lines"
        show(t2, "outer=True inner=False")

        # —— line_config: estilo de línea ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # el parámetro "line_config"
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # el parámetro "row_labels"
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # el parámetro "col_labels"
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # el parámetro "top_left_entry"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # los parámetros "v_buff / h_buff"
                   arrange_in_grid_config={"cell_alignment": UP},   # el parámetro "arrange_in_grid_config"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— dos tipos de fondo: fondo por celda + fondo de toda la tabla ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # los parámetros "add_background_rectangles_to_entries / entries_background_color"
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # los parámetros "include_background_rectangle / background_rectangle_color"
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.7)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— métodos: lectura de filas/columnas/celdas, coloreado de filas y columnas, marco y segmentos internos, añadir un fondo después ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # los métodos "get_rows / get_columns / get_entries"
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # los métodos "get_horizontal_lines / get_vertical_lines"
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=1.0)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.8)
        t7.set_column_colors(RED, BLUE)   # el método "set_column_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # el método "set_row_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # el método "add_background_to_entries(color)"
        win.play(Write(t7), run_time=1.0)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: MathTable —— una tabla de fórmulas =============================
```

Qué hace este código: intercambia un parámetro o un grupo de parámetros a la vez, cada sección con una línea de pie de foto.

- Predeterminado: solo las líneas internas de la cuadrícula, las celdas pasan por `Paragraph`.
- `include_outer_lines=True` + `include_inner_lines=False`: solo el marco exterior.
- `line_config` cambiado a líneas amarillas gruesas.
- `row_labels`/`col_labels`/`top_left_entry` dados juntos.
- `v_buff`/`h_buff` separados, más `arrange_in_grid_config={"cell_alignment": UP}`.
- Se demuestra "fondo por celda `TEAL`".
- Se demuestra "fondo de toda la tabla `GREEN`".
- La última sección ejecuta los métodos: los recuentos de `get_rows/get_columns/get_entries` y `get_horizontal_lines/get_vertical_lines` se imprimen como lecturas, luego `set_column_colors`, `set_row_colors` y `add_background_to_entries(TEAL)` por turnos.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> Nota: `top_left_entry` solo se muestra cuando se dan **tanto** las etiquetas de fila como las de columna (la tabla tiene que dejarle sitio en la esquina superior izquierda); `set_row_colors`/`set_column_colors` son "colorear a brochazos por fila/columna", y una llamada posterior sobrescribe el color de una anterior en las mismas celdas.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | obligatorio | texto de celda (pasa por el modo matemático de LaTeX, así que `r"\frac{a}{b}"` se puede escribir directamente) |
| `element_to_mobject` | `class` | `MathTex` | clase de renderizado de celdas; el ejemplo la cambia a `Text` (cambiando a composición tipográfica de texto ordinario) |
| Otros | — | — | exactamente los mismos que `Table` (el ejemplo usa etiquetas, `line_config`, `v_buff`/`h_buff`, un fondo por celda) |

#### Ejemplo: celdas de fórmula / cambiado a `Text` / etiquetas + estilo de línea + espaciado + fondo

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— predeterminado: las celdas se renderizan con MathTex (modo matemático de LaTeX) ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True, fill_opacity=0)   # the "table" parameter
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: cambiar a Text (solo tiene sentido para celdas que se pueden leer como texto) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # el parámetro "element_to_mobject"
                        include_outer_lines=True, fill_opacity=0)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=1.3)

        # —— los parámetros restantes son iguales que en Table: etiquetas, líneas, espaciado, fondo ——
        self.clear()   # limpiar el escenario: quitar juntos la tabla y el pie de foto de la sección anterior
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
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).next_to(mt3, DOWN, buff=0.35)), run_time=0.8)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: MobjectTable —— formas en las celdas =====================
```

Qué hace este código: tres bloques.

- A la izquierda, se renderizan cuatro fórmulas con `MathTex` (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), mostrando la composición tipográfica del modo matemático de LaTeX.
- A la derecha, `element_to_mobject` se cambia a `Text`, y el mismo contenido de celdas se compone como texto ordinario.
- El de abajo es una configuración completa: etiquetas de fila y columna + `top_left_entry`, todo con `MathTex`, un `line_config` naranja grueso, `v_buff`/`h_buff` separados y un fondo por celda `BLUE`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> Nota: las cadenas de celda de `MathTable` **deben ser LaTeX válido** (un guion bajo sin escapar, `%`, etc. no compila); para poner texto ordinario, use `Text` o `element_to_mobject=Text`.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | obligatorio | cada celda es un Mobject ya hecho (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | la función identidad | función de conversión de elementos; el ejemplo da `lambda m: m.copy().scale(0.5)` para reducir uniformemente |
| Otros | — | — | los mismos que `Table` (el ejemplo usa `v_buff`/`h_buff`/`line_config`) |

#### Ejemplo: colocar objetos ya hechos / reducir con una función de conversión / mezclar formas y texto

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— el element_to_mobject predeterminado es la función identidad: colocar objetos ya hechos directamente ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # el parámetro "table"
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=1.6)

        # —— element_to_mobject: una conversión uniforme (aquí cada objeto se reduce a la mitad) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # el parámetro "element_to_mobject"
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=1.6)

        # —— formas + texto mezclados: una celda un objeto, una celda texto ——
        self.clear()   # limpiar el escenario: quitar juntos la tabla y el pie de foto de la sección anterior
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: IntegerTable —— una tabla de enteros ========================
```

Qué hace este código: tres bloques.

- A la izquierda se colocan cuatro formas directamente (círculo, cuadrado, punto, estrella).
- A la derecha los elementos se hacen más grandes primero y luego se pasan a `element_to_mobject=lambda m: m.copy().scale(0.5)`; en pantalla los dos grupos tienen el mismo tamaño, lo que muestra que este parámetro es "la función de conversión para el objeto de cada celda".
- El de abajo mezcla texto y formas en la misma tabla, una celda texto y otra forma.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> Nota: dentro de la función de conversión, llame a `m.copy()` antes de modificar; modificar directamente el objeto pasado también cambia el que tiene el llamador. Las líneas de la tabla son **objetos separados** y no se escalan junto con las celdas.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | obligatorio | datos enteros |
| `element_to_mobject` | `class` | `Integer` | clase de renderizado de celdas; el ejemplo la cambia a `DecimalNumber` (se aceptan elementos numéricos, con `num_decimal_places=0`) |
| Otros | — | — | los mismos que `Table` (el ejemplo usa etiquetas de fila y columna + `color`) |

#### Ejemplo: predeterminado / cambio a `DecimalNumber` / con etiquetas y coloreado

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— predeterminado: las celdas se renderizan con Integer ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # el parámetro "table"
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: cambiar a DecimalNumber (se acepta cualquier elemento numérico) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # los parámetros "element_to_mobject / config"
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=1.5)

        # —— los parámetros restantes son iguales que en Table: etiquetas de fila y columna + color ——
        self.clear()   # limpiar el escenario: quitar juntos la tabla y el pie de foto de la sección anterior
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).next_to(it3, DOWN, buff=0.35)), run_time=0.8)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: DecimalTable —— una tabla de decimales =========================
```

Qué hace este código: tres bloques.

- A la izquierda, una tabla de enteros de 2×3 renderizada con el `Integer` predeterminado.
- A la derecha se cambia a `DecimalNumber` con `element_to_mobject_config={"num_decimal_places": 0}`, visualmente idéntica a la versión entera, lo que demuestra que ambas son equivalentes.
- El de abajo añade etiquetas de fila y columna, separa `v_buff`/`h_buff` y da a toda la tabla `color=TEAL`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> Nota: no cambie elementos numéricos a `Text`/`MathTex` (esperan cadenas); cambie a otra clase numérica; `color` actúa sobre las celdas y las líneas de la cuadrícula al mismo tiempo.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | obligatorio | datos decimales |
| `element_to_mobject` | `class` | `DecimalNumber` | clase de renderizado de celdas; el ejemplo la cambia a `Integer` (visualización redondeada) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | config de celda; el ejemplo usa 3 decimales y `{"font_size": 40}` |
| Otros | — | — | los mismos que `Table` |

#### Ejemplo: 1 decimal predeterminado / 3 decimales / cambio a `Integer`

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— num_decimal_places=1 predeterminado ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # el parámetro "table"
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 3 decimales ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # el parámetro "element_to_mobject_config"
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: cambiar a Integer (se acepta cualquier elemento numérico; aquí redondea) ——
        self.clear()   # limpiar el escenario: quitar juntos la tabla y el pie de foto de la sección anterior
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # el parámetro "element_to_mobject"
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: tres bloques.

- A la izquierda, 1 decimal predeterminado.
- A la derecha `element_to_mobject_config` se cambia a `{"num_decimal_places": 3}`, y los datos conservan más decimales.
- El de abajo cambia `element_to_mobject` a `Integer` con `{"font_size": 40}`, por lo que las celdas se redondean — mostrando que esta clase de tabla solo decide "cómo se renderizan los números por defecto".

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> Nota: `element_to_mobject_config` es un **reemplazo completo** (no se combina con los valores predeterminados), así que al cambiar el número de decimales lo más seguro es escribir también `font_size` (que es lo que hace el ejemplo).

---

Véase también: [Métodos de Table](14b-Métodos-de-Table.md) · [Matrices](13-Matrices.md) · [Text](08-Text.md)
