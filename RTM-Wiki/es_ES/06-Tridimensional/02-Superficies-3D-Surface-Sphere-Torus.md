# Superficies 3D: Surface, Sphere, Torus

`Surface` es el punto de entrada general para superficies paramétricas; `Sphere` / `Torus` (y [Cone / Cylinder](01b-Objetos-3D-básicos-2-segmentos-de-línea-flechas-y-sólidos-de-revolución.md)) son todas sus subclases. Recolorear cualquier subclase de `Surface` de esta página exige llamar a **`.set_color(...)` después de la construcción** — el parámetro de constructor `color=` se descarta aguas arriba y no tiene efecto (véase la nota de cada sección).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

Defina una superficie con `func(u, v) -> (x, y, z)`; se corta en `resolution` celdas de damero. Con ejes, normalmente se escribe `lambda u, v: axes.c2p(...)`.

Para colorear se usan habitualmente dos métodos: `set_fill_by_checkerboard(*colors, opacity=None)` cicla los colores según `(u_index + v_index) % n`, y `set_fill_by_value` aplica un degradado según el valor de la coordenada.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | obligatorio | ecuación paramétrica que devuelve una coordenada 3D |
| `u_range` | `tuple[float,float]` | `(0, 1)` | intervalo de u |
| `v_range` | `tuple[float,float]` | `(0, 1)` | intervalo de v |
| `resolution` | `int \| Sequence[int]` | `32` | un int fija u y v a la vez; pasar `(u_res, v_res)` los fija por separado; **no recomendado** fijarlo grande — el número de caras crece como `u_res × v_res` y también el tiempo de renderizado |
| `surface_piece_config` | `dict` | `{}` | config adicional para cada cara |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | color de relleno de la cara (lo sobrescribe `checkerboard_colors`; para usarlo, desactive antes el damero) |
| `fill_opacity` | `float` | `1.0` | opacidad |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | colores alternos del damero; pase `False` para desactivar el damero |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | color del trazo de cada cara |
| `stroke_width` | `float` | `0.5` | ancho del trazo |
| `should_make_jagged` | `bool` | `False` | cambia los anclajes de Bézier de suaves a polilínea (aspecto dentado) |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | factor de escala del anclaje de muestreo (no tocar) |
| `**kwargs` | `Any` | — | se reenvía a `VGroup`; `color=` se descarta aquí (véase la nota) |

#### Ejemplo: variaciones de `Surface`

Una superficie paramétrica en rampa espiral, damero azul por defecto; a mitad `set_fill_by_checkerboard` la recolorea en el sitio a un esquema verde/amarillo, y después orbita 90°.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctelo antes a la ventana
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # ecuación paramétrica de una rampa en espiral
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u da una vuelta completa, v abarca el radio interior/exterior
                       resolution=(16, 8))   # baja resolución: reduce el tiempo de renderizado y las caras siguen legibles
        self.add(surf)   # añade la superficie a la escena
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # fija una vista oblicua
        win.play(Wait(1.5))   # pausa 1.5 s para ver el damero azul por defecto
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # método: recolorea el damero en el sitio
        win.play(Wait(1.2))   # pausa 1.2 s para ver los nuevos colores
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa 1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: define una rampa en espiral con `lambda u, v` — `u` da una vuelta completa fijando el azimut mientras la altura sube como `u * 0.5`, y `v` fija la longitud del "radio" desde el radio interior 0.3 hasta el exterior 1.8. Con `resolution=(16, 8)` se corta en celdas de baja resolución, así que las celdas se leen con claridad y el renderizado sigue siendo rápido.

Hace una pausa de 1,5 s para mostrar el tablero de ajedrez azul predeterminado, luego `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` lo recolorea con un patrón alterno verde/amarillo (durante 1,2 s) y, por último, gira 90° para mostrar la forma 3D de la rampa.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> Nota:
>
> - `resolution` es la primera palanca sobre el tiempo de renderizado: número de caras = `u_res × v_res`, cada celda un polígono independiente. Una superficie ilustrativa en `(16, 8)` (128 celdas) basta para leer la estructura; el valor por defecto `32` (1024 celdas) es notablemente más lento.
> - **No** se apoye en `Surface(..., color=...)` para recolorear: `Mobject.__init__` aplica `color=` primero y las caras del damero se generan después, así que el color se sobrescribe (comportamiento aguas arriba, idéntico en ambos motores); recoloree con `set_fill_by_checkerboard(...)` o `.set_fill(...)`.

### Parámetros de set_fill_by_value

Colorea la superficie según el valor de la coordenada (un degradado); no se demuestra en los ejemplos (necesita un `ThreeDAxes` para invertir de vuelta a coordenadas de datos — uso avanzado):

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | obligatorio | se usa para volver a mapear las coordenadas de los puntos a coordenadas de datos |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | esquema de color; la forma de tupla permite personalizar los pivotes |
| `axis` | `int` | `2` | el valor de qué eje colorea la superficie: 0=x, 1=y, 2=z |
| `colors` | (alias de `**kwargs`) | - | equivale a `colorscale`; puede pasar solo uno de los dos |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

Una esfera estándar; cambie `u_range` (azimut) / `v_range` (ángulo polar) para recortar un casquete esférico, un hemisferio, etc.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | centro |
| `radius` | `float` | `1` | radio |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | resolución de muestreo; igual que en `Surface`, **no recomendado** fijarla grande |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | rango de azimut |
| `v_range` | `tuple[float,float]` | `(0, PI)` | rango del ángulo polar (0 = dirección del polo norte); `v_range=(0, PI/2)` recorta el hemisferio superior |
| `**kwargs` | `Any` | — | se reenvía a `Surface`; `color=` no tiene efecto, recoloree con `.set_color(...)` (`Dot3D` hace exactamente esto internamente) |

#### Ejemplo: variaciones de `Sphere`

Una esfera completa frente al hemisferio superior (casquete esférico) recortado con `v_range=(0, PI/2)`, orbitando 90° para mostrar el borde del corte.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctelo antes a la ventana
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        full = Sphere(radius=1, resolution=(24, 12))   # esfera completa: u una vuelta entera, v del polo norte al polo sur
        full.shift(LEFT * 2.5)   # la coloca a la izquierda
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range recorta el hemisferio superior
        half.set_color(RED)   # recolorea: el parámetro "color=" de una subclase de Surface no tiene efecto; llame a set_color tras la construcción
        half.shift(RIGHT * 2.5)   # la coloca a la derecha
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # fija una vista oblicua
        win.play(Wait(1.5))   # pausa 1.5 s para ver la forma del casquete esférico
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa 1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: a la izquierda hay una esfera completa (`v_range` es por defecto `(0, PI)`, del polo norte al polo sur en un solo barrido); la de la derecha estrecha `v_range` a `(0, PI/2)` — el ángulo polar solo llega al ecuador, produciendo el hemisferio superior rojo (un casquete esférico) cuya base abierta deja entrever el interior. Al orbitar 90° se ve claramente el borde del corte (el círculo del ecuador).

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> Nota: el 0 de `v_range` es la dirección del **polo norte**; `(0, PI/2)` es el hemisferio superior y `(PI/2, PI)` el inferior. `Sphere(..., color=RED)` no tiene efecto (`color=` se descarta aguas arriba, idéntico en ambos motores) — llame a `.set_color(RED)` después de la construcción, que es exactamente lo que hace `Dot3D` internamente.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

Un anillo/toro con forma de salvavidas; `major_radius` es el radio del anillo y `minor_radius` el radio del tubo.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | radio mayor (radio del anillo) |
| `minor_radius` | `float` | `1` | radio menor (radio del tubo) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | rango de ángulo alrededor del anillo (recorte un segmento para obtener un "tubo curvado") |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | rango de ángulo alrededor del tubo (corte a la mitad para obtener medio tubo) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | resolución de muestreo; igual que en `Surface`, **no recomendado** fijarla grande |
| `**kwargs` | `Any` | — | se reenvía a `Surface`; `color=` no tiene efecto, recoloree con `.set_color(...)` |

#### Ejemplo: variaciones de `Torus`

Un anillo completo frente al medio tubo recortado con `v_range=(0, PI)` (cortado a la mitad por la sección transversal del tubo), orbitando 90° para mostrar la sección transversal.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama internamente a self.play, así que conéctelo antes a la ventana
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # título del ejemplo
        self.add_fixed_in_frame_mobjects(title)   # fija el título a la pantalla
        full = Torus(major_radius=1.6, minor_radius=0.5)   # anillo completo por defecto: radio del anillo 1.6, radio del tubo 0.5
        full.shift(LEFT * 2.5)   # lo coloca a la izquierda
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range recorta la mitad del tubo
        half.set_color(GREEN)   # recolorea: el parámetro "color=" de una subclase de Surface no tiene efecto; llame a set_color tras la construcción
        half.shift(RIGHT * 2.5)   # lo coloca a la derecha
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # fija una vista oblicua
        win.play(Wait(1.5))   # pausa 1.5 s para ver la sección transversal del medio tubo
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima una órbita de 90°
        win.play(Wait(1.6))   # pausa 1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: a la izquierda hay un toro completo reducido (radio del anillo 1.6, radio del tubo 0.5); el de la derecha usa `v_range=(0, PI)` para reducir a la mitad el ángulo alrededor del tubo, abriendo el tubo verde a lo largo de su sección transversal longitudinal de modo que se ve la sección de la pared del tubo. Orbitar 90° hacia el lado deja obvia la diferencia entre las dos formas.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> Nota:
>
> - En `Torus`, `u` recorre el anillo y `v` el tubo: recortar `u_range` da un "segmento de tubo curvado", recortar `v_range` da un "tubo abierto" — no los intercambie.
> - El valor por defecto `major_radius=3` es más ancho que el fotograma; redúzcalo a su escena cuando lo use de verdad.
> - Recolorear es igual que en `Sphere`: solo funciona `.set_color(...)`.

## Malla de profundidad: `MeshBatch` (avanzado)

Las caras de `Surface` se pintan por defecto en orden de pintor. Ese orden no puede resolver una superficie que se cruza consigo misma ni un borde que atraviesa una cara. `MeshBatch` envía en su lugar los quads a través del búfer de profundidad de la GPU.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # abre una ventana RTM
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), coordenadas de mundo
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # se envía cada fotograma
        win.play(Wait(0.8))
        win.close()
```

El quad naranja está en `z = 0.6` y el azul en `z = -0.6`; la prueba de profundidad hace que el naranja ocluya al azul. Para usar esto con una `Surface`, coloque las cuatro esquinas de cada cara en `quads`.

### `MeshBatch`

| Miembro | Significado |
| --- | --- |
| `MeshBatch()` | lote vacío |
| `append(quads, colors)` | añade quads; devuelve self |
| `quads` | float `(Q, 4, 3)`, cuatro esquinas en coordenadas de mundo |
| `colors` | float `(Q, 4, 4)`, RGBA por esquina en 0–1 |
| `build_vertices(viewport, width, height)` | lo llama la ventana cada fotograma; proyecta a NDC + profundidad (rara vez se llama a mano) |

Precalcule una `Surface` plana en lugar de escribir los quads a mano:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # la malla lleva colores planos
surf.set_stroke(width=0)             # la malla no traza las caras
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| Miembro | Significado |
| --- | --- |
| `MeshBatch.from_surface(surface)` | precalcula cada cara en un lote indexado; devuelve un nuevo `MeshBatch` |
| `append_indexed(vertices, quads, colors=None)` | vértices únicos `(N, 3)` + índices `(Q, 4)`; las esquinas compartidas se proyectan una vez |
| `mark_geometry_dirty()` | descarta la proyección en caché tras editar los arreglos privados de vértices |
| `len(mesh)` / `mesh.quad_count` | número de quads |

`from_surface` acepta caras opacas con relleno plano y 3–4 esquinas. Una cara sombreada (`shade_in_3d=True`), un relleno translúcido o un trazo visible lanzan `ValueError` con el índice de la cara problemática; pase `ignore_strokes=True` para descartar los trazos deliberadamente (una advertencia). El precalculado es una instantánea: no sigue transformaciones ni cambios de color posteriores de la `Surface` — vuelva a construirlo, o edite los arreglos y llame a `mark_geometry_dirty()`.

La malla sustituye al pintor para esa superficie, así que no haga también `self.add(surf)`. Para mover o animar la geometría, use `MeshMobject` más abajo: es un mobject de escena, así que `shift`/`rotate`/`.animate` editan la malla. Una `Surface` sombreada por defecto usa `MeshMobject.from_surface(surf, shade=True)`.

### Animar la malla: `MeshMobject`

Un `MeshBatch` es una instantánea: `shift`/`rotate`/`scale` sobre la `Surface` precalculada nunca le llega. `MeshMobject` coloca la malla en la escena como un mobject, de modo que las transformaciones habituales de manim (y `.animate`) la editan y la ventana la envía cada fotograma:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # no hace falta win.set_mesh
self.play(mesh.animate.shift(RIGHT * 2))
```

| Miembro | Significado |
| --- | --- |
| `MeshMobject.from_surface(surface)` | precalcula una `Surface` plana en un mobject de escena |
| `MeshMobject.from_surface(surface, shade=True)` | precalcula también la iluminación de caras de `shade_in_3d` |
| `MeshMobject.from_surface(surface, lit=True)` | conserva los colores base y lleva normales para `win.set_mesh_light` |
| `MeshMobject(vertices, quads, colors=None)` | vértices únicos explícitos + índices `(Q, 4)` + RGBA por esquina |
| `mesh.quad_count` | número de quads |
| `mesh.to_mesh_batch()` | el `MeshBatch` del fotograma, refrescado tras una transformación |

- Añada el `MeshMobject` a la escena; no añada también la `Surface` precalculada.
- Todos los `MeshMobject` de la escena (también anidados dentro de un `Group`) y un lote explícito de `win.set_mesh(...)` se fusionan en la única malla nativa del fotograma. El total fusionado sigue limitado por `MeshBatch.MAX_QUADS`.
- La malla se registra antes de las primitivas del pintor, así que las superposiciones 2D quedan encima; otros mobjects 3D se pintan después de la malla sin importar la profundidad (véanse los Límites).
- Un `Transform` entre dos `MeshMobject`s que cambie los colores por esquina los interpola; una transformación solo de geometría conserva la caché de proyección.
- `shade=True` acepta las caras por defecto `shade_in_3d=True` y precalcula la iluminación de caras de dos paradas de manim: la luz del mundo se lee en el primer fotograma con una cámara 3D, las dos paradas sombreadas se reparten entre las cuatro esquinas del quad, y la rejilla las interpola después como el degradado por cara del pintor. Se incluyen las transformaciones aplicadas antes de ese fotograma (`shift`/`rotate`/`scale`) — las tangentes de sombreado se reconstruyen a partir de las esquinas actuales, por lo que coincide con precalcular la superficie ya transformada. La iluminación se refresca cuando cambian los vértices de la malla o la luz del mundo, así que las transformaciones y los movimientos de luz posteriores también se siguen; una transformación solo de color conserva sus colores interpolados, y un movimiento de cámara por sí solo no vuelve a sombrear (el sombreado es independiente de la cámara). Sin cámara 3D, la cara conserva su color de relleno plano.

Adjúntela a la ventana:

| Método | Significado |
| --- | --- |
| `win.set_mesh(mesh)` | envía la malla de este fotograma (un `MeshBatch`, un `MeshGroup` o una lista de lotes); `None` equivale a `clear_mesh()` |
| `win.clear_mesh()` | desconecta la malla y vuelve al pintor |
| `MeshGroup(*batches)` | varios lotes dibujados como una sola malla, en el orden de la lista |

Un `MeshGroup` permite que partes independientes tengan su propia geometría sin añadirse a los arreglos de las demás:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # o win.set_mesh([terrain, markers])
```

El orden de la lista es el orden de dibujo, lo que importa para quads translúcidos; los quads opacos los resuelve por píxel el búfer de profundidad.

### Mallas iluminadas (`lit=True`)

La ruta `shade=True` de arriba precalcula la iluminación de manim en los colores de vértice en la CPU. La ruta nativa conserva los colores base y envía las normales de cara a la GPU, de modo que un material puede añadir un brillo que sigue a la cámara:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| Parámetro | Por defecto | Significado |
| --- | --- | --- |
| `direction` | `None` | dirección hacia la luz en espacio de cámara; `None` sigue el `light_source` de la cámara |
| `ambient` | 0.35 | luz plana en todas partes |
| `diffuse` | 0.75 | término Lambert |
| `specular` | 0.0 | brillo Blinn-Phong |
| `shininess` | 32 | exponente del brillo |

Para geometría construida a mano, `MeshBatch(lit=True)` calcula una normal plana por quad; `append(quads, colors, normals=...)` y `append_indexed(vertices, quads, colors, normals=...)` aceptan normales explícitas (`(N, 3)` por vértice único para sombreado suave, o `(Q, 4, 3)` por esquina para caras planas). Las normales están en espacio de mundo y se rotan a espacio de cámara al enviarlas. El shader invierte una normal hacia el observador, así que las superficies abiertas de dos caras se iluminan por ambos lados. `ambient=1, diffuse=0, specular=0` es idéntico píxel a píxel a la ruta sin iluminación; `shade=True` y `lit=True` no se pueden combinar en una misma malla.

### Profundidad frente a la malla

La malla escribe el búfer de profundidad; las primitivas del pintor (vectores, texto, imágenes) hacen la prueba de profundidad contra él **sin escribir profundidad**. Por defecto el texto y las superposiciones 2D quedan delante, exactamente como antes. Un vector o una imagen 3D participa cuando lo marca:

```python
label.set_shade_in_3d(True)     # o label.shade_in_3d = True
img.set_shade_in_3d(True)
```

Su profundidad en unidades de pintado (la misma clave de espacio de cámara que usa manim para ordenar el contenido 3D) se mapea al rango `[0, 1]` de la malla, de modo que la parte que queda detrás de la malla se oculta mientras la parte fuera de su silueta se sigue dibujando. Las unidades sin la marca se mapean a profundidad 0 y quedan encima.

### Límites

- Solo quads; divida los triángulos usted mismo, o use `MeshBatch.from_surface` / `MeshMobject.from_surface` / la ruta automática de `Surface`.
- Por fotograma: `MAX_MESH_VERTS = 524288` vértices — hasta 131072 quads por la ruta de envío indexada (`MeshBatch.MAX_QUADS`).  Añadir más allá lanza `ValueError` en vez de recortar la malla nativa; solo los arreglos crecidos directamente se truncan, con un `RuntimeWarning`.
- Las compilaciones nativas antiguas sin `AddMeshIndexed` usan el respaldo expandido de seis vértices: 87381 quads.
- Varios lotes comparten ese único presupuesto por fotograma; `MeshGroup` cambia la propiedad y el orden, no la capacidad.
- `append` añade; `win.set_mesh` envía el lote actual cada fotograma y no acumula llamadas.
- La malla se dibuja primero y el 2D después, así que el texto, las fórmulas y las imágenes siempre quedan encima. Un `MeshMobject` no pinta nada por sí mismo: el pintor lo omite y la ventana aporta su lote.
- Los quads translúcidos superpuestos siguen siendo una aproximación; no hay ordenación por píxel.
- Un lote indexado proyecta cada vértice único una vez y luego reúne cuatro vértices de esquina por quad (seis índices) para la ruta nativa; la proyección y el búfer de índices se reutilizan hasta que cambien la vista o la geometría (18k quads: ~4.5 ms por reconstrucción, ~0.04 ms en caché). Un lote de `append` sigue reproyectándose cada fotograma. En una compilación nativa sin `AddMeshIndexed`, se usa en su lugar el respaldo expandido de seis vértices.
- Una `Surface` con miles de caras que permanece en el pintor emite un `RuntimeWarning` que apunta a `MeshBatch.from_surface` (`RTM_AUTO_DEPTH=1` es la alternativa automática).

### Profundidad automática (experimental)

Desde RTM 2.0.3, una `Surface` apta puede usar el búfer de profundidad sin escribir `MeshBatch` a mano:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

Requisitos: una cámara 3D, una `Surface` de nivel superior, caras opacas, `shade_in_3d=False`, color del trazo igual al relleno y ninguna otra geometría 3D iluminada en el fotograma.

Corrige la oclusión; no elimina el coste en Python de `set_fill` / `set_stroke` por cara. Para muchas caras, actualice los colores en una sola escritura de arreglo, o use `MeshBatch`.

---

Véase también: [Basic 3D Objects (1)](01-Objetos-3D-básicos-1-la-clase-base-de-caras-y-Cube.md) · [Polyhedra](03-Poliedros-la-familia-Polyhedron-y-las-envolventes-convexas.md)
