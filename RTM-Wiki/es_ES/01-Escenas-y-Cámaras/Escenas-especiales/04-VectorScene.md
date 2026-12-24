# VectorScene

Una escena didáctica de álgebra lineal para dibujar vectores, escribir coordenadas y etiquetar vectores base sobre un plano con recta numérica; para el juego de transformación de la cuadrícula véase [LinearTransformationScene](05-LinearTransformationScene.md). En RTM funciona cada método que tenga una animación reproducible.

Antes, una precondición general: el plano que devuelve `add_plane()` **no** se cuelga automáticamente en `self.plane`, mientras que `get_vector` / `add_vector` necesitan leer `self.plane`.

Por eso, cada `add_plane` de los ejemplos va seguido de inmediato de `self.plane = plane` para colgarlo a mano, y su propio código debería hacer lo mismo.

## Parámetros

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | grosor de trazo de los vectores base (los `i_hat` / `j_hat` que construye `get_basis_vectors`); **acepta** números positivos, los ejemplos contrastan `6.0` y `2.0`, cuanto menor, más fino |
| `**kwargs` | `Any` | — | se reenvía a `Scene.__init__` (`random_seed` y demás, véase [Scene Basics](../Escenas/01-Conceptos-básicos-de-Scene.md)) |

> **Devuelve**: nada (construye una instancia).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | con `True` reproduce la entrada de dibujado de la cuadrícula / de los ejes con `Create` (internamente usa `self.play`, así que en RTM asigne primero `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | solo `add_axes`: color de los ejes, **acepta** cualquier color |
| `**kwargs` | `Any` | — | solo `add_plane`: se reenvía a `NumberPlane` (por ejemplo `x_range`, `y_range`) |

> **Devuelve**: `add_plane` devuelve un `NumberPlane` (recuerde hacer `self.plane = ...` a mano), `add_axes` devuelve `Axes`.

#### Ejemplo: cambio de los parámetros del constructor y de `add_plane`

La misma escena ejecutada dos veces cambiando solo el parámetro de constructor `basis_vector_stroke_width`: primero se hace `Create` de la cuadrícula, luego se pasa a dibujar ejes y, por último, se ponen en pantalla los vectores base para ver la diferencia de grosor de trazo.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # las subclases lo bajan para ver los vectores base más finos
    TAG = ""       # las subclases rellenan el número del grosor de trazo para el título

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # pasa "basis_vector_stroke_width" a VectorScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # add_plane / add_axes llaman internamente a self.play, así que conéctelo antes a la ventana
        cap = Text("", font_size=28, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(cap)   # lo añade a la escena

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # dibuja el plano de cuadrícula con Create
        self.plane = plane   # get_vector / add_vector leen self.plane, así que cuélguelo a mano
        win.play(Wait(1.2))   # pausa de 1.2 s

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # retira la cuadrícula
        self.add_axes(animate=True, color=WHITE)   # dibuja los ejes con Create
        win.play(Wait(0.9))   # pausa de 0.9 s

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # pone i_hat / j_hat en pantalla, con el grosor del constructor
        win.play(Wait(1.6))   # pausa de 1.6 s y fin
        win.close()   # cierra la ventana RTM




```

Qué hace este código: el primer clip (grosor de trazo 6.0) usa `add_plane(animate=True)` para hacer `Create` de la cuadrícula y la cuelga en `self.plane` a mano; después, tras retirar la cuadrícula, dibuja los ejes con `add_axes(animate=True, color=WHITE)` y por último pone en pantalla los `i_hat`/`j_hat` por defecto — el grosor de los vectores base es el parámetro del constructor. El segundo clip es palabra por palabra igual salvo que el grosor de trazo es `2.0`, y ambos clips se unen en un solo vídeo para compararlos.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> Nota: no olvide `self.plane = plane` (`get_vector` / `add_vector` / `label_vector` lo leen todos). Después de que `add_axes` dibuje los ejes, el ejemplo hace deliberadamente `self.remove(plane)` antes de dibujarlos, para que los dos pasos no se solapen en el fotograma. `basis_vector_stroke_width` solo afecta a `get_basis_vectors()` (y a los vectores base que se ponen automáticamente en pantalla al iniciar la escena), no al grosor de trazo de los ejes.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | el vector: una lista de coordenadas `[2, 1]` o un objeto `Arrow` ya hecho |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | color del vector, **acepta** cualquier color |
| `animate` | `bool` | `True` | si entra con `GrowArrow` (internamente usa `self.play`, así que en RTM asigne primero `self.play = win.play`) |
| `numerical_vector` | `Vector3DLike` | — | solo `get_vector`: construye un `Arrow` a partir de coordenadas |
| `**kwargs` | `Any` | — | se reenvía a `Arrow` / a la animación |

> **Devuelve**: ambos devuelven un `Arrow`; `add_vector` lo añade a la escena y lo registra en `moving_vectors`, mientras que `get_vector` **solo lo construye y no lo añade** — cuándo hacer `self.add` es cosa suya.

#### Ejemplo: cambio de `add_vector` / `get_vector`

Sobre una misma cuadrícula: `add_vector` añade un vector amarillo que entra automáticamente, mientras que `get_vector` construye otro que usted añade a mano con `self.add`.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # add_vector llama internamente a self.play, así que conéctelo antes a la ventana
        cap = Text("", font_size=28, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(cap)   # lo añade a la escena
        plane = self.add_plane(animate=False)   # pone la cuadrícula en pantalla directamente
        self.plane = plane   # get_vector / add_vector leen self.plane, así que cuélguelo a mano

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # construye el vector a partir de coordenadas y lo hace entrar con GrowArrow
        win.play(Wait(1.5))   # pausa de 1.5 s

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # solo construye el Arrow: no se añade a la escena ni se registra
        self.add(arrow)   # decida usted mismo cuándo añadirlo
        win.play(Wait(1.6))   # pausa de 1.6 s y fin
        win.close()   # cierra la ventana RTM
```

Qué hace este código: tras poner la cuadrícula en pantalla y colgarla en `self.plane`, llama primero a `add_vector([2, 1], animate=True)` — construye una flecha amarilla a partir de las coordenadas y la hace crecer con `GrowArrow`; luego `get_vector([-2, 1])` solo construye un objeto flecha blanco, y en la escena no cambia nada hasta que se llama a mano a `self.add(arrow)`, momento en que aparece. Al final quedan dos vectores uno al lado del otro en un mismo fotograma, mostrando directamente la diferencia entre ambos métodos en cuanto a "¿añade?, ¿reproduce?".

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> Nota: el `animate` de `add_vector` es `True` por defecto (`get_vector` no reproduce animación alguna); para "construir primero y poner en pantalla después" use `get_vector` + su propio `self.add`. `color` solo surte efecto cuando pasa coordenadas (en lugar de un `Arrow` ya hecho). Ambos métodos leen `self.plane`, así que no olvide colgarlo a mano.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | el vector al que etiquetar / para el que escribir coordenadas (un `Arrow` que ya está en la escena) |
| `label` | `ManimTextLabel \| str` | — | contenido de la etiqueta; **un solo carácter se compone como letra con flecha** (la `v` del ejemplo), varios caracteres se maquetan horizontalmente como de costumbre |
| `animate` | `bool` | `True` | solo `label_vector`: si entra con `Write` (internamente usa `self.play`, así que en RTM asigne primero `self.play = win.play`) |
| `at_tip` | `bool` | `False` | solo `get_vector_label`: coloca la etiqueta en la punta de la flecha |
| `direction` | `str` | `"left"` | solo `get_vector_label`: de qué lado del vector colocarla, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | solo `get_vector_label`: si inclinarla siguiendo la dirección del vector |
| `color` | `ParsableManimColor \| None` | `None` (sigue al vector) | solo `get_vector_label`: color de la etiqueta |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | solo `get_vector_label`: escala de la etiqueta, el ejemplo usa `1.0` |
| `**kwargs` | `Any` | — | se reenvía a `Matrix` / a la creación de la etiqueta / a la animación |

> **Devuelve**: `write_vector_coordinates` devuelve una `Matrix` (una matriz columna, que además se añade a la capa de primer plano); `label_vector` / `get_vector_label` devuelven un mobject de etiqueta — el primero reproduce una animación y la registra, el segundo **solo la construye**, así que haga usted mismo el `self.add`.

#### Ejemplo: cambio de `write_vector_coordinates` / `label_vector`

Un mismo vector protagoniza tres acciones sucesivas: escribir la matriz columna `[2, 1]`, poner una etiqueta con `label_vector` (un solo carácter compuesto como letra con flecha) y construir otra etiqueta en la punta con `get_vector_label` y añadirla a mano.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # varios métodos siguientes llaman internamente a self.play, así que conéctelo antes a la ventana
        cap = Text("", font_size=28, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(cap)   # lo añade a la escena
        plane = self.add_plane(animate=False)   # pone la cuadrícula en pantalla directamente
        self.plane = plane   # add_vector lee self.plane, así que cuélguelo a mano
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # primero necesita un objeto vector

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # escribe la matriz columna [2, 1] y la registra en la capa de primer plano
        win.play(Wait(1.5))   # pausa de 1.5 s

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # escribe con Write una etiqueta junto al vector; un solo carácter se compone como la letra con flecha v
        win.play(Wait(1.5))   # pausa de 1.5 s

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # solo construye la etiqueta, no reproduce animación; aquí están todos los parámetros
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # añádala usted mismo a la escena
        win.play(Wait(1.6))   # pausa de 1.6 s y fin
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero añade un vector amarillo `[2, 1]` y luego trae tres anotaciones sucesivas.

- (1) `write_vector_coordinates(v)` escribe la matriz columna `★[2, 1]` junto al vector
- (2) `label_vector(v, "v")` usa `Write` para escribir una etiqueta junto al vector, y el único carácter `v` se compone como letra con flecha
- (3) `get_vector_label(v, "w", at_tip=True, ...)` solo construye una `w` verde en la punta de la flecha, que aparece cuando usted la añade a mano con `self.add`

Las tres anotaciones acaban compartiendo la pantalla.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> Nota: `label_vector` reproduce una animación (`animate=True` por defecto), así que en RTM escriba primero `self.play = win.play`; `get_vector_label` no reproduce animación y es un "constructor", así que no olvide el `self.add`. La composición como letra con flecha de un `label` de un solo carácter es una regla de composición tipográfica heredada de upstream, no un problema de renderizado.
>
> `at_tip=True` coloca la etiqueta en la punta de la flecha — si además hay una matriz cerca, ambas quedan bastante próximas, así que para separarlas use el valor por defecto `at_tip=False` + `direction="left"`.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (es decir, `GREEN_C`) | el color de `î`; **acepta** cualquier color, el ejemplo cambia al `GREEN` estándar (solo un tono más profundo, una diferencia sutil en el fotograma) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (es decir, `RED_C`) | el color de `ĵ`; el ejemplo cambia a `RED` |
| `**kwargs` | `Any` | — | solo `get_basis_vector_labels`: se reenvía a la creación de la etiqueta |

> **Devuelve**: ambos devuelven un `VGroup` (solo lo construyen y no lo añaden a la escena, así que haga usted mismo el `self.add`); el grosor de trazo lo decide el parámetro de constructor `basis_vector_stroke_width`.

#### Ejemplo: cambio de `get_basis_vectors`

En una misma pantalla, primero los vectores base + etiquetas en los colores por defecto (`X_COLOR` / `Y_COLOR`) y luego cambiados a `GREEN` / `RED` para comparar.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        cap = Text("", font_size=28, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(cap)   # lo añade a la escena
        plane = self.add_plane(animate=False)   # pone la cuadrícula en pantalla directamente
        self.plane = plane   # no tiene nada que ver con los vectores, es solo un fondo

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # por defecto: i_hat verde (X_COLOR), j_hat rojo (Y_COLOR)
        labels = self.get_basis_vector_labels()   # las etiquetas MathTex para i_hat / j_hat
        self.add(basis, labels)   # los añade juntos a la escena
        win.play(Wait(1.6))   # pausa de 1.6 s

        self.remove(basis, labels)   # retira los vectores base de color por defecto
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # cambia al GREEN / RED estándar de manim (distintos de los valores por defecto)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # reutiliza las etiquetas, solo han cambiado los colores
        win.play(Wait(1.6))   # pausa de 1.6 s y fin
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero llama a `get_basis_vectors()` para obtener los `î`/`ĵ` en sus colores por defecto (`GREEN_C`/`RED_C` respectivamente) y los pone en pantalla junto con las etiquetas `MathTex` de `get_basis_vector_labels()`; 0.9 segundos después los retira y cambia a la versión con `GREEN`/`RED` pasados explícitamente (reutilizando las etiquetas), y observa otros 0.9 segundos.

Los dos pasos de color se diferencian en un solo tono, así que la comparación es sutil a la vista — para una diferencia claramente visible basta con pasar colores propios (por ejemplo `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> Nota: los valores por defecto son `X_COLOR = GREEN_C` y `Y_COLOR = RED_C`, a solo un tono de `GREEN`/`RED`, por lo que los dos clips se ven casi iguales — cambie a colores muy contrastados para una diferencia obvia. Ambos métodos solo construyen y no añaden a la escena. Las etiquetas son `MathTex` (renderizadas mediante la ruta de conversión a Typst de RTM), y el grosor de trazo lo gobierna únicamente `basis_vector_stroke_width`.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | las coordenadas que se van a descomponer, por ejemplo `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | muestra las etiquetas redondeadas a enteros (`-1` en lugar de `-1.0`); **acepta** `False` para ver etiquetas decimales |
| `clean_up` | `bool` | `True` | restaura la escena después (las líneas de descomposición y la matriz se van automáticamente) |

> **Devuelve**: la terna `(matrix, x line, y line)` (el método reproduce la animación él mismo, así que en RTM asigne primero `self.play = win.play`; este método no acepta `run_time`, su ritmo está fijado en unos 6 segundos por llamada).

#### Ejemplo: cambio de `vector_to_coords`

Una escena que descompone dos veces seguidas: el vector entero `[-1, 2]` (`integer_labels=True`) y el vector decimal `[1.5, -1]` (`integer_labels=False`).

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # vector_to_coords llama internamente a self.play, así que conéctelo antes a la ventana
        cap = Text("", font_size=28, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(cap)   # lo añade a la escena
        plane = self.add_plane(animate=False)   # pone la cuadrícula en pantalla directamente
        self.plane = plane   # no tiene nada que ver con los vectores, es solo un fondo
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # cierra la ventana RTM
```

Qué hace este código: la primera vez descompone `[-1, 2]` — crece un vector blanco, luego se dibuja la línea verde de la componente x (etiquetada `-1`) y la línea roja de la componente y (etiquetada `2`), después se escribe la matriz columna `[-1, 2]` y `clean_up=True` deja que todo se vaya automáticamente.

La segunda vez cambia al vector decimal `[1.5, -1]` y desactiva `integer_labels`, de modo que las etiquetas muestran `1.5` y `-1.0` (en lugar de los redondeados `2` y `-1`). Las dos ejecuciones muestran la misma animación de descomposición bajo dos reglas de etiquetado distintas.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> Nota: `vector_to_coords` reproduce varias animaciones en secuencia (el vector se expande, se dibujan las líneas y las etiquetas de los componentes y, a continuación, se escribe la matriz de columnas) y **no tiene ningún parámetro `run_time`** (la firma es fija). Cada llamada tarda aproximadamente 5-6 segundos, por lo que un clip que la llama dos veces dura algo más de 10 segundos, más el tiempo de espera final.
>
> `clean_up=True` retira al final las líneas de descomposición y la matriz; pase `False` para mantener el proceso en pantalla.
>
> La dirección inversa, `coords_to_vector` (matriz de coordenadas → vector), tiene un bug en el `manim` 0.21 de upstream, véase la sección siguiente.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

Los tres métodos tienen bugs propios en el `manim` 0.21 de upstream, y **el renderizado normal por línea de comandos falla igual**; no es un problema de RTM, así que no tienen vídeo:

| Método | Problema de upstream | Estado |
| --- | --- | --- |
| `lock_in_faded_grid` | llama internamente a `renderer.update_frame()` sin el argumento `scene`, con un comentario TODO justo ahí en el código fuente | inutilizable |
| `coords_to_vector` | `Matrix(vector)` lanza `TypeError: 'numpy.float64' object is not iterable` | inutilizable |
| `show_ghost_movement` | construir `VMobject(*Dots)` lanza `ValueError` (en 0.20.1 era `Dot object has no attribute 'hex'`) | inutilizable |

Si solo quiere el aspecto de "cuadrícula atenuada", use `add_plane(animate=False)` y luego `plane.set_opacity(0.3)` o similar; para el aspecto de "fantasma en movimiento", véase la idea del arco de trayectoria de las animaciones `apply_*` (véase [LinearTransformationScene](05-LinearTransformationScene.md)).

---

Véase también: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-escena-3D.md), [Scene Basics](../Escenas/01-Conceptos-básicos-de-Scene.md)
