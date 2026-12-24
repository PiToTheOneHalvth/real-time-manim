# Objetos 3D básicos (2): segmentos de línea, flechas y sólidos de revolución

Continuando con la página anterior, esta página cubre el segmento de línea 3D grueso `Line3D`, la flecha 3D `Arrow3D` y los dos sólidos de revolución `Cone` / `Cylinder` construidos a partir de una superficie barrida.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

Un cilindro con grosor, usado como "línea" en el espacio 3D; `Arrow3D` es su subclase. Los métodos de clase `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` construyen un segmento paralelo/perpendicular.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start` | `Point3DLike` o `Mobject` | `LEFT` | punto inicial; **acepta** `[x, y, z]` u otro mobject (se toma su centro automáticamente) |
| `end` | `Point3DLike` o `Mobject` | `RIGHT` | punto final |
| `thickness` | `float` | `0.02` | radio del cilindro (grosor de la línea); **acepta** cualquier número positivo, el ejemplo usa `0.06` para que se vea más fácilmente |
| `color` | `ParsableManimColor \| None` | `None` | color; `None` mantiene el blanco por defecto |
| `resolution` | `int \| tuple[int,int]` | `24` | int = número de puntos de muestreo; pasar `(u, v)` también controla el recuento del damero |
| `**kwargs` | `Any` | — | se reenvían a `Cylinder` (`stroke_width`, `fill_opacity`, …) |

#### Ejemplo: variaciones de `Line3D`

Un segmento principal amarillo más grueso dibujado pieza a pieza con `Create`, junto con dos segmentos de referencia construidos mediante los métodos de clase `parallel_to` / `perpendicular_to`, orbitando 90° para mostrar la relación espacial.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana (el Create de este ejemplo pasa por win.play y no necesita esta conexión)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # segmento principal amarillo más grueso
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # un segmento que pasa por el punto dado y es paralelo al segmento principal
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # un segmento que pasa por el punto dado y es perpendicular al segmento principal
        self.add(para, perp)   # primero añadir los dos segmentos de referencia a la escena
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establecer una vista oblicua
        win.play(Create(line), run_time=1.5)   # dibujar el segmento principal pieza a pieza
        win.play(Wait(1.0))   # pausar 1.7s para ver la relación de paralelismo/perpendicularidad
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6s y terminar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero coloca los dos segmentos de referencia.

- Uno se construye con `Line3D.parallel_to(segmento principal, point=..., length=4)`, pasa por el punto dado y es paralelo al segmento principal.
- El otro se construye con `perpendicular_to` y es perpendicular al segmento principal.

Después, `Create` dibuja el segmento principal amarillo pieza a pieza desde el inicio hasta el final; tras una pausa de 1.0s orbita 90°, confirmando desde el lateral que la relación de paralelismo/perpendicularidad de los tres segmentos se cumple en el espacio 3D.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> Nota:
>
> - `Create` funciona en RTM (`Line3D` admite dibujado pieza a pieza).
> - **Probado el 2026-10-17**: en este ejemplo lo único que realmente necesita la conexión `self.play = win.play` es `move_camera` (llama internamente a `self.play`, por lo que sin la conexión la órbita no se moverá); `Create` se reproduce directamente como `win.play(Create(...))`, sin pasar por `Scene.play`, así que se dibuja incluso sin la conexión.
> - El valor por defecto `thickness=0.02` es muy fino; el clip lo amplía a 0.06 para que sea visible.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

Una flecha 3D formada por un vástago cilíndrico + una punta cónica (una subclase de `Line3D`), usada para vectores de ejes, direcciones de fuerza/velocidad; `get_end()` devuelve las coordenadas de la punta.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | punto inicial |
| `end` | `Point3DLike` | `RIGHT` | punto final (la ubicación de la punta de la flecha) |
| `thickness` | `float` | `0.02` | radio del vástago |
| `height` | `float` | `0.3` | altura del cono; **acepta** cualquier número positivo |
| `base_radius` | `float` | `0.08` | radio de la base del cono |
| `color` | `ParsableManimColor` | `WHITE` | color de toda la flecha |
| `resolution` | `int \| tuple[int,int]` | `24` | número de muestras del vástago |
| `**kwargs` | `Any` | — | se reenvían a `Line3D`/`Cone` |

#### Ejemplo: variaciones de `Arrow3D`

La flecha blanca por defecto contrastada con una flecha roja de "cono grande" (`height=0.6`, `base_radius=0.18`), con una etiqueta de seguimiento hecha a partir de las coordenadas de la punta leídas por `get_end()`.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # flecha 3D blanca por defecto
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # flecha roja: cono más grande
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # formatear las coordenadas de la punta de la flecha en una etiqueta
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # colocarla junto a la punta de la flecha
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        self.add(a, b)   #add the two arrows to the scene
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        print("arrow tip:", a.get_end())   # imprimir también una copia en la consola
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # establecer una vista oblicua
        win.play(Wait(1.5))   # pausar 2.4s para ver las dos flechas
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6s y terminar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: coloca dos flechas 3D.

- La blanca usa todos los valores por defecto.
- La roja engrosa el vástago (`thickness=0.08`) y agranda el cono (`height=0.6`, `base_radius=0.18`), mostrando de un vistazo que el cono se puede ajustar por separado.

Después, `a.get_end()` obtiene las coordenadas de la punta de la flecha blanca y las formatea en una etiqueta de texto fijada junto a la punta (`add_fixed_orientation_mobjects` fija solo la orientación, por lo que el texto siempre mira a la cámara). Al orbitar 90°, la etiqueta sigue a la punta por todo el fotograma.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> Nota: `end` es la ubicación de la **punta de la flecha**, no el final del vástago — por eso el cono sobresale un poco más allá de `end` (en la altura del cono `height`). Para apuntar "de A a B", pasa las coordenadas de B directamente como `end`.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

Un cono definido por un radio de base y una altura (una subclase de `Surface`), con el vértice a lo largo de `direction`; `set_direction()` cambia la orientación y `get_start()/get_end()` devuelven el centro de la base / el vértice.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | radio de la base; **acepta** cualquier número positivo |
| `height` | `float` | `1` | altura desde la base hasta el vértice |
| `direction` | `Vector3DLike` | `Z_AXIS` | dirección del vértice (el cono se rota hasta ella) |
| `show_base` | `bool` | `False` | si se dibuja el disco de la base; **acepta** `True` / `False` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | rango azimutal; se puede recortar un cono en forma de abanico (p. ej. `(0, PI)` para media vuelta) |
| `u_min` | `float` | `0` | radio en el vértice (>0 da un tronco de cono "truncado") |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | colores del damero; `False` significa un color plano |
| `**kwargs` | `Any` | — | se reenvían a `Surface` (`fill_color`, `resolution`, …) |

#### Ejemplo: variaciones de `Cone`

A la izquierda, un cono estándar con el disco de la base (`show_base=True`); a la derecha, un cono en forma de abanico recortado con `u_min=0.5` (parte superior truncada) + `v_range=(0, PI)` (solo media vuelta).

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        a = Cone(base_radius=1, height=2, show_base=True)   # un cono estándar con el disco de la base
        a.shift(LEFT * 2.5)   # colocarlo a la izquierda
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # parte superior truncada + solo media vuelta
        b.set_color(GREEN)   # recolorear: el parámetro "color=" de una subclase de Surface no tiene efecto; llamar a set_color después de construir
        b.shift(RIGHT * 2.5)   # colocarlo a la derecha
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cones to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # establecer una vista oblicua
        win.play(Wait(1.5))   # pausar 2.4s para ver la diferencia de forma
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6s y terminar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: a la izquierda coloca un cono estándar con `show_base=True`, con su base cerrada por un disco; el de la derecha cambia tres cosas a la vez:

- `u_min=0.5` aplana el vértice en un tronco de cono.
- `v_range=(0, PI)` genera solo media vuelta de azimut, convirtiéndose en "medio cono cortado y abierto".
- y se recolorea en verde con `.set_color(GREEN)` (el parámetro `color=` no tiene efecto; véase la nota siguiente).

Orbitar 90° hacia el lateral revela la sección transversal cortada y la parte superior aplanada.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> Nota:
>
> - `u_min > 0` trunca el vértice del cono en un tronco de cono, dejando un orificio circular de radio `u_min` en la parte superior.
> - Tras recortar `v_range`, el cono queda "abierto" y se puede ver directamente su interior.
> - `direction` es `Z_AXIS` por defecto (vértice hacia arriba); pasar `RIGHT` lo coloca de lado.
> - Para recolorear, **no** escriba `Cone(..., color=GREEN)` — una subclase de `Surface` absorbe `color=` durante la construcción antes de que se generen las caras, por lo que el color no tiene efecto (comportamiento heredado, idéntico en ambos motores); la forma correcta es llamar a `.set_color(...)` después de construir (como en el ejemplo), o pasar `checkerboard_colors=False, fill_color=...`.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

Un cilindro con `direction` como eje central (una subclase de `Surface`), con tapas superior e inferior por defecto; es la clase base de `Line3D`. `set_direction()` y `add_bases()` se usan habitualmente.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | radio |
| `height` | `float` | `2` | altura a lo largo del eje central |
| `direction` | `Vector3DLike` | `Z_AXIS` | dirección del eje central; **acepta** vectores de dirección como `Z_AXIS`, `RIGHT` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | rango azimutal; es posible un medio cilindro (p. ej. `(0, PI)`) |
| `show_ends` | `bool` | `True` | si se dibujan las tapas superior/inferior; **acepta** `True` / `False` |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | resolución de muestreo |
| `**kwargs` | `Any` | — | se reenvían a `Surface` |

#### Ejemplo: variaciones de `Cylinder`

A la izquierda, el cilindro por defecto (con tapas superior e inferior); a la derecha, `show_ends=False` + `v_range=(0, PI)` media vuelta de pared + `direction=RIGHT` colocado horizontalmente.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        a = Cylinder(radius=0.8, height=2.5)   # un cilindro por defecto con tapas superior e inferior
        a.shift(LEFT * 2.5)   # colocarlo a la izquierda
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # sin tapas + media vuelta de pared
                     direction=RIGHT)   # hacer horizontal el eje central
        b.set_color(RED)   # recolorear: el parámetro "color=" de una subclase de Surface no tiene efecto; llamar a set_color después de construir
        b.shift(RIGHT * 2.5 + UP * 0.4)   # colocarlo a la derecha, un poco más alto
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cylinders to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establecer una vista oblicua
        win.play(Wait(1.5))   # pausar 2.4s para ver la diferencia de forma
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6s y terminar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: a la izquierda hay un cilindro con los valores por defecto (`show_ends=True`, con tapas superior e inferior, un tubo sólido); el de la derecha cambia tres cosas:

- `show_ends=False` elimina las tapas.
- `v_range=(0, PI)` conserva solo media vuelta de pared, convirtiéndose en un medio cilindro en forma de artesa.
- `direction=RIGHT` pasa el eje central de vertical a horizontal.

Por último, `.set_color(RED)` lo recolorea en rojo. Orbitar 90° muestra el interior de la pared desde el lado abierto.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> Nota:
>
> - `direction` cambia la **dirección del eje central**: tras pasar `RIGHT`, `height` se mide a lo largo del eje x, así que no siga tratándolo como una altura vertical.
> - `Cylinder` es la clase base de `Line3D`, por lo que todos los parámetros de `Line3D` (`thickness` es en realidad `radius`) se heredan de aquí.
> - Recolorear es igual que en `Cone`: el parámetro `color=` no tiene efecto (lo sobrescriben las caras del damero, comportamiento heredado); llame a `.set_color(...)` después de construir.

---

Véase también: [Objetos 3D básicos (1)](01-Objetos-3D-básicos-1-la-clase-base-de-caras-y-Cube.md) · [Superficies](02-Superficies-3D-Surface-Sphere-Torus.md)
