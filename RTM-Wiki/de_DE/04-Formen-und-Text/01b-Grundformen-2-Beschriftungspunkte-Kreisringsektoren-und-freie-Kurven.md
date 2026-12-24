# Grundformen (2): Beschriftungspunkte, Kreisringsektoren und freie Kurven

Anknüpfend an die Familie aus Bögen und Kreisen in [Grundformen (1)](01-Grundformen-1-Bögen-Kreise-und-Punkte.md): Diese Seite behandelt drei Objektgruppen — Hervorhebungs- / Beschriftungspunkte und Ellipsen, tortendiagrammartige Kreisringsektoren und Ringe sowie handgezeichnete kubische Bézier-Kurven plus Polygone, deren „Kanten Bögen zwischen den Eckpunkten sind“.

Die Objekte, die über den **nativen** Pfad laufen:

- `Ellipse` (eine `Circle`-Unterklasse, Kernklasse bereits renderverifiziert, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (`Dot`-Unterklassen, `arc.py:826/846` → native `_send_dot`);
- die Familie der Kreisringsektoren `AnnularSector` / `Sector` / `Annulus` (`Arc`- / `Circle`-Unterklassen → native `_send_arc`, mit eigenen `tests/test_arc_fill.py` und `tests/test_passing_flash_and_fill.py`).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` sind direkte `VMobject`-Nachfahren und laufen über den generischen Fallback, sie rendern mit den Beispielen dieser Seite jedoch bereits korrekt. Beide Beispiele auf dieser Seite wurden in RTM gerendert und verifiziert.

## Parameter

### AnnotationDot (in `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), LabeledDot (in `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) Radius — 1,3-mal der Standardwert von `Dot`; **akzeptiert** jede positive Zahl |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) Konturbreite; `0` entfernt den weißen Ring |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) Konturfarbe |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) Füllfarbe; **akzeptiert** jeden Farbstring / `ManimColor` |
| `label` | `str \| MathTex \| Text \| Tex` | erforderlich | (`LabeledDot`) die Beschriftung in der Mitte des Punkts; ein String wird automatisch als `MathTex` gerendert (Mathe-Kursivschrift), daher direkt ein `Text`-Objekt übergeben, wenn eine normale Schriftart gewünscht ist |
| `radius` | `float \| None` | `None` | (`LabeledDot`) Radius; bei `None` passt er sich an die Größe der Beschriftung an |
| `buff` | `float` | `0.1` | (`LabeledDot`) Abstand zwischen Beschriftung und Rand des Punkts; gilt nur, wenn `radius=None`, und passt sich automatisch an |
| `width` | `float` | `2` | (`Ellipse`) Länge der horizontalen Achse |
| `height` | `float` | `1` | (`Ellipse`) Länge der vertikalen Achse |

> **Rückgabe**: ein Punkt- / Ellipsenobjekt (eine Unterklasse von `Dot` oder `Circle`). `AnnotationDot` unterscheidet sich von `Dot` genau durch „weiße Kontur + blaue Füllung + eine Stufe größer“; `LabeledDot` platziert `label` in der Mitte des Punkts und skaliert diesen automatisch.

#### Beispiel: Hervorhebungspunkte, Beschriftungspunkte und zwei Ellipsen

Von links wird zuerst `AnnotationDot` dem Standard-`Dot` gegenübergestellt (welcher der „Hervorhebungspunkt“ ist, ist auf einen Blick klar); in der Mitte werden ein `LabeledDot`, dessen Radius sich an seine Beschriftung anpasst, und einer mit manuellem `radius` platziert; rechts werden zwei Ellipsen gezeichnet, eine flache und eine hohe, über `width` / `height`.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— AnnotationDot: ein Hervorhebungspunkt mit weißer Kontur (gegenüber dem Standard-Dot) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # Standard: blaue Füllung, weiße Kontur 5, Radius 0.104 (kein Positionsargument, nach dem Erzeugen verschieben)
        d = Dot([-2.7, 0.6, 0])   # zum Vergleich: der kleine weiße Standard-Dot (Radius 0.08, keine Kontur)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # die Beschriftung unter den beiden Punkten zentrieren
        win.play(FadeIn(ad), FadeIn(d), run_time=1.0)   # beide Punkte zusammen einblenden
        win.play(FadeIn(l1), run_time=0.8)   # die Beschriftung einblenden

        # —— LabeledDot: ein Punkt mit einer Beschriftung in seiner Mitte (ein String wird automatisch als MathTex gerendert) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # der Radius passt sich der Beschriftung an
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # Radius manuell angegeben
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # die Beschriftung unter den beiden Beschriftungspunkten platzieren
        win.play(FadeIn(ld1), run_time=1.0)   # ein Beschriftungspunkt mit angepasstem Radius
        win.play(FadeIn(ld2), run_time=1.0)   # ein Beschriftungspunkt mit manuellem Radius
        win.play(FadeIn(l2), run_time=0.8)   # die Beschriftung einblenden

        # —— Ellipse: width / height, die beiden Achsenlängen ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # flache Ellipse
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # hohe Ellipse
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # die Beschriftung unter den beiden Ellipsen platzieren
        win.play(Create(e1), run_time=1.2)   # die flache Ellipse zeichnen
        win.play(Create(e2), run_time=1.2)   # die hohe Ellipse zeichnen
        win.play(FadeIn(l3), run_time=0.8)   # die Beschriftung einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Frame ist von links nach rechts in drei Blöcke aufgeteilt.

- Links sitzen ein blauer und ein weißer Punkt nebeneinander: `AnnotationDot` hat eine blaue Füllung und eine weiße Kontur und ist eine Stufe größer als der danebenliegende Standard-`Dot`, sodass sofort klar ist, welcher der „Hervorhebungspunkt“ ist.
- In der Mitte erscheint zuerst `LabeledDot("x")` mit einem an die Beschriftung angepassten Radius, dann `LabeledDot("42")` mit manuellem `radius=0.55`.
- Rechts werden nacheinander eine „flache“ und eine „hohe“ Ellipse gezeichnet; das zeigt direkt, welche Achse `width` / `height` strecken.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> Hinweis:
>
> - Eine String-Beschriftung auf `LabeledDot` läuft über `MathTex` (Mathe-Kursivschrift); um eine normale Schriftart (etwa Fließtext) zu verwenden, direkt ein `Text("label")`-Objekt übergeben.
> - Der Konstruktor von `AnnotationDot` hat **kein Positionsargument** — das erste Positionsargument ist `radius`. Koordinaten als `AnnotationDot([-4.2, 0.6, 0])` zu schreiben, behandelt sie als Radius und zeichnet einen riesigen seltsamen Kreis im Ursprung (das Beispiel dieser Seite ist beim Testen darauf gestoßen); stattdessen mit `.move_to(...)` / `.shift(...)` verschieben.
> - Die standardmäßige blaue Füllung von `AnnotationDot` kann mit anderen bläulichen Formen kollidieren; daher daran denken, `fill_color=` zu ändern, wenn die Abbildung bereits eine dominante Farbe hat.

### AnnularSector / Sector / Annulus (nativ `_send_arc`, in `01b-Basic-Shapes-Advanced-sectors.mp4`), CubicBezier / ArcPolygon / ArcPolygonFromArcs (generischer Fallback, im selben Video)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

Die Familie der Kreisringsektoren (`Sector` und `Annulus` teilen die folgenden Parameter mit `AnnularSector`):

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | Innenradius; `Sector` hat diesen Parameter nicht (er ist der Sonderfall `inner_radius=0` und nimmt nur `radius` an) |
| `outer_radius` | `float` | `2` | Außenradius (bei `Annulus` derselbe); **akzeptiert** jede positive Zahl, die größer als der Innenradius ist |
| `radius` | `float` | `1` | (`Sector`) Radius des Sektors |
| `angle` | `float` | `TAU/4` (90°) | Überstreichungswinkel (Bogenmaß); ein negativer Wert kehrt die Richtung um |
| `start_angle` | `float` | `0` | Startwinkel (Bogenmaß) |
| `fill_opacity` | `float` | `1` | Füllopazität; standardmäßig flache Vollfarbe |
| `stroke_width` | `float` | `0` | Konturbreite; standardmäßig **keine Kontur**; selbst setzen, wenn eine Umrandung gewünscht ist |
| `color` | `ManimColor` | `WHITE` | Farbe (standardmäßig weiß; in Diagrammszenen daran denken, sie zu ändern) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) Flag für geschlossene Pfade, **nicht ändern** |

Handgezeichnete Kurven und Bogenpolygone:

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | erforderlich | (`CubicBezier`) Start / Ende der Kurve (die Ankerpunkte liegen auf der Kurve) |
| `start_handle` / `end_handle` | `Point3DLike` | erforderlich | (`CubicBezier`) Steuerhandles am Start / Ende (diese Punkte liegen nicht auf der Kurve, sie „ziehen“ sie nur) |
| `*vertices` | `Point3DLike...` | erforderlich | (`ArcPolygon`) Koordinaten der Eckpunkte — **eine Gruppe pro Parameter? Nein — jedes Positionsargument ist ein Eckpunkt** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) der Biegewinkel, den alle Kanten gemeinsam haben (Bogenmaß) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) Biegung mit festem Radius; wird ignoriert, sobald `angle` angegeben ist |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) benutzerdefinierte Biegung pro Kante (ein `{"radius":..., "arc_center":...}`-Dict pro Kante); entweder dies oder `angle` wählen |
| `*arcs` | `Arc \| ArcBetweenPoints...` | erforderlich | (`ArcPolygonFromArcs`) bereits gezeichnete Bögen; sie müssen **Ende an Ende verbunden** sein (das `end` des vorherigen == das `start` des nächsten) |

> **Rückgabe**: ein gefülltes Block- / Kurvenobjekt. `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier` erbt von `VMobject`, und seine Endpunkte lassen sich mit `get_start()` / `get_end()` auslesen.

#### Beispiel: die dreiteilige Familie der Kreisringsektoren, eine Bézier-Kurve und ein bogenkantiges Polygon

Die obere Reihe enthält von links nach rechts drei gefüllte Formen: einen `AnnularSector` mit einstellbarem Innen- und Außenradius, einen Tortendiagramm-`Sector` und einen Donut-`Annulus`; die untere Reihe enthält drei „Linien“: eine S-förmige `CubicBezier`, die aus vier Punkten gezogen wird, ein `ArcPolygon`, dessen drei Eckpunkte durch um `PI/6` gebogene Kanten verbunden sind, und ein `ArcPolygonFromArcs`, das aus zwei Ende an Ende verbundenen Bögen besteht.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Erste Reihe: drei gefüllte Blöcke „Kreisringsektor / Ring“ ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # Kreisringsektor
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=1.2)   # den Kreisringsektor zeichnen

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # voll gefüllter Sektor (ein Tortenstück)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=1.2)   # den voll gefüllten Sektor zeichnen

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # Ring (Donut)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=1.2)   # den Ring zeichnen

        # —— Zweite Reihe: eine handgezeichnete Bézier-Kurve und ein Polygon mit Bögen zwischen seinen Eckpunkten ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # zwei Ankerpunkte + zwei Steuerhandles
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=1.2)   # die S-förmige Bézier-Kurve zeichnen

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # drei Eckpunkte, Kanten durch Bögen verbunden
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=1.2)   # das bogenkantige Dreieck zeichnen

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # der erste Bogen, nach oben gewölbt
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # der zweite Bogen, nach unten durchhängend
        apa = ArcPolygonFromArcs(a1, a2)   # die beiden Bögen Ende an Ende zu einem Objekt verbinden
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.9)   # den ersten Bogen zeichnen
        win.play(Create(a2), run_time=0.9)   # dann den zweiten
        win.play(FadeIn(cap6), run_time=0.8)   # die Beschriftung einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die obere Reihe zeichnet nacheinander drei gefüllte Formen, jede mit einer kleinen Beschriftung.

- Der orange Kreisringsektor: `inner_radius=0.5` höhlt die Mitte aus.
- Das rote Tortenstück: ein `Sector`, bis zur Mitte voll gefüllt.
- Der grüne Ring: ein Donut mit einem Innenradius von 0.4 und einem Außenradius von 1.0.

Die untere Reihe zeichnet nacheinander drei „Linien“: zuerst eine violette S-förmige kubische Bézier-Kurve, die aus vier Punkten gezogen wird, dann ein bogenkantiges Dreieck „mit drei Eckpunkten, deren Kanten um `angle=PI/6` gebogen sind“, und schließlich zwei `ArcBetweenPoints` (einer nach oben gewölbt, einer nach unten durchhängend), die durch `ArcPolygonFromArcs` zu einem durchgehenden Objekt verbunden werden.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> Hinweis:
>
> - `Sector` ist der Sektor, der „bis ganz zur Mitte geschnitten“ ist; um die Mitte eines Rings auszuhöhlen, muss `AnnularSector` verwendet werden; die Familie der Kreisringsektoren verwendet standardmäßig `fill_opacity=1, stroke_width=0` (flache Farbe, keine Linien), daher `stroke_width=2` selbst hinzufügen, wenn eine Drahtgitter-Optik gewünscht ist.
> - `ArcPolygonFromArcs` verlangt, dass benachbarte Bögen **strikt Ende an Ende verbunden** sind (das `end` des ersten Bogens am selben Punkt wie das `start` des zweiten); eine kleine Abweichung hinterlässt eine Lücke.
> - Die Reihenfolge der vier Positionsargumente von `CubicBezier` ist „Startanker → Start-Handle → End-Handle → Endanker“; Anker und Handles nicht vertauschen — vertauscht verlässt die Kurve den erwarteten Bereich.
> - Die Konkavität jeder `ArcPolygon`-Kante wird durch **die Reihenfolge, in der die Eckpunkte geschrieben werden, zusammen mit dem Vorzeichen von `angle`** bestimmt: Dieses Beispiel schreibt die Punkte „oben → links → rechts“ und erhält nach innen konkave Bogenkanten (wie bei einem dreizackigen Stern); eine Änderung der Eckpunktreihenfolge oder des Vorzeichens von `angle` kehrt die Konkavität um.

---

Siehe auch: [Grundformen](01-Grundformen-1-Bögen-Kreise-und-Punkte.md) · [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md) · [Polygone und Sterne](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [Rechtecke und spezielle Polygone](03b-Polygone-und-Sterne-2-Rechtecke-und-spezielle-Polygone.md)
