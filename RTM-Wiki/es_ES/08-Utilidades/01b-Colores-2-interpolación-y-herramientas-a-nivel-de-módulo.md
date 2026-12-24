# Colores (2): interpolación y herramientas a nivel de módulo

Continuando desde [Colores](01-Colores-1-el-objeto-ManimColor-y-las-transformaciones-de-color.md): interpolación de dos colores para `ManimColor`, una tabla rápida de métodos por canal, e interpolación / promediado / selección aleatoria de color, además de un lote de funciones de conversión color↔float, todas disponibles mediante `from manim import ...`. Ambos ejemplos de esta página se han renderizado en RTM (el ejemplo de color aleatorio usa una semilla fija para que ambos motores dibujen los mismos colores).

## Parámetros

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

Interpolación lineal en espacio RGBA: `alpha=0` corresponde al propio color, `alpha=1` a `other`; los degradados, la coloración guiada por valores y las transiciones de color animadas dependen de ella.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `other` | `ManimColor` | requerido | color objetivo; sirve cualquier color parseable |
| `alpha` | `float` | requerido | posición de interpolación 0-1; 0 = propio color, 1 = objetivo, lineal en medio |

> **Devuelve**: un nuevo `ManimColor` (el original no cambia).

#### Ejemplo: una banda de interpolación `RED → BLUE` de nueve pasos

`alpha` se divide uniformemente en 9 pasos de 0 a 1 y se ilumina bloque por bloque; el bloque central cambia a la forma `interpolate_color(...)` a nivel de módulo; su color es idéntico bit a bit al de `interpolate`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha dividido uniformemente en 9 pasos de 0 a 1
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 bloques de color
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #organizar en una banda de interpolación, de izquierda a derecha
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #el bloque central cambia a la forma de función; el color es idéntico bit a bit a interpolate
        lab = MathTex(r"\text{RED.interpolate}(\text{BLUE},\, i/8)", font_size=28, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #etiquetar la llamada encima de la banda
        l0 = MathTex(r"\alpha = 0\;\; \text{RED}", font_size=28, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #left end = self
        l1 = MathTex(r"\alpha = 1\;\; \text{BLUE}", font_size=28, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #right end = target color
        lm = MathTex(r"\text{interpolate_color}(\text{RED}, \text{BLUE}, 0.5)", font_size=24, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #el bloque central = el mismo resultado que la forma de función
        self.add(lab, l0, l1, lm)   #añadir las etiquetas a la escena primero (los bloques aparecen uno a uno después)
        for m in sq:   #aparecer bloque por bloque con alpha creciente para que el cambio de color sea visible
            win.play(FadeIn(m), run_time=0.4)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=1.0)   #las tres etiquetas aparecen
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: nueve bloques se iluminan uno a uno de rojo a azul en `alpha = 0, 1/8, …, 1`; el bloque central se reescribe deliberadamente como `interpolate_color(RED, BLUE, 0.5)`; no se aprecia ninguna diferencia de color, lo que demuestra que las dos formas dan el mismo resultado. El extremo izquierdo está etiquetado como `alpha=0` (original) y el extremo derecho como `alpha=1` (destino), lo que muestra la interpolación avanzando una muesca cada vez. La fórmula de interpolación, las etiquetas `α = 0/1` y el nombre de la función se componen con `MathTex` (vía Typst) como texto matemático.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> Nota: `interpolate` interpola en espacio **RGBA**; cuando los dos extremos tienen opacidad diferente, el `alpha` intermedio también cambia linealmente; para cambiar solo el color y no la opacidad, combínelo con `opacity(...)`.

### Otros métodos de `ManimColor` de uso frecuente (tabla rápida)

Admite los operadores `+ - * / // % **`, `~color`, `int()`, `color[i]` y `==` (indexación y comparación); las entradas marcadas como cubiertas aparecen en los dos ejemplos siguientes.

| Firma | Frecuencia | Significado |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 floats de 0 a 1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 enteros de 0 a 255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 floats de 0 a 1 (con alpha) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 enteros de 0 a 255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | array RGBA con un alpha diferente |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | igual, en forma de enteros |
| `to_integer() -> int` | ⚪ | `0xRRGGBB` entero (descarta alpha) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, cada uno de 0 a 1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, cada uno de 0 a 1 |
| `invert(with_alpha=False) -> Self` | 🟡 | inversión lineal por canal (devuelve un objeto nuevo) — **se muestra en el ejemplo 2** |
| `opacity(opacity) -> Self` | 🟡 | reemplaza solo alpha, conserva el color — **se muestra en el ejemplo 2** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | devuelve el más legible de un par según la luminancia (blanco/negro por defecto) — texto blanco sobre fondo oscuro, texto negro sobre fondo claro — **se muestra en el ejemplo 2** |
| `into(class_type) -> Self` | ⚪ | convierte a otra clase de espacio de color (p. ej. `HSV`), el valor interno no cambia |
| `gradient(colors, length)` | ⚪ | **lanza `NotImplementedError`** — use mejor `color_gradient` a nivel de módulo |
| `ManimColorDType` | ⚪ | dtype float interno, solo para trabajo a nivel de numpy |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

Las funciones de selección de color hacen cada una lo suyo:

- `interpolate_color(c1, c2, alpha)` es la forma de función de `c1.interpolate(c2, alpha)`, útil para `lambda`s;
- `average_color(*colors)` promedia por canal para obtener el color medio (**ignora alpha**; la opacidad del resultado es 1.0);
- `random_color()` elige un color al azar de toda la paleta de Manim;
- `random_bright_color()` es un color aleatorio mezclado a medias con `WHITE` (**costosa**: no la llame en masa dentro de un bucle).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | requerido | los dos extremos de interpolación; sirve cualquier color parseable |
| `alpha` | `float` | requerido | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | requerido | colores a promediar (≥1) |

> **Devuelve**: un `ManimColor`.

#### Ejemplo: funciones de selección de color y tres métodos de instancia juntos

Tres filas, cada una demuestra un grupo:

- La primera fila son tres funciones de selección de color (promedio / aleatorio / aleatorio brillante, con la parte aleatoria fijada mediante `random.seed(7)`);
- La segunda fila es `invert()` / `opacity(0.35)`;
- La tercera fila es el color de texto que `contrasting()` elige automáticamente sobre paneles oscuro y claro.

```python
import random
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        random.seed(7)   #fijar la semilla aleatoria para que cada ejecución (en cualquier motor) dibuje los mismos colores
        # —— fila 1: tres funciones de selección de color ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #promedio / aleatorio / aleatorio brillante
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #tres bloques en fila, espaciados para las etiquetas
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #nombre de la función debajo de cada bloque
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #resultado hex encima de cada bloque
        # —— fila 2: tres métodos de instancia ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #original / inversión por canal / cambio solo de alpha
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #tres bloques en fila
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #nombre del método debajo de cada bloque
        # —— fila 3: contrasting elige un color de texto legible ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #panel de fondo oscuro
        dtx = MathTex(r"\text{dark bg} \to \text{white text}", font_size=30,
                      color=ManimColor("#333333").contrasting()).move_to(dark)   #picks white text on the dark panel
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #panel de fondo claro
        ltx = MathTex(r"\text{light bg} \to \text{black text}", font_size=30,
                      color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #picks black text on the light panel
        self.add(gt, gh, mt)   #las etiquetas entran primero
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=1.2)   #bloques y etiquetas de la fila 1
        win.play(FadeIn(msw), FadeIn(mt), run_time=1.2)   #bloques y etiquetas de la fila 2
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=1.2)   #paneles de contraste de la fila 3
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: tres filas, cada una demuestra un grupo.

- Los tres bloques de la primera fila son el «promedio rojo-azul» (un púrpura rosado), el color que dibuja `random_color()` y el color pálido que produce `random_bright_color()` al mezclarlo a medias con blanco; encima de cada bloque está su `to_hex()`.
- La segunda fila parte de rojo puro: `invert()` da el complemento cian-azul, `opacity(0.35)` da un rojo translúcido (rojo oscuro sobre el fondo negro).
- Los dos paneles de la tercera fila son oscuro y claro, y `contrasting()` elige texto blanco y negro para ellos: los pies de foto están compuestos con `MathTex` como texto matemático con flechas `\to` (fondo oscuro → texto blanco, fondo claro → texto negro), ya no en ASCII simple `->`.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> Nota:
>
> - `random_color()` / `random_bright_color()` usan el estado aleatorio global de Python, así que **los colores cambian en cada ejecución**; el `random.seed(7)` al inicio del ejemplo está para que ambos motores y cada renderizado dibujen los mismos colores; en proyectos reales recuerde controlar la semilla usted mismo.
> - `random_bright_color()` está marcada oficialmente como "costosa": no la ponga en un bucle grande.

### Otras herramientas del módulo de color

| Firma | Significado |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | cualquier color parseable → 3 floats de 0 a 1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 floats de 0 a 1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 enteros de 0 a 255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 enteros de 0 a 255 |
| `rgb_to_color(rgb) -> ManimColor` | array de 3 → color |
| `rgba_to_color(rgba) -> ManimColor` | array de 4 → color |
| `rgb_to_hex(rgb) -> str` | array de 3 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 floats |
| `invert_color(color) -> ManimColor` | forma de función de `color.invert()` |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | sombreado según la orientación de la superficie frente a la fuente de luz (sombreado 3D personalizado) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` con atributos de lectura/escritura `hue/saturation/value` (alias `h/s/v`); `RGBA` es un alias de `ManimColor` |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | generador de colores con semilla; `sample_colors` restringe la paleta de candidatos |

No demostrados: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — todos son lecturas de valores / cambios de representación que devuelven números y no producen nada visual.

`ManimColor.gradient`: siempre lanza `NotImplementedError`; use mejor `color_gradient`.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — equivalentes bit a bit a los métodos correspondientes ya mostrados en los ejemplos (`RandomColorGenerator(seed=...)` es solo un `random_color()` controlable), así que un clip separado no aporta información nueva.

---

Véase también: [Colores](01-Colores-1-el-objeto-ManimColor-y-las-transformaciones-de-color.md) | [Rate Functions](02-Rate-functions.md)
