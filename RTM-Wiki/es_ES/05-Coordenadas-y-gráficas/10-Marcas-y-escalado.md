# Marcas y escalado

RTM utiliza el renderizador genérico de respaldo de vectores (verificado mediante un renderizado real el 2026-10-11; el respaldo dibuja correctamente). El parámetro `scaling=` acepta una subclase de `_ScaleBase` y determina la asignación no lineal de las marcas de la recta numérica.

## LogBase

`LogBase(base=10, custom_labels=True)`

Un objeto de escala logarítmica; pásalo a `NumberLine(scaling=...)` o a `Axes(y_axis_config={"scaling": LogBase(...)})` para convertir el paso lineal en marcas por décadas `base**k` y generar etiquetas LaTeX de la forma `10^2`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `base` | `float` | `10` | base del logaritmo |
| `custom_labels` | `bool` | `True` | si se usan etiquetas personalizadas de la forma `10^k` (`False` muestra números ordinarios) |

Tres métodos principales (todos los llama automáticamente el sistema y también se pueden invocar manualmente):

| Método | Firma | Descripción |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: convierte un "exponente" en un valor real |
| `inverse_function` | `(value) -> float` | valor real → exponente; **`value <= 0` lanza `ValueError`** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | genera etiquetas `10^k` |

## LinearBase

`LinearBase(scale_factor=1.0)`

La escala lineal por defecto (`function = scale_factor * value`); es el `scaling` por defecto de todos los ejes. Solo es necesario pasarla explícitamente cuando se quieren multiplicar todas las marcas por un factor.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | pendiente; mismos métodos que `LogBase` (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (punto de extensión para escalas personalizadas)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # debe sobrescribirse
    def inverse_function(self, value) -> float    # debe sobrescribirse
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # opcionalmente se puede sobrescribir
```

A pesar del guion bajo inicial, es un **punto de extensión público**: cualquier parámetro `scaling=` acepta sus subclases (el manual no incluye `SqrtBase`; para escalas de raíz cuadrada / cuadráticas, crea tu propia subclase).

- `function`: valor → la "posición lógica" en el eje (`NumberLine` ejecuta internamente todo el `x_range` a través de ella).
- `inverse_function`: la inversa de `function`; `n2p`/`p2c` la usan para recuperar el valor real.
- `get_custom_labels(val_range)`: devuelve etiquetas en correspondencia uno a uno con `val_range`; solo se usa junto con `custom_labels=True`.

## Ejemplo 1: Cambiar el eje y de `Axes` a `LogBase`

Esta es la versión realmente renderizada del `Example` de la página: `Axes` cambia **solo el eje y** a una escala logarítmica y hace `plot` de una `y=x²`. La misma curva se dispara rápidamente en un eje y lineal, mientras que en un eje y logarítmico queda comprimida en una curva de ascenso suave.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   # rango de datos de ambos ejes
                  axis_config={"include_numbers": True},   # ambos ejes llevan números de marca
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   # parámetro "scaling": cambia el eje y a escala logarítmica
        graph = ax.plot(lambda x: x**2,   # dibuja y=x^2: en un eje y logarítmico queda "comprimida" en una curva ascendente
                        x_range=[0.001, 10, 0.01],   # x_min debe ser > 0 (inverse_function de LogBase lanza ValueError para ≤0)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   # coloca el pie de figura debajo del título
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   # los ejes y el pie de figura aparecen juntos
        win.play(Create(graph), run_time=1.5)   # dibuja la curva
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código:

- `scaling=` es un parámetro del objeto eje (se puede pasar mediante `axis_config` / `x_axis_config` / `y_axis_config`); `LogBase(custom_labels=True)` convierte el paso lineal en marcas por décadas `base**k` y genera etiquetas de la forma `10^2`.
- Cada x de `plot` pasa primero por `function` para obtener su posición en el eje.
- Note que `LogBase.inverse_function(value<=0)` lanza `ValueError: log(0) is undefined`, por lo que **el límite inferior de `plot` / `x_range` debe ser > 0**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **No use `LogBase` directamente en `NumberLine`**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` falla (`x_range` incluye 0, lo que equivale a tomar el logaritmo de 0).
> - Incluso con `x_range=[1, 6, 1]`, manim coloca las marcas fuera de la línea (medido con `length=9`, las marcas caen en x≈-6.3…-4.9 y `include_numbers` genera 0 etiquetas).
> - Para demostrar una escala logarítmica, use `Axes(y_axis_config={"scaling": LogBase(...)})`; ese es el camino que funciona.

## Ejemplo 2: `LinearBase` multiplicando todas las marcas por un factor

`LinearBase(scale_factor)` es simplemente `function(v) = scale_factor * v`; sin argumento vale `1.0`, es decir, la escala por defecto de todos los ejes. El ejemplo apila dos `NumberLine`, pasa `1.5` a la segunda, y el espaciado de las marcas cambia en conjunto.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        base = NumberLine(x_range=[0, 6, 1], length=9,   # escala por defecto: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   # parámetro "scale_factor": multiplica todas las marcas por 1.5
                          scaling=LinearBase(scale_factor=1.5)).shift(DOWN * 0.9)
        wide.add_numbers(num_decimal_places=1)   #tick values are 1.5 / 3 / 4.5...; labels need one decimal
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=1.5)   # las dos rectas numéricas aparecen juntas
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: la posición de las marcas de una `NumberLine` = `scaling.function(value)` asignada sobre el eje, así que `scale_factor=1.5` empuja cada marca hacia afuera 1.5× (el punto 0 se queda en su sitio) mientras los valores de las etiquetas no cambian — visualmente, "las marcas se estiran".

`inverse_function` es su inversa; `n2p` / `p2c` la usan para recuperar el valor real.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> Las dos rectas numéricas usan **el mismo `x_range` con solo `scaling` cambiado**: cuando `scale_factor ≠ 1` las marcas dejan de llenar toda la línea (manim no vuelve a normalizar automáticamente); este es el comportamiento del upstream, idéntico en ambos motores.
>
> Para personalizar la escala (por ejemplo, un eje de raíz cuadrada / cuadrático), cree una subclase de `_ScaleBase` y sobrescriba `function` / `inverse_function` (opcionalmente `get_custom_labels`).

Véase también: [Recta numérica NumberLine](01-Recta-numérica-NumberLine.md) · [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Grillas y el plano complejo](04-Cuadrículas-y-el-plano-complejo-NumberPlane-ComplexPlane.md)
