# Cuadrículas y el plano complejo (NumberPlane / ComplexPlane)

Superponer una cuadrícula de fondo sobre `Axes` da el sistema de coordenadas de "lienzo" más habitual: `NumberPlane` proporciona el papel cuadriculado, y `ComplexPlane` es su versión con números complejos (las etiquetas del eje y llevan una `i`). `c2p`/`n2p`/`plot`/`add_coordinates` funcionan en ambos; para los parámetros véase [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md).

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

Sin números de tick ni puntas de flecha por defecto; las etiquetas de los ejes apuntan hacia abajo a la derecha; `c2p`/`plot`/`add_coordinates` se heredan todas de `Axes`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, paso 1 | igual que en `Axes`; el valor por defecto usa los radios del fotograma **sin redondear** |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 unidad de datos = 1 unidad de Manim (la cuadrícula llena la pantalla) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | estilo de las líneas principales de la cuadrícula (`stroke_color`/`stroke_width`/`stroke_opacity` son todos ajustables) |
| `faded_line_style` | `dict \| None` | el estilo principal con sus valores a la mitad | estilo de las líneas de subdivisión atenuadas |
| `faded_line_ratio` | `int` | `1` | densidad de subdivisión: `2` → 4 partes por celda, `3` → 9 partes, `0` no dibuja líneas atenuadas |
| `make_smooth_after_applying_functions` | `bool` | `True` | sin efecto por ahora, mantenga el valor por defecto |
| `**kwargs` | — | — | se pasan a `Axes` (`axis_config`, `y_axis_config`, `tips`…) |

> **Devuelve**: una instancia de `NumberPlane`. Tras la construcción, `background_lines` y `faded_lines` (ambos `VGroup`) pueden extraerse por separado.

#### Ejemplo: lienzo de cuadrícula con `background_line_style` / `faded_line_ratio`

Las líneas principales de la cuadrícula se vuelven líneas verde azulado gruesas y semitransparentes (`stroke_opacity=0.6`, `stroke_width=4`), y `faded_line_ratio=2` subdivide cada celda en 2×2 líneas atenuadas de nuevo, de modo que toda la pantalla es una hoja de papel cuadriculado subdividida de forma uniforme.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribe el título

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # parámetro "background_line_style": estilo de las líneas principales de la cuadrícula
            faded_line_ratio=2,   # parámetro "faded_line_ratio": subdivide cada celda en 2x2 líneas atenuadas
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(plane), run_time=1.2)   # dibuja la cuadrícula principal + las líneas de subdivisión atenuadas
        win.play(FadeIn(lab), run_time=0.3)   # la etiqueta resumen aparece con un fundido
        win.play(Wait(0.6))   # espera 0.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: `NumberPlane()` sin rangos es "la hoja de papel cuadriculado por defecto que llena la pantalla"; `background_line_style` solo cambia el color/grosor/opacidad de la cuadrícula principal, y `faded_line_ratio` controla la densidad de subdivisión de cada celda (ajústelo a `0` para dibujar solo la cuadrícula principal). `Create` dibuja la cuadrícula principal y las líneas atenuadas juntas, en orden.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> Nota: `NumberPlane` usa por defecto `x_length=None` (1 unidad de datos = 1 unidad de Manim), así que cambiar `x_range` cambia directamente lo densa que es la cuadrícula; para fijar las proporciones en pantalla pase `x_length`/`y_length` explícitamente, igual que en `Axes`.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

Un `NumberPlane` adaptado a los números complejos: las etiquetas del eje y llevan automáticamente una `i` (`1i, 2i, -1i…`), y todos los parámetros se heredan de `NumberPlane` (`x_range`, `y_range`, `background_line_style`…).

| Método | Firma | Descripción |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → punto de la escena; un número complejo localiza el punto directamente |
| `point_to_number` / `p2n` | `(point) -> complex` | punto de la escena → número complejo (la inversa de `n2p`) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | por defecto produce etiquetas reales en el eje x y `1i, 2i…` en el eje y |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | añade etiquetas de coordenadas; pase `[2, 1j, -3, -2j]` para personalizarlas |

#### Ejemplo: ubicar un número complejo con `n2p` + un vector con `get_vector`

Sobre un plano complejo azul: un punto amarillo se coloca directamente con `n2p(2+1j)` y se acompaña de una etiqueta `MathTex`, y una flecha verde va desde el origen hasta `1-2i` con `get_vector([1, -2])`.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribe el título

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # los parámetros de rango/paso son los mismos que en NumberPlane
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # cambia las líneas de la cuadrícula a azules
        ).add_coordinates()   # las etiquetas del eje y llevan una i automáticamente (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": convierte el número complejo 2+i directamente en un punto de la escena
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # etiqueta del número complejo
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": una flecha desde el origen hasta (1,-2)
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de los métodos
        win.play(Create(cplane), run_time=1.0)   # dibuja el plano complejo (incluidas las etiquetas i)
        win.play(FadeIn(lab), run_time=0.3)   # la etiqueta resumen aparece con un fundido
        win.play(FadeIn(d1), Write(label), run_time=0.6)   # entran el punto amarillo y la etiqueta "2+i"
        win.play(GrowArrow(vec), run_time=0.6)   # la flecha verde crece desde el origen
        win.play(Wait(0.6))   # espera 0.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: `ComplexPlane` es simplemente un `NumberPlane` con semántica de números complejos. Tras `add_coordinates()` las etiquetas del eje y pasan a ser `1i/2i`; `n2p(2+1j)` convierte el número complejo directamente en coordenadas de la escena para el punto amarillo; `get_vector([1, -2])` traza una flecha desde el origen hasta `1-2i` (las coordenadas se pasan en orden x/y).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> Nota:
>
> - `get_vector` toma una **secuencia de números x/y** `[1, -2]`, no un número complejo; para un número complejo llame primero a `n2p` y luego dibuje la flecha a mano.
> - las etiquetas `i` del eje y pasan por `MathTex`; la fuente depende del motor de composición de RTM/CE y es una diferencia normal.

## NumberPlane.get_vector (solo tabla)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `coords` | sequence | requerido | coordenadas de datos (orden x, y); devuelve un `Arrow` desde el **origen** hasta ese punto (`buff=0`) |
| `**kwargs` | — | — | se pasan a `Arrow` (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **Devuelve**: un `Arrow`; véase la sección de ComplexPlane más arriba para un ejemplo (`GrowArrow` lo hace crecer).

## NumberPlane.prepare_for_nonlinear_transform (solo tabla)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | número mínimo de segmentos de Bézier insertados en cada trazado, para que las animaciones no lineales posteriores como `ApplyFunction` sean suaves; llámelo una vez antes de la animación de deformación |

---

Véase también: [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md) · [Sistemas de coordenadas polares y 3D](07-Coordenadas-polares-y-3D.md)
