# Utilidades de updater (nivel de módulo)

Funciones de conveniencia a nivel de módulo que proporciona `manim.animation.updaters`: redibujar en una línea, traslación/rotación constante y convertir una animación en un updater.

## Parámetros

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | callable sin parámetros | — | una función de fábrica que devuelve un nuevo `Mobject` |

> **Devuelve**: el `Mobject` con su updater ya adjunto (es decir, el primer resultado de `func()`); basta con hacer `self.add(...)`. La forma estándar de hacer que un `ValueTracker` impulse "una forma que depende del valor actual": en cada fotograma se vuelve a ejecutar la fábrica y su resultado se `become`.

#### Ejemplo: un punto sobre una pista

Un `ValueTracker` se desplaza a lo largo de una pista y `always_redraw` redibuja un punto a partir del valor actual en cada fotograma: la posición del punto sigue al número en tiempo real.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        alpha = ValueTracker(0.0)   #value tracker
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   #un trozo de pista
        self.add(track)   #añadir a la escena
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   #redibujar el punto a partir del valor actual en cada fotograma
        self.add(bead)   #añadir a la escena (el valor devuelto es el objeto con su updater adjunto)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   #impulsar el tracker: el punto viaja de forma constante por la pista
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: la pista gris va de `x=-3` a `x=+3`; mientras el `ValueTracker` se anima de 0 a 6, `always_redraw(lambda: Dot(...))` construye un punto completamente nuevo **en cada fotograma**; su posición se calcula a partir de `alpha.get_value()` y se aplica con `become` sobre el punto anterior.

El efecto es un punto rojo que se desliza de forma constante por la pista: el número cambia y la forma siempre se calcula y se dibuja en el sitio. Esta es la postura estándar para "una forma que depende de algún valor cambiante".

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> Nota: la función de fábrica debe devolver un **objeto nuevo** y se ejecuta en cada fotograma; por eso no conviene poner en ella trabajo pesado (como construir un `Text` cada vez).
>
> El objeto devuelto por `always_redraw` también puede ir directamente a una animación de `play` (como `TransformFromCopy`); internamente no es más que `add_updater` + `become`.

### always / f_always (funciones a nivel de módulo)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `method` | método vinculado | — | debe ser un método de una instancia de `Mobject`; de lo contrario, la aserción falla |
| `*args` | cualquiera | — | parámetros fijos, evaluados una vez en el momento de adjuntar (solo `always`) |
| `*arg_generators` | callables sin parámetros | — | generadores de argumentos que se llaman una vez por fotograma y luego se pasan al método destino (solo `f_always`) |

> **Devuelve**: el `Mobject` al que pertenece el método. Tiene el mismo nombre que la propiedad `Mobject.always`, pero **es otra cosa**; los parámetros de `always` se evalúan una vez en el momento de adjuntar, mientras que los de `f_always` se evalúan en cada fotograma: esa es la única diferencia entre ambos.

#### Ejemplo: una etiqueta que sigue por línea

`always(tag.next_to, sq, UP, ...)` mantiene la etiqueta amarilla permanentemente encima del cuadrado; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` usa generadores de argumentos para mantener la etiqueta verde debajo.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   #cuadrado azul
        self.add(sq)   #añadir a la escena
        tag = Text("always", font_size=24, color=YELLOW)   #la etiqueta superior
        always(tag.next_to, sq, UP, buff=0.3)   #always: parámetros evaluados una vez en el momento de adjuntar (la referencia sigue funcionando)
        self.add(tag)   #añadir a la escena
        tag2 = Text("f_always", font_size=24, color=GREEN)   #la etiqueta inferior
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   #f_always: los generadores de argumentos se reevalúan en cada fotograma
        self.add(tag2)   #añadir a la escena
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #las dos etiquetas, una arriba y otra abajo, siguen todo el tiempo
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: la etiqueta amarilla encima del cuadrado azul se adjunta con `always(tag.next_to, sq, UP, buff=0.3)`; el parámetro `sq` es una referencia, así que basta con evaluarlo una vez al adjuntar (su posición se lee de nuevo en cada ejecución).

La etiqueta verde de debajo usa `f_always`, con la referencia escrita como `lambda: sq` y la dirección como `lambda: DOWN`, llamadas una vez por fotograma antes de pasarse.

Durante los 0.8 s en que el cuadrado se mueve a la derecha, las dos etiquetas lo siguen por arriba y por abajo todo el trayecto; en el día a día sirve cualquiera de las dos, pero cuando necesita "una referencia / dirección distinta en cada fotograma", solo `f_always` puede hacerlo.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> Nota:
>
> - Lo que recibe `always` debe ser un **método vinculado** (`tag.next_to`, no `Tag.next_to`); pasarlo mal hace que `assert_is_mobject_method` lance `AssertionError`.
> - Los parámetros conservan el valor del momento de adjuntar; use `f_always` para valores que cambian.
> - Esta y la propiedad `Mobject.always` (véase [Updaters](08-Updaters-métodos-en-Mobject.md)) son dos implementaciones separadas con un comportamiento casi idéntico.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se mueve / rota |
| `direction` | vector | `RIGHT` | la dirección de la traslación (se normaliza, así que la magnitud no importa) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | la distancia recorrida por segundo / el ángulo girado por segundo |
| `**kwargs` | `Any` | — | solo `always_rotate`: se pasan a `Mobject.rotate` (como `about_point=`) |

> **Devuelve**: ese objeto. Cada una adjunta un updater basado en el tiempo: el objeto se mueve/rota de forma constante **sin saberlo**, no se `play`ea y avanza con el tiempo de la escena; deténgalo con `clear_updaters()`. El ejemplo también demuestra `assert_is_mobject_method` (un helper de comprobación de argumentos que confirma que lo pasado es un método de `Mobject` vinculado; devuelve `None`).

#### Ejemplo: moverse y rotar a la vez

Un triángulo verde adjunta tanto `always_shift` (moverse a la derecha 1 por segundo) como `always_rotate` (90° por segundo), moviéndose y rotando a la vez durante 1.2 s, y `clear_updaters()` detiene ambos a la vez.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   #triángulo verde
        self.add(tri)   #añadir a la escena
        assert_is_mobject_method(tri.shift)   #helper de comprobación de argumentos: confirmar que es un método vinculado de un Mobject (devuelve None)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   #traslación constante a la derecha: 1.0 unidad por segundo
        always_rotate(tri, rate=PI / 2)   #autorrotación constante: 90° por segundo
        win.play(Wait(2.0))   #moverse y rotar a la vez
        tri.clear_updaters()   #detener ambos updaters a la vez
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el triángulo verde sólido adjunta `always_shift(direction=RIGHT, rate=1.0)` y `always_rotate(rate=PI / 2)`: dos updaters basados en el tiempo **independientes** que lo impulsan a la vez, así que durante el `Wait` de 1.2 segundos se desliza 1.2 unidades a la derecha mientras gira en sentido horario unos 108°.

Sin `play`, sin clases de animación: todo lo impulsa el bucle de renderizado en cada fotograma; `clear_updaters()` detiene ambos. `assert_is_mobject_method(tri.shift)` demuestra la comprobación de argumentos que estas funciones usan internamente (devuelve `None`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> Nota: varias llamadas a `always_*` se apilan (cada una es su propio updater); `always_rotate` rota sobre su propio centro por defecto; añada `about_point=` para rotar sobre otro punto.
>
> Para "avanzar un rato, detenerse un rato" tiene que adjuntar/limpiar los updaters usted mismo, o cambiar a una animación `animate`.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | la animación que se convierte en updater (**no pasa por `play`**) |
| `cycle` | `bool` | `False` | si se repite para siempre (`cycle_animation` es la forma abreviada de `cycle=True`) |
| `delay` | `float` | `0` | los segundos de retardo antes de que empiece |

> **Devuelve**: el `Mobject` al que pertenece la animación. No pasa por `play` y avanza automáticamente con el tiempo de la escena, eliminando su updater cuando termina (con `cycle=True` sigue para siempre hasta que lo detenga a mano con `clear_updaters()`).

#### Ejemplo: una vuelta completa frente a girar para siempre

El bloque de la izquierda, `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)`, se detiene por sí solo tras una vuelta completa; el bloque de la derecha, `cycle_animation(...)`, sigue girando hasta que se detiene a mano.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   #izquierda: termina tras una vuelta completa
        self.add(sq)   #añadir a la escena
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   #convertir la animación en updater: avanza con el tiempo de la escena
        win.play(Wait(1.6))   #verla completar una vuelta completa por sí sola
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   #derecha: se repite para siempre
        self.add(sq2)   #añadir a la escena
        cycle_animation(Rotate(sq2, angle=TAU))   #forma abreviada de cycle=True: sigue girando para siempre
        win.play(Wait(1.6))   #verla seguir girando
        sq2.clear_updaters()   #detenerla
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: los dos cuadrados reciben cada uno una forma de "convertir una animación en un updater".

La animación `Rotate` del bloque de la izquierda **no** se entrega a `play`; en su lugar, `turn_animation_into_updater(...)` la convierte en un updater: rota por sí sola con el tiempo de la escena y termina automáticamente tras una vuelta completa (`TAU`). El bloque de la derecha usa `cycle_animation(...)` (es decir, `cycle=True`) para repetir para siempre, así que durante los mismos 0.9 s avanza hasta donde llegue, y `clear_updaters()` finalmente la detiene a mano.

Útil para efectos como "seguir girando/parpadeando en segundo plano" que no quiere que ocupen `play`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> Nota: una vez pasado el objeto de animación, **no lo `play`ee usted mismo** (lo impulsaría dos veces); una animación con `cycle=True` debe detenerse a mano.
>
> `delay=` escalona el inicio de varios updaters de animación.

---

Véase también: [Updaters](08-Updaters-métodos-en-Mobject.md) | [Updater Animations](09-Clases-de-animación-de-updater-reproducidas-directamente-por-Scene.play.md) | [ValueTracker](10-ValueTracker-números-animables.md)
