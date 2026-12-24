# Colores (1): el objeto ManimColor y las transformaciones de color

`ManimColor` es el objeto de color unificado de Manim; casi todos los parámetros `color=` / `fill_color=` lo aceptan directamente. Es bastante flexible respecto a cómo se escribe un color: cadenas con nombres de color, hex, enteros y tuplas funcionan todos.

Vive en `utils/color/core.py` y todo está disponible mediante `from manim import ...`. Para colores escritos a mano, prefiera las constantes predefinidas (`RED`, `BLUE_C`, …) y solo trabaje con él directamente cuando necesite cálculo, degradados o generación programática.

Las tres muestras de esta página se han renderizado en RTM (RTM no tiene un módulo dedicado de color; los colores viajan junto con la geometría vectorial mediante el renderizado genérico).

## Parámetros

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

Internamente son cuatro flotantes de 0 a 1 `[r, g, b, a]`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | requerido (`None` = negro puro) | Lo que se puede pasar está en la tabla siguiente: un `ManimColor` en sí, una cadena con nombre de color predefinido, una cadena hexadecimal, un entero, una tupla de enteros/flotantes… |
| `alpha` | `float` | `1.0` | Opacidad 0-1; cuando `value` ya lleva un hex de 8 dígitos o una tupla de 4, el alfa está incluido — **pasar `alpha` de nuevo lo sobrescribe** |

> **Devuelve**: una instancia de `ManimColor`.

**Formas de `value` admitidas (`ParsableManimColor`)**:

| Forma | Ejemplo | Descripción |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | reutiliza directamente el valor interno |
| cadena con nombre de color predefinido | `"RED"`, `"blue_e"` | no distingue mayúsculas/minúsculas; un nombre desconocido lanza `ValueError` |
| cadena hexadecimal | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | las formas de 3/4 dígitos se expanden automáticamente; los dos últimos de 8 dígitos son alfa |
| int | `0xFF8800`, `16744448` | se interpreta como `0xRRGGBB` |
| tupla/arreglo de int | `(255, 0, 0)`, `np.array([255,0,0])` | se interpreta como 0-255 |
| tupla/arreglo de float | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | se interpreta como 0-1; una tupla de 4 incluye alfa |
| objeto con `get_hex()` | — | lo llama y luego lo analiza como hex |

**Métodos estáticos / de clase para construir**:

| Firma | Significado |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | un color → un `ManimColor`; una secuencia → `list` (**una tupla se trata como una secuencia** y se analiza elemento por elemento) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | construir desde un RGB de 3 elementos (se detecta automáticamente si es entero o flotante) |
| `ManimColor.from_rgba(rgba)` | construir desde un RGBA de 4 elementos |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | construir desde `"#XXXXXX"` |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | construir desde `[h, s, v]` (cada uno 0-1); probado en RTM: **pase una tupla** — una `list` se analiza erróneamente como un arreglo RGB de enteros y produce un color incorrecto |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | construir desde `[h, l, s]` (cada uno 0-1) |

#### Ejemplo: cinco formas de `value` y `to_hex`

Cinco bloques en fila, cada uno construido con una forma de `value` diferente; encima de cada bloque está la forma de origen y debajo la salida de `to_hex()`. El último bloque también demuestra el efecto translúcido del parámetro `alpha`.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   #cadena hexadecimal / tupla de enteros 0-255 / entero
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   #nombre de color predefinido / nombre de color + parámetro "alpha"
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   #cómo se escribe cada color en el código fuente
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   #cinco bloques de color, relleno opaco 0.9
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   #disponer de izquierda a derecha en una fila
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   #encima de cada bloque: cómo se escribe el valor
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   #debajo de cada bloque: el resultado de to_hex()
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   #nota: la fila inferior proviene de to_hex
        self.add(sw, src, hx, hint)   #añadir los bloques, ambas filas de etiquetas y la pista a la escena
        win.play(FadeIn(sw), run_time=1.2)   #toda la fila de bloques aparece con fundido
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   #las filas de forma de origen y resultado hex aparecen con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: se construyen cinco bloques a partir de una cadena hexadecimal, una tupla de enteros `0-255`, un entero, una cadena con nombre de color y un nombre de color + `alpha=0.4`, dispuestos en una fila.

La fila superior es cómo se escribe cada bloque en el código fuente; la fila inferior es el `#RRGGBB` que imprime `to_hex()` — las dos representaciones del mismo color quedan alineadas.

El último bloque se ve visiblemente más oscuro sobre el fondo negro debido a `alpha=0.4` — prueba de que la opacidad surtió efecto.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> Nota:
>
> - El parámetro `alpha` entra en conflicto con cualquier alfa dentro de `value`: en `ManimColor("#FF880080")` el `80` ya es alfa, así que escribir `alpha=0.9` lo sobrescribe.
> - Los nombres de color no distinguen mayúsculas/minúsculas (`"RED"`, `"blue_e"` funcionan ambos); un nombre incorrecto lanza `ValueError` directamente.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

Devuelve `"#RRGGBB"` en mayúsculas; la conversión más común al imprimir / escribir configuraciones / registrar. **Devuelve** `str`. Su efecto visual está integrado en el ejemplo anterior — la fila debajo de cada bloque es su salida.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` devuelve el `#RRGGBB` de 6 dígitos; `True` devuelve el `#RRGGBBAA` de 8 dígitos |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` interpola hacia `BLACK` para obtener un color más profundo; `lighter` interpola hacia `WHITE` para obtener un color más claro (uso totalmente simétrico). **Devuelve un objeto nuevo y deja el original sin cambios**, con la opacidad preservada. La forma más sencilla de construir tonos dentro de un mismo matiz (encabezados / celdas / sombras).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = sin cambios, 1 = negro puro; `lighter`: 0 = sin cambios, 1 = blanco puro. Cualquier flotante 0-1 funciona |

> **Devuelve**: un nuevo `ManimColor` (el original no se modifica).

#### Ejemplo: tonos dentro de un mismo matiz

Partiendo de `RED`, dos pasos más claro y dos pasos más oscuro, con el original en el medio — el degradado hacia blanco / hacia negro se aprecia de un vistazo.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        base = ManimColor("RED")   #color base: nombre predefinido "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   #dos pasos hacia el blanco + original
                base.darker(0.3), base.darker(0.6)]   #dos pasos hacia el negro
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   #de dónde viene cada bloque
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   #cinco bloques de color
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   #disponer de izquierda a derecha en una fila
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   #etiquetar la llamada a blend encima de cada bloque
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   #enfatizar que "devuelve un objeto nuevo"
        self.add(sw, src, note)   #añadir los bloques, las etiquetas y la nota a la escena
        win.play(FadeIn(sw), run_time=1.2)   #toda la fila de bloques aparece con fundido
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   #las etiquetas y la nota aparecen con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: con `ManimColor("RED")` como base, los dos bloques de la izquierda son `lighter(0.6)` / `lighter(0.3)` (más a la izquierda queda más cerca de un rosa pálido), el del medio es el original en sí, y los dos bloques de la derecha son `darker(0.3)` / `darker(0.6)` (más a la derecha queda más cerca de un rojo oscuro). El bloque central permanece rojo puro, mostrando que estos métodos **devuelven un objeto nuevo** y nunca modifican `base` en sí.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> Nota:
>
> - Un `blend` mayor que 1 o menor que 0 no da error, pero se limita a los efectos de los extremos 0/1.
> - `darker` / `lighter` solo afectan al color, no a la opacidad: un color con alfa sigue cambiando de tono, con su opacidad intacta.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

Expande uniformemente una lista de colores de referencia a `length_of_output` colores (interpolación lineal entre paradas adyacentes); úselo para barras de calor, escalas de colores y para colorear un `VGroup` uno por uno. **Devuelve** `list[ManimColor]`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | requerido | colores de referencia (≥1; uno solo se replica para llenar la salida); sirve cualquier color analizable |
| `length_of_output` | `int` | requerido | número de colores de salida (`0` devuelve una lista vacía); sirve cualquier entero no negativo |

#### Ejemplo: mismos colores de referencia, dos `length_of_output`

Tres colores de referencia `RED → YELLOW → BLUE` se expanden en dos rampas de 6 y 14 colores; solo cambia la cantidad.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   #expandir tres colores de referencia en 6
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   #6 bloques de color grandes
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   #disponer en una rampa gruesa
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   #etiquetar la llamada encima de la rampa gruesa

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   #mismos colores de referencia expandidos en 14
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   #14 bloques de color pequeños
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   #disponer en una rampa fina
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   #etiquetar la llamada encima de la rampa fina
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   #las dos filas solo difieren en la cantidad
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: los mismos colores de referencia `[RED, YELLOW, BLUE]` pasan dos veces por `color_gradient` — una fila de 6 celdas arriba y una fila de 14 celdas abajo, ambas recorriendo de rojo a amarillo y azul. Los colores de referencia no cambian y solo varía `length_of_output`, así que lo único que cambia es la densidad de muestreo: más celdas implican pasos de color más finos, así que para una barra de calor elija un número tan grande como la suavidad que desee.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> Nota: `color_gradient` es una **función a nivel de módulo** (`from manim import color_gradient`); el método del mismo nombre `ManimColor.gradient(...)` lanza `NotImplementedError` directamente; no los confunda.

No demostrado: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — los seis son atajos de construcción cuyos colores son idénticos bit a bit a llamar directamente a `ManimColor(...)` (el ejemplo 1 ya cubre el resultado final), por lo que un clip aparte no aporta información adicional.

`to_hex(with_alpha=True)` solo imprime dos dígitos de alfa más y, asimismo, no tiene una visual independiente; cuál de `alpha` y un hex de 8 dígitos prevalece solo es visible en los números, y el bloque translúcido del ejemplo 1 ya ofrece la conclusión visual.

---

Véase también: [Colores avanzados](01b-Colores-2-interpolación-y-herramientas-a-nivel-de-módulo.md) | [Funciones de rate](02-Rate-functions.md)
