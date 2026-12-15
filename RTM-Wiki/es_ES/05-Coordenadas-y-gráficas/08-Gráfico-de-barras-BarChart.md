# Gráfico de barras BarChart

RTM utiliza el renderizador genérico de respaldo basado en vectores (verificado mediante un renderizado real el 2026-10-11; el respaldo dibuja correctamente). Los gráficos de barras heredan de `Axes`, por lo que `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config` están todos disponibles.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

La construcción dispone las barras y añade automáticamente los números al eje y y las etiquetas `bar_names` al eje x. Internamente se fijan `x_range=[0, len(values), 1]` y `tips=False`; el eje x usa por defecto `font_size=24` y `label_constructor=Tex`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | obligatorio | el valor de cada barra, **puede ser negativo** |
| `bar_names` | `Sequence[str] \| None` | `None` | etiquetas del eje x; que sean menos que `values` no es problema, **más que `values` provocará un índice fuera de rango**; las etiquetas de las barras negativas se colocan automáticamente por encima del eje |
| `y_range` | `Sequence[float] \| None` | automático `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | rango y paso del eje y; si se pasa una tupla de 2 elementos, el paso se completa automáticamente |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | longitud del eje x |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | longitud del eje y |
| `bar_colors` | `Iterable[str]` | paleta de 5 colores (véase la firma) | color de las barras; interpola automáticamente un degradado cuando la longitud difiere de la de `values`; **debe ser una lista** (pasar un `str` se elimina a partir de la v0.17 y emite una advertencia) |
| `bar_width` | `float` | `0.6` | ancho de las barras (0~1, fracción de la celda) |
| `bar_fill_opacity` | `float` | `0.7` | opacidad del relleno |
| `bar_stroke_width` | `float` | `3` | ancho del trazo de las barras |
| `**kwargs` | — | — | se reenvían a `Axes`: `x_axis_config`, `y_axis_config`, `y_range`, etc. |

Atributos clave: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

Añade una etiqueta de valor en la parte superior de cada barra (por encima en las barras positivas y por debajo en las negativas). **Solo devuelve; no añade automáticamente** — debe llamar usted mismo a `self.add(...)`. Tampoco escribe en `chart.bar_labels` (ese atributo vale `None` en la construcción); guarde el valor de retorno en una variable.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (sigue el color de relleno de la barra) | color de la etiqueta |
| `font_size` | `float` | `24` | tamaño de fuente |
| `buff` | `float` | `0.25` | distancia respecto a la barra |
| `label_constructor` | `type[MathTex]` | `Tex` | clase de texto (pase `MathTex` para usar una fuente matemática) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**Actualiza las alturas de las barras en el sitio** (sin reconstruir el gráfico); es el método central para animaciones de «crecimiento de valores» (`Transform` / `always_redraw`). Los nuevos `values` no necesitan tener la misma longitud que los antiguos (las entradas sobrantes se ignoran); una barra cuya altura anterior era 0 se reconstruye.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | obligatorio | los nuevos valores de las barras |
| `update_colors` | `bool` | `True` | si se vuelve a aplicar el degradado de `bar_colors` |

## Ejemplo 1: construcción + `get_bar_labels`

La construcción dispone las barras y añade automáticamente los números al eje y y las etiquetas `bar_names` al eje x; `get_bar_labels` además **devuelve** etiquetas de valor en la parte superior de las barras. El ejemplo usa `values` con números negativos para que las barras negativas apunten hacia abajo automáticamente, y proporciona `y_range` solo como una tupla de 2 elementos para que el paso se complete automáticamente.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana de RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        chart = BarChart(values=[-4, 6, -2, 3],   #parámetro "values": puede ser negativo; las barras negativas apuntan hacia abajo automáticamente
                         bar_names=["one", "two", "three", "four"],   #parámetro "bar_names": etiquetas del eje x
                         y_range=[-7, 9, 2],   #parámetro "y_range": una tupla de 2 elementos completa el paso automáticamente
                         y_length=5.5, x_length=10,   #longitud en pantalla de ambos ejes
                         x_axis_config={"font_size": 24})   #se reenvía a Axes: tamaño de fuente de las marcas del eje x
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": etiquetas de valor sobre las barras (solo devuelve; añádalas usted mismo)
        win.play(FadeIn(chart), run_time=1.5)   #todo el sistema de coordenadas y las barras aparecen con desvanecimiento
        win.play(FadeIn(labels), run_time=0.9)   #las etiquetas de valor aparecen con desvanecimiento
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana de RTM
```

Qué hace este código:

- `BarChart` hereda de `Axes`; al construirse convierte `values` en una fila de `Rectangle`s (`chart.bars`), dibujando las barras negativas hacia abajo; los números de las marcas del eje y y las etiquetas `bar_names` del eje x se generan junto con el gráfico (`label_constructor` usa `Tex` por defecto).
- Después, `get_bar_labels()` genera un `VGroup` de etiquetas de valor en la parte superior de cada barra (en la inferior para las negativas): **solo devuelve y no coloca nada en pantalla automáticamente**; el ejemplo hace explícitamente `FadeIn(labels)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> Nota:
>
> - Si `bar_names` es **más largo que** `values`, **se producirá un índice fuera de rango** (que sea más corto no es problema).
> - El valor de retorno de `get_bar_labels` no se escribe en `chart.bar_labels` (ese atributo vale `None` en la construcción); guárdelo usted mismo en una variable antes de ponerlo en pantalla.

## Ejemplo 2: `change_bar_values` cambia las alturas de las barras en el sitio

`change_bar_values(values)` **cambia las alturas de las barras en el sitio** sin reconstruir el gráfico; reproducirlo mediante `.animate` produce un crecimiento / decrecimiento suave. El ejemplo pasa de `[3, 4, 2]` a `[7, 5, 3]` y luego a `[1, 2, 9]`.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana de RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        chart = BarChart(values=[3, 4, 2],   #alturas iniciales de las barras
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #colocar el pie de figura debajo del título
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #el sistema de coordenadas y el pie aparecen juntos
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": cambiar las alturas de las barras en el sitio
                 run_time=1.7)   #transición suave mediante .animate
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #cambiarlas de nuevo
        win.play(Wait(1.6))   #esperar 0,1.6 s
        win.close()   #cerrar la ventana de RTM
```

Qué hace este código: `change_bar_values` es en sí un método síncrono, por lo que llamarlo directamente solo aplica el cambio de golpe en el siguiente fotograma. El ejemplo lo envuelve como animación con `chart.animate.change_bar_values(...)`, de modo que las alturas y los colores de las barras interpolan de forma continua durante 1 segundo.

Esta es la técnica central para las animaciones de «crecimiento de valores»; combinada con `always_redraw` / `ValueTracker`, puede seguir fotograma a fotograma.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> Nota:
>
> - La longitud de los nuevos `values` **no necesita** coincidir con la de los antiguos (las entradas sobrantes se ignoran; una barra cuya altura anterior era 0 se reconstruye).
> - `update_colors=True` (el valor por defecto) vuelve a aplicar el degradado de `bar_colors`.

Véase también: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md) · [Áreas y rectángulos de Riemann](06-Áreas-y-rectángulos-de-Riemann.md)
