# Posicionamiento

Coloque un objeto donde lo desee en el fotograma: traslade, alinee, ajuste a un borde, ajuste a una esquina. Todos los métodos siguientes devuelven `self` y se pueden encadenar.

## Parámetros

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / tupla de coordenadas | — | vector(es) de desplazamiento. **Acepta** combinaciones de constantes vectoriales como `RIGHT * 2`, `UP + LEFT`; **toma varios**, sumándolos internamente en un solo movimiento |

> **Devuelve**: `self`. Actúa sobre sí mismo y sobre todos los hijos (lo que realmente se mueve es el conjunto de vértices de `family_members_with_points()`). Este es el método de colocación más básico; `next_to` / `to_edge` y los demás terminan recurriendo a él.

#### Ejemplo: `shift` con un vector y con varios

El cuadrado primero se mueve a la derecha según un vector, luego se le pasan dos vectores a la vez (sumados internamente para moverse 4 a la izquierda y 1.2 hacia arriba) y, por último, se traslada un paso de forma instantánea sin `animate`.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # cuadrado azul
        self.add(sq)   # añadirlo a la escena
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   # trasladar según un vector: 2 a la derecha
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=1.2)   # varios vectores: sumados internamente, moviendo 4 a la izquierda y 1.2 hacia arriba
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # sin "animate" el movimiento es instantáneo: 2.4 hacia abajo + 1.2 a la derecha
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: un cuadrado azul primero se desliza suavemente a la derecha según `RIGHT * 2`; luego `shift(UP * 1.2, LEFT * 4.0)` pasa dos vectores a la vez y los suma internamente (equivalente a `LEFT * 4 + UP * 1.2`) antes de moverse; el último paso no tiene `.animate`, por lo que es una traslación directa instantánea. Cada paso comienza donde terminó el anterior: `shift` es un movimiento relativo, así que las llamadas repetidas se acumulan.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> Nota: `shift` es una cantidad **relativa**: `shift(RIGHT * 2)` significa "2 más a la derecha", no "hasta x=2"; para coordenadas absolutas utilice `move_to` o `set_x` / `set_y`. Varios argumentos vectoriales equivalen a un solo vector `a + b`; elija el que se lea mejor.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point_or_mobject` | coordenadas de punto / `Mobject` | — | punto objetivo. **Acepta** coordenadas como `[2, 1, 0]`, `RIGHT * 2`, u otro objeto (usa su punto crítico) |
| `aligned_edge` | vector | `ORIGIN` | qué punto crítico **propio** se alinea: `ORIGIN`=centro, `UR`=esquina superior derecha, `UP`=punto medio del borde superior, … |
| `coor_mask` | vector | `[1, 1, 1]` | solo tienen efecto los ejes cuya máscara vale 1. **Acepta** cosas como `np.array([1, 0, 0])` (alinear solo x) |

> **Devuelve**: `self`. La entrada general para "alinear con algo": mueva el punto crítico en `aligned_edge` de self hasta el punto objetivo y luego filtre con `coor_mask` los ejes que no desea mover.

#### Ejemplo: tres formas de alinear con `move_to`

El cuadrado apunta a un punto objetivo situado en la parte superior izquierda: primero la alineación predeterminada de centro a centro, luego alineando su esquina superior derecha con un punto objetivo superior derecho y, por último, `coor_mask` alineando solo x mientras y permanece fijo.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        dot = Dot(color=YELLOW, radius=0.12)   # punto objetivo
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # situar el punto objetivo en la parte superior izquierda
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # el cuadrado que se va a mover
        self.add(dot, sq)   # añadir ambos a la escena
        win.play(sq.animate.move_to(dot), run_time=1.2)   # predeterminado: de centro a centro
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=1.2)   # alinear su propia esquina superior derecha con el punto objetivo
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=1.2)   # alinear solo x, y permanece fijo
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: se coloca un pequeño punto amarillo en la parte superior izquierda del fotograma como objetivo, y el cuadrado rojo se mueve en tres pasos. El primero, `move_to(dot)`, no añade nada, así que el **centro** del cuadrado va al punto objetivo; el segundo, `aligned_edge=UR`, alinea la **esquina superior derecha** del cuadrado con un punto objetivo superior derecho, de modo que el cuadrado queda abajo a la izquierda del punto objetivo; el tercero, `coor_mask=np.array([1, 0, 0])`, enmascara el eje y, así que aunque el punto objetivo esté abajo, el cuadrado solo se mueve en x y conserva su altura.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> Nota: `aligned_edge` usa el punto crítico **propio** (`UR` = colocar su propia esquina superior derecha sobre el objetivo), y solo cuando se pasa un `Mobject` se usa el punto crítico del otro objeto. `coor_mask` es una máscara multiplicadora por eje; `[1, 0, 0]` significa "solo x", útil para efectos como "x sigue, y permanece fijo".

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / coordenadas de punto | — | la referencia. **Acepta** otro objeto o un punto |
| `direction` | vector | `RIGHT` | en qué lado de la referencia situarse. **Acepta** `UP` / `DOWN` / `LEFT` / `RIGHT` y direcciones diagonales |
| `buff` | `float` | `0.25` | la separación entre ambos |
| `aligned_edge` | vector | `ORIGIN` | qué punto crítico propio usar para el anclaje. Los puntos que se emparejan son "el punto crítico `aligned_edge+direction` de la referencia" con "el punto crítico `aligned_edge-direction` propio"; por ejemplo, `aligned_edge=DOWN` + `direction=RIGHT` coloca la esquina inferior izquierda propia contra la esquina inferior derecha de la referencia (bordes inferiores alineados) |
| `submobject_to_align` | `Mobject` o `None` | `None` | indique uno de los hijos **propios** con el que alinear; el padre se traslada en conjunto |
| `index_of_submobject_to_align` | `int` o `None` | `None` | alinear con el "i-ésimo hijo propio" por índice; cuando la referencia es un `Mobject`, su i-ésimo hijo **también** se toma como objetivo |
| `coor_mask` | vector | `[1, 1, 1]` | solo tienen efecto los ejes cuya máscara vale 1 |

> **Devuelve**: `self`. El método más común para etiquetas y composición: internamente calcula el desplazamiento como "punto crítico de la referencia - punto crítico propio + buff×dirección" y se lo pasa a `shift`.

#### Ejemplo: dirección, separación y alineación con `next_to`

Un cuadrado azul está en el centro y cada lado demuestra un tipo de alineación: el vecino de la derecha recibe `buff=0.3` (centrado verticalmente), el vecino de arriba `direction=UP` (centrado horizontalmente) y otro vecino de la derecha usa `aligned_edge=DOWN` para mostrar la alineación por el borde inferior. El grupo de la izquierda usa `submobject_to_align` para anclarse por su segundo hijo; la parte inferior demuestra `index_of_submobject_to_align`, tomando un hijo en ambos lados con el mismo índice.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # la referencia
        self.add(box)   # añadirlo a la escena
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff: centrado verticalmente a la derecha
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: centrado horizontalmente arriba
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: bordes inferiores alineados, no centrado verticalmente
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # dos cuadrados pequeños como un grupo
        duo.arrange(DOWN, buff=0.2)   # apilarlos verticalmente
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # anclarlo por su propio segundo hijo
        self.add(right, up, low, duo)   # añadir los cuatro vecinos a la escena
        win.play(FadeIn(right), FadeIn(up), run_time=1.0)   # fundido de entrada de los vecinos derecho y superior
        win.play(FadeIn(low), FadeIn(duo), run_time=1.0)   # fundido de entrada del alineado abajo y del grupo de la izquierda
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # grupo de referencia: dos hijos
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # situarlo en la parte inferior
        self.add(ref)   # añadirlo a la escena
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # marcador de dos partes
        tag.arrange(RIGHT, buff=0.1)   # alinearlos en una fila
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # tanto self como la referencia se alinean por su segundo hijo
        self.add(tag)   # añadirlo a la escena
        win.play(FadeIn(ref), FadeIn(tag), run_time=1.0)   # fundido de entrada del grupo de referencia y del marcador
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: un cuadrado azul se coloca en el centro como referencia, y los parámetros de `next_to` se demuestran alrededor.

- Al cuadrado rojo de la derecha solo se le pasan `direction` y `buff`, y queda centrado verticalmente respecto a la referencia.
- El cuadrado verde de arriba tiene `direction=UP` y queda centrado horizontalmente.
- El cuadrado naranja también se ajusta a la derecha, pero recibe `aligned_edge=DOWN`, así que su **borde inferior** se alinea con la referencia en lugar de quedar centrado verticalmente.
- El grupo de la izquierda, formado por dos cuadrados pequeños, usa `submobject_to_align=duo[1]`, anclándose por su **segundo hijo**, y todo el grupo se desplaza a la izquierda con él.

El grupo de referencia de la parte inferior tiene dos hijos, y `index_of_submobject_to_align=1` hace que tanto el grupo marcador como la referencia tomen su segundo hijo para el emparejamiento, de modo que el marcador amarillo y blanco queda justo encima de la mitad derecha del grupo de referencia.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> Nota:
>
> - `aligned_edge` no es tan simple como "qué esquina de self se ancla": los puntos que realmente se emparejan son el `aligned_edge+direction` de la referencia y el `aligned_edge-direction` de self, así que la dirección interviene; desarrolle esa fórmula antes de escribirla o el resultado será incorrecto.
> - `submobject_to_align` tiene prioridad sobre `index_of_submobject_to_align`.
> - `index_of_submobject_to_align` usa el **mismo índice** tanto en self como en la referencia, así que unos recuentos de hijos que no coincidan eligen fácilmente la posición equivocada.
> - `buff` es la separación a lo largo de `direction`; cuando la dirección es diagonal, la separación también se mide a lo largo de la diagonal.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `edge` | vector | `LEFT` | **solo** se aceptan `UP` / `DOWN` / `LEFT` / `RIGHT` |
| `corner` | vector | `DL` | **solo** se aceptan `UL` / `UR` / `DL` / `DR` |
| `buff` | `float` | `0.5` | margen respecto al borde/esquina |

> **Devuelve**: `self`. `to_edge` cambia solo la coordenada del eje del borde, dejando intacto el otro eje (internamente es `align_on_border`, véase [02b-Posicionamiento-Avanzado](02b-Posicionamiento-avanzado.md)).

#### Ejemplo: ajuste a bordes y esquinas con `to_edge` / `to_corner`

Cuatro cuadrados pequeños se ajustan a los bordes superior, inferior e izquierdo y a la esquina superior derecha; el que se ajusta a la izquierda se eleva 1.2 primero, para verificar que su coordenada y no cambia.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("to_edge / to_corner", font_size=26, color=YELLOW)
        title.to_corner(UL, buff=0.15)   # top-left title, clear of the top square and frame
        win.play(Write(title), run_time=1.0)
        frame = ScreenRectangle(height=6.8, color=GREY)   # una pista del borde del fotograma
        self.add(frame)   # añadirlo a la escena
        top = Square(color=RED, side_length=0.9)   # el cuadrado del borde superior
        bottom = Square(color=BLUE, side_length=0.9)   # el cuadrado del borde inferior
        side = Square(color=GREEN, side_length=0.9)   # el cuadrado del borde izquierdo
        corner = Square(color=YELLOW, side_length=0.9)   # el cuadrado de la esquina superior derecha
        top.to_edge(UP, buff=0.3)   # ajustar al borde superior, margen 0.3
        bottom.to_edge(DOWN, buff=0.3)   # ajustar al borde inferior
        side.shift(UP * 1.2)   # elevarlo un poco primero
        side.to_edge(LEFT, buff=0.3)   # ajustar al borde izquierdo: la coordenada y no se ve afectada
        corner.to_corner(UR, buff=0.5)   # ajustar a la esquina superior derecha, margen 0.5
        l_top = Text("top: to_edge(UP, buff=0.3)", font_size=20, color=RED).next_to(top, DOWN, buff=0.2)
        l_bottom = Text("bottom: to_edge(DOWN, buff=0.3)", font_size=20, color=BLUE).next_to(bottom, UP, buff=0.2)
        l_side = Text("left: to_edge(LEFT, buff=0.3)", font_size=20, color=GREEN).next_to(side, RIGHT, buff=0.25)
        l_corner = Text("top-right: to_corner(UR, buff=0.5)", font_size=20, color=YELLOW).next_to(corner, LEFT, buff=0.25)
        self.add(top, bottom, side, corner)   # añadirlos todos a la escena
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner),
                 FadeIn(l_top), FadeIn(l_bottom), FadeIn(l_side), FadeIn(l_corner), run_time=1.2)   # fade in the four squares with their labels
        win.play(Wait(2.2))
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero se escribe un título en la parte superior izquierda `to_edge / to_corner` (tamaño de fuente 26, por encima del marco para que nunca cruce el borde), luego un `ScreenRectangle` gris indica el borde del marco (en realidad, los cuadrados se ajustan al borde de todo el marco, no a este recuadro), y los cuatro cuadrados pequeños ocupan sus lugares: rojo en el borde superior, azul en el borde inferior, verde en el borde izquierdo, amarillo en la esquina superior derecha, cada uno con su denominación escrita justo al lado. (`to_edge(UP/DOWN/LEFT, buff=0.3)`, `to_corner(UR, buff=0.5)`) para que no tengáis que adivinar lo que representan los cuatro bloques de colores; el verde se **eleva 1.2 primero** y luego `to_edge(LEFT)`, y podéis ver que mantiene su altura elevada después de ajustarse a la izquierda, lo que demuestra que `to_edge` solo mueve el eje del borde.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> Nota: el ajuste a bordes se refiere al **fotograma** (ancho/alto del fotograma de `config`), no a un visor como `self.camera.frame`; cuando una MovingCamera desplaza la toma, los objetos ajustados a bordes quedan fijados a la pantalla en coordenadas de mundo y pueden salir del fotograma al moverse la cámara. Para un efecto "fijado a la pantalla", hay que vincularlos al fotograma de la cámara (véase [01-MovingCameraScene-paneo-y-zoom-de-cámara](../01-Escenas-y-Cámaras/Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md)).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (`center` no recibe argumentos) | — | — | mueve el centro al origen `(0, 0, 0)` |
| `mobject_or_point` | `Mobject` / coordenadas de punto | — | objetivo de alineación |
| `direction` | vector | `ORIGIN` | solo se ajustan los ejes de las **componentes no nulas** de esta dirección: `UP`/`DOWN` alinean y, `LEFT`/`RIGHT` alinean x, `ORIGIN` coincide por completo |

> **Devuelve**: `self`. `align_to` es "enrasar a lo largo de la dirección dada": `mob1.align_to(mob2, UP)` hace que sus bordes superiores queden enrasados, moviendo solo el eje y.

#### Ejemplo: recentrar con `center` y enrasar con `align_to`

El cuadrado azul vuelve de la parte superior izquierda al origen; el cuadrado amarillo queda enrasado con el borde superior del cuadrado rojo grande mediante `align_to(big, UP)`, manteniendo intacta su coordenada x.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # cuadrado azul
        sq.shift(LEFT * 3.2 + UP * 1.4)   # moverlo primero a la parte superior izquierda
        self.add(sq)   # añadirlo a la escena
        win.play(sq.animate.center(), run_time=1.2)   # center: volver al origen (0, 0, 0)
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # el cuadrado de referencia grande
        big.shift(RIGHT * 3.2)   # situarlo a la derecha
        small = Square(color=YELLOW, side_length=1.0)   # el cuadrado pequeño que se va a alinear
        small.shift(RIGHT * 3.2 + UP * 1.8)   # colocarlo un poco más arriba primero
        self.add(big, small)   # añadirlos a la escena
        win.play(small.animate.align_to(big, UP), run_time=1.2)   # align_to: bordes superiores enrasados, x sin mover
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero mueve el cuadrado azul a la parte superior izquierda y luego reproduce `center()` para devolverlo al centro del fotograma; esté donde esté, `center` lo centra en un solo paso. El cuadrado rojo grande y el cuadrado amarillo pequeño de la derecha parten de alturas distintas, y `align_to(big, UP)` ajusta solo la y del cuadrado pequeño para enrasarla con el borde superior del cuadrado grande, dejando la x completamente intacta; esa es la diferencia entre `align_to` y `move_to`: mueve solo los ejes que son distintos de cero en `direction`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> Nota: `center()` significa **el centro del fotograma**, no "su propio centro"; el centro propio de un objeto es siempre su propio centro y no necesita moverse. Para alinear varios ejes con `align_to`, pase una dirección diagonal; por ejemplo, `align_to(other, UR)` enrasa tanto x como y en la esquina superior derecha.

---

Véase también: [Posicionamiento (avanzado)](02b-Posicionamiento-avanzado.md) · [Medición](03-Medición-lectura-de-tamaños-y-posiciones.md)
