# Áreas y rectángulos de Riemann

Esta sección cubre el área bajo una curva y la aproximación integral:

- `get_area` produce el área rellena desde la curva hasta el eje x (o hasta otra curva);
- `get_riemann_rectangles` produce el grupo de rectángulos de suma de Riemann (muestreo por la izquierda / por la derecha / por el punto medio).

Las tangentes y derivadas están en [Derivadas, antiderivadas y tangentes](05c-Derivadas-antiderivadas-y-tangentes.md).

> Nota:
>
> - ambos métodos requieren que `graph` sea el valor de retorno de `ax.plot`; internamente leen su función de muestreo y `t_min` / `t_max`.
> - el signo del área se gestiona automáticamente — cuando la curva está por debajo del eje x, `get_riemann_rectangles` invierte el color para mostrar el área negativa.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

Devuelve un `Polygon` que representa el área bajo la curva dentro de `x_range` (o el área entre dos curvas).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | required | la curva objetivo |
| `x_range` | `tuple[float, float] \| None` | `None` → el rango completo de la curva | el intervalo x del área |
| `color` | color único / secuencia de colores | `(BLUE, GREEN)` | una lista genera un degradado a lo largo de x |
| `opacity` | `float` | `0.3` | opacidad del relleno |
| `bounded_graph` | `ParametricFunction \| None` | `None` | curva límite superior; una vez dada, el área queda **entre** las dos curvas |
| `**kwargs` | — | — | se pasan a `Polygon` |

#### Ejemplo: área bajo una curva con `get_area`

Se demuestran sucesivamente dos tipos de área sobre la parábola `0.5x²-0.5`:

- primero el área con degradado verde desde `[0,2]` hasta el eje x;
- tras eliminarla, se añade la recta `y=3` y se demuestra el área entre dos curvas de `bounded_graph`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # sistema de coordenadas con números de marca
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # la parábola
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(quad), run_time=1.3)   # dibuja la parábola

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": el área desde bajo la curva hasta el eje x
                           color=(GREEN_B, GREEN_D), opacity=1)   # parámetros "color"/"opacity": color único, lista de degradado y opacidad
        win.play(FadeIn(area), run_time=1.2)   # el área con degradado verde aparece
        win.play(FadeOut(area), run_time=0.8)   # se elimina para hacer sitio a la demostración entre dos curvas

        bound = ax.plot(lambda x: 3, color=RED)   # la segunda curva y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" más "bounded_graph": el área entre las dos curvas
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.9)   # dibuja la recta límite superior
        win.play(FadeIn(area2), run_time=1.2)   # el área entre las dos rectas aparece
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código:

- la primera `get_area` no recibe `bounded_graph`, así que el área es la comprendida entre la curva y el eje x; pasar una lista de colores `color=(GREEN_B, GREEN_D)` genera un degradado a lo largo de x, y `opacity=1` la hace sólida.
- la segunda dibuja primero el límite superior `y=3`, luego `bounded_graph=bound` cambia la región de integración a la comprendida entre las dos curvas (la curva abajo, la recta arriba), y `opacity=0.6` mantiene algo de transparencia.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> Nota:
>
> - `bounded_graph` debe estar **por encima** de `graph`, de lo contrario el área es negativa y la dirección se invierte.
> - `get_area` devuelve un `Polygon`, que puede envolverse en animaciones `FadeIn` / `Transform`.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

Produce el grupo de rectángulos de suma de Riemann (un `VGroup`), dividido en celdas por `dx` y con alturas fijadas por el muestreo según `input_sample_type`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | required | la curva que se aproxima |
| `x_range` | `Sequence[float] \| None` | `None` → el rango completo de la curva | el intervalo sobre el que se distribuyen los rectángulos |
| `dx` | `float` | `0.1` | ancho del rectángulo (unidades de datos) |
| `input_sample_type` | `str` | `"left"` | punto de muestreo: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | ancho del trazo del rectángulo |
| `stroke_color` | `ParsableManimColor` | `BLACK` | color del trazo |
| `fill_opacity` | `float` | `1` | opacidad del relleno |
| `color` | color / secuencia de colores | `(BLUE, GREEN)` | color único o degradado (interpolado por posición) |
| `show_signed_area` | `bool` | `True` | invierte el color para mostrar el área negativa cuando la curva está por debajo del eje x |
| `bounded_graph` | `ParametricFunction \| None` | `None` | rectángulos de Riemann entre dos curvas |
| `blend` | `bool` | `False` | si los rectángulos vecinos mezclan sus colores |
| `width_scale_factor` | `float` | `1.001` | factor de ajuste fino del ancho del rectángulo (elimina las costuras en el trazo) |

#### Ejemplo: aproximación por suma de Riemann con `get_riemann_rectangles`

Se dibujan dos versiones de rectángulos para la misma parábola:

- muestreo por el extremo izquierdo con `dx=0.25` (amarillo, área negativa con color invertido automáticamente);
- tras eliminarlos, muestreo por el punto medio con `dx=0.5` + un degradado `(BLUE, GREEN)`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # sistema de coordenadas con números de marca
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # la parábola que se aproxima
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(quad), run_time=1.3)   # dibuja la parábola

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": el grupo de rectángulos de suma de Riemann
                                          dx=0.25,   # parámetro "dx": ancho del rectángulo
                                          input_sample_type="left",   # parámetro "input_sample_type": muestreo por el extremo izquierdo
                                          color=YELLOW)   # parámetro "color": relleno de color único (área negativa con color invertido automáticamente)
        win.play(FadeIn(rects), run_time=1.2)   # los rectángulos por el extremo izquierdo aparecen
        win.play(FadeOut(rects), run_time=0.8)   # se eliminan y se cambia al muestreo por el punto medio

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # más ancho, así que hay menos rectángulos
                                           input_sample_type="center",   # muestreo por el punto medio
                                           color=(BLUE, GREEN))   # lista multicolor: se genera un degradado automáticamente
        win.play(FadeIn(rects2), run_time=1.2)   # los rectángulos por el punto medio + degradado aparecen
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código:

- `dx=0.25` corta 20 rectángulos sobre `[-2.5, 2.5]`; el muestreo por el extremo izquierdo significa que la altura es el valor de la función en el **extremo izquierdo** de cada pequeño intervalo — las alturas son negativas donde la curva está por debajo del eje x, y `show_signed_area=True` invierte su color automáticamente (azul verdoso).
- la segunda versión tiene `dx=0.5`, la mitad del número, y `input_sample_type="center"` toma el punto medio (una mejor aproximación); `color=(BLUE, GREEN)` hace que los colores de los rectángulos vayan del azul al verde por posición.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> Nota:
>
> - cuanto menor es `dx`, mejor es la aproximación, pero cuantos más rectángulos hay, más lento resulta.
> - `input_sample_type` debe escribirse completo como `"left"` / `"right"` / `"center"`; no se aceptan abreviaturas.
> - el área negativa invertida se controla con `show_signed_area`.

---

Véase también: [Gráficas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md) · [Etiquetas de gráficas y líneas auxiliares](05b-Etiquetas-de-gráficas-y-líneas-auxiliares.md) · [Derivadas, antiderivadas y tangentes](05c-Derivadas-antiderivadas-y-tangentes.md)
