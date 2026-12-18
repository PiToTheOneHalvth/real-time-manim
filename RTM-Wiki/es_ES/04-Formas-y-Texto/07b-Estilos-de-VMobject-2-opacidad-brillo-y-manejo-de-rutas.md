# Estilos de VMobject (2): opacidad, brillo y manejo de rutas

Continuando desde [Estilos de VMobject (1)](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md): los métodos de estilo restantes de `VMobject`: opacidad, gradientes de brillo, suavizado/recorte de rutas, estilos de extremos de línea, etc. Cada método tiene un ejemplo, y cada ejemplo cambia una vez todos los **parámetros modificables** de ese método.

## Parámetros

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `opacity` | `float` | obligatorio | 0 a 1. **Acepta** cualquier número de 0 a 1; cambia el relleno y el trazo al mismo tiempo (el ejemplo compara 0.25 / 0.6 / 1.0) |
| `family` | `bool` | `True` | si se deben cambiar también los submobjects. Con `True`, el contenedor y sus submobjects bajan todos; con `False`, solo cambia el contenedor y los submobjects conservan su propia opacidad (el ejemplo compara ambos lado a lado) |

#### Ejemplo: tres niveles de opacidad + los dos valores de `family`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— tres niveles de opacidad: 0.25 / 0.6 / 1.0 (1.0 si no se llama) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # el parámetro "opacity": el relleno y el trazo cambian juntos
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # dibujar uno a uno + leyenda

        # —— family: en el mismo VGroup, True cambia también los submobjects, False cambia solo el contenedor ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # el parámetro "family=True": el contenedor y los submobjects bajan juntos
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # ambos submobjects se desvanecen

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # el parámetro "family=False": solo cambia el contenedor
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # los submobjects conservan su propio 0.9
        win.play(Wait(1.6))   # mantener para comparar los dos grupos
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: set_sheen / set_sheen_direction —— el gradiente de brillo =======
```

Qué hace este código: los tres cuadrados de la primera fila reciben `opacity` 0.25 / 0.6 / 1.0, así que cuanto más a la derecha, más sólidos.

Los dos `VGroup` de abajo (un cuadrado + un círculo) usan ambos 0.3, y la única diferencia es `family`: a la izquierda, `True` desvanece también los submobjects; a la derecha, `False` cambia solo el contenedor, y los dos submobjects conservan su propio 0.9, así que siguen viéndose sólidos.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> Nota: `set_opacity` cambia el relleno y el trazo **al mismo tiempo**, que es lo que lo distingue de `set_fill(BLUE, 0.3)`. En un objeto hoja, `family` no marca ninguna diferencia visible; solo en un contenedor (`VGroup`/`Text`) se pueden distinguir los dos valores.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `factor` | `float` | obligatorio | intensidad del brillo. 0 lo desactiva (vuelve a un color plano); 0.2 a 1.5 es el rango habitual; el ejemplo usa 0.0 / 0.6 / 1.5 |
| `direction` | `array-like \| None` | `None` | dirección del gradiente; si se omite, reutiliza el `sheen_direction` existente del objeto; el ejemplo usa `UP` / `RIGHT` una vez cada uno |
| `family` | `bool` | `True` | si se aplica a los submobjects |
| `set_sheen_direction(direction, family=True)` | método | — | cambiar solo la dirección, reutilizando el último `factor` para la intensidad (el ejemplo llama primero a `set_sheen(1.0, UP)` y luego cambia la dirección a `DOWN`) |

#### Ejemplo: tres niveles de intensidad + dos direcciones + cambiar la dirección por separado

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— tres niveles de factor ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # los parámetros "factor / direction=UP"
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 lo desactiva / 0.6 / 1.5

        # —— dirección cambiada a RIGHT, así el brillo va de izquierda a derecha ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # el parámetro "direction=RIGHT"
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: cambiar solo la dirección, reutilizando el último factor para la intensidad ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # usar UP primero
        sq3.set_sheen_direction(DOWN)   # luego cambiar solo la dirección (family tiene True por defecto)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # mantener para ver la dirección del gradiente
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: make_smooth —— convertir una polilínea en una curva suave ======
```

Qué hace este código: los tres cuadrados azules de arriba solo difieren en `factor`: 0 es un color plano, 0.6 tiene un brillo tenue y 1.5 se convierte casi en un gradiente de blanco a azul.

Los dos de abajo demuestran la dirección por sí solos: el cuadrado turquesa con `direction=RIGHT` se convierte en un gradiente de izquierda a derecha; el cuadrado púrpura llama primero a `set_sheen(1.0, UP)` y luego invierte la dirección con `set_sheen_direction(DOWN)`, sin volver a pasar la intensidad.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> Nota: el brillo es un gradiente del **relleno**; el trazo no participa. `direction` da la orientación del gradiente (el resaltado está en el extremo **opuesto**), así que `UP` se ve como "brillante arriba, oscuro hacia abajo". También se pueden dibujar gradientes personalizados de varios stops (el motor toma el primer y el último stop y ejecuta un gradiente lineal nativo).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

Sin parámetros; se llama directamente sobre un objeto. Convierte los puntos de esquina de la ruta actual en anclas suaves (equivalente a `change_anchor_mode("smooth")`), para "convertir una polilínea en una curva".

#### Ejemplo: la misma polilínea, sin tocar y suavizada, lado a lado

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # los vértices de la polilínea
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # sin tocar (con esquinas)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # la copia que se va a suavizar
        smoothed.make_smooth()   # convertir los puntos de esquina en anclas suaves: la polilínea se convierte en una curva
        raw.shift(DOWN * 1.4)   # arriba: sin tocar
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # mirar primero la polilínea
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # luego la misma ruta después del suavizado
        win.play(Wait(1.6))   # mantener para comparar
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: make_jagged —— convertir una curva suave de nuevo en una polilínea ===
```

Qué hace este código: el mismo conjunto de vértices se dibuja dos veces: el gris conserva sus esquinas y el verde llama a `make_smooth()`. Las dos rutas se dibujan una tras otra, y la verde se abomba en arcos en cada esquina original: eso es "convertir una polilínea en una curva"; el número y la posición de los vértices no cambian, y solo difiere el modo de anclaje.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> Nota: `make_smooth()` cambia el objeto **en el sitio** (devuelve `self`, por lo que se puede encadenar); para conservar la polilínea original, haga `poly.copy().make_smooth()`.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

Sin parámetros. Es la operación inversa de `make_smooth()`: convierte las anclas suaves de nuevo en esquinas (equivalente a `change_anchor_mode("jagged")`).

#### Ejemplo: el mismo círculo, sin tocar y en su "versión de polilínea"

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # un círculo es suave de por sí
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # convertir las anclas suaves de nuevo en esquinas: el círculo se convierte en un polígono
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # mirar primero el círculo
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # luego el "círculo de polilínea" del mismo radio
        win.play(Wait(1.6))   # mantener para comparar
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: pointwise_become_partial —— recortar un tramo a lo largo de una ruta ===
```

Qué hace este código: dos círculos del mismo radio; después de que el de la derecha llama a `make_jagged()`, su contorno se convierte en un polígono (el número de puntos no cambia y los segmentos ya no hacen transiciones suaves), lo que muestra de inmediato que cambia el modo de anclaje sobre el mismo conjunto de puntos en lugar de reconstruir realmente un polígono.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> Nota: después de `make_jagged`, el objeto sigue siendo un VMobject y todavía se puede rellenar; solo su contorno ya no es una curva; para restaurar la curva, llame de nuevo a `make_smooth()`.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obligatorio | el objeto de origen (se lee su ruta) |
| `a` | `float` | obligatorio | proporción inicial de 0 a 1 (a lo largo de la ruta) |
| `b` | `float` | obligatorio | proporción final de 0 a 1; `[0, 1]` es la ruta completa |

#### Ejemplo: cuatro segmentos de un cuarto + la ruta completa

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— el mismo círculo, recortando un tramo [a, b] cada vez, cuatro veces ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # los parámetros "a / b"
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # el objeto de origen
            part = Circle(radius=0.9)   # el objeto que recibe el resultado recortado
            part.pointwise_become_partial(src, a, b)   # los parámetros "vmobject / a / b"
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # cuatro arcos de un cuarto

        # —— [0, 1] es la ruta completa (la misma longitud que el objeto de origen) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: la ruta completa
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 6: get_stroke_width —— leer el ancho de trazo actual =======
```

Qué hace este código: un círculo del mismo radio es el origen, y cuatro "objetos receptores" llaman cada uno a `pointwise_become_partial(src, a, b)`, así que cada uno obtiene solo un arco de un cuarto, con su propio `[a, b]` en la leyenda. El último, `[0, 1]`, obtiene la ruta completa, con una longitud de arco idéntica a la del objeto de origen: este es el método subyacente a efectos de "revelar solo un tramo" como `ShowPassingFlash`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> Nota: `a > b` no lanza una excepción, pero lo que se obtiene es una ruta invertida (vacía / hacia atrás); `a == b` degenera en un punto. Cuando se hace realmente un efecto de barrido, normalmente se mantiene fijo `b - a` y se desliza esa ventana.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` lee el ancho de trazo actual; `True` lee el ancho de trazo de fondo (0 si nunca se ha establecido) |

Devuelve un `float`.

#### Ejemplo: leer el ancho de trazo → cambiarlo → leerlo de nuevo

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # el ancho de trazo inicial es 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # la lectura es 4.0

        ln.set_stroke(width=14)   # cambiar el ancho de trazo
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # la línea se engrosa
        win.play(FadeIn(info), run_time=0.8)   # la lectura pasa a 14.0

        # —— background=True: lee el "ancho de trazo de fondo" (0 por defecto, y 0 si nunca se ha establecido) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # el parámetro "background=True"
        win.play(Wait(1.6))   # mantener para ver las lecturas
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 7: set_cap_style —— los tres estilos de extremo de línea ============
```

Qué hace este código: primero se dibuja una línea con `stroke_width=4` y la lectura de `get_stroke_width()` se coloca en la leyenda (4.0); luego `set_stroke(width=14)` engrosa la línea y la misma lectura pasa a 14.0; la última línea muestra la lectura de `background=True`: ese es el canal de "trazo de fondo", que este objeto nunca ha establecido, así que es 0.0.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> Nota: la lectura es exactamente el valor que dio en la construcción / en `set_stroke` (no cambia con `scale()`), así que cuando la use para compensar el ancho de trazo debe multiplicar usted mismo por el factor de escala.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | obligatorio | el estilo de extremo de línea. Los valores aceptados son `CapStyleType.ROUND` (redondo) / `BUTT` (plano, se detiene exactamente en el punto final) / `SQUARE` (cuadrado, se extiende medio ancho de trazo más allá de cada extremo) / `AUTO` (sigue el valor predeterminado del trazo) |

#### Ejemplo: tres estilos de extremo, solo visibles en una línea gruesa

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        from manim import CapStyleType   # el enum de los tres estilos de extremo
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # el parámetro "cap_style"
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # solo una línea gruesa hace visibles los extremos
            ln.set_cap_style(style)   # el parámetro "cap_style=CapStyleType.%s" % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # los tres extremos aparecen por turnos
        win.play(Wait(1.6))   # mantener para comparar
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 8: change_anchor_mode —— los dos modos, smooth / jagged ======
```

Qué hace este código: tres líneas de la misma longitud y grosor (`stroke_width=40`) se configuran como `ROUND` / `BUTT` / `SQUARE` de arriba abajo: el extremo redondo se abomba en un semicírculo en ambos extremos, el plano se detiene exactamente en el punto final, y el cuadrado se extiende medio ancho de trazo más allá de cada lado (por eso parece el más largo). Con una línea fina estos tres son casi indistinguibles, así que se necesita una línea gruesa para demostrarlos.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> Nota: es una propiedad del **trazo** y solo afecta a los dos extremos de una ruta abierta; una ruta cerrada (un círculo, un rectángulo) no tiene extremos, así que establecerlo no marca ninguna diferencia visible.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mode` | `str` | obligatorio | solo acepta los dos valores `"smooth"` (suave) y `"jagged"` (esquina), que son exactamente el interruptor subyacente de `make_smooth`/`make_jagged` |

#### Ejemplo: el mismo conjunto de vértices en modo suave y en modo esquina

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # el parámetro "mode="smooth""
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # el parámetro "mode="jagged""
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # el modo suave
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # el modo esquina
        win.play(Wait(1.6))   # mantener para comparar
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 9: apply_function —— deformación personalizada y el punto de referencia ===
```

Qué hace este código: el mismo conjunto de vértices se dibuja dos veces, uno con `change_anchor_mode("smooth")` y otro con `"jagged"`, los dos modos uno encima del otro: el verde es curvo en las esquinas y el naranja tiene esquinas duras; `make_smooth()` / `make_jagged()` son solo envoltorios de estos dos valores.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> Nota: `mode` solo acepta las dos cadenas `"smooth"`/`"jagged"` (el `"corners"` que aparece en documentación antigua es incorrecto y lanza `ValueError`).

### `VMobject.apply_function` (`about_point` / `about_edge` no tienen efecto en la implementación original)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `callable` | obligatorio | una función que toma un punto y devuelve un punto nuevo; **acepta** cualquier mapeo por punto (el ejemplo da cuatro: una onda, una escala, una escala + traslación, y un aplanado solo en y) |
| `about_point` | `array-like \| None` | `None` | **no cuente con él**: el `apply_function` de ManimCE 0.21 no lee este parámetro: pasarlo o no da exactamente el mismo resultado (en las pruebas, las cuatro variantes terminan centradas en el mismo lugar), mientras que RTM transforma respecto al punto de referencia, así que **los dos motores dibujan de forma distinta**, y por eso el ejemplo no lo demuestra |
| `about_edge` | `array-like \| None` | `None` | igual que el anterior (también se ignora en la implementación original) |

#### Ejemplo: cuatro mapeos por punto

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— distorsión por punto: una onda senoidal que cambia x ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # el parámetro "function": cambiar x punto por punto
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # el parámetro "function"
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # el cuadrado se retuerce en un borde ondulado

        # —— escalar todo: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # el parámetro "function": una escala uniforme
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # todo el cuadrado se agranda

        # —— escala + traslación: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # el parámetro "function": escalar y luego desplazar todo hacia arriba
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # reducido y movido hacia arriba

        # —— cambiar solo una coordenada: aplanar y ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # el parámetro "function": aplanar solo y
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # el cuadrado se aplana
        win.play(Wait(1.6))   # mantener para comparar
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: a cada uno de los cuatro cuadrados se le da una `function`.

- La onda senoidal retuerce los bordes verticales en una onda;
- `p * 1.5` escala todo;
- `p * 0.8 + UP * 0.4` lo reduce y lo mueve hacia arriba;
- `p * [1, 0.5, 1]` aplana solo y a la mitad.

Las cuatro escriben las nuevas coordenadas punto por punto, así que el cuadrado se deforma de verdad (no es una traslación de todo el objeto), y `function` debe devolver tres números `[x, y, z]`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> Nota: `function` recibe **coordenadas absolutas** (no coordenadas relativas al centro del objeto), así que `p * 1.5` empuja el objeto lejos del origen; para escalarlo en el sitio debe escribir usted mismo `center + (p - center) * 1.5` (calcule `center` primero y guárdelo en una variable).

---

Véase también: [Estilos de VMobject (1)](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md) · [Formas básicas](01-Formas-básicas-1-arcos-círculos-y-puntos.md) · [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md)
