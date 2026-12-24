# Campos vectoriales: ArrowVectorField y VectorField

Los tres heredan de `VectorField`: pásale una `func(punto) -> vector` y se encarga del coloreado, genera los elementos visibles y empuja los mobjects a lo largo del campo.

La constante del módulo `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` es la paleta predeterminada de "gradiente por magnitud"; no se exporta en el nivel superior, así que impórtala con `from manim.mobject.vector_field import ...`.

RTM no tiene un renderizador dedicado de campos vectoriales; se canaliza a través del fallback genérico de vectores. En las pruebas, la cuadrícula de flechas, un paso RK4, el flujo continuo por updater y la deriva grupal de submobjects funcionan (véanse los ejemplos siguientes).

## ArrowVectorField — representación de un campo vectorial con una cuadrícula de flechas

### class ArrowVectorField (renderizado por fallback genérico de vectores de RTM)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

Muestrea `func` en una cuadrícula regular y dibuja un campo completo de flechas `Vector`; por defecto el **color de las flechas forma un gradiente según `colors` por magnitud** (si se da `color`, todo el campo es de un solo color), y las longitudes se comprimen con `length_func` para que no crezcan demasiado. **Devuelve** un `ArrowVectorField` (un `VGroup`, directamente añadible con `self.add`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | obligatorio | función del campo: posición → vector |
| `color` | `ParsableManimColor \| None` | `None` | si se establece, todo el campo es de un solo color y el coloreado basado en la posición se desactiva |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | correspondencia vector → escalar; por defecto usa `np.linalg.norm` (magnitud) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | rango de escalares asignados al primer/último color del gradiente |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | lista de colores del gradiente |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[mín, máx, paso]`; por defecto abarca el fotograma y el paso predeterminado es 0.5 |
| `three_dimensions` | `bool` | `False` | muestreo 3D; se vuelve `True` automáticamente si se proporciona `z_range` |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | magnitud real → longitud mostrada (compresión de saturación predeterminada) |
| `opacity` | `float` | `1.0` | opacidad de las flechas |
| `vector_config` | `dict \| None` | `None` | se pasa al constructor de `Vector` (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | se reenvían a `VectorField` |

Otro método público ⚪: `get_vector(point)` — construye una única flecha a partir de la función del campo y el coloreado (normalmente se llama automáticamente).

#### Ejemplo: parámetros del constructor de ArrowVectorField

El mismo campo se renderiza dos veces. El primer segmento usa el coloreado y la función de longitud predeterminados, con gradiente azul→verde→amarillo→rojo por magnitud; el segundo usa `color=RED` para un único color, `length_func=lambda x: x/3` para una longitud lineal constante y `vector_config={"stroke_width": 2}` para astas más finas.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False usa el coloreado y la función de longitud predeterminados; True cambia a un único color + longitud lineal

    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # muestra los parámetros actuales del constructor
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # función del campo: posición -> vector
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # parámetro "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # cuadrícula de muestreo
                color=RED,                              # parámetro "color": todo el campo de un solo color
                length_func=lambda x: x / 3,            # parámetro "length_func": longitud lineal constante
                vector_config={"stroke_width": 2},      # parámetro "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # parámetro "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # cuadrícula de muestreo
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # todo el campo de flechas aparece
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: crea una función de campo vectorial posicional con `sin/cos` y muestrea una flecha cada 1 unidades en una cuadrícula sobre `x∈[-4,4]`, `y∈[-2.5,2.5]`; `vf.shift(DOWN * 0.75)` desplaza todo el campo hacia abajo para que la fila superior de flechas deje un espacio por debajo del título del encabezado.

El primer segmento usa el comportamiento predeterminado del constructor: flechas con gradiente azul-verde-amarillo-rojo por magnitud y longitudes comprimidas mediante sigmoide.

El segundo segmento cambia tres parámetros a la vez:

- todo el campo es rojo;
- la longitud pasa a ser la lineal `x/3`, de modo que las flechas de mayor magnitud son claramente más largas;
- las astas se afinan hasta el ancho 2.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> Nota:
>
> - `color` y `colors` / `color_scheme` son mutuamente excluyentes en la práctica: una vez establecido `color`, todo el campo es de un solo color; para recuperar el gradiente basado en la posición, deja `color` como `None`.
> - `length_func` recibe la **magnitud normalizada**, y su valor de retorno se usa directamente como longitud de la flecha; pásale una función constante para dibujar flechas de igual longitud.

## VectorField — clase base de campo vectorial (no dibuja nada, solo proporciona reglas de movimiento)

### class VectorField (renderizado por fallback genérico de vectores de RTM)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

La clase base compartida de `ArrowVectorField` y `StreamLines`; por sí misma no produce elementos visibles. Proporciona todo el conjunto de métodos para "hacer que un mobject se mueva a lo largo del campo" además del mecanismo de coloreado basado en la posición; los parámetros son los mismos que en la tabla anterior (sin parámetros relacionados con la cuadrícula).

### Métodos públicos

| Firma | Frecuencia | Efecto |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | empuja `mob` un paso a lo largo del campo con RK4; un `dt` mayor lo desplaza más lejos y más `substeps` dan más precisión; `pointwise=True` empuja punto por punto (lo que deforma) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | devuelve un updater; pásalo a `mob.add_updater(...)` para que el mobject siga fluyendo a lo largo del campo |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | empuja un paso a cada uno de sus propios submobjects |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | adjunta un updater para mantener en movimiento todos los submobjects; llamarlo de nuevo sustituye al updater anterior |
| `stop_submobject_movement() -> VectorField` | 🟡 | detiene el updater anterior |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | helper estático: devuelve `lambda p: func(p - shift_vector)`, trasladando el dominio de la función del campo |
| `scale_func(func, scalar) -> Callable` | 🟡 | helper estático: devuelve `lambda p: func(p * scalar)`, escalando el dominio de la función del campo |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | convierte los puntos de anclaje del campo al sistema de coordenadas dado (**llámese solo una vez**; transforma en el sitio) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | construye un mapa de bits coloreado por posición (`StreamLines` lo usa internamente para el coloreado); un campo de un solo color lanza un error |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | una función de gradiente vectorizada "array de escalares → array RGBA" (utilizada por el renderizador OpenGL) |

### nudge / get_nudge_updater — empuje de un paso y flujo continuo

`vf.nudge(dot, dt=1, substeps=20)` empuja el punto rojo un gran paso a lo largo del campo con RK4 (**aterriza en el sitio inmediatamente**, sin producir animación; acompáñalo de una anotación con `Line` para que el desplazamiento sea visible); después de que `dot.add_updater(vf.get_nudge_updater(speed=1))` lo cambie a un updater continuo, el punto rojo sigue fluyendo por las líneas del campo.

#### Ejemplo: empuje de un paso y updater continuo

Un campo semitransparente como fondo; el punto rojo se empuja primero a una nueva posición con un paso RK4 (una línea naranja marca el desplazamiento de ese paso), luego se adjunta `get_nudge_updater` para fluir por el campo durante 2 segundos y, por último, `clear_updaters` lo detiene.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # etiqueta de firma en dos líneas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # función del campo
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # un campo semitransparente como fondo
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # el campo y el punto rojo aparecen
        start = dot.get_center().copy()   # recuerda el punto de partida
        vf.nudge(dot, dt=1, substeps=20)   # parámetros "dt" / "substeps": un gran paso RK4 (instantáneo, sin animación)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # dibuja el desplazamiento de este paso
        win.play(Create(step), run_time=0.9)   # el segmento naranja marca el desplazamiento de un paso
        win.play(Wait(0.8))   # espera 0.8 s
        dot.add_updater(vf.get_nudge_updater(speed=1))   # parámetro "speed": cambia a flujo continuo a lo largo del campo
        win.play(Wait(2.0))   # el punto rojo fluye por el campo durante 3.2 segundos
        dot.clear_updaters()   # desvincula el updater; el punto se detiene
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: una cuadrícula de flechas `opacity=0.4` como fondo, desplazada hacia abajo con `y_range=[-3.3, 0.7, 0.8]` para dejar espacio para las tres líneas del encabezado; el punto rojo se sitúa en `[1.5, -2.2]`, donde las flechas apuntan constantemente hacia arriba a la izquierda para que el flujo sea fácil de seguir.

`vf.nudge(dot, dt=1, substeps=20)` es **de una sola vez**: el punto salta a lo largo de las flechas directamente a la nueva posición superior izquierda, por lo que se dibuja a mano un segmento naranja desde el principio para marcar el desplazamiento de este paso.

A continuación, `add_updater(vf.get_nudge_updater(speed=1))` cambia al modo continuo; el punto rojo sigue avanzando hacia arriba a la izquierda a lo largo de las mismas líneas de campo (siguiendo la dirección de la flecha y sin salir nunca del marco), y una única llamada `clear_updaters()` lo congela.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> Nota:
>
> - `nudge` en sí **no produce animación** (el punto se teletransporta); si quieres que el proceso sea visible, añade tu propia anotación con `Line` o cambia a un updater.
> - Con `substeps=1`, RK4 degenera en una única muestra; un `dt` grande se pasa de largo con facilidad, por lo que las animaciones suelen usar `dt=1, substeps=20`, un "gran empuje rápido".
> - Una vez adjuntado el updater continuo, **el punto se mueve mientras el fotograma siga renderizándose** — recuerda siempre llamar a `clear_updaters()`.

### start_submobject_movement / stop_submobject_movement — deriva grupal

Ejecute `start_submobject_movement(speed=...)` en un `ArrowVectorField` en su totalidad (`StreamLines` se comporta igual) y cada una de sus flechas se desplaza por el campo de forma individual; `stop_submobject_movement()` las congela en sus posiciones actuales. El ejemplo desplaza el campo hacia abajo y utiliza `speed=0.6`, manteniendo el desplazamiento por debajo de los pies de foto y dentro del marco.

#### Ejemplo: deriva grupal de submobjects

Una cuadrícula de flechas verdes ligeramente más espaciada (`y_range=[-2.6, 0.4, 1.0]`, desplazada hacia abajo en su conjunto): después de `start_submobject_movement(speed=0.6)`, todas las flechas se desplazan juntas por el campo durante 2 segundos, y luego `stop_submobject_movement()` las congela.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # función del campo
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # una cuadrícula verde de flechas ligeramente más dispersa
        win.play(FadeIn(vf), run_time=1.0)   # todo el campo de flechas aparece
        vf.start_submobject_movement(speed=0.6)   # parámetro "speed": todas las flechas derivan juntas por el campo
        win.play(Wait(2.0))   # deriva durante 3.2 segundos
        vf.stop_submobject_movement()   # se detiene en la posición actual
        win.play(Wait(2.8))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: amplía el paso de la cuadrícula a 1.5 y colorea todo el campo de verde, dando una matriz dispersa de flechas. `start_submobject_movement(speed=0.6)` adjunta un updater a lo largo del campo a **cada flecha**, de modo que durante 2 segundos todo el campo deriva al unísono como empujado por el viento, y una única llamada a `stop_submobject_movement()` las congela todas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> Nota:
>
> - Este método mueve los submobjects propios del campo (cada `Vector`); **no** hace que un mobject arbitrario siga el campo — para empujar otra cosa, usa `nudge` / `get_nudge_updater`.
> - Llamarlo de nuevo sustituye al updater anterior; solo puede detenerse con `stop_submobject_movement()`, y `clear_updaters()` no tiene efecto sobre él.

---

Véase también: [StreamLines](02b-StreamLines.md) · [Grafo y DiGraph](01-Teoría-de-grafos-Graph-y-DiGraph.md) · [Edición y disposición de grafos](01b-Edición-de-grafos-y-transformaciones-de-disposición.md)
