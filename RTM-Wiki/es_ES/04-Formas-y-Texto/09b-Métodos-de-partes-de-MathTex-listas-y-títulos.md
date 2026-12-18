# Métodos de partes de MathTex, listas y títulos

A continuación de [LaTeX](09-LaTeX.md): los métodos de coloración / obtención / opacidad para partes de fórmulas, además de la lista con viñetas de LaTeX y el título de encabezado de página. Un ejemplo por método, y cada uno cambia una vez cada **parámetro rellenable** de ese método.

> **Cómo se dividen las partes**: el marcador `{{ }}` solo surte efecto **dentro de un único argumento de cadena**; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` en realidad se divide en solo dos partes, `x` y `^2+{{y}}^2={{z}}^2` (consistente en ambos motores en las pruebas). Para colorear u obtener por parte, escriba cada parte como un **argumento separado**: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. Todos los ejemplos siguientes usan esta última forma.

## Parámetros

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `tex` | `str` | required | el texto de la parte (debe ser **exactamente igual** al `tex_string` de esa parte, p. ej. `"x"`); el ejemplo colorea `x`/`y`/`z` por turnos |
| `color` | `ManimColor` | required | el color objetivo; la misma parte puede colorearse de forma distinta en fórmulas distintas (la última fórmula del ejemplo encadena `x→ORANGE`, `z→PURPLE` dos veces) |

#### Ejemplo: colorear x / y / z por turnos + encadenar dos veces

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— la misma fórmula, cada una de las tres coloreada una vez (un par "tex / color" cada vez) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # los parámetros "tex / color"
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # los parámetros "tex = texto de la parte / color = color objetivo"
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colorear x de rojo, y de verde, z de azul por turnos

        # —— una parte puede colorearse de forma distinta en fórmulas distintas ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # la misma "x", esta vez naranja
        eq2.set_color_by_tex("z", PURPLE)   # una vez más, púrpura
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # encadenado dos veces
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: set_color_by_tex_to_color_map —— colorear muchas partes a la vez
```

Qué hace este código: el mismo conjunto de fórmulas se dibuja tres veces, y cada una colorea exactamente una parte (`x` roja, `y` verde, `z` azul), con el pie de figura nombrando el `tex` usado esa vez. La última fórmula llama a `set_color_by_tex` dos veces seguidas sobre **el mismo objeto**, volviendo `x` naranja y `z` púrpura mientras `y` permanece blanca; por tanto, recolorea en el sitio y puede encadenarse.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> Nota: `tex` debe ser **exactamente igual** al `tex_string` de la parte (sin coincidencia por subcadenas y sin tolerancia a diferencias de espacios en blanco); colorear solo cambia el color, no la geometría, así que no afecta a las búsquedas de `get_part_by_tex`.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | required | un diccionario parte → color, que colorea muchas partes a la vez; equivale a llamar repetidamente a `set_color_by_tex`. También puede darse como argumento de construcción `MathTex(..., tex_to_color_map={...})` (el ejemplo demuestra ambas formas) |

#### Ejemplo: la forma de método + la forma de argumento de construcción

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— forma de método: pasar un diccionario a la vez ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # el parámetro "texs_to_color_map"
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colorear tres partes a la vez

        # —— forma de argumento de construcción: totalmente equivalente, solo escríbalo en MathTex(...) ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # el parámetro "tex_to_color_map"
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # coloreado al construirse
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: get_part_by_tex —— obtener una parte =====================
```

Qué hace este código: la fórmula de arriba pasa `{"x": RED, "y": GREEN, "z": BLUE}` en la forma de método, coloreando tres partes a la vez; la de abajo escribe el mismo diccionario en el argumento de construcción `tex_to_color_map=`, con exactamente el mismo efecto; la única diferencia es si se da al construir el objeto o después.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> Nota: las partes nombradas en el diccionario que no existen en la fórmula **se ignoran silenciosamente** (sin error), así que una clave mal escrita no fallará, pero tampoco coloreará nada; revisar el fotograma después es la comprobación más segura.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `tex` | `str` | required | el texto de la parte; **devuelve `None` cuando no coincide nada** (no da error; un `AttributeError` solo aparece cuando después se usa `part.width`, consistente en ambos motores en las pruebas) |

Devuelve el subobjeto de la parte coincidente.

#### Ejemplo: obtener una parte para encuadrarla / moverla por sí sola

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— el subobjeto obtenido puede animarse por sí solo (aquí, encuadrado) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # el parámetro "tex = texto de la parte"
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # encuadrar solo la "y"
        win.play(Write(eq), run_time=1.2)   # escribir primero la fórmula
        win.play(Create(box), run_time=1.0)   # encuadrar la parte obtenida

        # —— la parte obtenida también puede moverse por sí sola ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # elevar la "b" por sí sola
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: set_opacity_by_tex —— resaltar una, atenuar el resto =========
```

Qué hace este código: la primera fórmula obtiene la parte `y` y construye un rectángulo amarillo a partir de su ancho y alto para encajarla exactamente; la segunda obtiene la parte `b` y usa `.animate.shift(UP * 1.2)` para elevarla **por sí sola**; ambas muestran que lo que se obtiene es un subobjeto real que se puede medir y animar por separado.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> Nota: lo que se devuelve es **el propio subobjeto en la escena** (no una copia), así que transformarlo cambia directamente la fórmula en pantalla; cuando no coincide nada se obtiene `None`, así que compruebe si es nulo antes de usarlo.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `tex` | `str` | required | la parte cuya opacidad se va a establecer |
| `opacity` | `float` | `0.5` | la opacidad de esa parte; el ejemplo usa primero el valor por defecto 0.5 y después da `1.0` explícitamente |
| `remaining_opacity` | `float \| None` | `None` | la opacidad de las partes restantes; omítalo para "cambiar solo esta", rellénelo para "resaltar una y atenuar el resto" (el ejemplo usa `0.25` / `0.3`) |

#### Ejemplo: el valor por defecto / resaltado explícito / cambiar el foco

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— la opacidad es 0.5 por defecto; sin remaining_opacity nada más cambia ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # solo el parámetro "tex": opacity=0.5 por defecto
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity explícita + remaining_opacity: el foco brillante, el resto más oscuro ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # los parámetros "opacity / remaining_opacity"
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— dos llamadas en la misma fórmula: resaltar partes distintas por turnos ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: MathTexPart —— iterar partes y leer tex_string =====
```

Qué hace este código:

- La de la izquierda da solo `tex="y"`, así que `y` se desvanece a la opacidad por defecto 0.5 y el resto queda igual.
- La de la derecha da tanto `opacity=1.0` como `remaining_opacity=0.25`, así que `y` es la más brillante y todo lo demás se atenúa ("resaltar el foco").
- La de abajo repite el mismo uso en una fórmula distinta.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> Nota: `remaining_opacity` y `opacity` son **dos valores independientes**; omita el primero y las demás partes quedan como están; rellénelo y cambian; las llamadas sucesivas sobrescriben los valores establecidos en esas partes la última vez.

### `MathTexPart`

```python
# no se construye directamente: clase interna que representa una sola parte tras la división de MathTex
```

| Miembro | Tipo | Descripción |
| --- | --- | --- |
| `.tex_string` | `str` | el texto LaTeX de esa parte, utilizable para coincidencias / visualización |
| (no se construye directamente) | — | las instancias se generan dentro de `MathTex`; aparecen al iterar `MathTex.submobjects` o `.family_members_with_points()` |

#### Ejemplo: iterar las partes y listar el `tex_string` de cada una

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— iterar subobjetos: cada MathTexPart lleva su propio .tex_string ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # escribir primero la fórmula

        labels = VGroup()   # imprimir el tex_string de cada parte debajo por turnos
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # el atributo "tex_string"
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # listar los textos de las partes uno a uno
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 6: BulletedList —— una lista con viñetas =========================
```

Qué hace este código: itera los `submobjects` de la fórmula uno a uno, lee el `tex_string` de cada `MathTexPart` y los dispone como una lista de etiquetas debajo; en pantalla pueden verse pares como `0: x`, `1: ^2`, `2: +`… y este es el texto que usan los métodos anteriores para emparejar partes.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> Nota: el **orden de `submobjects` es el orden de escritura de LaTeX** (incluidas partes no alfabéticas como `^2` y `+`), así que cuente en ese orden al hacer búsquedas por índice.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*items` | `str...` | required | una cadena por ítem; el ejemplo usa tres / tres ítems |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | espaciado entre ítems; el ejemplo lo reduce a `0.6 ×` para comparar |
| `dot_scale_factor` | `float` | `2` | escala del punto de la viñeta; el ejemplo lo amplía a 3 |
| `tex_environment` | `str \| None` | `None` | **no lo cambie**: el entorno LaTeX exterior; normalmente déjelo en su valor por defecto (cambiarlo sustituye el entorno de composición de toda la lista) |
| `fade_all_but(index_or_string, opacity=0.5)` | método | — | solo se admiten **índices**: pasar una cadena lanza `Exception: Could not locate part by provided tex string '…'` (el `tex_string` de un ítem de `BulletedList` lleva un salto de línea `\\` final, así que no coincide ni el texto plano ni `\item x`; **consistente en ambos motores**). El ejemplo usa solo índices |

#### Ejemplo: espaciado por defecto / espaciado reducido + punto ampliado / `fade_all_but` cambiando el foco

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— buff en su valor por defecto, dot_scale_factor en su valor por defecto 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # el parámetro "*items"
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # espaciado y tamaño de punto por defecto

        # —— buff reducido + dot_scale_factor ampliado ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # el parámetro "buff": espaciado entre ítems
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # el parámetro "dot_scale_factor": ampliación del punto
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: atenuar todos los ítems menos uno, por "índice" ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # el parámetro "index_or_string=1": solo el ítem 1 queda como está
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # cambiar el parámetro a 2: ahora atenuar los ítems 0 y 1
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 7: Title —— el título de encabezado de página y su subrayado ==========
```

Qué hace este código:

- A la izquierda hay una lista con parámetros por defecto.
- A la derecha, `buff` se reduce a 0.6× y `dot_scale_factor` se amplía a 3, así que los ítems quedan más juntos y los puntos más grandes.
- La de abajo demuestra los dos índices de `fade_all_but`: primero `1` (solo `beta` brillante), luego `2` (tanto `alpha` como `beta` atenuados, dejando solo `gamma`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> Nota: `fade_all_but` solo cambia los ítems **atenuados** a la `opacity` dada; los ítems atenuados antes y que no forman parte del "resto" de esta llamada **no se restauran automáticamente** (tras la segunda llamada del ejemplo, `beta` sigue atenuado); para restaurarlos uno a uno, llame usted mismo a `set_opacity` en cada ítem.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | required | el texto del título; puede dividirse en varias partes (para poder colorearlas por separado); el ejemplo ofrece cuatro variantes con una sola parte |
| `include_underline` | `bool` | `True` | si se dibuja el subrayado; `False` significa que la línea no aparece en absoluto |
| `match_underline_width_to_text` | `bool` | `False` | ancho del subrayado: `False` abarca el ancho de la pantalla, `True` coincide con el ancho del texto |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | la separación entre el subrayado y el texto; el ejemplo usa `0.55` para una separación visiblemente mayor |

#### Ejemplo: cuatro combinaciones (por defecto / banda del ancho del texto / sin subrayado / separación amplia)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"

        # —— por defecto: incluye un subrayado del ancho de la pantalla ——
        t1 = Title("Chapter 1")   # el parámetro "*text_parts"
        win.play(Write(t1), run_time=1.2)   # el subrayado por defecto abarca el ancho de la pantalla
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: el subrayado solo tiene el ancho del texto ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # el parámetro "match_underline_width_to_text=True"
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: sin subrayado en absoluto ——
        t3 = Title("Chapter 3", include_underline=False)   # el parámetro "include_underline=False"
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: la separación entre el subrayado y el texto ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # el parámetro "underline_buff=0.55" (MED_SMALL_BUFF por defecto)
        win.play(Write(t4), run_time=1.5)   # el subrayado queda visiblemente más lejos del texto
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: aparecen cuatro títulos por turnos y se desvanecen.

- El primero no pasa nada, así que el subrayado abarca el ancho de la pantalla.
- El segundo usa `match_underline_width_to_text=True`, así que el subrayado coincide con el ancho del texto.
- El tercero usa `include_underline=False`, así que no hay subrayado.
- El cuarto eleva `underline_buff` a 0.55, ampliando visiblemente la separación respecto al texto.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> Nota: por defecto `Title` se ajusta al **borde superior** de la pantalla y abarca todo el ancho, por lo que funciona como encabezado de página; varias partes de texto (`Title("A", "B")`) se unen en una sola línea y pueden colorearse por separado.

---

Véase también: [LaTeX](09-LaTeX.md) · [Texto](08-Text.md) · [Llaves](16-Anotaciones-con-llaves.md)
