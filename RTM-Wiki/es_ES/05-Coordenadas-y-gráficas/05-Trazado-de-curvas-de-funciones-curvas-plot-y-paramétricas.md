# Trazado de curvas de funciones (curvas plot y paramétricas)

Cómo dibujar los dos tipos de curva, `y = f(x)` y las ecuaciones paramétricas: `ax.plot` muestrea y traza sobre un sistema de coordenadas (admite `discontinuities` para declarar puntos de discontinuidad), `FunctionGraph` dibuja directamente sin sistema de coordenadas, y `plot_parametric_curve` dibuja curvas paramétricas como las figuras de Lissajous. Las áreas y los rectángulos de Riemann están en [Áreas y rectángulos de Riemann](06-Áreas-y-rectángulos-de-Riemann.md), y las etiquetas de plot están en 05b/05c.

> Nota: el código fuente **no** tiene alias de tutoriales antiguos como `ax.get_graph(...)` o `plot_area`; el único punto de entrada es `ax.plot(...)`.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

Muestrea a lo largo de `x_range` y convierte a puntos de pantalla mediante `coords_to_point`, devolviendo un `ParametricFunction`. `**kwargs` se pasa a `ParametricFunction`; los más habituales son las 5 últimas filas de la tabla siguiente.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | obligatorio | p. ej. `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = todo el eje x | `[x_min, x_max]` o `[x_min, x_max, x_step]`; `x_step` es el **paso de muestreo** (no una marca de graduación), y cuanto menor sea, más suave y más lento |
| `use_vectorized` | `bool` | `False` | ponerlo a `True` cuando la función acepta entrada de tipo array; supone una gran aceleración |
| `colorscale` | secuencia de colores / secuencia de `(color, pivot)` \| `None` | `None` | coloración degradada según el valor de y; **debe pasarse junto con `x_range`**, de lo contrario se lanza un `TypeError` |
| `colorscale_axis` | `int` | `1` | el eje que sigue el degradado: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | color de la curva (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | valores x de los puntos de discontinuidad, p. ej. `[-2, 2]`; sin ellos se unen con una línea vertical |
| `dt` | `float` | `1e-8` | tolerancia alrededor de una discontinuidad; normalmente se escribe `0.1` |
| `use_smoothing` | `bool` | `True` | si suavizar (desactivarlo es más fiel cuando hay pocos puntos o la función es muy empinada) |
| `stroke_width` | `float` | heredado | ancho de línea |

> **Devuelve**: un `ParametricFunction`; `graph.underlying_function` (la función original), `graph.t_min`/`graph.t_max` (el intervalo de muestreo, usado por `get_area` y similares).

#### Ejemplo: declarar discontinuidades con `discontinuities`/`dt`

La misma función con una asíntota vertical se dibuja dos veces: la versión roja, sin discontinuidades declaradas, queda «unida» por una línea vertical en `-2` y `2` (la forma incorrecta), mientras que la versión verde con `discontinuities=[-2, 2], dt=0.1` se rompe en las discontinuidades (la forma correcta).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # sistema de coordenadas con una cuadrícula
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # asíntotas verticales en -2 y 2; acotar primero y a ±60: cerca de los polos la coma flotante produce valores enormes del orden de 1e14 que no se pueden dibujar
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), run_time=1.3)   # dibujar la cuadrícula de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # la etiqueta resumen aparece con un fundido

        bad = ax.plot(f, color=RED)   # sin puntos de discontinuidad declarados: en -2 y 2 una línea vertical «los une»
        win.play(Create(bad), run_time=1.7)   # ver primero la forma incorrecta
        win.play(FadeOut(bad), run_time=0.9)   # quitar la forma incorrecta

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # parámetros "discontinuities"/"dt": declarar los puntos de discontinuidad y la tolerancia
                       color=GREEN, use_smoothing=False)   # parámetro "use_smoothing": desactivar el suavizado en tramos empinados es más fiel
        win.play(Create(good), run_time=2.0)   # ahora ver la forma correcta
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero dibuja la versión roja «sin puntos de discontinuidad declarados» — las muestras son positivas a un lado de la asíntota y negativas al otro, y una línea recta las une formando una línea vertical que cruza el fotograma, que es la forma incorrecta clásica. Después de que `FadeOut` la elimine, se dibuja la versión verde: `discontinuities=[-2, 2]` declara los dos puntos de discontinuidad y `dt=0.1` da la tolerancia de salto, de modo que la curva realmente se rompe en las discontinuidades; además, `use_smoothing=False` en los tramos empinados evita que el suavizado de Bézier redondee la esquina afilada.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> Nota:
>
> - **una función asintótica debe tener una cota superior en sus valores de y** (el `max(-60, min(60, ...))` del ejemplo) — cerca de un polo la coma flotante produce valores enormes del orden de `1e14`, y dibujarlos directamente siempre sale mal.
> - el valor por defecto de `dt`, `1e-8`, es demasiado pequeño; en la práctica escriba `0.1`.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

Dibuja `y = f(x)` directamente sin sistema de coordenadas (por defecto abarca todo el ancho de la pantalla), lo que encaja en escenas que no muestran ejes, como «comparar dos funciones».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | obligatorio | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | intervalo de muestreo (el tercer elemento es el paso) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | color de la curva |
| `**kwargs` | — | — | se pasan a `ParametricFunction` (`discontinuities`, `use_smoothing`…) |

#### Ejemplo: comparación de coseno y seno

No se crea ningún sistema de coordenadas; se superponen directamente dos `FunctionGraph`: `cos(3t)` en azul y `sin(3t)` en verde, visiblemente desfasados media celda de la cuadrícula.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # curva del coseno
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # curva del seno
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # etiqueta resumen del método
        win.play(Create(g1), run_time=1.6)   # dibujar la curva del coseno
        win.play(Create(g2), run_time=1.6)   # dibujar la curva del seno (desfasada media celda de la cuadrícula)
        win.play(FadeIn(lab), run_time=0.9)   # la etiqueta resumen aparece con un fundido
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `FunctionGraph` no necesita sistema de coordenadas — basta darle una función de `t` a `y` y dibuja la línea; `x_range=[-4, 4]` limita el intervalo de muestreo (sin él se usa todo el ancho de la pantalla). Las dos líneas se `Create` una tras otra en colores distintos, y la diferencia de fase de media celda salta a la vista.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> Nota: el `x_range` de `FunctionGraph` es un **intervalo de muestreo**, no coordenadas de datos (no sabe nada de un sistema de coordenadas); para graduaciones y cuadrícula use `ax.plot`.

## ParametricFunction (solo la tabla)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

La clase subyacente para curvas paramétricas: `function(t) -> (x, y, z)`. Puede dibujar por sí sola curvas paramétricas como las figuras de Lissajous, y además es lo que devuelve `Axes.plot`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | obligatorio | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` o `(t_min, t_max, step)`; si falta el paso se rellena con `0.01` |
| `scaling` | `_ScaleBase` | `LinearBase()` | escalado del parámetro (un eje logarítmico hereda automáticamente el escalado del eje) |
| `dt` | `float` | `1e-8` | tolerancia de discontinuidad |
| `discontinuities` | `Iterable[float] \| None` | `None` | puntos de discontinuidad en el parámetro t |
| `use_smoothing` | `bool` | `True` | si suavizar |
| `use_vectorized` | `bool` | `False` | si pasar todo el array t a la función (forma de salida `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | se pasan a `VMobject` (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

Dibuja una curva paramétrica dentro de un sistema de coordenadas: la función devuelve **coordenadas de datos** y `c2p` se aplica internamente; úselo para ecuaciones paramétricas como cardioides y figuras de Lissajous.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | obligatorio | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | si la función admite vectorización |
| `**kwargs` | — | — | se pasan a `ParametricFunction`; **`t_range` también se pasa por aquí** (p. ej. `t_range=[0, 2*PI]`) |

#### Ejemplo: dibujar una curva de Lissajous a partir de una ecuación paramétrica con `t_range`

En un sistema de coordenadas enmarcado como un cuadrado, `np.array([sin(3t), sin(4t), 0])` dibuja una curva de Lissajous, con `t_range=[0, TAU]` pasado a través de `**kwargs`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # encuadre cuadrado, para que la figura de Lissajous no se deforme
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": dibujar una curva a partir de una ecuación paramétrica
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # el parámetro "t_range" se pasa a través de **kwargs
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # etiqueta resumen de parámetros
        win.play(Create(ax), run_time=1.2)   # dibujar el sistema de coordenadas
        win.play(Create(curve), run_time=2.3)   # dibujar la curva de Lissajous
        win.play(FadeIn(lab), run_time=0.9)   # la etiqueta resumen aparece con un fundido
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `x_length=y_length=6` combinado con el rango `[-2,2]²` hace que las escalas x e y sean iguales, que es la clave para no deformar la figura de Lissajous. La función devuelve **coordenadas de datos** `np.array([sin(3t), sin(4t), 0])`, y `plot_parametric_curve` aplica `c2p` internamente; `t_range=[0, TAU]` va por `**kwargs` y se pasa a `ParametricFunction`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> Nota:
>
> - la función de `plot_parametric_curve` devuelve **coordenadas de datos** (un `np.array` de tres elementos), a diferencia de `ParametricFunction`, que devuelve coordenadas de escena directamente.
> - no escriba `t_range` en los parámetros de la función; pásalo a través de `**kwargs`.

---

Véase también: [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Etiquetas de plot y líneas auxiliares](05b-Etiquetas-de-gráficas-y-líneas-auxiliares.md) · [Derivadas, primitivas y tangentes](05c-Derivadas-antiderivadas-y-tangentes.md) · [Áreas y rectángulos de Riemann](06-Áreas-y-rectángulos-de-Riemann.md)
