# Grow: Die Grow-Familie (aus einem Punkt / Zentrum / Kante)

In der RTM-nativen Implementierung erbt die gesamte Familie von `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`, mit einer gemeinsamen Bedeutung: **aus der Größe null an einem gegebenen Punkt herauswachsen**, optional mit der Startfarbe `point_color`. Die drei Mitglieder unterscheiden sich nur darin, „woher“ gewachsen wird: aus einem gegebenen Punkt, aus dem eigenen Zentrum des Objekts oder aus einer Kante der Bounding-Box.

## Parameter

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

Das Objekt erscheint, indem es von **einem gegebenen Punkt** aus auf seine volle Größe skaliert wird (der Startzustand führt `scale(0)` auf dem Objekt aus und `move_to(point)`); dies ist die generische Form der Familie, und `point` kann eine Koordinate oder ein mobject sein.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das erscheint |
| `point` | `Point3DLike` | — (erforderlich) | der Ursprung des Wachstums. **akzeptiert** ein Koordinaten-Array (z. B. `ORIGIN`) oder ein mobject (dessen Zentrum wird verwendet) |
| `point_color` | `ParsableManimColor \| None` | `None` | Startfarbe; `None` behält die eigene Farbe des Objekts bei (kein Unterschied zum Weglassen). **akzeptiert** jede Farbe |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`run_time=1.0`, `rate_func`…). Die RTM-native Grow-Familie ist **keine `Transform`-Unterklasse**: übergebene `path_arc` / `path_func` werden von `**kwargs` geschluckt und **bewirken überhaupt nichts** — um den Eintrittspfad anzupassen, verwenden Sie stattdessen `Transform` oder `MoveAlongPath` (siehe [Transform Core](../Transformationen/01-Transform-Kern-A-in-B-umwandeln.md)) |

> **Rückgabe**: eine `GrowFromPoint`-Instanz.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

Wächst aus dem **eigenen Zentrum** des Objekts; eine der am häufigsten verwendeten Eintrittsanimationen (sie wirkt solider als `FadeIn`). `point` wird automatisch aus dem Zentrum geliefert.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das erscheint |
| `point_color` | `ParsableManimColor \| None` | `None` | Startfarbe; `None` behält die eigene Farbe des Objekts bei |
| `**kwargs` | `Any` | — | wie bei `GrowFromPoint` (`point` wird automatisch aus dem Zentrum geliefert) |

> **Rückgabe**: eine `GrowFromCenter`-Instanz.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

Wächst aus **einer Kante** der Bounding-Box des Objekts heraus (dem kritischen Punkt in Richtung `edge`); gut geeignet für Balkendiagramme und für Beschriftungen, die sich aus einer Kante entfalten.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das erscheint |
| `edge` | `Vector3DLike` | — (erforderlich) | die Kantenrichtung, aus der gewachsen wird. **akzeptiert** Richtungsvektoren wie `DOWN`/`RIGHT`/`UR` |
| `point_color` | `ParsableManimColor \| None` | `None` | Startfarbe; `None` behält die eigene Farbe des Objekts bei |
| `**kwargs` | `Any` | — | wie bei `GrowFromPoint` |

> **Rückgabe**: eine `GrowFromEdge`-Instanz.

#### Beispiel: drei Wachstumsursprünge, Point / Center / Edge

`GrowFromPoint` (zwei Ursprünge: die Koordinate `point=ORIGIN` und `point=ein anderes mobject` / `point_color=RED` und `BLUE`), `GrowFromCenter` (`point_color=GREEN`) und `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`).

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
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: aus einem gegebenen Punkt wachsen (point kann eine Koordinate oder ein mobject sein) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # Parameter mobject=sq
                sq,
                ORIGIN,                              # Parameter point=ORIGIN (eine Koordinate als Ursprung)
                point_color=RED,                     # Parameter point_color=RED (der Ursprung ist rot)
                run_time=2.1,                        # Parameter **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # Parameter mobject=tri
                tri,
                anchor,                              # Parameter point=ein anderes mobject (dessen Zentrum wird verwendet)
                point_color=BLUE,                    # Parameter point_color=BLUE
                run_time=2.1,                        # Parameter **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: aus dem eigenen Zentrum des Objekts wachsen ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # Parameter mobject
                ci,                                 # (point wird automatisch aus dem eigenen Zentrum geliefert)
                point_color=GREEN,                  # Parameter point_color=GREEN
                run_time=2.1,                       # Parameter **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: aus einer Kante der Bounding-Box herauswachsen ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # Parameter mobject
                rect,
                RIGHT,                              # Parameter edge=RIGHT (wächst aus der rechten Kante heraus)
                point_color=ORANGE,                 # Parameter point_color=ORANGE
                run_time=2.1,                       # Parameter **kwargs(run_time)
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

Was dieser Code tut: drei Segmente nacheinander.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` lässt das blaue Quadrat aus der Mitte des Frames (einer Koordinate als Ursprung) mit rotem Farbverlauf herauswachsen; anschließend lässt `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` das rote Dreieck aus dem grauen Punkt `anchor` (einem mobject als Ursprung, dessen Zentrum verwendet wird) herauswachsen.
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` lässt den grünen Kreis aus seinem eigenen Zentrum herauswachsen.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` lässt den orangen Balken aus der rechten Kante seiner Bounding-Box herauswachsen.

Zwischen den Segmenten blenden Beschriftung und Objekt gemeinsam aus, damit der Frame sauber bleibt.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> Hinweis:
>
> - `point_color=None` (der Standardwert) ist genau dasselbe wie das Weglassen; beides behält die eigene Farbe des Objekts bei. Wenn Sie den Effekt „Ursprung neu eingefärbt“ möchten, geben Sie eine explizite Farbe an.
> - Wenn `point` ein mobject ist, wird dessen **Zentrum** verwendet; übergeben Sie daher keines, das noch nicht positioniert wurde.

---

Siehe auch: [Arrows and Spin-In Growth](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Emphasis and Flashing](../Hervorhebung-und-Highlights/01-Indicate-und-Flash-Indicate-Flash-Blink.md) · [Transform Core](../Transformationen/01-Transform-Kern-A-in-B-umwandeln.md)
