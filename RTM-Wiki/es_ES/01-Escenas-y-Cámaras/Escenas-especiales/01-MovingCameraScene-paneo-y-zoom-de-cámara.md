# MovingCameraScene (paneo y zoom de cámara)

Una escena cuya cámara puede moverse: el fotograma de vista `self.camera.frame` es un `ScreenRectangle`, y animarlo panea y hace zoom de la toma. Mientras `frame` se mueva, toda la escena cuenta como "en movimiento" y se redibuja fotograma a fotograma.

## Parámetros

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | clase de cámara. **Puede pasar**: `MovingCamera` (por defecto), `MultiCamera` (también tiene un `frame`, más una cámara de zoom adicional), cualquier otra subclase de `Camera`; **no recomendado**: `Camera` — no tiene `frame`, y todo el paneo y zoom deja de funcionar |
| `**kwargs` | `Any` | — | se reenvía a `Scene.__init__`; **solo se pueden pasar las cuatro palabras clave siguientes** (`camera_class` ya está ocupado por el parámetro del mismo nombre en la línea anterior); cualquier otra cosa genera `TypeError` |

> **Devuelve**: ninguno (construye una instancia).

Las cuatro palabras clave que acepta `**kwargs`:

| Palabra clave | Tipo / Por defecto | Valores aceptados | ¿Vale la pena cambiarla? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (toma `config.seed`) | cualquier entero | puede cambiarla; fije un número para reproducibilidad; las diferencias entre fotogramas se muestran en el ejemplo de abajo |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **no vale la pena cambiarla**: RTM ejecuta los updaters en cada fotograma, y ambos valores se renderizan de forma idéntica en las pruebas |
| `skip_animations` | `bool` / `False` | `True`, `False` | **no vale la pena cambiarla**: RTM no toma la ruta de omisión de manim, `animate` se ejecuta con normalidad, y los fotogramas son idénticos en las pruebas |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | normalmente se deja vacío | **no vale la pena cambiarla**: RTM gestiona la ventana y la grabación por sí mismo; no se ha probado un renderer personalizado, así que no se meta en ese berenjenal |

#### Ejemplo: cambiar `camera_class`

El fotograma de vista `self.camera.frame` solo existe cuando `camera_class` es `MovingCamera` (el valor por defecto); cambie a un `Camera` simple y `frame` desaparece, así que todo el paneo y zoom deja de funcionar.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # clase de cámara: cámbiela a "Camera" y vuelva a ejecutar; el fotograma de vista desaparece

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # pase "camera_class" a Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cree una ventana RTM
        win.scene = self   # vincule la escena de manim llamada "self" a la ventana RTM llamada "win"
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # cuadrado azul a la izquierda del fotograma
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # cuadrado rojo a la derecha del fotograma
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # línea 1: el nombre de la clase de cámara actual
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # línea 2: ¿hay un fotograma de vista?
        ).arrange(DOWN, buff=0.08)   # apile las dos líneas verticalmente
        head.move_to(left)   # coloque las dos líneas dentro del cuadrado izquierdo; también se escalan cuando la cámara hace zoom
        self.add(left, right, head)   # añada los tres objetos a la escena
        win.play(FadeIn(left), run_time=0.9)   # haga aparecer el cuadrado izquierdo con un fundido
        if hasattr(self.camera, "frame"):   # solo "MovingCamera" tiene "frame"; un "Camera" simple nunca entra en esta rama
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # reduzca el fotograma a 4 y muévalo a la izquierda = acercar
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # amplíe el fotograma a 14 y vuelva a centrarlo = alejar
        win.play(Wait(1.6))   # espere 1.6 s
        win.close()   # cierre la ventana RTM
```

Qué hace este código: primero abre una ventana RTM y vincula la escena actual a ella; luego coloca un cuadrado a cada lado del fotograma y sitúa dos líneas de texto — «qué cámara se está usando» y «si esta cámara tiene un fotograma de vista» — dentro del cuadrado izquierdo.

Durante la reproducción, hace aparecer el cuadrado izquierdo con un fundido y luego comprueba si `self.camera` tiene un `frame`: si es así, reduce el fotograma a 4 y lo mueve al cuadrado izquierdo (acercar), después lo amplía a 14 y lo vuelve a centrar (alejar); si no, no hace nada y solo espera 0.5 s. Así que cambie `CAM` a `Camera`, vuelva a ejecutar y el paneo y zoom nunca ocurrirá, mientras que las dos líneas pasan de `frame=True` a `frame=False`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> Nota: `MLWindow(w, h)` devuelve exactamente el tamaño solicitado; una combinación válida pero no probada imprime una línea de aviso, y un tamaño fuera de rango genera `OutputFormatError`.
>
> Las dos etiquetas están **dentro** del cuadrado (coordenadas del mundo), así que se escalan junto con él cuando la cámara hace zoom; esto es justamente la prueba de que "la cámara realmente se está moviendo".
>
> Además, tras cambiar a `Camera`, `self.camera.frame` no existe, y el ejemplo recurre a la rama `hasattr`; si su propio código escribe `self.camera.frame` directamente, se genera `AttributeError`.

#### Ejemplo: cambiar `**kwargs`

`**kwargs` se pasa a `Scene.__init__` tal cual. `random_seed` cambia la secuencia aleatoria, lo que se ve directamente; en las pruebas, `always_update_mobjects` / `skip_animations` no cambian los fotogramas de RTM (véase la tabla de `**kwargs` al principio de esta sección).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # semilla aleatoria: cámbiela a 7 y vuelva a ejecutar; cambia el orden de colores de la fila de cuadrados

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # reenvíe "random_seed" a Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cree una ventana RTM
        win.scene = self   # vincule la escena de manim llamada "self" a la ventana RTM llamada "win"
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # muestre la semilla actual en la parte superior de la pantalla
        order = [0, 1, 2, 3, 4]   # prepare una lista de índices 0~4
        random.shuffle(order)   # mezcle; el resultado lo decide el parámetro del constructor "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # cinco colores
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # imprima el orden en la consola para compararlo
        win.play(FadeIn(g), run_time=1.0)   # haga aparecer toda la fila con un fundido
        win.play(Wait(1.6))   # espere 1.6 s
        win.close()   # cierre la ventana RTM
```

Qué hace este código: mezcla `[0, 1, 2, 3, 4]` con la secuencia aleatoria decidida por `random_seed`, y luego hace aparecer con un fundido cinco cuadrados de colores dispuestos de izquierda a derecha en el orden mezclado, mientras la semilla actual se muestra en la parte superior de la pantalla y el resultado de la mezcla también se imprime en la consola.

La escena no tiene otra fuente de aleatoriedad, así que el orden de colores de la fila lo decide por completo el único número `random_seed`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> Nota: `random_seed` solo afecta a los números aleatorios, no a la animación en sí; fije `SEED` si quiere que cada ejecución salga idéntica, y otro entero da otra disposición. Además, `Square` es solo trazo por defecto y no tiene relleno; para uno sólido, añada `.set_fill(color, 0.6)` usted mismo.

Con solo este número cambiado en la misma escena, los dos vídeos difieren píxel a píxel; mientras que cambiar solo los otros parámetros (como `always_update_mobjects`, `skip_animations`) hace que RTM produzca dos fotogramas idénticos byte a byte:

| `**kwargs` | Medición de RTM |
| --- | --- |
| `random_seed` | los fotogramas cambian con la semilla (tabla anterior) |
| `always_update_mobjects` | sin diferencia: RTM ejecuta los updaters en cada fotograma, a diferencia de manim, donde "un Wait quieto lo congela todo" |
| `skip_animations` | sin diferencia: RTM no toma la ruta de omisión de manim, `animate` se ejecuta con normalidad |

### self.camera.frame (el fotograma de vista)

**Qué hace**: el mobject del fotograma de vista de la cámara (`ScreenRectangle`). Llamar a `save_state()` / `animate.set(width=...)` / `Restore(...)` sobre él panea y hace zoom de la toma; lo proporciona `MovingCamera` y no tiene parámetro de constructor propio.

Las propiedades que puede leer y escribir directamente son las siguientes (cambiarlas con `.animate` produce movimiento de cámara):

| Parámetro | Tipo | Por defecto | Valores aceptados | ¿Vale la pena cambiarla? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | cualquier número positivo, comúnmente `2` ~ `14` | puede cambiarla (el zoom es exactamente esto); no la haga tan pequeña que no quepa ni un solo objeto, o toda la pantalla se vuelve negra |
| `height` | `float` | `8.0` | cualquier número positivo | **no vale la pena establecerla directamente**: `width` / `height` están bloqueados a 16:9; cambie uno y el otro se ajusta automáticamente (`width=4` → `height=2.25`) |
| posición (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (centro del fotograma) | cualesquiera coordenadas | puede cambiarla (el paneo es exactamente esto); tenga en cuenta que `center()` es un método y no se le puede asignar un valor |

**Devuelve**: la propiedad en sí es un `ScreenRectangle`; puede leer y escribir su posición y tamaño (por defecto `height=8.0`, `width=14.222`).

#### Ejemplo: `self.camera.frame`

`set(width=...)` solo cambia el zoom y `move_to(...)` solo cambia el centro; las dos tareas están claramente separadas; `save_state()` + `Restore(...)` devuelve la cámara a la vista completa inicial.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # ancho del fotograma de vista: establézcalo en 2.0 para un paso más cercano, 14.0 para la vista completa

    def construct(self):
        win = MLWindow(1920, 1080)   # cree una ventana RTM
        win.scene = self   # vincule la escena de manim llamada "self" a la ventana RTM llamada "win"
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # el objetivo izquierdo
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # el objetivo derecho
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # muestre el ancho actual del fotograma de vista

        def pin(m):   # mantenga la etiqueta en la parte inferior del fotograma de vista y escálela con el ancho del fotograma, para que su tamaño en pantalla nunca cambie
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # fije la etiqueta del ancho a la parte inferior del fotograma de vista
        self.add(a, b, t)   # añada los tres objetos a la escena
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # altura por defecto 8.0, ancho 14.222
        self.camera.frame.save_state()   # recuerde el estado actual (vista completa) para que Restore pueda restaurarlo después
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # cambie solo el ancho = solo zoom; el centro del fotograma no se mueve
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # cambie solo el centro = solo paneo; el zoom no cambia
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # el ancho sigue siendo el valor establecido arriba; el centro se ha movido al cuadrado a
        win.play(Restore(self.camera.frame), run_time=1.5)   # vuelva a la vista completa desde save_state
        win.play(Wait(1.6))   # espere 1.6 s
        win.close()   # cierre la ventana RTM
```

Qué hace este código: primero coloca un cuadrado a cada lado y una etiqueta de ancho que sigue a la cámara en la parte inferior, e imprime el tamaño inicial del fotograma de vista (`height=8.0`, `width=14.222`); después `save_state()` recuerda la vista completa.

Después realiza tres pasos en orden: cambia solo `width` (el centro del fotograma no se mueve, solo el zoom), cambia solo `move_to` (el zoom no cambia, solo el paneo) y usa `Restore` para volver a la vista completa original de una vez; luego espera 0.5 s y termina. La consola imprime el tamaño antes y después del zoom, donde puede ver que el ancho pasa a ser `WIDTH` y la altura se ajusta automáticamente a 16:9.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> Nota: el fotograma de vista es 16:9, así que `set(width=...)` calcula `height` por usted (`width=4` → `height=2.25`); por lo tanto, **no** cambie `height` usted mismo, o se rompe la relación de aspecto.
>
> Tampoco haga demasiado zoom de acercamiento: cuando `width` es tan pequeño que no cabe ni un solo objeto, toda la pantalla se vuelve negra; el ejemplo coloca los dos cuadrados en `±1.5` precisamente para que todavía haya algo en el fotograma con `width=2.0`.
>
> La etiqueta del ancho está fijada a la parte inferior del fotograma de vista y se escala con el ancho del fotograma, así que siempre se ve del mismo tamaño en pantalla, sin importar el zoom.

Los tres anchos del fotograma de vista generan tres fotogramas visiblemente distintos; en cada clip, `move_to(a)` mueve solo el centro y `Restore` restablece tanto el zoom como el centro.

---

Véase también: [MovingCamera](../Cámaras/02-MovingCamera-la-cámara-móvil.md), [ZoomedScene](03-ZoomedScene-escena-de-zoom-en-imagen-dentro-de-imagen.md), [Fundamentos de escena](../Escenas/01-Conceptos-básicos-de-Scene.md)
