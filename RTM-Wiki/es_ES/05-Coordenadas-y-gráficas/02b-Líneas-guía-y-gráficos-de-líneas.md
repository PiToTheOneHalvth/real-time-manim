# Líneas guía y gráficos de líneas

Métodos de `Axes` para la anotación de «leer una gráfica» y para los «gráficos de líneas de datos discretos»: añadir líneas guía horizontales y verticales a una curva/punto (`get_vertical_line`, etc.) y dibujar un gráfico de líneas a partir de puntos de datos discretos (`plot_line_graph`).

## Métodos

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

Dibuja una línea guía desde el eje x / eje y hasta un punto de la escena (por defecto una `DashedLine`); es la anotación más habitual cuando se «lee una gráfica»; `get_lines_to_point` proporciona a la vez la línea horizontal y la vertical.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | obligatorio | el punto objetivo (normalmente de `ax.c2p(...)`) |
| `**kwargs` | — | — | se pasan a `get_line_from_axis_to_point`: `line_func` (p. ej. `Line`), `line_config` (p. ej. `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **Devuelve**: `Line` / `VGroup` (páselo a `play` o añádalo a la escena con `add`).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

La versión general que hay detrás de los dos métodos anteriores: dibuja una línea desde el eje número `index` hasta `point`, con una clase de línea personalizable.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `index` | `int` | obligatorio | `0`=eje x, `1`=eje y |
| `point` | `Point3DLike` | obligatorio | punto objetivo |
| `line_func` | `type[Line]` | `DashedLine` | clase de línea, p. ej. `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | parámetros pasados a `line_func` |
| `color` | `ParsableManimColor \| None` | el color por defecto del mobject | color de la línea |
| `stroke_width` | `float` | `2` | ancho del trazo |

> **Devuelve**: `Line`.

#### Ejemplo: una línea vertical discontinua / ambas líneas / la versión general con una clase de línea elegida

Tres tipos de línea guía dibujados uno tras otro sobre el mismo sistema de coordenadas: una línea vertical discontinua azul desde el eje x hasta un punto, un par de líneas horizontal y vertical en gris, y una línea **sólida** verde desde el eje y hasta un punto (la versión general con `line_func=Line`).

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # un sistema de coordenadas con números de marca
        p = ax.c2p(2, 1.5)   # punto objetivo: coordenadas de datos (2, 1.5)
        dot = Dot(p, color=RED)   # el punto (dot) objetivo
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": una línea vertical discontinua desde el eje x hasta el punto
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": una línea guía horizontal y otra vertical
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": la versión general, con una clase de línea elegida
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # trazar una línea sólida desde el eje y (index=1) hasta el punto
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta con la descripción del método
        win.play(Create(ax), run_time=1.5)   # dibujar el sistema de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # la etiqueta de descripción aparece con un fundido
        win.play(FadeIn(dot), run_time=0.8)   # el punto objetivo aparece con un fundido
        win.play(Create(vline), run_time=1.2)   # la línea vertical discontinua azul crece desde el eje x hasta el punto
        win.play(Create(both), run_time=1.2)   # las líneas guía horizontal y vertical grises
        win.play(Create(solid), run_time=1.2)   # la línea sólida verde conecta el eje y con el punto
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: se fija un punto rojo en la coordenada de datos (2, 1.5) y `get_vertical_line` traza una línea discontinua hacia arriba desde el **eje x**; `get_lines_to_point` proporciona de una sola vez una línea horizontal y otra vertical en (-3, -1); por último, la versión general `get_line_from_axis_to_point(1, ...)` traza una línea **sólida** (`line_func=Line`) desde el **eje y** (`index=1`) hasta (3, -2). Los resultados de los tres métodos son objetos normales de la familia `Line` que `Create` puede dibujar directamente.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> Nota:
>
> - El anclaje de una línea guía es un **punto de la escena**, no una coordenada de datos: llame primero a `ax.c2p(...)` y luego páselo.
> - `get_vertical_line` siempre parte del eje x; para partir del eje y, utilice la versión general con `index=1`.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

Dibuja un gráfico de líneas a partir de **puntos de datos discretos** (no de un muestreo de funciones): cada punto se convierte con `c2p` y luego se unen mediante segmentos rectos, y por defecto se coloca un `Dot` en cada vértice. Devuelve un `VDict`; la polilínea es `line_graph["line_graph"]` y los puntos son `line_graph["vertex_dots"]`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | obligatorio | datos de x |
| `y_values` | `Iterable[float]` | obligatorio | datos de y (deben tener la misma longitud que x) |
| `z_values` | `Iterable[float] \| None` | `None` (todo 0) | datos 3D |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | color de la polilínea |
| `add_vertex_dots` | `bool` | `True` | si se dibujan los puntos de los vértices |
| `vertex_dot_radius` | `float` | `0.08` | radio de los puntos |
| `vertex_dot_style` | `dict \| None` | `None` | estilo pasado a `Dot` |
| `**kwargs` | — | — | se pasan al `VGroup` de la polilínea (p. ej. `stroke_width=4`) |

> **Devuelve**: un `VDict` (clave `"line_graph"` para la polilínea, `"vertex_dots"` para los puntos).

#### Ejemplo: un gráfico de líneas discreto con `plot_line_graph`

Cuatro puntos de datos discretos unidos en una polilínea dorada (ancho del trazo 4); después aparecen con un fundido los puntos de los vértices: el «codo» entre los dos segmentos es el propio punto de datos.

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # un sistema de coordenadas del primer cuadrante
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": une puntos de datos discretos (no es un muestreo de funciones)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # parámetros "line_color"/"stroke_width": color de la polilínea y ancho del trazo
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta con la descripción de los parámetros
        win.play(Create(ax), run_time=1.3)   # dibujar el sistema de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # la etiqueta de descripción aparece con un fundido
        win.play(Create(lg["line_graph"]), run_time=1.7)   # la polilínea en sí (la clave "line_graph" del VDict devuelto)
        win.play(FadeIn(lg["vertex_dots"]), run_time=1.0)   # los puntos de los vértices (la clave "vertex_dots")
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `plot_line_graph` toma los cuatro puntos de datos `(0,1) (1.5,3) (2.8,4) (4,2.5)`, convierte cada uno con `c2p` y los une con segmentos rectos; dibuja una **polilínea discreta** y no interpola entre puntos, de modo que los «codos» son los propios puntos de datos. El valor devuelto es un `VDict`: tome la polilínea de `lg["line_graph"]` y los puntos de los vértices de `lg["vertex_dots"]`, y ambos pueden animarse por separado (el ejemplo dibuja primero la línea y después ilumina los puntos).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> Nota: `x_values`/`y_values` deben tener la misma longitud (internamente `zip(strict=True)`; una discrepancia lanza `ValueError`); para una curva suave utilice [`ax.plot`](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md) en su lugar.

---

Véase también: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md) · [Etiquetas de gráficas y líneas auxiliares](05b-Etiquetas-de-gráficas-y-líneas-auxiliares.md)
