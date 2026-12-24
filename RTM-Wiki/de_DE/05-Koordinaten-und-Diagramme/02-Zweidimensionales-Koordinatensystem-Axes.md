# Zweidimensionales Koordinatensystem Axes

`Axes` ist ein rechtwinkliges Koordinatensystem, das aus zwei `NumberLine`s zusammengesetzt ist: `x_range`/`y_range` legen den Datenbereich fest, `x_length`/`y_length` die Länge auf dem Bildschirm. `c2p`/`p2c` übernehmen die Umrechnung, `plot` zeichnet Kurven und `get_area` berechnet Flächen (zur Umrechnung siehe [Koordinatenumrechnung](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md), zu Kurven siehe [05 Funktionsgraphen](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md)).

## Parameter

### Klasse Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` bestimmen **den Datenbereich und die Tick-Schrittweite**, während `x_length`/`y_length` die **physische Länge auf dem Bildschirm** bestimmen; zusammen legen sie den Maßstab fest (= `x_length / (x_max - x_min)`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; bei einem Tupel mit zwei Elementen wird `step=1` automatisch ergänzt; `step` beeinflusst nur die Dichte von Ticks/Beschriftungen, nicht den Maßstab |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | wie oben |
| `x_length` | `float \| None` | `None` → aus der Frame-Breite abgeleitet (ca. 12) | die Länge der x-Achse auf dem Bildschirm (Manim-Einheiten) |
| `y_length` | `float \| None` | `None` → aus der Frame-Höhe abgeleitet (ca. 6) | die Länge der y-Achse auf dem Bildschirm |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | gemeinsame Parameter, die an **beide** `NumberLine`s übergeben werden (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | gilt nur für die x-Achse, wird mit `axis_config` zusammengeführt (letzteres hat niedrigere Priorität) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | gilt nur für die y-Achse (standardmäßig um 90° gedreht) |
| `tips` | `bool` | `True` | ob beide Achsen einen Pfeil tragen |
| `**kwargs` | — | — | werden an `VGroup`/`CoordinateSystem` weitergegeben (`color`, `stroke_width`…) |

> **Rückgabe**: eine `Axes`-Instanz. Zentrale Semantik: Liegt 0 nicht in `[min, max]`, verschiebt sich das Koordinatensystem automatisch so, dass 0 (oder der nächstgelegene Endpunkt) in der Bildschirmmitte landet, und `c2p` bleibt korrekt. Häufige Attribute: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### Beispiel: grundlegende Konstruktion mit `x_range`/`length`/`tips`/`axis_config`

Bereich `[-4,4]×[-3,3]`, Bildschirm `8×5`, keine Pfeile an den Achsenenden, eine kleinere Schriftgröße auf den Achsen, dann Tick-Zahlen, Achsennamen und eine Parabel.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # Parameter "x_range"/"y_range": Datenbereich und Tick-Schrittweite
                  x_length=8, y_length=5,                   # Parameter "x_length"/"y_length": physische Länge auf dem Bildschirm
                  tips=False, axis_config={"font_size": 24})   # Parameter "tips": Pfeile an den Achsenenden; "axis_config": gemeinsame Parameter beider Achsen
        ax.add_coordinates()   # Tick-Zahlen an beide Achsen anhängen
        labels = ax.get_axis_labels("x", "y")   # die beiden Achsennamen x/y (müssen selbst zur Szene hinzugefügt werden)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # nebenbei eine Parabel zeichnen (Parameter siehe Seite 05)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung der Parameter
        win.play(Create(ax), run_time=1.7)   # das Koordinatensystem zeichnen (inklusive Tick-Zahlen)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # Achsennamen und Beschriftung blenden ein
        win.play(Create(curve), run_time=1.7)   # die Parabel zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird das Koordinatensystem aus „Datenbereich [-4,4]×[-3,3], Bildschirm 8×5“ aufgebaut, was den Maßstab festlegt (1 Manim-Einheit pro Dateneinheit in x, ca. 0,83 in y). `tips=False` entfernt die Pfeile an den Achsenenden und `axis_config={"font_size": 24}` verkleinert die Zahlen auf beiden Achsen gleichzeitig.

`add_coordinates()` hängt Tick-Zahlen an (0 ist standardmäßig ausgeschlossen), `get_axis_labels("x", "y")` erzeugt die beiden Achsennamen (der Rückgabewert muss selbst zur Szene hinzugefügt werden), und schließlich zeichnet `plot` eine Parabel als Demonstration dafür, „eine Funktion direkt auf ein Koordinatensystem zu zeichnen“.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Rückgabewert von `get_axis_labels(...)` **gelangt nicht automatisch in die Szene**; wer `self.add`/`FadeIn` vergisst, bekommt schlicht nichts zu sehen.
> - Dass 0 nicht unter den Tick-Zahlen erscheint, ist das Werk des `axis_config`-Standards `numbers_to_exclude=[0]`; um 0 anzuzeigen, übergibt man explizit `axis_config={"numbers_to_exclude": []}`.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

Fügt den Achsen Tick-Zahlen oder eigene Beschriftungen hinzu; die Argumente werden in Achsenreihenfolge einzeln übergeben:

- keine Argumente: jede Achse verwendet die Standardzahlen
- `None`: diese Achse behält ihren Standard
- `list`: nur diese Werte anzeigen
- `dict`: Werte auf beliebige Beschriftungen abbilden

Die Beschriftungen erhält man über `ax.coordinate_labels` (eine `VGroup`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | alle `None` | einzeln in Achsenreihenfolge übergeben (x, y, [z]); `None`=Standardzahlen, `list`=die angegebenen Werte, `dict`=Wert→Beschriftung |
| `**kwargs` | — | — | werden an `NumberLine.add_numbers`/`add_labels` weitergegeben (z. B. `font_size`) |

> **Rückgabe**: `Self` (verkettbar).

#### Beispiel: die Listen-/Dict-Formen von `add_coordinates`

Die x-Achse verwendet ein Dict, um die Werte 1/2 auf „Mon“/„Tue“ abzubilden; die y-Achse verwendet eine Liste, um nur die drei Zahlen -2/0/2 anzuzeigen; eine Achse ohne Argument behält ihre Standardzahlen.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # Standard tips=True (Pfeile an den Achsenenden)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x-Achse Dict Wert->Beschriftung, y-Achse Liste zeigt nur die angegebenen Werte
        labels = ax.get_axis_labels("x", "y")   # Achsennamen
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung der Parameter
        win.play(Create(ax), run_time=1.6)   # das Koordinatensystem zeichnen (inklusive Pfeilen und eigener Beschriftungen)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # Achsennamen und Beschriftung blenden ein
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `add_coordinates` nimmt die Argumente in Achsenreihenfolge einzeln entgegen — die x-Achse erhält ein Dict, daher zeigen die Werte 1/2 „Mon“/„Tue“ (die übrigen Ticks werden nicht mehr beschriftet); die y-Achse erhält die Liste `[-2, 0, 2]` und hängt nur unter diesen drei Ticks Zahlen an. Für den reinen Standardfall übergibt man gar keine Argumente; um eine Achse unverändert zu lassen, übergibt man `None`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> Hinweis:
>
> - Ein `str`-Wert in einem Dict wird mit `MathTex` gerendert (kursiv mathematisch); für eine aufrechte Schrift übergibt man ein `Tex`/`Text`-Objekt.
> - `add_coordinates` **überschreibt** die bereits auf dieser Achse vorhandenen Zahlen; vor einem erneuten Aufruf sollte man `ax.coordinate_labels` zuerst entfernen, sonst stapeln sich alte und neue Beschriftungen.

### Achsen-Getter: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (nur Tabelle)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `index` | `int` | erforderlich | `0`=x, `1`=y; `get_origin()` liefert den Szenenpunkt von `(0,0)`, und `get_*_unit_size()` liefert die Länge einer Dateneinheit auf dem Bildschirm (den Maßstab) |

### Achsenbeschriftungen: get_axis_labels / get_x_axis_label / get_y_axis_label (nur Tabelle)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

Erzeugt die x/y-Beschriftungen mit einem Aufruf (gespeichert in `ax.axis_labels`), oder man nutzt die einzelnen Methoden, um die Position präzise zu steuern; **die zurückgegebenen Beschriftungen müssen selbst mit `self.add(...)` hinzugefügt werden** (siehe `FadeIn(labels)` im obigen Beispiel).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` werden mit `MathTex` gerendert; man kann auch direkt `Tex`/`Text` übergeben |
| `edge` | `Vector3D` | `UR` | die Achsenkante, an der die Beschriftung anliegt |
| `direction` | `Vector3D` | siehe Signatur | weitere Platzierungsrichtung relativ zu `edge` |
| `buff` | `float` | `0.1` | Abstand zur Achse |
| `**kwargs` | — | — | werden weitergegeben (die `ThreeDAxes`-Variante unterstützt zusätzlich `rotation`, `rotation_axis`) |

---

Siehe auch: [Koordinatenumrechnung](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md) · [Hilfslinien und Liniendiagramme](02b-Hilfslinien-und-Liniendiagramme.md) · [Funktionskurven plotten](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md) · [Zahlenstrahl NumberLine](01-Zahlenstrahl-NumberLine.md)
