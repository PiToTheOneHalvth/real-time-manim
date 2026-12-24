# Mostrar contenido: add / remove y orden z

Coloque objetos en pantalla, quítelos y ajuste su orden de oclusión. RTM dibuja cada fotograma siguiendo el orden de `scene.mobjects`, por lo que el orden de add es el orden de dibujo: las adiciones anteriores quedan debajo y las posteriores las cubren. La lista de primer plano (`foreground_mobjects`) siempre se dibuja encima.

## Parámetros

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | los objetos que se van a poner en pantalla; puede pasar varios a la vez. **acepta** cualquier `Mobject`; se dibujan del fondo al primer plano en el orden de add (los anteriores quedan debajo) y devuelve el propio `Scene` para encadenar llamadas. Un objeto que ya está en la escena y se vuelve a `add` se mueve a la parte superior |

#### Ejemplo: `Scene.add`

Tres formas añadidas una a una, de modo que quién cubre a quién se ve de un vistazo; un objeto añadido por una animación (el pequeño cuadrado verde) va directamente a la parte superior.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        back = Square(color=BLUE, side_length=2.5)   #el primer cuadrado añadido
        mid = Circle(color=RED, radius=1.6)   #el segundo círculo añadido
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #el tercer triángulo añadido
        self.add(back)   #las adiciones anteriores se dibujan en la parte inferior
        self.add(mid, top)   #las adiciones posteriores los cubren; puede pasar varios a la vez
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #el texto añadido al final está encima
        win.play(Wait(1.0))   #mantener 1.0 s para ver quién cubre a quién
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=1.0)   #un objeto añadido por una animación va directamente a la parte superior
        win.play(Wait(1.6))   #esperar otros 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: añade primero un cuadrado azul, luego un círculo rojo, después un triángulo amarillo y, por último, una línea de título. Como el dibujo va de abajo hacia arriba en el orden de add, el círculo cubre el cuadrado, el triángulo cubre el círculo y el título cubre todas las formas.

Después, `FadeIn` hace aparecer un pequeño cuadrado verde; cuenta como «un objeto añadido por una animación» y también va directamente a la parte superior. Todo el proceso no tiene ninguna llamada de orden z: se basa por completo en el orden de `add`.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> Nota: añadir un objeto mediante una animación también sigue esta regla: si `x` en `win.play(FadeIn(x))` no está en la escena, se registra y se añade al final de la lista (la parte superior); un objeto que ya está en la escena (incluso un hijo de algún `Group`) no se reordena, se queda en el sitio.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | los objetos que se van a quitar de la pantalla; puede pasar varios a la vez; devuelve el propio `Scene`. También gestiona objetos hijos: al quitar un hijo de un `Group`, el grupo se «disuelve» y los miembros restantes se mantienen como objetos de nivel superior |

#### Ejemplo: `Scene.remove`

El círculo cubre el cuadrado; quite el círculo con `remove` y el cuadrado de debajo queda a la vista.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        back = Square(color=BLUE, side_length=2.5)   #el cuadrado cubierto
        front = Circle(color=RED, radius=1.6)   #el círculo encima
        self.add(back, front)   #poner en pantalla el círculo que cubre el cuadrado
        win.play(Wait(1.0))   #ver primero claramente que «el círculo cubre el cuadrado»
        self.remove(front)   #quitar el círculo de la pantalla, revelando el cuadrado de debajo
        win.play(Wait(1.6))   #esperar otros 1.6 s para ver el efecto
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: primero coloca el cuadrado y el círculo en la escena (el círculo se añade después, cubriendo el cuadrado) y espera 1.0 segundos para que puedas ver la oclusión; luego, `remove` saca el círculo de la pantalla (el cuadrado azul cubierto queda inmediatamente completamente al descubierto) y espera otros 1.6 segundos para finalizar.

`remove` surte efecto de inmediato y no necesita animación.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> Nota: el objeto que se pasa a `remove` debe estar en la escena (si no, no ocurre nada). RTM utiliza la misma entrada internamente: las animaciones de «desaparición» como `Uncreate` y `FadeOut` llaman a `scene.remove` al finalizar para quitar el objeto.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (sin parámetros) | — | — | fuera de pantalla con una sola acción: vacía tanto la lista `mobjects` como `foreground_mobjects`. Devuelve el propio `Scene`. Se usa a menudo para cambios de escena al estilo «pasar página» |

#### Ejemplo: `Scene.clear`

Después de limpiar la pantalla, se coloca un nuevo título, igual que al pasar una página.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #colocar un cuadrado
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #colocar un círculo
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #añadir un título
        win.play(Wait(1.0))   #ver primero qué hay en pantalla
        self.clear()   #limpieza con una sola acción: tanto mobjects como foreground_mobjects salen de la pantalla
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #colocar un nuevo título
        win.play(Wait(1.6))   #solo queda el nuevo título en pantalla
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: primero coloca un cuadrado, un círculo y un título amarillo y espera 1.0 segundos para ver el contenido; luego, `clear()` elimina todo de la pantalla a la vez (borrando también la lista de primer plano), coloca un nuevo título verde y espera 1.6 segundos; la pantalla pasa de «tres objetos» a «un título», que es una vuelta de página.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> Nota: `clear()` solo quita los objetos de la escena, no destruye los objetos en sí; para volver a usarlos, basta con `add` de nuevo. También vacía `foreground_mobjects`, así que después de limpiar hay que volver a registrar el primer plano.

### Ajuste del orden z: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | los objetos cuyo orden z se va a ajustar. `bring_to_front` los vuelve a `add` a la parte superior; `bring_to_back` los mueve a la parte inferior; ambos devuelven el propio `Scene` |
| `*to_remove` / `mobject` | `Mobject` | — | los objetos que se van a registrar/dar de baja como primer plano. Los objetos de primer plano siempre se dibujan encima (incluso cuando se añaden otros objetos después o los objetos de animación entran y salen); resultan útiles para títulos, leyendas y bordes del marco de la lupa |

#### Ejemplo: ajuste del orden z

Un cuadrado cambia de capa y un círculo grande barre la etiqueta de demostración `front` debajo del título: primero se ve cómo cambia «quién está encima» con `bring_to_front` / `bring_to_back`, y después cómo la etiqueta, una vez registrada como primer plano, cubre el círculo grande y, una vez dada de baja, vuelve a quedar cubierta por él; el título de la página `z-order` permanece arriba y nunca queda cubierto por el círculo.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #la regla de prioridad superior reordena los objetos dentro de win.play, así que conéctelo primero
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6 + DOWN * 0.25)   #the blue square added first (moved down to leave room above)
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6 + DOWN * 0.25)   #the red square added later, covering the blue
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #page title stays at the top, never covered by the circle
        self.add(blue, red)   #rojo encima, azul debajo
        win.play(Wait(1.0))
        self.bring_to_front(blue)   #mover el cuadrado azul a la parte superior
        win.play(Wait(1.0))
        self.bring_to_back(blue)   #devolver el cuadrado azul a la parte inferior
        win.play(Wait(1.0))
        self.add(title)   #the title stays fixed at the top, separate from the demo area below
        tag = Text("front", font_size=28, color=YELLOW).move_to(UP * 1.95)   #demo label swept by the circle (below the title)
        self.add(tag)   #put the tag on screen as an ordinary object first
        sweep = Circle(color=GREEN, radius=0.95, fill_opacity=1).shift(LEFT * 8.5 + UP * 1.95)   #solid green circle: sweeps below the title and never covers it
        self.add(sweep)   #the circle added later, covering the tag
        win.play(sweep.animate.shift(RIGHT * 8.5), run_time=1.5)   #the circle sweeps across and covers the tag
        self.add_foreground_mobject(tag)   #register the tag as foreground: it floats straight to the top
        win.play(Wait(1.0))   #hold 1.0s: the tag covers the circle
        self.remove_foreground_mobject(tag)   #unregister the foreground; but the tag was already moved to the end of the list by add, so it is still on top
        self.bring_to_back(tag)   #to get back down you still have to push it back yourself
        win.play(Wait(1.6))   #hold 1.6s: the tag is covered by the circle again
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: dos cuadrados superpuestos; `bring_to_front(blue)` hace que el cuadrado azul cubra al rojo, y `bring_to_back(blue)` lo devuelve debajo del rojo; la relación de superposición se invierte en consecuencia.

Después, un círculo verde sólido barre de izquierda a derecha por debajo del título (sin tocarlo) y cubre la pequeña etiqueta `front`; en ese momento `add_foreground_mobject(tag)` registra la etiqueta como primer plano y esta flota inmediatamente por encima del círculo verde. Por último, `remove_foreground_mobject(tag)` da de baja el primer plano y `bring_to_back(tag)` la devuelve a la parte inferior, por lo que la etiqueta vuelve a quedar cubierta por el círculo verde. El título `z-order` de arriba permanece visible todo el tiempo.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> Nota: dos advertencias.
>
> ① `add_foreground_mobject` vuelve a `add` el objeto internamente (la regla de primer plano de `Scene.add` lo mueve al final de la lista en el proceso), así que a menudo se mueve «de paso» a la parte superior; `remove_foreground_mobject` **solo sale de la lista de primer plano**, el objeto permanece al final de la lista y se sigue dibujando encima; para devolverlo realmente abajo hay que usar `bring_to_back` uno mismo (la última parte del ejemplo demuestra exactamente este paso).
>
> ② Cada `win.play` lleva los objetos de primer plano de vuelta a la parte superior según la lista de primer plano, así que un objeto en primer plano no quedará cubierto por objetos de animación añadidos después (el ejemplo lo demuestra con la etiqueta `front`; el título `z-order` de arriba queda fuera del alcance del círculo y sigue legible).

### `Scene.replace` / utilidades de consulta de la escena

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | el objeto que se va a reemplazar; ya debe estar en la escena, de lo contrario se lanza un `ValueError`. Si es hijo de algún `Group`, se reemplaza en el sitio dentro del grupo |
| `new_mobject` | `Mobject` | — | el nuevo objeto que ocupa su lugar; no debe estar ya en la escena. Sin valor de retorno; el orden de dibujo se mantiene igual y solo se intercambia esta posición |

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*keys` | `str` | — | nombres de atributos (solo `get_attrs`). Las tres funciones de consulta devuelven, respectivamente, una lista de valores de atributos, una lista de objetos de nivel superior y una lista aplanada de todos los objetos y sus hijos |

#### Ejemplo: `Scene.replace`

El triángulo se cambia por un cuadrado en el sitio mientras el punto rojo que está al lado se queda quieto: el mismo orden de dibujo, una sola posición intercambiada.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #el triángulo que se va a reemplazar
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #el punto rojo de al lado, como control
        self.add(tri, dot)   #poner ambos objetos en pantalla
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #utilidad de consulta get_top_level_mobjects
        win.play(Wait(1.0))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #cambiar el triángulo por un cuadrado en el sitio
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #el recuento no cambia; solo se reemplaza en el sitio
        win.play(Wait(1.6))
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: coloca un triángulo verde a la izquierda y un punto rojo a la derecha como control, y primero cuenta los objetos de nivel superior con `get_top_level_mobjects()` (2). Después de esperar 0.5 segundos, cambia el triángulo por un cuadrado naranja en el sitio con `replace` y vuelve a contar: siguen siendo 2, lo que muestra que solo es un reemplazo sin add/remove, y el punto rojo de al lado no se ve afectado en absoluto.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> Nota: después de `replace`, recuerde no volver a referenciar el objeto antiguo (ya no está en la escena).
>
> Al contar, tenga en cuenta: las esperas que pasan por el `Wait` de manim, como `self.wait(...)`, dejan un `Mobject` vacío en `scene.mobjects` (comportamiento de upstream), lo que hace que `len(self.mobjects)` sea 1 más; `win.play(Wait(...))` no lo hace (véase [Reproducir y esperar](03-Reproducir-y-esperar-la-familia-play-wait.md) para más detalles).

---

Véase también: [Fundamentos de Scene](01-Conceptos-básicos-de-Scene.md) · [Reproducir y esperar](03-Reproducir-y-esperar-la-familia-play-wait.md) · [Inicio rápido](../../00-Introducción/02-Inicio-rápido.md) · [Sintaxis de animate](../../02-Mobject/07-La-sintaxis-.animate.md)
