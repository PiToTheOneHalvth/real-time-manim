# ZoomedScene (escena de zoom en imagen dentro de imagen)

Una escena de zoom en imagen dentro de imagen: una subclase de `MovingCameraScene` con una "cámara de zoom" integrada (`self.zoomed_camera`, que a su vez es una `MovingCamera`) y una ventana pequeña que muestra el resultado del zoom (`self.zoomed_display`); `setup()` crea ambos objetos automáticamente.

Una vez activado el zoom, la ventana pequeña sigue mostrando lo que captura la cámara de zoom: coloque el marco de visión sobre un objetivo pequeño y ese objetivo crecerá en la ventana. En las pruebas de RTM, toda la cadena de imagen dentro de imagen funciona (incluida la animación de entrada con `animate=True` y la secuenciación manual).

## Parámetros

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | clase de cámara principal. **No recomendado** cambiarla: el registro de la ventana pequeña en la cámara principal depende de `add_image_mobject_from_camera` de `MultiCamera` |
| `zoomed_display_height` | `float` | `3` | altura de la ventana de zoom (espacio de pantalla, sin relación proporcional con el fotograma principal); **acepta** cualquier número positivo |
| `zoomed_display_width` | `float` | `3` | anchura de la ventana de zoom; **acepta** cualquier número positivo, el ejemplo 2 usa `4` |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | coordenada central de la ventana pequeña; cuando es `None` (el valor por defecto), se posiciona mediante `corner`; normalmente déjelo vacío |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | en qué esquina se sitúa la ventana pequeña; **acepta** `UP + RIGHT` (arriba a la derecha, por defecto), `DOWN + LEFT` (abajo a la izquierda) y otras combinaciones de direcciones |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | separación entre la ventana pequeña y la esquina; **acepta** números positivos, el ejemplo 2 usa `0.3` |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | configuración de la cámara de zoom (marco de visión); normalmente no la modifique |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | configuración de la imagen `ImageMobject` de la ventana pequeña; normalmente déjela vacía |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | posición inicial del marco de visión del zoom (decide qué se amplía justo después de activarlo); puede cambiarla, pero los ejemplos lo mueven en el sitio con `frame.move_to()` |
| `zoom_factor` | `float` | `0.15` | el recíproco del factor de zoom: tamaño del marco de visión = ventana pequeña × `zoom_factor`, así que **cuanto menor, mayor es el zoom**; **acepta** `0.05` ~ `0.5`, los ejemplos contrastan `0.15` y `0.08` |
| `image_frame_stroke_width` | `float` | `3` | grosor del trazo del borde blanco de la ventana pequeña; **acepta** `0` (sin borde) ~ `6` |
| `zoom_activated` | `bool` | `False` | **no recomendado establecerlo a mano**: lo gestiona `activate_zooming()`; establecerlo a `True` manualmente solo omite el paso de registro y falla directamente |
| `**kwargs` | `Any` | — | se reenvían a `MovingCameraScene.__init__` (el marco de visión, etc.; véase [MovingCameraScene](01-MovingCameraScene-paneo-y-zoom-de-cámara.md)) |

> **Devuelve**: ninguno (construye una instancia).

#### Ejemplo: cambiar los parámetros del constructor

La misma escena y el mismo conjunto de animaciones, cambiando solo cuatro parámetros del constructor: el paso por defecto (`0.15`, `3×3`, arriba a la derecha) y uno más agresivo (`0.08`, `4×2.5`, abajo a la izquierda).

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # un objetivo "pequeño y denso": texto y puntos pequeños, ilegibles sin zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muy pequeño
        Dot(radius=0.04, color=GREEN),              # dos puntos pequeños
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # colocarlo abajo a la izquierda del centro del fotograma

class ZoomBase(ZoomedScene):
    LABEL = ""   # las subclases rellenan el texto del título de este clip
    KW = {}      # las subclases rellenan los parámetros del constructor que se pasan a ZoomedScene.__init__

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # pasar las claves de "KW" a ZoomedScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        target = make_target()   # el objetivo pequeño al que hacer zoom
        self.add(target)   # añadirlo a la escena (es demasiado pequeño para leerlo aquí)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # el título superior muestra los parámetros actuales del constructor
        self.add(cap)   # añadirlo a la escena (en una escena 2D el texto está fijado a la pantalla por defecto)
        self.activate_zooming(animate=False)   # activar el zoom: la ventana pequeña aparece al instante, sin animación
        self.zoomed_camera.frame.move_to(target)   # colocar el marco de visión de la lupa sobre el objetivo
        win.play(Wait(0.8))   # pausar 0.8 s para ver el resultado del zoom
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # mover el objetivo a la derecha, fuera del marco de visión
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # el marco de visión lo sigue
        win.play(Wait(0.4))   # pausar 0.4 s y terminar
        win.close()   # cerrar la ventana RTM


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # el paso por defecto: marco al 15 %
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # el paso más agresivo: marco al 8 % = aproximadamente 12x de zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

Qué hace este código: cada clip coloca un objetivo demasiado pequeño para leerlo (texto pequeño + dos puntos pequeños), `activate_zooming(animate=False)` hace que la ventana pequeña aparezca al instante y, después, el marco de visión del zoom se mueve con `move_to` sobre el objetivo —la ventana pequeña muestra inmediatamente la imagen ampliada. A continuación, el objetivo se desplaza a la derecha fuera del marco de visión (la ventana queda en blanco) y el marco de visión se mueve con `animate.move_to` detrás de él para volver a alinearse.

La única diferencia entre los dos clips son los parámetros del constructor: el primero es el paso por defecto `0.15` / `3×3` / arriba a la derecha; el segundo es `0.08` / `4×2.5` / abajo a la izquierda ajustado a `0.3`, aproximadamente 12x de zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> Nota: `zoom_factor` es "el marco de visión en relación con la ventana pequeña", así que **cuanto menor, mayor es el zoom** (`0.15` ≈ 6.7x, `0.08` ≈ 12.5x), no "zoom de 0.15x".
>
> El marco de visión `self.zoomed_camera.frame` es simplemente el marco de visión de `MovingCamera`; `.animate.move_to(...)` sobre él hace que la lupa siga al objetivo (dejar que el objetivo se deslice primero y luego hacer que el marco lo alcance es la prueba de que el marco de visión se está moviendo).
>
> La anchura y la altura de la ventana pequeña no guardan ninguna relación proporcional con el fotograma principal, así que ponga lo que quiera; cambiar la esquina solo cambia `zoomed_display_corner`.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

Activa el zoom: registra la ventana pequeña en la cámara principal, la coloca en la capa de primer plano y establece `zoom_activated` en `True`. Solo después de eso `self.zoomed_camera.frame` es "el marco de visión de la lupa", y animarlo con `animate` elige dónde hacer zoom.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: la ventana pequeña aparece en un fotograma; `True`: primero reproduce "la cámara se acerca" y luego "la ventana pequeña emerge" como dos animaciones de entrada (internamente `self.play`, así que en RTM establezca primero `self.play = win.play`) |

> **Devuelve**: ninguno.

#### Ejemplo: cambiar `activate_zooming(animate)`

La misma escena cambiando solo el parámetro `animate`, ejecutada como dos clips: aparición instantánea frente a con animaciones de entrada.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # un objetivo "pequeño y denso": texto y puntos pequeños, ilegibles sin zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muy pequeño
        Dot(radius=0.04, color=GREEN),              # dos puntos pequeños
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # colocarlo abajo a la izquierda del centro del fotograma

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # las subclases lo cambian a True para ver la animación de entrada de la ventana pequeña
    LABEL = ""        # las subclases rellenan el texto del título de este clip

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # ambas clases comparten el mismo zoom_factor y comparan solo animate

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # con animate=True, activate_zooming llama internamente a self.play, así que conéctelo primero a la ventana
        target = make_target()   # el objetivo pequeño al que hacer zoom
        self.add(target)   # añadirlo a la escena
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # el título superior muestra el valor de animate
        self.add(cap)   # añadirlo a la escena
        self.activate_zooming(animate=self.ANIMATE)   # False = la ventana pequeña aparece al instante; True = acercar primero la cámara y luego hacer emerger la ventana
        self.zoomed_camera.frame.move_to(target)   # colocar el marco de visión de la lupa sobre el objetivo
        win.play(Wait(0.8))   # pausar 0.8 s para ver el resultado del zoom
        win.close()   # cerrar la ventana RTM


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # la ventana pequeña aparece directamente
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # reproducir las animaciones de entrada
    LABEL = "activate_zooming(animate=True)"
```

Qué hace este código: la clase base fija `zoom_factor` en `0.15` y permite que solo las subclases cambien `ANIMATE`. En el primer clip `animate=False`: la ventana pequeña aparece en un fotograma y el marco de visión va directamente al objetivo y comienza a hacer zoom; en el segundo `animate=True`: primero reproduce "la cámara se acerca" (el marco de visión se encoge de pantalla completa al tamaño del zoom), luego "la ventana pequeña emerge" (la ventana se despliega desde la esquina), y solo cuando terminan las animaciones se alinea con el objetivo.

Los dos clips terminan con el mismo fotograma; la única diferencia es cómo hace su entrada la ventana pequeña.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> Nota: con `animate=True`, `activate_zooming` reproduce dos animaciones seguidas, así que en RTM debe escribir primero `self.play = win.play`, o las animaciones no se reproducirán.
>
> Antes de `activate_zooming`, la ventana pequeña aún no está registrada en la cámara principal y no puede verse en absoluto en el fotograma, así que `frame.move_to(target)` debe ir **después**. Las dos subclases difieren en un solo booleano, por lo que puede cambiar `ANIMATE` y volver a ejecutarlas una junto a otra.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

Devuelven la animación "la cámara se acerca", la animación "la ventana pequeña emerge" y la relación de zoom actual, respectivamente; cuando quiera secuenciar la entrada usted mismo, use este trío en lugar de `activate_zooming(animate=True)`.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | duración de la animación de acercamiento (solo `get_zoom_in_animation`; el ejemplo usa `1.2`) |
| `**kwargs` | `Any` | — | se reenvían a `ApplyMethod` (ambos métodos de animación lo aceptan, p. ej. `run_time=0.8`) |

> **Devuelve**: los dos métodos de animación devuelven `ApplyMethod` (páselo a `win.play` para reproducirlo); `get_zoom_factor` devuelve la relación de zoom como `float` (sin parámetros), medida como `= view-frame height ÷ small-window height`, coincidiendo con el parámetro del constructor `zoom_factor`.

#### Ejemplo: hacer a mano `get_zoom_in_animation`

Realice a mano los tres pasos de `activate_zooming(animate=True)`, controlando completamente el ritmo, e imprima `get_zoom_factor()` al final.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # un objetivo "pequeño y denso": texto y puntos pequeños, ilegibles sin zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muy pequeño
        Dot(radius=0.04, color=GREEN),              # dos puntos pequeños
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # colocarlo abajo a la izquierda del centro del fotograma

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # el paso por defecto de 0.15

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # todas las animaciones secuenciadas a mano a continuación pasan por win.play
        target = make_target()   # el objetivo pequeño al que hacer zoom
        self.add(target)   # añadirlo a la escena

        # hacer a mano los tres pasos de activate_zooming(animate=True), marcando usted mismo el ritmo:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) registrar la ventana pequeña en la cámara principal
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "la cámara se acerca": el marco de visión se encoge de pantalla completa al tamaño del zoom
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "la ventana pequeña emerge": se despliega desde la posición de la ventana
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # poner el marco de visión y la ventana pequeña encima

        ratio = self.get_zoom_factor()   # relación de zoom = altura del marco de visión del zoom / altura de la ventana pequeña
        print("get_zoom_factor() =", ratio)   # imprimir la relación de zoom en la consola
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # mostrar también una copia en la parte superior
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # añadirlo a la escena
        self.zoomed_camera.frame.move_to(target)   # colocar el marco de visión de la lupa sobre el objetivo
        win.play(Wait(0.8))   # pausar 0.8 s para ver el resultado del zoom
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: descompone `activate_zooming(animate=True)` y lo construye por su cuenta: (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` registra la ventana pequeña en la cámara principal (esto es lo primero que hace `activate_zooming` internamente), (2) reproduce `get_zoom_in_animation(run_time=1.2)` para que el marco de visión se encoja de pantalla completa al tamaño del zoom, (3) reproduce `get_zoomed_display_pop_out_animation(run_time=0.8)` para que la ventana pequeña emerja de la esquina, y luego `add_foreground_mobjects` coloca el marco de visión y la ventana pequeña en la capa superior.

Luego `get_zoom_factor()` imprime la relación de zoom tanto en la consola como en la parte superior de la pantalla y, por último, se alinea con el objetivo para mostrar el resultado del zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> Nota: el orden de los tres pasos no puede alterarse: la ventana pequeña debe registrarse antes de que se reproduzcan las dos animaciones y, finalmente, `add_foreground_mobjects(...)` coloca el marco de visión y la ventana pequeña en la capa superior, o el contenido de la escena se superpone a la ventana pequeña.
>
> `get_zoom_in_animation` usa `run_time=2` por defecto; al secuenciar a mano, pase su propio valor para ajustar el ritmo.
>
> Se ha medido que `get_zoom_factor()` devuelve `0.15`, exactamente el valor del parámetro del constructor `zoom_factor` (altura del marco de visión ÷ altura de la ventana pequeña).

---

Véase también: [MovingCameraScene](01-MovingCameraScene-paneo-y-zoom-de-cámara.md), [MovingCamera](../Cámaras/02-MovingCamera-la-cámara-móvil.md), [Conceptos básicos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
