# Conceptos básicos de Scene

Un script RTM = una clase que hereda de `Scene` + un `construct()` sobrescrito. `setup()` se ejecuta primero, para preparar objetos compartidos; `construct()` se ejecuta después, y toda su animación va aquí.

RTM impulsa este proceso directamente desde el módulo record — no pasa por la línea de comandos de `manim`, ni por `Scene.render`.

## Parámetros

### clase Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **no lo pase**: RTM toma el control de la ventana y de la grabación por sí mismo, así que un renderer personalizado carece de sentido |
| `camera_class` | `type[Camera]` | `Camera` | la clase de cámara que usa esta escena. **acepta** cualquier subclase de `Camera`; las escenas especiales la sustituyen automáticamente (p. ej. [MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md) usa `MovingCamera`); normalmente no la pasa a mano |
| `always_update_mobjects` | `bool` | `False` | **no es aconsejable cambiarlo**: solo afecta a la decisión de RTM sobre una "Wait estática" (congelar o avanzar el conteo de fotogramas); la salida medida no muestra diferencias |
| `random_seed` | `int \| None` | `None` (toma `config.seed`) | semilla aleatoria; codifique un número fijo para lograr reproducibilidad. **acepta** cualquier entero; la imagen cambia con la semilla (véase el ejemplo) |
| `skip_animations` | `bool` | `False` | **no es aconsejable cambiarlo**: RTM no toma la ruta de omisión de manim, `animate` se ejecuta como siempre; la salida medida no muestra diferencias |

> **Devuelve**: nada (construye una instancia). **No** sobrescriba a la ligera `__init__` en su propia escena: sobrescríbalo solo cuando necesite pasar parámetros al constructor (como `random_seed`), y reenvíe `super().__init__(...)`; coloque cualquier otra preparación en `setup()`.

#### Ejemplo: los parámetros del constructor `Scene.__init__`

De los cinco parámetros solo `random_seed` es directamente visible: cambie solo ese número en la misma escena y el orden de colores de los cinco cuadrados cambia. Los valores actuales de `camera_class` / `always_update_mobjects` / `skip_animations` también se imprimen en pantalla.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #semilla aleatoria: cámbiela a 7 y ejecute de nuevo; el orden de colores de los cinco cuadrados cambia

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #pasa "random_seed" a Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #tres líneas de etiqueta: imprimen en pantalla los valores actuales de los parámetros del constructor
        order = [0, 1, 2, 3, 4]   #prepara una lista de índices 0..4
        random.shuffle(order)   #mezcla; el resultado lo determina únicamente "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #cinco colores
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #crea los cuadrados en el orden de índices mezclado
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #los ordena de izquierda a derecha en una fila; orden de colores = orden de la mezcla
        self.add(info, row)   #añade las etiquetas y esta fila de cuadrados a la escena
        win.play(FadeIn(row), run_time=1.0)   #hace aparecer toda la fila con un fundido
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: sobrescribe `__init__` para pasar `SEED` a `random_seed` de `Scene.__init__`; luego, en `construct`, usa la secuencia aleatoria determinada por esa semilla para mezclar `[0, 1, 2, 3, 4]` y hace aparecer con un fundido una fila de cinco cuadrados de colores en el orden mezclado. En la parte superior de la pantalla se muestran el `random_seed` actual, `camera_class` y los otros dos parámetros booleanos.

La escena no tiene ninguna otra fuente de aleatoriedad, así que el orden de colores de esta fila lo decide por completo el único número `random_seed` — la primera mitad del vídeo es `SEED = 1` (verde, amarillo, blanco, azul, rojo) y la segunda mitad es `SEED = 7` (blanco, azul, amarillo, rojo, verde).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> Nota: `random.seed` / `np.random.seed` ya han recibido semilla dentro de `Scene.__init__`, y cualquier llamada aleatoria posterior en su código consume esa semilla; para obtener exactamente el mismo resultado en cada ejecución, codifique `SEED`.
>
> El valor por defecto es `camera_class=Camera`, que es la `Camera` que se muestra en pantalla; para una cámara especial como `MovingCamera` véase [MovingCamera](../Cámaras/02-MovingCamera-la-cámara-móvil.md).

### Ciclo de vida de Scene: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| Método | Cuándo se ejecuta | ¿Lo llama RTM? | Descripción |
| --- | --- | --- | --- |
| `setup()` | antes de `construct()` | sí | sin parámetros, sin valor de retorno. Coloque aquí la preparación de objetos compartidos (cuadrados, gráficas, configuración de la cámara); también es lo que inicializa subclases como `MovingCameraScene` y `ZoomedScene` |
| `construct()` | después de `setup()` | sí | sin parámetros, sin valor de retorno. Todo su código de animación va aquí: ponga cosas en pantalla con `add(...)`, reproduzca animaciones con `win.play(...)`, quítelas con `remove(...)` |
| `tear_down()` | cuando la escena finaliza | sí | sin parámetros, sin valor de retorno. manim lo llama al final de `Scene.render()`; RTM lo llama desde el ciclo de vida de record (`scene_lifecycle` en `real_time_manim/record.py`) dentro de un try/finally, lo que garantiza que se ejecute **una vez** tanto en la ruta normal como en la de excepción, y solo ejecuta su hook sin desencadenar la segunda limpieza del escritor de archivos (verificado por pytest `tests/test_gap_wait_timeline.py`). También puede colocar la limpieza final al término de `construct()` (incluso después de `win.close()`) |

#### Ejemplo: esqueleto del script (setup → construct)

El cuadrado preparado en `setup` se dibuja en `construct`, lo que demuestra que `setup` realmente se ejecuta primero; el print de `tear_down` aparece cuando la escena finaliza.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup se ejecuta antes que construct; úselo para preparar objetos compartidos

    def tear_down(self):
        print("tear_down ran")   #(RTM también llama a esto desde 2026-10-16: el try/finally del ciclo de vida de record garantiza una ejecución)

    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = MathTex(r"\text{setup} \to \text{construct}", font_size=40, color=YELLOW).to_edge(UP)   #on-screen title (Typst math typesetting)
        self.add(title)   #añade el título a la escena
        win.play(Create(self.square), run_time=1.5)   #dibuja el cuadrado preparado en setup()
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: `setup()` crea un cuadrado azul y lo guarda en `self.square`; `construct()` abre una ventana RTM, coloca una línea de título arriba, luego dibuja ese cuadrado con `Create` y finalmente espera 1.6 segundos para terminar.

Que el cuadrado se pueda dibujar demuestra que `setup()` se ejecuta antes que `construct()`. `tear_down()` se ejecuta cuando la escena finaliza e imprime `tear_down ran` en la consola — ejecútelo una vez para comprobarlo.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> Nota: `MLWindow(w, h)` utiliza el tamaño que le pasas; una combinación válida pero no probada imprime una línea de aviso, y un tamaño fuera de rango genera `OutputFormatError`.
>
> Coloque en `setup()` cualquier preparación compartida por varias escenas — RTM añadió una llamada de ciclo de vida dedicada para ello, y el visor `self.camera.frame` de `MovingCameraScene` se crea en `setup()`.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | cuando es `True`, abre el visor de archivos después del renderizado |

Devuelve `bool` (`True` significa que la escena debe ejecutarse de nuevo).

**RTM no pasa por `Scene.render`**: el módulo record (`fast_record_scene` / `record_scene`) impulsa la escena directamente como `setup` → `construct` y se encarga de la grabación, así que el cierre en `render` (el `finish` del escritor de archivos, "abrir visor de archivos") nunca ocurre — ahora `tear_down` lo llama el ciclo de vida de record al finalizar (véase la sección anterior). No se produce ningún vídeo; para obtener salida use `fast_record_scene(...)` de [Métodos de grabación](../../00-Introducción/03-Métodos-de-grabación.md).

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| Atributo | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | una instancia de `camera_class` | atributo de lectura directa: el objeto cámara de la escena actual. Hacer pan/zoom/inclinar no es más que cambiar su estado (p. ej. `self.camera.frame`); véase [Camera](../Cámaras/01-Camera-la-cámara-base-de-Cairo.md) |
| `self.time` | `float` | se acumula con los fotogramas emitidos | **utilizable**: cada fotograma dibujado añade el `dt` de ese fotograma (coincide con la semántica de `add_frame` de manim; un fotograma no dibujado no añade nada). Para saber "cuántos segundos se han reproducido" léalo directamente, o acumule `run_time` usted mismo |

#### Ejemplo: leer `Scene.time` fotograma a fotograma

El cuadrado se mueve y el tiempo pasa mientras la etiqueta se refresca en cada fotograma — prueba directa de que `self.time` se acumula con los fotogramas emitidos.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=GREEN).shift(DOWN)   #un cuadrado que se mueve, lo que demuestra que el tiempo realmente pasa
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #etiqueta que muestra self.time

        def show_time(m):   #refresca "self.time" en la etiqueta en cada fotograma
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #updater a nivel de mobject: RTM lo impulsa en cada fotograma
        self.add(sq, label)   #añade el cuadrado y la etiqueta a la escena
        win.play(sq.animate.shift(RIGHT * 4), run_time=1.5, rate_func=linear)   #el cuadrado se mueve a la derecha a velocidad constante
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: adjunta a la etiqueta un updater a nivel de mobject que refresca `self.time` en el texto en cada fotograma; mientras tanto, el cuadrado se mueve a la derecha a velocidad constante durante 0.8 segundos, así que el tiempo avanza y la etiqueta sube junto con él.

`self.time` lee el reloj acumulativo del renderer: cada fotograma que dibuja la Timeline añade el `dt` de un fotograma a `renderer.time` (los fotogramas no dibujados no cuentan), la misma semántica que `add_frame` de manim.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> Nota: cuando necesite saber "en qué segundo estamos ahora", lea `self.time` directamente (se acumula una vez por fotograma dibujado y no avanza cuando un fotograma no se dibuja); para mostrarlo en pantalla, refresque un `Text` con un updater como en el ejemplo, o use un `ValueTracker` para convertir el tiempo en un valor visible.
>
> `self.camera` es totalmente utilizable: es un objeto cámara ordinario, y operaciones como cambiar `frame` o `set(width=...)` son reconocidas por RTM.

---

Véase también: [Mostrar contenido](02-Mostrar-contenido-add-remove-y-orden-z.md) · [Reproducir y esperar](03-Reproducir-y-esperar-la-familia-play-wait.md) · [Inicio rápido](../../00-Introducción/02-Inicio-rápido.md) · [Métodos de grabación](../../00-Introducción/03-Métodos-de-grabación.md)
