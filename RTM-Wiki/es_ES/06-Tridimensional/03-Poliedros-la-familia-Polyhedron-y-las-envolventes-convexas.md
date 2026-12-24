# Poliedros: la familia Polyhedron y las envolventes convexas

Todos los poliedros heredan de `Polyhedron` (`VGroup`): internamente `.faces` son los polígonos de las caras, además de un `.graph` cuyos vértices son `Dot3D`; ambos están enlazados por un updater: arrastre `polyhedron.graph[v]` y todo el sólido se deforma con él.

Esta página cubre el poliedro personalizado `Polyhedron`, los cuatro sólidos platónicos `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron`, y la envolvente convexa automática `ConvexHull3D`.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

Un poliedro convexo definido por una «tabla de coordenadas de vértices + tabla de índices de caras» (la idea detrás de los archivos OFF): los vértices de cada cara se cierran automáticamente del primero al último en el orden de la lista.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | requerido | lista de coordenadas de los vértices; el índice es el número de vértice |
| `faces_list` | `list[list[int]]` | requerido | qué índices de vértice componen cada cara |
| `faces_config` | `dict` | `{}` | parámetros de construcción para los `Polygon` de las caras; por defecto se inyecta `{"fill_opacity": 0.5, "shade_in_3d": True}` |
| `graph_config` | `dict` | `{}` | parámetros de construcción para el `Graph` de vértices; por defecto se inyecta `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` |

> **Devuelve**: ninguno (construye una instancia). Puede acceder directamente a `.faces` (un `VGroup` de caras) y `.graph` (un `Graph`), además de `.layout` y `.edges`.

#### Ejemplo: variantes de `Polyhedron`

Una pirámide cuadrada de 5 vértices escrita a mano (4 caras laterales + 1 base); la 3.ª cara lateral se colorea de amarillo y el ápice de rojo, y luego `graph[4].animate` arrastra el ápice: el updater propaga la deformación de todo el sólido.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # cableado de seguridad: animate se reproduce directamente con win.play (solo los métodos de escena como move_camera llaman realmente a self.play)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 vértices de la base + 1 ápice
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 caras laterales + 1 base
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # config de las caras: azul translúcido
        )
        pyramid.shift(LEFT * 2)   # desplaza todo a la izquierda para dejar sitio a la deformación
        pyramid.faces[2].set_color(YELLOW)   # recolorea la 3.ª cara (una cara lateral)
        pyramid.graph[4].set_color(RED)   # colorea el vértice del ápice
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # confirma la estructura en la consola
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   # pausa 0,8 s para ver la cara y el vértice coloreados
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # arrastra el ápice: el updater deforma todo el sólido
        win.play(Wait(1.6))   # pausa 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero construye una pirámide cuadrada azul translúcida a partir de las tablas de vértices y caras y la desplaza hacia la izquierda para dejar espacio para la deformación; colorea `faces[2]` de amarillo y `graph[4]` (el vértice) de rojo, e imprime los recuentos de caras/vértices para confirmar la estructura. Después de que la vista oblicua se detenga durante 1,5 s, `graph[4].animate.shift(...)` arrastra el vértice hacia abajo a la derecha durante 1,7 s. Como las caras siguen a los vértices a través del actualizador, toda la pirámide se hunde en tiempo real y se convierte en un cono inclinado.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> Nota:
>
> - **Probado el 2026-10-17**: una animación `.animate` como `graph[4].animate.shift(...)` la construye `_AnimationBuilder` y se reproduce directamente con `win.play(builder)`; **no** vuelve a llamar a `self.play` — el `self.play = win.play` de la primera línea es un cableado de seguridad (lo que realmente llama a `self.play` es un método de escena como `move_camera`, que este ejemplo no utiliza).
> - Los índices de `faces_list` remiten al orden de `vertex_coords`; si se equivoca, obtendrá caras rotas y auto-intersectadas.
> - `fill_color` se pasa a través de `faces_config` (un parámetro de `Polygon`), no mediante la trampa de `set_color` de una Surface.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

Los cuatro sólidos platónicos (4 / 8 / 20 / 12 caras), todos ellos presets de `Polyhedron`; asimismo admiten el acceso a `.graph` / `.faces` y la deformación de vértices.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | longitud de la arista |
| `**kwargs` | `Any` | — | se reenvía a `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Ejemplo: los cuatro sólidos platónicos

Tetraedro / octaedro / icosaedro / dodecaedro en fila, con un vértice del octaedro coloreado de rojo y una cara de amarillo, orbitando 90° para mostrar las cuatro formas.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctelo primero a la ventana
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        solids = VGroup(
            Tetrahedron(edge_length=1),      # tetraedro de 4 caras
            Octahedron(edge_length=1),       # octaedro de 8 caras
            Icosahedron(edge_length=0.9),    # icosaedro de 20 caras
            Dodecahedron(edge_length=0.7),   # dodecaedro de 12 caras
        ).arrange(RIGHT, buff=1.2)   # dispone en fila de izquierda a derecha
        solids.to_edge(DOWN, buff=1.4)   # lo baja un poco para dejar sitio al título
        octa = solids[1]   # toma el octaedro para demostrar el acceso a los atributos
        octa.graph[0].set_color(RED)   # colorea un vértice (graph es el Graph de vértices)
        octa.faces[2].set_color(YELLOW)   # colorea una cara (faces es el VGroup de caras)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   # pausa 0,8 s para ver los cuatro sólidos
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: coloca los cuatro sólidos platónicos en fila a lo largo de la parte inferior del marco con una longitud de arista decreciente y añade una etiqueta de base; a continuación, toma el segundo (el octaedro) para hacer una demostración del acceso a la estructura: `graph[0]` es de color rojo y `faces[2]` es de color amarillo. Después de que la vista oblicua se detenga durante 1,5 s, gira 90°, mostrando la forma casi esférica del icosaedro y el cambio de sombreado de las grandes caras pentagonales del dodecaedro a medida que gira.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> Nota: con la misma `edge_length`, los cuatro sólidos difieren mucho en tamaño visual (distinto número de vértices), por lo que el ejemplo la reduce para mantenerlos equilibrados. `graph` es un `Graph` y `faces` es un `VGroup`, y se accede a ellos por índice entero; los vértices son `Dot3D` por defecto y las aristas no tienen trazo por defecto (`stroke_opacity: 0`), así que el color solo se muestra en los puntos y las caras.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

Dado un conjunto de puntos 3D, calcula automáticamente la envolvente convexa como un `Polyhedron` (con vértices, caras y aristas ya resueltos), para visualizar la «forma encerrada por puntos dispersos».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*points` | `Point3D` | requerido | los puntos que participan en la envolvente (argumentos posicionales, no una lista) |
| `tolerance` | `float` | `1e-5` | tolerancia numérica de quickhull |
| `**kwargs` | `Any` | — | se reenvía a `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Ejemplo: `ConvexHull3D` calcula una envolvente convexa

6 puntos dispersos (marcados con pequeñas esferas rojas), encerrados automáticamente en una envolvente convexa verde translúcida, orbitando 90° para mostrar la envolvente.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctelo primero a la ventana
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 puntos 3D
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # calcula automáticamente la envolvente convexa como poliedro
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # marca los puntos originales con pequeñas esferas rojas
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # establece una vista oblicua
        win.play(Wait(1.5))   # pausa 0,8 s para ver la envolvente
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: dispersa 6 puntos en el espacio y los marca con pequeñas esferas rojas; `ConvexHull3D(*pts)` calcula en un solo paso el casco que los engloba a todos (de color verde translúcido, con los puntos rojos interiores visibles), además de una etiqueta de base. Después de que la vista oblicua se detenga durante 1,5 s, gira 90° y, desde un lado, se puede ver cómo el casco «abraza» los puntos más externos y se abomba, mientras que los puntos interiores quedan ocultos detrás de las caras translúcidas.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> Nota:
>
> - `ConvexHull3D` toma argumentos posicionales (`ConvexHull3D(*pts)`); no pase una única lista.
> - Con menos de 4 puntos, o si todos los puntos son coplanares, no se puede calcular una envolvente sólida y degenera; deje `tolerance` en su valor por defecto a menos que el conjunto de puntos esté numéricamente mal condicionado.

---

Véase también: [Superficies](02-Superficies-3D-Surface-Sphere-Torus.md) · [Utilidades 3D](04-Funciones-de-utilidad-3D-three_d_utils.md)
