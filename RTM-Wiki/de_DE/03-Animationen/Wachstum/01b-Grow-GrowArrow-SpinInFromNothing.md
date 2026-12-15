# Grow: GrowArrow / SpinInFromNothing

Die beiden Spezialisierungen der Grow-Familie: `GrowArrow` lässt einen Pfeil von seinem Anfang zur Spitze wachsen, und `SpinInFromNothing` lässt ein Objekt wachsen, während es sich dreht.

## Parameter

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

Der Pfeil **wächst von seinem Anfang zur Spitze**; dies ist der Standardweg, um Pfeile und Vektoren einzublenden. Der Startzustand führt `scale(0)` und `move_to(arrow.get_start)` aus, umgesetzt durch die `_grow_scale`- / `_grow_point`-Kanäle des Renderers, sodass die Spitze stets in Richtung des Zielvektors wächst. Erbt von `GrowArrow(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (erforderlich) | das Pfeilobjekt, das erscheint |
| `point_color` | `ParsableManimColor \| None` | `None` | Startfarbe; `None` behält die eigene Farbe des Objekts. **akzeptiert** jede Farbe |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`run_time=1.0`, `rate_func`…). Keine `Transform`-Unterklasse, daher werden `path_arc`/`path_func` verschluckt und bewirken nichts |

> **Rückgabe**: eine `GrowArrow`-Instanz.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

Wächst **aus der Mitte heraus und dreht sich dabei**: Die RTM-Implementierung schreibt `_grow_rot = angle * alpha` an den Renderer und geht nicht über eine Pfadfunktion. `angle` ist die zusätzliche Gesamtdrehung während des Wachsens (`2*PI` = eine volle Umdrehung). Erbt von `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (die RTM-native Kette).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das erscheint |
| `angle` | `float` | `PI / 2` | zusätzliche Gesamtdrehung während des Wachsens. **akzeptiert** jeden Bogenmaß-Wert (`2*PI` eine volle Umdrehung, `PI/2` nur 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | Startfarbe; `None` behält die eigene Farbe des Objekts |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation`. Die RTM-native Version **hat überhaupt keinen `path_func`-Parameter** (die Drehung erfolgt über den `_grow_rot`-Kanal, nicht über Pfadinterpolation), daher wird ein übergebenes `path_func=` lediglich von `**kwargs` verschluckt und bewirkt nichts |

> **Rückgabe**: eine `SpinInFromNothing`-Instanz.

#### Beispiel: ein Pfeil, der von seinem Anfang wächst / Spin-in in zwei Winkeln

`GrowArrow` (`point_color=RED`, der Pfeil wächst von seinem Anfang zur Spitze) und `SpinInFromNothing` (`angle=2*PI` eine zusätzliche volle Umdrehung + `point_color=BLUE`, im Kontrast zur kleinen Drehung beim Standardwert `angle=PI/2`).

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
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowArrow: der Pfeil wächst von seinem Anfang zur Spitze ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=2.6)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.9)
        win.play(
            GrowArrow(arr,                          # Parameter arrow
                      point_color=RED,              # Parameter point_color=RED (am Anfang rötlich, wächst dann wieder zu Gold)
                      run_time=2.6),                # Parameter **kwargs(run_time)
            run_time=2.6,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=1.0)

        # --- 2. SpinInFromNothing: wachsen und sich dabei drehen (angle nicht der Standard: eine zusätzliche volle Umdrehung) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            SpinInFromNothing(                      # Parameter mobject
                star,
                angle=2 * PI,                       # Parameter angle=2*PI (eine zusätzliche volle Umdrehung beim Wachsen)
                point_color=BLUE,                   # Parameter point_color=BLUE
                run_time=3.0),                      # Parameter **kwargs(run_time)
            run_time=3.0,
        )
        # Kontrast: die kleine Drehung beim Standardwinkel PI/2
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.9)
        win.play(
            SpinInFromNothing(                      # Parameter mobject
                ci,
                angle=PI / 2,                       # Parameter angle=PI/2 (= der Standardwert, nur 90°)
                run_time=2.4),                      # Parameter **kwargs(run_time)
            run_time=2.4,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: drei Abschnitte nacheinander.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` lässt den goldenen Pfeil aus seinem linken Anfang zum rechten Ende wachsen, mit einem Hauch Rot am Anfang.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` lässt den violetten Stern wachsen, während er sich um eine volle zusätzliche Umdrehung dreht, beginnend bläulich.
- (3) Die Kontrollgruppe `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` verwendet den Standardwinkel und dreht sich nur um 90°; der Unterschied in der Anzahl der Umdrehungen ist auf einen Blick erkennbar.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> Hinweis:
>
> - `angle` beeinflusst nur „wie stark es sich beim Wachsen dreht“, nicht die endgültige Pose (der Endzustand ist immer der eigene Winkel des Objekts).
> - Um den **Eingangspfad** anzupassen (entlang einer Kurve hereinfliegen usw.), beachten Sie: RTMs eigene `SpinInFromNothing` / `GrowArrow` **haben keinen `path_func`** (keine `Transform`-Unterklassen, daher wird er verschluckt); verwenden Sie stattdessen `Transform(path_func=...)` oder `MoveAlongPath`.

Nicht demonstriert:

- `point_color=None`: kein separater Clip (der Standardwert = behält die eigene Farbe des Objekts).
- Ein eigener `path_func`-Pfad: RTMs eigene `SpinInFromNothing` **hat keinen solchen Parameter** (die Drehung erfolgt über `_grow_rot`, nicht über Pfadinterpolation), daher bewirkt eine Übergabe nichts; nur die CE-Version verwendet `spiral_path(angle)`, um `path_func` zu belegen.

Die alte Formulierung im Docstring der Beispiele folgt der CE-Linie; die Parametertabelle dieser Seite ist maßgeblich.

---

Siehe auch: [Die Grow-Familie (Point / Center / Edge)](01-Grow-Die-Grow-Familie-aus-einem-Punkt-Zentrum-Kante.md) · [Hervorheben und Aufblitzen](../Hervorhebung-und-Highlights/01-Indicate-und-Flash-Indicate-Flash-Blink.md) · [Transform-Grundlagen](../Transformationen/01-Transform-Kern-A-in-B-umwandeln.md)
