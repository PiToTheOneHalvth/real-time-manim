# Gitter und die komplexe Ebene (NumberPlane / ComplexPlane)

Ein Hintergrundgitter über `Axes` zu legen ergibt das gebräuchlichste „Canvas“-Koordinatensystem: `NumberPlane` liefert das Millimeterpapier, und `ComplexPlane` ist dessen Version für komplexe Zahlen (die y-Achsen-Beschriftungen tragen ein `i`). `c2p`/`n2p`/`plot`/`add_coordinates` funktionieren bei beiden; zu den Parametern siehe [2D-Koordinatensysteme](02-Zweidimensionales-Koordinatensystem-Axes.md).

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

Standardmäßig keine Tick-Beschriftungen und keine Pfeilspitzen; die Achsenbeschriftungen zeigen nach unten rechts; `c2p`/`plot`/`add_coordinates` werden alle von `Axes` geerbt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, Schrittweite 1 | wie bei `Axes`; der Standardwert verwendet die **ungerundeten** Frame-Radien |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 Dateneinheit = 1 Manim-Einheit (das Gitter füllt den Bildschirm) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | Stil der Hauptgitterlinien (`stroke_color`/`stroke_width`/`stroke_opacity` sind alle anpassbar) |
| `faded_line_style` | `dict \| None` | der Hauptstil mit halbierten Zahlenwerten | Stil der verblassten Unterteilungslinien |
| `faded_line_ratio` | `int` | `1` | Unterteilungsdichte: `2` → 4 Teile pro Zelle, `3` → 9 Teile, `0` zeichnet keine verblassten Linien |
| `make_smooth_after_applying_functions` | `bool` | `True` | derzeit ohne Wirkung, Standardwert beibehalten |
| `**kwargs` | — | — | werden an `Axes` durchgereicht (`axis_config`, `y_axis_config`, `tips`…) |

> **Rückgabe**: eine `NumberPlane`-Instanz. Nach der Konstruktion lassen sich `background_lines` und `faded_lines` (beide `VGroup`) separat entnehmen.

#### Beispiel: `background_line_style` / `faded_line_ratio` Gitter-Canvas

Die Hauptgitterlinien werden zu halbtransparenten, dicken türkisfarbenen Linien (`stroke_opacity=0.6`, `stroke_width=4`), und `faded_line_ratio=2` unterteilt jede Zelle erneut in 2×2 verblasste Linien, sodass der gesamte Bildschirm ein gleichmäßig unterteiltes Blatt Millimeterpapier ist.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die Manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # Parameter „background_line_style“: Stil der Hauptgitterlinien
            faded_line_ratio=2,   # Parameter „faded_line_ratio“: jede Zelle in 2x2 verblasste Linien unterteilen
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Zusammenfassungsbeschriftung der Parameter
        win.play(Create(plane), run_time=2.0)   # das Hauptgitter + die verblassten Unterteilungslinien zeichnen
        win.play(FadeIn(lab), run_time=0.8)   # die Zusammenfassungsbeschriftung blendet ein
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `NumberPlane()` ohne übergebene Bereiche ist „das standardmäßige, den Bildschirm füllende Blatt Millimeterpapier“; `background_line_style` ändert nur Farbe/Breite/Deckkraft des Hauptgitters, und `faded_line_ratio` steuert die Unterteilungsdichte jeder Zelle (bei `0` wird nur das Hauptgitter gezeichnet). `Create` zeichnet das Hauptgitter und die verblassten Linien zusammen und in der richtigen Reihenfolge.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> Hinweis: Bei `NumberPlane` ist `x_length=None` der Standard (1 Dateneinheit = 1 Manim-Einheit), daher ändert eine Änderung von `x_range` direkt die Dichte des Gitters; um die Proportionen auf dem Bildschirm festzulegen, `x_length`/`y_length` explizit übergeben, genau wie bei `Axes`.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

Ein für komplexe Zahlen angepasstes `NumberPlane`: Die y-Achsen-Beschriftungen tragen automatisch ein `i` (`1i, 2i, -1i…`), und alle Parameter werden von `NumberPlane` geerbt (`x_range`, `y_range`, `background_line_style`…).

| Methode | Signatur | Beschreibung |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → Szenenpunkt; eine komplexe Zahl verortet den Punkt direkt |
| `point_to_number` / `p2n` | `(point) -> complex` | Szenenpunkt → komplexe Zahl (die Umkehrung von `n2p`) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | erzeugt standardmäßig reelle Beschriftungen auf der x-Achse und `1i, 2i…` auf der y-Achse |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | fügt Koordinatenbeschriftungen hinzu; mit `[2, 1j, -3, -2j]` anpassen |

#### Beispiel: eine komplexe Zahl mit `n2p` platzieren + einen Vektor mit `get_vector`

Auf einer blauen komplexen Ebene: Ein gelber Punkt wird direkt mit `n2p(2+1j)` platziert und mit einer `MathTex`-Beschriftung kombiniert; ein grüner Pfeil verläuft mit `get_vector([1, -2])` vom Ursprung nach `1-2i`.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die Manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # Bereichs-/Schrittparameter sind dieselben wie bei NumberPlane
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # die Gitterlinien auf Blautöne umstellen
        ).add_coordinates()   # die y-Achsen-Beschriftungen tragen automatisch ein i (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # „n2p“: die komplexe Zahl 2+i direkt in einen Szenenpunkt umwandeln
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # Beschriftung der komplexen Zahl
        vec = cplane.get_vector([1, -2], color=GREEN)   # „get_vector“: ein Pfeil vom Ursprung nach (1,-2)
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Zusammenfassungsbeschriftung der Methode
        win.play(Create(cplane), run_time=1.7)   # die komplexe Ebene zeichnen (einschließlich der i-Beschriftungen)
        win.play(FadeIn(lab), run_time=0.8)   # die Zusammenfassungsbeschriftung blendet ein
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # der gelbe Punkt und die Beschriftung „2+i“ erscheinen
        win.play(GrowArrow(vec), run_time=1.2)   # der grüne Pfeil wächst aus dem Ursprung heraus
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `ComplexPlane` ist lediglich ein `NumberPlane` mit Komplexzahl-Semantik. Nach `add_coordinates()` werden die y-Achsen-Beschriftungen zu `1i/2i`; `n2p(2+1j)` wandelt die komplexe Zahl direkt in Szenenkoordinaten für den gelben Punkt um; `get_vector([1, -2])` zieht einen Pfeil vom Ursprung nach `1-2i` (die Koordinaten werden in x/y-Reihenfolge übergeben).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> Hinweis:
>
> - `get_vector` erwartet eine **x/y-Zahlenfolge** `[1, -2]`, keine komplexe Zahl; für eine komplexe Zahl zuerst `n2p` aufrufen und den Pfeil dann von Hand zeichnen.
> - Die `i`-Beschriftungen auf der y-Achse laufen über `MathTex`; die Schriftart hängt von der RTM/CE-Satz-Engine ab und ist ein normaler Unterschied.

## NumberPlane.get_vector (nur Tabelle)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `coords` | Sequenz | erforderlich | Datenkoordinaten (x, y-Reihenfolge); gibt einen `Arrow` vom **Ursprung** zu diesem Punkt zurück (`buff=0`) |
| `**kwargs` | — | — | wird an `Arrow` durchgereicht (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **Rückgabe**: ein `Arrow`; ein Beispiel findet sich im Abschnitt ComplexPlane oben (`GrowArrow` lässt ihn wachsen).

## NumberPlane.prepare_for_nonlinear_transform (nur Tabelle)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | Mindestanzahl der Bézier-Segmente, die in jeden Pfad eingefügt werden, damit spätere nichtlineare Animationen wie `ApplyFunction` flüssig ablaufen; einmal vor der Deformationsanimation aufrufen |

---

Siehe auch: [2D-Koordinatensysteme](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Koordinatenumrechnung](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md) · [Polare und 3D-Koordinatensysteme](07-Polar-und-3D-Koordinaten.md)
