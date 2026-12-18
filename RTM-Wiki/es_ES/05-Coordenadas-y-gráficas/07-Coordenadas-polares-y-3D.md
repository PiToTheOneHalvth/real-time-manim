# Coordenadas polares y 3D

Esta sección trata sobre coordenadas no cartesianas y 3D:

- `PolarPlane`, el plano polar (`plot_polar_graph` dibuja una línea para `r=f(θ)`);
- `ThreeDAxes`, el sistema de coordenadas 3D (conversión `c2p(x,y,z)`, `move_camera` rota la vista);
- `Axes.plot_surface`, superficies paramétricas.

Los tres ejemplos se renderizan realmente (`surface` se trata en la última sección).

> Nota: Una escena 3D debe usar `ThreeDScene`, y debe conectar `self.play = win.play` antes de `move_camera`. `move_camera` llama internamente a `self.play`, así que si no lo conecta, se produce un error o la imagen se congela.

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

Plano polar: círculos concéntricos = marcas de radio, líneas radiales = marcas de ángulo; admite `add_coordinates()` (números de radio + etiquetas de ángulo).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | radio máximo |
| `size` | `float \| None` | `None` | diámetro del plano (una vez indicado, anula el escalado automático a partir del radio) |
| `radius_step` | `float` | `1` | espaciado entre círculos concéntricos |
| `azimuth_units` | `str` | `"PI radians"` | unidad de las etiquetas de ángulo: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | espaciado de las líneas radiales (número de fracciones de π) |
| `azimuth_direction` | `str` | `"CCW"` | dirección positiva del ángulo (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | tamaño de fuente de las etiquetas de ángulo |
| `background_line_style` | `dict \| None` | `None` | estilo de los círculos concéntricos y las líneas radiales (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | densidad de las líneas de subdivisión atenuadas (`0` las desactiva) |

#### Ejemplo: `plot_polar_graph` dibuja una rosa de cinco pétalos

`PolarPlane(size=6)` etiqueta los ángulos en fracciones de π, `add_coordinates()` añade números de marca; `plot_polar_graph(lambda th: 2*sin(5θ))` dibuja una rosa de cinco pétalos.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        plane = PolarPlane(size=5,   #parámetro "size": diámetro del plano
                           azimuth_units="PI radians",   #parámetro "azimuth_units": etiquetar los ángulos acimutales en fracciones de π
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #estilo de los círculos concéntricos y las líneas radiales
                           ).add_coordinates()   #"add_coordinates": números de radio + etiquetas de ángulo
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": dibujar una curva polar para r=f(θ)
                                      theta_range=[0, TAU], color=ORANGE)   #rosa de cinco pétalos
        lab = VGroup(
            Text("plot_polar_graph", font_size=18, color=GREY_B),
            MathTex(r"(2\sin(5\theta))", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN, buff=0.3)   #etiqueta de leyenda del parámetro
        win.play(Create(plane), FadeIn(lab), run_time=1.7)   #el plano polar (con etiquetas) y la leyenda aparecen juntos
        win.play(Create(rose), run_time=2.0)   #dibujar la curva de la rosa
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana RTM


# ===== Ejemplo 2: sistema de coordenadas 3D ThreeDAxes ==========================
```

Qué hace este código:

- Los círculos concéntricos y las líneas radiales de `PolarPlane` son una cuadrícula cuyo estilo se define uniformemente mediante `background_line_style`.
- `plot_polar_graph` acepta una función escalar `r(θ)` (no un vector `(x,y)`), la muestrea en `theta_range=[0, TAU]` y la convierte en puntos cartesianos para conectarlos; `2*sin(5θ)` es la clásica rosa de cinco pétalos.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> Nota:
>
> - La función que se pasa a `plot_polar_graph` devuelve un **radio** (escalar), no coordenadas.
> - RTM y CE difieren ligeramente en el orden de dibujo de los fotogramas intermedios de `Create(PolarPlane)` (la imagen final es idéntica); al comparar fotograma a fotograma, tome como referencia el fotograma final.

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

Sistema de coordenadas 3D (la versión 3D de `Axes`): ejes x/y/z + conversión 3D `c2p(x, y, z)`, `add_coordinates(x, y, z)` añade marcas por eje.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | rango de datos y paso de las marcas de cada eje |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | longitud en pantalla de cada eje |
| `z_axis_config` | `dict \| None` | `None` | estilo del eje z |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | orientación del eje z |
| `gloss` | `float` | `0.5` | **Parámetro de upstream; la ruta de renderizado Vulkan de RTM no lo lee (sin efecto visual)** — solo aparece en los shaders OpenGL propios de manim (`manim/renderer/shaders/**/*.glsl`); RTM no pasa por esa ruta, por lo que cambiar este valor no tiene efecto |

#### Ejemplo: `ThreeDAxes` + `move_camera` para ver la profundidad

Después de configurar las marcas en `ThreeDAxes`, coloque dos puntos espaciales `c2p(1,1,2)` / `c2p(-2,2,-3)`; `move_camera(theta=-0.6, phi=1.1)` rota a una vista 3D y la diferencia de profundidad entre los dos puntos se hace visible de inmediato.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        self.play = win.play   #move_camera llama internamente a self.play, así que conéctelo primero
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        self.add_fixed_in_frame_mobjects(title)
        win.play(Write(title), run_time=1.0)   #escribir el título

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #rango de datos de los tres ejes
                        x_length=7, y_length=7, z_length=5)   #longitud en pantalla de cada eje
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": marcas dadas para x/z, predeterminadas para y
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": coordenadas de datos 3D -> punto de la escena
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = MathTex(r"\mathrm{ThreeDAxes} + \mathrm{c2p}(1,1,2)\ \text{/}\ \mathrm{c2p}(-2,2,-3)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   #etiqueta de leyenda del método
        self.add_fixed_in_frame_mobjects(lab)
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #los ejes 3D y la leyenda aparecen juntos
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.9)   #los dos puntos espaciales aparecen con fundido
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #"move_camera": rotar a una vista 3D para mostrar la profundidad
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana RTM


# ===== Ejemplo 3: superficie paramétrica Axes.plot_surface =====================
```

Qué hace este código:

- `self.play = win.play` conecta el `self.play` de manim con la ventana RTM (`move_camera` lo llama internamente).
- `c2p(1,1,2)` convierte coordenadas de datos 3D en un punto de la escena, que se pasa directamente a `Dot`.
- `move_camera(theta=-0.6, phi=1.1)` rota la cámara: desde la vista inicial, la superposición de los puntos rojo y verde oculta la profundidad, pero tras rotar, la distancia a lo largo de z se abre de inmediato.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> Nota:
>
> - El **orden** es primero `win.scene = self`, luego `self.play = win.play`, para que `move_camera` surta efecto.
> - Los tres argumentos de `add_coordinates` corresponden a los ejes x/y/z (`None` = marcas predeterminadas).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` muestrea `f(u, v)` en una superficie paramétrica (`resolution=(u segments, v segments)`) y devuelve una `Surface`. Se le puede aplicar `FadeIn` / `Create` o transformar como a un mobject normal.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | obligatorio | función de altura paramétrica `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | los dos intervalos de parámetros |
| `resolution` | `Sequence[int]` | `(32,32)` | cuántos segmentos cortar a lo largo de u/v (menos segmentos, caras más toscas) |

#### Ejemplo: `plot_surface(sin(u)·cos(v))` para ver la ondulación de la superficie

Se dibuja `sin(u)*cos(v)` sobre los mismos `ThreeDAxes`; `resolution=(12, 12)` mantiene las caras claramente visibles; finalmente `move_camera` rota a una vista 3D para mostrar la ondulación.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        self.play = win.play   #move_camera llama internamente a self.play, así que conéctelo primero
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        self.add_fixed_in_frame_mobjects(title)   #pin the title to the screen: text stays upright when the camera turns
        win.play(Write(title), run_time=1.0)   #write the title

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #rango de datos de los tres ejes
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": superficie paramétrica
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #rangos u/v y resolución de la cuadrícula
        lab = VGroup(
            Text("plot_surface", font_size=24, color=GREY_B),
            MathTex(r"(\sin(u)\cos(v))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   #etiqueta de leyenda del método
        self.add_fixed_in_frame_mobjects(lab)   #pin the caption too, so the camera cannot tilt it
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and caption arrive together
        win.play(FadeIn(surf), run_time=1.2)   #fade the surface in
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #turn to a 3D view to see the surface
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: `plot_surface` primero divide `u_range × v_range` en una cuadrícula paramétrica según `resolution`; para cada celda de la cuadrícula toma las cuatro esquinas `c2p(u, v, f(u,v))` y las une en una cara, que luego entrega al renderizador.

`resolution=(12, 12)` produce 144 caras en total; tras `FadeIn`, cada cara se sombrea según su propia normal, así que después de rotar la vista puede ver los picos y valles de `sin(u)·cos(v)`. Esta es una **superficie paramétrica**: `u` / `v` no pasan por `c2p`; se pasan directamente a la función de altura propia de `plot_surface`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> Nota:
>
> - `plot_surface` es una **superficie paramétrica** (`(u,v) → f(u,v)`), no es lo mismo que `plot` (`x → f(x)`).
> - `resolution` cuenta **segmentos**, no puntos: `(12, 12)` produce 12×12 = 144 caras; muy pocos segmentos hacen que la superficie parezca poligonal.
>
> La versión RTM de esta página está alineada fotograma a fotograma con la versión de ManimCE (198 fotogramas / 3.30s, `frames>4.0: 0`, cubierto por `tests/test_plot_surface.py`).

---

Véase también: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Cuadrículas y el plano complejo](04-Cuadrículas-y-el-plano-complejo-NumberPlane-ComplexPlane.md) · [Representación de curvas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md)
