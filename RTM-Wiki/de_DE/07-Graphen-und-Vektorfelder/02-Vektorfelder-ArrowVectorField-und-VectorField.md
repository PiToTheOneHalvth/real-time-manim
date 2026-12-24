# Vektorfelder: ArrowVectorField und VectorField

Alle drei erben von `VectorField`: Man übergibt eine `func(point) -> vector`, und die Klasse kümmert sich um die Färbung, erzeugt die sichtbaren Elemente und schiebt Mobjects entlang des Feldes.

Die Modulkonstante `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` ist die Standardpalette für den „Farbverlauf nach Betrag“; sie wird nicht auf oberster Ebene exportiert, daher importiert man sie mit `from manim.mobject.vector_field import ...`.

RTM hat keinen eigenen Renderer für Vektorfelder; das Rendering läuft über den generischen Vektor-Fallback. Im Test funktionieren das Pfeilgitter, ein RK4-Schritt, der kontinuierliche Updater-Fluss und die Drift von Submobject-Gruppen (siehe die Beispiele unten).

## ArrowVectorField — ein Vektorfeld mit einem Pfeilgitter darstellen

### class ArrowVectorField (RTM-Rendering über den generischen Vektor-Fallback)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

Sampelt `func` auf einem regelmäßigen Gitter und zeichnet ein ganzes Feld von `Vector`-Pfeilen; standardmäßig **verläuft die Pfeilfarbe über `colors` nach dem Betrag** (ist `color` angegeben, ist das gesamte Feld einfarbig), und die Längen werden mit `length_func` komprimiert, damit sie nicht zu lang werden. **Gibt** ein `ArrowVectorField` zurück (eine `VGroup`, die direkt per `self.add` hinzugefügt werden kann).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | erforderlich | Feldfunktion: Position → Vektor |
| `color` | `ParsableManimColor \| None` | `None` | falls gesetzt, ist das gesamte Feld einfarbig und die positionsbasierte Färbung ist aus |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | Abbildung Vektor → Skalar; standardmäßig `np.linalg.norm` (Betrag) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | Bereich der Skalare, die auf die erste/letzte Farbverlaufsfarbe abgebildet werden |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | Liste der Farbverlaufsfarben |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]`; standardmäßig die Frame-Ausdehnung, wobei `step` standardmäßig 0.5 ist |
| `three_dimensions` | `bool` | `False` | 3D-Sampling; wird automatisch `True`, wenn `z_range` angegeben ist |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | tatsächlicher Betrag → angezeigte Länge (standardmäßig sättigende Kompression) |
| `opacity` | `float` | `1.0` | Deckkraft der Pfeile |
| `vector_config` | `dict \| None` | `None` | wird an den `Vector`-Konstruktor übergeben (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | wird an `VectorField` weitergegeben |

Weitere öffentliche Methode ⚪: `get_vector(point)` — baut einen einzelnen Pfeil aus der Feldfunktion und der Färbung (wird normalerweise automatisch aufgerufen).

#### Beispiel: Konstruktorparameter von ArrowVectorField

Dasselbe Feld zweimal gerendert. Das erste Segment verwendet die Standardfärbung und die Standard-Längenfunktion und lässt die Farbe nach dem Betrag von Blau→Grün→Gelb→Rot verlaufen; das zweite verwendet `color=RED` für eine einzige Farbe, `length_func=lambda x: x/3` für eine konstante lineare Länge und `vector_config={"stroke_width": 2}` für dünnere Schäfte.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False verwendet die Standardfärbung und die Standard-Längenfunktion; True wechselt zu einer einzigen Farbe + linearer Länge

    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # zeigt die aktuellen Konstruktorparameter
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # Feldfunktion: Position -> Vektor
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # Parameter "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # Sampling-Gitter
                color=RED,                              # Parameter "color": gesamtes Feld einfarbig
                length_func=lambda x: x / 3,            # Parameter "length_func": konstante lineare Länge
                vector_config={"stroke_width": 2},      # Parameter "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # Parameter "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # Sampling-Gitter
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # das gesamte Pfeilfeld blendet ein
        win.play(Wait(1.6))   # 1.6 s warten
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er baut mit `sin/cos` eine Feldfunktion Position→Vektor und sampelt auf einem Gitter über `x∈[-4,4]`, `y∈[-2.5,2.5]` alle 1 Einheit einen Pfeil; `vf.shift(DOWN * 0.75)` verschiebt das gesamte Feld nach unten, sodass die obere Pfeilreihe einen Abstand unter der Kopfzeilen-Beschriftung lässt.

Das erste Segment nutzt das Standardverhalten des Konstruktors: Die Pfeile verlaufen nach dem Betrag von Blau-Grün-Gelb-Rot, und die Längen werden durch Sigmoid komprimiert.

Das zweite Segment tauscht drei Parameter auf einmal:

- das gesamte Feld ist rot;
- die Länge wird linear zu `x/3`, sodass Pfeile mit größerem Betrag deutlich länger sind;
- die Schäfte werden auf Breite 2 verdünnt.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> Hinweis:
>
> - `color` und `colors` / `color_scheme` schließen sich in der Wirkung aus: Sobald `color` gesetzt ist, ist das gesamte Feld einfarbig; um den positionsbasierten Farbverlauf zurückzubekommen, lässt man `color` als `None`.
> - `length_func` erhält den **normalisierten Betrag**, und sein Rückgabewert wird direkt als Pfeillänge verwendet; übergibt man ihm eine konstante Funktion, werden Pfeile gleicher Länge gezeichnet.

## VectorField — Basisklasse für Vektorfelder (zeichnet nichts, liefert nur die Bewegungsregeln)

### class VectorField (RTM-Rendering über den generischen Vektor-Fallback)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

Die gemeinsame Basisklasse von `ArrowVectorField` und `StreamLines`; sie erzeugt selbst keine sichtbaren Elemente. Sie stellt die gesamte Methodensammlung zum „Bewegen eines Mobjects entlang des Feldes“ sowie den Mechanismus der positionsbasierten Färbung bereit; die Parameter sind dieselben wie in der Tabelle oben (keine gitterbezogenen Parameter).

### Öffentliche Methoden

| Signatur | Häufigkeit | Wirkung |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | schiebt `mob` mit RK4 einen Schritt entlang des Feldes; ein größeres `dt` bewegt weiter, ein größeres `substeps` ist genauer; `pointwise=True` schiebt Punkt für Punkt (was verzerrt) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | gibt einen Updater zurück; übergibt man ihn an `mob.add_updater(...)`, fließt das Mobject kontinuierlich entlang des Feldes |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | schiebt jedes der eigenen Submobjects einen Schritt |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | hängt einen Updater an, damit alle Submobjects fließen; ein erneuter Aufruf ersetzt den alten Updater |
| `stop_submobject_movement() -> VectorField` | 🟡 | stoppt den vorherigen Updater |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | statischer Helfer: gibt `lambda p: func(p - shift_vector)` zurück und verschiebt den Definitionsbereich der Feldfunktion |
| `scale_func(func, scalar) -> Callable` | 🟡 | statischer Helfer: gibt `lambda p: func(p * scalar)` zurück und skaliert den Definitionsbereich der Feldfunktion |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | wandelt die Ankerpunkte des Feldes in das angegebene Koordinatensystem um (**nur einmal aufrufen**; transformiert an Ort und Stelle) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | erzeugt eine positionsgefärbte Bitmap (`StreamLines` nutzt sie intern zur Färbung); bei einem einfarbigen Feld wird ein Fehler ausgelöst |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | eine vektorisierte Gradientenfunktion „Skalar-Array → RGBA-Array“ (wird vom OpenGL-Renderer verwendet) |

### nudge / get_nudge_updater — Ein-Schritt-Schieben und kontinuierlicher Fluss

`vf.nudge(dot, dt=1, substeps=20)` schiebt den roten Punkt mit RK4 einen großen Schritt entlang des Feldes (**er landet sofort an Ort und Stelle**, es entsteht keine Animation — kombiniert man es mit einer `Line`-Anmerkung, wird die Verschiebung sichtbar); nachdem `dot.add_updater(vf.get_nudge_updater(speed=1))` auf einen kontinuierlichen Updater umschaltet, fließt der rote Punkt weiter entlang der Feldlinien.

#### Beispiel: ein Schritt per nudge und kontinuierlicher Updater

Ein halbtransparentes Feld als Hintergrund; der rote Punkt wird zunächst mit einem RK4-Schritt an eine neue Position geschoben (eine orange Linie markiert die Verschiebung dieses Schritts), dann wird `get_nudge_updater` angehängt, damit er 2 Sekunden lang entlang des Feldes fließt, und schließlich stoppt `clear_updaters` ihn.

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
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # zweizeiliges Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # Feldfunktion
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # ein halbtransparentes Feld als Hintergrund
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # Feld und roter Punkt blenden ein
        start = dot.get_center().copy()   # merkt sich den Startpunkt
        vf.nudge(dot, dt=1, substeps=20)   # Parameter "dt" / "substeps": ein großer RK4-Schritt (sofort, ohne Animation)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # zeichnet die Verschiebung dieses Schritts
        win.play(Create(step), run_time=0.9)   # die orange Strecke markiert die Ein-Schritt-Verschiebung
        win.play(Wait(0.8))   # 0.8 s warten
        dot.add_updater(vf.get_nudge_updater(speed=1))   # Parameter "speed": Wechsel zu kontinuierlichem Fluss entlang des Feldes
        win.play(Wait(2.0))   # der rote Punkt fließt 2 Sekunden lang entlang des Feldes
        dot.clear_updaters()   # löst den Updater; der Punkt bleibt stehen
        win.play(Wait(1.6))   # 1.6 s warten
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Ein Pfeilgitter mit `opacity=0.4` als Hintergrund, mit `y_range=[-3.3, 0.7, 0.8]` nach unten verschoben, um Platz für die drei Kopfzeilen zu lassen; der rote Punkt sitzt bei `[1.5, -2.2]`, wo die Pfeile beständig nach oben-links zeigen, sodass der Fluss leicht zu verfolgen ist.

`vf.nudge(dot, dt=1, substeps=20)` ist **einmalig**: Der Punkt springt entlang der Pfeile direkt an die neue Position oben-links, daher wird manuell eine orange Strecke vom Startpunkt aus gezeichnet, um die Verschiebung dieses Schritts zu markieren.

Anschließend schaltet `add_updater(vf.get_nudge_updater(speed=1))` in den kontinuierlichen Modus; der rote Punkt strömt weiter nach oben-links entlang derselben Feldlinien (passend zur Pfeilrichtung und nie aus dem Frame laufend), und ein einziger `clear_updaters()`-Aufruf friert ihn ein.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> Hinweis:
>
> - `nudge` selbst **erzeugt keine Animation** (der Punkt teleportiert); möchte man den Vorgang sichtbar machen, fügt man eine eigene `Line`-Anmerkung hinzu oder wechselt zu einem Updater.
> - Bei `substeps=1` degeneriert RK4 zu einem einzigen Sample; ein großes `dt` schießt leicht über, daher verwendet man in Animationen üblicherweise `dt=1, substeps=20`, einen „großen schnellen Schub“.
> - Sobald der kontinuierliche Updater angehängt ist, **bewegt sich der Punkt so lange, wie der Frame weiter gerendert wird** — denke immer an `clear_updaters()`.

### start_submobject_movement / stop_submobject_movement — Drift der Gruppe

Ruft man `start_submobject_movement(speed=...)` auf einem `ArrowVectorField` als Ganzes auf (`StreamLines` verhält sich identisch), driftet jeder seiner Pfeile individuell entlang des Feldes; `stop_submobject_movement()` friert sie an ihren aktuellen Positionen ein. Das Beispiel verschiebt das Feld nach unten und verwendet `speed=0.6`, sodass die Drift unter den Beschriftungen und innerhalb des Frames bleibt.

#### Beispiel: Drift einer Submobject-Gruppe

Ein etwas dünner besetztes grünes Pfeilgitter (`y_range=[-2.6, 0.4, 1.0]`, als Ganzes nach unten verschoben): Nach `start_submobject_movement(speed=0.6)` driften alle Pfeile 2 Sekunden lang gemeinsam entlang des Feldes, dann friert `stop_submobject_movement()` sie ein.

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
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # Feldfunktion
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # ein etwas dünner besetztes grünes Pfeilgitter
        win.play(FadeIn(vf), run_time=1.0)   # das gesamte Pfeilfeld blendet ein
        vf.start_submobject_movement(speed=0.6)   # Parameter "speed": alle Pfeile driften gemeinsam entlang des Feldes
        win.play(Wait(2.0))   # 2 Sekunden driften
        vf.stop_submobject_movement()   # an der aktuellen Position stoppen
        win.play(Wait(2.8))   # 1.6 s warten
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er vergrößert den Gitterschritt auf 1.5 und färbt das gesamte Feld grün, was ein dünn besetztes Pfeilfeld ergibt. `start_submobject_movement(speed=0.6)` hängt einen feldfolgenden Updater an **jeden Pfeil**, sodass das gesamte Feld über 2 Sekunden wie vom Wind bewegt gemeinsam driftet, und ein einziger Aufruf von `stop_submobject_movement()` friert alle ein.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> Hinweis:
>
> - Diese Methode bewegt die Submobjects des Feldobjekts selbst (jeweils `Vector`); sie lässt **nicht** ein beliebiges Mobject mitfolgen — um etwas anderes zu schieben, verwendet man `nudge` / `get_nudge_updater`.
> - Ein erneuter Aufruf ersetzt den alten Updater; gestoppt werden kann sie nur mit `stop_submobject_movement()`, und `clear_updaters()` hat keine Wirkung darauf.

---

Siehe auch: [StreamLines](02b-StreamLines.md) · [Graph und DiGraph](01-Graphentheorie-Graph-und-DiGraph.md) · [Graph-Bearbeitung und -Layout](01b-Graph-Bearbeitung-und-Layout-Transformationen.md)
