# Ángulos y cuadros de llamada (2): anotaciones etiquetadas

Las clases de línea/polígono etiquetadas se definen en `mobject/geometry/labeled.py` y todas se basan en `Label` (una combinación de tres capas de «texto + caja de fondo + marco»). Cada clase tiene un ejemplo, y cada ejemplo cambia una vez cada uno de los **parámetros rellenables** de esa clase.

> **Los diccionarios de configuración solo surten efecto cuando la etiqueta es una cadena**: `label_config` / `box_config` / `frame_config` solo se usan cuando `label` es un `str` (una cadena se renderiza con `MathTex`); cuando se pasa directamente un objeto `Text`/`MathTex` ya preparado, los tres diccionarios se ignoran y prevalece el estilo propio del objeto (el primer bloque del ejemplo lo demuestra).

## Parámetros

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | obligatorio | contenido de la etiqueta; una **cadena** se renderiza con `MathTex` (y solo entonces surten efecto los tres diccionarios siguientes), o se puede pasar directamente un objeto ya preparado |
| `label_config` | `dict \| None` | `None` | configuración que se pasa a la etiqueta (solo efectiva para cadenas; los valores predeterminados son `color=WHITE`, `font_size=48`), p. ej. `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | configuración que se pasa a la caja de fondo, p. ej. `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | configuración que se pasa al marco, p. ej. `{"color": ORANGE, "stroke_width": 6}` |

Devuelve un `VGroup` (marco + caja de fondo + texto, tres capas), que puede `.scale()` y `.move_to()` en su conjunto.

#### Ejemplo: el valor predeterminado / cada uno de los tres diccionarios cambiado una vez / pasar un objeto ya preparado

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— predeterminado: texto blanco + la caja de fondo predeterminada ——
        l1 = Label("x")   # el parámetro "label": una cadena se renderiza con MathTex
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: solo efectivo para etiquetas de tipo cadena (color / tamaño de fuente) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # el parámetro "label_config"
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: color y opacidad de la caja de fondo ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # el parámetro "box_config"
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: color y ancho de trazo del marco ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # el parámetro "frame_config"
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— cuando label no es una cadena, no se lee *_config: use un mobject ya preparado como etiqueta ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # al parámetro "label" se le da un Mobject: se ignora config
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: LabeledLine —— una etiqueta sobre una línea ===========================
```

Qué hace este código: el primer bloque es el estilo predeterminado. Los tres bloques siguientes cambian solo un diccionario cada uno, y el pie de cada uno indica qué parámetro cambia ese bloque:

- `label_config` (texto rojo, tamaño 72);
- `box_config` (un fondo verde azulado semitransparente);
- `frame_config` (un marco naranja grueso).

El último bloque pasa un `Text` directamente como etiqueta y aun así da `label_config={"color": RED}`, pero el texto en pantalla sigue siendo el pequeño texto amarillo propio del `Text`; esto muestra que el diccionario solo surte efecto para etiquetas de tipo cadena.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> Nota: para cambiar el estilo de un `Text`/`MathTex` ya preparado, configúrelo en ese objeto (`Text("hi", color=YELLOW)`) y no espere que lo haga `label_config`.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | obligatorio | la etiqueta sobre la línea (una cadena se renderiza con `MathTex`) |
| `label_position` | `float` | `0.5` | proporción de la posición de la etiqueta a lo largo de la línea (0 inicio a 1 final); el ejemplo compara 0.2 / 0.5 / 0.8 sucesivamente |
| `label_config` | `dict \| None` | `None` | configuración de la etiqueta (solo efectiva para etiquetas de tipo cadena) |
| `box_config` | `dict \| None` | `None` | configuración de la caja de fondo |
| `frame_config` | `dict \| None` | `None` | configuración del marco |
| `*args` / `**kwargs` | — | — | **`start`/`end` deben escribirse como palabras clave** (`LabeledLine("3cm", start=..., end=...)`): los primeros 5 parámetros posicionales de la firma los ocupan `label` / `label_position` / `label_config` / `box_config` / `frame_config`, así que pasar el 2.º al 6.º parámetro de forma posicional los desplaza todos (se topa con un error upstream de manim, anotado en 98-Feature-List §5.2) |

#### Ejemplo: tres valores de `label_position` + el trío de configuración + un objeto ya preparado como etiqueta

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— label_position: proporción de la posición de la etiqueta a lo largo de la línea (0 inicio a 1 final) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # el parámetro "label_position"
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # los parámetros "start / end deben ser palabras clave"
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # la etiqueta se desliza a lo largo de la línea

        # —— el trío label_config / box_config / frame_config ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— la misma línea también puede tomar un mobject ya preparado como etiqueta ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: LabeledArrow —— la versión flecha ==========================
```

Qué hace este código: la imagen se divide en un bloque izquierdo y un bloque derecho.

- A la izquierda, tres líneas idénticas reciben `label_position` 0.2 / 0.5 / 0.8 sucesivamente, y la etiqueta se desliza de izquierda a derecha a lo largo de la línea.
- A la derecha, la línea superior proporciona `label_config` / `box_config` / `frame_config` juntos (texto rojo, fondo verde azulado, marco naranja).
- La inferior pasa un `Text` como etiqueta y establece `label_position` en 0.35.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> Nota: con `label_position=0` / `1` la etiqueta queda exactamente sobre un extremo (deje espacio en los extremos al dibujar la línea); los parámetros distintos de `start`/`end`, como el color y el ancho de trazo, se siguen pasando a la `Line` subyacente como palabras clave.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # reenvía a LabeledLine / Arrow; la firma es la misma que la de LabeledLine
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | igual que `LabeledLine` | exactamente el mismo conjunto de parámetros que `LabeledLine` |
| `start` / `end` | `array-like` | obligatorio | igualmente **deben ser palabras clave** |
| `**kwargs` | — | — | todo lo demás se sigue reenviando a `Arrow` (el ejemplo da `color=GOLD`) |

#### Ejemplo: dos valores de `label_position` + el trío de configuración

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— el mismo conjunto de parámetros que LabeledLine, solo cambia la forma: es una flecha ——
        for i, pos in enumerate([0.2, 0.6]):   # el parámetro "label_position"
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # el color y similares se siguen reenviando a Arrow
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— el trío de configuración también funciona aquí ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: LabeledPolygram —— encuentra la posición dentro del polígono ===
```

Qué hace este código: las dos flechas doradas de arriba solo difieren en `label_position` (0.2 / 0.6); la de abajo proporciona todo el trío de configuración —texto rojo, fondo morado, marco amarillo—, lo que demuestra que es la misma interfaz de configuración que `LabeledLine`, solo que la forma es una flecha.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> Nota: la anchura de la punta de la flecha se come parte de la longitud de la línea, así que con el mismo `label_position` la etiqueta parece quedar ligeramente más adelante que en la versión de línea; para un control preciso, lea `label_position` como una «proporción», no como una escala porcentual.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | obligatorio | **cada grupo de vértices debe ser un anillo completo de vértices**: `LabeledPolygram([v1, v2, v3], label=...)`. Pasar los tres puntos como tres parámetros posicionales (`LabeledPolygram(v1, v2, v3, ...)`) lanza `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` (medido idéntico en ambos motores); un anillo abierto se cierra automáticamente |
| `label` | `str \| Mobject` | obligatorio | la etiqueta colocada en el «punto más interno» del polígono (polo de inaccesibilidad) |
| `precision` | `float` | `0.01` | precisión del algoritmo PolyLabel, y **debe coincidir con la escala de la figura**: el valor predeterminado basta cuando la figura abarca unas pocas unidades, pero una figura que abarca decenas de miles de unidades necesita de 1 a 10 (el ejemplo compara con 0.5) |
| `label_config` | `dict \| None` | `None` | configuración de la etiqueta |
| `box_config` | `dict \| None` | `None` | configuración de la caja de fondo |
| `frame_config` | `dict \| None` | `None` | configuración del marco |

Coloca solo **una** etiqueta: cuando se pasan varios grupos de vértices juntos, PolyLabel encuentra el anillo más grande por área entre todos ellos y pone allí la etiqueta, no una etiqueta por anillo.

#### Ejemplo: un solo anillo / `precision` / dos anillos / el trío de configuración

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— un grupo de vértices (un anillo cerrado): la etiqueta aterriza automáticamente en el punto "más amplio" dentro del polígono ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # el parámetro "*vertex_groups": cada grupo es un anillo de vértices
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # el parámetro "label"
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: la precisión de búsqueda del algoritmo PolyLabel, que debe coincidir con la escala de la figura ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # el parámetro "precision=0.5"
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— varios grupos de vértices: cada anillo se cierra por su cuenta y la etiqueta aterriza en el más grande ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # primer anillo: el triángulo grande
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # segundo anillo: el triángulo pequeño
                              label="2x", color=ORANGE)   # el parámetro "*vertex_groups": dos anillos
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— el trío de configuración de etiqueta: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: se comparan cuatro bloques.

- A la izquierda, a un triángulo se le da solo un anillo de vértices (la etiqueta aterriza automáticamente en el punto interior más amplio).
- El cuadrado de la parte superior central establece `precision` en 0.5.
- El de la parte superior derecha pasa **dos anillos completos** de vértices juntos (un triángulo grande + un triángulo pequeño) y la etiqueta aterriza en el más grande.
- El cuarto triángulo, en la parte inferior izquierda, proporciona todo el trío de configuración: texto rojo, fondo verde azulado y marco naranja.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> Nota: dé cada grupo de vértices como «un anillo» y no mezcle coordenadas de anillos distintos en la misma lista; cuando `precision` es mayor que la escala de la figura, la búsqueda se vuelve tosca y la posición de la etiqueta puede desviarse, así que la indicación «precision coincide con la escala» es la opción más segura.

---

Véase también: [Ángulos y cuadros de llamada](04-Ángulos-y-cajas-de-anotación-1-ángulos-y-cajas-de-resaltado.md) · [Polígonos y estrellas](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
