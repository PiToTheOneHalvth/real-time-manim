# Posicionamiento (avanzado)

Disposición, cuadrículas, envolvimiento y ajuste fino de coordenadas: herramientas de colocación que funcionan mejor en bloque que `next_to`. Todos los métodos siguientes devuelven `self`.

## Parámetros

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `direction` | vector | — | dirección hacia el borde/esquina, **no necesita ser un vector unitario**. **Acepta** direcciones de borde como `UP` / `LEFT` (ajustar a un borde) o direcciones diagonales como `UL` / `DR` (ajustar a una esquina) |
| `buff` | `float` | `0.5` | margen. El desplazamiento real resta `buff * direction`, así que una dirección no unitaria escala el margen por componente |

> **Devuelve**: `self`. Alinea el punto crítico propio en la `direction` dada con `sign(direction) × (frame_x_radius, frame_y_radius)`; `to_edge` / `to_corner` (véase [02-Posicionamiento](02-Posicionamiento.md)) son dos envoltorios sobre él.

#### Ejemplo: `align_on_border` ajustando a un borde y a una esquina

El cuadrado rojo se ajusta al borde superior y el cuadrado azul a la esquina inferior derecha, ambos con un margen de 0.4.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        a = Square(color=RED, side_length=0.9)   # the square on the top edge
        b = Square(color=BLUE, side_length=0.9)   # the square at the bottom-right corner
        a.align_on_border(UP, buff=0.4)   # the critical point snaps to the upper border, margin 0.4
        b.align_on_border(DR, buff=0.4)   # the critical point snaps to the bottom-right corner
        self.add(a, b)   # add them to the scene
        win.play(FadeIn(a), FadeIn(b), run_time=1.2)   # fade in both squares
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: dos cuadrados del mismo tamaño se ajustan cada uno a su propio sitio: el `direction=UP` del cuadrado rojo lleva el punto medio de su borde superior a 0.4 dentro del borde superior del fotograma; el `direction=DR` del cuadrado azul ajusta su esquina inferior derecha al límite en la dirección inferior derecha. Esto es exactamente lo que hacen `to_edge` / `to_corner` por debajo, salvo que aquí la dirección se da de una vez en lugar de repartirse en dos métodos.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> Nota: el detalle de implementación `buff * direction` hace que un vector no unitario (como `UP * 2`) duplique el margen; si usa el vector de dirección solo por su signo, recuerde normalizarlo. En el uso cotidiano, ir directamente a `to_edge` / `to_corner` resulta menos problemático.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | coordenada objetivo (valor absoluto, no un delta) |
| `dim` | `int` | — | **solo** `0`=x, `1`=y, `2`=z (solo en `set_coord`) |
| `direction` | vector | `ORIGIN` | qué punto crítico apunta a esa coordenada: el centro por defecto; `LEFT` significa «fijar la x del borde izquierdo a este valor» |

> **Devuelve**: `self`. `set_x` / `set_y` / `set_z` son `set_coord` con un `dim` fijo. Solo cambia un eje y el otro se queda quieto; resulta práctico junto con `get_x` al escribir updaters.

#### Ejemplo: fijar coordenadas eje a eje con `set_x` / `set_y` / `set_coord`

En tres pasos el cuadrado fija x a -3, y a 1.5, luego usa `set_coord` para fijar x a 2.5; por último `direction=LEFT` respeta solo el borde izquierdo, y el cambio de z se imprime en la consola.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # blue square
        self.add(sq)   # add it to the scene
        win.play(sq.animate.set_x(-3.0), run_time=1.0)   # set_x: x set to -3, y unmoved
        win.play(sq.animate.set_y(1.5), run_time=1.0)   # set_y: y set to 1.5, x unmoved
        win.play(sq.animate.set_coord(2.5, 0), run_time=1.0)   # set_coord: dim=0, i.e. x set to 2.5
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: set the left edge's x to 0 (the center stops at 0.6)
        sq.set_z(0.5)   # set_z: change the z coordinate, invisible in a 2D frame
        print("get_z =", sq.get_z())   # verify z really became 0.5
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: a un cuadrado azul se le «fijan» las coordenadas en tres pasos: `set_x(-3)` mueve solo x, `set_y(1.5)` mueve solo y, `set_coord(2.5, 0)` equivale a `set_x(2.5)`; después `set_x(0.0, direction=LEFT)` lo cambia para apuntar la x del **borde izquierdo** a 0, de modo que el centro del cuadrado queda en 0.6 en lugar de 0. Por último `set_z(0.5)` cambia el eje z —invisible en un fotograma 2D— y la consola imprime `get_z` para verificar que realmente surtió efecto.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> Nota: son **coordenadas absolutas** (`set_x(2)` = x pasa a 2); no las confunda con el desplazamiento relativo de `shift`. `direction` permite apuntar por borde/esquina, práctico para disposiciones como «poner el borde izquierdo sobre la línea guía»; si no se pasa nada, se usa el centro.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `direction` | vector | `RIGHT` | dirección de disposición. **Acepta** `RIGHT` (una fila), `DOWN` (una columna), etc. |
| `buff` | `float` | `0.25` | separación entre vecinos |
| `center` | `bool` | `True` | si mover todo el grupo al origen después; pase `False` para conservar la posición |
| `**kwargs` | `Any` | — | se reenvía a cada `next_to` (p. ej. `aligned_edge=`) |

> **Devuelve**: `self`. Cada hijo se coloca con `next_to` respecto al anterior por turno; la primera opción para disposición en bloque.

#### Ejemplo: `arrange` en fila y en columna, y `center`

Tres cuadrados se alinean primero en una fila centrada, luego animan a una columna (separación 0.6) y finalmente `center=False` los dispone de nuevo en fila en el sitio.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # three squares
        row.arrange(RIGHT, buff=0.35)   # default center=True: center the whole thing
        self.add(row)   # add it to the scene
        win.play(FadeIn(row), run_time=1.0)   # fade in the row
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=1.2)   # change to a column, spacing 0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=1.2)   # center=False: don't recenter
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: tres cuadrados se alinean primero en fila con los parámetros por defecto (`center=True`, la fila se desplaza al centro del fotograma); luego se reproduce `arrange(DOWN, buff=0.6)` y los tres cuadrados se acercan entre sí mientras se convierten en columna; por último `arrange(RIGHT, buff=1.0, center=False)` los dispone otra vez en fila: observe que con `center=False` la fila **no** se recentra, sino que se expande en el sitio, quedándose donde estaba la columna.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> Nota: `arrange` siempre dispone a partir del orden **actual** de los hijos; para fijar el orden, use `sort` antes o dispóngalos en el momento de la construcción (véase [11b-El-resto-de-la-API-poco-frecuente-pero-público](11b-El-resto-de-la-API-poco-frecuente-pero-público.md)). `**kwargs` se reenvía al `next_to` de cada pareja adyacente, así que `aligned_edge=DOWN` y similares pueden alinear toda la fila por el borde inferior.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` o `None` | `None` | número de filas / columnas; dé solo uno y el otro se rellena automáticamente, no dé ninguno y se infiere una forma casi cuadrada; lanza `ValueError` cuando `rows*cols` no puede contener todo |
| `buff` | `float` o tupla `(fila, columna)` | `0.25` | espaciado de celdas; la forma de tupla especifica por separado el espaciado de filas y de columnas |
| `cell_alignment` | vector | `ORIGIN` | alineación de un elemento dentro de su celda |
| `row_alignments` | `str` o `None` | `None` | alineación por fila: `"u"` arriba / `"c"` centro / `"d"` abajo |
| `col_alignments` | `str` o `None` | `None` | alineación por columna: `"l"` izquierda / `"c"` centro / `"r"` derecha |
| `row_heights` | iterable o `None` | `None` | altura por fila; `None` usa el más alto de esa fila |
| `col_widths` | iterable o `None` | `None` | anchura por columna; `None` usa el más ancho de esa columna |
| `flow_order` | `str` | `"rd"` | orden de llenado. **Acepta** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=derecha, l=izquierda, d=abajo, u=arriba) |

> **Devuelve**: `self`. Los hijos se colocan en las celdas de la cuadrícula uno a uno siguiendo el «orden de llenado»; el orden de los colores es el orden de llenado.

#### Ejemplo: cuadrículas con `arrange_in_grid` y `flow_order`

Seis cuadrados de colores distintos se disponen primero en 2×3 (espaciado de filas 0.4, de columnas 0.8), luego animan a 3×2 rellenado por columnas: dónde va cada color es el efecto de `flow_order`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # six colors = the fill order
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # six squares
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 rows 3 cols, row spacing 0.4, column spacing 0.8
        self.add(cells)   # add them to the scene
        win.play(FadeIn(cells), run_time=1.2)   # fade in the grid: red, orange, yellow in the first row
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=1.3)   # 3 rows 2 cols, fill by column
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: seis cuadrados de colores entran en el grupo en el orden «rojo, naranja, amarillo, verde, azul, morado»; el primer `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` rellena por filas con el `flow_order="rd"` por defecto: rojo, naranja y amarillo en la primera fila; el segundo anima a `rows=3, cols=2, flow_order="dr"`, primero por columnas y hacia abajo, de modo que rojo y verde forman una columna, naranja y azul otra, y amarillo y morado otra. Para comprobar el orden de llenado, lo más claro es observar dónde cae cada color.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> Nota:
>
> - `rows*cols` debe contener todos los hijos, o lanza `ValueError` de inmediato.
> - Cuando los elementos difieren de tamaño, ajuste fino con `row_heights` / `col_widths` o `cell_alignment`, ya que de lo contrario las celdas se dimensionan por el elemento más grande.
> - Cuando `buff` es una tupla, es «(espaciado de filas, espaciado de columnas)»; no lo interprete como `(columna, fila)`.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objetivo a envolver / al que referirse |
| `dim_to_match` | `int` | `0` | qué dimensión igualar: `0` anchura, `1` altura, `2` profundidad |
| `stretch` | `bool` | `False` | `False` escala uniformemente para igualar; `True` estira anchura y altura de forma independiente (distorsiona) |
| `buff` | `float` | `0.25` | margen de envolvimiento (solo `surround`) |

> **Devuelve**: `self`. `surround` hace que self envuelva al objetivo (mismo centro, dimensionado al objetivo más el margen a lo largo de `dim_to_match`); `replace` hace que self tenga el mismo tamaño y centro que el objetivo (a menudo se usa como panel de fondo).

#### Ejemplo: `surround` a un marco y `replace` a un panel de fondo

Un texto es envuelto primero por un marco rojo con `surround`, luego un cuadrado azul se estira con `replace` hasta convertirse en un fondo translúcido del mismo tamaño.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        txt = Text("target", font_size=36, color=YELLOW)   # the text being enclosed
        self.add(txt)   # add it to the scene
        frame = Rectangle(color=RED)   # an empty rectangle
        frame.surround(txt, buff=0.25)   # surround: enclose the text by width, margin 0.25
        self.add(frame)   # add it to the scene
        win.play(FadeIn(frame), run_time=1.0)   # fade in the frame
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # a small square
        panel.replace(txt, stretch=True)   # replace: same center, width and height stretched independently to match the text
        self.add(panel)   # add it to the scene
        win.play(FadeIn(panel), run_time=1.0)   # fade in the backing
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: después de que el texto amarillo `target` aparezca en pantalla, un rectángulo rojo vacío `surround(txt, buff=0.25)` se convierte en un marco que envuelve el texto (igualando por anchura, con escalado uniforme por defecto); luego a un pequeño cuadrado azul `replace(txt, stretch=True)` se le estiran la anchura y la altura **por separado** para igualar la caja envolvente del texto, coincidiendo los centros, y se convierte en un fondo translúcido detrás del texto. Ambos métodos «usan a otro como regla para medirse a sí mismos».

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> Nota:
>
> - Con `stretch=False` (lo predeterminado) el escalado es uniforme, así que hacer `surround` a un texto ancho y plano da una caja mucho más alta que el texto; para un ajuste ceñido use `stretch=True` (la caja se distorsiona) o ajuste con `dim_to_match=0` más `buff`.
> - `replace` no tiene `buff`; para un panel de fondo un poco más grande, haga `replace` primero y luego `stretch_to_fit_width(width + 2*buff)`.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start` | punto | — | coordenada de inicio objetivo |
| `end` | punto | — | coordenada de fin objetivo |

> **Devuelve**: `self`. Internamente hace una tripleta de «escalar por longitud + rotar por el ángulo incluido + trasladar» para fijar el inicio y el fin propios **exactamente** sobre los dos puntos. Para una trayectoria cerrada (start=end, como `Circle`) solo traslada a `start` y emite una advertencia: no hay dirección que igualar.

#### Ejemplo: fijando ambos extremos con `put_start_and_end_on`

Los dos extremos de una línea horizontal se fijan exactamente sobre dos puntos rojos (escala + rotación + traslación en una sola llamada).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # initially: a horizontal line of length 4
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # target start
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # target end
        self.add(line, p1, p2)   # add them to the scene
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=1.3)   # scale + rotate + translate to pin both ends to the two points
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: una línea azul horizontal de longitud 4, con dos puntos rojos que marcan el inicio y el fin objetivo. `put_start_and_end_on(p1, p2)` hace tres cosas en una sola llamada: escala uniformemente por «longitud objetivo / longitud actual», rota alrededor del inicio hacia la dirección objetivo y luego traslada para que el inicio caiga sobre p1; al terminar la animación, los dos extremos de la línea quedan exactamente sobre los dos puntos rojos.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> Nota: el orden es «escalar respecto al inicio → rotar respecto al inicio → trasladar», lo que resulta más eficaz para objetos **tipo trayectoria** (`Line`, `Arrow`, `Arc`); una trayectoria cerrada como `Circle` tiene `get_start()==get_end()`, así que solo traslada e imprime una advertencia `put_start_and_end_on has been called on a closed loop`; para redimensionar un círculo use `scale` / `surround`.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | se reenvía al `to_edge` interno (p. ej. `buff=`); `is_off_screen` no toma argumentos |

> **Devuelve**: `shift_onto_screen` devuelve `self`, `is_off_screen` devuelve `bool`. El primero solo recupera los bordes **fuera del fotograma** (los lados ya visibles no se tocan); el segundo es `True` solo cuando el objeto está **completamente** fuera del fotograma: cualquier franja visible cuenta como `False`.

#### Ejemplo: recuperarlo en pantalla junto con la comprobación

El cuadrado se mueve primero muy fuera del fotograma (`is_off_screen=True`), `shift_onto_screen` lo recupera dentro del borde izquierdo, y el resultado de la comprobación se imprime de nuevo.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        sq = Square(color=RED, side_length=1.2)   # red square
        sq.shift(LEFT * 12)   # move it far off-frame
        print("is_off_screen =", sq.is_off_screen())   # True: fully off-frame
        self.add(sq)   # add it to the scene
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=1.3)   # pull it back on screen, margin 0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: el cuadrado rojo es lanzado primero fuera del fotograma con `shift(LEFT * 12)` (en este punto se imprime `is_off_screen = True` y no se ve nada en pantalla); al reproducir `shift_onto_screen(buff=0.5)` se desliza de vuelta a la pantalla: este método mueve solo los bordes fuera de los límites, así que el cuadrado se detiene con un margen de 0.5 respecto al borde izquierdo en lugar de saltar al centro; tras traerlo de vuelta, se imprime de nuevo `is_off_screen = False`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> Nota:
>
> - `shift_onto_screen` no garantiza «centrado» ni «totalmente visible»: recupera borde a borde **mediante los puntos medios de los bordes**, así que un objeto desmesurado puede seguir teniendo sus cuatro lados fuera del fotograma tras la recuperación.
> - `is_off_screen` se basa igualmente en los cuatro bordes de la caja envolvente.
> - También ellos se refieren al fotograma (`config`), no al visor de la cámara.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | multiplicador de espaciado: `>1` separa, `<1` aprieta |
| `**kwargs` | `Any` | — | se reenvía al `scale` interno (p. ej. `about_point=` fija el pivote de la separación) |

> **Devuelve**: `self`. La implementación es «escalar todo el grupo por `factor` + escalar cada hijo por `1/factor`»: las **posiciones** de los hijos se amplían mientras que sus **tamaños** se cancelan, así que solo cambia el espaciado, no el tamaño.

#### Ejemplo: separar y apretar con `space_out_submobjects`

Tres cuadrados casi en contacto se separan primero 1.8× (tamaño sin cambios) y luego se aprietan de vuelta 0.5×.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # three squares
        g.arrange(RIGHT, buff=0.05)   # almost touching
        self.add(g)   # add it to the scene
        win.play(g.animate.space_out_submobjects(1.8), run_time=1.2)   # factor>1: only the spacing spreads, the squares don't grow
        win.play(g.animate.space_out_submobjects(0.5), run_time=1.2)   # factor<1: tighten
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: tres cuadrados azules contiguos reproducen primero `space_out_submobjects(1.8)`: tomando el centro de todo el grupo como pivote, las **posiciones** de los hijos se amplían 1.8× mientras que sus **tamaños** se cancelan exactamente, de modo que los cuadrados se separan sin crecer; después `factor=0.5` los aprieta de vuelta. Para usar una esquina como pivote de la separación, pase `about_point=` y se reenviará al `scale` interno.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> Nota: la implementación escala primero todo el grupo y luego escala cada hijo de vuelta, así que la **disposición relativa** entre los hijos se escala uniformemente por `factor`: separar una fila también escala la dirección de la columna; además, el escalado propio del hijo solo se cancela si ambos escalados usan el mismo pivote, así que vigile el resultado si añade argumentos de escala distintos de `about_point`.

---

Véase también: [Posicionamiento](02-Posicionamiento.md) · [Scaling, Rotation and Stretching](04-Escalado-rotación-y-estiramiento.md)
