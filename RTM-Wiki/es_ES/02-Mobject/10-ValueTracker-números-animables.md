# ValueTracker: números animables

`ValueTracker` es un "contenedor de números" **invisible** que codifica un valor en las coordenadas de sus vértices, de modo que puede animarse con `.animate` y leerse mediante un updater.

Es el eje que conecta parámetros cambiantes con las animaciones.

## Parámetros

### Constructor de ValueTracker

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` | `float` | `0` | valor inicial |
| `**kwargs` | `Any` | — | se pasan a `Mobject.__init__` |

> **Devuelve**: una nueva instancia de `ValueTracker`.
>
> **Notas de uso**: para controlarlo con un updater **debe hacer `self.add(tracker)`** (de lo contrario la escena no lo avanzará); para cambiar el valor mediante la reproducción use `win.play(tracker.animate.set_value(...))`; también puede cambiarlo al instante con `tracker += 1.5` (sin animación). Por sí mismo no muestra nada: para dibujar el número use `DecimalNumber` + un updater o `always_redraw`.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` | `float` | — | valor objetivo (solo `set_value`) |
| `d_value` | `float` | — | incremento, puede ser negativo (solo `increment_value`) |

> **Devuelve**: `get_value` devuelve un `float`; los otros dos devuelven el propio objeto y pueden encadenarse. Lee, establece o suma al valor actual.

#### Ejemplo: establecer valores, aritmética y la trampa de `+=`

Una lectura en la parte superior muestra el valor del tracker en tiempo real: anima 0→5, anima -2, `+= 2` para cambiar al instante; después se imprimen varios resultados aritméticos (todos ellos **objetos nuevos**).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # initial value 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # tracker must be added to the scene to be driven
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # animated value change: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # animated increment: -2
        tracker += 2.0   # change the value in place instantly (the += in-place version)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → a new object, the original is unchanged
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #each arithmetic operator → a new ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool is equivalent to bool(get_value())
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: la etiqueta de lectura llama a `get_value()` en cada fotograma para mostrar el valor actual, de modo que las dos animaciones (0→5 y luego -2) se ven como un número que se desplaza; después `tracker += 2.0` cambia el valor **en el sitio** al instante — el número salta de 3.0 a 5.0 en un solo fotograma. Las impresiones en consola verifican la aritmética: `tracker * 3`, `tracker - 1`, `/ // % **` devuelven todos un **nuevo** `ValueTracker` (el original sigue valiendo 5.0), y `bool(tracker)` equivale a `bool(get_value())`.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> Nota: `tracker += 1.5` y `tracker = tracker + 1.5` significan cosas completamente distintas: el primero modifica el objeto original **en el sitio** (el updater asociado sigue haciendo referencia a él), el segundo sustituye por un objeto nuevo — las referencias antiguas siguen leyendo el valor antiguo, que es el accidente más habitual de "el número no se mueve".
>
> El modismo más habitual es `tracker += dt` dentro de un updater basado en el tiempo.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | estado inicial / final (normalmente `ValueTracker` temporales) |
| `alpha` | `float` | — | 0 = inicio, 1 = final |
| `path_func` | callable | `straight_path()` | trayectoria de interpolación |

> **Devuelve**: el propio objeto. Sobrescribe `Mobject.interpolate` e interpola únicamente el **array de puntos** (`ValueTracker` no tiene noción de color).

#### Ejemplo: tomar el estado interpolado al instante

Tras animar hasta 4, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` establece al instante el valor en 1.0 (el punto medio entre 0 y 2) — la lectura salta en un solo fotograma.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # number tracker
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # add to the scene
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # animate to 4.0 first
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # take the interpolation of 0 and 2 at 0.5 directly (instant)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: la lectura primero se desplaza de 0 a 4.0 junto con la animación.

Después, `interpolate` usa dos `ValueTracker` temporales (0 y 2) para calcular el punto medio con `alpha=0.5` y establece **al instante** el valor de este objeto en 1.0 — el número salta de 4.0 a 1.0 en un solo fotograma.

Esto es exactamente lo que hace `Transform` internamente al transformar dos `ValueTracker`; llamarlo manualmente encaja en el caso de "simplemente establecer un valor intermedio directamente".

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> Nota: `interpolate` es una función instantánea; para una transición continua entregue el `animate` a `Transform`.
>
> Los dos objetos temporales `ValueTracker(0)` / `ValueTracker(2)` se descartan tras su creación; solo se usan sus arrays de puntos.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | valor complejo inicial |

> **Devuelve**: un nuevo `ComplexValueTracker`. Rastrea un parámetro **complejo**, almacenando el valor internamente como `[real, imaginary, 0]`, de modo que `dot.move_to(ct.points)` puede usarlo como posición geométrica. Sobrescribe `get_value -> complex` y `set_value(value) -> Self`.
>
> Los operadores aritméticos heredados **se verifican inutilizables** en 0.21 (`tracker * 1j` / `tracker + 1` producen ambos `TypeError: float argument must be a string or a real number, not 'complex'`), comportamiento consistente con upstream en ambos motores.

#### Ejemplo: un número complejo como coordenada

Partiendo de `ComplexValueTracker(-2 + 1j)`, un punto azul sigue `ct.points` directamente con un updater; `animate.set_value(3 + 2j)` mueve el punto suavemente de (-2, 1) a (3, 2).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        ct = ComplexValueTracker(-2 + 1j)   # complex tracker: the value is stored internally as [real, imaginary, 0]
        cdot = Dot(color=BLUE, radius=0.12)   # blue dot
        cdot.add_updater(lambda x: x.move_to(ct.points))   # the dot follows the internal coordinate directly
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # stop following
        print("ct.get_value() =", ct.get_value())   #3+2j
        #cannot be demonstrated: arithmetic like ct * 1j / ct + 1
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Qué hace este código: `ComplexValueTracker(-2 + 1j)` almacena su valor en las coordenadas de puntos como `[real, imaginary, 0]`, y el updater del punto azul llama directamente a `move_to(ct.points)` — el número complejo es literalmente la coordenada de pantalla.

`ct.animate.set_value(3 + 2j)` arrastra la parte real de -2 a 3 y la parte imaginaria de 1 a 2 durante 1.7 segundos, y el punto azul se desplaza suavemente hacia arriba y hacia la derecha siguiendo una línea recta; una vez que se completa el cambio de valor, se detiene el seguimiento y se imprime `ct.get_value()` (`3+2j`).

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> No demostrable: la aritmética de `ComplexValueTracker` `ct * 1j` / `ct + 1` / `ct * 2` — **comportamiento de upstream**: `TypeError: float argument must be a string or a real number, not 'complex'` (un escalar complejo almacenado en coordenadas de puntos reales se lee de vuelta como un float).
>
> `set_value` / `get_value` / `.animate` funcionan correctamente y todos los demás parámetros de esta página se han renderizado; si necesita aritmética compleja, tome `get_value`, haga los cálculos usted mismo y vuelva a establecerlo con `set_value`.

---

Véase también: [Updaters](08-Updaters-métodos-en-Mobject.md) | [Updater Utilities](08b-Utilidades-de-updater-nivel-de-módulo.md)
