# Ángulos y cajas de anotación (1): ángulos y cajas de resaltado

`Angle`/`RightAngle` viven en `line.py`, y las clases de cajas de anotación en `shape_matchers.py`. Cada ejemplo cambia una vez cada uno de los **parámetros rellenables** de la función, encadenados en un solo vídeo para poder compararlos.

## Parámetros

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `line1` | `Line` | requerido | el primer lado. **Acepta** cualquier `Line`/`Arrow` (en el ejemplo ambos lados parten del mismo punto) |
| `line2` | `Line` | requerido | el segundo lado. Un objeto solo sirve para marcar un ángulo; para marcar dos ángulos, pase dos copias |
| `radius` | `float \| None` | `None` | radio del arco de marcado. **Acepta** cualquier número positivo; si se omite, se deriva de los dos lados (el ejemplo usa de 0.45 a 1.5 en tres casos) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | elige uno de los cuatro cuadrantes: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; el ejemplo dibuja los cuatro |
| `other_angle` | `bool` | `False` | dibuja el otro lado (el ángulo reflejo). El ejemplo muestra el arco rojo grande para `True` |
| `dot` | `bool` | `False` | añade un punto dentro del arco (para indicar el «tamaño del ángulo») |
| `dot_radius` | `float \| None` | `None` | radio del punto; si se omite, es 1/10 del radio del arco |
| `dot_distance` | `float` | `0.55` | posición relativa del punto: 0 en el vértice, 1 sobre el arco |
| `dot_color` | `ManimColor` | `WHITE` | color del punto (el ejemplo usa un punto amarillo) |
| `elbow` | `bool` | `False` | usa un codo de ángulo recto en lugar de un arco (la forma más sencilla de dibujar un ángulo recto) |
| `get_value(degrees=False)` | método | — | **no usar**: es un bug de origen en ManimCE 0.21 — `Angle` no tiene el atributo `angle_value`, así que ambos motores fallan. Para leer el ángulo, use la diferencia de los `get_angle()` de los dos lados (que es exactamente lo que hace el último bloque del ejemplo) |

#### Ejemplo: radius / cuatro cuadrantes / ángulo reflejo / dot / codo de ángulo recto

Cuatro valores de `quadrant` en una fila y, después, `other_angle=True`, la familia `dot` y `elbow=True` por turnos, cada celda con un rótulo de parámetro.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— cuatro valores de cuadrante: el mismo ángulo, el arco de marcado dibujado en un cuadrante distinto ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # el parámetro "quadrant"
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # el parámetro "line1"
            l2 = Line(ORIGIN, LEFT * 0.9 + UP * 1.3)   # the "line2" parameter
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # los parámetros "radius / quadrant"
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.9, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=1.0)   # dibuja los ángulos uno a uno + los rótulos de cuadrante

        # —— other_angle (el ángulo reflejo) + la familia dot: añade un punto dentro del arco y cambia su radio/posición/color ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # el parámetro "other_angle=True"
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.9, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # ángulo reflejo + rótulo

        l1b = Line(ORIGIN, RIGHT * 1.6)   # otra copia del segundo lado (un objeto solo puede marcar un ángulo)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # los parámetros "dot / dot_radius / dot_distance / dot_color"
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.9, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # con un punto + rótulo

        # —— elbow=True: usa un codo de ángulo recto en lugar de un arco; get_value() lee el valor del ángulo ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # el parámetro "elbow=True"
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() está roto en origen en ManimCE 0.21 (Angle no tiene el atributo angle_value,
        # ambos motores fallan), así que aquí leemos el mismo valor a partir de la diferencia de los ángulos de dirección de los dos lados
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # la diferencia de los dos ángulos de dirección = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=1.2)   # codo + lectura del ángulo
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 2: Angle.from_three_points —— un ángulo a partir de tres puntos ======
```

Qué hace este código: la primera fila son cuatro grupos con los mismos dos lados, cambiando solo `quadrant`, de modo que los arcos de marcado de los cuatro cuadrantes aparecen uno tras otro — de un vistazo se ve que este parámetro elige «en qué lado se dibuja el arco». Después:

- `other_angle=True` dibuja el ángulo reflejo rojo en el otro lado;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` colocan un punto dentro del arco cuya posición, tamaño y color son todos ajustables;
- por último, `elbow=True` cambia el arco por un codo de ángulo recto y lee `90.0` a partir de la diferencia de los ángulos de dirección de los dos lados, escribiéndolo en el rótulo (`get_value()` en sí está roto en origen, véase la tabla de parámetros).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> Nota: cuando se omite `radius`, se deriva de los dos lados; con lados muy cortos el arco de marcado se pega al vértice, así que páselo explícitamente si quiere un tamaño fijo; `quadrant` y `other_angle` son dos cosas distintas — el primero elige el cuadrante, el segundo elige «el lado del ángulo suplementario», y usarlos juntos cubre todas las formas de dibujar las cuatro direcciones.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | requerido | punto final del primer lado (no el vértice) |
| `B` | `Point3DLike` | requerido | el **vértice**: el ángulo se marca en B, y los dos lados son B→A y B→C |
| `C` | `Point3DLike` | requerido | punto final del segundo lado |
| `**kwargs` | — | — | el resto de parámetros son los mismos que en `Angle` (el ejemplo pasa `radius=0.7, color=GOLD`) |

#### Ejemplo: marcar un ángulo a partir de tres puntos

Tres puntos blancos colocan A/B/C en pantalla y el ángulo se marca en el punto central B — no hace falta dibujar antes una `Line`.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # el parámetro "A": punto inicial
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # el parámetro "B": vértice
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # el parámetro "C": punto final
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # marca los tres vértices con puntos pequeños
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # un ángulo a partir de tres puntos (B es el vértice)
        names = VGroup(
            Text("A", font_size=24, color=WHITE).next_to(dots[0], DOWN, buff=0.2),
            Text("B", font_size=24, color=GOLD).next_to(dots[1], DOWN, buff=0.2),
            Text("C", font_size=24, color=WHITE).next_to(dots[2], UP, buff=0.2),
        )   #label A / B / C: B is the vertex
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), FadeIn(names), run_time=0.9)   # show the dots first
        win.play(Create(ang), FadeIn(cap), run_time=1.3)   # luego dibuja el ángulo
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 3: RightAngle —— longitud y color de la marca de ángulo recto =====
```

Qué hace este código: `a`/`b`/`c` son tres coordenadas de pantalla; primero `FadeIn(dots)` dibuja los tres puntos (para poder comprobar las posiciones) y después `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — fíjese en que **el ángulo se marca en el punto central B**, siendo los dos lados B→A y B→C. `**kwargs` es exactamente igual que en `Angle`, así que el radio, el color, `dot` y demás siguen funcionando.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> Nota: el orden de los tres puntos es A (un punto de un lado) → B (el vértice) → C (un punto del otro lado), así que ponga el vértice en el medio; si cambia el orden, el ángulo se marca en otro punto y la imagen lo delata al instante.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `line1` | `Line` | requerido | el primer lado |
| `line2` | `Line` | requerido | el segundo lado |
| `length` | `float \| None` | `None` | longitud del lado del pequeño codo cuadrado. **Acepta** cualquier número positivo; si se omite, se deriva de los dos lados (el ejemplo usa 0.25 / 0.6 / omitido) |
| `**kwargs` | — | — | parámetros habituales como el color (el ejemplo usa rojo/verde/azul) |

#### Ejemplo: un codo cuadrado de 0.25 / 0.6 / por defecto

Tres ángulos rectos idénticos cambiando solo `length` y el color: `0.25`, `0.6` y sin pasarlo (automático).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— length dado explícitamente como 0.25 / 0.6, con colores distintos ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # el parámetro "length=0.25"
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # marca pequeña de ángulo recto + rótulo

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # el parámetro "length=0.6"
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # marca grande de ángulo recto + rótulo

        # —— length omitido: se deriva de los dos lados ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # no se pasa length (por defecto None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=1.0)   # longitud automática + rótulo
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 4: SurroundingRectangle —— color / buff / radio de esquina ======
```

Qué hace este código: tres ángulos rectos uno al lado del otro; `length` pasa de 0.25 a 0.6 y luego a omitido, y el pequeño codo cuadrado crece con el parámetro hasta tomar finalmente un tamaño derivado de los dos lados; los colores son rojo/verde/azul, para confirmar que `**kwargs` también funciona como siempre. Es una forma abreviada de `Angle(..., elbow=True)`, y dibujar un ángulo recto así da menos trabajo que ajustar a mano el radio del arco.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> Nota: `length` es la **longitud de lado** de los dos bordes cortos del codo cuadrado (no un radio); si se hace demasiado grande, supera la longitud de los propios lados y parece que «envuelve» el ángulo; cuando los dos lados son especialmente cortos, pase un valor explícito más pequeño.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | requerido | los objetos que se van a enmarcar; **acepta** cualquier número; con varios objetos toma la **caja delimitadora global** (el ejemplo pasa uno y dos una vez cada uno) |
| `color` | `ManimColor` | `PURE_YELLOW` | color del marco (el ejemplo usa rojo/verde azulado una vez cada uno) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | distancia al objeto; también se puede pasar un par `(horizontal, vertical)` |
| `corner_radius` | `float` | `0.0` | radio de las esquinas; 0 significa esquinas rectas |

#### Ejemplo: un solo objeto / un buff grande con esquinas redondeadas / dos objetos

De izquierda a derecha: el marco por defecto, `buff=0.45` más esquinas redondeadas, y «enmarcar dos objetos juntos» (la caja delimitadora global).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— un solo objeto: amarillo brillante por defecto, buff 0.1, sin esquinas redondeadas ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # el parámetro "*mobjects" con un solo objeto
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)   # dibuja primero el objeto enmarcado
        win.play(Create(f1), FadeIn(cap), run_time=1.0)   # luego añade el marco por defecto + rótulo

        # —— un buff mayor + esquinas redondeadas + un color distinto ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # los parámetros "color / buff / corner_radius"
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(f2), FadeIn(cap2), run_time=1.0)   # un marco amplio y redondeado + rótulo

        # —— varios objetos: toma la caja delimitadora global ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # el parámetro "*mobjects" con dos objetos: la caja delimitadora global
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.9)
        win.play(Create(f3), FadeIn(cap3), run_time=1.0)   # caja delimitadora global + rótulo
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 5: BackgroundRectangle —— fondo / trazo / opacidad / buff ===
```

Qué hace este código: aparecen tres marcos por turnos.

- El primero no pasa nada y obtiene el amarillo brillante por defecto, buff 0.1 y esquinas rectas.
- El segundo sube `buff` a 0.45, fija `corner_radius` en 0.25 y cambia a rojo, de modo que el marco queda claramente más lejos del objeto y tiene esquinas redondeadas.
- El tercero pasa dos objetos a la vez (un triángulo + un punto) y el marco encierra a ambos — sean cuantos sean los objetos que recoja `*mobjects`, esa es la caja delimitadora global que usa.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> Nota: `buff` también puede ser un par `(horizontal, vertical)` para ajustar las dos direcciones por separado; el marco solo dibuja trazo (sin relleno), así que superponerlo a un objeto no tapa el contenido — si de verdad quiere tapar, combínelo con `z_index` o cambie a `BackgroundRectangle`.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | requerido | los objetos a los que se pone fondo; se permiten varios (se les pone fondo como una sola caja delimitadora) |
| `color` | `ManimColor \| None` | `None` (se trata como negro) | color del fondo; si se omite, es un fondo negro, útil para mejorar la legibilidad sobre una imagen oscura |
| `stroke_width` | `float` | `0` | ancho del trazo del bloque de fondo; 0 significa sin trazo |
| `stroke_opacity` | `float` | `0` | opacidad del trazo |
| `fill_opacity` | `float` | `0.75` | opacidad del relleno; 0.75 = se transparenta el 25% del fondo |
| `buff` | `float \| tuple[float, float]` | `0` | cuánto más grande es que el objeto |

#### Ejemplo: el fondo negro por defecto / uno tintado con trazo / un buff mayor

Tres fondos: el predeterminado (75% negro), uno morado con trazo que es semitransparente, y uno verde azulado con un `buff` mayor, un anillo más grande que el texto.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— por defecto: un fondo negro con 75% de opacidad bajo texto blanco ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # valores de parámetro por defecto: color=None (se trata como negro), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.9)   # coloca primero el fondo
        win.play(FadeIn(t1), run_time=0.9)   # luego añade el texto

        # —— cambia el color + añade un trazo + ajusta la opacidad ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # los parámetros "color / stroke_width / stroke_opacity / fill_opacity"
        win.play(FadeIn(b2), run_time=0.9)
        win.play(FadeIn(t2), run_time=0.9)

        # —— un buff mayor: el fondo es un anillo más grande que el texto ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # el parámetro "buff=0.35"
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.9)
        win.play(FadeIn(t3), run_time=0.9)   # el fondo es un anillo más grande que el texto
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 6: Cross / Underline —— dos formas de negar ====================
```

Qué hace este código: cada bloque es «primero `FadeIn` del bloque de fondo, luego `FadeIn` del texto», y ese orden es el orden de apilado.

- El primero no pasa nada: un fondo negro con 75% de opacidad (no necesariamente visible sobre una imagen oscura, pero evidente en cuanto cambie a un color más claro o añada un trazo).
- El segundo cambia a morado, añade un trazo de 4px y baja el relleno a 0.5.
- El tercero fija `buff` en 0.35, de modo que el bloque de fondo es un anillo más grande que el texto por todos lados.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> Nota: el fondo es un **mobject independiente**, así que para cubrir algo que ya está en la escena debe hacer que se ordene después (orden de `add` o `z_index`); el valor por defecto `color=None` se trata como negro y resulta casi invisible sobre un fondo negro puro — que es justamente su uso de «mejorar la legibilidad» sobre una imagen oscura.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | el objeto que se tacha: la posición y el tamaño de la cruz lo siguen; si se omite, se obtiene una cruz de tamaño por defecto |
| `Cross.stroke_color` | `ManimColor` | `RED` | color de la cruz |
| `Cross.stroke_width` | `float` | `6.0` | ancho del trazo |
| `Cross.scale_factor` | `float` | `1.0` | escala relativa al objeto tachado |
| `Underline.mobject` | `Mobject` | requerido | el objeto que se subraya: la longitud de la línea equivale automáticamente a su ancho |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | distancia vertical al objeto |

#### Ejemplo: color / ancho / escala de la cruz + dos buffs de subrayado

Dos cruces a la izquierda (por defecto frente a una amarilla gruesa escalada 1.4x), dos subrayados a la derecha (pegado al texto frente a lejos de él).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— Cross: la posición y el tamaño los decide el objeto tachado ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # el parámetro "mobject=sq": la cruz se sitúa sobre el cuadrado y su tamaño sigue al cuadrado
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)
        win.play(Create(x1), FadeIn(cap1), run_time=1.0)

        # —— un color / ancho / escala distintos ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # los parámetros "stroke_color / stroke_width / scale_factor"
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(x2), FadeIn(cap2), run_time=1.0)

        # —— Underline: solo se dan el ancho y el buff (la longitud sigue al ancho del objeto) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # el parámetro "buff=0.08"
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.9)
        win.play(Create(u1), FadeIn(cap3), run_time=1.0)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # el parámetro "buff=0.5": más lejos del texto
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.9)
        win.play(Create(u2), FadeIn(cap4), run_time=1.0)
        win.play(Wait(1.6))   # mantiene la imagen para ver el resultado
        win.close()   # cierra la ventana RTM
```

Qué hace este código: la cruz de `Cross(sq)` rellena automáticamente el cuadrado; la segunda cruz cambia a amarillo con ancho de trazo 14 y `scale_factor=1.4`, claramente más grande y gruesa que el círculo. `Underline` solo toma el objeto y `buff` — la longitud de la línea siempre equivale al ancho del objeto, así que `buff=0.08` se pega al texto y `buff=0.5` queda lejos de él; puestos uno al lado del otro, ambos hacen que el parámetro buff salte a la vista de inmediato.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> Nota: el `scale_factor` de `Cross` es relativo al tamaño del **objeto tachado**, no una longitud absoluta; para cambiar el color/ancho de `Underline` basta con pasar por `**kwargs` (`color=`, `stroke_width=`) y no tocar la longitud.

---

Véase también: [Ángulos y cajas de anotación (2)](04b-Ángulos-y-cuadros-de-llamada-2-anotaciones-etiquetadas.md) · [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
