# StreamLines

Dispersa "partículas de prueba" en una rejilla, integra sus trayectorias a lo largo del campo con el método de Euler y las dibuja como curvas suaves que muestran la dirección del flujo de un vistazo; los colores se muestrean por defecto del gradiente según la intensidad del campo. **La construcción simula cada traza completa**, por lo que un `virtual_time` mayor hace que la construcción sea más lenta. RTM no tiene un renderizador dedicado de líneas de corriente; pasa por el fallback vectorial genérico. En las pruebas, la creación línea por línea, el flujo continuo y la desaceleración suave funcionan (véanse los ejemplos a continuación).

## clase StreamLines (renderizado con el fallback vectorial genérico de RTM)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `func` | `Callable` | obligatorio | función de campo |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | igual que `ArrowVectorField` | igual que arriba | relacionados con la coloración |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | el **área de aparición** de las partículas (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | líneas de corriente en 3D |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | amplitud de fluctuación aleatoria por punto de aparición (para evitar un aspecto perfectamente regular) |
| `n_repeats` | `int` | `1` | cuántas partículas generar por punto de aparición |
| `dt` | `float` | `0.05` | paso de integración; menor = trayectorias más precisas |
| `virtual_time` | `float` | `3` | la "duración" simulada de cada línea de corriente; mayor = líneas más largas y construcción más lenta |
| `max_anchors_per_line` | `int` | `100` | anclas máximas por línea; el exceso se diezma (reduce la complejidad, no la longitud) |
| `padding` | `float` | `3` | cuánto puede alejarse una partícula de la caja de aparición antes de terminar |
| `stroke_width` | `float` | `1` | ancho de línea |
| `opacity` | `float` | `1` | opacidad |
| `**kwargs` | - | - | se reenvían a `VectorField` |

**Devuelve** un `StreamLines`; cada línea de corriente se guarda en el atributo `stream_lines`.

### Métodos de animación

| Firma | Frecuencia | Efecto |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | dibuja las líneas de corriente una a una en **orden aleatorio**; `run_time` vale por defecto `virtual_time`, `lag_ratio` vale por defecto `run_time/2/line count` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | inicia la animación de **flujo continuo** (adjunta un updater, sin valor de retorno); `warm_up=True` primero enciende las líneas una a una, y `time_width` es la proporción de cada línea visible a la vez |
| `end_animation() -> AnimationGroup` | 🔴 | desacelera suavemente la animación continua (lanza `ValueError` si no se ha llamado antes a `start_animation`); devuelve una animación reproducible |

#### Ejemplo: create dibuja las líneas una a una en orden aleatorio

Un campo `sx*sin + sy*cos` con una cuadrícula de generación `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, paso 0.9, desplazado hacia abajo en su totalidad para que no interfiera con el encabezado. El color verde azulado uniforme, el grosor de línea 4, `padding=0.45`, el extremo de anclaje 50 y `virtual_time=3.0` proporcionan líneas de flujo continuas más largas y suaves; `sl.create(run_time=2.3)` dibuja las líneas una a una en orden aleatorio.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # función de campo
        sl = StreamLines(
            func,                                   # parámetro "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # dibujar las líneas una a una en orden aleatorio
        win.play(Wait(1.6))   # esperar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: en el momento de la construcción, la trayectoria completa de cada línea de flujo ya está integrada. `virtual_time=3.0` simula 3 segundos virtuales para trayectorias más largas, y `max_anchors_per_line=50` mantiene los arcos suaves (cuantos más anclajes, más lenta es la construcción); `padding=0.45` permite que las líneas se extiendan un poco fuera del cuadro de generación en lugar de recortarse en el borde.

Luego `sl.create(run_time=2.3)` dibuja esas curvas una a una en **orden aleatorio**: el `lag_ratio` predeterminado las reparte automáticamente como `run_time/2/line count`, lo que da a todo el segmento un ritmo de crecimiento escalonado.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> Nota:
>
> - El `run_time` de `create()` **vale por defecto `virtual_time`**: si lo omites, el dibujo parece una espera de 3 segundos.
> - Un `virtual_time` mayor hace más lenta la construcción (toda la traza se integra en la creación); para campos grandes, redúcelo primero, o baja `max_anchors_per_line`.

#### Ejemplo: flujo continuo con start_animation / end_animation

Las mismas líneas de corriente se dibujan primero con `create`, luego `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` adjunta el flujo continuo y, tras 3.2 segundos, `win.play(sl.end_animation(), ...)` lo desacelera suavemente.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # función de campo
        sl = StreamLines(
            func,                                   # parámetro "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # dibujar primero las líneas de corriente
        self.add(sl)   # poner el propio "sl" en la escena: el updater vive en él y, sin add, todo el campo se ve negro
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # parámetros "flow_speed" / "time_width"
        win.play(Wait(3.2))   # el punto de luz sigue fluyendo por las líneas durante 3.2 segundos
        win.play(sl.end_animation(), run_time=1.2)   # desacelerar suavemente la animación continua
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `start_animation` **adjunta un updater directamente** (no tiene valor de retorno y no se puede reproducir con `play` por sí solo), así que simplemente llámalo antes de `win.play(Wait(3.2))`.

Cada uno de los tres parámetros se encarga de una cosa:

- `flow_speed=1.5` decide la rapidez con la que viaja el punto de luz;
- `time_width=0.5` decide qué fracción de cada línea se ilumina a la vez;
- `warm_up=False` omite el "calentamiento línea por línea" y fluye de inmediato.

Finalmente, `end_animation()` devuelve una animación reproducible que relaja suavemente el efecto continuo.

La línea `self.add(sl)` del medio no puede omitirse: `create` solo introduce **cada línea individual** en la escena; el propio grupo `sl` no está en la escena, pero el updater vive en `sl`. Si no se añade, `begin()` ya ha recortado las líneas hasta vaciarlas y el updater nunca se ejecuta, por lo que el fotograma queda completamente negro (comprobado igual en ambos motores).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> Nota:
>
> - `end_animation()` lanza `ValueError` si `start_animation` **nunca se ha llamado**; a la inversa, `start_animation` solo, sin desacelerar, también se renderiza bien (el fotograma simplemente permanece en estado de flujo), pero la pareja debería aparecer junta para explicar correctamente este par de API.
> - Durante la animación continua, los puntos de luz siguen moviéndose durante `Wait`, de modo que el contenido del fotograma difiere de un fotograma a otro; la fase del punto de luz puede diferir ligeramente entre los dos motores, y esto es normal.
> - **La trampa más mortal es olvidar `self.add(sl)`**: el síntoma es que todo el campo de líneas de corriente desaparece en cuanto empieza el flujo, sin ningún error.

---

Véase también: [Campos vectoriales y líneas de corriente](02-Campos-vectoriales-ArrowVectorField-y-VectorField.md) · [Grafos y DiGrafos](01-Teoría-de-grafos-Graph-y-DiGraph.md) · [Edición y disposición de grafos](01b-Edición-de-grafos-y-transformaciones-de-disposición.md)
