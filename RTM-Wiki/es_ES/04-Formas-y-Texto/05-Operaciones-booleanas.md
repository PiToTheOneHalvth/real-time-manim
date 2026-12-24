# Operaciones booleanas

Estas clases se definen en `mobject/geometry/boolean_ops.py`; tanto la entrada como la salida son `VMobject` — se requiere que las rutas de las formas sean cerradas y rellenables.

Cada una de las cuatro funciones recibe un ejemplo, y cada uno dibuja "formas de entrada → resultado" una al lado de la otra y cambia el estilo `**kwargs` una vez a lo largo del proceso.

> **El resultado es un objeto nuevo**: las cuatro funciones devuelven un `VMobject` **completamente nuevo**, es decir, el contorno de la unión / diferencia / intersección / diferencia simétrica. Los objetos originales que se pasan no se modifican — cada ejemplo vuelve a poner en pantalla los `a`/`b` originales intactos, para comparar.
>
> El estilo `**kwargs` (`color`, `stroke_width`, `.set_fill(...)`, etc.) actúa directamente sobre el valor de retorno.

## Parámetros

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | obligatorio | las formas que participan en la fusión (al menos 2); el ejemplo ofrece tanto el caso de 2 formas como el de 3 formas |
| `**kwargs` | — | — | estilo pasado al `VMobject` resultante; el ejemplo usa `color=GOLD, stroke_width=6` más `.set_fill(GOLD, 0.85)` |

Unión: fusiona varias formas en un solo contorno, conservando solo una capa donde se superponen.

#### Ejemplo: 2 formas / 3 formas / kwargs de estilo / los originales no se modifican

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— la unión de dos formas: la superposición conserva solo una capa de contorno ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # el parámetro "*vmobjects"
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=1.2)

        # —— la unión de tres formas: sigue habiendo solo un contorno ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=1.2)

        # —— kwargs de estilo: la unión también es un VMobject normal ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # el parámetro "**kwargs"
        win.play(FadeIn(src2), run_time=0.9)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.2)

        # —— los originales no se ven afectados: volver a colocar a / b como estaban, para comparar ——
        originals = VGroup(a.copy(), b.copy()).move_to([3.35, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=1.2)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Muestra 2: Difference —— la diferencia ===============================
```

Qué hace este código: se disponen cuatro bloques de comparación en pantalla.

- Arriba a la izquierda se colocan primero el círculo y el cuadrado que participan (con un relleno tenue, para comparar), y a la derecha se sitúa el resultado de `Union(a, b, color=GREEN)`.
- Luego se aplica `Union(c, d, e)` a tres formas y el resultado sigue teniendo solo un contorno exterior.
- Abajo a la izquierda se aplican tanto `color=GOLD, stroke_width=6` como `.set_fill(GOLD, 0.85)`, lo que demuestra que el valor de retorno es un `VMobject` normal.
- Finalmente se vuelven a poner en pantalla los `a`/`b` originales y sus formas quedan completamente sin cambios.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> Nota:
>
> - Las formas que participan deben ser **cerradas**; `Circle`/`Square`/`Polygon` funcionan; con un objeto no cerrado como `Line` el resultado no es fiable.
> - El número de rutas de contorno en la unión equivale al número de "límites visibles", así que no es un simple "apilamiento" de formas.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `subject` | `VMobject` | obligatorio | la forma principal a la que se le resta |
| `clip` | `VMobject` | obligatorio | la forma usada para restar (recortarla de la forma principal) |
| `**kwargs` | — | — | estilo del resultado; el ejemplo usa `color=PURPLE, stroke_width=6` |

Diferencia: resta de `subject` la parte que se superpone con `clip`. **La resta tiene dirección**, por lo que intercambiar los dos parámetros da un resultado diferente.

#### Ejemplo: círculo menos cuadrado / cuadrado menos círculo / kwargs de estilo / recortar un agujero para hacer un anillo

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— subject menos clip: el cuadrado le arranca un trozo al círculo ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # los parámetros "subject / clip"
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=1.3)

        # —— intercambiados: cuadrado menos círculo (la resta tiene dirección) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=1.3)

        # —— kwargs de estilo ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # el parámetro "**kwargs"
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=1.3)

        # —— recorte: cuando clip está completamente dentro de subject el resultado es un "agujero" ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([3.45, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([3.45, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # el círculo interior queda vacío = un anillo
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Muestra 3: Intersection —— la intersección ===========================
```

Qué hace este código: los cuatro ejemplos recorren por turnos los puntos clave de la diferencia.

- El primero es "el cuadrado le arranca un trozo al círculo".
- El segundo intercambia los parámetros (cuadrado menos círculo) y la forma resultante es claramente distinta, lo que muestra que el orden importa.
- El tercero aplica `color`/`stroke_width`/`.set_fill`.
- El cuarto coloca `clip` completamente dentro de `subject`, perforando un agujero del tamaño del círculo interior — lo que dibuja exactamente un anillo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> Nota:
>
> - `Difference` realiza una única resta booleana y no "perfora automáticamente un agujero para formar un anillo"; el anillo es el resultado natural de "recortar por completo el círculo interior".
> - Para perforar varios agujeros, realice restas repetidas o cambie a `Exclusion` para la diferencia simétrica.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | obligatorio | las formas que participan en la intersección (al menos 2); el ejemplo usa 2 y 3 |
| `**kwargs` | — | — | estilo del resultado; el ejemplo usa `color=ORANGE, stroke_width=6` |

Intersección: conserva solo la región común donde se superponen todas las formas.

#### Ejemplo: dos círculos / tres círculos / kwargs de estilo / un resultado vacío con formas completamente separadas

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— dos formas: conservar solo la región común ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # el parámetro "*vmobjects"
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.95, color=TEAL).move_to([1.30, 1.45, 0])
        d = Circle(radius=0.95, color=GREEN).move_to([2.20, 1.45, 0])
        e = Circle(radius=0.95, color=PURPLE).move_to([1.75, 0.66, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8)
        three.scale(1.8).move_to([4.85, 1.25, 0])

        # —— tres formas: la región común es más pequeña ——
        win.play(FadeIn(inputs(c, d, e)), FadeIn(three),   #draw the three input circles too, or only the intersection shows
                 FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.35)), run_time=1.3)

        # —— kwargs de estilo ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # el parámetro "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.3)

        # —— cuando no hay superposición la intersección está vacía: dar una pequeña pista (un resultado vacío no dibuja nada) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=1.0)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=1.0)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Muestra 4: Exclusion —— la diferencia simétrica ======================
```

Qué hace este código: los cuatro ejemplos dibujan un caso cada uno.

- Los dos círculos de la izquierda producen la región en forma de "lente" en el centro.
- Los tres círculos de la parte superior derecha se acercan con un radio mayor, de modo que la intersección común es más grande; el resultado se amplía y se coloca por separado a la derecha, con su leyenda debajo para que no quede nada tapado.
- Abajo a la izquierda se cambia a un cuadrado y un círculo y se aplica un estilo.
- Abajo a la derecha se colocan dos círculos completamente separados; no hay nada en la intersección, así que en pantalla solo queda una línea de explicación — por lo tanto, no ver ninguna forma nueva en la imagen es un **resultado normal**, no un fallo de renderizado.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> Nota:
>
> - Cuando las formas no se intersecan en absoluto, el resultado es un objeto vacío: sigue devolviendo un `VMobject`, solo que no tiene puntos visibles.
> - Al escribir una animación, no espere hasta haber ejecutado `Create`/`Write` sobre él para descubrir que no hay "nada" — confirme primero que las dos figuras realmente se superponen.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `subject` | `VMobject` | obligatorio | la forma principal |
| `clip` | `VMobject` | obligatorio | la forma con la que se calcula la diferencia simétrica respecto de la forma principal |
| `**kwargs` | — | — | estilo del resultado; el ejemplo usa `color=PURPLE, stroke_width=6` |

Diferencia simétrica (XOR): conserva las partes de `subject` y `clip` que **no** se superponen, y recorta la superposición.

#### Ejemplo: círculo y cuadrado / círculo y círculo (dos medialunas) / kwargs de estilo

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— círculo y cuadrado: conservar solo las partes no superpuestas (recortar la superposición) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # los parámetros "subject / clip"
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.85, color=ORANGE).move_to([1.20, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([1.80, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.9, 1.2, 0])
        cap2 = VGroup(
            Text("Exclusion(circle, circle)", font_size=18, color=GREY_B),
            Text("= two crescents", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(ex2, DOWN, buff=0.25)
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2), FadeIn(cap2), run_time=1.3)

        # —— dos círculos: se obtienen dos medialunas (XOR) ——

        # —— kwargs de estilo ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # el parámetro "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: tres ejemplos.

- El primero calcula la diferencia simétrica de un círculo y un cuadrado, y se recorta la región superpuesta.
- La segunda toma la diferencia simétrica de dos círculos que se cruzan y da lugar a dos medialunas, una a la izquierda y otra a la derecha. Los elementos de partida están más juntos y el resultado se coloca por separado a la derecha, con espacio para respirar, de modo que ambas medialunas se ven fácilmente.
- El tercero aplica `color`/`stroke_width`/`.set_fill`, lo que muestra que el valor de retorno es un `VMobject` normal igual que en las otras tres funciones.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> Nota: `Exclusion(a, b)` y `Union(a, b)` son complementos exactos — uno conserva solo las partes no superpuestas, el otro conserva solo el contorno de la unión.
>
> Este par se usa a menudo junto para el "resaltado por recorte": dibuje primero `Union`, luego superponga `Exclusion`, y visualmente obtiene "contorno general + la intersección recortada".

---

Véase también: [Polígonos y estrellas](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Rectángulos y polígonos especiales](03b-Polígonos-y-estrellas-2-rectángulos-y-polígonos-especiales.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
