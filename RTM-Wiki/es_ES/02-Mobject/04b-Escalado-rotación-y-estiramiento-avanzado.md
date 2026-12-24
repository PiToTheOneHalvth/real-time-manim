# Escalado, rotación y estiramiento (avanzado)

Ajuste a un tamaño objetivo y transformaciones personalizadas por punto: dimensionar un mobject según una métrica como «width = 7», o aplicar su propio mapeo a cada vértice. Todos los métodos siguientes devuelven `self`.

## Parámetros

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `length` | `float` | — | longitud objetivo |
| `dim` | `int` | — | **solo** `0`=ancho, `1`=alto, `2`=profundidad |
| `stretch` | `bool` | `False` | `False` escala proporcionalmente a esa longitud; `True` estira solo esta dimensión hasta esa longitud (distorsiona) |
| `**kwargs` | `Any` | — | se pasan al `scale` / `stretch` subyacente (como `about_point=`) |

> **Devuelve**: self. Esta es la entrada general para «**la longitud de una dimensión**»: los seis métodos `scale_to_fit_*` / `stretch_to_fit_*` son todos azúcar sintáctico para ella.

#### Ejemplo: `rescale_to_fit` proporcional vs. estirado

A un cuadrado de 1×1 primero se le fija el ancho en 4 (`stretch=False`, proporcional, así que la altura también pasa a ser 4); después se fuerza su altura a 1 (`stretch=True`, el ancho sigue siendo 4).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #un cuadrado de 1×1
        self.add(sq)   #añadir a la escena
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=1.2)   #establecer el ancho en 4.0: stretch=False, proporcional
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=1.2)   #forzar la altura a 1.0: aplastar solo esta dimensión
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: un cuadrado de 1×1 llama primero a `rescale_to_fit(4.0, 0)`; `dim=0` significa un ancho objetivo de 4, y `stretch=False`, así que escala proporcionalmente y convierte el cuadrado en un cuadrado grande de 4×4 (consola `4.0 4.0`); después, `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` fija la altura objetivo en 1, `stretch=True` aplasta solo esa dimensión y deja una barra plana de 4×1 (consola `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> Nota: con `stretch=False` (el valor por defecto), el escalado es proporcional a lo largo de esa dimensión y las otras dos lo siguen; `dim=2` (profundidad) no tiene efecto en objetos planos y solo se usa en 3D. Para el caso habitual de «hacer que el ancho sea 5», escribir directamente `stretch_to_fit_width(5)` o `scale_to_fit_width(5)` es más cómodo; véase la sección siguiente.

### scale_to_fit_* / stretch_to_fit_* (seis de ellos)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | tamaño objetivo |
| `**kwargs` | `Any` | — | se pasan (como `about_point=`) |

> **Devuelve**: self. **`scale_*` conserva la relación de aspecto** (equivalente a `rescale_to_fit(..., stretch=False)`), mientras que **`stretch_*` distorsiona** (ajusta solo esa dimensión, equivalente a `stretch=True`). `*_depth` es un no-op seguro para objetos 2D.

#### Ejemplo: `scale_to_fit` vs `stretch_to_fit`

Dos rectángulos de 1×1: el de la izquierda usa `scale_to_fit_*` (proporcional; la segunda llamada anula la primera y vuelve a 1×1), el de la derecha usa `stretch_to_fit_*` (distorsionante; termina en 3×1).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #izquierda: la pareja que conserva la relación de aspecto
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #derecha: la pareja que distorsiona
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #añadir a la escena
        cap = Text("scale_to_fit_width(3.0) -> uniform, height becomes 3", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #left: uniform scale
        self.add(cap)
        win.play(a.animate.scale_to_fit_width(3.0), run_time=1.2)   #uniform: width 3 makes height 3
        win.play(Wait(0.6))   #pause: it is 3×3 now
        cap.become(Text("scale_to_fit_height(1.0) -> uniform, width returns to 1", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        a.scale_to_fit_height(1.0)   #proporcional: establecer la altura en 1; el ancho vuelve también a 1
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(Wait(1.0))   #instant methods also need a pause or they look like a jump
        cap.become(Text("stretch_to_fit_width(3.0) -> width only, height unchanged", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=1.2)   #width only, height unchanged
        win.play(Wait(0.6))
        cap.become(Text("stretch_to_fit_height(1.0) -> height only, width stays 3", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        b.stretch_to_fit_height(1.0)   #aplastar solo la altura
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(1.0))
        win.play(Wait(1.6))
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: dos rectángulos de 1×1 uno al lado del otro pasan por las mismas dos llamadas de «ajustar al tamaño» para compararlos. El azul de la izquierda usa `scale_to_fit_*`: fijar el ancho en 3 lo convierte en 3×3 porque **se conserva la relación de aspecto**, y luego fijar la altura en 1 encoge todo de nuevo a 1×1; el rojo de la derecha usa `stretch_to_fit_*`: fijar el ancho en 3 estira solo el ancho (una barra plana de 3×1), y fijar la altura en 1 lo deja como ya estaba. La consola imprime `1.0 1.0` y `3.0 1.0`: uno conserva la proporción, el otro conserva una sola dimensión.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> Nota: los **nombres de las dos familias difieren en una sola letra**, y una errata distorsiona el objeto: use `scale_to_fit_*` para conservar la forma y `stretch_to_fit_*` para controlar una dimensión con precisión. `*_depth` es seguro para objetos 2D (`length_over_dim(2)` es 0, así que no hay división por cero: un no-op probado).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | se pasan a `rotate` (como `about_point=`) |

> **Devuelve**: self. Equivalente a `rotate(TAU / 14, RIGHT + UP, **kwargs)`: una rotación de 360°/14 ≈ 25.7° alrededor del eje diagonal, el «ángulo de visualización natural» para objetos 3D.

#### Ejemplo: posar con `pose_at_angle`

Un triángulo posado a 25.7° alrededor del eje diagonal (su caja envolvente se encoge tras la proyección oblicua); el triángulo gris de la derecha permanece quieto como referencia.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #el triángulo que se posa
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #la referencia sin posar
        self.add(tri, flat)   #añadir a la escena
        print("before pose: width =", round(tri.width, 2))   #ancho antes de posar
        win.play(tri.animate.pose_at_angle(), run_time=1.3)   #equivalente a rotate(TAU/14, RIGHT + UP)
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #más pequeño tras la proyección oblicua
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el triángulo amarillo ejecuta `pose_at_angle()`, una rotación de 25.7° alrededor del eje diagonal `RIGHT + UP`, que inclina el objeto y se muestra en un lienzo 2D como un aplastamiento oblicuo; la consola imprime un ancho que se reduce de 2.08 a 1.98. El triángulo gris de la derecha permanece como está para comparar, y la diferencia entre los dos contornos en pantalla es exactamente este ángulo.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> Nota: el nombre es un poco engañoso: solo «se ve bien bajo un punto de vista 3D». En un lienzo 2D simplemente aplasta el objeto de forma oblicua; su propósito real es dar a los objetos 3D, como cubos y esferas, un ángulo por defecto. El eje es `RIGHT + UP` (la diagonal superior derecha) y el ángulo está fijado en `TAU / 14`; para cambiar el ángulo, use `rotate` directamente.

### apply_function / apply_matrix / apply_complex_function (y las dos variantes de posición)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | callable | — | un mapeo de punto a punto `f(point) -> point` (`apply_matrix` toma una matriz; `apply_complex_function` trata `(x, y)` como un número complejo) |
| `about_point` | point or `None` (keyword) | `None` | el punto de referencia de la transformación; si se omite, toma por defecto **el origen**. En ManimCE 0.21 sin parchear, `VMobject.apply_function` / `apply_complex_function` **lo ignoran silenciosamente** (un error upstream); dentro de un proceso RTM **sí se respeta** (la copia embebida lo reenvía, además de un parche en tiempo de ejecución en `homotopy.py`; véase la nota). Todos los ejemplos deforman alrededor del origen para poder compararse fotograma a fotograma con CE sin parchear |
| `about_edge` | vector or `None` (keyword) | `None` | el borde de referencia de la transformación |

> **Devuelve**: self. Los tres primeros actúan sobre **cada vértice** (una deformación real); los dos últimos solo mueven **centros** (`apply_function_to_position` mueve el centro del propio mobject, `apply_function_to_submobject_positions` mueve el centro de cada submobject) y no cambian la forma.

#### Ejemplo: cinco transformaciones por punto / de posición

Tres círculos demuestran, por turnos, un cizallamiento por punto (`apply_function`), un cizallamiento matricial (`apply_matrix`) y un mapeo complejo (`apply_complex_function`); **todos deforman alrededor del origen** y luego se desplazan; los dos puntos de abajo demuestran las dos variantes de posición que solo mueven el centro.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #primer círculo: deformar primero en el origen
        self.add(c1)   #añadir a la escena
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=1.2)   #mapeo por punto: y aumenta con x = un cizallamiento
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.9)   #tras deformar, moverlo a la parte superior izquierda
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #segundo círculo: también primero en el origen
        self.add(c2)   #añadir a la escena
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=1.2)   #transformación lineal: cizallamiento
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.9)   #tras deformar, moverlo al centro superior
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #tercer círculo: también primero en el origen
        self.add(c3)   #añadir a la escena
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=1.2)   #mapeo complejo: el círculo se convierte en una forma de judía
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.9)   #tras deformar, moverlo a la parte superior derecha
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #un punto cuyo centro se mueve solo
        self.add(d1)   #añadir a la escena
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=1.0)   #mover solo su propio centro
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #dos submobjects
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #añadir a la escena
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=1.0)   #desplazar el centro de cada submobject en su propia cantidad
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: los tres círculos **se deforman primero en el origen y luego se desplazan**: el `apply_function` del círculo azul eleva la y de cada punto según su x (el círculo se sesga en un cizallamiento), el `apply_matrix` del círculo rojo aplica un cizallamiento con una matriz 3×3 (el mismo sesgo, escrito de forma más matemática), y `apply_complex_function` del círculo verde trata `(x, y)` como un número complejo y aplica el mapeo `0.5·e^{z}` (el círculo se convierte en una forma de judía); después cada uno se coloca arriba a la izquierda / arriba al centro / arriba a la derecha con un solo `move_to`. En la fila inferior, `apply_function_to_position` del punto amarillo solo traslada su propio centro (un punto no tiene forma que deformar), y la pareja turquesa usa `apply_function_to_submobject_positions` para mover el centro de cada submobject 0.8 hacia arriba manteniendo el espaciado.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> Nota: **un error upstream de ManimCE 0.21 sin parchear; corregido en el lado RTM**.
>
> La implementación de `VMobject.apply_function` descarta `about_point` / `about_edge` (internamente solo llama a `super.apply_function(function)`), así que **en CE sin parchear** `apply_function` y `apply_complex_function` sobre objetos vectoriales como `Circle` / `Square` / `Text` **no surten efecto aunque se pase `about_point`**: siempre usan el origen (en las pruebas el objeto sale despedido por completo); `apply_matrix` y `apply_points_function_about_point` no se ven afectados y respetan el punto de referencia con normalidad.
>
> **En un proceso RTM esto no se cumple**: la copia embebida `real_time_manim/manim/mobject/types/vectorized_mobject.py` ya reenvía el punto de referencia a `super`, y el parche idempotente en tiempo de ejecución de `animations/homotopy.py` también corrige el caso en el que se importó primero un manim externo, así que bajo RTM `apply_function(about_point=)` sí se respeta. Los ejemplos mantienen el apaño de «**mover el objeto al origen y luego deformar**» solo para compararse fotograma a fotograma con CE sin parchear.
>
> Las dos funciones de «posición» cambian el centro **al instante**; solo se obtiene una transición al combinarlas con `.animate`. No cambian la forma; para cambiar la forma, use las tres primeras.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | callable | — | una función que procesa un **arreglo de puntos** en bloque: `f(points) -> points`, donde `points` tiene forma `(N, 3)` |
| `about_point` | point or `None` | `None` | el punto de referencia de la transformación |
| `about_edge` | vector or `None` | `None` | el borde de referencia de la transformación |

> **Devuelve**: self. Internamente sigue tres pasos — «trasladar al punto de referencia → aplicar `func` → trasladar de vuelta» — y es la **base compartida** de casi todas las transformaciones geométricas, como `scale` / `rotate` / `stretch`. En el día a día, `scale` / `rotate` bastan; úselo directamente solo cuando necesite cambiar un bloque entero de puntos a la vez.

#### Ejemplo: procesar un arreglo de puntos en bloque

Una línea horizontal primero multiplica su arreglo de puntos por 1.6 alrededor de su propio centro (escalando todo), y luego traslada todo hacia abajo 1.4.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #un segmento horizontal
        ln.shift(UP * 1.5)
        self.add(ln)   #añadir a la escena
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=1.2)   #procesar puntos en bloque: escalar 1.6 alrededor del centro
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=1.2)   #traslación en bloque: desplazar todo hacia abajo
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: una línea horizontal llama primero a `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` — multiplica el **arreglo de puntos completo** (forma `(N, 3)`) por 1.6; como el punto de referencia es el centro de la propia línea, el efecto es un escalado proporcional alrededor de ese centro. La segunda llamada pasa `lambda pts: pts + [0, -1.4, 0]` para desplazar todo el bloque de puntos 1.4 hacia abajo (la traslación es insensible al punto de referencia). `func` recibe el arreglo entero a la vez, calculando todos los puntos de una vez; más rápido que un bucle por punto sobre `f(point)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> Nota: `func` toma y devuelve un arreglo `(N, 3)` y **debe devolver la misma forma**; cambiar el número de puntos estropea el renderizado. Su diferencia con `apply_function` es «el bloque entero de puntos a la vez» frente a «una callback por punto»: lo primero es más fluido para escalar/trasladar objetos completos, lo segundo para calcular a partir de la posición de cada punto. Para una «transformación personalizada», prefiera primero los métodos listos para usar `scale` / `stretch`.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `count` | `int` | — | cuántas veces se repite la secuencia de vértices (solo `repeat`) |

> **Devuelve**: self. `repeat(n)` copia la secuencia de vértices n veces tal cual; **el aspecto no cambia** mientras el número de puntos se duplica, lo que puede hacer más suaves algunas animaciones de transición; `reverse_points()` intercambia el inicio y el final de la trayectoria (normalmente también deja el aspecto sin cambios, pero `get_start` / `point_from_proportion` se invierten). Ambos actúan sobre todo el árbol de la familia.

#### Ejemplo: `reverse_points` invierte la dirección, `repeat` duplica el número de puntos

Un arco abierto: un punto rojo marca el punto al 25% de la trayectoria y, tras `reverse_points()`, salta al otro extremo del arco al invertirse la dirección; después, `repeat(2)` lleva el número de puntos de 32 a 64.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #un arco abierto: inicio y final claramente distintos
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #un marcador al 25% de la trayectoria
        self.add(arc, mark)   #añadir a la escena
        arc.reverse_points()   #invertir la dirección de la trayectoria: inicio y final se intercambian (el aspecto del arco no cambia)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=1.0)   #el punto al 25% salta al otro extremo con la dirección
        print("points before repeat =", len(arc.points))   #el número de puntos tras la inversión
        arc.repeat(2)   #repetir la secuencia de vértices dos veces: el aspecto no cambia
        print("points after repeat =", len(arc.points))   #duplicado
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: sobre un arco amarillo de 252°, el punto rojo marca la posición «25% del camino desde el inicio» (la parte superior derecha del arco). `reverse_points()` intercambia el inicio y el final de la trayectoria; la forma del arco no cambia en absoluto, pero «25%» ahora se cuenta desde el **nuevo inicio** (el antiguo final), así que el punto rojo salta a la parte inferior izquierda del arco: prueba visual del cambio de dirección. Después, `repeat(2)` vuelve a pegar la secuencia de vértices tal cual, el arco se ve idéntico y la consola imprime el número de puntos pasando de 32 a 64.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> Nota: `repeat` / `reverse_points` cambian la **secuencia de puntos**, no el aspecto, así que no espere que la imagen cambie (los ejemplos lo verifican imprimiendo el número de puntos y la posición del punto). Tras una inversión, `get_start()` / `get_end()` se intercambian, y `point_from_proportion` / `proportion_from_point`, que dependen de la dirección de la trayectoria, calculan todos a lo largo de la nueva dirección; tras `repeat` también cambia el significado de la proporción que se pasa a `point_from_proportion` (la trayectoria ahora está duplicada), así que recuerde no seguir usando proporciones antiguas como anclas.

---

Véase también: [Escalado, rotación y estiramiento](04-Escalado-rotación-y-estiramiento.md) | [Medición](03-Medición-lectura-de-tamaños-y-posiciones.md)
