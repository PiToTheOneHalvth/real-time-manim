# Probabilidad y espacio muestral SampleSpace

RTM usa el renderizador genérico de respaldo basado en vectores (verificado mediante renderizado real el 2026-10-11; el respaldo dibuja correctamente). En la práctica, la sección 9 del manual solo tiene una entrada, `SampleSpace` (otros mobjects de probabilidad como `Tree` y `Bayes` no están incluidos).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

Un bloque rectangular 2D de "espacio muestral" (la caja que se usa en los vídeos de probabilidad); se puede dividir horizontal / verticalmente en subbloques mediante una lista de probabilidades, con llaves y etiquetas de texto. Es una subclase de `Rectangle`, y `sample_space[i]` indexa el i-ésimo bloque.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | tamaño |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | color de relleno |
| `fill_opacity` | `float` | `1` | opacidad |
| `stroke_width` | `float` | `0.5` | ancho del trazo |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | color del trazo |
| `default_label_scale_val` | `float` | `1` | factor de escala de la etiqueta |

## Resumen de métodos

| Método | Firma | Frecuencia | Propósito |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | añade un título `Tex` encima (si es demasiado ancho se reduce automáticamente al ancho de la caja) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | divide horizontalmente; el resultado se guarda en `horizontal_parts` y se añade a sí mismo con `add` |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | divide verticalmente; el resultado se guarda en `vertical_parts` |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | solo genera las piezas horizontales sin añadirlas |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | solo genera las piezas verticales sin añadirlas |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | división genérica (`dim`: 0=vertical, 1=horizontal) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | rellena el resto automáticamente cuando las probabilidades suman menos de 1 |
| `add_label` | `(label) -> None` | ⚪ | registra una cadena de etiqueta en `self.label` (no crea un mobject) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | no soportado | añade llaves y etiquetas a `horizontal_parts`. **El manim upstream 0.21 tiene un bug; llamarlo provoca un crash** (véase abajo) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | no soportado | igual que el anterior (añade llaves en la parte superior de `vertical_parts`) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | no soportado | igual que el anterior (parte inferior) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | no soportado | la versión genérica de los tres; es la causa del crash (véase abajo) |

> **Los cuatro ayudantes de "llaves + etiquetas" anteriores son inservibles en manim 0.21** (idéntico en ambos motores):
> `get_subdivision_braces_and_labels` pasa `min_num_quads` a `Brace(...)`
> (`manim/mobject/graphing/probability.py:159`), pero el `Brace` de 0.21 ya no tiene ese parámetro formal,
> así que lanza `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'`.
> Para obtener etiquetas de llaves, **hágalo usted mismo con `Brace(part, direction)` + `brace.get_text(...)`**, que es exactamente lo que hacen los ejemplos de esta página.
| `add_braces_and_labels` | `() -> None` | ⚪ | fusiona en sí mismo las llaves y etiquetas ya generadas |

## Parámetros (para la división)

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | obligatorio | proporción de cada bloque (rellena automáticamente `1-sum` cuando la suma < 1) |
| `colors` | `Sequence[ParsableManimColor]` | véase la tabla de métodos | esquema de colores (se aplica un `color_gradient`) |
| `vect` | `Vector3D` | véase la tabla de métodos | dirección de la división/etiquetas |
| `labels` | `list[str \| VMobject]` | obligatorio | etiqueta de cada bloque |
| `buff` | `float` | `0.1` | buff de la llave |
| `min_num_quads` | `int` | `1` | número de segmentos de subdivisión de la llave |

## Ejemplo 1: `divide_vertically` + etiquetas de llaves

`divide_vertically(p_list, colors, vect)` divide la caja verticalmente en varios bloques según una lista de probabilidades; el resultado se guarda en `poly.vertical_parts` y se añade a sí mismo con `add`; `poly[i]` también indexa directamente el i-ésimo bloque. El ejemplo divide en tres bloques 0.37 / 0.13 / 0.50 y luego coloca un `Brace` + etiqueta de valor en el primer y el último bloque.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   #la caja de espacio muestral
        poly.divide_vertically(   #"divide_vertically": divide verticalmente mediante una lista de probabilidades
            p_list=np.array([0.37, 0.13, 0.5]),   #parámetro "p_list": proporción de cada bloque (rellena automáticamente el resto cuando la suma es menor que 1)
            colors=[BLACK, WHITE, GRAY],   #parámetro "colors": esquema de colores (se aplica un degradado automáticamente)
            vect=RIGHT)   #parámetro "vect": dirección de la división
        poly.add_title("Sample space")   #"add_title": título encima de la caja
        win.play(Create(poly), run_time=1.5)   #dibuja la caja y los bloques divididos
        win.play(Wait(1.0))   #espera 0,7.0 s

        b0 = Brace(poly.vertical_parts[0], LEFT)   #coloca una llave a la izquierda del bloque 0
        t0 = b0.get_text("0.37")   #"get_text": la etiqueta junto a la llave
        b2 = Brace(poly.vertical_parts[2], RIGHT)   #coloca una a la derecha del bloque más a la derecha
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.9)   #las dos etiquetas aparecen una tras otra
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.9)
        win.play(Wait(1.6))   #espera 0,1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código:

- `divide_vertically` divide el ancho según las proporciones de `p_list`; `colors` solo tiene 3 entradas → un color por bloque (con más de 3 bloques interpola con `color_gradient`).
- `add_title` escribe un título encima de la caja con `Tex` (si es demasiado ancho se reduce automáticamente al ancho de la caja).
- Las llaves son `Brace` estándar colocados a la izquierda / derecha de `vertical_parts[i]`, y `get_text` da la línea de etiqueta a su lado.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> Nota:
>
> - `add_title` usa `Tex(title)` internamente, así que **no ponga `_` en el título** (subíndice en modo matemático, lanza `Missing $ inserted`); para obtener un guion bajo, escápelo o use `Text` en su lugar.
> - Siempre que la suma de `p_list` sea ≤1, `complete_p_list` rellena el faltante en el último bloque automáticamente.

## Ejemplo 2: `divide_horizontally` + relleno automático del faltante

`divide_horizontally` es la versión horizontal de la misma lógica; el resultado se guarda en `grid.horizontal_parts`. El ejemplo solo da `[0.4, 0.25]`; el 0.35 restante se rellena automáticamente como tercer bloque.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   #un espacio muestral más plano
        grid.divide_horizontally(   #"divide_horizontally": divide horizontalmente mediante una lista de probabilidades
            p_list=[0.4, 0.25],   #solo dos bloques = 0.65; el 0.35 restante se rellena como tercer bloque mediante complete_p_list
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   #parámetro "vect": dirección de la división
        grid.add_title("horizontal division")   #el título indica el método de división (no ponga `_` en el Tex)
        win.play(Create(grid), run_time=1.5)   #dibuja los tres bloques
        win.play(Wait(1.0))   #espera 0,7.0 s

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   #una llave a la izquierda de cada fila
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.9)   #las tres llaves aparecen a la vez
        win.play(*[FadeIn(t) for t in texts], run_time=0.9)   #las tres etiquetas aparecen a la vez
        win.play(Wait(1.6))   #espera 0,1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: tras una división horizontal, `horizontal_parts` se ordena de arriba a abajo; `colors=[GREEN_E, BLUE_E]` solo da dos colores → los tres bloques se colorean con un degradado. `complete_p_list` rellena al final la parte que falta para 1, así que la etiqueta del tercer bloque es el `0.35` calculado automáticamente.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> Nota:
>
> - `horizontal_parts[i]` es un **mobject de subbloque**, así que puede aplicarle `Brace` / color / animación directamente.
> - `parts.braces` y `parts.labels` solo se escriben cuando se pasa por esos cuatro ayudantes (rotos en 0.21).

Véase también: [Gráfico de barras BarChart](08-Gráfico-de-barras-BarChart.md) · [Contenedores y agrupación](../04-Formas-y-Texto/06-Contenedores-VGroup-y-agrupación.md) · [Operaciones booleanas](../04-Formas-y-Texto/05-Operaciones-booleanas.md)
