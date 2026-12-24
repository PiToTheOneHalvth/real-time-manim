# Medición: lectura de tamaños y posiciones

Lectura de los tamaños de la caja delimitadora y de las coordenadas de los distintos puntos críticos: la base de la colocación, la alineación y la escritura de updaters. Todas son consultas de solo lectura (salvo las tres propiedades como `width`), y no cambian el estado de ningún objeto.

## Parámetros

### width / height / depth (propiedades, lectura/escritura)

```python
mob.width / mob.height / mob.depth -> float
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (lectura) | `float` | — | devuelve el ancho / alto / fondo de la caja delimitadora; `depth` es `0` para un objeto plano |
| (asignación) | `float` | — | la asignación equivale a `scale_to_fit_width(...)`, etc. — un escalado **uniforme** al tamaño objetivo; la sentencia no devuelve nada |

> **Returns**: la lectura devuelve un `float`. Para «que el ancho pase a ser x sin distorsión» use `stretch_to_fit_width` (véase [04b-Escalado-rotación-y-estiramiento-avanzado](04b-Escalado-rotación-y-estiramiento-avanzado.md)).

#### Ejemplo: lectura y asignación

Un rectángulo de 4×2: primero se imprimen los tres tamaños, luego se asigna `width` = 2.0 (el alto escala uniformemente a 1.0) y después se asigna `height` = 3.0 (el ancho escala uniformemente a 6.0).

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # un rectángulo de 4×2
        self.add(rect)   # lo añade a la escena
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=1.2)   # asignar "width" = un escalado uniforme
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: el alto también escala uniformemente
        win.play(rect.animate.set(height=3.0), run_time=1.2)   # asignar "height": escalado uniforme hacia arriba
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: un rectángulo de 4×2 aparece en pantalla, imprimiendo primero `width=4.0 height=2.0 depth=0.0`; reproducir `set(width=2.0)` hace que el ancho sea 2 — nótese que el alto escala de forma **uniforme** a 1.0, así que la relación de aspecto no cambia; después, reproducir `set(height=3.0)` hace que el ancho crezca hasta 6.0 junto con él. Las dos líneas de consola son la prueba de que «la asignación es un escalado uniforme».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> Nota: asignar una propiedad es un escalado **uniforme** (por debajo pasa por `scale_to_fit_*`); para ensanchar solo, sin cambiar el alto, use `stretch_to_fit_width` o `stretch`. Las lecturas siempre dan el tamaño de la caja delimitadora — `Text` mide también el espacio interlineal, así que téngalo en cuenta al hacer una composición ajustada.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right misma forma
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (todos no reciben argumentos) | — | — | — |

> **Returns**: `np.ndarray`, forma `(3,)`. Las coordenadas respectivamente del centro de la caja delimitadora y de los cuatro puntos medios de los bordes; combine con `next_to(..., UP, buff=0)` para un ajuste a ras.

#### Ejemplo: marcar el centro y los cuatro puntos medios de los bordes

Un cuadrado de 2.4 por 2.4; cinco puntos rojos marcan `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`, y las coordenadas también se imprimen.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # un cuadrado de 2.4 por 2.4
        self.add(sq)   # lo añade a la escena
        marks = VGroup()   # marcadores de puntos críticos
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # el centro y los cuatro puntos medios de los bordes
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # coloca un punto rojo en el punto crítico
            print(name, "=", p.round(2))   # imprime la coordenada para verificar
        self.add(marks)   # añade los marcadores a la escena
        win.play(FadeIn(marks), run_time=1.0)   # aparecen con fundido los cinco puntos rojos
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: se coloca un punto rojo en cada uno de los cinco puntos críticos del cuadrado de 2.4 por 2.4 — el centro, el punto medio del borde superior, el del borde inferior, el del borde izquierdo y el del borde derecho — de modo que se ve a simple vista qué posición devuelve cada método; la consola imprime además las coordenadas (p. ej. `top = [0. 1.2 0.]`), confirmando el fotograma.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> Nota: estos son los puntos medios de los bordes de la **caja delimitadora**, no puntos sobre el contorno de la forma — para un círculo `get_top()` es el punto de tangencia en la parte superior, lo cual está bien, pero para una línea inclinada `get_left()` es el punto medio izquierdo de la caja y no el extremo izquierdo de la línea (use `get_start` / `get_end` para los extremos, véase [11b-El-resto-de-la-API-poco-frecuente-pero-público](11b-El-resto-de-la-API-poco-frecuente-pero-público.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z misma forma
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `direction` | vector | `ORIGIN` (obligatorio para `get_corner`, etc.) | los **signos** de las componentes seleccionan el punto crítico (una componente nula toma el valor medio), p. ej. `UR`=esquina superior derecha, `DOWN`=punto medio del borde inferior |
| `dim` | `int` | — | **solo** `0`=x, `1`=y, `2`=z (únicamente `get_coord`) |

> **Returns**: `get_x` / `get_y` / `get_z` / `get_coord` devuelven `float`; los tres últimos devuelven `np.ndarray`. `get_corner` / `get_edge_center` son alias semánticos de `get_critical_point` (misma implementación); `get_coord` es la versión general de `get_x` / `get_y` / `get_z`. Las lecturas de una sola componente como `get_x()` son las más comunes al escribir updaters.

#### Ejemplo: lectura de coordenadas individuales y puntos de esquina

Un cuadrado desplazado a la derecha 1.5: imprime `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord`, y luego coloca puntos rojos en `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)`.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # un cuadrado desplazado a la derecha 1.5
        self.add(sq)   # lo añade a la escena
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # la x de la esquina UR
        marks = VGroup()   # marcadores de puntos críticos
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # esquina / punto medio del borde / punto crítico general
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # coloca un punto rojo en el punto crítico
            print(name, "=", p.round(2))   # imprime la coordenada para verificar
        self.add(marks)   # añade los marcadores a la escena
        win.play(FadeIn(marks), run_time=1.0)   # aparecen con fundido los puntos rojos
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: un cuadrado de lado 2 se desplaza a la derecha 1.5, así que su centro queda en x=1.5 y su borde izquierdo en x=0.5 — `get_x()` sin argumento lee el centro, `get_x(direction=LEFT)` lee el borde izquierdo, exactamente la versión de lectura inversa de `set_x(..., direction=...)`. Luego tres puntos rojos caen en la esquina superior derecha, el punto medio del borde inferior y el punto medio del borde izquierdo, con `get_corner` / `get_edge_center` / `get_critical_point` cada uno en su sitio; `get_coord(0, UR)` equivale a `get_x(UR)`, impreso para verificar.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> Nota: `direction` solo mira el signo, no la magnitud; `UR` y `UP + RIGHT` son lo mismo; `get_critical_point` es la versión general subyacente, y `get_corner` / `get_edge_center` son solo alias fáciles de recordar sin diferencia de rendimiento. `get_z` siempre es 0 para objetos planos y solo resulta útil en una escena 3D.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `dim` | `int` | — | **solo** `0` ancho, `1` alto, `2` fondo |

> **Returns**: `length_over_dim` devuelve la longitud a lo largo de esa dimensión (la implementación subyacente de `width` / `height`), y `0` para un objeto vacío; `get_all_points` devuelve un array de forma `(N, 3)` — los vértices propios y de **todos los descendientes** concatenados en profundidad, posiblemente con duplicados.

#### Ejemplo: longitudes por dimensión y la nube de puntos

Un círculo de radio 1.2: imprime las longitudes de las tres dimensiones (2.4 / 2.4 / 0.0) y luego coloca un punto rojo de radio `0.07` en cada uno de los 32 vértices de `get_all_points()` (de aproximadamente 19 px de ancho a 1080p, ya no demasiado pequeño para verlo). La distribución de los puntos de control de Bézier se ve claramente.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        circ = Circle(radius=1.2, color=YELLOW)   # un círculo de radio 1.2
        self.add(circ)   # lo añade a la escena
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # todos los vértices propios y de cada descendiente
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.07).move_to(p) for p in pts])   # un pequeño punto rojo en cada vértice
        self.add(cloud)   # añade la nube de puntos a la escena
        cap = VGroup(
            Text("length_over_dim = 2.40 / 2.40 / 0 (width / height / depth)", font_size=24, color=GREY_B),
            Text("red dots = get_all_points() Bézier control points; handles lie off the circle", font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).to_edge(DOWN)   #spell out the measured values and why the red dots miss the circle
        self.add(cap)
        win.play(FadeIn(cloud), FadeIn(cap), run_time=1.2)   #fade in the point cloud: Bézier control points
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: para un círculo de radio 1.2, `length_over_dim` en las tres dimensiones es ancho 2.4, alto 2.4, profundidad 0.0 (un objeto plano); `get_all_points()` extrae los 32 puntos de control Bézier del círculo (forma `(32, 3)`), y se coloca un punto rojo de radio 0.07 en cada uno de ellos. En la pantalla se puede ver claramente cómo los puntos de anclaje caen sobre el círculo mientras que los controladores quedan ligeramente fuera de él, que es lo que realmente significa «vértices».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> Nota: `get_all_points` concatena los vértices de **todo el árbol genealógico** (incluidos los hijos), así que N crece mucho cuando los objetos están muy anidados; si solo quiere medir el tamaño, use `width` / `length_over_dim` en lugar de calcular una caja delimitadora a partir del array. Los puntos de control ≠ puntos sobre el trazo; para obtener una posición sobre una curva use `point_from_proportion` (véase [11b-El-resto-de-la-API-poco-frecuente-pero-público](11b-El-resto-de-la-API-poco-frecuente-pero-público.md)).

### Centro de masa, la familia de puntos de frontera y las estadísticas de bajo nivel

```python
def get_center_of_mass() -> Point3D   # media de vértices
def get_midpoint() -> Point3D          # punto al 50% del trazado
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # centro de la cara OUT / IN en 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `direction` | vector | — | solo `get_boundary_point`: el vértice más lejano en la dirección dada |
| `array_attr` | `str` | — | cadena con el nombre de un atributo, p. ej. `"points"`, que concatena ese array sobre el árbol genealógico |
| `points` | array de puntos o `None` | `None` | el conjunto de puntos a usar; `None` usa los puntos propios |
| `dim` | `int` | `0` | dimensión |
| `key` | `int` | `0` | `1` máx, `-1` mín, `0` mediana |
| `reduce_func` | invocable | — | función de reducción, p. ej. `max` |

> **Returns**: los primeros devuelven `np.ndarray` (`get_midpoint` equivale a `point_from_proportion(0.5)`); `get_points_defining_boundary` por defecto es lo mismo que `get_all_points` en la clase base, mientras que la familia `VMobject` toma solo los puntos de muestreo del contorno (un círculo mide 16 frente a 32 en total); `get_extremum_along_dim` / `reduce_across_dimension` devuelven `float` (`None` para un objeto vacío). **La mayoría de los usuarios nunca necesita llamar a estos directamente** (`get_top` / `length_over_dim` ya los envuelven).

#### Ejemplo: centro de masa, puntos de frontera y estadísticas

Un círculo de radio 1.4: cinco puntos rojos marcan la media de vértices, el punto medio del trazado, el punto más lejano en la dirección UR, el cenit y el punto de referencia de ordenación; luego se imprimen en consola los valores de `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary`.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        c = Circle(radius=1.4, color=BLUE)   # un círculo de radio 1.4
        self.add(c)   # lo añade a la escena
        marks = VGroup()   # marcadores de puntos críticos
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # centro de masa y la familia de puntos de frontera (el cenit de un objeto plano cae en el centro)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # coloca un punto rojo en el punto crítico
            print(name, "=", p.round(2))   # imprime la coordenada para verificar
        self.add(marks)   # añade los marcadores a la escena
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # x más a la derecha / más a la izquierda
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # reduce max sobre x
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # concatenación de los vértices de la familia
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # puntos de muestreo del contorno
        win.play(FadeIn(marks), run_time=1.0)   # aparecen con fundido los puntos rojos
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: se colocan cinco puntos rojos en un círculo de radio 1.4 — `get_center_of_mass` (la media de vértices, que cae en el centro del círculo), `get_midpoint` (el punto al 50% del trazado, que cae en la **circunferencia**, ¡distinto del anterior!), `get_boundary_point(UR)` (el vértice más lejano en la dirección UR), `get_zenith` (un objeto plano no tiene grosor en z, así que cae en el centro) y `get_z_index_reference_point` (el punto de referencia de ordenación, también el centro). Después la consola imprime cuatro estadísticas de bajo nivel: la x más a la derecha/más a la izquierda, el máximo reducido sobre x, la forma de la concatenación familiar del array `points` (32, 3) y la forma de los puntos de muestreo del contorno (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> Nota:
>
> - `get_center_of_mass` es la **media de vértices** y `get_midpoint` es el **punto medio del trazado**; para un círculo uno está en el centro y el otro en la circunferencia, así que no los confunda.
> - `get_zenith` / `get_nadir` solo tienen sentido para objetos 3D.
> - `get_extremum_along_dim` / `reduce_across_dimension` son lo que sustentan métodos como `get_top`; devuelven `None` en lugar de 0 para un objeto vacío, así que proteja contra vacíos antes de usarlos en aritmética.

---

Véase también: [Posicionamiento](02-Posicionamiento.md) · [Updaters](08-Updaters-métodos-en-Mobject.md)
