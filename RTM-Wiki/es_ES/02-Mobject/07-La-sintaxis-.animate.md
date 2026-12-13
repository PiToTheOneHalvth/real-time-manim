# La sintaxis .animate

Convertir "cualquier método que se llame sobre un objeto" en una animación de transición es el patrón más común en la vista previa en vivo.

## Parámetros

### .animate (propiedad)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | las palabras clave que van justo después de `.animate(...)` **no son parámetros de `Scene.play`**; se aplican con `setattr` sobre el objeto de animación una vez construido (`run_time=`, `rate_func=`, `lag_ratio=`…); **deben ir justo después de `.animate`, antes de la llamada al método** |

> **Devuelve**: un `_AnimationBuilder`, que `Scene.play` acaba convirtiendo en una animación. `mob.set_fill(RED)` cambia al instante; `mob.animate.set_fill(RED)` reproduce una animación de transición; varios métodos pueden encadenarse en **una sola** animación.

**Tres errores comunes**

1. Un mismo objeto solo puede aparecer una vez en un único `play`: escriba `m.animate.shift(RIGHT).rotate(PI)` en lugar de dividirlo en dos animaciones.
2. `.animate` es **interpolación lineal entre puntos**, no animación por trayectoria; para moverse a lo largo de una trayectoria o rotar continuamente por ángulo, use `MoveAlongPath` / `Rotate` / `Rotating`.
3. Para seguir los cambios continuos de un `ValueTracker`, use un updater en lugar de `.animate`.

#### Ejemplo: desplazar, encadenar, parámetros de play y `set`

Un cuadrado rojo hace un desplazamiento simple, encadena "escalar + rotar" en una animación de dos pasos y luego pasa parámetros de play mediante `animate(run_time=..., rate_func=there_and_back)`.

Un rectángulo naranja demuestra `set` con `animate`.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #cuadrado rojo
        self.add(s)   #añadir a la escena
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #el ".animate" más simple: un desplazamiento
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #encadenado: una animación en dos pasos
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #parámetros de play justo después de ".animate"
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #rectángulo naranja
        self.add(rect)   #añadir a la escena
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #set con animate: dimensionar a las dimensiones objetivo
        win.play(Wait(0.4))   #esperar 0.4 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el cuadrado rojo da tres pasos.

- `animate.shift`: el uso más simple, un desplazamiento.
- `animate.scale(1.5).rotate(PI / 6)`: encadena escalado y rotación **juntos**, de modo que una sola animación hace ambas cosas de forma suave (dividirlo en dos plays rota primero y escala después — un aspecto totalmente distinto).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: parámetros de play justo después de `.animate`, así el cuadrado baja y vuelve.

El rectángulo naranja de la derecha demuestra `rect.animate.set(width=5.0)`: una animación de transición que ajusta el tamaño a unas **dimensiones objetivo** (en lugar de hacerlo por un factor).

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> Nota:
>
> - Los parámetros entre paréntesis de `.animate(...)` **solo aceptan** atributos válidos para `setattr` sobre el objeto de animación (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…); si se colocan en la posición de argumentos del método, se convierten en argumentos del método — `animate.shift(2)` y `animate(run_time=2)` son dos cosas completamente distintas.
> - Los métodos encadenados se ejecutan en orden, y `run_time` es la duración total de **toda la cadena**.
> - `lag_ratio=0.3` no tiene efecto en un objeto **sin submobjects**; RTM ahora emite un `UserWarning` para decirlo explícitamente en lugar de quedarse en silencio.

### override_animate (decorador de nivel de módulo)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `method` | método sin vincular | — | el método que se está sobrescribiendo (definido en una subclase de `Mobject`) |

> **Devuelve**: un decorador. Especifica, para un método personalizado, "qué animación reproducir cuando se llama a través de `.animate`": el método decorado devuelve una `Animation`, y `.animate.method(...)` la reproduce en lugar de "ejecutar directamente y luego interpolar". **Limitación**: el método sobrescrito **no** puede aparecer encadenado con otros métodos en el mismo `.animate`.

#### Ejemplo: una llamada normal frente a una llamada con `.animate`

`PulseSquare` define un método normal `pulse` (que escala directamente, al instante) y lo empareja con una animación `Transform` mediante `@override_animate(pulse)`.

El bloque de la izquierda se llama directamente y crece al instante; el bloque de la derecha se llama a través de `.animate` y crece suavemente.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #una subclase personalizada: emparejar un método normal con una animación dedicada
    def pulse(self, scale_factor):   #llamada normal: escalar directamente (al instante)
        self.scale(scale_factor)

    @override_animate(pulse)   #indicar a "pulse" qué animación reproducir en una llamada ".animate"
    def _pulse_animation(self, scale_factor, anim_args=None):   #los parámetros coinciden con el método original, más anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #forma objetivo
        return Transform(self, target, **anim_args)   #devolver la animación: transformar suavemente


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #izquierda: llamada directamente
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #derecha: llamada a través de animate
        self.add(ds, ds2)   #añadir a la escena
        ds.pulse(1.4)   #una llamada directa → pasa por el método normal (crece al instante)
        win.play(Wait(0.5))   #ver el cambio instantáneo
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #una llamada ".animate" → sustituida por la animación devuelta (suave)
        win.play(Wait(0.4))   #esperar 0.4 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: `PulseSquare.pulse(1.4)` normalmente es solo "un `scale` directo" — el bloque de la izquierda se llama directamente y crece en un solo fotograma.

En la misma clase, el método decorado con `@override_animate(pulse)` define "qué reproducir en una llamada `.animate`": `ds2.animate.pulse(1.4)` del bloque de la derecha lo activa, este devuelve un `Transform` (una instantánea tras el escalado) y el bloque de la derecha crece **suavemente**. Un método, dos estilos de llamada, dos comportamientos — esa es la idea de override.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> Nota:
>
> - El método decorador (el `_xxx_animation` que empieza por guion bajo) tiene una firma con los parámetros del método original más `anim_args` (los parámetros de play dentro de `.animate(...)`); su valor de retorno debe ser una `Animation`.
> - El método sobrescrito **no** puede mezclarse con otros métodos en la misma cadena de `.animate` (da error o se salta el override).
> - Una llamada directa siempre pasa por la implementación original; conserve ambos comportamientos distinguiéndolos con este decorador.

### add_animation_override / animation_override_for (métodos de clase)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | la clase de animación que se sustituye, como `FadeIn` |
| `override_func` | callable | — | una función que devuelve la nueva animación y recibe los parámetros del constructor |

> **Devuelve**: `None` el primero; la función registrada o `None` el segundo. Registra y consulta por código "la implementación de reemplazo de una clase de animación para esta subclase" — la capa que hay bajo `@override_animate`. **Solo se aplica a la clase actual** (no a las subclases); registrar dos veces la misma clase de animación lanza `MultiAnimationOverrideException`.

#### Ejemplo: registrar FadeIn → FadeOut

Registre "`FadeIn` pasa a ser `FadeOut`" para `FlashSquare`: imprima la consulta al registro y reproduzca `FadeIn(sq)`, que en realidad ejecuta un fundido de salida — el cuadrado visible desaparece en el sitio.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #solo una clase portadora para el registro
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #registrar: FadeIn se convierte en FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #consulta: obtener la función registrada
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #nunca registrada: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #cuadrado turquesa
        self.add(sq)   #añadir a la escena
        win.play(FadeIn(sq), run_time=0.6)   #el código dice FadeIn; el registro sustituye por FadeOut (el objeto visible se desvanece en el sitio)
        win.play(Wait(0.4))   #esperar 0.4 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: tres pasos en total.

- Primero registre una regla en la clase `FlashSquare` — "cuando esta clase se encuentre con `FadeIn`, sustituirlo por una función que devuelve `FadeOut`".
- `animation_override_for(FadeIn)` busca la función recién registrada, mientras que `animation_override_for(Transform)` no encuentra nada y devuelve `None`.
- Después se reproduce con `win.play(FadeIn(sq))` un cuadrado turquesa **ya presente en pantalla** — el registro surte efecto, `FadeOut` se ejecuta realmente y el cuadrado se desvanece y desaparece en el sitio.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> Nota: el registro es **de nivel de clase** y **no se hereda a las subclases**; registrar dos veces la misma clase de animación lanza `MultiAnimationOverrideException` (elimine la anterior antes de cambiarla).
>
> Esta API es de más bajo nivel que `@override_animate` — sustituye **por clase de animación**, mientras que `@override_animate` sustituye **por método**; prefiera esta última para las animaciones personalizadas del día a día.

---

Véase también: [Copiar, derivar y estado](06-Copiar-derivar-y-estado.md) | [Animaciones con updaters](09-Clases-de-animación-de-updater-reproducidas-directamente-por-Scene.play.md)
