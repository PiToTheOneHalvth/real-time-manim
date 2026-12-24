# Hilfslinien und Liniendiagramme

Methoden auf `Axes` für die „Graph ablesen“-Annotation und für „Liniendiagramme aus diskreten Daten“: das Hinzufügen horizontaler und vertikaler Hilfslinien zu einer Kurve/einem Punkt (`get_vertical_line` usw.) sowie das Zeichnen eines Liniendiagramms aus diskreten Datenpunkten (`plot_line_graph`).

## Methoden

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

Zeichnet eine Hilfslinie von der x-Achse bzw. y-Achse zu einem Szenenpunkt (standardmäßig eine `DashedLine`); die gebräuchlichste Annotation beim „Graph ablesen“; `get_lines_to_point` liefert sowohl die horizontale als auch die vertikale Linie auf einmal.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | erforderlich | der Zielpunkt (üblicherweise aus `ax.c2p(...)`) |
| `**kwargs` | — | — | wird an `get_line_from_axis_to_point` weitergegeben: `line_func` (z. B. `Line`), `line_config` (z. B. `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **Rückgabe**: `Line` / `VGroup` (an `play` übergeben oder mit `add` zur Szene hinzufügen).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

Die allgemeine Version hinter den beiden obigen Methoden: zeichnet eine Linie von Achse Nummer `index` zum `point`, mit anpassbarer Linienklasse.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `index` | `int` | erforderlich | `0`=x-Achse, `1`=y-Achse |
| `point` | `Point3DLike` | erforderlich | Zielpunkt |
| `line_func` | `type[Line]` | `DashedLine` | Linienklasse, z. B. `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | an `line_func` übergebene Parameter |
| `color` | `ParsableManimColor \| None` | Standardfarbe des mobjects | Linienfarbe |
| `stroke_width` | `float` | `2` | Konturstärke |

> **Rückgabe**: `Line`.

#### Beispiel: eine vertikale gestrichelte Linie / beide Linien / die allgemeine Version mit gewählter Linienklasse

Drei Arten von Hilfslinien nacheinander auf demselben Koordinatensystem: eine blaue vertikale gestrichelte Linie von der x-Achse zu einem Punkt, ein graues Paar aus horizontaler und vertikaler Linie sowie eine grüne **durchgezogene** Linie von der y-Achse zu einem Punkt (die allgemeine Version mit `line_func=Line`).

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel hinschreiben

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # ein Koordinatensystem mit Achsenbeschriftungen
        p = ax.c2p(2, 1.5)   # Zielpunkt: Datenkoordinaten (2, 1.5)
        dot = Dot(p, color=RED)   # der Punkt am Zielpunkt
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": eine vertikale gestrichelte Linie von der x-Achse zum Punkt
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": sowohl eine horizontale als auch eine vertikale Hilfslinie
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": die allgemeine Version mit gewählter Linienklasse
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # eine durchgezogene Linie von der y-Achse (index=1) zum Punkt ziehen
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung der Methode
        win.play(Create(ax), run_time=1.5)   # das Koordinatensystem zeichnen
        win.play(FadeIn(lab), run_time=0.8)   # die Beschriftung blendet ein
        win.play(FadeIn(dot), run_time=0.8)   # der Zielpunkt blendet ein
        win.play(Create(vline), run_time=1.2)   # die blaue vertikale gestrichelte Linie wächst von der x-Achse zum Punkt
        win.play(Create(both), run_time=1.2)   # die grauen horizontalen und vertikalen Hilfslinien
        win.play(Create(solid), run_time=1.2)   # die grüne durchgezogene Linie verbindet die y-Achse mit dem Punkt
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Ein roter Punkt wird an der Datenkoordinate (2, 1.5) fixiert, und `get_vertical_line` lässt eine gestrichelte Linie von der **x-Achse** nach oben wachsen; `get_lines_to_point` liefert in einem Durchgang eine horizontale und eine vertikale Linie bei (-3, -1); schließlich zieht die allgemeine Version `get_line_from_axis_to_point(1, ...)` eine **durchgezogene** Linie (`line_func=Line`) von der **y-Achse** (`index=1`) zu (3, -2). Die Ergebnisse aller drei Methoden sind gewöhnliche Objekte aus der `Line`-Familie, die `Create` direkt zeichnen kann.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Ankerpunkt einer Hilfslinie ist ein **Szenenpunkt**, keine Datenkoordinate: zuerst `ax.c2p(...)` aufrufen und das Ergebnis dann übergeben.
> - `get_vertical_line` startet immer an der x-Achse; um an der y-Achse zu starten, die allgemeine Version mit `index=1` verwenden.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

Zeichnet ein Liniendiagramm aus **diskreten Datenpunkten** (keine Funktionsabtastung): jeder Punkt wird mit `c2p` umgerechnet und dann durch gerade Segmente verbunden, und standardmäßig wird an jedem Scheitelpunkt ein `Dot` platziert. Gibt ein `VDict` zurück; die Polylinie ist `line_graph["line_graph"]` und die Punkte sind `line_graph["vertex_dots"]`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | erforderlich | x-Daten |
| `y_values` | `Iterable[float]` | erforderlich | y-Daten (müssen dieselbe Länge wie x haben) |
| `z_values` | `Iterable[float] \| None` | `None` (alle 0) | 3D-Daten |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | Farbe der Polylinie |
| `add_vertex_dots` | `bool` | `True` | ob die Scheitelpunkt-Punkte gezeichnet werden |
| `vertex_dot_radius` | `float` | `0.08` | Radius der Punkte |
| `vertex_dot_style` | `dict \| None` | `None` | an `Dot` übergebener Stil |
| `**kwargs` | — | — | wird an das `VGroup` der Polylinie übergeben (z. B. `stroke_width=4`) |

> **Rückgabe**: ein `VDict` (Schlüssel `"line_graph"` Polylinie, `"vertex_dots"` Punkte).

#### Beispiel: ein diskretes Liniendiagramm mit `plot_line_graph`

Vier diskrete Datenpunkte werden zu einer goldenen Polylinie (Konturstärke 4) verbunden, anschließend blenden die Scheitelpunkt-Punkte ein – die „Ecke“ zwischen den beiden Segmenten ist der Datenpunkt selbst.

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel hinschreiben

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # ein Koordinatensystem im ersten Quadranten
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": verbindet diskrete Datenpunkte (keine Funktionsabtastung)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # Parameter "line_color"/"stroke_width": Farbe und Konturstärke der Polylinie
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung der Parameter
        win.play(Create(ax), run_time=1.3)   # das Koordinatensystem zeichnen
        win.play(FadeIn(lab), run_time=0.8)   # die Beschriftung blendet ein
        win.play(Create(lg["line_graph"]), run_time=1.7)   # die Polylinie selbst (der Schlüssel "line_graph" des zurückgegebenen VDict)
        win.play(FadeIn(lg["vertex_dots"]), run_time=1.0)   # die Scheitelpunkt-Punkte (der Schlüssel "vertex_dots")
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `plot_line_graph` nimmt die vier Datenpunkte `(0,1) (1.5,3) (2.8,4) (4,2.5)`, rechnet jeden mit `c2p` um und verbindet sie durch gerade Segmente – es zeichnet eine **diskrete Polylinie** und interpoliert nicht zwischen den Punkten, sodass die „Ecken“ die Datenpunkte selbst sind. Der Rückgabewert ist ein `VDict`: die Polylinie entnimmt man `lg["line_graph"]` und die Scheitelpunkt-Punkte `lg["vertex_dots"]`, und beide können getrennt animiert werden (im Beispiel wird zuerst die Linie gezeichnet und danach leuchten die Punkte auf).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> Hinweis: `x_values`/`y_values` müssen dieselbe Länge haben (intern `zip(strict=True)`, eine Abweichung löst `ValueError` aus); für eine glatte Kurve stattdessen [`ax.plot`](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md) verwenden.

---

Siehe auch: [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Koordinatenumrechnung](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md) · [Diagramm-Beschriftungen und Hilfslinien](05b-Kurvenbeschriftungen-und-Hilfslinien.md)
