# Escalado, rotación y estiramiento

Escale un objeto de forma uniforme, rótelo, refléjelo y estírelo a lo largo de una dimensión. Todos los métodos siguientes devuelven `self` y se pueden encadenar.

## Parámetros

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | factor de escala. **Acepta** `0<\|a\|<1` para encoger, `>1` para agrandar, y un **valor negativo invierte** |
| `about_point` | punto o `None` (palabra clave) | `None` | punto respecto al cual escalar; `None` usa el centro propio |
| `about_edge` | vector o `None` (palabra clave) | `None` | borde respecto al cual escalar (p. ej., `DOWN` mantiene fijo el borde inferior) |

> **Devuelve**: `self`. `about_point` / `about_edge` **deben pasarse por palabra clave**; cuando se dan ambos, `about_point` prevalece.

#### Ejemplo: tres pivotes para `scale`

El cuadrado azul se escala primero 1,6× respecto a su propio centro, luego se reduce respecto a un punto rojo (el punto permanece quieto) y, por último, se escala respecto al borde inferior (el borde inferior permanece fijo).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # cuadrado azul
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # marcador para el pivote de escalado
        self.add(sq, anchor)   # añadirlos a la escena
        win.play(sq.animate.scale(1.6), run_time=1.2)   # por defecto escala respecto a su propio centro
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=1.2)   # escalar respecto al punto rojo: la posición del punto no cambia
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=1.2)   # escalar respecto al borde inferior: el borde inferior permanece fijo
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el cuadrado azul se escala en tres pasos y el punto rojo es un marcador visual del «pivote».

- El primer paso no añade argumentos y escala 1,6× respecto a **su propio centro**.
- El segundo, `about_point=RIGHT * 2.5`, reduce 0,6× respecto al punto rojo: el punto nunca se mueve y el cuadrado se encoge hacia él.
- El tercero, `about_edge=DOWN`, escala 1,8× respecto al borde inferior, por lo que el borde inferior permanece fijo y el cuadrado crece hacia arriba.

La diferencia entre los tres pivotes es evidente en pantalla.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> Nota: un `scale_factor` negativo hace «escalar + voltear», es decir, escala efectivamente en la dirección negativa; en general `flip` es más directo si se quiere voltear. `scale` es una transformación puramente geométrica, por lo que el grosor del trazo **no** aumenta con ella (para escalar también el ancho de línea, use algo como `scale_stroke` o ajuste `stroke_width` después).

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `angle` | `float` | — | radianes. **Acepta** `PI / 2`, `90 * DEGREES` (los dos son equivalentes) |
| `axis` | vector | `OUT` | dirección del eje de rotación; una rotación 2D en el plano usa el valor predeterminado `OUT`, y solo se cambia el eje para una **rotación 3D** |
| `about_point` | punto o `None` (palabra clave) | `None` | punto respecto al cual rotar; `None` usa el centro propio |
| `about_edge` | vector o `None` (palabra clave) | `None` | borde respecto al cual rotar |
| `**kwargs` | `Any` | — | el `Mobject.rotate` base ignora estas palabras clave; pero las clases reales como `Square`/`Circle` pasan por `VMobject.rotate`, que **no tiene el parámetro `**kwargs`**, por lo que un kwarg adicional lanza `TypeError` inmediatamente |

> **Devuelve**: `self`. `rotate_about_origin(angle, axis)` es equivalente a `rotate(angle, axis, about_point=ORIGIN)`, es decir, rota respecto al **origen de la escena** en lugar del centro propio.

#### Ejemplo: la diferencia entre `rotate` y la animación `Rotate`

El rectángulo primero gira 90° con `animate.rotate` (tenga en cuenta que esto es una interpolación, no un giro continuo), luego gira 60° respecto a un punto dado, después gira 180° de forma continua con la animación `Rotate` y, finalmente, gira 90° respecto al origen con `rotate_about_origin`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # un rectángulo: fácil de ver cuando gira
        self.add(rect)   # añadirlo a la escena
        win.play(rect.animate.rotate(90 * DEGREES), run_time=1.2)   # girar 90° respecto a su propio centro (radianes = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=1.2)   # girar respecto a un punto dado
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=1.5)   # "animate.rotate" solo interpola; para un giro continuo use la animación Rotate
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=1.2)   # rotar respecto al origen de la escena (0, 0, 0)
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el rectángulo verde pasa por cuatro pasos.

- `animate.rotate(90°)` gira respecto a su propio centro (lo que se ve en pantalla es una interpolación de «fundido» transversal, con los fotogramas intermedios aplastados, ¡no un giro a través del movimiento!).
- `about_point=LEFT * 2` hace que gire 60° respecto al punto de la izquierda, barriendo un abanico.
- `Rotate(rect, angle=180°)` es una **clase de animación** y gira continuamente media vuelta en pantalla.
- Por último, `rotate_about_origin(90°)` lo hace girar 90° respecto al origen en el centro del fotograma.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> Nota: `.animate.rotate(...)` solo **interpola al estado rotado** (una transición lineal de punto a punto, con los fotogramas intermedios colapsando), no gira continuamente por ángulo; para un giro real use las clases de animación `Rotate` / `Rotating`. `axis` es un parámetro 3D, y cambiarlo en 2D normalmente no tiene efecto visible (una excepción es 180° respecto al eje `RIGHT`, que equivale a un espejo de arriba abajo; véase `flip`).

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `axis` | vector | `UP` | eje de espejo (rotar 180° respecto a él). `UP` (eje vertical) = espejo **izquierda-derecha**, `RIGHT` (eje horizontal) = espejo **arriba-abajo**: contraintuitivo |
| `about_point` | punto o `None` (palabra clave) | `None` | pivote del espejo; `None` usa el centro propio |
| `about_edge` | vector o `None` (palabra clave) | `None` | borde del pivote del espejo |

> **Devuelve**: `self`. La implementación es simplemente `rotate(PI, axis, ...)`: rotar 180° respecto a `axis`, así que `axis` es el **eje de rotación**, no «el borde que se voltea».

#### Ejemplo: la dirección de los dos ejes de `flip`

Una línea alta a la derecha y baja a la izquierda: `axis=UP` la voltea a alta-izquierda/baja-derecha (un espejo izquierda-derecha), luego `axis=RIGHT, about_point=RIGHT * 2` la vuelve a voltear a alta-derecha/baja-izquierda (un espejo arriba-abajo respecto a un pivote a la derecha).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # una línea alta a la derecha y baja a la izquierda: un espejo es fácil de ver
        self.add(s)   # añadirla a la escena
        win.play(s.animate.flip(axis=UP), run_time=1.2)   # girar 180° respecto al eje vertical = un espejo izquierda-derecha
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=1.2)   # girar 180° respecto al eje horizontal = un espejo arriba-abajo, pivote a la derecha
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: una línea amarilla alta a la derecha y baja a la izquierda sirve como «flecha»: `flip(axis=UP)` la voltea 180° respecto al eje vertical y la línea queda alta-izquierda/baja-derecha (intercambiados **izquierda-derecha**); luego `flip(axis=RIGHT, about_point=RIGHT * 2)` la voltea 180° respecto al eje horizontal con el pivote a la derecha, así que la línea vuelve a alta-derecha/baja-izquierda, pero toda la línea se desplaza a la derecha porque el pivote está a la derecha. Los dos pasos dejan claro que «axis es el eje de rotación».

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> Nota: `axis=UP` es un espejo **izquierda-derecha** y `axis=RIGHT` es un espejo **arriba-abajo**; no lo interprete como «el borde al que apunta `axis` es el que se voltea»; es el eje de rotación (girar media vuelta respecto a un eje vertical intercambia naturalmente izquierda y derecha). Para dar a un texto una reflexión (voltearlo verticalmente), use `flip(axis=RIGHT)`.

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `factor` | `float` | — | factor de estiramiento a lo largo de esa dirección (no conserva la relación de aspecto) |
| `dim` | `int` | — | **solo** `0`=x, `1`=y, `2`=z |
| `about_point` | punto o `None` (palabra clave) | `None` | punto de referencia; `None` usa el centro propio |
| `about_edge` | vector o `None` (palabra clave) | `None` | borde de referencia |
| `point` | punto | — | solo para `stretch_about_point`: el punto que permanece fijo (forma de argumento posicional) |

> **Devuelve**: `self`. `stretch_about_point(factor, dim, point)` es la forma de argumento posicional de `stretch(factor, dim, about_point=point)`. Es lo que respalda métodos como `stretch_to_fit_width`.

#### Ejemplo: estiramiento en una sola dimensión con `stretch`

El cuadrado morado se estira primero 2,2× horizontalmente, luego se aplasta a la mitad verticalmente respecto al origen y, por último, se estira hacia la derecha con `stretch_about_point`, manteniendo fijo el extremo izquierdo.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # cuadrado morado
        self.add(sq)   # añadirlo a la escena
        win.play(sq.animate.stretch(2.2, 0), run_time=1.2)   # estirar solo horizontalmente: dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=1.2)   # dim=1 aplastar, respecto al origen
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=1.2)   # estirar a la derecha, extremo izquierdo fijo
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el cuadrado morado se estira una dimensión a la vez: `stretch(2.2, 0)` escala 2,2× solo en x (convirtiéndose en una barra plana); `stretch(0.5, 1, about_point=ORIGIN)` lo aplasta a la mitad en y, con el **origen** como pivote (el borde inferior del cuadrado sube); `stretch_about_point(1.8, 0, sq.get_left())` usa el borde izquierdo como punto fijo y estira hacia la derecha, fijando el extremo izquierdo del cuadrado en su sitio. Solo se mueve una dimensión en todo momento y la otra permanece perfectamente quieta: esa es la diferencia esencial con `scale`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> Nota: `stretch` **no conserva la relación de aspecto**, `scale` sí; para ajustes de tamaño objetivo como «el ancho pasa a ser 5», use `stretch_to_fit_width` / `scale_to_fit_width` (véase [04b-Escalado-Rotación-y-Estiramiento-Avanzado](04b-Escalado-rotación-y-estiramiento-avanzado.md)). `dim` es un eje absoluto (`0`/`1`/`2`), así que estirar un objeto rotado sigue tirando a lo largo del eje de coordenadas del mundo y lo distorsiona.

---

Véase también: [Escalado, rotación y estiramiento (avanzado)](04b-Escalado-rotación-y-estiramiento-avanzado.md) · [Posicionamiento](02-Posicionamiento.md)
