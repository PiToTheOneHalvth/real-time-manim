# Funciones de utilidad de updater y objetos de cambio automático: 12.1 + changing.py

Esta página cubre dos cosas: las funciones de utilidad de updater de 12.1 (funciones a nivel de módulo, no clases de animación) y los objetos que cambian automáticamente con el tiempo (`changing.py`).

Las primeras devuelven un **mobject con un updater adjunto**; los segundos son un **Mobject que lleva su propio updater (no una Animation)**. Ambos se usan de la misma manera: primero se llaman y luego se hace `self.add(...)`; no se necesita `play`.

Todo renderizado y verificado (`override_animation` está conectado pero no tiene una diferencia visible en los parámetros; véase el final de la página). Para las clases de animación, véase [01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares](01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md).

## Parámetros

### Funciones de utilidad de updater de 12.1 (funciones a nivel de módulo, no clases de animación)

**Propósito**: formas convenientes de adjuntar un updater a un objeto. **Devuelve**: el mobject que recibió el updater (solo haga `self.add(...)` sobre él).

| Función (origen `mobject_update_utils.py`) | Firma | Propósito |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | **regenera** el objeto en cada fotograma con `func()` (`mob.become(func())`); emparejarlo con `ValueTracker` para dibujar "una tangente / un círculo auxiliar que cambia con un parámetro" es el uso clásico |
| `always` | `always(method, *args, **kwargs) -> Mobject` | llama a `method(*args, **kwargs)` en cada fotograma (`method` debe ser un método vinculado de un mobject), p. ej. `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | igual que `always`, pero los argumentos son **funciones generadoras** que se reevalúan en cada fotograma, p. ej. `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | desplaza `rate` unidades a lo largo de `direction` por segundo a velocidad constante |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | rota `rate` radianes por segundo (`**kwargs` se pasan a `rotate`, p. ej. `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | convierte cualquier animación **en un updater sobre ese mobject**: sin `play`; avanza automáticamente con el tiempo de la escena; `delay` es el retardo en segundos |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, un bucle infinito |
| `override_animation` | `override_animation(animation_class) -> decorator` | decora un método de una subclase de `Mobject` para que una clase de animación dada quede **sobrescrita** en ese mobject (origen `animation/animation.py`). Ahora está conectado: `Animation.__new__` de RTM consulta el registro de sobrescrituras, `animation_override_for` admite la alternativa del mismo nombre entre espacios de nombres, `use_override=False` conserva la clase original, y funciona en ambos sentidos; no hay una diferencia visible en los parámetros, por lo que no se demuestra |

Inicio rápido:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # sin play; escribe automáticamente con el tiempo
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**Registra la trayectoria trazada por una función de punto y la dibuja como una línea**: en cada fotograma llama a `traced_point_func()` (una función sin argumentos, normalmente `dot.get_center`) y añade el nuevo punto a sí misma. Cuando se especifica `dissipating_time`, el trazo **se disipa segmento a segmento** después de esos segundos, produciendo un efecto de estela. **Hereda** de `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | una función sin argumentos que devuelve el punto rastreado (p. ej. `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | ancho de la línea del trazo |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | color del trazo |
| `dissipating_time` | `float \| None` | `None` | duración de la disipación; `None` = se conserva para siempre |
| `**kwargs` | … | — | otros parámetros de `VMobject` (`stroke_opacity=[0,1]` da una estela translúcida, `fill_opacity`, …) |

> **Devuelve**: una instancia de `TracedPath` (es un `VMobject`; solo haga `self.add(...)` sobre ella).

Inicio rápido:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

Envuelve un objeto en un **borde que cambia de color y se dibuja de ida y vuelta continuamente**, ciclando automáticamente; es útil para mantener un texto llamando la atención de forma continua. El borde está formado por dos copias del contorno, una que se "dibuja" y otra que se "desvanece". **Hereda** de `AnimatedBoundary(VGroup)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | el objeto alrededor del cual se dibuja el borde |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | secuencia de colores usada cíclicamente |
| `max_stroke_width` | `float` | `3` | ancho máximo del trazo |
| `cycle_rate` | `float` | `0.5` | multiplicador de velocidad del ciclo |
| `back_and_forth` | `bool` | `True` | `True` dibuja de ida y vuelta, `False` cicla en un solo sentido |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | rate function para dibujar / desvanecer |
| `**kwargs` | … | — | parámetros de `VGroup` |

> **Devuelve**: una instancia de `AnimatedBoundary` (un `VGroup`; solo haga `self.add(...)` sobre ella).

Inicio rápido:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### Ejemplo: utilidades de 12.1 / TracedPath / AnimatedBoundary elemento por elemento

El clip final de esta página demuestra un segmento de cada uno en el orden always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary, con cada parámetro etiquetado en pantalla.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   #title usa solo ASCII: el fallback de fuentes de los dos motores es más estable
        win.play(Write(title), run_time=1.5)

        # —— Paso 1: always_redraw(func) —— regenera el objeto a partir de func() en cada fotograma ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # parámetro func: regenerado en cada fotograma ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Paso 2: always / f_always —— llama a un método vinculado en cada fotograma / reevalúa los argumentos en cada fotograma ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # parámetro method(*args): argumentos fijos, se llama en cada fotograma ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # parámetro method(*funciones generadoras): se reevalúan en cada fotograma ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Paso 3: always_shift / always_rotate —— sin play, cambia automáticamente con el tiempo ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # parámetro direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # parámetro rate=PI ✓ (por defecto 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Paso 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # parámetro animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # parámetro cycle=False / delay=0.3 ✓
        cycle_animation(                                    # parámetro animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # la animación en sí no se reproduce; el updater avanza con el tiempo
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Paso 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— registra la trayectoria de un punto y la dibuja como una línea ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # parámetro traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # parámetro stroke_width=5 ✓ (por defecto 2)
            stroke_color=YELLOW,                            # parámetro stroke_color=YELLOW ✓ (por defecto WHITE)
            dissipating_time=0.6,                           # parámetro dissipating_time=0.6 ✓ (la estela se disipa)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Paso 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # parámetro vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # parámetro colors ✓ (por defecto [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # parámetro max_stroke_width=4 ✓ (por defecto 3)
            cycle_rate=3,                                   # parámetro cycle_rate=3 ✓ (por defecto 0.5)
            back_and_forth=True,                            # parámetro back_and_forth=True ✓ (dibuja de ida y vuelta)
            draw_rate_func=smooth,                          # parámetro draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # parámetro fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: seis segmentos de "se mueve sin play".

- Segmento 1: `always_redraw` regenera un punto azul en cada fotograma a partir del ángulo del `ValueTracker`; lleve `alpha` de 0 a π y verá el punto recorrer un arco.
- Segmento 2: `always` hace que un cuadrado naranja ejecute `next_to(the red dot, DOWN)` en cada fotograma; `f_always` hace que la etiqueta se pegue al punto rojo usando un `dot2.get_center` **reevaluado**. El punto rojo se desplaza 5 unidades a la derecha.
- Segmento 3: `always_shift` + `always_rotate` hacen que un triángulo suba y gire al mismo tiempo; solo hace `Wait(1.5)` y el tiempo avanza por sí solo.
- Segmento 4: `turn_animation_into_updater(Write(...))` escribe automáticamente "Welcome" tras un retardo de 0.3 s, y `cycle_animation(ApplyWave(...))` repite una onda en bucle infinito; durante `Wait(2.0)` solo se mueven los updaters.
- Segmento 5: `TracedPath` dibuja la trayectoria del punto inicial del círculo en rotación como una estela amarilla (`dissipating_time=0.6`; se disipa a medida que se dibuja).
- Segmento 6: `AnimatedBoundary` envuelve "So shiny!" en un borde de ida y vuelta que cicla rojo/verde/azul.

Cada segmento termina con `clear_updaters()` antes de limpiar el escenario, de modo que un updater no sobrevive al siguiente segmento.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> Nota:
>
> - Estos objetos que "cambian automáticamente" solo se mueven porque **el tiempo de la escena avanza**. En RTM necesita `win.play(Wait(...))` (u otro play) para dejar que el tiempo fluya; solo con `self.add` y esperar no ocurre nada.
> - `turn_animation_into_updater` / `cycle_animation` ahora están conectados a las clases de animación propias de RTM (accionamiento normalizado `t = origin + alpha*run_time`, eliminado al final; las animaciones de manim siguen pasando por sus funciones originales), y se pueden alimentar ambas fuentes; los ejemplos de esta página se mantienen con las clases nativas de manim (la demo no se volvió a renderizar).
> - El `method` de `always`/`f_always` debe ser un **método vinculado** de un mobject.
> - Recuerde `clear_updaters()` antes de cambiar de segmento; de lo contrario, el objeto sigue siendo arrastrado por el updater antiguo.

Véase también: [Animaciones de updater](01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md) · [Updaters (métodos de Mobject)](../../02-Mobject/08-Updaters-métodos-en-Mobject.md) · [Funciones de utilidad de updater (Mobject)](../../02-Mobject/08b-Utilidades-de-updater-nivel-de-módulo.md)
