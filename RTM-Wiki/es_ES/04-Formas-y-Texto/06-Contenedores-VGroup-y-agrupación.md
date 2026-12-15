# Contenedores: VGroup y agrupación

Todas estas clases están definidas en `mobject/types/vectorized_mobject.py`. Cada una de las cinco clases tiene un ejemplo, y cada ejemplo cambia una vez todos los **parámetros rellenables** de esa clase.

Entre ellas, `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` antes no tenían un «clip» propio, y esta vez quedan cubiertas.

> **`VGroup` solo contiene objetos vectoriales**: `VGroup(Circle, ImageMobject("x.png"))` lanza `TypeError: Only values of type VMobject can be added as submobjects of ...`. Para mantener objetos no vectoriales, como imágenes, junto con formas, use el contenedor de propósito general `Group` (no restringe el tipo; véase la comparación de ejemplos más abajo).
> **`VDict` se indexa por clave, no por posición**: `vd["c"]` funciona, mientras que `vd[2]` lanza `KeyError: 2`; es un diccionario, no una lista.

## Parámetros

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | puede estar vacío | los objetos vectoriales que se empaquetan (puede estar vacío y puede usar `add` después); un objeto que no sea `VMobject` (como `ImageMobject`) lanza `TypeError`, en ese caso use `Group` |

Métodos de uso frecuente: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, indexación posicional `vg[i]` (`-1` es el último) y estilo de todo el grupo (`set_color_by_gradient` y similares actúan sobre todos los submobjects).

#### Ejemplo: construcción / una transformación de todo el grupo / `add`+`remove` / coloreado por índice / un degradado de todo el grupo

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— construcción: empaquetar tres formas juntas ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # el parámetro "*vmobjects"
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # el método "arrange(direction, buff)"
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— una transformación de todo el grupo: todo el conjunto se mueve junto ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # desplazar todo el grupo a la derecha y aumentar su escala

        # —— add / remove: añadir y quitar submobjects en cualquier momento (la leyenda se actualiza en el sitio, sin texto superpuesto) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # el método "add(*vmobjects)"
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # el método "remove(*vmobjects)": sacar el cuadrado
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— indexación y coloreado uno a uno: vg[i] es un submobject ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # indexación posicional
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— estilo de todo el grupo: actúa sobre todos los submobjects a la vez ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: VDict —— el contenedor con nombres ==========================
```

Qué hace este código: primero el círculo, el cuadrado y el triángulo se empaquetan en un `VGroup` y se alinean horizontalmente con `arrange(RIGHT)`.

- Después se aplican `shift`+`scale` a todo el grupo a la vez, lo que muestra que «un grupo actúa como una sola cosa».
- Luego, `add(Dot)` añade un punto y `remove(vg[1])` saca el cuadrado, de modo que el contenido del contenedor puede cambiar en cualquier momento.
- El segundo grupo son siete puntos, coloreados en rojo/verde azulado/dorado mediante `vg2[0]`, `vg2[3]` y `vg2[-1]` respectivamente, y por último todo el grupo recibe `set_color_by_gradient` para mostrar el efecto global.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> Nota: `arrange` **vuelve a distribuir** todo el grupo, no solo el que ha añadido, así que después de `add` normalmente necesita llamar a `arrange` una vez más. Un estilo aplicado a todo el grupo cambia solo el estilo, no las posiciones relativas.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | los pares clave-valor iniciales: un diccionario o una lista `[("key", mob), ...]` (el ejemplo usa ambos) |
| `show_keys` | `bool` | `False` | si se muestra cada clave como texto junto a su submobject; el ejemplo compara `True`/`False` |

Métodos de uso frecuente: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; obtenga submobjects con una **clave** (`vd["c"]`); usar un índice posicional lanza `KeyError: 2`.

#### Ejemplo: forma de diccionario / forma de lista / obtención por clave / los tres métodos para añadir y quitar

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— forma de diccionario + show_keys=True: la clave se muestra junto a cada submobject ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # los parámetros "mapping_or_iterable / show_keys"
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— forma de lista de pares clave-valor + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # el parámetro "mapping_or_iterable" con un iterable
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— obtención por clave: vd["c"] obtiene ese submobject ——
        vd["c"].set_color(YELLOW)   # obtener un submobject por índice/clave
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: añadir y quitar en cualquier momento (tenga en cuenta que es por clave, no por índice) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # el método "add(mapping)"
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # el método "add_key_value_pair(key, value)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # obtención por clave: vd3["s2"]
        vd3.remove("t")   # el método "remove(key)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: listar los submobjects y moverlos todos juntos ——
        subs = vd3.get_all_submobjects()   # el método "get_all_submobjects()"
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: DashedVMobject —— trazos discontinuos =================================
```

Qué hace este código: este grupo de ejemplos muestra varias formas de usar `VDict`.

- El primero usa el diccionario `{"c": circle, "s": square}` con `show_keys=True`, y la clave de cada forma aparece a su lado en pantalla.
- El segundo usa `[("tri", …), ("dot", …)]` con `show_keys=False`.
- Luego, `vd["c"].set_color(YELLOW)` obtiene ese submobject por clave y lo recolorea.
- Por último, `add({"s2": …})`, `add_key_value_pair("c2", …)` y `remove("t")` demuestran cómo añadir y quitar, y el recuento de `get_all_submobjects()` se imprime como lectura.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> Nota: el texto del nombre de la clave que añade `show_keys=True` también es un submobject y se ve afectado por `arrange` / `shift` junto con el resto, así que recuerde al animar que también están en el grupo. `get_all_submobjects()` también cuenta el texto de los nombres de clave, por lo que el recuento puede ser mayor que el «número de formas».

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obligatorio | el objeto al que se aplican trazos discontinuos (no se limita a líneas rectas; círculos, rectángulos y curvas también funcionan) |
| `num_dashes` | `int` | `15` | número de segmentos discontinuos; el ejemplo compara 10 / 40 |
| `dashed_ratio` | `float` | `0.5` | fracción ocupada por la parte sólida; `0.1` lo convierte en una línea de puntos |
| `dash_offset` | `float` | `0` | desplazamiento inicial (dónde comienzan los trazos a lo largo del trazado) |
| `color` | `ManimColor` | `WHITE` | color |
| `equal_lengths` | `bool` | `True` | si los segmentos tienen la misma longitud; `False` divide según la proporción de longitud de arco (los segmentos más largos se alargan) |

#### Ejemplo: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / una forma diferente

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— num_dashes: el número de segmentos discontinuos (10 frente a 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # los parámetros "vmobject / num_dashes"
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: la fracción sólida (0.5 frente a 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # el parámetro "dashed_ratio"
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: el desplazamiento inicial (dónde comienzan los trazos a lo largo del trazado) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # el parámetro "dash_offset", 0 por defecto
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: los segmentos son desiguales (los largos siguen la proporción de longitud de arco) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # el parámetro "equal_lengths"
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— no se limita a círculos: cualquier objeto vectorial puede tener trazos discontinuos ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: VectorizedPoint —— el ancla invisible ====================
```

Qué hace este código: se usa el mismo arco para demostrar varias comparaciones de parámetros seguidas.

- `num_dashes` vale 10 y 40, para mostrar el número de segmentos discontinuos.
- `dashed_ratio` vale 0.5 y 0.1, y este último es una línea de puntos.
- `dash_offset` vale 0 y 0.5, lo que desplaza los trazos en conjunto a lo largo del trazado.
- `equal_lengths=False` divide según la proporción de longitud de arco, por lo que los segmentos más largos se alargan.
- Por último, también se aplican trazos discontinuos a un rectángulo, lo que demuestra que no depende del tipo de forma.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> Nota: `dashed_ratio` es «la fracción de un segmento que es sólida», así que `num_dashes=20, dashed_ratio=0.5` se ve más denso. `equal_lengths=False` no muestra diferencia en un objeto con longitudes de arco iguales, como un círculo, y solo se hace visible en una elipse o un trazado curvo.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | la posición del punto |
| `color` | `ManimColor` | `BLACK` | color (negro por defecto, por lo que es casi invisible) |
| `fill_opacity` | `float` | `0` | opacidad del relleno; el ejemplo asigna `1.0` para convertirlo en un pequeño punto visible |
| `stroke_width` | `float` | `0` | ancho del trazo; el ejemplo asigna `0` (solo relleno) |
| `artificial_width` | `float` | `0.01` | el **ancho reportado** (afecta a `p.width` y a los cálculos de alineación, no al tamaño realmente dibujado); el ejemplo usa `0.8` |
| `artificial_height` | `float` | `0.01` | la altura reportada; el ejemplo usa `0.5` |

Métodos: `get_location()`, `set_location(new_loc)`. A menudo se usa como ancla de posicionamiento o referencia de alineación.

#### Ejemplo: invisible por defecto / inflar el tamaño reportado / convertirse en un punto visible / moverlo como ancla

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— por defecto: completamente invisible, pero ocupa un "tamaño reportado" muy pequeño ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # el parámetro "location"
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: inflan el "tamaño reportado" ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # los parámetros "artificial_width / artificial_height"
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: también puede dibujarse como un pequeño punto visible ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # los parámetros "color / fill_opacity / stroke_width"
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: moverlo como ancla ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # el método "set_location(new_loc)"
        win.play(FadeIn(target), run_time=0.9)

        # —— usar el ancla para posicionar otro objeto: mover la caja a donde está ahora ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # el método "get_location()"
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: CurvesAsSubmobjects —— división en segmentos ============
```

Qué hace este código:

- El primer punto usa los parámetros por defecto y no aparece nada en pantalla, pero la caja gris dibujada a partir de sus `p.width`/`p.height` marca su «tamaño reportado» (0.01×0.01).
- El segundo punto infla `artificial_width`/`artificial_height` a 0.8×0.5 y la caja gris es claramente más grande, lo que muestra que estos dos parámetros solo cambian el **tamaño reportado**, no el aspecto visual.
- Solo cuando el tercer punto activa `color=RED, fill_opacity=1` se dibuja como un pequeño punto visible.
- Por último, `p.set_location(...)` mueve el primer punto a la parte inferior izquierda, y `box.animate.move_to(p.get_location())` hace que la caja gris lo siga, lo que demuestra el «posicionamiento con ancla + `get_location()`».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> Nota: por defecto es invisible y solo mide 0.01, así que cuando lo añada a un `VGroup` y use `arrange`, no espere que abra ningún espacio; para obtener espacio, aumente `artificial_width/height`.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obligatorio | el objeto que se va a dividir; el número de submobjects resultantes = su número de segmentos de subcurva (el ejemplo imprime el recuento de segmentos) |

Divide cada segmento de subcurva de un objeto de trazado compuesto en un submobject independiente, lo que resulta útil para el tratamiento por segmentos (animación por segmentos, coloreado por segmentos).

#### Ejemplo: dividir un círculo + colorear por segmentos + mover por segmentos + color por segmentos en una `Star`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— un círculo está formado por varios segmentos de curva de Bézier: una vez divididos, puede contarlos uno a uno ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # el parámetro "vmobject"
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— coloreado por segmentos: cada segmento es un submobject independiente ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— animación por segmentos: separar un poco cada segmento, lo que demuestra que son independientes ——

        # —— dividir un objeto más complejo: las líneas rectas de varios segmentos de una `Star` también se pueden colorear por segmentos ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # el parámetro "vmobject"
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— degradado en los segmentos divididos: colorear por segmentos resulta más cómodo ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código:

- Se pasa un círculo a `CurvesAsSubmobjects` y la leyenda imprime el número de segmentos (los 8 segmentos de curva de Bézier de un círculo).
- Luego, `cs[i].set_color(...)` colorea cada segmento de forma diferente y `cs[i].shift(...)` separa un poco cada uno, lo que demuestra que son independientes.
- El segundo grupo divide una `Star` (10 segmentos rectos), la leyenda imprime el recuento de segmentos de la misma forma y, por último, los segmentos divididos reciben un degradado de todo el grupo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> Nota: los submobjects divididos **siguen siendo los segmentos de curva originales** (solo que como objetos separados), así que aplicarles `shift` en conjunto los hace desmoronarse; ese es también su uso más común (para «segmentos que se separan / resaltado por segmentos»).

---

Véase también: [Formas básicas](01-Formas-básicas-1-arcos-círculos-y-puntos.md) · [Polígonos y estrellas](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
