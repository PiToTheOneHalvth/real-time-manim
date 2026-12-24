# Funciones de utilidad 3D (three_d_utils)

`mobject/three_d/three_d_utils.py` es un conjunto de funciones de utilidad a nivel de módulo que extraen las coordenadas de la esquina inicial/final de un `VMobject`, sus puntos inicial/final del degradado y la normal unitaria en cualquier anclaje; todas se pueden importar directamente mediante `from manim import ...`.

Estas funciones solo tienen sentido para una **única cara 3D** (un solo `VMobject`): pasar una envolvente `VGroup` como `Cube` o `Sphere` degenera (las esquinas vuelven a `ORIGIN`, las normales a `UP`), así que primero tome una subcara como `cube[i]` y luego consúltela.

## Esquinas inicial/final y puntos inicial/final del degradado

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

Cuatro funciones de consulta de esquinas/puntos finales: las coordenadas de la esquina inicial (el índice de `points` siempre es 0) y de la esquina final (índice `((len(points)-1)//6)*3`), ese índice en sí, y los puntos inicial/final del degradado (que coinciden con las esquinas inicial/final, para degradados de `set_stroke`/`set_fill`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | la cara vectorial 3D que se consulta (una sola cara, no una envolvente `VGroup`) |

> **Devuelve**: las funciones que devuelven coordenadas devuelven `Point3D` (`np.ndarray`); `get_3d_vmob_end_corner_index` devuelve un índice `int`; para un `vmob` vacío, las funciones de esquina devuelven `ORIGIN`. También existe `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`, que siempre devuelve 0 — véase «No demostrado» al final de la página.

#### Ejemplo: esquinas inicial/final y marcadores de normales

Toma una cara de un cubo translúcido, marca su esquina inicial (esfera roja) y su esquina final (esfera amarilla), e imprime en la consola los puntos finales del degradado y las normales inicial/final.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que hay que conectarlo primero a la ventana
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # cubo translúcido
        face = cube[0]   # tomar una cara (un único VMobject; estas funciones solo tienen sentido para ella)
        p0 = get_3d_vmob_start_corner(face)   # coordenadas de la esquina inicial (el índice siempre es 0)
        p1 = get_3d_vmob_end_corner(face)   # coordenadas de la esquina final
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # puntos inicial/final del degradado = esquinas inicial/final
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # normal unitaria en la esquina inicial
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # normal unitaria en la esquina final
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # imprimir los resultados de la consulta en la consola
        print("gradient:", g0, g1)   # los puntos inicial/final del degradado son simplemente las esquinas inicial/final
        print("normals:", n0, n1)   # normales unitarias en las esquinas inicial/final
        d0 = Dot3D(p0, radius=0.09, color=RED)   # la esfera roja marca la esquina inicial
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # la esfera amarilla marca la esquina final
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # flecha normal en la esquina inicial
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # flecha normal en la esquina final
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establecer una vista oblicua
        win.play(Wait(1.5))   # pausar 1.5 s para ver los marcadores
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6 s y finalizar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: construye un cubo translúcido, toma su primera cara con `cube[0]` (un único `VMobject`), consulta la esquina inicial `p0`, la esquina final `p1`, los puntos inicial/final del degradado y las normales unitarias inicial/final, y las imprime en la consola.

En pantalla, una esfera roja marca la esquina inicial y una amarilla la esquina final, y se dibuja una flecha verde desde cada esquina a lo largo de su normal. Orbitar 90° muestra que las dos flechas normales siempre apuntan perpendicularmente hacia fuera de la cara — el significado intuitivo de una «normal local a la cara».

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> Nota:
>
> - En la salida de consola `end idx: 6` — el índice de la esquina final se calcula sobre el array `points` (`((len-1)//6)*3`), no es un número de cara/vértice, así que no lo use como `faces[6]`.
> - Las dos coordenadas que devuelven los puntos inicial/final del degradado son exactamente las esquinas inicial/final (`g0 == p0`); es una entrada de conveniencia preparada para interfaces como «sombreado de degradado a lo largo de la dirección inicio→fin».

## Consultas de normal unitaria

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

Consulta la normal unitaria en cualquier posición mediante el índice de anclaje; los dos envoltorios inicial/final equivalen a pasar siempre 0 / el índice de la esquina final. La normal proviene de la normal de sombreado 3D de la cara en ese punto, y recurre a `UP` cuando `vmob` está vacío.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | la única cara 3D que se consulta |
| `point_index` | `int` | required (solo `get_3d_vmob_unit_normal`) | el índice del anclaje en el array `points` |

> **Devuelve**: `Vector3D` (un vector de dirección unitario, `np.ndarray`).

#### Ejemplo: `get_3d_vmob_unit_normal` en un índice de anclaje

Toma los anclajes inicial / medio / final de una cara lateral de un cubo y dibuja en cada uno una flecha normal verde perpendicular a la cara.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que hay que conectarlo primero a la ventana
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fijar el título a la pantalla
        face = Cube(side_length=2)[1]   # usar una cara diferente (una lateral) para muestrear varios anclajes
        end_idx = get_3d_vmob_end_corner_index(face)   # índice de la esquina final en points
        idxs = [0, end_idx // 2, end_idx]   # los tres anclajes: inicial / medio / final
        arrows = VGroup()
        for i in idxs:   # dibujar una flecha normal en cada anclaje
            p = face.points[i]   # coordenadas del anclaje
            n = get_3d_vmob_unit_normal(face, i)   # consultar la normal unitaria por índice de anclaje
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # poner los tres índices en la etiqueta
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establecer una vista oblicua
        win.play(Wait(1.5))   # pausar 1.5 s para ver las tres flechas normales
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # animar una órbita de 90°
        win.play(Wait(1.6))   # pausar 1.6 s y finalizar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: toma solo una cara lateral del cubo (sin el cubo completo), usa `get_3d_vmob_end_corner_index` para calcular el índice de la esquina final, luego toma los anclajes inicial / medio / final, consulta la normal unitaria en cada uno y dibuja una flecha verde, con los tres índices impresos en la etiqueta. Las tres flechas son perpendiculares al mismo plano y apuntan en la misma dirección; orbitar 90° hacia un lado confirma que realmente están «unidas a la cara» y giran con ella.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> Nota:
>
> - El índice para `face.points[i]` y el `point_index` de `get_3d_vmob_unit_normal` son el mismo índice del array `points`; índices fuera de rango o impares (puntos de control Bézier) pueden dar una normal geométricamente sin sentido.
> - En una cara plana, las normales inicial/media/final son casi idénticas (la normal de un plano es constante); para ver variar la normal se necesita una cara de superficie curva.

No demostrado:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — siempre devuelve `0`, sin ningún parámetro que variar ni fotograma que cambie; incluso en la consola es solo un único 0, así que no merece la pena un vídeo.
- Este grupo de funciones es cálculo puro (recibe un `VMobject`, devuelve un `ndarray`); las esferas roja/amarilla y las flechas verdes del fotograma son el resultado dibujado de sus valores de retorno — las funciones en sí no participan en el renderizado.
- Llamarlas directamente sobre una envolvente `VGroup` como un `Cube` o `Sphere` completo degenera: un `VGroup` no tiene `points` propios, así que las esquinas vuelven a `ORIGIN` y las normales a `UP` — primero debe tomar una sola cara como `cube[i]`, tal como hacen los ejemplos.

---

Véase también: [Poliedros](03-Poliedros-la-familia-Polyhedron-y-las-envolventes-convexas.md) · [Superficies](02-Superficies-3D-Surface-Sphere-Torus.md)
