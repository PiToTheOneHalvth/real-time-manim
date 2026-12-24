# Utilidades de vectores y geometría (1): space_ops

`utils/space_ops.py` proporciona utilidades de geometría para rotación de vectores, ángulos, normalización, centroides, intercambio con números complejos y más; todas disponibles mediante `from manim import ...`. RTM reutiliza directamente la implementación de manim, con un cálculo numpy idéntico bit a bit.

Los tres ejemplos de esta página muestran la rotación de un vector alrededor de un eje, el ángulo y el centroide, y el área mediante la fórmula del cordón (shoelace) con vértices de un polígono regular; todos se han renderizado en RTM. Las funciones restantes están en la tabla rápida de la segunda mitad de la página.

## Trampas de nomenclatura (lea esto primero)

El código fuente **no** tiene los siguientes nombres, que son comunes en otros forks/tutoriales de Manim — no los llame directamente:

| Puede aparecer en tutoriales | Forma correcta en esta versión (0.21.0) |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | combínelo usted mismo: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` es un método de `Line` en 2D |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — rotar un vector alrededor de un eje

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

Gira un vector `angle` radianes alrededor de `axis`, devolviendo un nuevo vector (el original no se modifica); es la herramienta más común para «calcular una nueva posición mediante un ángulo», p. ej. `rotate_vector(RIGHT, TAU/8)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | requerido | vector a rotar (2D rellena automáticamente z=0; >3 dimensiones lanza `ValueError`) |
| `angle` | `float` | requerido | ángulo de rotación (radianes, sentido antihorario positivo) |
| `axis` | `Vector3DLike` | `OUT` | eje de rotación |

> **Devuelve**: `Vector3D` (`np.ndarray`).

#### Ejemplo: el mismo vector rotado 45° y 90°

Partiendo de `RIGHT` se dibuja una flecha gris; `rotate_vector(RIGHT, PI / 4)` da una flecha amarilla de 45° y `rotate_vector(RIGHT, PI / 2)` una flecha verde de 90° (que aterriza exactamente en `UP`), con dos arcos que marcan los ángulos rotados.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #origen de coordenadas
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #vector base: RIGHT mismo
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #dibujar primero la flecha base

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #rotar 45° en sentido antihorario alrededor del eje predeterminado OUT
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #arco de 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #el resultado de rotar 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #rotar 90°: RIGHT pasa a ser exactamente UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #arco de 0 → 90° (un barrido mayor)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #el resultado de rotar 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #nota inferior: el vector original no cambia
        win.play(FadeIn(note), run_time=0.8)   #la nota aparece con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: la flecha gris `RIGHT` es el vector sin rotar, la amarilla es el resultado de 45° y la verde el de 90° (`RIGHT` rotado 90° se convierte exactamente en `UP`, apuntando hacia arriba). Los dos arcos tienen radios distintos y no se solapan, lo que deja claro que `angle` se mide en sentido antihorario alrededor del eje `OUT` normal a la pantalla; tras la rotación, el `RIGHT` original no se modifica — la función devuelve un vector **nuevo**.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> Nota:
>
> - `angle` está en **radianes**, no en grados (`45°` es `PI / 4` o `45 * DEGREES`).
> - Para rotar «alrededor de cualquier eje», pase el tercer argumento `axis`; en 3D lo más habitual es usar `X_AXIS` / `Y_AXIS`.
> - Para la forma matricial, use `rotation_matrix(angle, axis)`.

## Ángulo, ángulo polar y centro: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| Firma | Significado |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | ángulo entre dos vectores, **siempre en `[0, π]`** (fórmula de semiángulo con arctan2, numéricamente estable) |
| `angle_of_vector(vector) -> float` | ángulo polar del vector proyectado sobre el plano xy (`atan2`, `(-π, π]`); también acepta un conjunto de puntos `(2, n)` y devuelve un array de ángulos por punto |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | media aritmética de los puntos (centroide con pesos iguales) |
| `midpoint(point1, point2)` | punto medio de dos puntos (azúcar sintáctico para `center_of_mass([p1, p2])`) |

#### Ejemplo: ángulo entre dos vectores y centroide de un cuadrilátero irregular

A la derecha se dibujan dos vectores rojo y azul y `angle_between_vectors` mide el ángulo entre ellos, marcado con un arco (el valor se muestra al lado); abajo a la izquierda se unen cuatro puntos en orden formando un cuadrilátero irregular, `center_of_mass` coloca un punto dorado en el centroide y el `midpoint` del borde inferior coloca un punto medio verde.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        a = Vector([2.6, 0.9, 0], color=RED)   #vector 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #vector 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #ángulo entre los dos vectores, siempre en [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #sus ángulos polares, usados para colocar el arco
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #arco entre las dos flechas
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #valor del ángulo
        win.play(Create(a), FadeIn(la), run_time=1.0)   #dibujar v1 primero
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #luego dibujar v2
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #medir el ángulo

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #cuatro puntos abajo a la izquierda (un cuadrilátero irregular)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #unir los puntos en orden formando un cuadrilátero
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #cuatro vértices
        com = center_of_mass(pts)   #centroide = media aritmética de los puntos
        star = Dot(com, radius=0.12, color=GOLD)   #punto del centroide
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #punto medio del borde inferior
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #el cuadrilátero irregular
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #marcador del centroide
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #marcador del punto medio
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #la nota inferior aparece con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: después de dibujar los dos vectores de la derecha, `angle_between_vectors` da un valor en radianes (`0.808 rad` en pantalla, con la etiqueta desplazada al espacio entre los vectores para que ya no cubra el arco, el vector `v1` ni las etiquetas), y los ángulos inicial y final del arco se colocan usando `angle_of_vector` para medir el ángulo polar de cada vector; el ángulo puede ser como máximo `[0, π]`, por lo que el orden no importa. Los cuatro puntos rojos de la parte inferior izquierda se unen para formar un cuadrilátero irregular; el `center_of_mass` dorado se sitúa en el «centro de gravedad» (la media aritmética de los cuatro puntos, etiqueta en el espacio a la izquierda del cuadrilátero) y el `midpoint` verde se sitúa exactamente en el centro del borde inferior (etiqueta desplazada hacia fuera, debajo de la forma): el centroide también funciona con formas irregulares.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> Nota:
>
> - Estas funciones reciben todas **arrays de numpy** — para un mobject como `Vector`, llame primero a `.get_end()` para obtener las coordenadas.
> - `angle_of_vector` solo mira el plano xy (se ignora la componente z); para un ángulo en 3D use siempre `angle_between_vectors`.

## Polígonos: `regular_vertices` / `shoelace` / `shoelace_direction`

| Firma | Significado |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | genera `n` vértices equiespaciados en un círculo de radio `radius`, devolviendo `(array de vértices, ángulo inicial)`; cuando `start_angle=None`, `n` par empieza en 0 y `n` impar en 90° |
| `shoelace(x_y) -> float` | fórmula del cordón para el área **con signo**; se le debe pasar `np.array`, y la implementación es `np.trapezoid(y, x)` — **no añade automáticamente la arista de cierre**, así que para un polígono cerrado añada usted mismo el primer punto otra vez |
| `shoelace_direction(x_y) -> str` | si el sentido de giro es `"CW"` o `"CCW"` (convención de la implementación original: área positiva → `"CW"`) |

#### Ejemplo: el área de un pentágono regular y un cuadrado en sentido horario

A la izquierda, `regular_vertices(5, radius=1.4, start_angle=PI / 2)` obtiene los vértices del pentágono y los une; tras cerrar el bucle manualmente, `shoelace` da el área con signo (`-4.660` mostrado) y `shoelace_direction` da `CCW`. A la derecha, un cuadrado ordenado en sentido horario «abajo a la izquierda → arriba a la izquierda → arriba a la derecha → abajo a la derecha» produce `4.0` y `CW` de la misma manera — invierta el orden de los vértices y el signo del área se invierte con él.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #vértices de un pentágono regular de radio 1.4 + ángulo inicial
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #mitad izquierda: pentágono regular
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #puntos en los cinco vértices
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #título de la figura izquierda
        area = shoelace(np.array(list(verts) + [verts[0]]))   #fórmula del cordón: área con signo (pasar np.array, añadir el primer punto para cerrar)
        dire = shoelace_direction(np.array(verts))   #sentido de giro: "CW" o "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #valor del área
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #dirección
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #aparece el pentágono completo
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #las líneas de área y dirección

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #mitad derecha: un cuadrado ordenado en sentido horario
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(abajo a la izquierda → arriba a la izquierda → arriba a la derecha → abajo a la derecha)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #título de la figura derecha
        sarea = shoelace(np.array(sq + [sq[0]]))   #orden horario + primer punto cerrado → el área con signo es positiva
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #el cuadrado en sentido horario
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #su área y dirección
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #nota inferior: debe estar cerrado, debe ser np.array
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: a la izquierda, `regular_vertices` muestra los cinco vértices del pentágono; después de unirlos, al añadir de nuevo el primer punto, `shoelace` puede calcular el área completa (`-4.660`, exactamente el negativo de `½·n·r²·sin(2π/n)`). A la derecha, el cuadrado obtiene deliberadamente sus vértices en el sentido de las agujas del reloj, por lo que el área se convierte en el `4.0` positivo y el `shoelace_direction` se marca como `CW`. Juntos, los dos ejemplos permiten llegar a la siguiente conclusión: el **valor absoluto** del área es el tamaño del polígono y el **signo** viene determinado por el sentido de giro. Las líneas de área/dirección de ambas columnas están alineadas con una línea de base común más abajo, y la nota inferior se sitúa dentro de un margen seguro, por lo que las dos líneas `shoelace_direction` y la nota ya no se superponen.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> Nota: en el ejemplo se tropieza con ambos escollos.
>
> - Pasar a `shoelace` una `list` normal de Python lanza `TypeError` (debe ser `np.array`), y **no cierra automáticamente** (el primer punto debe añadirse manualmente al final; de lo contrario, falta la contribución de la última arista).
> - `shoelace_direction` solo mira el signo, así que no importa si se pasa o no el punto de cierre.

## Otras funciones de `space_ops` (tabla rápida)

Incluye matrices de rotación, alineación con el eje Z, intercambio con números complejos y herramientas de baja frecuencia (los parámetros y valores predeterminados están integrados en las firmas y descripciones):

| Firma | Significado |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | matriz de rotación 3×3 alrededor de cualquier eje (usa `Rotation.from_rotvec` de scipy); `homogeneous=True` devuelve una forma homogénea 4×4, `axis` se normaliza primero |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | devuelve una matriz SO(3) `M` con `M @ [0,0,1] = normalize(vector)`; orienta caras/círculos/conos «con Z por defecto» en cualquier lugar, se usa dentro de `Cube.generate_points` para colocar sus 6 caras |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | normaliza a un vector unitario; para un vector cero devuelve `fall_back` (predeterminado, todo ceros) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | gira `start_vect` `TAU/n` cada vez para obtener `n` direcciones equiespaciadas (predeterminado 4 = arriba, derecha, abajo, izquierda) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | complejo → punto 3D: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | punto 3D → complejo (solo las dos primeras componentes) |
| `complex_func_to_R3_func(complex_func) -> Callable` | envuelve una función compleja en una función 3D que puede pasarse directamente a `ParametricFunction`/`Surface` (útil para graficar `e^z`, `z²`) |
| `norm_squared(v) -> float` | longitud al cuadrado del vector (sin raíz cuadrada) |
| `cross(v1, v2) -> Vector3D` | producto vectorial 3D (`np.cross` escrito a mano) |
| `rotation_about_z(angle) -> np.ndarray` | matriz de rotación 3×3 alrededor de Z |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | transpuesta (rotación inversa) de una matriz de rotación |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | cuaternión → matriz de rotación |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | cuaternión → matriz de rotación transpuesta |
| `normalize_along_axis(array, axis) -> np.ndarray` | normalización en el sitio a lo largo de un eje dado |
| `quaternion_mult(*quats)` | producto de Hamilton de cuaterniones; sin argumentos devuelve la identidad `[1,0,0,0]` |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | ángulo + eje → cuaternión |
| `angle_axis_from_quaternion(quaternion)` | cuaternión → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | conjugado del cuaternión (se niega la parte imaginaria) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | normal unitaria del plano de dos vectores; `DOWN` cuando es degenerado |
| `line_intersection(line1, line2) -> np.ndarray` | intersección de dos líneas del **plano xy** (cada una definida por dos puntos); las líneas paralelas o una componente z lanzan una excepción |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | puntos más cercanos de dos líneas espaciales (o rayos); admite arrays por lotes |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | los dos extremos de la mediatriz de una línea definida por dos puntos (se puede especificar la normal) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` azimut, `phi` polar) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | número de enrollamiento de un polígono alrededor del origen (1 = contiene el origen) |
| `cross2d(a, b)` | producto cruz/determinante 2D; admite lotes `(n,2)` |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | genera una matriz bandeada de 0/1 (1 cerca de la diagonal) |
| `earclip_triangulation(verts, ring_ends) -> list` | índices de triangulación por recorte de orejas para polígonos con agujeros (algoritmo interno, para rellenos/mallas) |

No demostrado: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / la familia de cuaterniones / `normalize` / `norm_squared` / `cross` / `cross2d` y otras funciones matriciales de numpy puro — su salida son números o arrays, que se corresponden bit a bit con el ejemplo de rotación y la tabla trigonométrica, sin una visualización independiente.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — visualmente idénticas a «dos líneas, un punto de intersección», con valores leídos directamente de las coordenadas.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — intercambios de sistema de coordenadas; visualmente equivalentes a «el punto se queda quieto».

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — algoritmos internos o herramientas de baja frecuencia sin semántica visual independiente.

---

Véase también: [Utilidades de rutas y secuencias](04b-Rutas-de-transformación-y-utilidades-de-secuencias-paths-simple_functions-iterables.md) | [Direcciones y constantes](03-Direcciones-y-constantes-matemáticas.md)
