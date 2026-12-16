# Grow: la familia Grow (desde un punto / centro / borde)

En la implementación nativa de RTM toda la familia hereda de `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`, con un significado compartido: **crecer desde tamaño cero en un punto dado**, opcionalmente fijando el color inicial a `point_color`. Los tres miembros solo difieren en «desde dónde crece»: un punto dado, el centro propio del objeto, o un borde de la caja delimitadora.

## Parámetros

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

El objeto aparece escalando desde **un punto dado** hasta su tamaño completo (el estado inicial hace `scale(0)` sobre el objeto y `move_to(point)`); esta es la forma genérica de la familia, y `point` puede ser una coordenada o un mobject.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que aparece |
| `point` | `Point3DLike` | — (obligatorio) | el origen del crecimiento. **acepta** un array de coordenadas (p. ej. `ORIGIN`) o un mobject (se toma su centro) |
| `point_color` | `ParsableManimColor \| None` | `None` | color inicial; `None` conserva el color propio del objeto (no es distinto de no pasarlo). **acepta** cualquier color |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time=1.0`, `rate_func`…). La familia Grow nativa de RTM **no es una subclase de `Transform`**: los `path_arc` / `path_func` que se pasen son absorbidos por `**kwargs` y **no hacen absolutamente nada** — para personalizar la trayectoria de entrada use `Transform` o `MoveAlongPath` en su lugar (véase [Transform Core](../Transformaciones/01-Núcleo-de-Transform-convertir-A-en-B.md)) |

> **Devuelve**: una instancia de `GrowFromPoint`.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

Crece desde el **centro propio** del objeto; es una de las animaciones de entrada más utilizadas (se percibe como más sólida que `FadeIn`). `point` se suministra automáticamente a partir del centro.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que aparece |
| `point_color` | `ParsableManimColor \| None` | `None` | color inicial; `None` conserva el color propio del objeto |
| `**kwargs` | `Any` | — | igual que en `GrowFromPoint` (`point` se suministra automáticamente a partir del centro) |

> **Devuelve**: una instancia de `GrowFromCenter`.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

Crece a partir de **un borde** de la caja delimitadora del objeto (el punto crítico en la dirección `edge`); resulta útil para gráficos de barras y para etiquetas que se despliegan desde un borde.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que aparece |
| `edge` | `Vector3DLike` | — (obligatorio) | la dirección del borde desde el que crecer. **acepta** vectores de dirección como `DOWN`/`RIGHT`/`UR` |
| `point_color` | `ParsableManimColor \| None` | `None` | color inicial; `None` conserva el color propio del objeto |
| `**kwargs` | `Any` | — | igual que en `GrowFromPoint` |

> **Devuelve**: una instancia de `GrowFromEdge`.

#### Ejemplo: tres orígenes de crecimiento, Point / Center / Edge

`GrowFromPoint` (dos orígenes: la coordenada `point=ORIGIN` y `point=another mobject` / `point_color=RED` y `BLUE`), `GrowFromCenter` (`point_color=GREEN`) y `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`).

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetro w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: crece desde un punto dado (point puede ser una coordenada o un mobject) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # parámetro mobject=sq
                sq,
                ORIGIN,                              # parámetro point=ORIGIN (una coordenada como origen)
                point_color=RED,                     # parámetro point_color=RED (el origen es rojo)
                run_time=2.1,                        # parámetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # parámetro mobject=tri
                tri,
                anchor,                              # parámetro point=otro mobject (se toma su centro)
                point_color=BLUE,                    # parámetro point_color=BLUE
                run_time=2.1,                        # parámetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: crece desde el centro propio del objeto ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # parámetro mobject
                ci,                                 # (point se suministra automáticamente a partir de su propio centro)
                point_color=GREEN,                  # parámetro point_color=GREEN
                run_time=2.1,                       # parámetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: crece a partir de un borde de la caja delimitadora ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # parámetro mobject
                rect,
                RIGHT,                              # parámetro edge=RIGHT (crece desde el borde derecho)
                point_color=ORANGE,                 # parámetro point_color=ORANGE
                run_time=2.1,                       # parámetro **kwargs(run_time)
            ),
            run_time=2.1,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(l3, rect)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: tres segmentos en orden.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` hace crecer el cuadrado azul desde el centro del fotograma (una coordenada como origen) con un degradado rojo; después `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` hace crecer el triángulo rojo desde el punto gris `anchor` (un mobject como origen, se toma su centro).
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` hace crecer el círculo verde desde su propio centro.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` hace crecer la barra naranja desde el borde derecho de su caja delimitadora.

Entre segmentos, la etiqueta y el objeto se desvanecen juntos, manteniendo limpio el fotograma.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> Nota:
>
> - `point_color=None` (el valor por defecto) es exactamente igual que no pasarlo, y en ambos casos se conserva el color propio del objeto; si desea el efecto de «origen recoloreado», indique un color explícito.
> - Cuando `point` es un mobject se toma su **centro**, así que no pase uno que aún no haya sido posicionado.

---

Véase también: [Arrows and Spin-In Growth](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Emphasis and Flashing](../Énfasis-y-resaltados/01-Indicate-y-Flash-Indicate-Flash-Blink.md) · [Transform Core](../Transformaciones/01-Núcleo-de-Transform-convertir-A-en-B.md)
