# El resto de la API: poco frecuente pero público

Detalles finales y varios: exportación de mapas de bits, reordenación de submobjects, operaciones en toda la familia y toma de puntos a lo largo de una ruta. Los tres grupos renderizables tienen cada uno videos de ejemplo; los dos que **no se pueden renderizar** tienen su motivo escrito en la sección, sin un espacio de video vacío.

## Parámetros

### get_image / show / save_image — no se pueden renderizar

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `camera` | `Camera` o `None` | `None` | cámara personalizada |
| `name` | `str` o `None` | `None` | nombre de archivo (sin extensión); por defecto, el nombre del objeto |

> **Devuelve**: `get_image` devuelve una `Image` de PIL; `show` abre un visor de imágenes; `save_image(name)` guarda en `name.png` bajo el `video_dir` actual. Como se diseñó en la documentación, estos sirven para depurar "cómo se ve realmente esta cosa".

**Por qué no hay video**: en la implementación de manim 0.21, estos tres métodos hacen referencia a `Camera` internamente **sin importarlo** (un error de la implementación original), por lo que llamarlos directamente genera `NameError: name 'Camera' is not defined` — RTM y el motor estándar **fallan de forma idéntica** en las pruebas, no hay imagen que renderizar, así que esta sección no tiene video.

Solución alternativa: para un mapa de bits, use directamente la salida del pipeline de renderizado (un fotograma grabado de RTM / un fotograma guardado con `-s` de `manim`), o dibuje usted mismo a partir del arreglo de puntos.

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (idéntico en ambos motores)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point_to_num_func` | invocable | `lambda p: p[0]` | calcula la clave de ordenación a partir de un punto (`sort`) |
| `submob_func` | invocable o `None` | `None` | calcula la clave de ordenación directamente a partir de un submobject, **tiene prioridad** |
| `recursive` | `bool` | `False` | si se debe aplicar recursivamente a los submobjects |

> **Devuelve**: el objeto en sí. Reordena la lista `submobjects`, lo que afecta directamente al orden de dibujo y al orden que usa `arrange`: `sort` ordena por la x del centro por defecto, `shuffle` aleatoriza, `invert` invierte.

#### Ejemplo: cuatro reordenaciones seguidas

Cinco cuadrados de colores dispersos: `sort` (por posición) → `invert` (invertir) → `shuffle` con semilla (aleatorio) → `sort(submob_func=...)` (por nombre de color), con `arrange` mostrando el nuevo orden después de cada paso.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinco colores
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # cinco posiciones dispersas distintas
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # primero se dispersan
        self.add(v)   # se añade a la escena
        win.play(Wait(0.9))   # pausa para ver las posiciones dispersas iniciales
        v.sort()   #sort: reordena la lista de izquierda a derecha por la x del centro actual
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # se alinean en el orden de la lista: colores ordenados por posición
        v.invert(recursive=False)   #invert: invierte el orden de la lista
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # el orden queda totalmente invertido
        random.seed(7)   # fija la semilla aleatoria para reproducibilidad
        v.shuffle(recursive=False)   #shuffle: aleatoriza
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # orden aleatorio
        v.sort(submob_func=lambda m: str(m.color))   #submob_func tiene prioridad: ordena por nombre de color
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # nombres de colores de la A a la Z
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero se dispersan cinco cuadrados de colores por la cuadrícula y luego el orden de la lista cambia cuatro veces seguidas.

- `sort()` reordena la lista por la **x del centro** actual, así que después de `arrange` los colores de izquierda a derecha coinciden con las posiciones de izquierda a derecha.
- `invert()` invierte toda la lista; tras volver a alinearla, el orden queda reflejado.
- `shuffle()` aleatoriza (el ejemplo fija primero la secuencia aleatoria con `random.seed(7)`, de modo que dos motores / dos ejecuciones coinciden).
- Por último, `sort(submob_func=lambda m: str(m.color))` usa la clave de submobject de **mayor prioridad**: ordena por nombre de color alfabéticamente como BLUE→GREEN→PURPLE→RED→YELLOW.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> Nota: los tres métodos cambian el **orden de la lista** (lo que afecta tanto al orden de dibujo como a `arrange`) y nunca tocan las coordenadas; `shuffle` sin semilla da un resultado distinto cada vez.
>
> `recursive=True` también reordena las listas dentro de los submobjects.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | se llama una vez por cada descendiente **con puntos** |

> **Devuelve**: el objeto en sí. Llama a `func` sobre sí mismo y sobre cada descendiente con puntos, lo que resulta más práctico que escribir un bucle.

#### Ejemplo: cambiar el estilo en bloque

Tres cuadrados y dos círculos cambian el estilo de sus trazos en bloque con una sola línea de `apply_to_family`, tres líneas menos que un bucle `for m in ...`.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # tres cuadrados
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # se añade a la escena
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # se llama una vez por cada miembro con puntos
        win.play(FadeIn(v), run_time=0.9)   # los cuadrados con trazos gruesos aparecen con fundido
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # dos círculos
        self.add(g)   # se añade a la escena
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # también funciona para los círculos
        win.play(FadeIn(g), run_time=0.9)   # los círculos con trazos gruesos rojos aparecen con fundido
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: una fila de tres cuadrados recibe trazos engrosados de una vez con `apply_to_family(lambda m: m.set_stroke(width=6))`; los dos círculos de abajo también reciben trazos gruesos rojos con una sola línea. La función de retorno **solo se envía a los miembros con puntos** (los contenedores en sí no la reciben), lo que equivale al bucle escrito a mano `for m in v.family_members_with_points(): f(m)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> Nota: la función de retorno recibe **cada miembro de la familia que tenga puntos**, incluido él mismo (cuando tiene puntos). No devuelve un objeto nuevo; modifica el estado en el sitio.
>
> Para "cambios en bloque en cada fotograma", use un updater en su lugar.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | número de segmentos en los que cortar (solo `get_pieces`) |
| `alpha` | `float` | — | proporción de la ruta 0~1 (solo `point_from_proportion`) |
| `point` | punto | — | el punto objetivo para invertirlo de nuevo a una proporción (solo `proportion_from_point`) |

> **Devuelve**: `get_start` / `get_end` devuelven el **primer / último vértice**; `point_from_proportion` / `proportion_from_point` son los puntos de entrada generales para "tomar un punto a lo largo de una curva", y la **clase base lanza `NotImplementedError`**, mientras que `Line` / `Arc` / `VMobject` y similares los implementan; `get_pieces(n)` corta el objeto en un grupo de n segmentos. Los primeros métodos sin argumentos devuelven `np.ndarray` / `tuple`.

#### Ejemplo: tomar puntos a lo largo de una línea y cortar segmentos

El primer y el último vértice de la línea, un punto rojo al 25 %, `get_pieces(4)` cortado en cuatro segmentos con colores degradados; en el círculo, se toma el punto al 25 % y se invierte de nuevo a una proporción con `proportion_from_point` (`0.25`).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # un segmento de línea
        self.add(line)   # se añade a la escena
        print("get_start =", line.get_start().round(2))   # primer vértice
        print("get_end =", line.get_end().round(2))   # último vértice
        p = line.point_from_proportion(0.25)   # 25 % a lo largo de la ruta
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # se marca con un punto
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # se corta en 4 segmentos
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # se añade a la escena
        win.play(FadeIn(pieces), run_time=1.0)   # aparecen los cuatro segmentos con degradado
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # círculo: tomar un punto en una curva es más intuitivo
        self.add(c)   # se añade a la escena
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # se invierte de nuevo a una proporción
        win.play(FadeIn(c), run_time=0.9)   # el círculo aparece con fundido
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: `get_start` / `get_end` de la línea amarilla imprimen las coordenadas del primer y último vértice; `point_from_proportion(0.25)` toma el punto al 25 % a lo largo de la ruta y lo marca con un punto rojo (a un cuarto de camino desde la izquierda de la línea); `get_pieces(4)` corta la línea en cuatro segmentos, los colorea con un degradado y los hace aparecer con fundido: los cuatro segmentos son todos de colores diferentes.

El círculo de la parte inferior derecha demuestra cómo tomar un punto en una curva e **invertirlo**: `point_from_proportion(0.25)` toma un punto y `proportion_from_point(q)` calcula la proporción `0.25` de vuelta exactamente.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> Nota: `get_start` / `get_end` lanzan una excepción en objetos sin puntos (un `Group` vacío); compruebe `has_points()` primero.
>
> `point_from_proportion` toma el punto por **longitud de arco acumulada**, lo que coincide con la intuición para rutas uniformes como `Line` / `Arc` / `Circle`; `proportion_from_point` requiere que el punto **esté realmente sobre la ruta** (en un `Circle` devuelve 0.25 tal como se mide, pero incluso ligeramente fuera lanza `ValueError: does not lie on this curve`).

### mobject/utils.py fábricas de clases base del renderizador — sin visualización

```python
def get_mobject_class() -> type           # clase base Mobject del renderizador actual
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (sin parámetros) | — | — | devuelve la clase base correspondiente para el renderizador actual |

**Por qué no hay video**: estas tres funciones devuelven **objetos de clase** (`Mobject` / `VMobject` / `PMobject`) y no producen ninguna imagen por sí mismas; solo sirven para imprimir. Existen para el propio código de Manim y para autores de plugins, y **los scripts de animación normales ni las necesitan ni deberían llamarlas**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

Véase también: [Medición](03-Medición-lectura-de-tamaños-y-posiciones.md) | [Marco de pantalla y pancartas](11-Fotogramas-de-pantalla-y-el-banner-de-marca.md)
