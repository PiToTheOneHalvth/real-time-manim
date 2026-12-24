# Typst

RTM incluye una ruta de renderizado de **Typst** integrada: componga fórmulas y texto sin instalar LaTeX. Los tres ejemplos son `Typst` (componer un bloque completo de contenido), `TypstMath` (escribir solo una expresión matemática) y el **enrutado automático** de `MathTex` (escriba LaTeX como de costumbre y se convierte internamente a composición Typst).

> **Solo RTM**: `Typst` / `TypstMath` son clases de composición de RTM; ManimCE 0.21 **no** tiene `TypstMath`, por lo que los tres ejemplos de esta sección son **solo renderizados de RTM** (no existe equivalente en ManimCE).
>
> **El primer renderizado espera al compilador**: con la caché fría, una compilación de Typst (o de LaTeX como respaldo) tarda desde unos cientos de milisegundos hasta uno o dos segundos; con una ventana visible, RTM muestra un pequeño aviso de «compilando fórmula» (véase [Inicio rápido](../00-Introducción/02-Inicio-rápido.md)); no es un bloqueo.

## Parámetros

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `typst_code` | `str` | required | el código fuente Typst; las matemáticas van dentro de `$...$` (p. ej. `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 40 / 36 |
| `typst_preamble` | `str` | `""` | **definiciones antepuestas** al código fuente (`#set`, `#let`, etc.); el ejemplo lo usa para fijar el tamaño del texto |
| `color` | `ManimColor \| None` | `None` | color general; el ejemplo usa `TEAL` |
| `stroke_width` | `float \| None` | `None` | ancho del trazo; el ejemplo usa `1` |
| `font_paths` | `list \| None` | `None` | directorios de fuentes adicionales (para fuentes personalizadas) |
| `track_baselines` | `bool` | `False` | si se compone sobre las líneas base (útil para texto de varias líneas) |
| `should_center` | `bool` | `True` | si se centra el resultado en el origen; `False` en el ejemplo mantiene la posición original |
| `height` | `float \| None` | `None` | escala a una altura dada (una alternativa a `font_size`) |

#### Ejemplo: tamaño de fuente / color y trazo / preámbulo / sin centrar + altura

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— por defecto: font_size=48, centrado; sintaxis Typst ($...$ contiene las matemáticas) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # los parámetros "typst_code / font_size"
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: color general y trazo ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # los parámetros "color / stroke_width"
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: anteponer definiciones a todo el bloque (aquí define un color) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # el parámetro "typst_preamble"
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: sin centrar, escalado por altura ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # los parámetros "should_center / height"
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: TypstMath —— escribir solo una expresión matemática =============
```

Qué hace este código: cuatro objetos `Typst`, cada uno demuestra un grupo de parámetros.

- El primero es el texto Typst más simple (`$pi r^2$` son matemáticas).
- El segundo añade `color=TEAL` y `stroke_width=1`.
- El tercero usa `typst_preamble` para escribir primero `#set text(size: 12pt)`, lo que hace que el `#text(fill: hot)[hot]` del cuerpo surta efecto.
- El de arriba a la derecha fija `should_center=False` y `height=1.2`, por lo que solo muestra el resultado escalado sin volver al origen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> Nota: las matemáticas de Typst se envuelven en `$...$` (a diferencia del `$` de LaTeX, que debe escribirse por pares dentro de la cadena), y cosas como los colores definidos con `#let` deben ir en `typst_preamble` o antes del cuerpo; cuando se dan `height` y `font_size` a la vez, `height` prevalece.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `math_expression` | `str` | required | escriba solo la expresión matemática (se envuelve internamente en `$ ... $`); el ejemplo usa `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` |
| `**kwargs` | `Any` | — | se pasa a `Typst` (`font_size` / `color` / `stroke_width` …); el ejemplo da `color=ORANGE` |

#### Ejemplo: sumatorio / integral / matriz / raíz cuadrada

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— por defecto: escribir la expresión directamente (se envuelve en $ ... $ automáticamente) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # el parámetro "math_expression"
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— los demás parámetros se pasan a Typst: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # el parámetro "**kwargs (color)"
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— fracciones / raíces cuadradas / matrices ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: enrutado automático —— MathTex pasa por Typst bajo RTM =
```

Qué hace este código:

- Arriba está la fórmula del sumatorio (el tamaño por defecto 44).
- En el medio hay una integral definida con `color=ORANGE` (parámetros pasados).
- En la fila inferior, `mat(1, 2; 3, 4)` a la izquierda compone una matriz y `sqrt(2) approx 1.414` a la derecha, mostrando la sintaxis de funciones matemáticas de Typst (`mat` / `sqrt` / `integral` / `approx`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> Nota: la sintaxis matemática de Typst difiere de la de LaTeX (`sqrt(x)` en lugar de `\sqrt{x}`, las fracciones como `a/b`, las matrices como `mat(...)`); dentro de `TypstMath` **no** escriba `$` usted mismo, o obtendrá dos capas anidadas.

### Enrutado automático: `MathTex` escribiendo LaTeX como de costumbre

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # bajo RTM se convierte internamente a composición Typst
```

| Elemento | Descripción |
| --- | --- |
| `MathTex` | se escribe igual que en LaTeX (`\frac`, `\sqrt`…), y RTM **lo convierte a Typst** internamente, por lo que no hace falta instalar LaTeX localmente |
| Interfaz de partes | el coloreado / la obtención de partes de `MathTex` (`set_color_by_tex`, `get_part_by_tex`, etc.) funciona como de costumbre; véase [Métodos de partes](09b-Métodos-de-partes-de-MathTex-listas-y-títulos.md) |
| Equivalente en `TypstMath` | la misma fórmula escrita en sintaxis Typst (`a/b + sqrt(x)`), con la misma forma y posición |

#### Ejemplo: `MathTex` / `TypstMath` uno al lado del otro con la misma fórmula / coloreado de partes

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— MathTex escribe LaTeX como de costumbre; RTM lo convierte internamente a composición Typst (no hace falta LaTeX local) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # el parámetro "MathTex (enrutado automático)"
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— la misma fórmula escrita con TypstMath, misma forma y posición ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— el coloreado de partes y otras interfaces de MathTex siguen funcionando como de costumbre ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: arriba, `MathTex(r"\frac{a}{b} + \sqrt{x}")` escribe LaTeX; abajo, `TypstMath("a/b + sqrt(x)")` escribe la misma expresión, y ambas se componen de forma casi idéntica, de modo que la sintaxis de LaTeX se convierte a Typst bajo RTM; por último, `MathTex(r"E = mc^2")` con `mt2[0].set_color(YELLOW)` colorea una parte, mostrando que la interfaz de partes sigue funcionando.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> Nota: el enrutado automático funciona para **comandos LaTeX comunes**, pero unas pocas macros (los `\newcommand` personalizados, las de estilo `tikz` complejas) no tienen equivalente; cuando algo no se componga, cambie a `TypstMath` y escriba la sintaxis Typst directamente.

---

Véase también: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Métodos de partes](09b-Métodos-de-partes-de-MathTex-listas-y-títulos.md)
