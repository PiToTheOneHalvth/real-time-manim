# Copiar, derivar y estado

Esta sección cubre la copia de objetos, la conversión de un objeto en otro, el guardado y la restauración del estado, y las interfaces de interpolación y alineación que hay detrás de `Transform`.

De estos métodos, salvo `copy` (que devuelve un objeto nuevo) y `generate_target` (que devuelve `self.target`), todos devuelven self y se pueden encadenar.

## Parámetros

### copy

```python
def copy() -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (sin parámetros) | — | — | una copia profunda (incluidos todos los submobjects y estilos) |

> **Devuelve**: un objeto nuevo e independiente. La nueva copia **no aparece en la escena automáticamente** — añádala con `self.add(...)` a mano o pásesela a una animación; los cambios posteriores en el original no afectan a la copia.

#### Ejemplo: una copia profunda deja ambos independientes

Un cuadrado azul se copia en un gemelo rojo y después el original se vuelve verde — el gemelo permanece rojo, lo que demuestra que los dos son completamente independientes.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #el original
        self.add(sq)   #añadir a la escena
        twin = sq.copy()   #copia profunda: una copia independiente que no entra automáticamente en la escena
        twin.set_color(RED).shift(RIGHT * 2.0)   #recolorea la copia y la aleja: independiente del original
        self.add(twin)   #añade la copia a la escena
        win.play(FadeIn(twin), run_time=1.0)   #fundido de entrada de la copia
        win.play(sq.animate.set_color(GREEN), run_time=1.0)   #recolorea el original: la copia no se mueve en absoluto
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el cuadrado azul de la izquierda primero hace `copy()` de un gemelo, que se recolorea inmediatamente de rojo y se desplaza a la derecha antes de entrar en la escena (`copy` en sí no entra en la escena).

Después el **original** reproduce una animación de cambio a verde — la copia de la derecha no se mueve en absoluto y permanece roja. Eso es lo que significa «copia profunda»: los vértices, los colores y los submobjects son todos independientes, así que cambiar uno nunca afecta al otro.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> Nota: `copy` es una copia **profunda**, así que la copia también clona cualquier updater, por lo que recuerde llamar a `clear_updaters` antes de usarla.
>
> Para «dos copias idénticas que cambian en sincronía» use una referencia / `VGroup`; use `copy` solo cuando necesite cambios independientes.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | forma objetivo |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | conserva **su propia** altura/anchura/profundidad (escalando el objetivo proporcionalmente) |
| `match_center` | `bool` | `False` | conserva su propia posición central (de lo contrario, también adopta la posición del objetivo) |
| `stretch` | `bool` | `False` | ignora los tres `match_*` y **estira el objetivo a lo largo de cada una de las tres dimensiones** hasta su propia altura/anchura/profundidad (distorsiona) |

> **Devuelve**: self. `become` cambia la forma **instantáneamente** — llamarlo directamente no produce transición; solo con `.animate` se obtiene una animación.

#### Ejemplo: la posición de `become` y `stretch`

Un círculo primero se convierte en el rectángulo de la derecha directamente con `become` (tanto la forma como la posición se trasladan); después se convierte con `become` en el círculo pequeño de la izquierda con `match_center=True, stretch=True` — el círculo pequeño se estira hasta convertirse en una elipse de 3.0×1.4 mientras la posición se queda quieta.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #círculo
        self.add(circ)   #añadir a la escena
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #el rectángulo objetivo está a la derecha
        win.play(circ.animate.become(rect), run_time=1.2)   #la forma y la posición se convierten en las del objetivo
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3.0, se ha movido a la derecha
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #el círculo pequeño objetivo está a la izquierda
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=1.0)   #stretch estira el objetivo hasta su propio 3.0×1.4 (círculo pequeño → elipse), match_center mantiene la posición en el sitio
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3.0 1.4, posición sin cambios
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el primer `become(rect)` del círculo naranja — los vértices y el color se intercambian por los del rectángulo púrpura de la derecha, e incluso la **posición** se traslada (consola `width=3.0`, el centro se ha movido a la derecha).

La segunda llamada combina `match_center=True, stretch=True`: `stretch` estira el círculo pequeño objetivo hasta convertirlo en una elipse a lo largo de **su propio 3.0×1.4 actual**, mientras que `match_center` fija la posición en el sitio — así, el objetivo del círculo pequeño de la izquierda se convierte en una elipse verde azulada situada en la parte superior derecha.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> Nota: con `stretch=True` se ajustan **las tres dimensiones** para que coincidan con las propias, y los tres `match_*` dejan de tener efecto (en el código fuente la rama de `stretch` los sobrescribe directamente); sin `stretch`, `match_*` escala el objetivo **proporcionalmente**.
>
> Llamar a `become` directamente es un salto instantáneo; para una transición escriba `animate.become(...)` o `Transform`.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (ninguno toma parámetros) | — | — | el primero guarda posición/tamaño/color/estructura en `self.saved_state`; el segundo restaura con `become(saved_state)` |

> **Devuelve**: self. Llamar a `restore` sin un guardado previo lanza una excepción; puede llamar a `save_state` repetidamente para sobrescribir la instantánea.

#### Ejemplo: guardar y restaurar

El cuadrado de la esquina superior izquierda primero ejecuta `save_state`, después se escala, se vuelve verde y se desplaza a la derecha, y `animate.restore()` lo devuelve por completo al estado guardado.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #cuadrado azul
        self.add(sq)   #añadir a la escena
        sq.save_state()   #guarda posición/tamaño/color/estructura en saved_state
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=1.3)   #escala, se vuelve verde, se mueve a la derecha
        win.play(sq.animate.restore(), run_time=1.2)   #restaura al estado del momento de guardado
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el cuadrado azul de la izquierda primero hace `save_state()` de todo el conjunto — «posición, tamaño, color, estructura de vértices»; después, de una vez, se escala 1.8×, se vuelve verde y se desplaza a la derecha 3 unidades (tres cambios apilados en la misma cadena `animate`); finalmente `sq.animate.restore()` reproduce la animación de restauración — tamaño, color y posición vuelven todos al instante en que se guardó. Este es el patrón estándar de «salir a jugar y volver a casa con un clic».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> Nota: `save_state` es una **instantánea por referencia** (semántica de `become`), así que los cambios estructurales también se restauran; `restore()` sin una instantánea lanza una excepción directamente, así que no lo deje al azar dentro de una rama condicional. Varias llamadas a `save_state` sobrescriben la instantánea anterior; para varias ranuras, conserve usted mismo varias copias.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` usa `deepcopy`; el valor por defecto usa `copy()` |

> **Devuelve**: la propia instantánea `self.target` (¡no self!). Combínela con una animación `MoveToTarget` para «convertir el objeto en ella» — el estado objetivo puede cambiar cualquier cosa: posición, tamaño, color, submobjects.

#### Ejemplo: `generate_target` + `MoveToTarget`

Un cuadrado amarillo genera una instantánea objetivo; la instantánea se desplaza a la derecha, se escala y se recolorea, y `MoveToTarget` reproduce la animación del objeto convirtiéndose en ella.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #cuadrado amarillo
        self.add(sq)   #añadir a la escena
        sq.generate_target(use_deepcopy=False)   #genera la instantánea self.target (el objeto en sí no desaparece)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #organiza la forma objetivo en la instantánea
        win.play(MoveToTarget(sq), run_time=1.3)   #anima el objeto hacia la forma objetivo
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: después de `generate_target()`, el cuadrado amarillo contiene una instantánea adicional `self.target` (el objeto en sí sigue en pantalla); haga directamente sobre la **instantánea** los cambios que quiera — muévala a la derecha 3 unidades, escálela 1.6×, recolórela de verde azulado; finalmente `MoveToTarget(sq)` reproduce la animación del objeto «transicionando hacia el estado objetivo». Es más intuitivo que `Transform(object, copy)`: el estado objetivo es simplemente una instantánea que puede editar libremente.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> Nota: `generate_target` devuelve `self.target`, no self (asignarlo directamente cambiaría su objeto), así que tenga cuidado con las escrituras encadenadas. `use_deepcopy=True` va más allá (incluidos los atributos inmutables); el `copy()` por defecto suele ser suficiente.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | estado inicial / estado final |
| `alpha` | `float` | — | 0 = inicio, 1 = final |
| `*args` / `**kwargs` | `Any` | — | se reenvían al original interno de manim; `path_func` (`straight_path()`, la familia `arc_path`) sigue funcionando |

> **Devuelve**: self. La capa bajo `Transform`: convierte el objeto **instantáneamente** en el estado interpolado de los dos estados en `alpha`. RTM renombra el método original a `original_interpolate` en `compat.py` y lo envuelve: los recuentos de puntos no coincidentes ahora **hacen** `align_points` **automáticamente** (el comportamiento de arco de `path_func` del original no cambia).

#### Ejemplo: tomar un estado interpolado a mano

Un cuadrado verde conserva una copia de cada uno de sus estados inicial y final; `interpolate(s1, s2, 0.5)` toma el estado intermedio al instante, y después `become(s2)` compara con el final.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=GREEN, side_length=1.2)   #cuadrado verde
        self.add(sq)   #añadir a la escena
        win.play(Wait(0.9))   #ver el estado inicial
        s1 = sq.copy()   #estado inicial
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #estado final
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #toma directamente el estado interpolado en alpha=0.5 (instantáneamente)
        win.play(Wait(1.0))   #ver el estado intermedio
        win.play(sq.animate.become(s2), run_time=0.9)   #luego anima hasta el estado final para comparar
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el cuadrado verde en el centro del lienzo primero se pausa durante 0.9 s (el inicio), luego dos `copy` definen los estados de inicio y final (desplazado 2.5 a la derecha, escalado 1.5×, girado 45°); `interpolate(s1, s2, 0.5, straight_path())` lo coloca **al instante** exactamente a la mitad (posición/tamaño/ángulo justo en el punto medio), luego se mantiene durante 1.0 s; Por último, `animate.become(s2)` lo anima hasta el final, lo que facilita la comparación de la diferencia de posición entre el «estado intermedio» y el «estado final».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> Nota:
>
> - `interpolate` es una función **instantánea** (se aplica en un solo fotograma); para una transición continua, pásesela a `Transform` / `MoveToTarget`, que la llaman una vez por fotograma.
> - Una discrepancia en el recuento de puntos entre los tres genera un error — llame a `align_points` antes de interpolar entre formas (véase más abajo).
> - `alpha` puede ir más allá de 0–1 (extrapolación), pero eso generalmente no es recomendado.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto de referencia |
| `dim` | `int` | — | solo `match_dim_size`: `0` anchura, `1` altura, `2` profundidad |
| `**kwargs` | `Any` | — | se pasan a `rescale_to_fit`, como `stretch=True` |

> **Devuelve**: self. Por defecto escala **proporcionalmente** al mismo tamaño que la referencia (`match_width` cambia anchura y altura a la vez); `stretch=True` ajusta solo esa dimensión.

#### Ejemplo: coincidencia proporcional frente a estirada

Un rectángulo gris actúa como regla: `match_width` del cuadrado azul escala proporcionalmente a la misma anchura (la altura pasa a 2.6); `match_dim_size(ref, 1, stretch=True)` del cuadrado rojo aplasta solo la altura para que coincida.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #el rectángulo de referencia
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #la comparación proporcional
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #la comparación estirada
        self.add(ref, m1, m2)   #añadir a la escena
        win.play(m1.animate.match_width(ref), run_time=1.0)   #escala proporcionalmente a la anchura de la referencia
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=1.0)   #match_dim_size: dim=1, aplasta solo esta dimensión
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   #match_depth: una operación segura sin efecto para objetos planos (todas las longitudes de dimensión son 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #sin cambios
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: un rectángulo gris (2.6×1.0) actúa como regla.

- `match_width(ref)` del cuadrado azul escala **proporcionalmente** a una anchura de 2.6, así que la altura también pasa a 2.6 (consola `2.6 2.6`).
- `match_dim_size(ref, 1, stretch=True)` del cuadrado rojo — `dim=1` significa altura y `stretch=True` aplasta solo esa dimensión, convirtiendo el cuadrado de 1.8 en una barra plana de 1.8×1.0.
- Finalmente `match_depth` es una operación segura sin efecto para objetos planos (la anchura no cambia).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> Nota: esta familia es la versión de `rescale_to_fit` que «usa a otro como regla» — `match_width` equivale a `rescale_to_fit(reference.width, 0)`. `match_width` / `match_height` son proporcionales por defecto; para forzar una sola dimensión debe pasar `stretch=True` explícitamente.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto de referencia |
| `dim` | `int` | — | solo `match_coord`: `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | qué punto clave propio usar para alinear (`DOWN` = alinear el borde inferior) |
| `copy_submobjects` | `bool` | `True` | un parámetro conservado por compatibilidad de firma |

> **Devuelve**: self. `match_coord` establece la coordenada de su propio punto clave a lo largo de una dimensión en la de la referencia (`match_x` y compañía no son más que azúcar sintáctico para ello); `match_points` **copia los vértices directamente** (tanto la forma como el tamaño adoptan los de la referencia); `align_points` solo alinea el **recuento de vértices** (un requisito previo de la interpolación de `Transform`) sin cambiar la apariencia visible.

#### Ejemplo: coincidencia de coordenadas, copia de vértices y alineación del recuento de puntos

Un círculo gris actúa como referencia: `match_x` del cuadrado azul (alinear x), `match_coord(ref, 1, direction=DOWN)` del cuadrado rojo (alinear el borde inferior); `match_points(ref)` del círculo pequeño lo convierte en el mismo círculo que la referencia, y después `align_points` imprime ambos recuentos de puntos.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #el círculo de referencia
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #la comparación de alineación en x
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #la comparación de alineación del borde en y
        self.add(ref, m1, m2)   #añadir a la escena
        win.play(m1.animate.match_x(ref), run_time=1.0)   #match_x: alinea x con el centro de la referencia
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=1.0)   #match_coord: dim=1, alinea por el borde inferior
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x es el mismo
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #el círculo que se va a remodelar
        win.play(FadeIn(mp), mp.animate.match_points(ref), run_time=1.0)   #fade in first, then copy the points -- don't let it pop in
        print("after match_points width =", round(mp.width, 2))   #1.6, coincide con la referencia
        mp.align_points(ref)   #align_points: alinea los recuentos de vértices (un requisito previo de la interpolación)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #ambos iguales
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el círculo gris de la esquina superior derecha actúa como referencia.

- `match_x(ref)` del cuadrado azul mueve solo x para coincidir con el centro del círculo (y no se mueve).
- `match_coord(ref, 1, direction=DOWN)` del cuadrado rojo alinea y usando el punto clave `DOWN` — su **borde inferior** se alinea con el borde inferior del círculo (la consola imprime las coordenadas x/y de ambos centros para comprobarlo).
- El círculo pequeño de la esquina superior izquierda tiene solo la mitad del radio de la referencia, y `match_points(ref)` copia por completo el **array de vértices** de la referencia, por lo que el círculo pequeño se convierte al instante en el mismo círculo que la referencia (anchura 1.6).
- `align_points(ref)` alinea los recuentos de vértices en ambos lados e imprime 32 puntos en cada uno — exactamente lo que hace `Transform` antes de interpolar entre formas.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> Nota:
>
> - `match_coord` alinea la coordenada de **una dimensión**, no toda la posición.
> - `match_points` copia **todos los vértices** (todo lo que queda fuera de la estructura de color), así que un círculo adopta exactamente el círculo del otro.
> - `align_points` solo garantiza que coincidan los recuentos de puntos; la apariencia puede mostrar momentáneamente un desajuste de relleno en el intermedio, así que generalmente solo se usa como paso previo para animaciones.

---

Véase también: [Sintaxis de animate](07-La-sintaxis-.animate.md) | [Updaters](08-Updaters-métodos-en-Mobject.md)
