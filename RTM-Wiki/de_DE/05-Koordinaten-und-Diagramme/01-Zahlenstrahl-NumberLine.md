# Zahlenstrahl NumberLine

`NumberLine` ist eine gerade Linie mit Skalenstrichen und die zugrunde liegende Implementierung jeder Achse von `Axes` / `NumberPlane` / `BarChart`. Sie können sie auch eigenständig als Zeitachse verwenden oder einen Punkt animieren, der sich entlang eines Zahlenstrahls bewegt. Diese Seite behandelt die Konstruktorparameter; die Methoden (`n2p`, `add_numbers`, `add_labels`, …) finden sich unter [Zahlenstrahl-Methoden](01b-Methoden-der-Zahlenachse-Umrechnung-Beschriftungen-und-Teilstriche.md).

## Parameter

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; bei einem Tupel mit zwei Elementen wird `step=1` automatisch ergänzt; `step` bestimmt, wie dicht die Skalenstriche / Zahlenbeschriftungen sind |
| `length` | `float \| None` | `None` | Gesamtlänge des Zahlenstrahls (Manim-Einheiten); sobald angegeben, überschreibt sie `unit_size` und wird rückwärts berechnet |
| `unit_size` | `float` | `1` | Abstand zwischen benachbarten ganzzahligen Skalenstrichen; wirksam, wenn `length` nicht angegeben ist |
| `include_ticks` | `bool` | `True` | ob Skalenstriche gezeichnet werden |
| `tick_size` | `float` | `0.1` | Länge eines Skalenstrichs |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | Werte, deren Skalenstriche verlängert werden sollen, z. B. `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | um wie viel Mal länger ein verlängerter Skalenstrich als ein gewöhnlicher ist |
| `exclude_origin_tick` | `bool` | `False` | ob der Skalenstrich bei 0 weggelassen wird (lineare `Axes`-Achsen setzen dies standardmäßig auf `True`) |
| `rotation` | `float` | `0` | Rotationswinkel des gesamten Zahlenstrahls (Radiant) |
| `stroke_width` | `float` | `2.0` | Konturbreite |
| `include_tip` | `bool` | `False` | ob am Ende ein Pfeil hinzugefügt wird |
| `tip_width` | `float` | `0.35` | Pfeilbreite |
| `tip_height` | `float` | `0.35` | Pfeilhöhe |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | Pfeilspitzen-Klasse (z. B. `StealthTip`); `None` verwendet die Standardspitze |
| `include_numbers` | `bool` | `False` | ob Zahlenbeschriftungen in `label_direction` angezeigt werden |
| `font_size` | `float` | `36` | Schriftgröße der Zahlen / Beschriftungen |
| `label_direction` | `Point3DLike` | `DOWN` | Richtung der Beschriftungen relativ zum Zahlenstrahl |
| `label_constructor` | `type` | `MathTex` | Beschriftungstextklasse (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | Skalierungsmodus der Skalenstriche; für einen logarithmischen Strahl `LogBase()` übergeben (siehe [Skalenstriche und Skalierung](10-Ticks-und-Skalierung.md)) |
| `line_to_number_buff` | `float` | `0.25` | Abstand zwischen Beschriftungen und Zahlenstrahl |
| `decimal_number_config` | `dict \| None` | automatisch | wird an `DecimalNumber` weitergegeben; standardmäßig wird die Anzahl der Nachkommastellen aus `step` abgeleitet |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | diese Werte nicht beschriften |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | nur diese Werte beschriften (das Übergeben löst das Hinzufügen von Zahlen aus, `include_numbers=True` ist nicht nötig) |
| `**kwargs` | — | — | an `Line` weitergegeben (`color`, `stroke_opacity`, …) |

> **Rückgabe**: eine `NumberLine`-Instanz (`VMobject`). Häufig verwendete Attribute nach der Konstruktion: `numbers` (die Zahlengruppe), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> Wenn `x_range` sowohl positive als auch negative Werte enthält, werden die Skalenstriche von 0 aus gezählt, und es gibt **nicht unbedingt** einen Skalenstrich bei `min`/`max` (das hängt von `step` ab).

#### Beispiel: grundlegende Konstruktion mit `x_range`/`length`/`include_tip`/`include_numbers`

Die vier am häufigsten verwendeten Parameter auf einmal: Datenbereich `[-4,4]`, Gesamtlänge `8`, mit Pfeil und mit Zahlen; der rote Punkt bewegt sich mit `n2p` entlang der Achse.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # Parameter "x_range": Datenbereich und Schritt; "length": Gesamtlänge 8
                         include_numbers=True, include_tip=True)   # Parameter "include_numbers"/"include_tip": Zahlenbeschriftungen + Pfeil am Ende
        dot = Dot(line.n2p(2), color=RED)   # mit "n2p" den Wert 2 in einen Szenenpunkt umwandeln (siehe 01b)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Parameter
        win.play(Create(line), run_time=1.5)   # den gesamten Zahlenstrahl zeichnen (Skalenstriche, Zahlen, Pfeil)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # der rote Punkt und die Beschriftung werden eingeblendet
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # den roten Punkt entlang der Achse zum Wert -3 bewegen
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # dann zum Wert 3.5 (er kann zwischen Skalenstrichen anhalten)
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird ein Zahlenstrahl von -4 bis 4 mit 8 Manim-Einheiten Länge gezeichnet. `x_range` legt den Datenbereich und den Skalenschritt fest, `length` die Länge auf dem Bildschirm, und zusammen legen sie den Maßstab fest; `include_numbers=True` hängt automatisch Zahlen unter die Achse und `include_tip=True` fügt am rechten Ende einen Pfeil hinzu.

Danach landet der rote Punkt über `n2p(2)` auf dem Wert 2 und wandert nacheinander zu -3 und 3.5 — `n2p` ist der Umrechner „Wert → Szenenpunkt“.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> Hinweis:
>
> - Sobald Sie `length` angeben, brauchen Sie sich um `unit_size` keine Gedanken mehr zu machen; es wird rückwärts berechnet und überschrieben.
> - Der Pfeil wird über `x_max` hinaus gezeichnet; platzieren Sie den roten Punkt / die Beschriftung also nicht genau auf `x_max`, sonst überlappt er den Pfeil.
> - Die Zahlen des Zahlenstrahls verwenden standardmäßig `MathTex`: **ist das Extra `real-time-manim[typst]` installiert (und `RTM_TYPST=0` nicht gesetzt), werden sie vom Typst-Backend kompiliert, andernfalls sind es echtes LaTeX**; für eine Klartext-Optik `label_constructor=Text` übergeben.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

Ein auf das Intervall `[0, 1]` spezialisierter Zahlenstrahl; er ist eine Unterklasse von `NumberLine` und besitzt alle deren Methoden. Der Standardschritt ist 0,1 mit einer Nachkommastelle, und die Skalenstriche bei 0 und 1 sind verlängert — der Baustein für Wahrscheinlichkeitsintervalle und Bayesianische Diagramme.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | Einheitenlänge (länger als ein gewöhnlicher Zahlenstrahl, füllt den Frame) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | Positionen der verlängerten Skalenstriche |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | Zahlenformat |
| `**kwargs` | — | — | an `NumberLine` weitergegeben (`x_range` usw. wird ebenfalls weitergegeben und überschrieben) |

> **Rückgabe**: eine `UnitInterval`-Instanz.

#### Beispiel: das Standardaussehen von `UnitInterval`

Die Standardwerte funktionieren sofort: 0~1 über 10 Einheiten, ein Skalenschritt von 0,1, Beschriftungen mit einer Nachkommastelle und verlängerte Skalenstriche an beiden Enden.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        line = UnitInterval(unit_size=10)   # Parameter "unit_size": 0~1 füllt 10 Manim-Einheiten
        line.add_numbers()   # ein Schritt von 0,1 ergibt automatisch Beschriftungen mit einer Nachkommastelle, und die Skalenstriche bei 0/1 sind verlängert
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Parameter
        win.play(Create(line), run_time=1.5)   # den Zahlenstrahl für [0,1] zeichnen
        win.play(FadeIn(lab), run_time=0.9)   # die Beschriftung wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `UnitInterval(unit_size=10)` zeichnet einen Zahlenstrahl speziell für [0,1], und `add_numbers()` hängt unter jeden Skalenstrich im Abstand 0,1 eine Zahl mit einer Nachkommastelle, wobei die Skalenstriche bei 0 und 1 standardmäßig auf die doppelte Länge verlängert werden. Verglichen mit einem handgeschriebenen `NumberLine(x_range=[0,1,0.1], ...)` ist das Paar „verlängerte End-Skalenstriche + Dezimalbeschriftungen“ bereits standardmäßig konfiguriert.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> Hinweis:
>
> - `x_range` von `UnitInterval` lässt sich weiterhin über `**kwargs` überschreiben, aber sobald es überschrieben ist, ist es kein „Einheitsintervall“ mehr und Sie können genauso gut direkt `NumberLine` verwenden.
> - Die Zahlen auf der Achse verwenden `MathTex` (**ist das Extra `real-time-manim[typst]` installiert und `RTM_TYPST=0` nicht gesetzt, werden sie vom Typst-Backend kompiliert, andernfalls sind es echtes LaTeX**); ein leichter Unterschied zu den LaTeX-Buchstabenformen von CE ist normal.

---

Siehe auch: [Zahlenstrahl-Methoden](01b-Methoden-der-Zahlenachse-Umrechnung-Beschriftungen-und-Teilstriche.md) · [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Skalenstriche und Skalierung](10-Ticks-und-Skalierung.md)
