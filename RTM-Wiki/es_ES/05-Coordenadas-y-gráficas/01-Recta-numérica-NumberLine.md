# Recta numérica NumberLine

`NumberLine` es una línea recta con marcas, y es la implementación subyacente de cada eje de `Axes` / `NumberPlane` / `BarChart`. También puede usarla por sí sola como una línea de tiempo o para animar un punto que se desplaza a lo largo de una recta numérica. Esta página cubre los parámetros del constructor; los métodos (`n2p`, `add_numbers`, `add_labels`, …) están en [Métodos de la recta numérica](01b-Métodos-de-la-recta-numérica-conversión-etiquetas-y-marcas.md).

## Parámetros

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; una tupla de dos elementos recibe `step=1` rellenado automáticamente; `step` determina la densidad de las marcas / etiquetas numéricas |
| `length` | `float \| None` | `None` | longitud total de la recta numérica (unidades de Manim); una vez dada, anula `unit_size` y lo recalcula hacia atrás |
| `unit_size` | `float` | `1` | espaciado entre marcas enteras adyacentes; tiene efecto cuando no se da `length` |
| `include_ticks` | `bool` | `True` | si se dibujan las marcas |
| `tick_size` | `float` | `0.1` | longitud de las marcas |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | valores cuyas marcas deben alargarse, p. ej. `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | cuántas veces más larga es una marca alargada respecto de una ordinaria |
| `exclude_origin_tick` | `bool` | `False` | si se omite la marca en 0 (los ejes lineales de `Axes` lo ponen en `True` por defecto) |
| `rotation` | `float` | `0` | ángulo de rotación de toda la recta numérica (radianes) |
| `stroke_width` | `float` | `2.0` | ancho del trazo |
| `include_tip` | `bool` | `False` | si se añade una flecha al final |
| `tip_width` | `float` | `0.35` | ancho de la flecha |
| `tip_height` | `float` | `0.35` | altura de la flecha |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | clase de punta de flecha (p. ej. `StealthTip`); `None` usa la punta por defecto |
| `include_numbers` | `bool` | `False` | si se muestran etiquetas numéricas en la `label_direction` |
| `font_size` | `float` | `36` | tamaño de fuente de los números / etiquetas |
| `label_direction` | `Point3DLike` | `DOWN` | dirección de las etiquetas respecto de la recta numérica |
| `label_constructor` | `type` | `MathTex` | clase del texto de la etiqueta (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | modo de escalado de las marcas; pase `LogBase()` para una recta logarítmica (véase [Marcas y escalado](10-Marcas-y-escalado.md)) |
| `line_to_number_buff` | `float` | `0.25` | distancia entre las etiquetas y la recta numérica |
| `decimal_number_config` | `dict \| None` | automático | se reenvía a `DecimalNumber`; por defecto el número de decimales se infiere de `step` |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | no etiquetar estos valores |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | etiquetar solo estos valores (pasarlo ya dispara la adición de números, sin necesidad de `include_numbers=True`) |
| `**kwargs` | — | — | se reenvía a `Line` (`color`, `stroke_opacity`, …) |

> **Devuelve**: una instancia de `NumberLine` (`VMobject`). Atributos de uso común tras la construcción: `numbers` (el grupo de números), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> Cuando `x_range` contiene a la vez valores positivos y negativos, las marcas se cuentan desde 0, y **no necesariamente** hay una marca en `min`/`max` (depende de `step`).

#### Ejemplo: construcción básica con `x_range`/`length`/`include_tip`/`include_numbers`

Los cuatro parámetros más usados de una vez: rango de datos `[-4,4]`, longitud total `8`, con flecha y con números; el punto rojo se desplaza por el eje con `n2p`.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana de RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # parámetro "x_range": rango de datos y paso; "length": longitud total 8
                         include_numbers=True, include_tip=True)   # parámetros "include_numbers"/"include_tip": etiquetas numéricas + flecha final
        dot = Dot(line.n2p(2), color=RED)   # usa "n2p" para convertir el valor 2 en un punto de la escena (véase 01b)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # etiqueta con la descripción de los parámetros
        win.play(Create(line), run_time=1.5)   # dibuja toda la recta numérica (marcas, números, flecha)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # el punto rojo y la etiqueta aparecen con un fundido
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # mueve el punto rojo a lo largo del eje hasta el valor -3
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # luego hasta el valor 3.5 (puede detenerse entre marcas)
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana de RTM
```

Qué hace este código: primero dibuja una recta numérica que va de -4 a 4, con 8 unidades de Manim de longitud. `x_range` fija el rango de datos y el paso de las marcas, `length` fija la longitud en pantalla y, juntos, determinan la escala; `include_numbers=True` cuelga automáticamente los números debajo del eje e `include_tip=True` añade una flecha en el extremo derecho.

Después, el punto rojo se coloca en el valor 2 mediante `n2p(2)` y se desplaza a -3 y a 3.5 por turnos — `n2p` es el conversor de "valor → punto de la escena".

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> Nota:
>
> - Una vez que da `length`, deje de preocuparse por `unit_size`; se recalcula hacia atrás y se anula.
> - La flecha se dibuja más allá de `x_max`, así que no coloque el punto rojo / la etiqueta justo en `x_max` o se superpondrá a la flecha.
> - Los números de la recta numérica usan `MathTex` por defecto: **con el extra `real-time-manim[typst]` instalado (y sin `RTM_TYPST=0`) se compilan con el backend de Typst; en caso contrario son LaTeX real**; para un aspecto de texto plano pase `label_constructor=Text`.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

Una recta numérica especializada para el intervalo `[0, 1]`; es una subclase de `NumberLine` y tiene todos sus métodos. El paso por defecto es 0.1 con un decimal, y las marcas en 0 y 1 están alargadas — la pieza básica para intervalos de probabilidad y diagramas bayesianos.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | longitud de la unidad (mayor que en una recta numérica ordinaria, llenando el fotograma) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | posiciones de las marcas alargadas |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | formato de los números |
| `**kwargs` | — | — | se reenvía a `NumberLine` (`x_range`, etc. también se reenvía y se anula) |

> **Devuelve**: una instancia de `UnitInterval`.

#### Ejemplo: el aspecto por defecto de `UnitInterval`

Los valores por defecto funcionan directamente: 0~1 ocupando 10 unidades, un paso de marca de 0.1, etiquetas con un decimal y marcas alargadas en ambos extremos.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana de RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        line = UnitInterval(unit_size=10)   # parámetro "unit_size": 0~1 ocupa 10 unidades de Manim
        line.add_numbers()   # un paso de 0.1 da automáticamente etiquetas con un decimal, y las marcas 0/1 están alargadas
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # etiqueta con la descripción de los parámetros
        win.play(Create(line), run_time=1.5)   # dibuja la recta numérica para [0,1]
        win.play(FadeIn(lab), run_time=0.9)   # la etiqueta aparece con un fundido
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana de RTM
```

Qué hace este código: `UnitInterval(unit_size=10)` dibuja una recta numérica dedicada a [0,1], y `add_numbers()` cuelga un número con un decimal bajo cada marca de 0.1, con las marcas en 0 y 1 alargadas al doble de su longitud por defecto. En comparación con escribir `NumberLine(x_range=[0,1,0.1], ...)` a mano, tiene el par "marcas extremas alargadas + etiquetas decimales" configurado por defecto.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> Nota:
>
> - El `x_range` de `UnitInterval` todavía puede anularse mediante `**kwargs`, pero una vez anulado ya no es un "intervalo unitario" y bien podría usar `NumberLine` directamente.
> - Los números del eje usan `MathTex` (**con el extra `real-time-manim[typst]` instalado y sin `RTM_TYPST=0` se compilan con el backend de Typst; en caso contrario son LaTeX real**); una ligera diferencia respecto a las formas de las letras en LaTeX de CE es normal.

---

Véase también: [Métodos de la recta numérica](01b-Métodos-de-la-recta-numérica-conversión-etiquetas-y-marcas.md) · [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Marcas y escalado](10-Marcas-y-escalado.md)
