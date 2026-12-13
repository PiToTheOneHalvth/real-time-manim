# Winkel und Callout-Boxen (2): beschriftete Annotationen

Die beschrifteten Linien-/Polygon-Klassen sind in `mobject/geometry/labeled.py` definiert und basieren alle auf `Label` (einer dreischichtigen Kombination aus „Text + Hintergrundbox + Rahmen“). Jede Klasse hat ein Beispiel, und jedes Beispiel ändert jeden der **belegbaren Parameter** dieser Klasse genau einmal.

> **Die config-Dictionaries wirken nur, wenn das Label ein String ist**: `label_config` / `box_config` / `frame_config` werden nur verwendet, wenn `label` ein `str` ist (ein String wird mit `MathTex` gerendert); wenn Sie direkt ein fertiges `Text`/`MathTex`-Objekt übergeben, werden die drei Dictionaries ignoriert, und der eigene Stil des Objekts gewinnt (der erste Block des Beispiels demonstriert dies).

## Parameter

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | erforderlich | Label-Inhalt; ein **String** wird mit `MathTex` gerendert (und nur dann wirken die drei Dictionaries unten); alternativ können Sie direkt ein fertiges Objekt übergeben |
| `label_config` | `dict \| None` | `None` | an das Label übergebene config (nur bei Strings wirksam; die Standardwerte sind `color=WHITE`, `font_size=48`), z. B. `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | config, die an die Hintergrundbox übergeben wird, z. B. `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | config, die an den Rahmen übergeben wird, z. B. `{"color": ORANGE, "stroke_width": 6}` |

Gibt eine `VGroup` zurück (Rahmen + Hintergrundbox + Text, drei Schichten), die Sie als Ganzes mit `.scale()` und `.move_to()` bearbeiten können.

#### Beispiel: der Standard / jedes der drei Dictionaries einmal geändert / ein fertiges Objekt übergeben

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Standard: weißer Text + die Standard-Hintergrundbox ——
        l1 = Label("x")   # der Parameter "label": ein String wird mit MathTex gerendert
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: nur bei String-Labels wirksam (Farbe / Schriftgröße) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # der Parameter "label_config"
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: Farbe und Deckkraft der Hintergrundbox ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # der Parameter "box_config"
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: Farbe und Konturbreite des Rahmens ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # der Parameter "frame_config"
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— wenn label kein String ist, wird *_config nicht gelesen: ein fertiges mobject als Label verwenden ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # der Parameter "label" mit einem Mobject: config wird ignoriert
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: LabeledLine —— ein Label auf einer Linie ===========================
```

Was dieser Code tut: Der erste Block ist der Standardstil. Die nächsten drei Blöcke ändern jeweils nur ein Dictionary, und die Bildunterschrift unter jedem nennt den Parameter, den dieser Block ändert:

- `label_config` (roter Text, Größe 72);
- `box_config` (eine halbtransparente türkisfarbene Hintergrundfläche);
- `frame_config` (ein dicker oranger Rahmen).

Der letzte Block übergibt ein `Text` direkt als Label und gibt trotzdem `label_config={"color": RED}` an, aber der Text auf dem Bildschirm ist weiterhin der kleine gelbe Text des `Text`-Objekts selbst – was zeigt, dass das Dictionary nur bei String-Labels wirkt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> Hinweis: Um ein fertiges `Text`/`MathTex` neu zu gestalten, legen Sie den Stil an diesem Objekt fest (`Text("hi", color=YELLOW)`) und erwarten Sie nicht, dass `label_config` dies übernimmt.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | erforderlich | das Label auf der Linie (ein String wird mit `MathTex` gerendert) |
| `label_position` | `float` | `0.5` | Anteil der Label-Position entlang der Linie (0 Anfang bis 1 Ende); das Beispiel vergleicht nacheinander 0.2 / 0.5 / 0.8 |
| `label_config` | `dict \| None` | `None` | Label-config (nur bei String-Labels wirksam) |
| `box_config` | `dict \| None` | `None` | config der Hintergrundbox |
| `frame_config` | `dict \| None` | `None` | config des Rahmens |
| `*args` / `**kwargs` | — | — | **`start`/`end` müssen als Schlüsselwörter geschrieben werden** (`LabeledLine("3cm", start=..., end=...)`): die ersten 5 Positionsparameter der Signatur sind durch `label` / `label_position` / `label_config` / `box_config` / `frame_config` belegt, sodass das Übergeben des 2. bis 6. Parameters als Positionsargument alles verschiebt (trifft einen manim-Upstream-Bug, vermerkt in 98-Feature-List §5.2) |

#### Beispiel: drei `label_position`-Werte + das config-Trio + ein fertiges Objekt als Label

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— label_position: Anteil der Label-Position entlang der Linie (0 Anfang bis 1 Ende) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # der Parameter "label_position"
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # die Parameter "start / end müssen Schlüsselwörter sein"
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # das Label gleitet entlang der Linie

        # —— das Trio label_config / box_config / frame_config ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— dieselbe Linie kann auch ein fertiges mobject als Label aufnehmen ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: LabeledArrow —— die Pfeilversion ==========================
```

Was dieser Code tut: Das Bild teilt sich in einen linken und einen rechten Block.

- Links erhalten drei identische Linien nacheinander `label_position` 0.2 / 0.5 / 0.8, und das Label gleitet von links nach rechts entlang der Linie.
- Rechts gibt die obere Linie `label_config` / `box_config` / `frame_config` gemeinsam an (roter Text, türkisfarbene Hintergrundfläche, oranger Rahmen).
- Die untere übergibt ein `Text` als Label und setzt `label_position` auf 0.35.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> Hinweis: Bei `label_position=0` / `1` sitzt das Label genau auf einem Endpunkt (lassen Sie beim Zeichnen der Linie an den Endpunkten Platz); Parameter außer `start`/`end`, etwa Farbe und Konturbreite, werden weiterhin als Schlüsselwörter an die zugrunde liegende `Line` übergeben.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # forwards to LabeledLine / Arrow; signature is the same as LabeledLine
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | wie bei `LabeledLine` | exakt dieselbe Parametermenge wie bei `LabeledLine` |
| `start` / `end` | `array-like` | erforderlich | ebenfalls **müssen Schlüsselwörter sein** |
| `**kwargs` | — | — | alles andere wird weiterhin an `Arrow` weitergegeben (das Beispiel setzt `color=GOLD`) |

#### Beispiel: zwei `label_position`-Werte + das config-Trio

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— dieselbe Parametermenge wie bei LabeledLine, nur die Form ist ein Pfeil ——
        for i, pos in enumerate([0.2, 0.6]):   # der Parameter "label_position"
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # Farbe und Ähnliches werden weiterhin an Arrow weitergegeben
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— das config-Trio funktioniert auch hier ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: LabeledPolygram —— findet die Position im Polygoninneren ===
```

Was dieser Code tut: Die beiden goldenen Pfeile oben unterscheiden sich nur in `label_position` (0.2 / 0.6); der untere gibt das gesamte config-Trio an – roter Text, violetter Hintergrund, gelber Rahmen –, was beweist, dass es dieselbe Konfigurationsschnittstelle wie bei `LabeledLine` ist, nur die Form ist ein Pfeil.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> Hinweis: Die Breite des Pfeilkopfs reduziert die Länge der Linie, daher wirkt das Label bei gleichem `label_position` etwas weiter vorn als in der Linienversion; für eine präzise Steuerung sollten Sie `label_position` als „Anteil“ und nicht als Prozentmaßstab lesen.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | erforderlich | **jede Vertex-Gruppe muss ein vollständiger Ring von Vertices sein**: `LabeledPolygram([v1, v2, v3], label=...)`. Werden die drei Punkte als drei Positionsparameter übergeben (`LabeledPolygram(v1, v2, v3, ...)`), tritt `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` auf (auf beiden Engines identisch gemessen); ein offener Ring wird automatisch geschlossen |
| `label` | `str \| Mobject` | erforderlich | das Label, das am „innersten Punkt“ des Polygons platziert wird (Pol der Unzugänglichkeit) |
| `precision` | `float` | `0.01` | Genauigkeit des PolyLabel-Algorithmus, und sie **muss zum Maßstab der Figur passen**: der Standardwert reicht, wenn die Figur wenige Einheiten umspannt, aber eine Figur, die Zehntausende von Einheiten umspannt, benötigt 1 bis 10 (das Beispiel vergleicht mit 0.5) |
| `label_config` | `dict \| None` | `None` | Label-config |
| `box_config` | `dict \| None` | `None` | config der Hintergrundbox |
| `frame_config` | `dict \| None` | `None` | config des Rahmens |

Es platziert nur **ein** Label: Wenn mehrere Vertex-Gruppen zusammen übergeben werden, findet PolyLabel unter allen den flächengrößten Ring und setzt das Label dorthin – nicht ein Label pro Ring.

#### Beispiel: ein einzelner Ring / `precision` / zwei Ringe / das config-Trio

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— eine Vertex-Gruppe (ein geschlossener Ring): das Label landet automatisch an der "geräumigsten" Stelle im Polygon ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # der Parameter "*vertex_groups": jede Gruppe ist ein Ring von Vertices
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # der Parameter "label"
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: die Suchgenauigkeit des PolyLabel-Algorithmus, die zum Maßstab der Figur passen muss ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # der Parameter "precision=0.5"
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— mehrere Vertex-Gruppen: jeder Ring schließt sich selbst, und das Label landet im größten ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # erster Ring: das große Dreieck
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # zweiter Ring: das kleine Dreieck
                              label="2x", color=ORANGE)   # der Parameter "*vertex_groups": zwei Ringe
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— das Label-config-Trio: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Vier Blöcke werden verglichen.

- Links erhält ein Dreieck nur einen Ring von Vertices (das Label landet automatisch an der geräumigsten Stelle im Inneren).
- Das Quadrat oben in der Mitte setzt `precision` auf 0.5.
- Oben rechts werden **zwei vollständige Ringe** von Vertices zusammen übergeben (ein großes Dreieck + ein kleines Dreieck), und das Label landet im größeren.
- Das vierte Dreieck unten links gibt das gesamte config-Trio an – roter Text, türkisfarbene Hintergrundfläche, oranger Rahmen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> Hinweis: Geben Sie jede Vertex-Gruppe als „einen Ring“ an und mischen Sie keine Koordinaten aus verschiedenen Ringen in derselben Liste; wenn `precision` größer als der Maßstab der Figur ist, wird die Suche grob und die Label-Position kann abdriften, daher ist der Hinweis „precision passt zum Maßstab“ die sicherste Wahl.

---

Siehe auch: [Winkel und Callout-Boxen](04-Winkel-und-Callout-Boxen-1-Winkel-und-Hervorhebungsboxen.md) · [Polygone und Sterne](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
