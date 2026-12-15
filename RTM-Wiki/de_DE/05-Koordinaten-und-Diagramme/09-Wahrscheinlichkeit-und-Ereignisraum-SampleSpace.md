# Wahrscheinlichkeit und Ereignisraum SampleSpace

RTM verwendet den generischen Vektor-Fallback-Renderer (verifiziert durch echtes Rendern am 2026-10-11; der Fallback zeichnet korrekt). In der Praxis enthält Abschnitt 9 des Handbuchs nur einen Eintrag, `SampleSpace` (andere Wahrscheinlichkeits-mobjects wie `Tree` und `Bayes` sind nicht enthalten).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

Ein 2D-rechteckiger „Ereignisraum“-Block (die Box, die in Wahrscheinlichkeitsvideos verwendet wird); er kann durch eine Wahrscheinlichkeitsliste horizontal / vertikal in Teilblöcke aufgeteilt werden, mit Klammern und Textbeschriftungen. Es ist eine Unterklasse von `Rectangle`, und `sample_space[i]` indiziert den i-ten Block.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | Größe |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | Füllfarbe |
| `fill_opacity` | `float` | `1` | Deckkraft |
| `stroke_width` | `float` | `0.5` | Konturbreite |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | Konturfarbe |
| `default_label_scale_val` | `float` | `1` | Skalierungsfaktor der Beschriftung |

## Methodenübersicht

| Methode | Signatur | Häufigkeit | Zweck |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | fügt oben einen `Tex`-Titel hinzu (zu breite Titel werden automatisch auf die Boxbreite verkleinert) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | horizontale Aufteilung; das Ergebnis wird in `horizontal_parts` gespeichert und mit `add` an sich selbst angehängt |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | vertikale Aufteilung; das Ergebnis wird in `vertical_parts` gespeichert |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | erzeugt nur die horizontalen Teile, ohne sie hinzuzufügen |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | erzeugt nur die vertikalen Teile, ohne sie hinzuzufügen |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | generische Aufteilung (`dim`: 0=vertikal, 1=horizontal) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | ergänzt den Rest automatisch, wenn die Wahrscheinlichkeiten zusammen weniger als 1 ergeben |
| `add_label` | `(label) -> None` | ⚪ | speichert einen Beschriftungsstring in `self.label` (erzeugt kein mobject) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | nicht unterstützt | fügt `horizontal_parts` Klammern und Beschriftungen hinzu. **Upstream manim 0.21 hat einen Bug; der Aufruf stürzt ab** (siehe unten) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | nicht unterstützt | wie oben (fügt Klammern oben an `vertical_parts` hinzu) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | nicht unterstützt | wie oben (unten) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | nicht unterstützt | die generische Version der drei; sie ist die Ursache des Absturzes (siehe unten) |

> **Alle vier obigen „Klammern + Beschriftungen“-Helfer sind in manim 0.21 unbrauchbar** (in beiden Engines identisch):
> `get_subdivision_braces_and_labels` reicht `min_num_quads` an `Brace(...)` weiter
> (`manim/mobject/graphing/probability.py:159`), aber `Brace` in 0.21 hat diesen formalen Parameter nicht mehr,
> daher wird `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'` ausgelöst.
> Um Klammernbeschriftungen zu erhalten, **mache es selbst mit `Brace(part, direction)` + `brace.get_text(...)`**, was genau das ist, was die Beispiele auf dieser Seite tun.
| `add_braces_and_labels` | `() -> None` | ⚪ | führt die bereits erzeugten Klammern und Beschriftungen in sich selbst zusammen |

## Parameter (für die Aufteilung)

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | erforderlich | Anteil jedes Blocks (füllt `1-sum` automatisch auf, wenn die Summe < 1 ist) |
| `colors` | `Sequence[ParsableManimColor]` | siehe Methodentabelle | Farbschema (ein `color_gradient` wird angewendet) |
| `vect` | `Vector3D` | siehe Methodentabelle | Richtung der Aufteilung/Beschriftungen |
| `labels` | `list[str \| VMobject]` | erforderlich | Beschriftung jedes Blocks |
| `buff` | `float` | `0.1` | Klammer-Buff |
| `min_num_quads` | `int` | `1` | Anzahl der Unterteilungssegmente der Klammer |

## Beispiel 1: `divide_vertically` + Klammernbeschriftungen

`divide_vertically(p_list, colors, vect)` teilt die Box vertikal anhand einer Wahrscheinlichkeitsliste in mehrere Blöcke auf; das Ergebnis wird in `poly.vertical_parts` gespeichert und mit `add` an sich selbst angehängt; `poly[i]` indiziert außerdem direkt den i-ten Block. Das Beispiel teilt in drei Blöcke 0.37 / 0.13 / 0.50 auf und fügt dann dem ersten und letzten Block eine `Brace` + Wertbeschriftung hinzu.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   # die Ereignisraum-Box
        poly.divide_vertically(   # "divide_vertically": vertikal anhand einer Wahrscheinlichkeitsliste aufteilen
            p_list=np.array([0.37, 0.13, 0.5]),   # Parameter "p_list": Anteil jedes Blocks (füllt den Rest automatisch auf, wenn die Summe unter 1 liegt)
            colors=[BLACK, WHITE, GRAY],   # Parameter "colors": Farbschema (ein Gradient wird automatisch angewendet)
            vect=RIGHT)   # Parameter "vect": Aufteilungsrichtung
        poly.add_title("Sample space")   # "add_title": Titel über der Box
        win.play(Create(poly), run_time=1.5)   # die Box und die aufgeteilten Blöcke zeichnen
        win.play(Wait(1.0))   # 1.0 s warten

        b0 = Brace(poly.vertical_parts[0], LEFT)   # eine Klammer links an Block 0 anbringen
        t0 = b0.get_text("0.37")   # "get_text": die Beschriftung neben der Klammer
        b2 = Brace(poly.vertical_parts[2], RIGHT)   # eine rechts am rechtesten Block anbringen
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.9)   # die beiden Beschriftungen werden nacheinander eingeblendet
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.9)
        win.play(Wait(1.6))   # 1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `divide_vertically` teilt die Breite gemäß den Verhältnissen in `p_list` auf; `colors` hat nur 3 Einträge → eine Farbe pro Block (bei mehr als 3 Blöcken wird mit `color_gradient` interpoliert).
- `add_title` schreibt mit `Tex` einen Titel über die Box (zu breite Titel werden automatisch auf die Boxbreite verkleinert).
- Die Klammern sind Standard-`Brace`s, die links / rechts an `vertical_parts[i]` angebracht werden, und `get_text` liefert die Beschriftungszeile daneben.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> Hinweis:
>
> - `add_title` verwendet intern `Tex(title)`, also **setze kein `_` in den Titel** (Mathe-Modus-Tiefstellung, löst `Missing $ inserted` aus); um einen Unterstrich zu erhalten, escape ihn oder verwende stattdessen `Text`.
> - Solange die Summe von `p_list` ≤1 ist, füllt `complete_p_list` den Fehlbetrag automatisch in den letzten Block ein.

## Beispiel 2: `divide_horizontally` + automatisches Auffüllen des Fehlbetrags

`divide_horizontally` ist die horizontale Version derselben Logik; das Ergebnis wird in `grid.horizontal_parts` gespeichert. Das Beispiel gibt nur `[0.4, 0.25]` an; die restlichen 0.35 werden automatisch als dritter Block aufgefüllt.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   # ein flacherer Ereignisraum
        grid.divide_horizontally(   # "divide_horizontally": horizontal anhand einer Wahrscheinlichkeitsliste aufteilen
            p_list=[0.4, 0.25],   # nur zwei Blöcke = 0.65; die restlichen 0.35 werden von complete_p_list als dritter Block aufgefüllt
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   # Parameter "vect": Aufteilungsrichtung
        grid.add_title("horizontal division")   # der Titel nennt die Aufteilungsmethode (kein `_` in das Tex setzen)
        win.play(Create(grid), run_time=1.5)   # die drei Blöcke zeichnen
        win.play(Wait(1.0))   # 1.0 s warten

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   # eine Klammer links an jeder Zeile
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.9)   # die drei Klammern werden gemeinsam eingeblendet
        win.play(*[FadeIn(t) for t in texts], run_time=0.9)   # die drei Beschriftungen werden gemeinsam eingeblendet
        win.play(Wait(1.6))   # 1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Nach einer horizontalen Aufteilung sind die `horizontal_parts` von oben nach unten angeordnet; `colors=[GREEN_E, BLUE_E]` liefert nur zwei Farben → die drei Blöcke werden mit einem Gradienten eingefärbt. `complete_p_list` füllt den Teil unter 1 ans Ende auf, sodass die Beschriftung des dritten Blocks der automatisch berechnete Wert `0.35` ist.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> Hinweis:
>
> - `horizontal_parts[i]` ist ein **Teilblock-mobject**, du kannst es also direkt `Brace`n / einfärben / animieren.
> - `parts.braces` und `parts.labels` werden nur geschrieben, wenn du die vier obigen Helfer verwendest (in 0.21 defekt).

Siehe auch: [Balkendiagramm BarChart](08-Balkendiagramm-BarChart.md) · [Container und Gruppierung](../04-Formen-und-Text/06-Container-VGroup-und-Gruppierung.md) · [Boolesche Operationen](../04-Formen-und-Text/05-Boolesche-Operationen.md)
