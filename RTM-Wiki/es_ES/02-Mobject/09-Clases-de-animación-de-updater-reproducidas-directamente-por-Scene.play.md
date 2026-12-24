# Clases de animación de updater (reproducidas directamente por `Scene.play`)

Tres animaciones de updater que puede pasar a `Scene.play`: animaciones al estilo callback con un inicio y un final.

## Parámetros

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto controlado (aparece en la escena durante la animación) |
| `update_function` | `Callable[[Mobject], Any]` | — | la función `f(mob)` que recibe `mobject` en cada fotograma |
| `suspend_mobject_updating` | `bool` | `False` | si se pausa el updater **existente** del objeto durante la animación |
| `**kwargs` | `Any` | — | se pasa a `Animation` (`run_time=`, `rate_func=`, …) |

> **Devuelve**: `Animation`. Llama repetidamente a `update_function(mobject)` durante **toda la duración** del `play`. La diferencia con `add_updater`: es una **animación finita** (se detiene cuando termina `run_time`), mientras que un updater permanece montado de forma permanente.

#### Ejemplo: un indicador que sigue al punto

Un punto amarillo cruza la pantalla. En el segundo `play`, el punto retrocede y `UpdateFromFunc(lab, follow)` mantiene la etiqueta **justo encima del punto**, mostrando su coordenada x en tiempo real; el callback se detiene en cuanto termina la animación.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # punto amarillo
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # etiqueta indicadora
        lab.to_edge(UP, buff=0.5)   # situarla primero en la parte superior
        self.add(dot, lab)   # añadir a la escena

        def follow(m):   # se llama en cada fotograma durante la animación: fijar la etiqueta encima del punto y mostrar la coordenada x del punto
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el punto amarillo primero cruza la pantalla por su cuenta (la etiqueta sigue fijada en la parte superior y no se mueve).

El segundo `play` ejecuta dos animaciones a la vez: el punto retrocede mientras `UpdateFromFunc(lab, follow)` llama a `follow` en cada fotograma durante **los 1,2 segundos completos**, moviendo la etiqueta encima del punto y escribiendo su coordenada x (el número se desplaza en tiempo real).

En cuanto termina `run_time`, el callback se detiene automáticamente y la etiqueta permanece donde la dejó el último fotograma.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> Nota: elija una de las dos opciones con `add_updater`: para «seguir siempre» use un updater; para «seguir solo durante una animación» use `UpdateFromFunc`.
>
> El objeto controlado se añade a la escena automáticamente (no hace falta `add` primero); `suspend_mobject_updating=True` suprime su propio updater durante el callback para que no se pisen.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto controlado |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | la firma es `func(mobject, alpha)`, donde `alpha` es el progreso 0→1 después de `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | si se pausa el updater existente del objeto durante la animación |
| `**kwargs` | `Any` | — | se pasa a `Animation` |

> **Devuelve**: `Animation`. Una subclase de `UpdateFromFunc` para animaciones personalizadas que **interpolan exactamente según el progreso**; el callback recibe un `alpha` adicional, por lo que puede realizar transformaciones **deterministas** como degradados de color y asignación de posiciones.

#### Ejemplo: interpolación según el progreso

Un cuadrado azul se mueve desde el centro hacia la derecha durante 1 segundo mientras su color interpola de azul a rojo según `alpha`; el progreso mismo proviene del argumento `alpha` y es un valor definido en cada fotograma.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # cuadrado azul
        self.add(sq)   # añadir a la escena
        start = sq.get_center().copy()   # recordar el punto de inicio

        def morph(m, alpha):   # interpolar según el progreso: color azul→rojo, mover a la derecha
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha va de 0→1 después de rate_func
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el `alpha` que recibe `morph(m, alpha)` del cuadrado es el **progreso después de `rate_func`** (por defecto ease-in-out, 0→1); el color interpola linealmente mediante `interpolate_color(BLUE, RED, alpha)` y la posición se asigna linealmente mediante `start + alpha * RIGHT * 3.0`.

Durante la animación de 1 segundo, ambos permanecen estrictamente sincronizados: a mitad de camino, el color está exactamente a mitad de camino hacia el púrpura. Esta es la ruta más corta para «controlar varios atributos desde un solo callback».

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> Nota:
>
> - `alpha` ya ha pasado por `rate_func`; use `rate_func=linear` para velocidad constante.
> - Lo que hace el callback **debe ser una función pura de alpha** (el mismo alpha produce el mismo estado); de lo contrario, la reproducción dará saltos entre fotogramas repetidos.
> - Las transformaciones incrementales (como rotar 5° por fotograma) deben usar `UpdateFromFunc` + `dt` o un updater.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto cuya posición relativa se mantiene |
| `tracked_mobject` | `Mobject` | — | el objeto de referencia que se sigue |
| `**kwargs` | `Any` | — | se pasa a `Animation` |

> **Devuelve**: `Animation`. Mantiene la posición de `mobject` relativa a `tracked_mobject` durante la animación (el desplazamiento inicial se registra y se sigue en cada fotograma).

#### Ejemplo: un satélite y su referencia

Un pequeño círculo púrpura se sitúa primero encima de un cuadrado verde; reproducir `MaintainPositionRelativeTo(sat, ref)` junto con un desplazamiento del cuadrado hacia la derecha conserva el desfase, de modo que el círculo viaja junto a él como un satélite.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # cuadrado de referencia
        sat = Circle(color=PURPLE, radius=0.35)   # satélite
        sat.next_to(ref, UP, buff=0.25)   # ajustarlo primero encima de la referencia: esta es la posición relativa que se debe mantener
        self.add(ref, sat)   # añadir a la escena
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # la posición relativa se mantiene: se mueven juntos
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el círculo púrpura primero usa `next_to` para situarse justo encima del cuadrado verde; ese desplazamiento inicial es la «posición relativa» que se recuerda.

En el mismo `play` el cuadrado se mueve 7 unidades a la derecha y `MaintainPositionRelativeTo(sat, ref)` mantiene el círculo púrpura sincronizado con ese desplazamiento en cada fotograma, por lo que parece un satélite que vuela junto con el cuadrado. Cuando termina `run_time`, se libera la vinculación y el círculo permanece donde está.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> Nota: la posición relativa se registra **cuando comienza la animación**; configure las posiciones antes de reproducir.
>
> Después de que termina la animación, la vinculación se libera automáticamente (no es un seguimiento permanente); para un seguimiento permanente use `add_updater(lambda m: m.move_to(ref.get_center() + offset))` o `always`.

---

Véase también: [Updaters](08-Updaters-métodos-en-Mobject.md) | [Utilidades de updater](08b-Utilidades-de-updater-nivel-de-módulo.md) | [ValueTracker](10-ValueTracker-números-animables.md)
