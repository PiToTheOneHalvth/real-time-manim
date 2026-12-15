# Transform-Kern: A in B umwandeln

Es gibt drei zentrale Möglichkeiten, ein Objekt in ein anderes zu interpolieren:

- der Morph des gesamten Objekts `Transform`
- der Übergabe-Morph `ReplacementTransform`
- der `MoveToTarget` nach dem Motto „zuerst das Ziel ändern, dann abspielen“

Für die Varianten, die kein Ziel von Hand schreiben, siehe [Methoden- und funktionsgesteuerte Transformationen](02-Methoden-und-funktionsgesteuerte-Transformationen.md).

## Parameter

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

**Interpoliert** die Punktmenge von `mobject` in `target_mobject` (füllt die Punktanzahl / Submobjects bei Bedarf automatisch auf). Wenn es endet, bleibt `mobject` in der Szene und sieht bereits wie das Ziel aus; `target_mobject` wird standardmäßig nicht zur Szene hinzugefügt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Quellobjekt, das gemorpht wird (an Ort und Stelle geändert) |
| `target_mobject` | `Mobject` | — (**erforderlich, kein Standardwert**) | das Morph-Ziel. RTMs eigenes `Transform` **muss explizit übergeben werden** (es gibt keinen `=None`-Standardwert) |
| `path_func` | `Callable \| None` | `None` | eine benutzerdefinierte Pfadfunktion `(start_pts, end_pts, alpha) -> pts`, siehe `manim.utils.paths` |
| `path_arc` | `float` | `0` | Bogenwinkel (Radiant); `>0` ist gegen den Uhrzeigersinn |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | Rotationsachse des Bogens (wird in 3D verwendet); wenn `None`, wird sie intern als `[0,0,1]` behandelt |
| `path_arc_centers` | `Point3DLike \| None` | `None` | Bogenzentren; wenn angegeben und `path_func` nicht, wird automatisch ein `path_along_circles`-Pfad erzeugt |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: wenn abgeschlossen, `mobject` gegen `target_mobject` austauschen (das Ziel bleibt in der Szene) |
| `**kwargs` | … | — | gemeinsame `Animation`-Parameter (`run_time`, `rate_func`…) |

> **Rückgabe**: eine `Transform`-Instanz (Unterklasse von `Transform(Animation)`).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

Derselbe Morph wie `Transform`, aber mit fest auf `True` gesetztem `replace_mobject_with_target_in_scene`: **wenn er endet, verschwindet das Quellobjekt und das Ziel übernimmt die Szene**. Die erste Wahl für Formelherleitungen / Konzeptersetzungen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Quellobjekt des Morphs |
| `target_mobject` | `Mobject` | — (erforderlich) | das Morph-Ziel; es bleibt in der Szene, wenn abgeschlossen |
| `**kwargs` | … | — | alle werden an `Transform` weitergegeben (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — eine explizite Angabe überschreibt den Standardwert `True` — und die gemeinsamen `Animation`-Parameter) |

> **Rückgabe**: eine `ReplacementTransform`-Instanz (Unterklasse von `ReplacementTransform(Transform)`).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

Morft `mobject` in `mobject.target` — die Kopie, die nach `generate_target` von Hand geändert wurde; die `.animate`-Syntax ist syntaktischer Zucker dafür.

**Beide Versionen schlagen fehl, wenn `target` fehlt, aber sie schlagen unterschiedlich fehl**:

- Die ManimCE-Version löst während der Konstruktion einen `ValueError` aus.
- RTMs eigene Version testet `hasattr(mobject, "target")`, und `Mobject` **wird mit einem `.target`-Attribut ausgeliefert, dessen Wert `None` ist**. Wenn `generate_target` nicht aufgerufen wurde, liest es `None` zurück, sodass die Konstruktion nicht fehlschlägt — aber `begin` löst `AttributeError: 'NoneType' object has no attribute 'copy'` aus.

**Rufen Sie `generate_target` vor dem Abspielen auf**, dann sind beide Versionen stabil.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | Sie müssen zuerst `generate_target()` aufrufen und `mobject.target` einrichten |
| `**kwargs` | … | — | leitet die gemeinsamen `Transform`- / `Animation`-Parameter weiter |

> **Rückgabe**: eine `MoveToTarget`-Instanz (Unterklasse von `MoveToTarget(Transform)`).

## Beispiele

#### Beispiel: Transform / ReplacementTransform / MoveToTarget

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): je ein Abschnitt für den `path_arc`-Bogenpfad von `Transform` und eine benutzerdefinierte `path_func`, für `ReplacementTransform` mit „Quelle verschwindet, Ziel übernimmt“ und für den `MoveToTarget`-`generate_target()`-Ablauf. Quelle und Ziel unterscheiden sich in Form / Position / Farbe, sodass genau sichtbar ist, was sich bei jedem Schritt ändert.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: jeder dokumentierte Parameter explizit übergeben; Quelle und Ziel unterscheiden sich in Form / Position / Farbe ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # Punktmengen-Interpolation plus ein Bogenpfad
            Transform(sq, circ,                                     # Parameter mobject / target_mobject ✓
                      path_func=None,                               # Parameter path_func=None ✓ (der nächste Schritt setzt eine benutzerdefinierte Funktion ein)
                      path_arc=PI / 2,                              # Parameter path_arc ✓ (Nicht-Standardwert 0: folgt einem 90°-Bogen)
                      path_arc_axis=OUT,                            # Parameter path_arc_axis ✓ (in 2D immer die z-Achse)
                      path_arc_centers=None,                        # Parameter path_arc_centers ✓ (siehe „Nicht demonstriert“)
                      replace_mobject_with_target_in_scene=False,   # Parameter ✓ (Standard; wenn abgeschlossen, bleibt die Quelle in der Szene)
                      run_time=2.4),                                # Parameter run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. path_func von Transform: ein benutzerdefinierter Interpolationspfad ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # die interpolierten Punkte verlaufen entlang des benutzerdefinierten Pfads nach oben und kommen dann wieder herunter
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: wenn abgeschlossen, verschwindet die Quelle und das Ziel übernimmt die Szene ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # das Quellobjekt zuerst in die Szene legen
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: zuerst generate_target() aufrufen, um .target einzurichten, dann abspielen ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # Parameter mobject.target ✓ (zuerst den Zielzustand einrichten)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: vier Abschnitte.

- Der erste Abschnitt morpht ein blaues Quadrat entlang eines 90°-Bogens in einen grünen Kreis (`path_arc=PI/2`; Form / Position / Farbe ändern sich alle, und wenn er endet, bleibt das Quadrat an Ort und Stelle und hat die Form des Kreises).
- Der zweite Abschnitt setzt die benutzerdefinierte `path_func=arc_up` ein: Während das Quadrat zum Dreieck wird, verläuft jeder interpolierte Punkt bogenförmig nach oben und dann wieder nach unten.
- Der dritte Abschnitt verwendet `ReplacementTransform`, um den Text `left` auf der linken Seite in den Text `right` auf der rechten Seite umzuwandeln — die Quelle verschwindet einfach und das Ziel übernimmt.
- Der vierte Abschnitt ruft `generate_target()` auf, um den Zielzustand einzurichten (drei Einheiten nach rechts verschieben, um Faktor 1,6 skalieren, grün füllen), und spielt dann `MoveToTarget` in einem Durchgang ab.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> Hinweis: Im Beispiel werden `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` aus `real_time_manim.vulkan_bind` importiert — RTM hat eine eigene Implementierung dieser Kern-Transformationsgruppe; `FadeIn` / `FadeOut` / `Create` und `Wait` (die RTM-Version) stammen ebenfalls aus `vulkan_bind`, während gewöhnliche Animationsklassen aus `real_time_manim` kommen.
>
> - Wenn `Transform` endet, ist das Quellobjekt noch in der Szene, nur sieht es jetzt wie das Ziel aus.
> - Um den Effekt „austauschen“ zu erhalten, übergeben Sie entweder `replace_mobject_with_target_in_scene=True` explizit oder verwenden Sie einfach direkt `ReplacementTransform`.

Siehe auch: [Methoden- und funktionsgesteuerte Transformationen](02-Methoden-und-funktionsgesteuerte-Transformationen.md) · [Austausch- / Kopier-Transformationen](04-Tauschen-Kopieren-von-Transformationen.md) · [Ausblend- / Einblend-Transformationen](05-Fade-out-Fade-in-Transformationen.md)
