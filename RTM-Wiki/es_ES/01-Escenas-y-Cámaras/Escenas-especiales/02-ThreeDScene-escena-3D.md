# ThreeDScene (escena 3D)

Una escena de control de vista en 3D: coloca `Scene` sobre una `ThreeDCamera` y permite cambiar la vista (`phi` / `theta` / `gamma`), el zoom (`zoom`) y el centro del fotograma en cualquier momento, además de la rotación ambiental, el bamboleo de ilusión 3D, la familia fija que ancla objetos a la pantalla y la subclase mejorada `SpecialThreeDScene`. Los ángulos siempre van en **radianes** (`70 * DEGREES` es 70°).

Bajo RTM todo esto se renderiza y está verificado que funciona; tenga en cuenta que los dos parámetros de constructor de "vista" solo se almacenan y no surten efecto por sí solos (véase el ejemplo 1).

## Parámetros

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | clase de cámara. **Puede pasar**: `ThreeDCamera` (por defecto); **no recomendado** cambiarla — todos los `phi`/`theta`/`gamma`/`zoom` de abajo funcionan con las propiedades de `ThreeDCamera` |
| `ambient_camera_rotation` | `dict \| None` | `None` | **almacenado pero sin uso**: con forma `{"theta": 0.15}`; upstream solo lo cuelga de `self.ambient_camera_rotation`, nada en toda la biblioteca lo lee y, en las pruebas, el fotograma no se mueve; para rotar, llame a `begin_ambient_camera_rotation()` en `construct` (ejemplo 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **almacenado, solo se usa más tarde**: también se guarda primero, y solo se lee y se aplica cuando se llama a `set_to_default_angled_camera_orientation()` (ejemplo 1); para fijar un ángulo directamente, use `set_camera_orientation` |
| `**kwargs` | `Any` | — | se reenvía a `Scene.__init__` (`random_seed` y demás, véase [Fundamentos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)) |

> **Devuelve**: nada (construye una instancia).

El método complementario (el único lugar que lee `default_angled_camera_orientation_kwargs`):

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

Entrega el diccionario de vista angular almacenado (`kwargs` puede sobrescribirlo en el momento, p. ej. `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) a `set_camera_orientation`; **devuelve**: nada.

#### Ejemplo: cambiar los parámetros del constructor

Sin pasar nada, la vista inicial es en realidad **de frente** (`phi=0°`, `theta=0°`; el ángulo oblicuo clásico no aparece por sí solo). Los dos parámetros de constructor de vista se almacenan pero no se usan: `default_angled_camera_orientation_kwargs` espera a `set_to_default_angled_camera_orientation()` antes de aplicarse, y `ambient_camera_rotation` sencillamente nadie lo lee en upstream.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos de la escena llaman a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cubo azul como referencia
        cap = Text("", font_size=30, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla para que mire al espectador gire como gire la vista
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, cube, cap)   # añade los ejes, el cubo y el título a la escena
        say(cap, "default phi=0° theta=0°")   # nada pasado: el inicio es la vista de frente
        win.play(FadeIn(cube), run_time=0.5)   # aparece el cubo con fundido
        win.play(Wait(1.4))   # pausa de 1.4s para ver la vista por defecto
        self.set_to_default_angled_camera_orientation()   # aplica la vista angular por defecto almacenada {phi:70°, theta:-135°}
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # salta a la vista oblicua clásica de manim
        win.close()   # cierra la ventana RTM


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # el parámetro del constructor solo se almacena en self.default_angled_camera_orientation_kwargs; nadie lo usa por sí solo
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos de la escena llaman a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cubo azul como referencia
        cap = Text("", font_size=30, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, cube, cap)   # añade los ejes, el cubo y el título a la escena
        say(cap, "ctor kwarg stored ... view unchanged")   # se pasó un parámetro del constructor, pero nadie lo lee
        win.play(FadeIn(cube), run_time=0.5)   # aparece el cubo con fundido
        win.play(Wait(1.4))   # sigue la vista de frente: pasar el parámetro solo no tiene efecto
        self.set_to_default_angled_camera_orientation()   # solo llamar a este método lo lee y lo aplica
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # esta vez salta al phi=60° theta=-45° personalizado
        win.close()   # cierra la ventana RTM


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # este parámetro del constructor también solo se almacena en self.ambient_camera_rotation; nadie en la biblioteca lo lee (así es en upstream)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos de la escena llaman a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cubo azul como referencia
        cap = Text("", font_size=30, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, cube, cap)   # añade los ejes, el cubo y el título a la escena
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # fija primero una vista oblicua para poder notar si gira
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # aparece el cubo con fundido
        win.play(Wait(1.5))   # el fotograma no se mueve: nadie lee este parámetro
        self.begin_ambient_camera_rotation(rate=0.15)   # la rotación ambiental solo funciona mediante el método
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # ahora empieza a girar
        self.stop_ambient_camera_rotation()   # detener
        win.play(Wait(0.3))   # pausa de 0.3s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: tres clips seguidos, todos sobre parámetros del constructor.

- El primero no pasa nada, empieza de frente y luego llama a `set_to_default_angled_camera_orientation()` para saltar a la vista oblicua clásica almacenada (70° / -135°).
- El segundo pasa un `{phi: 60°, theta: -45°}` personalizado en el momento de construir, y el fotograma **sigue sin moverse** (el parámetro por sí solo no se usa) hasta que se llama al mismo método, que salta al ángulo personalizado.
- El tercero pasa `ambient_camera_rotation={"theta": 0.15}` y el fotograma no se mueve, y luego cambia a llamar a `begin_ambient_camera_rotation()` y empieza a girar — un control que demuestra que ambos parámetros están "almacenados pero sin uso".

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> Nota: que los parámetros del constructor no surtan efecto es el comportamiento ya existente de `manim` 0.21 en upstream; el renderizado por línea de comandos y RTM se comportan exactamente igual, así que no es un problema de RTM.
>
> En el uso diario, la forma más directa de fijar una vista oblicua es `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` dentro de `construct`; la utilidad de `default_angled_camera_orientation_kwargs` es "preajustar un paso y poder volver a él en cualquier momento".
>
> El parámetro `ambient_camera_rotation` puede ignorarse sin más; la vía adecuada para la rotación ambiental es `begin_ambient_camera_rotation()` del ejemplo 3.

### set_camera_orientation / move_camera

`set_camera_orientation` fija la vista **al instante** (sin animación, un salto de un solo fotograma); `move_camera` mueve **con animación** (llama a `self.play(...)` internamente, así que bajo RTM debe fijar antes `self.play = win.play`). Los parámetros significan lo mismo en ambos, y cualquier parámetro pasado como `None` se queda sin cambiar.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (sin cambios) | ángulo polar (radianes): `0` = desde arriba y de frente, `70 * DEGREES` ≈ la vista oblicua clásica; **acepta** cualquier valor en radianes |
| `theta` | `float \| None` | `None` (sin cambios) | acimut (radianes): cuánto girar en torno al eje vertical, el valor clásico es `-135 * DEGREES` |
| `gamma` | `float \| None` | `None` (sin cambios) | ángulo de balanceo (radianes): el fotograma "ladea la cabeza" en torno al eje de visión; **no recomendado** hacerlo grande, o el texto queda boca abajo |
| `zoom` | `float \| None` | `None` (sin cambios, es decir `1.0`) | factor de zoom: `>1` acerca, `<1` aleja; **acepta** habitualmente `0.5` ~ `3`, demasiado grande y solo queda negro |
| `focal_distance` | `float \| None` | `None` (sin cambios) | distancia focal (fuerza de la perspectiva), normalmente déjelo vacío, ajústelo solo junto con `zoom` |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (centro del fotograma) | mueve el centro del fotograma a algún objeto o coordenada; **acepta** un mobject o `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | solo en `move_camera`: otras animaciones que se reproducen **al mismo tiempo** que el movimiento de cámara |
| `**kwargs` | `Any` | — | solo en `move_camera`: se reenvía a `self.play` (p. ej. `run_time=1.2`); `set_camera_orientation` no tiene animación, así que pasarlo no hace nada |

> **Devuelve**: nada.

#### Ejemplo: cambiar `set_camera_orientation` / `move_camera`

`set_camera_orientation` llega de un salto y `move_camera` se desliza; un ejemplo recorre cinco puntos de entrada — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — y al final lo restablece todo.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cubo azul como referencia
        cap = Text("", font_size=30, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, cube, cap)   # añade los tres objetos a la escena

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # salta al instante a una nueva vista, sin animación
        win.play(Wait(0.8))   # pausa de 0.8s para ver el resultado

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # anima la órbita hasta el nuevo phi/theta
        win.play(Wait(0.3))   # pausa de 0.3s

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # ladea el fotograma 25° en torno al eje de visión
        win.play(Wait(0.3))   # pausa de 0.3s

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # acerca a 1.8x
        win.play(Wait(0.3))   # pausa de 0.3s

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # mueve el centro del fotograma hasta el cubo
        win.play(Wait(0.6))   # pausa de 0.6s

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # restablece phi/theta/gamma/zoom de una vez
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # pausa de 0.5s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero usa `set_camera_orientation` para saltar en un solo fotograma a una vista cenital con `phi=30°`, después usa `move_camera` para deslizarse hasta `70°/-45°`, y luego el mismo `move_camera` demuestra por turno tres parámetros "locales": `gamma` ladea el fotograma 25°, `zoom=1.8` acerca y `frame_center=cube` traslada el centro del fotograma al cubo (los dos primeros no mueven el centro, este no cambia el zoom).

Por último, un `set_camera_orientation` restablece `phi`/`theta`/`gamma`/`zoom`/`frame_center` de una sola vez, y la cámara vuelve a la vista oblicua completa clásica.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> Nota: `set_camera_orientation` no tiene animación (un salto de un fotograma); para una transición suave use `move_camera`. `move_camera` llama a `self.play` internamente, así que bajo RTM debe escribir primero `self.play = win.play`, o la cámara no se moverá. Los ángulos van todos en radianes, así que `25 * DEGREES` es 25°.
>
> Al restablecer, no olvide `frame_center=ORIGIN` — con `phi/theta` solos, el centro del fotograma que movió antes se queda donde estaba.
>
> Además: el **parámetro de constructor** `zoom` siempre ha funcionado, pero `move_camera(zoom=…)` / `set_zoom` en tiempo de ejecución solo surtieron efecto realmente en RTM el 2026-10-17 (antes de eso `camera_state` leía `camera.zoom`, un atributo muerto de escritura única de `ThreeDCamera`, mientras que la animación movía `zoom_tracker` / `get_zoom`), así que el acercamiento `zoom=1.8` de este clip no tenía efecto en aquel momento; esta entrada queda después del arreglo.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

La rotación ambiental gira de forma constante en torno a un eje (un valor negativo la invierte), y el giro solo avanza "durante la reproducción", así que combinarla con `Wait` da la conocida transición orbitante; la rotación de ilusión 3D se bambolea ligeramente alrededor de la vista actual para crear sensación de profundidad.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (rotación de ilusión `1`) | radianes girados por segundo / velocidad del bamboleo; **acepta** cualquier número real, el ejemplo usa `0.15`, `0.2`; un valor negativo la invierte |
| `about` | `str` | `"theta"` | en torno a qué eje girar: uno de `"theta"` (órbita alrededor del eje vertical), `"phi"` (cabeceo), `"gamma"` (balanceo) |
| `origin_phi` | `float \| None` | `None` (toma el valor actual) | el ángulo polar alrededor del cual se bambolea la ilusión, normalmente déjelo vacío |
| `origin_theta` | `float \| None` | `None` (toma el valor actual) | el acimut alrededor del cual se bambolea la ilusión, normalmente déjelo vacío |

> **Devuelve**: nada (el `about` de `stop_*` y `begin_*` debe ir en pares).

#### Ejemplo: cambiar la rotación ambiental / la ilusión 3D

La rotación ambiental gira de forma constante en torno a un eje, y mientras gira el fotograma debe estar "en reproducción" (bajo RTM eso significa durante `win.play(Wait(...))`); la ilusión 3D se bambolea ligeramente alrededor de la vista actual.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # cambia al instante el texto del rótulo superior sin gastar tiempo de animación
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos de la escena llaman a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cubo azul como referencia
        cap = Text("", font_size=30, color=YELLOW)   # texto del rótulo superior (el contenido se cambia después)
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, cube, cap)   # añade los tres objetos a la escena
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # fija primero una vista oblicua

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # orbita de forma constante en torno al eje vertical, 0.15 radianes por segundo
        win.play(Wait(1.6))   # siga esperando mientras gira, para que el fotograma no deje de rotar
        self.stop_ambient_camera_rotation()   # detener (about debe coincidir con el pasado a begin)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # cambia a girar en la dirección del ángulo polar
        win.play(Wait(1.6))   # siga esperando mientras gira
        self.stop_ambient_camera_rotation(about="phi")   # detener

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # se bambolea ligeramente alrededor de la vista actual para dar sensación de profundidad
        win.play(Wait(1.6))   # siga esperando mientras se bambolea
        self.stop_3dillusion_camera_rotation()   # detener
        win.play(Wait(0.3))   # pausa de 0.3s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero pone la cámara en una vista oblicua y luego inicia tres segmentos de rotación: el primero orbita de forma constante en torno al eje vertical (`about="theta"`) durante 1.6 segundos y se detiene; el segundo cambia a `about="phi"` y gira en la dirección del cabeceo otros 1.6 segundos, y a `stop` se le pasa el mismo `about`; el tercero inicia la rotación de ilusión 3D (`rate=1`), el fotograma se bambolea ligeramente alrededor de la vista actual para dar sensación de profundidad, y por último se detiene y termina.

Durante todo el proceso, el título superior sigue mirando al espectador porque está fijado a la pantalla.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> Nota: el `about` de `stop_*` debe coincidir con el pasado a `begin_*` (`theta` y `phi` detienen cada uno lo suyo; pase el equivocado y no se detendrá).
>
> La rotación solo avanza "durante la reproducción", lo que bajo RTM significa que gira durante esperas como `win.play(Wait(1.6))` — no cambie a una forma que no entre en el bucle de reproducción. El parámetro de constructor `ambient_camera_rotation` no tiene este efecto (véase el ejemplo 1); para rotar debe llamar al método.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` "ancla" un objeto a la pantalla (tanto la posición como la orientación quedan bloqueadas, así que no se mueve gire como gire la cámara — útil para títulos y fórmulas en una escena 3D); `add_fixed_orientation_mobjects` bloquea solo la **orientación** (el texto mira siempre a la cámara, pero su posición sigue estando en el espacio 3D y se desplaza con la perspectiva de la cámara); `remove_*` libera el bloqueo correspondiente.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | los objetos que anclar (o liberar); se pueden pasar varios a la vez |
| `**kwargs` | `Any` | — | solo en `add_fixed_orientation_mobjects`: `use_static_center_func: bool`, `center_func: Callable`, que controlan el algoritmo de punto central del bloqueo de orientación, normalmente déjelo vacío |

> **Devuelve**: nada.

#### Ejemplo: cambiar `add_fixed_in_frame_mobjects`

Dos objetos en la misma escena: el título usa `fixed_in_frame` (posición y orientación bloqueadas) y la etiqueta usa `fixed_orientation` (solo la orientación); tras orbitar una vez se liberan y ambos vuelven de inmediato a ser objetos 3D normales.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama a self.play internamente, así que conéctelo primero a la ventana
        axes = ThreeDAxes()   # ejes 3D por defecto
        cube = Cube(side_length=1.2).set_color(BLUE)   # un cubo azul como referencia
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # título que demuestra el anclaje a la pantalla
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # etiqueta que demuestra el bloqueo de orientación
        tag.next_to(cube, UP)   # coloca la etiqueta encima del cubo en el espacio 3D
        self.add_fixed_in_frame_mobjects(title)   # título: posición y orientación bloqueadas a la pantalla
        title.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add_fixed_orientation_mobjects(tag)   # etiqueta: solo se bloquea la orientación, la posición sigue en el espacio 3D
        self.add(axes, cube, tag)   # añade los ejes, el cubo y la etiqueta a la escena (el título ya está anclado)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # fija una vista oblicua
        win.play(Wait(0.8))   # pausa de 0.8s para ver la posición de los dos objetos

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # orbita 90°: el título no se mueve, la etiqueta se desplaza con el cubo en el fotograma
        win.play(Wait(0.4))   # pausa de 0.4s

        self.remove_fixed_in_frame_mobjects(title)   # libera el anclaje a la pantalla
        self.remove_fixed_orientation_mobjects(tag)   # libera el bloqueo de orientación
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # orbita una vez más: ambos objetos pasan a ser objetos 3D normales y se inclinan con la vista
        win.play(Wait(0.4))   # pausa de 0.4s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero fija una vista oblicua para ver el estado inicial de los dos objetos — el título amarillo pegado a la parte superior de la pantalla, la etiqueta verde colgando encima del cubo en el espacio 3D.

El primer `move_camera` orbita 90°: el título no se mueve (está anclado), mientras que la etiqueta cambia de posición en el fotograma junto con el cubo (porque su posición sigue en el espacio 3D). Después se liberan ambos bloqueos, y en la segunda órbita los dos pasan a ser objetos 3D normales y se inclinan con la vista, girando juntos hacia la parte trasera.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> Nota: `add_fixed_in_frame_mobjects` añade el objeto **directamente a la escena**, así que no hace falta volver a hacer `self.add(...)` (por eso el título no aparece entre los argumentos de `self.add` en el ejemplo); `remove_*` solo libera el bloqueo, y el objeto permanece en la escena.
>
> Para texto que deba "mirar siempre a la cámara pero seguir siendo empujado por la perspectiva" (como una etiqueta pegada a un objeto) use `fixed_orientation`; para algo completamente inmóvil (títulos, rótulos) use `fixed_in_frame`.

### class SpecialThreeDScene

Una `ThreeDScene` mejorada: el sombreado y la proyección exponencial están activados por defecto, y trae sus propios parámetros por defecto para un conjunto de ejes 3D y una esfera.

Métodos complementarios: `get_axes()` construye ejes 3D, `get_sphere(**kwargs)` construye una esfera, `get_default_camera_position()` devuelve el diccionario de la vista por defecto, y `set_camera_to_default_position()` devuelve la cámara a la vista oblicua por defecto.

> `manim` 0.21 en upstream tiene **tres bugs** en esta subclase (lee `self.renderer` durante la construcción, el `three_d_axes_config` por defecto contiene el eliminado `tick_frequency`, y `get_axes` usa el eliminado `axis.tick_marks`); heredar de ella tal cual también falla bajo el renderizado por línea de comandos.
>
> El ejemplo da tres soluciones alternativas; cópielas y el renderizado funciona.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | corta los ejes en el radio de la esfera (en lugar de prolongarlos indefinidamente); **acepta** `False` para dejar que los ejes atraviesen la esfera |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | sombreado + proyección exponencial; normalmente déjelo como está |
| `three_d_axes_config` | `dict` | véase el código fuente | los parámetros de `get_axes()`; el valor por defecto de upstream contiene el difunto `tick_frequency`, así que el ejemplo sustituye su propio `AXIS_CFG` |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | los parámetros por defecto de `get_sphere()`, que `get_sphere(**kwargs)` puede sobrescribir en el momento |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | la vista oblicua por defecto propia de la subclase (ojo, es `-110°`, no el `-135°` que almacena `ThreeDScene`) |
| `low_quality_config` | `dict` | véase el código fuente | **mejor no tocarlo**: es la configuración de anulación de ManimCE para el nivel `-ql`; RTM no tiene niveles, así que el campo nunca se lee |
| `**kwargs` | `Any` | — | se reenvía a `ThreeDScene.__init__` |

> **Devuelve**: nada (construye una instancia).

#### Ejemplo: cambiar `SpecialThreeDScene`

`SpecialThreeDScene` trae ejes cortados, una esfera translúcida y su propia vista por defecto; las tres soluciones alternativas corresponden a los tres bugs de upstream y están escritas en los comentarios.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# bug 2 de manim 0.21 upstream: el tick_frequency del three_d_axes_config por defecto
# ya no existe en el NumberLine de 0.21, así que pasarlo tal cual lanza TypeError; elimine esa entrada
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # bug 1 de manim 0.21 upstream: SpecialThreeDScene lee self.renderer
        # antes de super().__init__(), así que meta un sustituto que solo lleve camera_config
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # sustituye la configuración de ejes por defecto que lleva tick_frequency

    def get_axes(self):
        # bug 3 de manim 0.21 upstream: NumberLine ya no tiene el atributo tick_marks,
        # así que use get_tick_marks() en su lugar; el resto es literal del código fuente de manim
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # move_camera llama a self.play internamente, así que conéctelo primero a la ventana
        axes = self.get_axes()   # construidos desde three_d_axes_config; los ejes se cortan en el radio de la esfera
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config por defecto radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # título superior
        self.add_fixed_in_frame_mobjects(cap)   # fija el título a la pantalla
        cap.to_edge(UP)   # mueve el título al borde superior del fotograma
        self.add(axes, sphere, cap)   # añade los ejes, la esfera y el título a la escena
        self.set_camera_to_default_position()   # vuelve a default_angled_camera_position (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # imprime la vista por defecto en la consola
        win.play(Wait(0.8))   # pausa de 0.8s para ver la vista oblicua por defecto
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # orbita para mostrar la sensación de profundidad
        win.play(Wait(0.4))   # pausa de 0.4s y termina
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero sortea los bugs de upstream con tres soluciones alternativas (un sustituto de `renderer`, eliminar `tick_frequency`, sobrescribir `get_axes`), luego construye los ejes "cortados en el radio de la esfera" y la esfera translúcida a partir de la configuración, y ancla el título.

`set_camera_to_default_position()` vuelve a la vista oblicua por defecto propia de esta subclase (la consola también imprime el contenido de `get_default_camera_position()`), y tras una pausa de 0.8 segundos `move_camera` orbita una vez para mostrar la sensación de profundidad.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> Nota: las tres soluciones alternativas son necesarias (el sustituto de `self.renderer`, eliminar `tick_frequency`, `get_tick_marks()`); si falta cualquiera de ellas, falla, así que simplemente cópielas — no son parches específicos de RTM, y el renderizado por línea de comandos normal también las necesita.
>
> La vista por defecto de `SpecialThreeDScene` es `phi=70° theta=-110°`, que no es la misma que el `-135°` almacenado en el constructor de `ThreeDScene`, así que no las mezcle.
>
> `low_quality_config` está pensado para el nivel de baja calidad `-ql` de ManimCE; RTM no tiene niveles, así que este campo nunca se lee.

---

Véase también: [ThreeDCamera](../Cámaras/03-ThreeDCamera-la-cámara-3D.md), [MovingCameraScene](01-MovingCameraScene-paneo-y-zoom-de-cámara.md), [Fundamentos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
