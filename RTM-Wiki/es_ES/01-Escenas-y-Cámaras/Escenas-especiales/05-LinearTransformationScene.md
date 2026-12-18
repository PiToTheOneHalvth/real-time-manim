# LinearTransformationScene

Una escena didáctica con sus propias cuadrículas (una cuadrícula de fondo gris más una cuadrícula de primer plano verde azulado que se transforma), vectores base `î`/`ĵ` y un sistema de etiquetas, que usa la familia `apply_*` de métodos para reproducir animaciones de transformaciones de matrices/funciones; si solo quiere dibujar vectores sin transformar la cuadrícula, use [VectorScene](04-VectorScene.md).

Bajo RTM se verifica que todo funciona (los conmutadores del constructor, los cuatro tipos de `apply_*` y la reescritura automática de las etiquetas de transformación).

## Parámetros

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | si se añade la cuadrícula de fondo gris; desactivar solo esto deja igualmente **una cuadrícula en el fotograma** (el plano de primer plano tiene la suya), y para quitarla debe desactivar también la fila siguiente (ejemplo 1, tercer clip) |
| `include_foreground_plane` | `bool` | `True` | si se añade la cuadrícula de primer plano verde azulado que se transforma; si se desactiva, `self.plane` es `None`, así que `apply_*` solo transforma los vectores base |
| `background_plane_kwargs` | `dict \| None` | `None` (estilo integrado de línea fina gris) | sobrescribe los parámetros del `NumberPlane` de fondo; normalmente déjelo vacío |
| `foreground_plane_kwargs` | `dict \| None` | `None` (integrados `x/y_range=±frame_width`, `faded_line_ratio=1`) | sobrescribe los parámetros del `NumberPlane` de primer plano; normalmente déjelo vacío |
| `show_coordinates` | `bool` | `False` | la cuadrícula de fondo muestra números de marca; **acepta** `True` (ejemplo 1, segundo clip) |
| `show_basis_vectors` | `bool` | `True` | si se muestran `î`/`ĵ`; **acepta** `False` para ocultar los vectores base |
| `basis_vector_stroke_width` | `float` | `6` | grosor del trazo de los vectores base, el mismo parámetro que en [VectorScene](04-VectorScene.md) |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | el color de `î`; **acepta** cualquier color |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | el color de `ĵ`; **acepta** cualquier color |
| `leave_ghost_vectors` | `bool` | `False` | mantiene el «fantasma» de la posición antigua de los vectores base tras la transformación; **acepta** `True` (ejemplo 1, cuarto clip) |
| `**kwargs` | `Any` | — | se reenvía a `VectorScene.__init__` → `Scene.__init__` (véase [Fundamentos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)) |

> **Devuelve**: nada (construye una instancia). Las cuadrículas y los vectores base se añaden automáticamente mediante `setup()` al iniciar la escena y están listos para usarse en `construct`.

#### Ejemplo: cambiar los parámetros del constructor

Cuatro clips, cada uno cambiando un paso de los parámetros del constructor: la puesta en escena por defecto, `show_coordinates=True`, ambos planos desactivados (solo quedan los vectores base) y `leave_ghost_vectors=True` (con un cizallamiento para ver el fantasma).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # las subclases rellenan los parámetros del constructor que se pasan a LinearTransformationScene.__init__
    LABEL = ""         # las subclases rellenan el texto del título de este clip
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # las subclases con True reproducen un cizallamiento al final

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # pasa las claves de "KW" a LinearTransformationScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # las llamadas apply_* usan self.play internamente, así que conéctelo primero a la ventana
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # el título superior muestra los parámetros actuales del constructor
        cap.to_edge(UP)   # mueve el título a la parte superior del fotograma
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # lo añade a la escena (setup añade automáticamente las cuadrículas y los vectores base)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # un cizallamiento horizontal: solo entonces se ve el conmutador del fantasma
            win.play(Wait(1.6))   # pausa de 0,1.6 s para ver el fantasma
        win.close()   # cierra la ventana RTM








```

Qué hace este código: la clase base recoge los parámetros del constructor en un dict `KW` y los pasa a `LinearTransformationScene.__init__`, y las cuatro subclases cambian un paso cada una.

- La primera no pasa nada, mostrando la puesta en escena por defecto (cuadrícula de fondo gris + cuadrícula de primer plano verde azulado + `î` verde/`ĵ` rojo)
- La segunda es `show_coordinates=True`, y la cuadrícula de fondo incorpora números de marca
- La tercera desactiva ambos planos, dejando solo los dos vectores base en el fotograma (el contraste más marcado)
- La cuarta es `leave_ghost_vectors=True`: tras un cizallamiento horizontal al final, los vectores base dejan un fantasma en su posición antigua

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> Nota: **desactivar solo el plano de fondo deja igualmente una cuadrícula en el fotograma** (el plano de primer plano verde azulado tiene sus propias líneas de cuadrícula), y para quitarla por completo debe desactivar ambos parámetros — por eso existe el tercer clip. El fantasma solo se aplica a los **vectores base** (la cuadrícula no deja fantasma), y solo aparece cuando «ocurre una transformación», así que una configuración estática no muestra nada. Los números de `show_coordinates` se dibujan en el plano de fondo, por lo que desactivar ese plano también los elimina naturalmente.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

Los cuatro puntos de entrada de transformación lineal, todos los cuales actúan sobre la cuadrícula de primer plano, los vectores base y `moving_vectors` (incluido el cuadrado unitario):

- `apply_matrix` aplica la matriz M
- `apply_inverse` aplica la inversa de M (la deshace)
- `apply_transposed_matrix` toma M y en realidad aplica su traspuesta
- `apply_inverse_transpose` aplica la inversa de la traspuesta

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | una matriz de 2×2 (una lista sirve); **acepta** cualquier matriz invertible; `apply_inverse` requiere que la matriz sea invertible (una matriz singular lanza una excepción) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | igual que arriba; lo que pasa es la matriz original «antes de trasponer» — lo que se aplica realmente es su traspuesta (en el ejemplo, pasar `[[1,1],[0,1]]` es en realidad un cizallamiento vertical) |
| `**kwargs` | `Any` | — | se reenvía a `self.play`: `run_time` (el ejemplo usa `1.2`), `path_arc`, etc. `path_arc` viaja mediante propagación a **nivel de play** (así es como está escrito `apply_transposed_matrix` de manim); antes del 2026-10-17, el `win.play()` de RTM solo reenviaba `run_time`/`rate_func` y lo descartaba, lo cual ya está corregido (el setter de `Transform.path_arc` reconstruye `path_func`) |

> **Devuelve**: nada (reproduce la animación mediante `self.play` internamente, así que bajo RTM debe configurar primero `self.play = win.play`).

#### Ejemplo: cambiar la familia apply

Una matriz de cizallamiento recorre cuatro pasos: aplicar (cizallamiento horizontal) → invertir para deshacer → trasponer (convirtiéndose en un cizallamiento vertical) → inversa de la traspuesta para deshacer. Cuatro reproducciones seguidas, y la dirección en la que cambia la cuadrícula es visible a simple vista.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto de la leyenda superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # cada apply_* usa self.play internamente, así que conéctelo primero a la ventana
        cap = Text("", font_size=26, color=YELLOW)   # texto de la leyenda superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título a la parte superior del fotograma
        self.add(cap)   # lo añade a la escena

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # cizallamiento horizontal: toda la cuadrícula se inclina hacia arriba y a la derecha
        win.play(Wait(1.0))   # pausa de 0,7.0 s

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # invierte M y la aplica, deshaciendo el paso anterior
        win.play(Wait(1.0))   # pausa de 0,7.0 s

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # pasa M, aplica su traspuesta (un cizallamiento vertical)
        win.play(Wait(1.0))   # pausa de 0,7.0 s

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # aplica la inversa de la traspuesta, de vuelta a la cuadrícula original
        win.play(Wait(1.6))   # pausa de 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: recorre el ciclo completo con una sola matriz, `[[1, 1], [0, 1]]`.

- (1) `apply_matrix` cizalla la cuadrícula horizontalmente (inclina la dirección x)
- (2) `apply_inverse` la invierte de vuelta a una cuadrícula ortogonal
- (3) `apply_transposed_matrix` aplica la traspuesta, convirtiendo la cuadrícula en un cizallamiento vertical (visiblemente distinto de (1))
- (4) `apply_inverse_transpose` aplica la inversa de la traspuesta y vuelve de nuevo a la cuadrícula original

La «dirección de acción» de los cuatro métodos se puede comparar uno tras otro en una sola pantalla.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> Nota: los parámetros de `apply_transposed_matrix` / `apply_inverse_transpose` son la **matriz original** (el método la traspone internamente), así que no pase una matriz ya traspuesta. `apply_inverse` lanza `LinAlgError` directamente para una matriz singular (determinante 0). `run_time` se reenvía a `self.play` y se puede pasar a los cuatro métodos.

### apply_nonlinear_transformation / apply_function

Dos puntos de entrada no lineales: el primero subdivide la cuadrícula de primer plano primero (`prepare_for_nonlinear_transform`) y luego aplica la función (líneas suaves donde se curva), el segundo aplica la función punto por punto (bien para un estiramiento simple).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | la función de transformación de puntos: toma `[x, y, z]` y **debe devolver tres componentes** `np.array([x', y', z'])` (no omita `p[2]`); **acepta** cualquier función punto por punto |
| `added_anims` | `list[Animation]` | `[]` | solo `apply_function`: otras animaciones reproducidas al mismo tiempo que la transformación |
| `**kwargs` | `Any` | — | se reenvía a `self.play`: `run_time` (el ejemplo usa `1.6`), etc. |

> **Devuelve**: nada (reproduce la animación mediante `self.play` internamente).

#### Ejemplo: cambiar las transformaciones no lineales

Dos funciones punto por punto reproducidas seguidas: `swirl` (cuanto más lejos del origen, más gira) y `squash` (aplanamiento vertical con `tanh`, que lo mantiene acotado).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto de la leyenda superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # cada apply_* usa self.play internamente, así que conéctelo primero a la ventana
        cap = Text("", font_size=26, color=YELLOW)   # texto de la leyenda superior (el contenido se cambia después)
        cap.to_edge(UP)   # mueve el título a la parte superior del fotograma
        self.add(cap)   # lo añade a la escena
        self.add_unit_square(animate=False)   # añade un cuadrado unitario para hacer más obvio el curvado

        def swirl(p):   # gira según la distancia al origen: cuanto más lejos, más gira
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # gira 0,5 radianes más por unidad de radio
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # aplana verticalmente: cuanto más lejos del eje x, más fuerte el aplastamiento
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh lo mantiene acotado

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # subdivide el plano primero y luego aplica la función
        win.play(Wait(1.2))   # pausa de 0,6 s

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # aplica la función a cada punto directamente
        win.play(Wait(1.6))   # pausa de 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero pone en pantalla un cuadrado unitario como referencia y luego (1) `apply_nonlinear_transformation(swirl)` — cada punto gira 0,5 × radio radianes alrededor del origen, de modo que toda la cuadrícula gira formando un remolino y el cuadrado se retuerce en bordes curvos; (2) `apply_function(squash)` — la coordenada y pasa por `3·tanh(y/3)`, de modo que cuanto más lejos del eje x, más fuerte es el aplastamiento (las líneas de cuadrícula lejanas se agolpan en franjas densas mientras el centro permanece igual), y el cuadrado se aplana lateralmente.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> Nota: la firma de la función es `p -> np.array([x', y', z'])`, y el valor de retorno **debe tener tres componentes** (`p[2]` es la componente z; simplemente cópiela), devolver dos lanza un error de forma.
>
> `apply_nonlinear_transformation` subdivide la cuadrícula primero (líneas más suaves, fotogramas con más carga), mientras que `apply_function` va punto por punto (bien para transformaciones suaves como `squash`). Ambas actúan sobre la cuadrícula de primer plano, los vectores base, el cuadrado unitario y `moving_vectors` al mismo tiempo.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | contenido del título; un `str` pasa por la composición de `Tex` y recibe automáticamente una barra de fondo y se une a la capa de primer plano |
| `scale_factor` | `float` | `1.5` | escala solo para un título `str` (se ignora si ya es un `Mobject`); el título se fija con `to_edge(UP)` a la **parte superior del fotograma** y se superpone al contenido superior (por eso el texto de la leyenda del ejemplo 4 va abajo) |
| `animate` | `bool` | `False` | con `True` reproduce `Write` internamente (bajo RTM configure primero `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | solo `get_unit_square`: el color del cuadrado |
| `opacity` | `float` | `0.3` | solo `get_unit_square`: opacidad del relleno |
| `stroke_width` | `float` | `3` | solo `get_unit_square`: grosor del trazo |
| `**kwargs` | `Any` | — | solo `add_unit_square`: se reenvía a la animación (`run_time`, etc.) |

> **Devuelve**: `add_title` / `add_unit_square` devuelven `Self` (ya en la escena y registrado como transformable); `get_unit_square` solo construye un `Rectangle`.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | una lista de coordenadas (como `[2, 1]`) o un `Arrow` ya hecho; se registra en `moving_vectors` para que `apply_*` lo transforme junto con el resto |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | solo `add_vector`: color del vector |
| `animate` | `bool` | `False` | solo `add_vector`: a diferencia de `VectorScene`, **no se reproduce ninguna animación por defecto**; pase `True` para una entrada `GrowArrow` (ejemplo 4) |
| `label` | `MathTex \| str` | — | solo `add_transformable_label`: la etiqueta reescrita automáticamente en una transformación (la `w` del ejemplo) |
| `transformation_name` | `str \| MathTex` | `"L"` | solo `add_transformable_label`: el prefijo tras la reescritura, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (construye automáticamente `L(...)`) | solo `add_transformable_label`: etiqueta reescrita totalmente personalizada |
| `label_scale_factor` | `float` | `0.8` | solo `add_transformable_label`: escala de la etiqueta |
| `**kwargs` | `Any` | — | se reenvía a `Arrow` / la animación / la creación de la etiqueta |

> **Devuelve**: `add_vector` devuelve un `Arrow`; `write_vector_coordinates` devuelve un `Matrix` (una matriz columna, también añadida a la capa de primer plano); `add_transformable_label` devuelve un `MathTex`.

#### Ejemplo: cambiar la composición

Los métodos anteriores se encadenan en una completa «clase de álgebra lineal»: título → cuadrado unitario → vector → matriz de coordenadas → etiqueta reescribible → rotar 90°, todo enlazado.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto de la leyenda superior sin gastar tiempo de animación
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # solo para ComposeDemo: coloca la leyenda abajo para dejar sitio a add_title arriba
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # add_title / add_unit_square / add_vector usan self.play internamente, así que conéctelo primero a la ventana
        cap = Text("", font_size=26, color=YELLOW)   # coloca la leyenda abajo para dejar sitio al título arriba
        cap.to_edge(DOWN)   # mueve el título a la parte inferior del fotograma
        self.add(cap)   # lo añade a la escena

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # el gran título superior (recibe automáticamente una barra de fondo y se une a la capa de primer plano)
                       scale_factor=0.9, animate=True)   # con animate=True reproduce Write internamente
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # pausa de 0,7 s

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # dibuja el cuadrado unitario (DrawBorderThenFill)
        win.play(Wait(1.0))   # pausa de 0,7.0 s

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # añade un vector y lo registra en moving_vectors
        win.play(Wait(1.2))   # pausa de 0,6 s

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # escribe las coordenadas como matriz columna
        win.play(Wait(1.2))   # pausa de 0,6 s

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # una etiqueta que se reescribe automáticamente en una transformación
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # pausa de 0,6 s

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # rota 90°: el cuadrado se vuelve vertical, la etiqueta se reescribe con la matriz
        win.play(Wait(1.6))   # pausa de 0,1.6 s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: todo el clip demuestra «cómo se enlaza un conjunto de elementos didácticos».

- (1) `add_title(..., animate=True)` escribe con `Write` el gran título en la parte superior (con barra de fondo automática)
- (2) `add_unit_square(animate=True)` dibuja el cuadrado unitario
- (3) `add_vector([2, 1], animate=True)` hace crecer el vector amarillo con `GrowArrow` y lo registra en `moving_vectors`
- (4) `write_vector_coordinates(v)` escribe a su lado la matriz columna `★[2, 1]`
- (5) `add_transformable_label(v, "w", ...)` añade una etiqueta que se reescribe con la transformación
- (6) `apply_matrix` rota 90° — el cuadrado se vuelve vertical, el vector apunta hacia arriba y a la izquierda, la etiqueta `w` se reescribe como `L(w)`, y la matriz de coordenadas se queda quieta (la capa de primer plano no participa en la transformación)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> Nota: `add_title` está fijado a la **parte superior** del fotograma, así que este ejemplo coloca su texto de leyenda abajo (`say_low`) — deje sitio para el título de la misma forma en sus propias escenas.
>
> En `LinearTransformationScene`, `add_vector` **por defecto usa `animate=False`** (lo contrario del `True` de `VectorScene`), así que pásalo explícitamente para una animación de entrada.
>
> La reescritura de la etiqueta ocurre mientras se reproduce `apply_*` (al final del vídeo `w` → `L(w)`); la matriz columna está en la capa de primer plano y **no se mueve con la transformación**, lo cual es deliberado (los valores de coordenadas son los de antes de la transformación).

---

Véase también: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-escena-3D.md), [Fundamentos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
