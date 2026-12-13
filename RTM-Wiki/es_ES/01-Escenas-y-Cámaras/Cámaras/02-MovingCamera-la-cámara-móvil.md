# MovingCamera (la cámara móvil)

Una cámara que sigue al visor `frame`: esté donde esté el `frame` y sea cual sea su tamaño, la imagen muestra esa porción de espacio. Esta página cubre los parámetros del constructor **propios** de la cámara, sus atributos y `auto_zoom`; la animación del visor para hacer pan/zoom/tilt (`frame.animate`, `Restore`) se cubre en la página [MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md).

## Parámetros

### class MovingCamera (parámetros del constructor)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | el mobject visor; **no lo pase**: aunque lo haga, `Camera.__init__` lo restablece al valor por defecto — al final de la construcción escribe `frame_height`/`frame_width`/`frame_center` por turnos, devolviendo un visor personalizado a 8.0×14.222 y desplazándolo de nuevo al origen; medido, pasarlo es igual que no pasarlo (imágenes idénticas byte a byte en ambos motores) |
| `fixed_dimension` | `int` | `0` | qué lado queda fijo al ajustar el frame (0 = derivar la altura a partir de la anchura); **no lo pase**: en 0.21 se almacena pero no se usa (el código que lo lee está comentado), así que nada de lo que pase cambia la imagen |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | color del trazo del visor; afecta al trazo propio del visor: por defecto el frame no está en la escena y tampoco se dibuja ninguno; cuando usted hace explícitamente `self.add(self.camera.frame)` y el trazo es visible, **RTM ahora también lo dibuja** |
| `default_frame_stroke_width` | `int` | `0` | anchura del trazo del visor; como arriba (por defecto `0` = sin salida de píxeles, cero cambios en los renderizados existentes) |
| `**kwargs` | `Any` | — | se reenvían a `Camera.__init__` (p. ej. `background_color`, véase [Camera](01-Camera-la-cámara-base-de-Cairo.md)) |

**Devuelve**: nada (construye una instancia). Atributos habituales (todos legibles/escribibles, véase la siguiente sección): `frame_height`, `frame_width`, `frame_center`; `frame` en sí es el mobject visor (para pan/zoom/tilt cámbielo, véase la página de MovingCameraScene).

Por qué esta sección no tiene vídeo: `Camera.__init__` devuelve `frame` al valor por defecto y `fixed_dimension` se almacena pero no se usa (igual en ambos motores); los dos parámetros de trazo solo dibujan el visor si usted añade explícitamente `self.camera.frame` a la escena con `add`, y un frame con la anchura de trazo por defecto 0 y relleno 0 no produce salida de píxeles en ninguno de los dos motores, así que renderizar un segmento con los valores por defecto no muestra ninguna diferencia.

Incidentalmente, el `camera_class` de `Scene` solo acepta una **clase**, y el renderizador construye la cámara con una llamada sin argumentos `camera_class()`. Para pasar realmente parámetros del constructor debe usar `functools.partial(MovingCamera, ...)` o una subclase que sobrescriba los valores por defecto — no merece la pena el esfuerzo para estos parámetros.

### MovingCamera.frame_height / frame_width / frame_center (propiedades)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | altura actual de la imagen (unidades de manim); **acepta** cualquier número positivo; asignarla **junto con** `frame_width` en una pareja 16:9 es lo que da un zoom proporcional |
| `frame_width` | `float` | `14.222` | anchura actual de la imagen; **acepta** cualquier número positivo; cambiarla a ella o a `frame_height` por separado distorsiona la imagen (véase la nota) |
| `frame_center` | `Point3DLike` o `Mobject` | `[0, 0, 0]` (centro de la imagen) | centro del visor; **acepta** cualquier coordenada, o puede pasar directamente un mobject (la cámara hace pan hacia él) |

**Devuelve**: el getter devuelve `float` / `Point3D`; el setter no devuelve nada (surte efecto de inmediato).

#### Ejemplo: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #la altura de imagen que quiere ver: cámbiela a 2.0 y vuelva a ejecutar para hacer un zoom de 4×

    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        cam = self.camera   #la cámara móvil incorporada de MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #el objetivo de la izquierda
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #el objetivo de la derecha
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #la altura y la anchura del visor (colocadas dentro de la imagen: tras hacer zoom, una etiqueta pegada al borde se sale de pantalla)
        self.add(a, b, info)   #añade los dos cuadrados y la lectura a la escena
        win.play(FadeIn(a, b), run_time=0.5)   #los dos cuadrados aparecen con un fundido: en este momento sigue el frame por defecto
        win.play(Wait(0.4))   #mantiene 0.4s
        cam.frame_height = self.HEIGHT   #cambia la altura
        cam.frame_width = self.HEIGHT * 16 / 9   #cambia la anchura para que cuadre en 16:9: solo una asignación en pareja da un zoom proporcional
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #refresca la lectura
        win.play(Wait(1.0))   #mantiene 1.0s para ver la imagen ampliada
        win.close()   #cierra la ventana RTM


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        cam = self.camera   #la cámara móvil incorporada de MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #el objetivo de la izquierda
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #el objetivo de la derecha
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #centro del visor
        self.add(a, b, info)   #añade los dos cuadrados y la lectura a la escena
        win.play(FadeIn(a, b), run_time=0.5)   #los dos cuadrados aparecen con un fundido
        win.play(Wait(0.4))   #mantiene 0.4s
        cam.frame_center = b   #mueve el centro del visor al cuadrado rojo (también se acepta un array de coordenadas)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #refresca la lectura
        win.play(Wait(1.0))   #mantiene 1.0s: la cámara hace pan hacia la derecha
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el primer segmento muestra primero dos cuadrados separados 5 unidades con el frame por defecto (`8.00 × 14.22`), luego fija `frame_height` a 4.0 y `frame_width` a 7.11 en 16:9 — asignar ambos es lo que da un único zoom proporcional limpio, la imagen se convierte al instante en un primer plano 2× y la lectura se refresca al mismo tiempo.

El segundo segmento demuestra el pan: `cam.frame_center = b` mueve todo el centro del visor al cuadrado rojo (esta línea también acepta un array de coordenadas, p. ej. `cam.frame_center = [4, 0, 0]`), la imagen se desplaza a la derecha, el cuadrado rojo queda centrado y el cuadrado azul sale de la vista.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> Nota:
>
> - `frame_height`/`frame_width` son dos setters **independientes** — cambiar **uno** por separado estira el visor fuera de 16:9: CE escala cada uno de los dos ejes por separado (distorsionando la imagen), mientras que RTM escala proporcionalmente por altura e ignora la anchura por completo, así que los dos motores difieren.
> - para un zoom proporcional seguro: asigne la pareja en 16:9 (como en el ejemplo), o use `frame.animate.set(width=...)` (se ajusta automáticamente a 16:9, véase la página de MovingCameraScene).
> - colocar el texto de la lectura dentro de la imagen (`move_to(UP * 1.6)`) es también un pequeño detalle con trampa: tras hacer zoom, un texto `to_edge(UP)` pegado al borde se sale directamente de pantalla.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

Apunta automáticamente la cámara a un grupo de objetos y hace zoom para encuadrarlos exactamente. Solo es válido para contenido 2D en el plano XY (es inexacto si la cámara ha sido rotada).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | los objetos en los que enfocar; tanto un único mobject como una lista funcionan |
| `margin` | `float` | `0` | margen adicional del visor (unidades de manim); cualquier número no negativo; **solo se añade en el lado "más ajustado"** (el tamaño lo decide el que tenga la mayor proporción entre anchura y altura) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: considerar solo los objetos **actualmente en pantalla**, e ignorar los que están fuera |
| `animate` | `bool` | `True` | `True` devuelve un constructor de animación reproducible (para pasárselo a `win.play`); `False` surte efecto de inmediato, la imagen salta directamente allí |

**Devuelve**: con `animate=True`, un constructor de animación reproducible; en caso contrario, el visor actualizado.

#### Ejemplo: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        cam = self.camera   #la cámara móvil incorporada de MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #el cuadrado de la izquierda
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #el círculo de la derecha
            Dot(color=YELLOW).shift(DOWN * 2),   #el pequeño punto de abajo
        )   #los tres objetos como un solo grupo
        self.add(group)   #añade los tres objetos a la escena
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #hace zoom con una animación para encuadrar exactamente los tres objetos
        win.play(Wait(0.6))   #mantiene 0.6s
        win.close()   #cierra la ventana RTM


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        cam = self.camera   #la cámara móvil incorporada de MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #el cuadrado de la izquierda
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #el círculo de la derecha
            Dot(color=YELLOW).shift(DOWN * 2),   #el pequeño punto de abajo
        )   #los tres objetos como un solo grupo
        self.add(group)   #añade los tres objetos a la escena
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: surte efecto de inmediato, la imagen salta directamente allí
        win.play(Wait(1.0))   #mantiene 1.0s
        win.close()   #cierra la ventana RTM


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        cam = self.camera   #la cámara móvil incorporada de MovingCameraScene
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #un cuadrado muy a la izquierda
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #el círculo de la derecha
        self.add(sq, circ)   #añade el cuadrado y el círculo a la escena
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #hace zoom primero sobre el círculo: el cuadrado sale del encuadre
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #el cuadrado está fuera de pantalla y se ignora: la cámara no se mueve
        win.play(Wait(0.5))   #mantiene 0.5s
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #sin restricción: el cuadrado también cuenta, así que la cámara se aleja
        win.play(Wait(0.5))   #mantiene 0.5s y termina
        win.close()   #cierra la ventana RTM
```

Qué hace este código: el vídeo tiene tres segmentos consecutivos.

- el primero empaqueta tres objetos (cuadrado, círculo, punto pequeño) en un solo grupo; `cam.auto_zoom(group, margin=0.5)` devuelve una animación que "encaja el visor alrededor de ellos", y reproducirla con `win.play` es un suave zoom de acercamiento más media unidad de margen.
- el segundo usa el mismo grupo y el mismo margen pero con `animate=False` — no se devuelve ninguna animación, y la imagen salta directamente a la vista objetivo en el mismo instante de la llamada.
- el tercero cubre `only_mobjects_in_frame`: primero hace zoom sobre el círculo de la derecha (empujando el cuadrado de la izquierda fuera del encuadre), luego llama a `[circle, square]` con `only_mobjects_in_frame=True` — el cuadrado está fuera de pantalla y se ignora, así que la cámara no se mueve; por último, la misma llamada sin la restricción cuenta también el cuadrado, así que la cámara se aleja para encajar ambos.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> Nota:
>
> - `auto_zoom` devuelve un constructor de animación `frame.animate`, y **debe** pasarse a `win.play` para que se mueva (con `animate=False` simplemente ajusta el visor y retorna, así que no lo envuelva en `play`).
> - `margin` no se reparte a medias entre los cuatro lados — se añade por entero al tamaño del lado que esté proporcionalmente más ajustado.
> - el uso típico de `only_mobjects_in_frame=True` es "enfocarse en lo que ya está en el plano actual, sin mover la cámara de un tirón para alcanzar objetos fuera de pantalla".

---

Véase también: [Camera](01-Camera-la-cámara-base-de-Cairo.md), [MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md), [ZoomedScene](../Escenas-especiales/03-ZoomedScene-escena-de-zoom-en-imagen-dentro-de-imagen.md), [Conceptos básicos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
