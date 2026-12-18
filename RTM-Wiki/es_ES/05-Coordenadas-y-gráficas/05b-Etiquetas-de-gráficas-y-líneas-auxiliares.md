# Etiquetas de gráficas y líneas auxiliares

Esta sección cubre cómo anotar y apoyar una curva dibujada con `ax.plot`:

- `plot_implicit_curve` dibuja la curva implícita `f(x,y)=0`;
- `get_graph_label` / `get_T_label` colocan etiquetas y marcadores triangulares sobre la curva;
- `get_vertical_lines_to_graph` traza líneas discontinuas verticales desde el eje x hasta la curva;
- `get_secant_slope_group` construye un grupo Δx / Δy / línea secante.

Las tangentes y las derivadas están en [Derivadas, antiderivadas y tangentes](05c-Derivadas-antiderivadas-y-tangentes.md).

> Nota: todos estos métodos cuelgan de `Axes` (y de sus subclases, como `NumberPlane`), así que primero debe existir un sistema de coordenadas. Además, el parámetro `graph` debe ser el valor devuelto por `ax.plot(...)`, porque los métodos leen internamente su función de muestreo.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

Encuentra la curva de nivel de `f(x, y) = 0` y devuelve un `ImplicitFunction`. Un quadtree subdivide recursivamente la región de muestreo; `min_depth` es la profundidad mínima de recursión y `max_quads` el número máximo de bloques de subdivisión.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | requerido | p. ej. `lambda x, y: x**2 + y**2 - 4`, para hallar la curva de nivel cero |
| `min_depth` | `int` | `5` | profundidad mínima del quadtree; cuanto menor sea, más rápido y más tosco |
| `max_quads` | `int` | `1500` | número máximo de bloques de subdivisión, para evitar que una función patológica explote |
| `**kwargs` | — | — | se pasan a la curva (`color`, `stroke_width`…) |

#### Ejemplo: dibujar una circunferencia implícita con `plot_implicit_curve`

El encuadre del sistema de coordenadas coincide con el radio 2 (`x_range=[-3,3]`, `y_range=[-2,2]`), y la curva de nivel de `x²+y²-4=0` es la circunferencia de radio 2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # el rango coincide con el radio 2
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": la curva de nivel de f(x,y)=0
                                        color=TEAL, min_depth=8, max_quads=6000)   # x²+y²=4, i.e. the circle of radius 2
        lab = VGroup(
            Text("plot_implicit_curve", font_size=24, color=GREY_B),
            MathTex(r"(x^2+y^2-4=0)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(circle), run_time=2.0)   # dibuja la circunferencia implícita
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: `plot_implicit_curve` no necesita un rango de x. Dentro de la región de encuadre ejecuta una subdivisión por quadtree sobre `f(x,y)`, dividiendo por la mitad los bloques cuyo signo cambia hasta `min_depth`, y después une los puntos de frontera en una curva de nivel. Tenga en cuenta que el encuadre (`x_range` / `y_range`) debe poder encerrar toda la curva; de lo contrario solo se dibuja la parte visible.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> Nota:
>
> - `plot_implicit_curve` solo evalúa dentro de la región de encuadre del sistema de coordenadas; la parte de la curva que queda fuera del encuadre no se dibuja.
> - devuelve un `ImplicitFunction`, que **no** puede pasarse a métodos como `get_area` / `plot_derivative_graph` que necesitan una función analítica.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

Coloca una etiqueta en el `x_val` dado sobre la curva (renderizada como `MathTex` por defecto) y, opcionalmente, añade a la vez un punto sobre la curva.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requerido | el valor devuelto por `ax.plot` |
| `label` | `float \| str \| VMobject` | `"f(x)"` | contenido de la etiqueta (una cadena se renderiza mediante `MathTex`) |
| `x_val` | `float \| None` | `None` → el punto medio de la curva | la x en la que se sitúa la etiqueta |
| `direction` | `Sequence[float]` | `RIGHT` | la dirección de la etiqueta respecto al punto, p. ej. `DL` (abajo a la izquierda) |
| `buff` | `float` | `MED_SMALL_BUFF` | separación entre la etiqueta y el punto |
| `color` | `ParsableManimColor \| None` | `None` → el color de la curva | color de la etiqueta |
| `dot` | `bool` | `False` | si añadir también un punto sobre la curva |
| `dot_config` | `dict \| None` | `None` | configuración del punto (`radius`, `color`…) |

#### Ejemplo: etiquetas de curva con `get_graph_label` + `get_T_label`

Se demuestran dos tipos de anotación sobre la parábola `y=x²`:

- `get_graph_label(x_val=-2, direction=DL, dot=True)` coloca una etiqueta "x²" abajo a la izquierda y añade un punto;
- `get_T_label(x_val=2.2, label="x-value")` construye en x=4 un grupo de marcadores formado por triángulo + línea vertical + texto.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-2.8, 2.8, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # encuadre de la parábola
        curve = ax.plot(lambda x: x**2, x_range=[-2.6, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_graph_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=-2", font_size=32, color=GREY_B),
            Text(") + get_T_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=2.2", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(curve), run_time=1.5)   # dibuja la parábola

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": coloca una etiqueta en x=-2 sobre la curva
                                   direction=DL, dot=True)   # parámetro "dot": añade también un punto sobre la curva
        win.play(FadeIn(label), run_time=1.0)   # la etiqueta y el punto aparecen con fundido

        t_label = ax.get_T_label(x_val=2.2, graph=curve,   # "get_T_label": el grupo de marcadores en x=4
                                 label="x-value")   # triángulo + línea vertical + etiqueta de texto
        win.play(FadeIn(t_label), run_time=1.0)   # el grupo de marcadores T aparece con fundido
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: ambas anotaciones siguen el patrón "construir primero, reproducir después".

- `get_graph_label` genera la etiqueta con `MathTex("x^2")` y luego la coloca con `next_to` junto al punto de la curva en x=-2; `direction=DL` fija la dirección de colocación y `dot=True` clava además un punto sobre la curva.
- `get_T_label` devuelve un `VGroup` (triángulo + línea vertical trazada desde el eje x hasta la curva + texto), y un solo `FadeIn` lleva todo el grupo a pantalla.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> Nota:
>
> - el `label` de `get_graph_label` pasa por `MathTex` (LaTeX real por defecto; compilado por el backend de Typst cuando el extra `real-time-manim[typst]` está instalado y `RTM_TYPST=0` no está definido), así que escriba `x^2` en lugar de `x²`.
> - el triángulo de `get_T_label` se apoya en el eje x y el texto va junto a la línea; sus `color` son independientes y se controlan con `triangle_color` / `label_color`.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

Construye el grupo de marcadores completo "triángulo sobre el eje x + línea vertical + etiqueta de texto", que se usa habitualmente para señalar el punto de la curva correspondiente a un valor de x.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_val` | `float` | requerido | la x en la que se sitúa el marcador |
| `graph` | `ParametricFunction` | requerido | la curva hasta la que se traza la línea vertical |
| `label` | `float \| str \| Mobject \| None` | `None` → sin texto | etiqueta de texto (una cadena pasa por `MathTex`) |
| `label_color` | `ParsableManimColor \| None` | `None` | color del texto |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | tamaño del triángulo |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | color del triángulo |
| `line_func` | `type[Line]` | `Line` | tipo de línea vertical; puede cambiarse a `DashedLine` |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | color de la línea vertical |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

En `(x, f(x))` construye un grupo: segmento horizontal Δx + segmento vertical Δy + etiquetas de texto opcionales + la línea secante; úselo directamente al explicar "pendiente de la secante = Δy/Δx".

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | requerido | la x inicial de la secante |
| `graph` | `ParametricFunction` | requerido | la curva objetivo |
| `dx` | `float \| None` | `None` → 10 % de la longitud del eje x | incremento horizontal |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | color del segmento Δx |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → el mismo que `dx` | color del segmento Δy |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | etiquetas de texto junto a los segmentos |
| `include_secant_line` | `bool` | `True` | si incluir la propia línea secante |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | color de la línea secante |
| `secant_line_length` | `float` | `10` | longitud de la línea secante (unidades de escena) |

#### Ejemplo: `get_vertical_lines_to_graph` + grupo de la secante

Primero `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` traza 9 líneas discontinuas verticales grises equidistantes hasta la curva para mostrar las posiciones de muestreo; después `FadeOut` las elimina y, por último, se construye en x=2 un grupo de la secante con Δx=1.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-1, 3.2, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # encuadre de la parábola
        curve = ax.plot(lambda x: x**2, x_range=[-1, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_vertical_lines_to_graph(9) + secant(", font_size=24, color=GREY_B),
            MathTex("dx=1", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(curve), run_time=1.5)   # dibuja la parábola

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 2.4],   # "get_vertical_lines_to_graph": traza líneas discontinuas verticales equidistantes hasta la curva
                                                num_lines=9, color=GREY)   # parámetro "num_lines": número de líneas discontinuas
        win.play(Create(vlines), run_time=1.2)   # dibuja el grupo de líneas discontinuas verticales
        win.play(FadeOut(vlines), run_time=0.8)   # elimina las líneas discontinuas para dejar sitio al grupo de la secante

        group = ax.get_secant_slope_group(x=1.6, graph=curve, dx=0.6,   # "get_secant_slope_group": línea horizontal Δx + línea vertical Δy + línea secante como un solo grupo
                                          dx_label="dx", dy_label="dy",   # parámetros "dx_label"/"dy_label": etiquetas junto a las líneas
                                          secant_line_color=GREEN, secant_line_length=4)   # parámetros "secant_line_color"/"secant_line_length": estilo de la línea secante
        win.play(FadeIn(group), run_time=1.5)   # el grupo de la secante aparece con fundido
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código:

- `get_vertical_lines_to_graph` toma `num_lines=9` líneas equidistantes dentro de `x_range=[0,4]`, cada una trazada verticalmente desde el eje x hasta la curva (`**kwargs` pasa el estilo, p. ej. `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)` construye un `VGroup`: el segmento horizontal [2,3], el segmento vertical [f(2),f(3)], el texto "dx"/"dy" y la línea secante verde; `FadeIn` lleva todo el grupo a pantalla.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> Nota:
>
> - `secant_line_length` de `get_secant_slope_group` está en **unidades de escena**, no en unidades de datos; dele un valor pequeño (p. ej. 4) para que no sobresalga de la pantalla.
> - `dx_label` / `dy_label` pasan por `MathTex`.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

Traza líneas discontinuas verticales equidistantes desde el eje x hasta la curva, para marcar las posiciones de muestreo.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requerido | la curva objetivo |
| `x_range` | `Sequence[float] \| None` | `None` → el rango completo de la curva | `[x_min, x_max]`, el intervalo sobre el que se reparten los segmentos |
| `num_lines` | `int` | `20` | número de líneas |
| `**kwargs` | — | — | se pasan a cada `DashedLine` (`color`, `stroke_width`…) |

---

Véase también: [Gráficas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md) · [Derivadas, antiderivadas y tangentes](05c-Derivadas-antiderivadas-y-tangentes.md) · [Áreas y rectángulos de Riemann](06-Áreas-y-rectángulos-de-Riemann.md)
