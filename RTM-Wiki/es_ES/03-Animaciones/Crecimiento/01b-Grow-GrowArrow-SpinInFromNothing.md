# Grow: GrowArrow / SpinInFromNothing

Las dos especializaciones de la familia Grow: `GrowArrow` hace crecer una flecha desde su inicio hacia su punta, y `SpinInFromNothing` hace crecer un objeto mientras rota.

## Parámetros

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

La flecha **crece desde su inicio hacia su punta**; esta es la forma estándar de introducir flechas y vectores. El estado inicial hace `scale(0)` y `move_to(arrow.get_start)`, ejecutados por los canales `_grow_scale` / `_grow_point` del renderizador, de modo que la punta siempre crece hacia la dirección objetivo. Hereda de `GrowArrow(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (obligatorio) | el objeto flecha que aparece |
| `point_color` | `ParsableManimColor \| None` | `None` | color inicial; `None` conserva el color propio del objeto. **acepta** cualquier color |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time=1.0`, `rate_func`…). No es una subclase de `Transform`, por lo que `path_arc`/`path_func` se absorben y no hacen nada |

> **Devuelve**: una instancia de `GrowArrow`.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

Crece **desde el centro mientras rota**: la implementación de RTM escribe `_grow_rot = angle * alpha` en el renderizador y no pasa por una función de camino. `angle` es la rotación adicional total durante el crecimiento (`2*PI` = una vuelta completa). Hereda de `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (la cadena nativa de RTM).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que aparece |
| `angle` | `float` | `PI / 2` | rotación adicional total durante el crecimiento. **acepta** cualquier valor en radianes (`2*PI` una vuelta completa, `PI/2` solo 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | color inicial; `None` conserva el color propio del objeto |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation`. La versión nativa de RTM **no tiene ningún parámetro `path_func`** (la rotación la realiza el canal `_grow_rot`, no la interpolación de caminos), así que pasar `path_func=` simplemente es absorbido por `**kwargs` y no hace nada |

> **Devuelve**: una instancia de `SpinInFromNothing`.

#### Ejemplo: una flecha que crece desde su inicio / spin-in con dos ángulos

`GrowArrow` (`point_color=RED`, la flecha crece desde su inicio hacia su punta) y `SpinInFromNothing` (`angle=2*PI` una vuelta completa adicional + `point_color=BLUE`, contrastado con el giro pequeño del `angle=PI/2` por defecto).

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetro w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow: la flecha crece desde su inicio hacia su punta ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # parámetro arrow
                      point_color=RED,              # parámetro point_color=RED (rojizo al inicio, vuelve al dorado a medida que crece)
                      run_time=1.7),                # parámetro **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing: crece mientras rota (angle distinto del valor por defecto: una vuelta completa adicional) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # parámetro mobject
                star,
                angle=2 * PI,                       # parámetro angle=2*PI (una vuelta completa adicional mientras crece)
                point_color=BLUE,                   # parámetro point_color=BLUE
                run_time=1.9),                      # parámetro **kwargs(run_time)
            run_time=1.9,
        )
        # contraste: el giro pequeño con el angle por defecto PI/2
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # parámetro mobject
                ci,
                angle=PI / 2,                       # parámetro angle=PI/2 (= el valor por defecto, solo 90°)
                run_time=1.5),                      # parámetro **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: tres segmentos en orden.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` hace crecer la flecha dorada desde su inicio a la izquierda hacia la punta a la derecha, con un toque de rojo al inicio.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` hace crecer la estrella morada mientras gira un círculo completo adicional, empezando azulada.
- (3) El grupo de control `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` usa el ángulo por defecto y gira solo 90°; la diferencia en el número de vueltas salta a la vista.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> Nota:
>
> - `angle` solo afecta a "cuánto gira mientras crece" y no a la pose final (el estado final es siempre el ángulo propio del objeto).
> - Para personalizar la **trayectoria de entrada** (llegar volando por una curva, etc.), tenga en cuenta que `SpinInFromNothing` / `GrowArrow` propios de RTM **no tienen `path_func`** (no son subclases de `Transform`, así que se absorbe); utilice en su lugar `Transform(path_func=...)` o `MoveAlongPath`.

No demostrado:

- `point_color=None`: sin clip aparte (el valor por defecto = conserva el color propio del objeto).
- Una trayectoria con `path_func` personalizada: el `SpinInFromNothing` propio de RTM **no tiene tal parámetro** (la rotación la realiza `_grow_rot`, no la interpolación de caminos), así que pasarlo no hace nada; solo la versión CE usa `spiral_path(angle)` para ocupar `path_func`.

La redacción antigua del docstring de los ejemplos sigue la línea CE; la tabla de parámetros de esta página es la que manda.

---

Véase también: [La familia Grow (Point / Center / Edge)](01-Grow-la-familia-Grow-desde-un-punto-centro-borde.md) · [Énfasis y destellos](../Énfasis-y-resaltados/01-Indicate-y-Flash-Indicate-Flash-Blink.md) · [Núcleo de Transform](../Transformaciones/01-Núcleo-de-Transform-convertir-A-en-B.md)
