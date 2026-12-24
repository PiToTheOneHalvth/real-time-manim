# Objetos 3D básicos (1): la clase base de caras y Cube

Un objeto 3D debe colocarse en una `ThreeDScene` y tener la vista de la cámara configurada (`set_camera_orientation(phi=..., theta=...)`) antes de que se muestre su forma sólida.

Esta página cubre la clase base de caras vectoriales 3D `ThreeDVMobject`, además de tres primitivas habituales `Cube` / `Prism` / `Dot3D`.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

La variante 3D de `VMobject` y la clase base de toda cara vectorial 3D; se sombrea mediante iluminación 3D (el aspecto 3D de «frente brillante / lado oscuro» proviene de ella). En el uso cotidiano se va directamente a sus subclases (caras de `Cube`, un `Polygon` convertido a 3D, etc.) y rara vez se construye por sí sola.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | si participa en el sombreado por iluminación 3D; con `False` se sombrea como un objeto plano ordinario (las seis caras igual de brillantes, el aspecto 3D desaparece) |
| `**kwargs` | `Any` | — | se reenvían a `VMobject.__init__` (`stroke_width`, `fill_color`, …) |

> **Devuelve**: nada (construye una instancia). La clase base no tiene vídeo de ejemplo propio; el efecto de iluminación se ve directamente en el ejemplo de `Cube` de abajo (las caras de los dos cubos se iluminan con distinto brillo).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

Un cubo formado por 6 caras `Square` (una subclase de `VGroup`), azul translúcido y sin trazo por defecto.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | longitud de la arista; **acepta** cualquier número positivo |
| `fill_opacity` | `float` | `0.75` | opacidad del relleno (0–1); si se reduce, las caras traseras se transparentan |
| `fill_color` | `ParsableManimColor` | `BLUE` | color del relleno; **acepta** cualquier constante de color o valor hex |
| `stroke_width` | `float` | `0` | grosor del trazo de las caras; **acepta** cualquier número no negativo, sin trazo por defecto |
| `**kwargs` | `Any` | — | se reenvían a `VGroup`/`Mobject` |

#### Ejemplo: variaciones de `Cube`

Un cubo azul translúcido por defecto, contrastado con uno pequeño verde sólido y de trazo más grueso; `move_camera` orbita 90° para mostrar el otro lado.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla para que siempre mire al espectador
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # valores por defecto: lado 2, azul translúcido, sin trazo
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # verde sólido, trazo más grueso
        b.next_to(a, RIGHT, buff=1.2)   # lo coloca a la derecha del cubo por defecto
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver el efecto 3D
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # anima una órbita de 90° para ver el otro lado
        win.play(Wait(1.6))   # pausa de 1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero abre una ventana RTM, vincula la escena a ella y fija el título del ejemplo a la pantalla.

Después coloca dos cubos: a la izquierda el de valores por defecto (lado 2, azul translúcido, sin trazo), a la derecha el modificado (lado 1.2, verde sólido, trazo 6), cada uno con una etiqueta en el suelo.

`set_camera_orientation` salta a la vista oblicua en un solo fotograma y hace una pausa de 1.5 s; luego `move_camera` anima una órbita de 90°, y se puede ver cómo las caras laterales del cubo cambian de brillo al girar: ese es el sombreado por iluminación 3D en acción.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> Nota:
>
> - `move_camera` llama internamente a `self.play`; en RTM debe escribirse primero `self.play = win.play`, o la cámara no se moverá.
> - `Cube` usa por defecto `fill_opacity=0.75` (translúcido), por lo que las caras traseras se transparentan ligeramente; pase `1.0` para un cubo sólido.
> - Las etiquetas son texto 3D ordinario (apoyado en el suelo) y se inclinan con la vista, lo cual es justamente la prueba de que viven en el espacio 3D.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

La generalización de `Cube`: un ortoedro estirado a las tres longitudes de lado `[x, y, z]`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | las tres longitudes de lado `[x, y, z]`; **acepta** cualesquiera tres números positivos |
| `**kwargs` | `Any` | — | igual que en `Cube` (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### Ejemplo: variaciones de `Prism`

El ortoedro plano `[3, 2, 1]` por defecto, contrastado con un prisma rojo alto y delgado `[1, 1, 3]`, orbitando 90° para mostrar las tres proporciones de lado.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        a = Prism(dimensions=[3, 2, 1])   # longitudes de lado por defecto [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # prisma rojo alto y delgado
        b.next_to(a, RIGHT, buff=1.2)   # lo coloca a la derecha del prisma por defecto
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver la diferencia de longitudes de lado
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: coloca dos prismas —el `[3, 2, 1]` por defecto a la izquierda (ancho y plano), y el `[1, 1, 3]` recoloreado a rojo translúcido a la derecha (delgado y alto)—, cada uno con una etiqueta en el suelo que indica sus longitudes de lado. Tras la pausa de 1.5 s en la vista oblicua, orbita 90°, y al llegar al lado se ve claramente el «pilar alto» `[1, 1, 3]` erguido.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> Nota: `Prism` no es más que `Cube` reescalado a lo largo de los tres lados; `dimensions` se ordena `[x, y, z]` (z es la vertical), así que no los intercambie. Pasar `[1, 1, 1]` da un `Cube` de lado 1.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

Una especialización de `Sphere`: una pequeña esfera de baja resolución usada para marcar un punto en el espacio 3D (el equivalente 3D del `Dot` bidimensional).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | centro de la esfera; **acepta** `[x, y, z]` o un vector de dirección como `UR` |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | radio; **acepta** cualquier número positivo, el ejemplo usa `0.4` / `0.5` para que sea más fácil de ver |
| `color` | `ParsableManimColor` | `WHITE` | color |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | número de muestras u/v; mayor es más suave y más lento; el ejemplo usa `(4, 2)` para contrastar el aspecto facetado |
| `**kwargs` | `Any` | — | se reenvían a `Sphere` |

#### Ejemplo: variaciones de `Dot3D`

Tres esferas ampliadas: una grande roja marca un punto, y dos verdes comparan la suavidad de la resolución muy baja `(4, 2)` frente a la `(8, 8)` por defecto.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctalo primero a la ventana
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # esfera roja grande que marca un punto 3D
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # resolución muy baja: facetas marcadas
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # por defecto (8, 8): algo más suave
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # cierra la ventana RTM
```

Qué hace este código: coloca tres esferas ampliadas en el espacio 3D.

- Una esfera roja grande arriba y a la derecha (`radius=0.5`) que demuestra cómo marcar un punto mediante coordenadas.
- Una esfera verde abajo a la izquierda, con `resolution=(4, 2)`, con muy pocas caras y facetas marcadas.
- Una esfera verde abajo a la derecha, con la `(8, 8)` por defecto, claramente más suave.

Orbitar 90° muestra los «bordes poligonales» de la esfera de baja resolución junto a la superficie lisa de la de alta resolución.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> Nota:
>
> - El `radius=0.08` por defecto de `Dot3D` es muy pequeño; el clip lo amplía a 0.4–0.5 solo para poder verlo. Al marcar puntos reales, elija el radio en función de la escala de la escena.
> - Cuanto menor sea la `resolution`, menor será el tiempo de renderizado; para fines de marcado es suficiente tal cual.

---

Véase también: [Objetos 3D básicos (2)](01b-Objetos-3D-básicos-2-segmentos-de-línea-flechas-y-sólidos-de-revolución.md) · [Superficies](02-Superficies-3D-Surface-Sphere-Torus.md)
