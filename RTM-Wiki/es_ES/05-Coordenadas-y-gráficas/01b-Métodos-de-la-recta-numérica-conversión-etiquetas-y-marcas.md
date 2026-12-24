# Métodos de la recta numérica (conversión, etiquetas y marcas)

Aquí se reúnen todos los métodos de uso habitual de `NumberLine` además de los parámetros de su constructor:

- Conversión bidireccional valor ⇄ punto de escena: `n2p` / `p2n`
- Números colgantes y etiquetas arbitrarias a posteriori: `add_numbers` / `add_labels`
- Añadir marcas y recolorearlas todas a la vez: `add_ticks` / `get_tick_marks`
- Rotar alrededor de un valor: `rotate_about_number`

## Métodos

### n2p / p2n (valor ⇄ punto de escena)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # alias n2p
def point_to_number(point: Point3DLike) -> float:                # alias p2n
```

La conversión bidireccional «valor ↔ coordenada de escena» sobre una recta numérica, y la única forma correcta de colocar cualquier elemento (`Dot`, `Text`, `next_to`); una recta numérica escalada (`LogBase`) pasa primero por `scaling.inverse_function`. También se admite la forma `number_line @ value`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | obligatorio | el valor sobre la recta numérica; puede pasar un array para convertir varios a la vez |
| `point` | `Point3DLike` | obligatorio | punto de coordenadas de escena `[x, y, z]`; también puede pasar un array de puntos |

> **Devuelve**: `n2p` → un punto de escena `np.ndarray`; `p2n` → `float` (una entrada de array devuelve un `np.ndarray`).

#### Ejemplo: conversión bidireccional con `n2p`/`p2n`/`@`

El punto rojo aparece primero a través de `n2p(1.5)` (una etiqueta roja `n2p(1.5)` situada encima apunta al punto con una flecha, mientras que la lectura inferior muestra `p2n(red point) = 1.50`); luego se desplaza a `n2p(-1.5)`, la etiqueta cambia a `n2p(-1.5)` y la lectura inferior se actualiza a `p2n(red point) = -1.50` con un texto que indica «punto -> valor (inverso de n2p)». El punto amarillo muestra `line @ 3 == n2p(3)`, de nuevo con una etiqueta con una flecha y un texto en la parte inferior. La lectura fija de la parte inferior y los pies de foto de los pasos hacen que cada correspondencia «valor ⇄ punto» sea directamente legible.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10).shift(UP * 0.5)   # half-unit-step number line with room below for captions
        line.add_numbers(x_values=[-2, 0, 2])   # etiquetar solo -2/0/2
        legend = Text("n2p: value -> point      p2n: point -> value", font_size=24,
                      color=GREY_B).next_to(title, DOWN, buff=0.3)   # both directions explained
        win.play(Create(line), FadeIn(legend), run_time=1.5)   # draw the number line and the two-way legend
        step = Text("n2p(1.5): value 1.5 -> red dot on the line", font_size=24,
                    color=YELLOW).to_edge(DOWN, buff=1.45)
        readout = Text("p2n(red point) = %.2f" % line.p2n(line.n2p(1.5)),
                       font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        red = Dot(line.n2p(1.5), color=RED, radius=0.1)   # "n2p": value 1.5 -> scene point
        tag1 = Text("n2p(1.5)", font_size=24, color=RED).next_to(red, UP, buff=1.05)
        arrow1 = Arrow(tag1.get_bottom(), red.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)   # arrow points at the red dot
        callout1 = VGroup(tag1, arrow1)
        win.play(FadeIn(red), FadeIn(callout1), FadeIn(step), FadeIn(readout), run_time=0.9)
        win.play(Wait(1.4))   # hold 1.4s to read the n2p result and the p2n read-back
        dest = Dot(line.n2p(-1.5))
        tag2 = Text("n2p(-1.5)", font_size=24, color=RED).next_to(dest, UP, buff=1.05)
        arrow2 = Arrow(tag2.get_bottom(), dest.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)
        callout2 = VGroup(tag2, arrow2)
        step_move = Text("n2p(-1.5): value -1.5 -> red dot moves", font_size=24,
                         color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_move)
        win.play(FadeOut(callout1), FadeOut(readout),
                 red.animate.move_to(line.n2p(-1.5)), run_time=1.7)   # move the red dot to -1.5
        readout2 = Text("p2n(red point) = %.2f" % line.p2n(red.get_center()),
                        font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        step_inv = Text("p2n(red point) = %.2f: point -> value (inverse of n2p)"
                        % line.p2n(red.get_center()), font_size=24,
                        color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_inv)
        win.play(FadeIn(callout2), FadeIn(readout2), run_time=0.8)   # new callout and read-out
        win.play(Wait(1.4))   # hold 1.4s to see the read-back result -1.50
        yel = Dot(line @ 3, color=YELLOW, radius=0.1)   # the "@" form: equivalent to n2p(3)
        tag3 = Text("line @ 3 == n2p(3)", font_size=24, color=YELLOW)
        tag3.next_to(yel, UP, buff=1.0)
        arrow3 = Arrow(tag3.get_bottom(), yel.get_top() + UP * 0.06, buff=0.05,
                       color=YELLOW, stroke_width=4, tip_length=0.18)
        step_at = Text("line @ 3 == n2p(3): value 3 -> yellow dot", font_size=24,
                       color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_at)
        win.play(FadeIn(yel), FadeIn(tag3), FadeIn(arrow3), run_time=0.9)


        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el punto rojo aparece en `n2p(1.5)` (el punto de escena para el valor 1.5), y la lectura verde de la parte inferior muestra inmediatamente `1.50` a través de `p2n(red.get_center())`; después de que el punto rojo se mueva a `n2p(-1.5)`, la lectura pasa a ser `-1.50`, observando que `p2n` convierte un punto de escena en un valor; los dos métodos son inversos el uno del otro. El punto amarillo usa `line @ 3` para situarse en el valor 3, con la etiqueta de flecha y el texto explicativo que indican que equivale a `n2p(3)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> Nota: `number_line @ value` solo acepta un valor escalar; a la inversa, `point @ number_line` solo puede tomar un `list`/`tuple` simple — un `np.ndarray` es capturado por numpy e interpretado como multiplicación de matrices, lo que genera un error; para mayor seguridad use `p2c`/`p2n`.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` cuelga etiquetas `DecimalNumber` en los valores indicados; con `x_values=None` usa todos los valores de marca de `get_tick_range()`, y una vez creadas son accesibles mediante `self.numbers`. `add_labels` coloca etiquetas arbitrarias en posiciones dadas usando un dict `{valor: etiqueta}` (`Axes.add_coordinates(dict)` lo llama internamente), y el grupo de etiquetas se guarda en `self.labels`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | valores que etiquetar; todas las marcas por defecto |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | valores que excluir |
| `dict_values` | `dict[float, str \| float \| VMobject]` | obligatorio | p. ej. `{1: "Monday"}`; un `str` se entrega a `label_constructor` |
| `direction` | `Point3DLike \| None` | `label_direction` | dirección de colocación de las etiquetas respecto a la recta numérica |
| `buff` | `float \| None` | `line_to_number_buff` | distancia a la recta numérica |
| `font_size` | `float \| None` | `font_size` | tamaño de fuente (la etiqueta debe tener un atributo `font_size`, de lo contrario se lanza un `AttributeError`) |
| `label_constructor` | `type \| None` | el `label_constructor` de la recta numérica | clase usada para renderizar etiquetas `str` |
| `**kwargs` | — | — | `add_numbers` los reenvía a `get_number_mobject` (p. ej. `num_decimal_places`) |

> **Devuelve**: `Self` (encadenable).

#### Ejemplo: `add_numbers` con valores explícitos + `add_labels` arbitrario

Sobre la misma recta numérica con paso de media unidad: `add_numbers([-2,0,2], num_decimal_places=1)` etiqueta solo tres valores con un decimal, y `add_labels({0:"start", 3:"end"}, direction=UP)` coloca dos etiquetas de texto por encima del eje.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # recta numérica con paso de media unidad
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": etiquetar solo los valores dados, conservando un decimal
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": sustituir valores por etiquetas de texto arbitrarias
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # etiqueta de descripción del método
        win.play(Create(line), run_time=1.5)   # dibujar la recta numérica
        win.play(FadeIn(lab), run_time=0.9)   # la etiqueta aparece con desvanecimiento
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la recta numérica tiene marcas cada 0.5, pero `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` solo cuelga números en -2.0, 0.0 y 2.0. Las posiciones de los números no tienen por qué corresponder una a una con las marcas; `num_decimal_places` se reenvía al generador de números a través de `**kwargs`.

`add_labels({0: "start", 3: "end"}, direction=UP)` coloca después dos textos personalizados **encima** del eje, con las claves del dict decidiendo la posición y sus valores siendo exactamente el contenido mostrado.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> Nota:
>
> - `add_labels` renderiza los valores `str` con `MathTex` por defecto (cursiva matemática); para un aspecto recto, pase un objeto `Text` como valor o cambie a `label_constructor=Text`.
> - `font_size` requiere que el objeto de etiqueta tenga un atributo del mismo nombre; `Text`/`MathTex`/`DecimalNumber` lo tienen, mientras que un `VMobject` desnudo no y lanza `AttributeError`.

### Marcas y rotación: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # compute the array of tick values from x_range
def add_ticks(self) -> None                             # draw the ticks from x_range
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # the full tick group
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # how many Manim units 1 value unit is
def get_unit_vector(self) -> Vector3D                   # the directed step per unit
```

`get_tick_range()` tiene en cuenta `exclude_origin_tick` y `scaling`, y es el cálculo interno de `include_numbers`/`add_ticks`. `get_tick(x)` construye una única marca, y `get_tick_marks()` recupera el grupo completo de marcas para poder recolorearlo o animarlo de una vez. `rotate_about_number` rota todo el eje alrededor del punto correspondiente a un valor (`ThreeDAxes` lo usa también para colocar el eje z).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` / `number` | `float` | obligatorio | el valor en el que se sitúa la marca / el valor en el centro de rotación |
| `size` | `float \| None` | `tick_size` | factor de escala de una única marca (solo `get_tick`) |
| `angle` | `float` | obligatorio | ángulo de rotación (radianes) |
| `axis` | `Vector3D` | `OUT` | eje de rotación |

> **Devuelve**: véase la firma; `rotate_about_number` devuelve `Self` (encadenable).

#### Ejemplo: `add_ticks`/`get_tick_marks` para añadir y recolorear marcas, `rotate` alrededor de cero

Primero se construye una recta numérica sin marcas, después `add_ticks()` las rellena a posteriori, `get_tick_marks()` toma todas las marcas y las colorea de amarillo, luego se muestra el valor de `get_unit_size()` y se rota todo el eje 0.5 radianes alrededor del valor 0.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False).shift(UP * 0.5)   # no ticks at first; lift it to leave room to rotate
        line.add_ticks()   # "add_ticks": rellenar las marcas después a partir de x_range
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": tomar todas las marcas y recolorearlas de una vez
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B)   # method description label
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": la longitud en pantalla de 1 unidad de valor
                    font_size=26, color=GREEN)
        labels = VGroup(lab1, lab2).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.85)   # fixed at the bottom, clear of the rotating line
        win.play(Create(line), run_time=1.5)   # dibujar la recta numérica (incluidas las marcas amarillas añadidas)
        win.play(FadeIn(labels), run_time=0.9)   # the two label lines fade in
        win.play(Wait(0.9))   # pausa para observar el color de las marcas
        win.play(line.animate(run_time=1.7).rotate(0.5, about_point=line.n2p(0)))   # rotar todo el eje alrededor del punto del valor 0
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `include_ticks=False` construye un eje vacío, `add_ticks()` vuelve a colocar las marcas después desde `x_range`, y `get_tick_marks()` las coge todas a la vez y las colorea de amarillo (`get_tick(2.0)` también puede construir o editar una sola). En la parte inferior de la pantalla se muestra `get_unit_size()`; aquí, `length=6` en un intervalo de 4, es decir, exactamente 1.5 unidades Manim por unidad de valor. Por último, `rotate(0.5, about_point=line.n2p(0))` hace girar todo el eje alrededor del punto de la escena para el valor 0, con el mismo efecto que `rotate_about_number(0, 0.5)`. El eje se eleva y las dos líneas de las etiquetas se fijan a la parte inferior, de modo que el arco descrito por el extremo izquierdo nunca tapa los pies de foto.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### Mobjects de número: get_number_mobject / get_number_mobjects / get_labels (solo tabla)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

Genera un mobject de número ya posicionado **sin añadirlo** a la recta numérica de inmediato, lo cual resulta útil para animar un único número por su cuenta; `get_labels()` equivale a `get_number_mobjects()` sin argumentos.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x` | `float` | obligatorio | el valor para el que generar una etiqueta |
| `direction` | `Vector3D \| None` | `label_direction` | dirección de colocación |
| `buff` | `float \| None` | `line_to_number_buff` | distancia al eje |
| `font_size` | `float \| None` | `font_size` | tamaño de fuente |
| `label_constructor` | `type \| None` | el ajuste de la recta numérica | clase constructora de texto |
| `**number_config` | — | — | se combina en `decimal_number_config`, p. ej. `num_decimal_places=2` |

---

Véase también: [Recta numérica NumberLine](01-Recta-numérica-NumberLine.md) · [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md) · [Marcas y escalado](10-Marcas-y-escalado.md)
