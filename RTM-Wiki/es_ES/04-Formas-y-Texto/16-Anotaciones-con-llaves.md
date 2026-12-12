# Anotaciones con llaves

La familia de anotaciones para «dibujar una llave junto a un objeto + una leyenda»: se define en `mobject/svg/brace.py`; la entrada del manual es `BraceText` (no existe `BraceWithText`). Un ejemplo por clase, y cada ejemplo modifica una vez cada uno de los **parámetros configurables** de esa clase.

> **Los `kwargs` de `get_text` / `get_tex` van solo a `put_at_tip`**: dentro de `Brace.get_text(*text, **kwargs)` los `**kwargs` se pasan todos a `put_at_tip(mob, **kwargs)` (que termina siendo `mob.next_to(..., **kwargs)`), por lo que `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` lanzan `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'`.
> El tamaño de fuente/color debe configurarse **después de recuperar el objeto**: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; solo los parámetros de `next_to`, como `buff` y `aligned_edge`, pueden pasarse directamente.

## Parámetros

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | obligatorio | el objeto anotado (la llave toma automáticamente su posición y longitud) |
| `direction` | `array-like` | `DOWN` | la orientación de la llave; el ejemplo dibuja las cuatro direcciones `DOWN`/`UP`/`LEFT`/`RIGHT` |
| `buff` | `float` | `0.2` | separación respecto al objeto; el ejemplo compara `0.9` con el valor por defecto |
| `sharpness` | `float` | `2` | cuán afilada es la esquina; el ejemplo usa `6` (punta más afilada, transición más pronunciada) |
| `stroke_width` | `float` | `0` | ancho del trazo; el ejemplo usa `2` |
| `fill_opacity` | `float` | `1.0` | opacidad del relleno; el ejemplo usa `0.5` |
| `background_stroke_width` | `float` | `0` | ancho del trazo de fondo; el ejemplo usa `10` (un anillo exterior más grueso) |
| `background_stroke_color` | `ManimColor` | `BLACK` | color del trazo de fondo; el ejemplo usa `RED` |

Métodos: `get_text(*text, **kwargs)` (coloca un `Tex` en la punta y lo devuelve), `get_tex(*tex, **kwargs)` (lo mismo pero con `MathTex`), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (las coordenadas de la punta), `get_direction()` (el vector de orientación).

#### Ejemplo: las cuatro direcciones / `buff` + `sharpness` / trazo y relleno / cinco métodos

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— direction: en qué lado del objeto está la llave ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # el parámetro "direction"
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # los parámetros "mobject / direction"
            lbl = br.get_text(name, buff=0.06)   # el método "get_text": los kwargs solo van a put_at_tip (es decir, al buff de next_to)
            lbl.scale(0.55).set_color(GREY_B)   # el tamaño de fuente/color de un Tex debe configurarse después (get_text no acepta esos kwargs)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # las cuatro direcciones aparecen una tras otra
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: separación respecto al objeto, agudeza de la esquina ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # los parámetros "buff / sharpness"
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # el método "get_text"
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # los parámetros "stroke_width / fill_opacity / background_*"
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # el método "get_text" (Tex está en modo matemático: no se deben poner guiones bajos en la cadena)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— métodos: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # el método "get_tex": cambiar a una etiqueta MathTex
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # el método "get_tip()": obtener las coordenadas de la punta
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # el método "get_direction()": obtener el vector de orientación
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # la etiqueta de la punta y la etiqueta de get_tex comparten posición; quite primero la antigua
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # el método "put_at_tip(mob)": colocar el objeto en la punta
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: BraceText —— llave + texto normal en un solo paso ==========
```

Qué hace este código: cuatro secciones.

- La primera sección dibuja una llave sobre el mismo cuadrado para cada una de las cuatro `direction`, y escribe el nombre de la dirección en cada llave con `get_text`.
- La segunda sube `buff` a 0.9 y `sharpness` a 6; la llave queda claramente más lejos y la punta más afilada.
- La tercera añade una llave a una línea horizontal y cambia `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) y `background_stroke_color` (RED) al mismo tiempo.
- La última sección demuestra los métodos: `get_tex` para una etiqueta de fórmula, `get_tip()` para tomar las coordenadas de la punta y dibujar un punto amarillo, `get_direction()` para imprimir el vector de orientación como lectura, y `put_at_tip()` para colocar otro objeto en la punta.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> Nota: cuando `sharpness` es demasiado pequeño (p. ej. 1), la punta se vuelve roma y parece un arco; `background_stroke_*` dibuja un borde grueso en el anillo **exterior** de la llave (`stroke_width` es el anillo interior), por lo que las dos capas pueden ser de colores diferentes.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `obj` | `Mobject` | obligatorio | el objeto anotado |
| `text` | `str \| Mobject` | obligatorio | el texto de la anotación |
| `label_constructor` | `class` | `Text` | la clase de renderizado del texto; el ejemplo la cambia a `MathTex` para comparar (`MathTex` pasa por LaTeX, así que las fórmulas se ven más limpias) |
| `brace_direction` | `array-like` | `DOWN` | la orientación de la llave; el ejemplo usa `RIGHT` / `UP` |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | tamaño de fuente de la etiqueta; el ejemplo usa `24` / `60` |
| `buff` | `float` | `0.2` | separación entre la llave y el objeto; el ejemplo usa `0.7` |
| `brace_config` | `dict \| None` | `None` | el estilo pasado al `Brace` interno; el ejemplo usa `{"color": ORANGE}` |

Es la versión `Text` de `BraceLabel`: construye «llave + texto normal» de una vez, con el texto colocado automáticamente justo fuera de la punta.

#### Ejemplo: predeterminado / cambio a `MathTex` / dirección + separación + estilo / una fuente grande

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— predeterminado: label_constructor=Text, la llave debajo ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # los parámetros "obj / text"
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # el texto se coloca automáticamente justo fuera de la punta

        # —— label_constructor: cambiar la etiqueta a MathTex ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # el parámetro "label_constructor"
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: dirección, separación, estilo de la llave ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # los parámetros "brace_direction / buff / brace_config"
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— la llave encima, con una fuente más grande ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # el parámetro "font_size"
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: BraceLabel —— etiqueta MathTex predeterminada + cuatro métodos =======
```

Qué hace este código: cuatro cuadrados, cada uno con un `BraceText`.

- El primero es el predeterminado: una etiqueta `Text`, llave debajo.
- El segundo cambia `label_constructor` a `MathTex` y le da `a^2`.
- El tercero cambia a `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`.
- El cuarto eleva `font_size` a 60 y orienta la llave hacia arriba.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> Nota: los `**kwargs` de `BraceText` se pasan a `BraceLabel`, así que todos los parámetros de `BraceLabel` (`brace_direction`, `font_size`, `buff`, `brace_config`) están disponibles aquí.

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `obj` | `Mobject` | obligatorio | el objeto anotado |
| `text` | `str \| Mobject` | obligatorio | el contenido de la etiqueta (la cadena pasa por LaTeX, así que por defecto las fórmulas pueden escribirse directamente) |
| `brace_direction` | `array-like` | `DOWN` | la orientación de la llave; el ejemplo usa `LEFT` |
| `label_constructor` | `class` | `MathTex` | la clase de renderizado de la etiqueta (`BraceText` es esta misma cambiada a `Text`) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | tamaño de fuente de la etiqueta; el ejemplo usa `30` |
| `buff` | `float` | `0.2` | separación |
| `brace_config` | `dict \| None` | `None` | estilo de la llave; el ejemplo usa `{"color": TEAL}` |

Métodos: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (un grupo de animación que introduce la llave y la etiqueta juntas), `change_label(*text)` (cambiar solo la etiqueta), `change_brace_label(obj, *text)` (cambiar el objeto + la etiqueta), `shift_brace(obj)` (volver a adjuntar la llave al objeto).

#### Ejemplo: predeterminado / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— predeterminado: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # los parámetros "obj / text"
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # el método "creation_anim"

        # —— change_label: sustituir el texto de la etiqueta ——
        old_label = bl.label   # la animación de entrada añade la etiqueta antigua a la escena por separado: quítela también al cambiar la etiqueta
        bl.change_label(r"\sqrt{2}")   # el método "change_label(*text)"
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: mover la llave al otro lado (el texto la sigue) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # los parámetros "brace_direction / font_size / brace_config"
        bl.shift_brace(sq)   # el método "shift_brace(obj)": volver a adjuntar al objeto
        win.play(GrowFromCenter(bl2), run_time=0.6)   # una más a la izquierda para comparar

        # —— change_brace_label: cambiar el objeto + la etiqueta ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # el método "change_brace_label(obj, *text)"
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: BraceBetweenPoints —— marcar la distancia entre dos puntos
```

Qué hace este código: asigna a un cuadrado un `BraceLabel` predeterminado (una etiqueta `MathTex` `2 \times 2`) y lo introduce directamente con `creation_anim()`, luego demuestra tres métodos en orden.

- `change_label(r"\sqrt{2}")` sustituye el texto.
- Se construye otra instancia orientada a la izquierda con una llave turquesa para comparar, y entre medias se llama una vez a `shift_brace(sq)` para demostrar «volver a adjuntar al objeto».
- Por último, la instancia de etiqueta se mueve a otro cuadrado verde con `change_brace_label(sq2, "moved")`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> Nota: `change_label` / `change_brace_label` / `shift_brace` **cambian el objeto de inmediato** (no son animaciones); para ver el proceso, continúe con `win.play(bl.creation_anim())` o realice `Write`/`Transform` sobre `bl.label` por separado.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point_1` | `array-like` | obligatorio | punto final 1 |
| `point_2` | `array-like` | obligatorio | punto final 2 |
| `direction` | `array-like` | `ORIGIN` | orientación (con `ORIGIN` toma automáticamente la dirección perpendicular a la línea que une los puntos); el ejemplo usa `DOWN` / `UP` / `LEFT` |

No depende de un Mobject y dibuja una llave directamente entre dos puntos, útil para anotar «la distancia entre dos puntos / cierto intervalo»; asimismo, puede etiquetarse con `get_text` / `get_tex`.

#### Ejemplo: horizontal `DOWN`/`UP` + una etiqueta de fórmula + vertical `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— direction=DOWN: debajo de dos puntos horizontales ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # los parámetros "point_1 / point_2 / direction"
        lbl = bb.get_text("distance")   # el método "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: encima del mismo par de puntos ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # el parámetro cambiado a UP
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: usar una fórmula como etiqueta; el mismo objeto puede simplemente recibir una etiqueta ——
        lbl2 = bb2.get_tex(r"\Delta x")   # el método "get_tex"
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— dos puntos verticales + una dirección LEFT ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: ArcBrace —— una llave curva ===============================
```

Qué hace este código: dibuja llaves entre dos puntos azules a izquierda y derecha, una para cada una de tres direcciones.

- Primero debajo (`direction=DOWN`), etiquetada con `get_text("distance")`.
- Luego una encima del mismo par de puntos (`direction=UP`), cambiando a `get_tex(r"\Delta x")`.
- Por último, una a la izquierda de dos puntos dispuestos verticalmente con `direction=LEFT`, etiquetada como `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> Nota: cuando `direction` es `ORIGIN` (el valor por defecto), la llave encuentra por sí sola la dirección «perpendicular a la línea que une los puntos»; pero cuando la línea misma está inclinada, el resultado puede ser menos intuitivo que especificar la dirección, así que para líneas inclinadas es mejor dar `UP`/`DOWN` explícitamente.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | el arco anotado; con `None` usa la **circunferencia unitaria** (la última sección del ejemplo lo demuestra) |
| `direction` | `array-like` | `RIGHT` | la orientación de la llave (el exterior/interior del arco); el ejemplo usa `RIGHT` / `LEFT` |

Una llave curva dibujada a lo largo de un arco, usada para anotar un ángulo/segmento de arco; asimismo, puede etiquetarse con `get_text`.

#### Ejemplo: las dos direcciones `RIGHT`/`LEFT` + un arco personalizado + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.5)   # escribir el título

        # —— añadir una llave a un arco: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # los parámetros "arc / direction"
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: se desplaza al otro lado del arco ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # el parámetro cambiado a LEFT
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— con su propio arco: un arco más grande + una etiqueta ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # el método "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: la circunferencia unitaria por defecto ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # el parámetro "arc=None"
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: tres bloques.

- Se añade una llave a un arco de 90° a la izquierda (`direction=RIGHT`), luego se añade otra con `direction=LEFT` sobre el mismo arco para comparar.
- A la derecha se dibuja otro arco de 90° con una llave, y el ángulo se etiqueta con `get_text("90 deg")`.
- Finalmente no se pasa nada a `arc`, lo que da una llave que abraza la circunferencia unitaria, etiquetada `arc=None (unit circle)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> Nota: el radio de la llave de `ArcBrace` sigue al arco, así que cuanto más corto sea el arco, más plana será la llave; al anotar un ángulo normalmente se pone `direction` en el exterior del arco (el `RIGHT` predeterminado es el que apunta hacia fuera).

---

Véase también: [Ángulos y cuadros de llamada](04-Ángulos-y-cajas-de-anotación-1-ángulos-y-cajas-de-resaltado.md) · [Anotaciones etiquetadas](04b-Ángulos-y-cuadros-de-llamada-2-anotaciones-etiquetadas.md) · [Imágenes y SVG](15-Imágenes-y-SVG.md)
