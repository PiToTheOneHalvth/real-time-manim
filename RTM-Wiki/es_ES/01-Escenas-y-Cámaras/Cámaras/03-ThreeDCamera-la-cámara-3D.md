# ThreeDCamera (la cámara 3D)

La cámara 3D: la vista se almacena en cinco `ValueTracker`s (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`), por lo que puede tanto `set`/`get` el conjunto completo como animar los trackers directamente; la iluminación, el sombreado y el modo de proyección también son responsabilidad suya.

La vista normalmente se establece mediante `set_camera_orientation` / `move_camera` de `ThreeDScene` (véase [ThreeDScene](../Escenas-especiales/02-ThreeDScene-escena-3D.md)), y esta página cubre los parámetros del constructor y los métodos **propios** de la cámara.

## Parámetros

### clase ThreeDCamera (parámetros del constructor)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | distancia focal; **acepta** cualquier número positivo, cuanto mayor sea más plana es la perspectiva; use `set_focal_distance` en tiempo de ejecución |
| `shading_factor` | `float` | `0.2` | intensidad del sombreado claro/oscuro; **no lo pase**: en 0.21 se almacena pero no se usa (nada en el código base lo lee), así que ningún valor cambia la imagen |
| `default_distance` | `float` | `5.0` | distancia por defecto; **no lo pase**: como arriba, se almacena pero no se usa |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | posición de la fuente de luz; **acepta** cualquier coordenada — muévala al lado opuesto y las caras claras/oscuras del cubo se invierten (segmento 2 del ejemplo) |
| `should_apply_shading` | `bool` | `True` | si se deben sombrear los objetos 3D; **acepta** `True`/`False`, y cambiar el atributo en tiempo de ejecución también funciona (segmento 3 del ejemplo) |
| `exponential_projection` | `bool` | `False` | usar proyección exponencial para reducir la distorsión a distancia; **acepta** `True`/`False` (véase la sección de proyección para el ejemplo) |
| `phi` | `float` | `0` | ángulo polar inicial (ángulo con el eje Z, en radianes); **acepta** radianes (tiene efecto tal como se pasa en el constructor, segmento 1 del ejemplo) |
| `theta` | `float` | `-90 * DEGREES` | azimut inicial (alrededor del eje Z, en radianes); como arriba |
| `gamma` | `float` | `0` | ángulo de alabeo inicial (radianes); como arriba |
| `zoom` | `float` | `1` | factor de zoom inicial; como arriba |
| `**kwargs` | `Any` | — | se reenvía a `Camera.__init__` (véase [Camera](01-Camera-la-cámara-base-de-Cairo.md)) |

**Devuelve**: ninguno (construye una instancia).

Cómo hacer llegar los parámetros del constructor: `camera_class` de `Scene` solo acepta una **clase**, y el renderizador construye la cámara con una llamada `camera_class()` sin argumentos; para introducir parámetros del constructor debe usar `functools.partial(ThreeDCamera, ...)` o una subclase que sobrescriba los valores por defecto (los ejemplos usan `partial`).

También tenga en cuenta la distinción: el parámetro de "orientación de cámara angular por defecto" en el constructor de `ThreeDScene` (`default_angled_camera_orientation_kwargs`) se **almacena pero no se usa** (ambos motores renderizan una vista frontal, véase la página [ThreeDScene](../Escenas-especiales/02-ThreeDScene-escena-3D.md)), así que no lo confunda con los `phi`/`theta` propios de `ThreeDCamera`.

#### Ejemplo: clase ThreeDCamera (parámetros del constructor)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #"camera_class" solo acepta una clase (el renderizador la llama sin argumentos para construir la cámara),
        #los parámetros del constructor deben envolverse en functools.partial para que lleguen
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #rótulo en la parte superior
        self.camera.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla para que no gire con la cámara
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cube, cap)   #añadir los ejes, el cubo y el rótulo a la escena
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido: la vista ya está inclinada
        win.play(Wait(1.2))   #mantener 1.2 s: la vista inicial de los parámetros del constructor tiene efecto directamente
        win.close()   #cerrar la ventana RTM


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #también pasar "light_source_start_point" al constructor con partial: la luz cambia a la parte superior derecha frontal
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #rótulo en la parte superior
        self.camera.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cube, cap)   #añadir los ejes, el cubo y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer explícitamente la vista de nuevo al ángulo del segmento anterior, para comparar solo la iluminación
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido: sus caras claras/oscuras son opuestas a las del segmento anterior
        win.play(Wait(1.0))   #mantener 1.0 s
        win.close()   #cerrar la ventana RTM


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #rótulo en la parte superior
        self.camera.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cube, cap)   #añadir los ejes, el cubo y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido: las caras tienen distinto brillo
        win.play(Wait(0.7))   #mantener 0.7 s
        self.camera.should_apply_shading = False   #desactivar el sombreado: todas las caras pasan a tener el mismo color
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #cambiar el texto del rótulo en consecuencia
        win.play(Wait(1.0))   #mantener 1.0 s para ver el color plano
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: tres segmentos contrastados.

- el segmento 1 usa solo el parámetro del constructor `partial(ThreeDCamera, phi=70°, theta=-60°)` para establecer una vista inclinada; **sin** ninguna llamada a `set_camera_orientation`, la imagen ya está inclinada desde el principio, lo que demuestra que los parámetros del constructor de vista de `ThreeDCamera` realmente funcionan.
- el segmento 2 cambia la fuente de luz de la posición predeterminada "abajo a la izquierda atrás" a "arriba a la derecha delante" (`9*UP + 7*RIGHT + 10*OUT`), vuelve a fijar la vista al mismo ángulo con una llamada explícita y compara solo la iluminación: las caras claras/oscuras del cubo se invierten por completo.
- el segmento 3 demuestra `should_apply_shading`: la primera mitad tiene caras con distinto brillo (sombreado activado) y, tras desactivarlo a mitad, todas las caras pasan a ser del mismo azul (color plano).

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> Nota:
>
> - una conclusión verificada mediante extracción de fotogramas: los parámetros del constructor `phi`/`theta`/`gamma`/`zoom` propios de `ThreeDCamera` **sí tienen efecto** tanto en RTM como en ManimCE (segmento 1); lo que realmente se **almacena pero no se usa** es `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` del lado de `ThreeDScene`.
> - aun así, en el uso diario sigue siendo mejor llamar explícitamente a `self.set_camera_orientation(...)` en `construct`: no depende de la cadena del constructor y es lo más directo y fácil de cambiar.
> - `shading_factor`/`default_distance` son parámetros muertos en 0.21, así que no se moleste en ajustarlos.
> - que `MLWindow(1920, 1080)` se corrija a la fuerza a 1920×1080 es un aviso normal.

### Parámetros de vista de ThreeDCamera (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| Parámetro / Retorno | Tipo | Descripción |
| --- | --- | --- |
| `value` (los cinco `set_*`) | `float` | **acepta** cualquier número: `set_phi`/`set_theta`/`set_gamma` en radianes (a menudo con `DEGREES`), `set_zoom` un multiplicador y `set_focal_distance` una unidad de longitud; todos tienen efecto **inmediato** (sin animación) |
| los cinco `get_*` | `float` | leen la vista actual, devuelven un `float` |
| `get_value_trackers()` | `list[ValueTracker]` | devuelve los 5 trackers `[phi, theta, focal_distance, gamma, zoom]`; usar `animate` en un tracker es un cambio de vista animado |

#### Ejemplo: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #rótulo en la parte superior
        cam.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #lecturas de los cinco parámetros de vista
        cam.add_fixed_in_frame_mobjects(info)   #fijar también las lecturas a la pantalla
        self.add(axes, cube, cap, info)   #añadir los ejes, el cubo, el rótulo y las lecturas a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido
        cam.set_focal_distance(18.0)   #cambiar la distancia focal: tiene efecto inmediato
        cam.set_zoom(1.15)   #cambiar el zoom: tiene efecto inmediato
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #actualizar las lecturas
        win.play(Wait(1.2))   #mantener 1.2 s para ver la imagen ampliada
        win.close()   #cerrar la ventana RTM


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #rótulo en la parte superior
        cam.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cube, cap)   #añadir los ejes, el cubo y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        trackers = cam.get_value_trackers()   #5 ValueTrackers: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #animar el tracker theta: la cámara orbita
        win.play(Wait(0.6))   #mantener 0.6 s y terminar
        win.close()   #cerrar la ventana RTM


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cubo azul como referencia
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #rótulo en la parte superior
        cam.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cube, cap)   #añadir los ejes, el cubo y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        win.play(FadeIn(cube), run_time=0.5)   #el cubo aparece con un fundido
        cam.set_phi(0.6)   #cambiar el ángulo polar: tiene efecto inmediato, una vista cenital menos pronunciada
        cam.set_gamma(0.25)   #cambiar el ángulo de alabeo: tiene efecto inmediato, la imagen gira alrededor del eje de visión
        win.play(Wait(1.2))   #mantener 1.2 s para ver la vista tras el salto
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: cada segmento demuestra un tipo de uso.

- el segmento 1 lee los cinco parámetros de vista en pantalla; las dos líneas `set_focal_distance(18.0)` + `set_zoom(1.15)` acercan la imagen **inmediatamente**; las lecturas se actualizan al mismo tiempo a `zoom=1.15 focal=18.0`.
- el segmento 2 juega con los trackers: `get_value_trackers()` devuelve los 5 `ValueTracker`s en el orden `[phi, theta, focal_distance, gamma, zoom]`; animar el índice 1, el tracker theta, hace que la cámara orbite suavemente alrededor de la escena.
- el segmento 3 demuestra un salto instantáneo de vista: `set_phi(0.6)` hace que la cámara mire desde menos altura y `set_gamma(0.25)` hace girar la imagen alrededor del eje de visión; ambas líneas tienen efecto en un solo paso, sin animación de transición.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> Nota:
>
> - todos los `set_*` son saltos instantáneos; para una transición suave, use `animate` en un tracker (segmento 2) o use `move_camera` de `ThreeDScene` (véase la página [ThreeDScene](../Escenas-especiales/02-ThreeDScene-escena-3D.md)).
> - un tracker es un `ValueTracker` normal y también puede incluirse en un `AnimationGroup` y reproducirse junto con otras animaciones.
> - los ángulos siempre están en radianes: ya escriba `0.6` a mano o `70 * DEGREES`, ambos son valores en radianes.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | los objetos que se van a fijar (o liberar) |
| `use_static_center_func` | `bool` | `False` | solo para `add_fixed_orientation_mobjects`: fija el centro de rotación al centro en el momento de la llamada (ahorra un cálculo de `get_center` por fotograma) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | solo para `add_fixed_orientation_mobjects`: un centro de rotación personalizado para el bloqueo de orientación |

**Devuelve**: ninguno de ellos devuelve nada. `add_fixed_in_frame_mobjects` **fija el objeto a la pantalla** (se bloquean tanto la posición como la orientación, y no se mueve por mucho que gire la cámara; útil para títulos y fórmulas en una escena 3D); `add_fixed_orientation_mobjects` bloquea solo la **orientación** (el objeto sigue situado en el espacio 3D y respeta la perspectiva, pero no se voltea por completo como un objeto 3D normal); `remove_*` lo deshace.

#### Ejemplo: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #move_camera llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cube = Cube(side_length=1.2).set_color(BLUE)   #un cubo azul como referencia
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #un título que demuestra la fijación a pantalla
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #una etiqueta que demuestra el bloqueo de orientación
        tag.next_to(cube, UP)   #colocar la etiqueta en el espacio 3D encima del cubo
        cam.add_fixed_in_frame_mobjects(title)   #título: posición y orientación bloqueadas a la pantalla
        title.to_edge(UP)   #mover el título a la parte superior de la imagen
        cam.add_fixed_orientation_mobjects(tag)   #etiqueta: solo se bloquea la orientación, la posición permanece en el espacio 3D
        self.add(axes, cube, tag, title)   #añadir los cuatro objetos a la escena: add_fixed_* de la cámara solo registra el modo de dibujo, no añade por usted
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #establecer la vista explícitamente
        win.play(Wait(0.8))   #mantener 0.8 s para ver las posiciones de los dos objetos
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #orbitar 90°: el título no se mueve, la etiqueta se desplaza con el cubo por la imagen
        win.play(Wait(0.4))   #mantener 0.4 s
        cam.remove_fixed_in_frame_mobjects(title)   #deshacer la fijación a pantalla
        cam.remove_fixed_orientation_mobjects(tag)   #deshacer el bloqueo de orientación
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #orbitar una vez más: ambos objetos pasan a ser objetos 3D normales
        win.play(Wait(0.4))   #mantener 0.4 s y terminar
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: coloca una etiqueta verde en el espacio 3D encima del cubo y fija un título amarillo en la parte superior de la pantalla; después, `move_camera` orbita 90°: el título no se mueve y la etiqueta se desplaza con el cubo por la imagen mientras mantiene su orientación sin volcarse.

Luego `remove_fixed_*` libera ambos bloqueos y orbita una vez más; esta vez ambos textos pasan a ser objetos 3D normales y se inclinan con la vista. La diferencia entre bloqueado y no bloqueado es evidente.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> Nota:
>
> - **`add_fixed_*` de la cámara solo registra el modo de dibujo; no añade el objeto a la escena por usted** — olvide `self.add` y no aparecerá en absoluto (por eso el ejemplo incluye deliberadamente el título también en `self.add`); `ThreeDScene` también tiene métodos de escena con el mismo nombre, y esa versión sí añade por el camino, así que elija una de las dos entradas.
> - la posición de un objeto con orientación bloqueada sigue estando en el espacio 3D, y la distorsión de la perspectiva hace que se vea un poco inclinado; esto es normal.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | el punto o puntos 3D que se van a proyectar (una sola coordenada o un arreglo de coordenadas) |

**Devuelve**: coordenadas de pantalla proyectadas según la **vista actual** (un arreglo `[x, y, z]`; `project_points` devuelve una fila por punto). Se usa a menudo para convertir una posición 3D en coordenadas de pantalla para anotaciones.

#### Ejemplo: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #rótulo en la parte superior
        cam.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, cap)   #añadir los ejes y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        p1 = cam.project_point(ORIGIN)   #la coordenada proyectada del origen
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #las coordenadas proyectadas de los tres puntos
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #mostrar el resultado de la proyección en pantalla
        cam.add_fixed_in_frame_mobjects(info)   #fijar las lecturas a la pantalla
        self.add(info)   #añadir las lecturas a la escena
        win.play(Wait(1.2))   #mantener 1.2 s para ver los valores de proyección
        win.close()   #cerrar la ventana RTM


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   #un método de escena llama internamente a self.play, así que conectarlo primero a la ventana
        cam = self.camera   #la ThreeDCamera integrada en ThreeDScene
        axes = ThreeDAxes()   #los ejes 3D por defecto
        near = Cube(side_length=1.2).set_color(BLUE)   #el cubo cercano
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #el cubo lejano
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #rótulo en la parte superior
        cam.add_fixed_in_frame_mobjects(cap)   #fijar el rótulo a la pantalla
        cap.to_edge(UP)   #mover el rótulo a la parte superior de la imagen
        self.add(axes, near, far, cap)   #añadir los ejes, los dos cubos y el rótulo a la escena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #establecer la vista explícitamente
        cam.set_focal_distance(6.0)   #acercar la distancia focal: la perspectiva es más fuerte, así se aprecia la diferencia entre las dos proyecciones
        win.play(FadeIn(near, far), run_time=0.5)   #los dos cubos aparecen con un fundido
        win.play(Wait(0.8))   #mantener 0.8 s para ver la proyección normal
        cam.exponential_projection = True   #cambiar a proyección exponencial: los objetos lejanos ya no se amplían en exceso
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #cambiar el texto del rótulo en consecuencia
        win.play(Wait(1.0))   #mantener 1.0 s para comparar
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el segmento 1 proyecta el origen y los dos vectores unitarios `RIGHT` y `UP` a coordenadas de pantalla y los imprime; tenga en cuenta que la proyección se calcula para la **vista actual**, así que solo tiene sentido consultarla después de establecer la vista inclinada.

El segmento 2 lleva la distancia focal a 6.0 para reforzar la perspectiva; la primera mitad usa proyección normal (perspectiva lineal, donde el cubo verde lejano se amplía exageradamente), y a mitad se cambia `exponential_projection` a `True` y el objeto lejano se reduce de inmediato a un tamaño normal; esa es la diferencia entre las dos fórmulas de proyección.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> Nota:
>
> - `project_*` devuelve coordenadas según la matriz de proyección actual, y los valores cambian en cuanto gira la vista; las lecturas y la imagen siempre coinciden.
> - `exponential_projection` tiene efecto en cuanto se asigna en tiempo de ejecución, y cuanto menor es la distancia focal (más fuerte es la perspectiva), más obvia resulta la diferencia entre las dos proyecciones; la proyección lineal por defecto es suficientemente buena, y la proyección exponencial solo merece considerarse para escenas profundas ultraamplias.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | los objetos que se van a capturar |
| `**kwargs` | `Any` | — | se reenvían a `get_mobjects_to_display` |

**Devuelve**: nada. Semántica original: primero actualiza la matriz de rotación para la vista actual y luego "dispara" los objetos al arreglo de píxeles de la cámara.

**Sin vídeo**: este es el punto de entrada de la canalización de captura de píxeles de Cairo; RTM usa renderizado vectorial Vulkan y no tiene un arreglo de píxeles al que disparar, igual que la familia `capture_*` de la página [Camera](01-Camera-la-cámara-base-de-Cairo.md).

Entre los demás métodos de baja frecuencia, `get_rotation_matrix` (la matriz de rotación actual de 3×3) y `project_*` de arriba son cálculos puros y siempre están disponibles; véanse las secciones correspondientes para `add_fixed_*`.

---

Véase también: [ThreeDScene](../Escenas-especiales/02-ThreeDScene-escena-3D.md), [Camera](01-Camera-la-cámara-base-de-Cairo.md), [MovingCamera](02-MovingCamera-la-cámara-móvil.md), [Fundamentos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
