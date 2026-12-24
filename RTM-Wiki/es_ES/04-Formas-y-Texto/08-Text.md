# Text

Las tres clases de texto `Text` / `MarkupText` / `Paragraph`, además de `register_font` (registra temporalmente un archivo de fuente). Un ejemplo para cada una de las cuatro.

> **`remove_invisible_chars` no está disponible**: la versión actual no exporta esta función desde `real_time_manim` (`from real_time_manim import remove_invisible_chars` lanza `ImportError` directamente); si necesita eliminar caracteres invisibles, filtre por glifo por su cuenta.

## Parámetros

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `str` | obligatorio | el contenido de texto; `\n` para un salto de línea |
| `font` | `str` | `""` (fuente predeterminada) | nombre de la familia de fuente; el ejemplo usa `"Arial"` |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 40 / 34 |
| `weight` | `str` | `"NORMAL"` | grosor de la fuente; el ejemplo usa `"BOLD"` |
| `slant` | `str` | `"NORMAL"` | inclinación (cursiva); el ejemplo usa `"ITALIC"` |
| `color` | `ManimColor \| None` | `None` | color general; el ejemplo usa `TEAL` |
| `line_spacing` | `float` | `-1` (automático) | interlineado; el ejemplo usa `1.2` |
| `t2c` | `dict \| None` | `None` | subcadena → color (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | subcadena → fuente / grosor / inclinación |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | relleno y trazo |

#### Ejemplo: fuente / tamaño de fuente / grosor / inclinación / interlineado / color por subcadena

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— predeterminado: una sola línea de texto ——

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing: color general e interlineado de dos líneas ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c: colorear una subcadena concreta por separado ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: MarkupText —— texto de marcado Pango ==========================
```

Qué hace este código: cada una de las cuatro líneas de texto demuestra un grupo de parámetros.

- La primera línea es el texto predeterminado.
- La segunda establece `font="Arial"`, `font_size=40`, `weight="BOLD"` y `slant="ITALIC"` a la vez.
- La tercera son dos líneas de texto, usando `color=TEAL` y `line_spacing=1.2` para mostrar el interlineado.
- La cuarta usa `t2c` para colorear las palabras `red`/`green`/`blue` de rojo, verde y azul, respectivamente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> Nota: las claves de `t2c`/`t2f`/`t2w`/`t2s` son **subcadenas** y se comparan en orden de aparición; `line_spacing=-1` significa "automático", así que solo un número positivo explícito se trata como multiplicador.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `str` | obligatorio | texto de marcado Pango; el ejemplo solo usa `<b>` / `<i>` |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 36 / 32 / 30 |
| `color` | `ManimColor \| None` | `None` | color general; el ejemplo usa `TEAL` |
| `line_spacing` | `float` | `-1` | interlineado; el ejemplo usa `1.4` |
| `font` / `weight` / `slant` | `str` | predeterminado / `NORMAL` | igual que en `Text` |
| `justify` | `bool` | `False` | justificación Pango a ambos márgenes (multilínea) |
| `gradient` | `Iterable[color] \| None` | `None` | degradado de color de toda la cadena |
| `height` / `width` | `int \| None` | `None` | ajusta el texto al tamaño indicado (`should_center` controla el centrado) |
| `tab_width` | `int` | `4` | espacios por `\t` |
| `warn_missing_font` | `bool` | `True` | advertir cuando `font` no se puede cargar |

#### Ejemplo: `<b>`/`<i>` / color general / interlineado

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— sintaxis de marcado: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # el parámetro "text" (marcado Pango)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size: el color general y el tamaño de fuente (los colores del marcado prevalecen) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # los parámetros "color / font_size"
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify: varias líneas y alineación ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # el parámetro "line_spacing"
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: Paragraph —— varios bloques de texto, alineados línea por línea ===
```

Qué hace este código: la primera línea usa las etiquetas `<b>` e `<i>` para negrita y cursiva; la segunda colorea toda la cadena de `TEAL`; la tercera son dos líneas de texto con `line_spacing=1.4` que las separa.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> Nota: RTM analiza el marcado mediante la ruta Pango→SVG, y **atributos como `<span foreground=…>` no se pueden analizar** (`ElementTree.ParseError: no element found`, por eso el ejemplo solo usa `<b>`/`<i>`); para colorear algo por separado, asigne un `color` a toda la cadena o use `t2c` en `Text`.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*text` | `str...` | obligatorio | cada argumento posicional es un bloque; el ejemplo usa 3 bloques / 2 bloques |
| `line_spacing` | `float` | `-1` | espaciado entre bloques; el ejemplo usa `0.6` |
| `alignment` | `str \| None` | `None` | alineación de todo el bloque (`left`/`center`/`right`); el ejemplo usa `"left"` / `"center"` |
| `**kwargs` | `Any` | — | se pasan al texto (`font_size` / `color` / `font`); el ejemplo usa `color=ORANGE, font="Arial"` |

#### Ejemplo: tres bloques alineados a la izquierda / espaciado entre bloques 0.6 / color y fuente pasados

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— cada argumento posicional es un bloque; alignment controla todo el bloque ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # los parámetros "*text / alignment"
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing: espaciado entre bloques ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # el parámetro "line_spacing"
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— **kwargs pasados: color / fuente ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # los parámetros "**kwargs (color / font)"
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: register_font —— registrar temporalmente un archivo de fuente ========
```

Qué hace este código: arriba a la izquierda hay tres bloques de texto con `alignment="left"`; los dos de abajo ajustan `line_spacing` a 0.6 y pasan a centrado; el segundo bloque de la derecha pasa `color=ORANGE` y `font="Arial"` a todo el bloque mediante `**kwargs`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> Nota: `alignment` alinea el **bloque completo**, no cada bloque de forma independiente; el espaciado entre bloques se controla con `line_spacing`, no con `\n` (`\n` se convierte en un salto de línea dentro del mismo bloque).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | obligatorio | ruta al archivo de fuente; el ejemplo usa `C:\Windows\Fonts\arial.ttf` |

**Gestor de contexto**: registrar dentro de un bloque `with register_font(path):` hace que un `Text` construido dentro del bloque pueda usar la fuente por el nombre de su familia.

#### Ejemplo: registrar dentro de un bloque `with` + reutilizar fuera + respaldo cuando no está registrada

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— uso: registrar un archivo de fuente dentro de un bloque with; un Text construido en el bloque puede usar ese nombre de familia ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # el parámetro "font_file": ruta al archivo de fuente
        with register_font(font_file):   # el parámetro "font_file"
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— el mismo nombre de familia fuera del bloque: ya está en la caché de fuentes, así que se sigue maquetando ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— caso de control sin registrar: un nombre de familia que el sistema no tiene advierte y recurre al respaldo ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: dentro de `with register_font(r"C:\Windows\Fonts\arial.ttf"):` se maqueta una línea con `font="Arial"`; tras salir del bloque `with`, el mismo nombre de familia se sigue maquetando (la caché de fuentes ya lo conoce); la última línea omite `font` y usa la fuente predeterminada como control, lo que muestra que lo que se registra es la asignación del nombre de familia al archivo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> Nota: El registro se efectúa mediante el **nombre de la familia dentro del archivo de fuente** (no el nombre del archivo); el bloque `with` solo afecta cuando se produce el registro, no al uso posterior (se almacena en caché dentro del mismo proceso), por lo que un proceso diferente debe registrarse de nuevo. El ejemplo utiliza la ruta de la fuente de Windows `C:\Windows\Fonts\arial.ttf`; en macOS, utilice, por ejemplo, `/System/Library/Fonts/Supplemental/Arial.ttf` y en Linux, indique el archivo Arial o Liberation Sans instalado (como `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`).

---

Véase también: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [Contenedores y agrupación](06-Contenedores-VGroup-y-agrupación.md)
