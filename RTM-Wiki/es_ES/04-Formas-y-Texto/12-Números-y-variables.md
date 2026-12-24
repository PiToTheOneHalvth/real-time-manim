# Números y variables

Las visualizaciones numéricas, los contadores y la composición de ecuaciones del tipo "variable = valor" se encuentran en `mobject/text/numbers.py`. A menudo se controlan con un `ValueTracker` (un número animable, tratado en su propia sección del manual) junto con actualizaciones de `set_value()`.

Cuatro clases, un ejemplo por cada una; cada ejemplo cambia una vez cada uno de los **parámetros rellenables** de esa clase.

> **`Integer` y `DecimalNumber` son los mismos parámetros con dos valores por defecto distintos**: `Integer` es solo la versión abreviada con `num_decimal_places=0`, y todos los demás parámetros se comparten.
> `show_ellipsis=True` añade `...` cuando "el número se trunca por redondeo" (p. ej., `3.14159` con 2 decimales → `3.14...`).
>
> **Específico de RTM: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — una clase de visualización equivalente renderizada con `Text`, que **no necesita LaTeX**, para escenas que no dependen de TeX.
> **No** es un reemplazo de `DecimalNumber`: no tiene `unit`/`edge_to_fix` ni otros parámetros, y sus parámetros de constructor son solo `number`/`font_size`/`font`/`num_decimal_places`.
> ManimCE 0.21 **no tiene** esta clase; solo RTM la proporciona.

## Parámetros

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | valor inicial (el ejemplo usa `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | lugares decimales; el ejemplo prueba 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | la clase que renderiza el número; el ejemplo la cambia a `Text` (no se necesita LaTeX) |
| `include_sign` | `bool` | `False` | si los números positivos también muestran un signo `+` |
| `group_with_commas` | `bool` | `True` | separadores de miles (`1,234,567.89`); el ejemplo compara `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | factor de espaciado entre dígitos (escala con el tamaño de fuente); el `0.02` del ejemplo los separa claramente |
| `show_ellipsis` | `bool` | `False` | añade `...` cuando el número se trunca por redondeo |
| `unit` | `str \| None` | `None` | sufijo de unidad (la cadena pasa por LaTeX, el ejemplo usa `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | espaciado entre la unidad y el número; el ejemplo usa `0.02` |
| `include_background_rectangle` | `bool` | `False` | un rectángulo de fondo propio (mejora la legibilidad en escenas con mucho contenido) |
| `edge_to_fix` | `array-like` | `LEFT` | qué borde permanece fijo cuando cambia el valor (alineado a izquierda/derecha, para que el número no "vibre") |
| `font_size` | `float` | `48` | tamaño de fuente |
| `stroke_width` | `float` | `0` | ancho de trazo |
| `fill_opacity` | `float` | `1.0` | opacidad de relleno |

Métodos: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` es un atributo de lectura y escritura. `digit_to_depth` y `show_tractable_zeros`, que aparecen en algunas referencias, **no existen** en el código fuente actual.

#### Ejemplo: recorrido por los 13 parámetros del constructor + tres métodos

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título
        def row(items, run_time=0.55):
            """Fade in one (number, caption) pair at a time, hold, then fade the row out together so nothing overlaps."""
            grp = VGroup(*[
                VGroup(mob, Text(text, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3))
                for mob, text in items

        # —— 2 decimales por defecto / un num_decimal_places mayor / show_ellipsis que insinúa truncamiento ——
            ])
            grp.arrange(RIGHT, buff=1.2).move_to(UP * 0.35)
            for pair in grp:
                win.play(FadeIn(pair), run_time=run_time)
            win.play(Wait(0.75))
            win.play(FadeOut(grp), run_time=0.5)

        # —— include_sign / group_with_commas: signo y separadores de miles ——
        d1 = DecimalNumber(3.14159)
        d2 = DecimalNumber(3.14159, num_decimal_places=5)
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True)
        row([(d1, "default 2 places"), (d2, "num_decimal_places=5"), (d3, "show_ellipsis=True")])
        d4 = DecimalNumber(3.14, include_sign=True)
        d5 = DecimalNumber(1234567.89, group_with_commas=True)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d6 = DecimalNumber(1234567.89, group_with_commas=False)
        row([(d4, "include_sign=True"), (d5, "commas=True"), (d6, "commas=False")])
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.02, font_size=60)
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02)
        row([(d7, "digit_buff=0.02"), (d8, "unit=pi")])

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text)
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6, color=ORANGE)
        row([(d9, "mob_class=Text"), (d10, "bg rect + stroke + fill")])
        head_edge = Text("edge_to_fix: which edge stays fixed", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-2.9, 0.9, 0])
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([2.9, 0.9, 0])
        cap_l = VGroup(
            Text("edge_to_fix=LEFT", font_size=22, color=GREY_B),
            Text("left edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(left, DOWN, buff=0.35)
        cap_r = VGroup(
            Text("edge_to_fix=RIGHT", font_size=22, color=GREY_B),
            Text("right edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(right, DOWN, buff=0.35)
        win.play(FadeIn(head_edge), FadeIn(left), FadeIn(right), FadeIn(cap_l), FadeIn(cap_r), run_time=0.9)
        win.play(Wait(0.8))

        # —— edge_to_fix: qué borde permanece fijo cuando cambia el valor (el número no "vibra") ——
        left.set_value(100.0)   # el método "set_value(number)"
        right.set_value(100.0)
        win.play(Wait(1.2))   # see which edge did not move
        win.play(FadeOut(VGroup(head_edge, left, right, cap_l, cap_r)), run_time=0.6)
        head_inc = Text("get_value / increment_value", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        n = DecimalNumber(5, num_decimal_places=0, font_size=72).move_to(UP * 0.4)
        cap_n = Text("get_value() = 5", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeIn(head_inc), FadeIn(n), FadeIn(cap_n), run_time=0.8)
        win.play(Wait(0.8))

        # —— get_value / increment_value ——
        n.increment_value(3)   # el método "increment_value(delta_t)"
        cap_n2 = Text("increment_value(3) = 8", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n), FadeIn(cap_n2), run_time=0.6)
        win.play(Wait(0.9))
        n.increment_value(-1)
        cap_n3 = Text("increment_value(-1) = 7", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n2), FadeIn(cap_n3), run_time=0.6)
        win.play(Wait(1.4))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: Integer —— un contador entero =============================
```

Qué hace este código: recorre los parámetros y métodos de `DecimalNumber` sección por sección.

- La mitad superior dispone primero cuatro números: los 2 decimales por defecto, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- La siguiente fila activa y desactiva el separador de miles, además de `digit_buff_per_font_unit` y `unit`+`unit_buff_per_font_unit`.
- Después, un número se renderiza con `mob_class=Text`, y otro recibe un rectángulo de fondo además de trazo y relleno.
- Luego, un bloque aparte compara `edge_to_fix=LEFT` con `RIGHT`: ambos cambian de `9.99` a `100.0`, y se puede ver que el alineado a la izquierda conserva su borde izquierdo y el alineado a la derecha conserva su borde derecho.
- Por último, `get_value()` imprime la lectura, y `increment_value(3)` / `increment_value(-1)` hacen que el número salte dos veces seguidas.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Nota:
>
> - `edge_to_fix` solo muestra un efecto cuando **el valor se alarga o se acorta** (`9.99 → 100.0`); cuando la longitud no cambia, ningún borde se mueve.
> - `set_value`/`increment_value` **cambian el objeto de inmediato**; para animar el cambio, use un `ValueTracker` con un updater (véase el siguiente ejemplo).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `number` | `int` | `0` | entero inicial |
| `num_decimal_places` | `int` | `0` | lugares decimales (la versión entera lo fija en 0; el ejemplo lo pone junto a `DecimalNumber(5, num_decimal_places=2)`) |
| Otros | — | — | todos los parámetros de `DecimalNumber` (el ejemplo usa `font_size`, `color`, `include_sign`) |

Métodos: `get_value()` (heredado de `DecimalNumber`).

#### Ejemplo: por defecto / negativo / `include_sign` / comparado con la versión decimal / conteo con `ValueTracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— num_decimal_places=0 por defecto: sin punto decimal ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # el parámetro "number"
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # los demás parámetros se comparten con DecimalNumber
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=1.0)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=1.0)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=1.0)

        # —— num_decimal_places debe ser 0 para la versión entera (escribir 2 hace aparecer decimales) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # el parámetro "num_decimal_places"
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=1.2)

        # —— combinarlo con un ValueTracker para "contar hacia arriba": set_value dentro del updater ——
        t = ValueTracker(0)   # el número animable
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # el método "set_value"
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=1.2)
        win.play(t.animate.set_value(100), run_time=3.2)   # el número se mueve y la visualización lo sigue
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.9)   # el método "get_value()"
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: Variable —— "variable = valor" ============================
```

Qué hace este código: tres bloques demostrados uno tras otro.

- Primero, tres valores estáticos: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Luego, `Integer(5)` y `DecimalNumber(5, num_decimal_places=2)` uno al lado del otro, mostrando que la "versión entera" solo tiene 0 decimales.
- Por último, un `ValueTracker(0)` conectado a `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`, de modo que `t.animate.set_value(100)` hace que el contador suba de 0 a 100, y al final `get_value()` se imprime como lectura.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Nota: `set_value` espera un número, así que dentro del updater es mejor redondear según lo que deba mostrarse (`int(...)`). El updater se ejecuta en cada fotograma, así que no cree objetos nuevos dentro de él, o la basura se acumulará.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `var` | `int \| float` | obligatorio | valor inicial de la variable |
| `label` | `str \| Tex \| Text \| MathTex` | obligatorio | nombre de la variable; una cadena se convierte automáticamente a `MathTex` (el ejemplo da `"v"` y `r"{a}_{i}"`), y también se puede pasar un `Text` directamente |
| `var_type` | `class` | `DecimalNumber` | la clase que renderiza el valor; el ejemplo la cambia a `Integer` |
| `num_decimal_places` | `int` | `2` | lugares decimales; el ejemplo usa `4` |

Devuelve un `Variable` (un `VGroup`); los atributos `variable.label` (la etiqueta), `variable.value` (el objeto de valor) y `variable.tracker` (un `ValueTracker`), y `tracker.animate.set_value(x)` actualiza el valor mostrado.

#### Ejemplo: por defecto / etiqueta de fórmula + decimales / `var_type=Integer` / actualización con `tracker` / los tres atributos

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título
        v1 = Variable(2.5, "v").move_to([-4.4, 1.7, 0])   # the "var / label" parameters
        c1 = cap('Variable(2.5, "v")', v1, buff=0.35)
        win.play(FadeIn(v1), FadeIn(c1), run_time=0.9)
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.7, 0])   # the "label (LaTeX) / num_decimal_places" parameters
        c2 = cap("num_decimal_places=4", v2, buff=0.35)
        win.play(FadeIn(v2), FadeIn(c2), run_time=0.9)
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.7, 0])   # the "var_type" parameter
        c3 = cap("var_type=Integer", v3, buff=0.35)
        win.play(FadeIn(v3), FadeIn(c3), run_time=0.9)

        # —— por defecto: var_type=DecimalNumber, num_decimal_places=2 ——

        # —— num_decimal_places + una etiqueta de fórmula ——

        # —— var_type: renderizar el valor con Integer; la etiqueta también puede darse directamente como un Text ——

        # —— tracker: animar el valor mostrado ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=2.0)   # el atributo "tracker": un ValueTracker
        c4 = VGroup(
            Text("v1.tracker.animate", font_size=18, color=GREY_B),
            Text("set_value(8.75)", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.08).next_to(v1, DOWN, buff=0.35)
        win.play(FadeOut(c1), FadeIn(c4), run_time=0.7)
        info = VGroup(
            Text("label = %s" % type(v1.label).__name__, font_size=24, color=GREY_B),
            Text("value = %s" % type(v1.value).__name__, font_size=24, color=GREY_B),
            Text("tracker = %s" % type(v1.tracker).__name__, font_size=24, color=GREY_B),
            Text("value.get_value() = %s" % v1.value.get_value(), font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.2).move_to([0, -1.45, 0])
        win.play(FadeIn(info), run_time=1.0)
        win.play(Wait(1.5))   # hold to see the result

        # —— los tres atributos: label / value / tracker ——
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: TextDecimalNumber —— números sin LaTeX (específico de RTM) ==
```

Qué hace este código: primero, tres piezas de "variable = valor" una al lado de otra.

- `Variable(2.5, "v")`: los 2 decimales por defecto, con una etiqueta `MathTex`.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: una etiqueta LaTeX + 4 decimales.
- `Variable(2024, Text("count"), var_type=Integer)`: la etiqueta se da directamente como un `Text`, y el valor se renderiza como un entero.

Luego, `v1.tracker.animate.set_value(8.75)` anima el valor dentro de la ecuación, y al final se imprimen como lecturas los tipos de los tres atributos `v1.label` / `v1.value` / `v1.tracker` y `value.get_value()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Nota: lo que hay que animar es el **`tracker`** (`v.tracker.animate.set_value(...)`), no `value` — llamar directamente a `v.value.set_value(...)` lo cambia al instante sin transición. Además, la cadena de etiqueta de `Variable` pasa por LaTeX, así que algo como `"{a}_{i}"` se puede escribir directamente.

### `TextDecimalNumber` específico de RTM

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `number` | `float` | `0` | valor inicial (formateado con `f"{number:.Nf}"` y pasado a `Text`) |
| `font_size` | `float` | `48` | tamaño de fuente (parte de la clave de caché) |
| `font` | `str` | `"Times New Roman"` | nombre de la fuente (pasa por Pango, el ejemplo lo cambia a `"Arial"`) |
| `num_decimal_places` | `int` | `2` | lugares decimales; el ejemplo hace 2 / 4 / 0 una vez cada uno |
| `**kwargs` | — | — | el resto se pasa a `Text` (por ejemplo, `color`) |

**ManimCE 0.21 no tiene esta clase** (solo existe en `real_time_manim.animations.text`; por lo tanto, este clip no tiene una contraparte oficial de ManimCE comparable byte a byte, y las capas de compatibilidad en otras versiones pueden diferir en la fuente o en la clase principal; confía en el resultado de RTM en este caso). Es una subclase de `Text`, y su método `set_value(number)` reutiliza los glifos del `_value_cache` interno, por lo que cambiar el valor no vuelve a componer el texto.

Como lo que necesita es una cadena, **solo acepta números**; no tiene ninguno de los parámetros `unit`/`edge_to_fix`/`include_sign` de `DecimalNumber`.

#### Ejemplo: `number` / `num_decimal_places` / `font_size`+`font` / impulsado por un `tracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.animations.text import TextDecimalNumber
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— number / num_decimal_places: valor inicial y lugares decimales ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # el parámetro "number" (2 decimales por defecto)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # el parámetro "num_decimal_places"
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=1.0)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=1.0)

        # —— font_size / font: tamaño de fuente y fuente (ambos renderizados con Text, no se necesita LaTeX) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # los parámetros "font_size / font"
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=1.0)

        # —— cambiar el valor: set_value lo cambia de inmediato, solo un ValueTracker con un updater lo anima ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # el método "set_value"
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=1.2)
        win.play(tracker.animate.set_value(9.5), run_time=2.5)   # el número cambia continuamente
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([3.6, 1.6, 0])
        c5a = Text("RTM-only: Text subclass, no LaTeX", font_size=18, color=GREY_B).next_to(t5, DOWN, buff=0.3)
        c5b = VGroup(
            Text("args: number / font_size", font_size=15, color=GREY_B),
            Text("font / num_decimal_places", font_size=15, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(c5a, DOWN, buff=0.15)
        win.play(FadeIn(t5), FadeIn(c5a), FadeIn(c5b), run_time=1.2)

        # —— realmente es un Text: todos los atributos de Text funcionan ——
        win.play(Wait(1.6))   # esperar para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: cuatro secciones (esta es una clase exclusiva de RTM; ManimCE no tiene `TextDecimalNumber`, por lo que esta sección es un ejemplo unilateral).

- Primero, `TextDecimalNumber(3.14159)` (los 2 decimales por defecto) y `num_decimal_places=4` (dos decimales más).
- Luego, se dan juntos `font_size=72` y `font="Arial"`, mostrando que tanto el tamaño de fuente como la fuente se pueden cambiar y que **no se necesita LaTeX**.
- Después, un `ValueTracker(0)` se conecta a su `set_value`, haciendo que el número pase continuamente de 0 a 9.5 (internamente intercambia glifos en caché en lugar de recompilar LaTeX, así que el cambio es muy ligero).
- Por último, se muestra `12.5` con una nota que indica que es una subclase de `Text` que no necesita LaTeX y que sus parámetros son únicamente `number/font_size/font/num_decimal_places`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Nota: **no** es un reemplazo de `DecimalNumber` — los dígitos de `DecimalNumber` pasan por LaTeX (fuente matemática, puede escribir `unit`, puede usar `edge_to_fix`), mientras que esto es composición de texto normal. Para mostrar números en un entorno sin TeX es una buena opción; para un número con "sabor matemático", use `DecimalNumber`.

---

Véase también: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Matrices](13-Matrices.md)
