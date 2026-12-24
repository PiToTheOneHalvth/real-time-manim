# Métodos de Table

Los cuatro métodos de instancia de [Tablas](14-Tablas.md): añadir un bloque de resaltado a una celda, extraer una celda, obtener un bloque de fondo "ya resaltado" y la propia animación de entrada organizada de la tabla. Un ejemplo por método.

> **La posición `pos` es `(row, column)`, con base 1**: `(1, 1)` es la celda superior izquierda; a diferencia del indexado de Python (que empieza en 0), los cuatro métodos usan este mismo sistema de coordenadas.

## Parámetros

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la posición de la celda `(row, column)`, con base 1; el ejemplo añade una en `(1, 2)` y otra en `(2, 1)` |
| `color` | `ManimColor` | `YELLOW` | color del bloque de resaltado; el ejemplo usa `YELLOW` / `BLUE` |
| `**kwargs` | `Any` | — | se pasa al bloque de fondo (`BackgroundRectangle`); el ejemplo usa `fill_opacity=0.4` |

Añade un **resaltado de fondo** a la tabla en el sitio y devuelve la propia tabla (por lo que se puede encadenar); el bloque de resaltado se transforma entonces junto con la tabla.

#### Ejemplo: dos celdas, dos colores, añadiendo `fill_opacity`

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos ubica con (row, column) (base 1), color es el color del bloque de resaltado ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # los parámetros "pos / color"
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs se pasa al bloque de fondo (p. ej. fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # el parámetro "**kwargs"
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: get_cell / get_highlighted_cell —— extraer una celda =====
```

Qué hace este código: coloca primero una tabla de 2×2 y luego `add_highlighted_cell((1, 2), color=YELLOW)` resalta la celda superior derecha. Después, `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` resalta la celda inferior izquierda y la hace semitransparente; `**kwargs` llega directamente al bloque de fondo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> Nota: el bloque de resaltado es un **subobjeto de la tabla**, por lo que un `scale`/`shift`/`set_row_colors` posterior sobre la tabla lo mueve junto con ella; llamarlo repetidamente sobre la misma celda apila un nuevo bloque de fondo (no reemplaza el anterior).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la posición de la celda `(row, column)`, con base 1; el ejemplo usa `(1, 2)` |
| `**kwargs` | `Any` | — | se pasa al `Polygon` devuelto (p. ej. `color=`, `fill_opacity=`) |

Devuelve el **polígono** de la celda (`Polygon`), que se puede colorear o animar por sí solo; resulta útil para "resaltar solo el borde/relleno de esta celda".

#### Ejemplo: extraer una celda y colorearla por sí sola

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: obtener el polígono de la celda y cambiar su estilo por sí solo ——
        cell = t.get_cell((1, 2))   # el parámetro "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: obtener directamente el bloque de fondo "ya resaltado" ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # los parámetros "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: create —— la animación de entrada organizada de la tabla ========
```

Qué hace este código: construye una tabla de 2×2, `cell = t.get_cell((1, 2))` extrae el polígono de la celda superior derecha y `cell.animate.set_fill(RED, 0.45)` pinta solo esa celda de rojo. Después, `get_highlighted_cell((2, 2), TEAL)` obtiene directamente el bloque de fondo de la celda inferior derecha y lo hace aparecer con un fundido.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Nota: `get_cell` devuelve el **polígono de la celda** (con un trazo visible), que no es lo mismo que el **rectángulo de fondo** de `get_highlighted_cell`; para "una celda con color de fondo", este último es más sencillo (se encarga por usted de `buff`/`fill_opacity` de `BackgroundRectangle`).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la posición de la celda `(row, column)`, con base 1; el ejemplo usa `(2, 2)` |
| `color` | `ManimColor` | `YELLOW` | color del bloque de fondo; el ejemplo usa `TEAL` |
| `**kwargs` | `Any` | — | se pasa a `BackgroundRectangle` (p. ej. `fill_opacity=`, `buff=`) |

Devuelve un objeto **rectángulo de fondo** (no se añade a la tabla por sí mismo; use `FadeIn`/`add` usted mismo), útil cuando quiere obtenerlo primero y decidir cuándo mostrarlo.

#### Ejemplo: obtener el bloque de fondo y hacerlo aparecer con un fundido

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: obtener el polígono de la celda y cambiar su estilo por sí solo ——
        cell = t.get_cell((1, 2))   # el parámetro "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: obtener directamente el bloque de fondo "ya resaltado" ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # los parámetros "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: create —— la animación de entrada organizada de la tabla ========
```

Qué hace este código: la segunda mitad de la misma escena que la entrada anterior; `hl = t.get_highlighted_cell((2, 2), color=TEAL)` obtiene el bloque de fondo de la celda inferior derecha y luego `win.play(FadeIn(hl))` lo hace aparecer. Como lo que devuelve es un mobject normal, también puede hacer primero `hl.set_opacity(0)` y animarlo después.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Nota: el objeto que devuelve **no** se añade automáticamente a la tabla; para que el resaltado se transforme junto con la tabla, haga `t.add(hl)`; para mostrarlo solo temporalmente, use `FadeIn` directamente.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | la proporción de retardo entre los grupos (líneas / etiquetas / celdas); el `0.15` del ejemplo hace que aparezcan casi simultáneamente |
| `line_animation` | `class` | `Create` | la animación de entrada para las líneas de la cuadrícula; el ejemplo la cambia a `Write` |
| `label_animation` | `class` | `Write` | la animación de entrada para las etiquetas de fila y columna |
| `element_animation` | `class` | `Create` | la animación de entrada para el contenido de las celdas |
| `entry_animation` | `class` | `FadeIn` | la animación para las entradas de celda completa |
| `**kwargs` | `Any` | — | se pasa al `AnimationGroup` interno (p. ej. `run_time=`) |

Devuelve un **`AnimationGroup`** para pasar directamente a `win.play(...)`; ofrece más sensación de capas, de "primero las líneas y luego la escritura", que `Create(table)`.

#### Ejemplo: el `create()` predeterminado y `create(lag_ratio=0.15, line_animation=Write)`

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
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— create() predeterminado: líneas Create, etiquetas Write, elementos Create, entradas FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation se pueden reemplazar ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # los parámetros "lag_ratio / line_animation"
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la primera tabla es simplemente `win.play(t1.create())`, que muestra el orden predeterminado "líneas → etiquetas → celdas". La segunda tabla cambia a `t2.create(lag_ratio=0.15, line_animation=Write)`; al reducir `lag_ratio`, los grupos comienzan casi al mismo tiempo, y las líneas adquieren la sensación de escritura de `Write`; el contraste entre ambas es muy claro.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> Nota: `create()` devuelve un **grupo de animación**, no la tabla en sí; el objeto de tabla aún debe construirse primero (no haga `add` de la tabla a la escena antes de `win.play`, o aparecerá dos veces).

---

Véase también: [Tablas](14-Tablas.md) · [Matrices](13-Matrices.md) · [Text](08-Text.md)
