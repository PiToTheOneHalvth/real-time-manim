# Updaters: métodos en Mobject

Adjunte a un objeto una función que «se ejecuta en cada fotograma»: seguimiento, movimiento acumulativo y lecturas en vivo.

## Parámetros

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `update_function` | invocable | — | `f(mob)` es la forma no basada en tiempo, una vez por fotograma; `f(mob, dt)` es la forma basada en tiempo, donde `dt` son los segundos transcurridos desde el fotograma anterior |
| `index` | `int` o `None` | `None` | posición de inserción; `None` añade al final (esto decide el orden de ejecución) |
| `call_updater` | `bool` | `False` | con `True` se ejecuta una vez inmediatamente después de adjuntarse (`dt=0`) |

> **Devuelve**: self. **Un objeto con un updater debe añadirse a la escena con `self.add(...)` para que sea accionado** (`ValueTracker` no es diferente, véase [ValueTracker](10-ValueTracker-números-animables.md)). Los updaters siguen ejecutándose durante las animaciones.

#### Ejemplo: basado en tiempo vs. no basado en tiempo

Un cuadrado giratorio lleva un actualizador basado en el tiempo (`f(mob, dt)`); una etiqueta lleva dos actualizadores no basados en el tiempo: uno escribe la longitud fija del lado `1.00` en cada fotograma (no lee el ancho del cuadro delimitador, que cambia con la rotación, por lo que el número se mantiene estable en lugar de fluctuar), y el otro utiliza `index=0, call_updater=True` para ajustarse inmediatamente a la parte inferior del cuadrado y seguirla en todo momento.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #cuadrado azul
        self.add(sq)   #añadir a la escena (un objeto con un updater debe estar en la escena para que sea accionado)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #f(mob, dt) basada en tiempo: gira 90° por segundo
        sq.add_updater(spin)   #adjuntar el updater
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #etiqueta de lectura
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #no basada en tiempo: la etiqueta sigue al cuadrado
        lbl.add_updater(val)   #se añade al final de la lista por defecto
        lbl.add_updater(pos, index=0, call_updater=True)   #insertar al principio y ejecutar una vez inmediatamente al adjuntar
        self.add(lbl)   #añadir la etiqueta a la escena
        win.play(Wait(1.7))   #mantener 1.7 segundo: el cuadrado sigue girando y el número sigue actualizándose
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #los updaters siguen actuando durante la animación
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el cuadrado azul lleva un updater **basado en tiempo** —`f(mob, dt)` girando `dt × 90°` en cada fotograma (exactamente 90° en un segundo)— y gira a un ritmo visiblemente constante durante el `Wait` de 1.7 segundo.

Mientras el cuadrado gira, el ancho de su recuadro delimitador seguiría cambiando, pero el actualizador de la etiqueta numérica amarilla escribe el `sq.side_length` (`1.00`) fijo en cada fotograma, de modo que el número se mantiene fijo y ya no salta de un lado a otro; el otro actualizador, que no depende del tiempo, mantiene la etiqueta adosada debajo del cuadrado. `index=0` inserta el actualizador de posición al principio de la lista de ejecución, y `call_updater=True` lo coloca en su sitio en el momento en que se asocia.

Durante la animación final de `animate.shift`, la rotación continúa, la etiqueta se desplaza con el cuadrado y el número permanece estable como `1.00`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> Nota: **no almacene en caché valores en los parámetros** de un updater no basado en tiempo; escribir `d.next_to(sq, UP, buff=0.3)` para que la posición de `sq` se lea de nuevo cada vez es lo que permite que se mantenga al día; lo mismo vale para el azúcar sintáctico `always.next_to`.
>
> Olvidar `self.add` en el objeto es la razón más común de que «el updater no haga nada».

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `update_function` | invocable | — | lo que se pasa debe ser **el mismo objeto de función** (guárdelo en una variable) |
| `recursive` | `bool` | `True` | solo `clear_updaters`: si también se limpian los submobjects |

> **Devuelve**: self. `remove_updater` elimina **uno** por referencia; `clear_updaters` los vacía todos (si la misma función se adjuntó varias veces, se eliminan todas).

#### Ejemplo: adjuntar, eliminar, volver a adjuntar y limpiar

Se adjunta un `spin` con nombre y gira; `remove_updater(spin)` lo quita usando el mismo objeto de función; se sustituye por una función anónima para hacerlo caer y, por último, `clear_updaters()` lo borra todo de una vez; cada paso se verifica imprimiendo el recuento.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #cuadrado verde
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #mantenerla con nombre: la eliminación necesita el mismo objeto de función
        sq.add_updater(spin)   #adjuntar
        self.add(sq)   #añadir a la escena
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #empieza a girar
        sq.remove_updater(spin)   #eliminar usando el mismo objeto de función
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #adjuntar otra función anónima: caer 1 por segundo
        win.play(Wait(1.0))   #cae
        sq.clear_updaters()   #limpiar todos los updaters (recursivo)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el cuadrado verde primero adjunta el `spin` con nombre y gira durante 1.2 s (consola `updaters after attach = 1`); `remove_updater(spin)` pasa **el mismo objeto de función** para quitarlo y el cuadrado se detiene de inmediato (`0`); luego se adjunta una función anónima para hacerlo caer de forma constante durante 1.0 s; por último, `clear_updaters()` lo vacía todo y la caída también se detiene (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> Nota: `remove_updater` necesita la misma función por **igualdad de referencia**; no se puede volver a apuntar a un `lambda m, dt: ...` anónimo, así que guárdelo en una variable si quiere eliminarlo.
>
> `clear_updaters(recursive=True)` limpia los submobjects de forma recursiva; pase `recursive=False` para limpiar solo los propios.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | si actuar de forma recursiva sobre los submobjects |
| `dt` | `float` | `0` | solo `update`: los segundos que se pasan a los updaters basados en tiempo |

> **Devuelve**: self. `suspend_updating` pausa la ejecución pero **la función permanece en la lista**; `resume_updating` la ejecuta una vez de inmediato con `dt=0` al reanudar; `update(dt)` la dispara una vez a mano; normalmente la llama el bucle de renderizado, y solo la necesita fuera de una `Scene` (scripts interactivos, pruebas unitarias); mientras está suspendida, `update` la omite por completo.

#### Ejemplo: girar → detener → girar de nuevo → disparar a mano

Un cuadrado giratorio gira durante 1.0 s y luego se detiene (parado durante 1.0 s), vuelve a girar tras reanudarse durante 0.8 s y, por último, se activa una vez manualmente con `update(dt=0)`.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #cuadrado rojo
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #girar 120° por segundo
        self.add(sq)   #añadir a la escena
        win.play(Wait(1.0))   #empieza a girar
        sq.suspend_updating(recursive=True)   #pausar: la función sigue en la lista, simplemente no se ejecuta
        win.play(Wait(1.0))   #deja de girar
        sq.resume_updating(recursive=True)   #reanudar: ejecutar una vez de inmediato con dt=0
        win.play(Wait(0.8))   #vuelve a girar
        sq.update(dt=0, recursive=True)   #disparar una vez a mano (solo necesario fuera del bucle de renderizado)
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: después de que el cuadrado rojo adjunte su updater de rotación, pasa por cuatro etapas.

- Durante el primer `Wait` gira a un ritmo constante.
- Durante el segundo `Wait`, tras `suspend_updating(recursive=True)`, se detiene por completo (el updater sigue adjunto a la lista, simplemente no se ejecuta).
- `resume_updating` lo reanuda y vuelve a girar en la tercera etapa.
- Por último, `sq.update(dt=0, recursive=True)` se dispara una vez a mano (`dt=0`, así que no hay efecto visible; esta API es para usarse fuera del bucle de renderizado, y lo que muestra el vídeo es que no rompe el ritmo normal).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> Nota:
>
> - El uso típico es `suspend_updating` **durante una animación** para que el updater no interfiera con la interpolación, y luego `resume_updating` cuando termina.
> - Al reanudar, ejecuta una vez los updaters no basados en tiempo con `dt=0`, de modo que las etiquetas que siguen vuelven a su sitio de inmediato.
> - `update` rara vez es necesario: RTM acciona cada fotograma automáticamente.

### always (propiedad)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | parámetros pasados directamente al método de destino |

> **Devuelve**: un `_UpdaterBuilder` (efectivo en cuanto se adjunta). `t.always.next_to(sq, UP)` es equivalente a `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)`; cada método de la cadena es su **propio** updater **independiente**. No escriba métodos de solo lectura como `mob.always.get_value(...)`; los parámetros se evalúan una vez al adjuntar, así que use `add_updater` para valores que necesiten recalcularse en cada fotograma.

#### Ejemplo: una etiqueta que sigue

Una sola línea, `tag.always.next_to(sq, UP, buff=0.3)`, configura el seguimiento: mientras el cuadrado se mueve, la etiqueta permanece pegada encima de él todo el tiempo.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #cuadrado azul
        self.add(sq)   #añadir a la escena
        tag = Text("tag", font_size=28, color=YELLOW)   #la etiqueta que sigue
        tag.always.next_to(sq, UP, buff=0.3)   #azúcar sintáctico: equivalente a add_updater(..., call_updater=True)
        self.add(tag)   #añadir a la escena
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #la etiqueta sigue todo el tiempo
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: una sola línea, `tag.always.next_to(sq, UP, buff=0.3)`, adjunta «la etiqueta siempre a 0.3 directamente encima del cuadrado» como updater (se ejecuta una vez al adjuntar, así que está en el lugar correcto desde el principio); durante los 1.5 s en que el cuadrado se mueve a la derecha, el `tag` amarillo permanece pegado a él todo el recorrido. Esto es azúcar sintáctico para `add_updater(lambda m: m.next_to(...), call_updater=True)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> Nota: los parámetros de `.always.method(...)` se **evalúan una vez al adjuntar**; escribir `t.always.next_to(sq, UP)` está bien (`sq` es una referencia, así que su posición se lee de nuevo en cada ejecución), pero no espere que recalcule las expresiones de los parámetros en cada fotograma; para parámetros dinámicos por fotograma, use `add_updater(lambda m: m.next_to(target(), UP))` sin rodeos.
>
> Es algo distinto de la función `always` a nivel de módulo (véase [Utilidades de updater](08b-Utilidades-de-updater-nivel-de-módulo.md)).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | solo `match_updaters`: copia su lista de updaters (solo la propia de ese objeto) |

> **Devuelve**: las tres primeras devuelven listas / un `bool` (un salvavidas para depuración); `match_updaters` devuelve self.

#### Ejemplo: consultar y copiar

Después de que el cuadrado adjunte una rotación, se imprimen tres resultados de consulta; después de que `match_updaters(square)` del punto rojo los copie, este también gira.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #cuadrado verde
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #mantenerla con nombre
        sq.add_updater(spin)   #adjuntar
        self.add(sq)   #añadir a la escena
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #punto rojo
        d2.match_updaters(sq)   #copiar la lista de updaters de sq (solo la propia de sq)
        self.add(d2)   #añadir a la escena
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #ambos están girando
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: después de que el cuadrado verde adjunte el `spin` basado en tiempo, las tres consultas dan el resultado esperado: `get_updaters` tiene longitud 1, `get_time_based_updaters` tiene longitud 1 y `has_time_based_updater` es `True`.

Una sola llamada `match_updaters(sq)` en el punto rojo de la derecha copia la lista de updaters del cuadrado (`d2 updaters = 1`), así que también gira de forma constante: los dos objetos comparten el mismo objeto de función y ambos giran correctamente.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> Nota: `match_updaters` copia solo la lista **propia** del otro (no recorre los submobjects de forma recursiva); lo que se copia es una referencia a la función: cuando la misma función se ejecuta en dos objetos, cada uno recibe su propio `mob`, sin interferencias.
>
> Para depurar «¿está realmente adjunto el updater?», con las impresiones de estos tres hermanos basta.

---

Véase también: [Utilidades de updater](08b-Utilidades-de-updater-nivel-de-módulo.md) | [ValueTracker](10-ValueTracker-números-animables.md)
