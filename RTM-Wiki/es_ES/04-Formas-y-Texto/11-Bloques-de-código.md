# Bloques de código

`Code` renderiza un fragmento de código fuente en un bloque de código **con resaltado de sintaxis** (basado en Pygments, 50 esquemas de color), para mostrar código en pantalla. Un ejemplo para cada una de las dos funciones.

> **Dos formas de construirlo**: `code_string=` toma la cadena de código fuente directamente (todos los ejemplos lo usan), mientras que `code_file=` toma una ruta de archivo (y lee el archivo); elija una de las dos. Si se omite `language`, se infiere de la extensión del archivo, así que con la construcción mediante cadena es mejor escribirlo explícitamente.

## Parámetros

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | lee un archivo como fuente; una alternativa a `code_string` |
| `code_string` | `str \| None` | `None` | proporciona la cadena de código fuente directamente (el ejemplo la usa; `\n` para un salto de línea, `\t` para una indentación) |
| `language` | `str \| None` | `None` | el nombre del lenguaje para el resaltado de sintaxis (`"python"`, `"javascript"`…); si se omite, se infiere de la extensión del archivo |
| `formatter_style` | `str \| Style` | `"vim"` | el esquema de color; el ejemplo usa `"vim"` / `"monokai"`; véase `Code.get_styles_list()` para las opciones |
| `tab_width` | `int` | `4` | ancho de tabulación (cuántos caracteres ocupa un `\t`); el ejemplo usa `8` |
| `add_line_numbers` | `bool` | `True` | indica si se muestran los números de línea |
| `line_numbers_from` | `int` | `1` | el primer número de línea; el ejemplo comienza en `10` |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | el estilo de fondo: `rectangle` es un bloque de color plano, `window` parece una ventana con una barra de título |
| `background_config` | `dict \| None` | `None` | estilo que se pasa al rectángulo de fondo (p. ej. `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | configuración que se pasa al `Paragraph` interno (p. ej. la fuente) |

Devuelve un `Code` (un `VGroup`: el fondo más cada línea de texto), que puede `scale`/`move_to` como un todo, o recuperar subobjetos por línea para colorearlos individualmente.

#### Ejemplo: language / números de línea / tabulaciones / estilo de fondo / esquema de color / ambas config

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— code_string + language: tab_width=4 por defecto, números de línea activados, fondo rectangle ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # los parámetros "code_string / language"
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=1.5)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # el parámetro "tab_width"
                  add_line_numbers=True, line_numbers_from=10)   # los parámetros "add_line_numbers / line_numbers_from"
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        cap2 = Text("tab_width=8, numbering from 10", font_size=18, color=GREY_B).next_to(c2, UP, buff=0.3)
        win.play(Write(c2), FadeIn(cap2), run_time=1.3)
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: un fondo estilo ventana y un esquema de color ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # el parámetro "background"
                  formatter_style="monokai")   # el parámetro "formatter_style"
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        cap3 = Text('background="window"', font_size=18, color=GREY_B).next_to(c3, DOWN, buff=0.3)
        win.play(Write(c3), FadeIn(cap3), run_time=1.3)

        # —— background_config / paragraph_config: pasar estilos ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # el parámetro "background_config"
                  paragraph_config={"font": "monospace"})   # el parámetro "paragraph_config"
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=1.2)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: Code.get_styles_list —— los esquemas de color disponibles =====
```

Qué hace este código: cada uno de los cuatro bloques de código demuestra un grupo de parámetros.

- El primero es el más simple `language="python"` (tabulaciones de ancho 4 por defecto, números de línea activados, fondo rectangle).
- El inferior izquierdo establece `tab_width` en 8 y comienza los números de línea en 10.
- El inferior derecho combina `background="window"` con `formatter_style="monokai"`, mostrando claramente la base estilo ventana y el esquema oscuro.
- El último bloque pasa tanto `background_config` (trazo teal, relleno 0.3) como `paragraph_config` (fuente monoespaciada).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> Nota: indente las líneas dentro de `code_string` con espacios o con `\t`; mezclarlos hace que `tab_width` parezca que "no funciona"; `background="window"` añade una barra de título y ocupa más altura que `rectangle`, así que deje un poco de espacio extra al distribuir.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (sin parámetros) | — | — | devuelve el nombre de cada esquema de color disponible (actualmente 50, como `vim`, `monokai`, `friendly`…) |

Este es un **classmethod**: llámelo directamente como `Code.get_styles_list()`; devuelve una lista de cadenas, que indica qué acepta `formatter_style`.

#### Ejemplo: listar los primeros 6 + el mismo código en tres esquemas de color

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        styles = Code.get_styles_list()   # el método "get_styles_list()": devuelve el nombre de cada esquema de color disponible
        # —— los primeros seis nombres aparecen en pantalla uno a uno (lo que también muestra que hay muchos más que los pocos habituales) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=1.3)

        # —— el mismo bloque de código en tres estilos, para ver la diferencia de un vistazo ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # el parámetro "formatter_style"
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=1.2)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: a la izquierda, los primeros 6 nombres de `get_styles_list()` se distribuyen en una columna con el total (actualmente 50) debajo; a la derecha, el mismo fragmento de Python se renderiza con tres valores de `formatter_style`, `vim`, `monokai` y `friendly`, por lo que la diferencia de esquema de color se aprecia de un vistazo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> Nota: la lista que devuelve `get_styles_list()` cambia con la versión de Pygments, así que ejecute el método una vez para confirmar que un nombre existe antes de codificarlo directamente; el ejemplo muestra solo los primeros 6 para no llenar toda la pantalla.

---

Véase también: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [Tablas](14-Tablas.md)
