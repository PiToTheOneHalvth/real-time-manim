# Polígonos y estrellas (2): rectángulos y polígonos especiales

Retomando desde [Polígonos y estrellas (1)](03-Polígonos-y-estrellas-1-la-familia-Polygram.md): la familia de los rectángulos, las esquinas redondeadas, los recortes y las envolventes convexas. Cada ejemplo cambia una vez cada uno de los **parámetros rellenables** de la función, encadenados en un solo vídeo para compararlos.

## Parámetros

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | color. **Acepta** cualquier color (`BLUE`, `"#33AADD"`, (r,g,b)); el primer rectángulo del ejemplo lo cambia |
| `height` | `float` | `2.0` | altura. **Acepta** cualquier número positivo; el segundo rectángulo del ejemplo usa `height=1.6` |
| `width` | `float` | `4.0` | anchura. **Acepta** cualquier número positivo; el segundo rectángulo del ejemplo usa `width=2.4` |
| `grid_xstep` | `float \| None` | `None` | **no cambiar**: si se rellena, cuelga un grupo de submobjects de líneas de cuadrícula dentro del rectángulo (`submobjects` gana una capa y, después, `set_color` / `MoveToTarget` / `Create` se comportan de forma distinta a un rectángulo puro). Una forma más controlable de obtener un «rectángulo con cuadrícula» es `VGroup(rectangle, hand-drawn lines)`; el tercer rectángulo del ejemplo lo rellena solo para demostrar el efecto |
| `grid_ystep` | `float \| None` | `None` | **no cambiar**: igual que el anterior |
| `mark_paths_closed` | `bool` | `True` | **no cambiar**: indicador de trayectoria cerrada; cambiarlo afecta la prueba de relleno |
| `close_new_points` | `bool` | `True` | **no cambiar**: si los puntos nuevos se cierran automáticamente |

#### Ejemplo: cambiar el color / la anchura y la altura / añadir una cuadrícula interna

Tres rectángulos uno al lado del otro: el 4×2 por defecto, `width` / `height` explícitos y una cuadrícula interna con `grid_xstep` / `grid_ystep`. Los valores de los parámetros se imprimen en cada rótulo.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— 4x2 por defecto ——
        r1 = Rectangle(color=BLUE)   # el parámetro color: WHITE por defecto
        r1.move_to([-4.4, 1.4, 0])   # width=4.0 / height=2.0 por defecto
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=1.2)   # dibujar el rectángulo por defecto + rótulo

        # —— width / height dados explícitamente ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # los parámetros "width / height"
        r2.move_to([0, 1.4, 0])   # estrecho y bajo
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=1.2)   # dibujar el tamaño personalizado + rótulo

        # —— grid_xstep / grid_ystep: dibujar una cuadrícula dentro del rectángulo ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # los parámetros "grid_xstep / grid_ystep"
        r3.move_to([4.4, 1.4, 0])   # el interior se divide en celdas pequeñas
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=1.2)   # dibujar el rectángulo con cuadrícula + rótulo
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: Square —— side_length se puede leer y escribir ============
```

Qué hace este código: los tres rectángulos se dibujan con `Create`, cada uno con una línea de rótulo que indica sus valores de parámetros. El primero usa solo `color` (el tamaño toma el 4×2 por defecto); el segundo cambia `width` / `height` explícitamente a 2.4/1.6, así que se ve de un vistazo que «la anchura y la altura son exactamente esos dos números»; el tercero da tanto `grid_xstep=0.8` como `grid_ystep=0.6`, de modo que el rectángulo gana una capa extra de submobjects de cuadrícula en su interior (que es también por lo que la tabla dice que no se cambien). `mark_paths_closed` / `close_new_points` se quedan en sus valores por defecto.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> Nota: `width` / `height` son solo el tamaño en el momento de la construcción; para cambiar el tamaño después, utilice `scale()` / `stretch()`; solo `grid_*step` cuelga submobjects dentro del rectángulo, y `get_vertices()`, `Create` y `set_color` actúan también sobre esas líneas de cuadrícula.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | longitud del lado. Se puede pasar cualquier número positivo en la construcción; **además es un atributo que se puede leer y escribir** — escribir `sq.side_length = 2.6` después de construir la forma la reescala a la nueva longitud de lado en el sitio (mediante `scale()`, sin reconstruir el objeto). El ejemplo demuestra ambas cosas |

#### Ejemplo: pasar `side_length` en la construcción / cambiar `side_length` después

Uno usa 2.0 por defecto, a otro se le da 1.2 en la construcción, y el tercero escribe `side_length = 2.6` directamente después de dibujarlo.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # side_length=2.0 por defecto
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=1.2)   # dibujar el cuadrado por defecto + rótulo

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # el parámetro "side_length"
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=1.2)   # dibujar el cuadrado pequeño + rótulo

        # —— side_length es un atributo que se puede leer y escribir: asignarlo cambia la forma en el sitio ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=1.2)   # dibujarlo primero con el tamaño por defecto
        sq3.side_length = 2.6   # 2.0 por defecto; asignar cambia la forma de inmediato (sin reconstruir)
        win.play(Wait(1.6))   # mantener tras asignar para que el cambio sea visible
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: RoundedRectangle —— radio de esquina (único / cuatro diferentes) ==
```

Qué hace este código: los dos primeros cuadrados solo difieren en `side_length` (el 2.0 por defecto y 1.2), y al ponerlos uno al lado del otro se ve que la longitud del lado es exactamente ese único número. El tercero se dibuja primero con el tamaño por defecto y, después de dibujarlo, se escribe `sq3.side_length = 2.6`; en el vídeo crece en el sitio, porque el setter internamente hace `scale()` por `value / current side length`. Así, las dos rutas, «darlo en la construcción» y «cambiarlo después», se ven claramente en un solo vídeo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> Nota: `side_length` lee la **distancia real entre dos puntos vecinos**, que sigue siendo correcta tras una rotación 3D; escribirla equivale a `scale(new value / old value)`, así que el relleno y el ancho del trazo también escalan proporcionalmente.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | radio de esquina. **Acepta** un único número (las cuatro esquinas con el mismo radio) o una lista de longitud 4 (en el orden superior izquierda → superior derecha → inferior derecha → inferior izquierda, uno por esquina); el ejemplo demuestra ambas formas |
| `width` / `height` | `float` | `4.0` / `2.0` | heredados de `Rectangle`; el ejemplo da 3.4×1.6 explícitamente |

#### Ejemplo: un radio / un radio distinto por esquina

Arriba está `corner_radius=0.5` (las cuatro esquinas iguales), abajo está `corner_radius=[0.05, 0.35, 0.65, 1.0]` (progresivamente más redondeadas de superior izquierda a inferior izquierda).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # el parámetro "corner_radius=0.5"
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=1.2)   # las cuatro esquinas con el mismo radio + rótulo

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # el parámetro "corner_radius=[four values]"
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=1.2)   # un radio distinto en cada esquina + rótulo
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: Cutout —— perforar agujeros en una forma principal ==============
```

Qué hace este código: dos rectángulos redondeados del mismo 3.4×1.6, cuya única diferencia es cómo se escribe `corner_radius`. Al de arriba se le da un único 0.5, así que las cuatro esquinas se redondean con el mismo radio; al de abajo se le da una lista de cuatro elementos y las esquinas van de 0.05 a 1.0, progresivamente más redondeadas, mostrando de un vistazo que el orden de la lista es superior izquierda → superior derecha → inferior derecha → inferior izquierda.

Las esquinas redondeadas son arcos reales (construidos por teselación de Bezier, no chaflanes); la forma `Rectangle(..., corner_radius=0.3)` también se convierte en esta clase.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> Nota: cuando el radio es mayor que la mitad de la anchura / la mitad de la altura, los arcos de dos esquinas vecinas se comen entre sí y la forma degenera en una «cápsula»; para ver claramente la diferencia entre las cuatro esquinas, amplíe `width` / `height` y vuelva a intentarlo.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | obligatorio | la forma principal. **Acepta** cualquier `VMobject`; el ejemplo pasa un rectángulo relleno |
| `*mobjects` | `VMobject...` | obligatorio | las formas que se recortan; **acepta** cualquier número de ellas; el ejemplo recorta un agujero redondo + un agujero triangular |

#### Ejemplo: un agujero redondo + un agujero triangular

El rectángulo principal se dibuja primero y luego se sustituye por `Cutout(main, Circle, Triangle)` — cada una de las tres formas conserva su propio color / trazo (a los agujeros se les da solo trazo).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # la forma principal (con relleno)
        # los parámetros "main_shape / *mobjects": cada forma posterior se recorta de la forma principal
        hole1 = Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0])   #circle to cut out
        hole2 = Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0])   # cut a round hole
        cut = Cutout(main, hole1.copy(), hole2.copy())   # and cut a triangular hole
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=1.0)   #draw the main shape first
        win.play(FadeIn(hole1), FadeIn(hole2), run_time=1.0)   #then show the two outlines to cut out
        win.play(FadeOut(hole1), FadeOut(hole2), FadeIn(cut),   #the subtraction moment: outlines vanish, holes remain
                 FadeIn(cap), run_time=1.5)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: ConvexHull —— la envolvente convexa de una familia de puntos =======
```

Qué hace este código: el rectángulo principal relleno se dibuja primero y luego el segundo paso `Create(cut)` sustituye por `Cutout(main, circle, triangle)` — `main_shape` es la forma principal, y cada forma que sigue se fusiona en el mismo relleno como una **subruta inversa**. En el vídeo se ve que, tras la sustitución, el interior del rectángulo gana dos conjuntos de trazos, para el círculo y el triángulo; el número de `*mobjects` es ilimitado y el ejemplo da dos.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> Nota: que un agujero se «vacíe» lo decide únicamente la regla de relleno, no «dónde se coloca la forma» — cuando a las formas de los agujeros se les da solo trazo (`fill_opacity=0`), el relleno de la forma principal cubre el interior de los agujeros y solo parece que «se dibujó un círculo»; para que los agujeros muestren realmente el fondo, active también el `fill_opacity` de los agujeros, o cambie todo a `Difference` (véase [Operaciones booleanas](05-Operaciones-booleanas.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*points` | `array-like...` | obligatorio | el conjunto de puntos de entrada. **Acepta** cualquier número de puntos (listas, arrays y `Dot`s se pueden mezclar); el orden de los puntos no importa y los puntos interiores se descartan |
| `tolerance` | `float` | `1e-05` | **no cambiar**: la tolerancia de la prueba de colinealidad; elevarla puede tratar puntos casi colineales como una sola arista |

#### Ejemplo: la envolvente convexa de siete puntos dispersos

Primero se dibujan los siete puntos como puntos amarillos y luego se superpone el polígono convexo mínimo de `ConvexHull(*pts)` (verde, semitransparente).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # siete puntos irregulares
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # dibujar primero los puntos
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # los parámetros "*points / tolerance"
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=1.0)   # los puntos dispersos
        win.play(FadeIn(hull), FadeIn(cap), run_time=1.5)   # la envolvente convexa + rótulo
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `pts` son siete puntos dispersos irregulares; `FadeIn(dots)` dibuja primero los puntos y luego `FadeIn(hull)` superpone `ConvexHull(*pts)` — el polígono verde envuelve exactamente todos los puntos: los cinco puntos exteriores se convierten en vértices y los dos del medio quedan dentro. El orden del conjunto de puntos no importa y `tolerance` se queda en su valor por defecto.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> Nota: dé al menos 3 puntos; con menos se degenera en un segmento de línea / punto; `tolerance` es la tolerancia de colinealidad, así que no la toque a menos que el número de puntos sea enorme y lo haya comprobado a mano.

---

Véase también: [Polígonos y estrellas (1)](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Operaciones booleanas](05-Operaciones-booleanas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
