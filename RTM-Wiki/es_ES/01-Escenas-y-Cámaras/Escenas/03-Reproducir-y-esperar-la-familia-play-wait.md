# Reproducir y esperar: la familia play / wait

El núcleo del accionamiento de animaciones. En RTM siempre se escribe la reproducción como `win.play(...)`, y las esperas es mejor escribirlas como `win.play(Wait(...))`. Las formas de manim `self.wait` / `self.pause` / `self.wait_until` también funcionan, pero primero debe vincular `self.play` con `win.play`.

## Parámetros

### `Scene.play` (forma RTM: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | las animaciones que se van a reproducir; se permiten varias (**se reproducen en paralelo**, la duración total es el mayor `run_time`); los constructores `.animate...` se resuelven automáticamente |
| `subcaption` | `str \| None` | `None` | texto de subtítulo: el subtítulo de esta reproducción se graba desde «reloj de inicio de la reproducción + `subcaption_offset`»; cuando termina la grabación, se escribe automáticamente un `.srt` con el mismo nombre junto al mp4 de salida (véase [Subtítulos y sonido](04-Secciones-subcaptiones-y-sonido.md)) |
| `subcaption_duration` | `float \| None` | `None` | cuánto tiempo se muestra el subtítulo (segundos); si se omite = duración real de esta reproducción |
| `subcaption_offset` | `float` | `0` | desplazamiento de inicio (segundos): reloj del subtítulo = hora de inicio de la reproducción + este desplazamiento |
| `**kwargs` | `Any` | — | solo se reconocen dos: `run_time=seconds` (sobrescribe la duración de cada animación en esta reproducción), `rate_func=function` (sobrescribe la curva de velocidad); otras palabras clave imprimen una advertencia en lugar de ignorarse silenciosamente |

> **Devuelve**: nada. En RTM el método de la ventana es `win.play(...)`; si su método de escena llama internamente a `self.play` (p. ej. `move_camera`, la reproducción interna de `Write`), primero escriba `self.play = win.play` para vincularlo.

#### Ejemplo: paralelismo de `win.play` / run_time / rate_func / `.animate`

Poner dos animaciones en un solo `play` es paralelo; `rate_func=linear` es velocidad constante, y si se omite, el valor predeterminado es suave (lenta en ambos extremos y rápida en el medio).

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #duración de la animación: cámbielo a 1.2 para ver una versión a media velocidad

    def construct(self):
        win = MLWindow(1920, 1080)   #cree una ventana RTM
        win.scene = self   #vincule la escena manim llamada "self" con la ventana RTM llamada "win"
        a = Circle(color=RED).shift(LEFT * 2.5)   #el círculo de la izquierda
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #el cuadrado de la derecha
        self.add(a, b)   #ponga ambos objetos en pantalla
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #varias animaciones en un play = se reproducen en paralelo
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #constructor ".animate" + velocidad linear
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #velocidad suave predeterminada: lenta en ambos extremos, rápida en el medio
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #animación de escritura Write
        win.play(Wait(0.4))   #espere 0.4 s
        win.close()   #cierre la ventana RTM
```

Qué hace este código: primero hace `FadeIn` del círculo y del cuadrado al mismo tiempo (dos animaciones en un solo `play` = en paralelo, la duración total es `RUN_TIME`); luego usa `.animate` para mover el círculo a la derecha a velocidad constante y de vuelta con la velocidad suave predeterminada —mismo desplazamiento, distintas curvas de velocidad—; finalmente `Write` escribe una línea de texto y espera 0.4 segundos para terminar.

Aumente `RUN_TIME` y los cuatro segmentos de animación se ralentizan juntos.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> Nota: `run_time` / `rate_func` son parámetros comunes de esta reproducción y sobrescriben la configuración propia de **cada** animación; para dar a dos animaciones duraciones distintas, divídalas en dos llamadas a `win.play`. Para ver las curvas de `rate_func` disponibles, consulte [Funciones de velocidad](../../08-Utilidades/02-Rate-functions.md).

### Espera: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# Wait de RTM (importado de real_time_manim.vulkan_bind), mismos parámetros que el Wait de manim
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# las formas de espera de manim (todas se convierten internamente en una reproducción, así que primero vincule self.play = win.play)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | duración de la espera (segundos); debe ser > 0; escribir 0 o un valor negativo lanza `ValueError` directamente como en manim (véase `validate_run_time`). Se prefiere `win.play(Wait(0.5))` (el `Wait` de RTM); `self.wait(0.5)` es equivalente |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | se evalúa en cada fotograma: la función de condición se llama una vez después de dibujar cada fotograma, y si es verdadera la espera termina antes (mismo momento de comprobación que manim). Nota: solo tiene efecto durante la reproducción hacia adelante (`play` / `wait`); la extracción de fotogramas de acceso aleatorio (`FrameServer`) sigue renderizando la duración completa. Cuando la función de condición lanza una excepción, la espera termina de forma controlada en lugar de hacer fallar toda la reproducción. Es mutuamente excluyente con `frozen_frame=True`; pasar ambos lanza `ValueError` (el mismo error que manim) |
| `frozen_frame` | `bool \| None` | `None` | controla si la imagen está «congelada» o «por pasos» durante la espera: `True` = no se accionan updaters durante toda la espera y la imagen queda congelada (`self.pause` es exactamente esto); `False` = los updaters de la escena se siguen accionando fotograma a fotograma; `None` (predeterminado) decide automáticamente —congelada cuando no hay updater, función de actualización a nivel de escena ni `stop_condition`; en caso contrario, por pasos. Las mismas reglas que manim |
| `max_time` | `float` | `60` | solo para `wait_until`: límite superior de la duración de la espera; si `stop_condition` se vuelve verdadera antes, se detiene sin llegar a este límite |

#### Ejemplo: cuatro formas de esperar

`win.play(Wait(...))`, `self.wait` y `self.pause` se comportan de forma idéntica (imagen congelada, duración real). La condición de `self.wait_until` se evalúa en cada fotograma y termina antes en cuanto es verdadera; `lambda: True` es verdadera después del primer fotograma, por lo que la espera solo renderiza un fotograma adicional.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #forma de espera: cuatro variantes, véanse las subclases de abajo

    def construct(self):
        win = MLWindow(1920, 1080)   #cree una ventana RTM
        win.scene = self   #vincule la escena manim llamada "self" con la ventana RTM llamada "win"
        self.play = win.play   #self.wait / self.pause / self.wait_until llaman internamente a self.play, así que vincúlelo primero
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #muestre la forma actual en la parte superior de la pantalla
        sq = Square(color=BLUE).shift(DOWN)   #un cuadrado estático, para dejar claro que la imagen realmente no se mueve durante la espera
        self.add(tag, sq)   #añada la etiqueta y el cuadrado a la escena
        win.play(FadeIn(sq), run_time=0.3)   #haga FadeIn durante 0.8 s primero
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #forma RTM: win.play(Wait(segundos))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #forma manim: se reenvía mediante self.play, espera 1.0 s
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #una pausa que congela la imagen, espera 0.8 s
        else:
            self.wait_until(lambda: True, max_time=0.3)   #espera condicional; la condición es verdadera después del primer fotograma, así que la espera termina inmediatamente
        win.close()   #cierre la ventana RTM






```

Qué hace este código: la parte superior de la pantalla muestra qué forma de espera se está usando; el cuadrado hace FadeIn durante 0.3 segundos y luego se elige una de las cuatro esperas mediante `FLAVOR`, durante la cual la imagen queda completamente congelada.

Los cuatro segmentos de vídeo son, en orden:

- `win.play(Wait(0.5))` (48 fotogramas = 18 fotogramas de FadeIn + 30 fotogramas de espera)
- `self.wait(0.5)` (48 fotogramas)
- `self.pause(0.3)` (36 fotogramas)
- `self.wait_until(lambda: True, max_time=0.3)` (19 fotogramas = 18 fotogramas de FadeIn + 1 fotograma de espera)

La condición del último segmento se evalúa en cada fotograma y es verdadera después del primer fotograma, así que la espera termina cuando aún queda gran parte de `max_time`; ese es exactamente el uso de «esperar hasta que se cumpla alguna condición».

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> Nota: tres advertencias.
>
> - ① `self.wait` / `self.pause` / `self.wait_until` llaman internamente a `self.play`; si olvida `self.play = win.play`, toman la ruta de renderizado propia de manim y la imagen no aparecerá en la ventana RTM.
> - ② En la familia de espera, solo `win.play(Wait(...))` usa el `Wait` de RTM; `self.wait` y similares usan el `Wait` de manim, que lleva un `Mobject` vacío e inserta un objeto vacío en `scene.mobjects` en cada espera (sin efecto en la imagen, pero `len(self.mobjects)` cuenta más).
> - ③ `stop_condition` solo se evalúa fotograma a fotograma durante la reproducción hacia adelante: la extracción de fotogramas de acceso aleatorio (`FrameServer` / `render_at`) sigue renderizando la duración completa, así que no lo use como sincronización de eventos segura para acceso aleatorio.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | una función de actualización a nivel de escena que se llama en cada fotograma con el intervalo de fotograma `dt`; se ejecuta después de que se hayan ejecutado todos los updaters a nivel de mobject (mismo orden que manim). `remove_updater` la quita de la lista y deja de ejecutarse inmediatamente después |

Los updaters a nivel de mobject (`mobject.add_updater`) también se accionan en cada fotograma; véase [Updaters](../../02-Mobject/08-Updaters-métodos-en-Mobject.md); las dos formas se pueden mezclar.

#### Ejemplo: updater a nivel de escena frente a updater a nivel de mobject

En la misma espera `wait`, el cuadrado azul (updater a nivel de mobject) y el cuadrado rojo (updater a nivel de escena) se mueven hacia arriba junto con sus etiquetas; tras eliminar los updaters, tanto los cuadrados como las etiquetas se detienen en la segunda espera `wait`.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cree una ventana RTM
        win.scene = self   #vincule la escena manim llamada "self" con la ventana RTM llamada "win"
        self.play = win.play   #un método de la escena llama internamente a self.play, así que vincúlelo primero
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #un cuadrado accionado por un updater a nivel de mobject
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #un cuadrado accionado por un updater a nivel de escena
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #nivel de escena: RTM lo acciona en cada fotograma
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #registre la función en la escena
        win.play(Wait(0.5))   #espere 0.5 s: el cuadrado azul y su etiqueta se mueven hacia arriba, el rojo y su etiqueta también
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #cierre la ventana RTM
```

Qué hace este código: coloca un cuadrado a cada lado; el de la izquierda tiene un updater a nivel de mobject (`shift(UP * 1.8 * dt)`, 1.8 unidades por segundo) y el de la derecha registra la misma lógica en la escena con `self.add_updater`.

Durante la primera espera de 0.5 segundos, los dos cuadrados y sus etiquetas se mueven hacia arriba 0.9 unidades sincronizados —la velocidad está multiplicada por `dt`, por lo que no depende de los fotogramas por segundo—; ambos tipos de updater son accionados por RTM en cada fotograma, y el de nivel de escena se ejecuta después del de nivel de mobject (igual que en manim). Tras eliminar el updater de escena, el del cuadrado y el de la etiqueta izquierda, los dos cuadrados y las dos etiquetas permanecen quietos durante la segunda espera: la etiqueta izquierda ya no se sigue desplazando cuando su cuadrado se detiene.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> Nota: la firma de la función de un updater a nivel de mobject es cosa suya: `func()`, `func(m)` y `func(m, dt)` funcionan (se despachan según el número de parámetros); los hijos anidados en un `VGroup` también se accionan uno por uno.
>
> Un updater a nivel de escena siempre recibe un parámetro `dt`, y cambiar otros objetos dentro del updater también funciona bien.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `run_time` | `float` | — | la duración que se va a validar (segundos); debe ser positiva; de lo contrario, se lanza un `ValueError` |
| `method` | `Callable` | — | el método que se muestra en el mensaje de error (p. ej. `self.play`) |
| `parameter_name` | `str` | `"run_time"` | el nombre del parámetro que se muestra en el mensaje de error |

Devuelve el `float` validado (si es más corto que un fotograma, se advierte y se ajusta a un fotograma).

`win.play` **sí** lo llama por usted ahora: escribir `run_time` como 0 o un valor negativo lanza `ValueError` directamente (el error amigable de manim); si es más corto que un fotograma, se advierte y se ajusta a un fotograma; `wait` / `wait_until` también pasan por `play` y quedan protegidos de la misma manera. También puede llamarlo manualmente al escribir su propia clase de animación que necesite validar la duración; sin vídeo.

---

Véase también: [Conceptos básicos de Scene](01-Conceptos-básicos-de-Scene.md) · [Subtítulos y sonido](04-Secciones-subcaptiones-y-sonido.md) · [Parámetros de play y wait](../../03-Animaciones/Comunes/02-Parámetros-de-Scene.play-wait-pause-wait_until.md) · [Updaters](../../02-Mobject/08-Updaters-métodos-en-Mobject.md) · [Métodos de grabación](../../00-Introducción/03-Métodos-de-grabación.md)
