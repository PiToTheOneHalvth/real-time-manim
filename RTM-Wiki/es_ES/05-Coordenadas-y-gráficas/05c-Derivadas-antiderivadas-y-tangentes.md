# Derivadas, antiderivadas y tangentes

Esta sección cubre la conversión de coordenadas sobre una curva y el trío de cálculo:

- `input_to_graph_point` / `input_to_graph_coords` convierten un valor x en un punto de pantalla / coordenadas de datos sobre la curva;
- `plot_derivative_graph` deriva numéricamente y dibuja `f'`;
- `plot_antiderivative_graph` integra numéricamente y dibuja `F`;
- `slope_of_tangent` / `angle_of_tangent` proporcionan la pendiente y el ángulo de la tangente en cualquier punto.

Las curvas implícitas y los grupos de secantes están en [Etiquetas de gráficas y líneas auxiliares](05b-Etiquetas-de-gráficas-y-líneas-auxiliares.md).

> Nota: todos estos son métodos **numéricos** — la derivada utiliza diferencias finitas y la antiderivada la regla del trapecio; no hay diferenciación simbólica. El parámetro `graph` debe ser el valor de retorno de `ax.plot`, porque los métodos leen internamente su función de muestreo.

## Axes.input_to_graph_point (alias i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

Devuelve el **punto de pantalla** (coordenadas de escena) en x sobre la curva; se usa comúnmente para colocar un `Dot` o calcular distancias.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | requerido | el valor x de entrada |
| `graph` | `ParametricFunction \| VMobject` | requerido | el valor de retorno de `ax.plot` |

#### Ejemplo: tomar puntos sobre una curva con `i2gp` / `i2gc`

Dibuje `y=x²` en un `NumberPlane` con una cuadrícula:

- `input_to_graph_point(x=1.6)` obtiene el punto de pantalla y coloca un punto amarillo y una etiqueta;
- `input_to_graph_coords(x=2.0)` obtiene las coordenadas de datos, las lee de vuelta y muestra `(2.0, 4.0)`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # sistema de coordenadas con una cuadrícula
                         background_line_style={"stroke_opacity": 0.4})   # atenuar las líneas de la cuadrícula para que no acaparen la atención
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # la parábola y=x²
        lab = MathTex(r"\mathrm{i2gp}(x)\to\text{screen point}\;\; \mathrm{i2gc}(x)\to\text{data coords}",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de los métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and label arrive together
        win.play(Create(curve), run_time=1.5)   #draw the parabola
        x0 = 1.6   #x=1.6: at PI y≈9.87 is outside y_range, the dot would float off-frame
        pos = ax.input_to_graph_point(x=x0, graph=curve)   #"input_to_graph_point" (alias i2gp): the screen point at x

        dot = Dot(pos, color=YELLOW)   # una vez obtenido el punto de pantalla, colocar un Dot directamente
        tag = MathTex(r"\mathrm{i2gp}(%.1f)" % x0, font_size=32, color=YELLOW).next_to(dot, UR, buff=0.2)
        slope = 2 * x0   #derivative of f(x)=x², used to draw this tangent
        tan = Line(ax.c2p(x0 - 0.7, x0**2 - 0.7 * slope),
                   ax.c2p(x0 + 0.7, x0**2 + 0.7 * slope),
                   color=TEAL)   #tangent line at that point
        win.play(FadeIn(dot), FadeIn(tag), Create(tan), run_time=0.9)   #dot, label and tangent fade in

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (alias i2gc): las coordenadas de datos en x
        tag2 = MathTex(r"\mathrm{i2gc}(2.0)=(%.1f,\, %.1f)" % tuple(coords),   # mostrar las coordenadas de datos leídas de vuelta
                       font_size=32, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.9)   # las coordenadas de datos leídas aparecen con fundido
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código:

- `i2gp(1.6)` "fija un punto" directamente sobre la curva — internamente toma el valor muestreado de la curva en `PI` y lo pasa por `c2p` para obtener las coordenadas de pantalla; el valor de retorno se puede pasar a `Dot` / `next_to`.
- `i2gc(2.0)` hace el camino inverso, convirtiendo el punto de pantalla de vuelta en **coordenadas de datos** `(2, 4)`; el ejemplo las formatea con `%.1f` y las muestra junto al punto, verificando que `2²=4`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> Nota: `i2gp` devuelve coordenadas de escena (puede usar `Dot(pos)` directamente) y `i2gc` devuelve coordenadas de datos (una tupla `(x, y)`); no confunda ambas.

## Axes.input_to_graph_coords (alias i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

Devuelve las **coordenadas de datos** `(x, y)` en x sobre la curva (no un punto de pantalla), para leer de vuelta los valores reales sobre la curva.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | requerido | el valor x de entrada |
| `graph` | `ParametricFunction` | requerido | el valor de retorno de `ax.plot` |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

Deriva la curva numéricamente y devuelve la curva derivada (en el mismo encuadre que la curva original).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requerido | la curva que se deriva |
| `color` | `ParsableManimColor` | `GREEN` | color de la curva derivada |
| `**kwargs` | — | — | se pasa a `ParametricFunction` |

#### Ejemplo: curvas derivada y antiderivada

Se dibujan tres líneas en el mismo sistema de coordenadas:

- la función original `x²` (púrpura);
- la derivada numérica `2x` (verde, una recta que pasa por el origen);
- la antiderivada numérica `x³/3` (naranja, la regla del trapecio integrando de 0 a x, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # encuadre que encierra las tres curvas
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # la curva original y=x²
        lab = MathTex(r"f=x^2\ \ \ f'=2x\ \ \ F=x^3\text{/}3\ \ \ y_{\mathrm{intercept}}=0",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # etiqueta resumen de los métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(c1), run_time=1.3)   # dibujar la curva original

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": derivación numérica, dibuja 2x
        win.play(Create(c2), run_time=1.3)   # dibujar la derivada (una recta que pasa por el origen)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": la regla del trapecio integrando de 0 a x
                                           color=ORANGE)   # parámetro "y_intercept": la constante de integración (la intersección con el eje y)
        win.play(Create(c3), run_time=1.6)   # dibujar la antiderivada x³/3
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código:

- `plot_derivative_graph(c1)` realiza una diferencia central `(f(x+h)-f(x-h))/2h` sobre los puntos de muestreo de `c1`; la derivada de `x²` es exactamente la recta que pasa por el origen, `2x`.
- `plot_antiderivative_graph(c1, y_intercept=0)` integra de 0 a cada x con la regla del trapecio. `y_intercept` es la constante de integración: cámbielo a `0.5` y toda la línea naranja se desplaza hacia arriba 0.5 en paralelo.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> Nota:
>
> - tanto la derivada como la antiderivada son resultados **numéricos**, por lo que hay errores donde la curva es pronunciada o discontinua.
> - la integración de `plot_antiderivative_graph` siempre comienza en la x mínima; `y_intercept` solo la desplaza verticalmente.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

Integra la curva numéricamente con la regla del trapecio y devuelve la curva antiderivada.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requerido | la curva que se integra |
| `y_intercept` | `float` | `0` | la constante de integración (la intersección con el eje y) |
| `samples` | `int` | `50` | número de muestras de integración; cuanto mayor, más preciso y más lento |
| `use_vectorized` | `bool` | `False` | establézcalo en `True` para acelerar cuando la función acepta entrada de tipo array |
| `**kwargs` | — | — | se pasa a `ParametricFunction` |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

Devuelve la pendiente de la tangente en x sobre la curva (una diferencia numérica), que se puede pasar directamente a `Line` para dibujar la tangente.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | requerido | la x del punto de tangencia |
| `graph` | `ParametricFunction` | requerido | la curva objetivo |
| `**kwargs` | — | — | se pasa a la diferencia subyacente (p. ej., `dx`) |

#### Ejemplo: una tangente dinámica con `slope_of_tangent` + `angle_of_tangent`

Se dibujan tres tangentes en x=-2/0/2 sobre la parábola suave `f=0.25x²+1`:

- `slope_of_tangent` proporciona la pendiente, los dos puntos extremos se extrapolan con una media longitud de 1.6 y se unen en un segmento de tangente verde;
- la lectura de `angle_of_tangent` (en radianes) se muestra al lado del punto de tangencia junto con la pendiente.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # encuadre de parábola suave
        f = lambda x: 0.25 * x**2 + 1   # una parábola más suave, para que las tangentes no sean demasiado empinadas
        curve = ax.plot(f, color=PURPLE_B)   # la curva original
        lab = VGroup(
            Text("slope_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x) +", font_size=32, color=GREY_B),
            Text("angle_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.08).to_edge(DOWN)   # etiqueta resumen de los métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # el sistema de coordenadas y la etiqueta entran juntos
        win.play(Create(curve), run_time=1.5)   # dibujar la curva

        readouts = VGroup()
        for i, x0 in enumerate((-2, 0, 2)):   # draw a tangent at three positions
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": la pendiente de la tangente, numéricamente
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": el ángulo entre la tangente y el eje x (radianes)
            p = ax.c2p(x0, f(x0))   # el punto de tangencia
            half = 1.6   # la mitad de la longitud de la tangente (unidades de datos)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # extrapolar los dos puntos extremos a partir de la pendiente
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # el segmento de tangente
            tag = MathTex(r"x=%+d,\ \mathrm{slope}=%.1f,\ \mathrm{ang}=%.2f\ \mathrm{rad}" % (x0, s, ang),   # show the slope and the angle together
                          font_size=26, color=GREY_B)
            readouts.add(tag)
            readouts.arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(UR, buff=0.35).shift(DOWN * 0.9)   #readouts in the free right column, clear of the curve
            win.play(Create(tline), FadeIn(tag), run_time=1.0)   # la tangente y la lectura entran
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el segmento de tangente se **construye a mano**. Después de que `slope_of_tangent` proporcione la pendiente `s`, el código extrapola hacia la izquierda y la derecha desde el punto de tangencia en `half=1.6` en coordenadas de datos (`y = f(x0) + s·Δx`), luego convierte a puntos de pantalla con `c2p` y los une en una `Line`; `angle_of_tangent` devuelve radianes (`atan(s)`) y se incorpora al texto de lectura junto con la pendiente.

En x=0 la pendiente es 0 y la tangente es horizontal; en x=±2 ambas son simétricas y opuestas.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> Nota:
>
> - `slope_of_tangent` devuelve la **pendiente en datos** (dy/dx); no hay problema en usarla directamente para extrapolar coordenadas de datos, pero no la use como pendiente de pantalla (se distorsiona cuando las escalas x/y difieren).
> - `angle_of_tangent` está en radianes.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

Devuelve el ángulo (en radianes) entre la tangente a la curva en x y el eje x, `atan(slope_of_tangent(x))`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | requerido | la x del punto de tangencia |
| `graph` | `ParametricFunction` | requerido | la curva objetivo |
| `dx` | `float` | `1e-8` | paso de la diferencia |

---

Véase también: [Gráficas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md) · [Etiquetas de gráficas y líneas auxiliares](05b-Etiquetas-de-gráficas-y-líneas-auxiliares.md) · [Áreas y rectángulos de Riemann](06-Áreas-y-rectángulos-de-Riemann.md)
