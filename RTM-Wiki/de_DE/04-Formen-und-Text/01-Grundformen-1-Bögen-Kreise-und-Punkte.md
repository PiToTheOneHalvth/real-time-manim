# Grundformen (1): Bögen, Kreise und Punkte

Dieser Abschnitt behandelt die grundlegendste Gruppe von Formen in der Geometrie: die Bogen-Familie (`Arc` / `ArcBetweenPoints` / `TangentialArc`), den gekrümmten Pfeil zwischen zwei Punkten sowie Kreise und gefüllte Punkte.

Diese Klassen sind alle in `mobject/geometry/arc.py` definiert, mit der Vererbungskette `Arc → TipableVMobject → VMobject`. Sie können also von Haus aus eine Pfeilspitze aufnehmen (siehe [Pfeilspitzen](02b-Linien-und-Pfeile-2-die-Basisklasse-für-Spitzen-und-sieben-Pfeilspitzenformen.md)) und auch Füll- und Konturstile annehmen (siehe [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)).

Alle drei Beispiele auf dieser Seite wurden in RTM gerendert und verifiziert.

## Parameter

### Arc, ArcBetweenPoints (in `01-Basic-Shapes-arc.mp4`), TangentialArc (in `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | Bogenradius, eine beliebige positive Zahl; in `ArcBetweenPoints` ist der Standardwert `None` (aus `angle` abgeleitet) |
| `start_angle` | `float` | `0` | (`Arc`) Startwinkel (Bogenmaß): 0 zeigt gerade nach rechts, gegen den Uhrzeigersinn ist positiv |
| `angle` | `float` | `TAU/4` (90°) | Überstreichungswinkel (Bogenmaß): negativ verläuft im Uhrzeigersinn; `ArcBetweenPoints` / `TangentialArc` verwenden ihn, um Krümmungsrichtung und -größe zu steuern |
| `num_components` | `int` | `9` | (`Arc`) Anzahl der Segmente im Bogen; größer ist glatter; **nicht ändern**, der Standardwert reicht bereits aus |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) Koordinaten des Mittelpunkts |
| `start` / `end` | `Point3DLike` | required | (`ArcBetweenPoints`) Koordinaten der beiden Endpunkte des Bogens |
| `line1` / `line2` | `Line` | required | (`TangentialArc`) die beiden **Linienobjekte**, die am Schnitt beteiligt sind (der Schnitt wird intern berechnet, um das Bogenzentrum festzulegen), nicht Richtungsvektoren |
| `radius` | `float` | required | (`TangentialArc`) Radius des Eckbogens, **kein Standardwert, muss angegeben werden** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) eines von `(±1, ±1)` wählen, wodurch die Ecke in einem der vier Quadranten des Schnittpunkts gewählt wird |

> **Rückgabe**: ein Bogenobjekt (eine Unterklasse von `Arc`). Häufige schreibgeschützte Methoden: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (der tatsächliche Überstreichungswinkel).

#### Beispiel: drei Bögen in einer Reihe

Drei Bogenklassen in einem Video zeichnen:

- `Arc` verwendet `arc_center`, um den Mittelpunkt direkt festzulegen, überstreicht einen oberen Halbkreis und markiert die Mittelpunktposition mit einem Punkt.
- `ArcBetweenPoints` verwendet ein Paar positiver / negativer `angle`-Werte, um zu zeigen, „in welche Richtung er sich krümmt“.
- `TangentialArc` zeichnet zuerst zwei sich schneidende gestrichelte Linien und konstruiert dann einen Eckbogen am Schnittpunkt.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # Radius 1.2, überstreicht 180° gegen den Uhrzeigersinn von gerade rechts
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # Mittelpunkt-Punkt = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # Beschriftung für den Bogen
        l1.next_to(arc, DOWN, buff=0.3)   # direkt unter dem Bogen platzieren
        win.play(Create(arc), FadeIn(cdot), run_time=1.5)   # den Bogen zeichnen und den Mittelpunkt markieren
        win.play(FadeIn(l1), run_time=0.8)   # die Beschriftung einblenden

        # —— ArcBetweenPoints: angle steuert Krümmungsrichtung und -größe ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # positiver Winkel (gegen den Uhrzeigersinn): senkt sich zu einem Tal ab
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # negativer Winkel (im Uhrzeigersinn): wölbt sich zu einem Hügel auf
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=1.3)   # Bogen mit positivem Winkel + obere Beschriftung
        win.play(Create(ab2), FadeIn(ld), run_time=1.3)   # Bogen mit negativem Winkel + untere Beschriftung

        # —— TangentialArc: Eckbogen für zwei sich schneidende Linien (corner wählt den Quadranten) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # horizontale Linie, die am Schnitt beteiligt ist
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # vertikale Linie, die am Schnitt beteiligt ist
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # Eckbogen am Schnittpunkt
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # unter der horizontalen gestrichelten Linie platzieren, damit sie die Hilfslinien nicht überlappt
        win.play(Create(ln1), Create(ln2), run_time=1.2)   # zuerst die beiden Hilfslinien zeichnen
        win.play(Create(ta), FadeIn(lt), run_time=1.3)   # dann den Eckbogen + Beschriftung
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er zeichnet nacheinander drei Bogenarten im Frame.

- Links erhält `Arc` den Mittelpunkt `arc_center=[-4.6, -1.0, 0]`, einen Radius von 1.2 und einen Überstreichungswinkel von `PI`; er zeichnet einen oberen Halbkreis und markiert den Mittelpunkt gelb.
- In der Mitte teilen sich zwei `ArcBetweenPoints` ihre Endpunkte, wobei `angle` beim einen positiv und beim anderen negativ ist: Der positive Winkel verläuft vom Start aus gegen den Uhrzeigersinn und ergibt ein „Tal“, das an beiden Enden hoch und in der Mitte tief ist; der negative Winkel verläuft im Uhrzeigersinn und ergibt einen „Hügel“, der in der Mitte hoch und an den Enden tief ist.
- Rechts werden zuerst zwei sich schneidende graue gestrichelte Linien gezeichnet, dann konstruiert `TangentialArc` einen Eckbogen mit Radius 0.9 am Schnittpunkt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> Hinweis:
>
> - `TangentialArc` erwartet zwei **`Line`-Objekte** (er berechnet den Schnittpunkt intern, um das Bogenzentrum festzulegen); keine Richtungsvektoren übergeben. Sein `radius` hat keinen Standardwert, und ihn zu vergessen führt sofort zu einem `TypeError`.
> - Um `Arc` woanders zu zeichnen, ist `arc_center=` intuitiver, als ihn zu zeichnen und anschließend mit `shift` zu verschieben.
> - Die Krümmungsregel für `ArcBetweenPoints`: Wenn die beiden Endpunkte auf gleicher Höhe liegen und von links nach rechts betrachtet werden, verläuft ein positiver `angle` gegen den Uhrzeigersinn und ergibt ein „Tal unten“, während ein negativer `angle` im Uhrzeigersinn verläuft und einen „Hügel oben“ ergibt.

### CurvedArrow (in `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (in `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | required | Start / Ende des gekrümmten Pfeils |
| `angle` | `float` | `TAU/4` | (von `ArcBetweenPoints` geerbt) Krümmungswinkel: positiv = Bogen gegen den Uhrzeigersinn, negativ = Krümmung in die andere Richtung |
| `radius` | `float \| None` | `None` | (geerbt) expliziter Radius; `None` leitet ihn aus `angle` ab |
| `**kwargs` | — | — | alles Weitere wird an den Bogen und die Spitze weitergegeben: `color`, `stroke_width`, …; zum Ändern der Spitzenform siehe [Pfeilspitzen](02b-Linien-und-Pfeile-2-die-Basisklasse-für-Spitzen-und-sieben-Pfeilspitzenformen.md) |

> **Rückgabe**: ein Bogenobjekt mit einer Pfeilspitze. `CurvedDoubleArrow` hat an beiden Enden eine Spitze und ist ansonsten genau wie `CurvedArrow`.

#### Beispiel: ein- und doppelköpfige gekrümmte Pfeile

Drei gekrümmte Pfeile nebeneinander: die Standardkrümmung (positiver `angle`, senkt sich zu einem Tal ab), ein negativer `angle`, der in die andere Richtung krümmt (wölbt sich zu einem Hügel auf), und ein `CurvedDoubleArrow` mit einer Spitze an beiden Enden.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # Standardwinkel=TAU/4: senkt sich zu einem Tal ab
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # die Beschriftung über dem Pfeil platzieren
        win.play(Create(ca1), FadeIn(l1), run_time=1.5)   # den gekrümmten Pfeil mit Standardkrümmung zeichnen

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # negativer Winkel: Die Krümmung kehrt sich um (wölbt sich zu einem Hügel auf)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # die Beschriftung darunter platzieren (die Kurve ist in der Mitte hoch und an den Enden tief)
        win.play(Create(ca2), FadeIn(l2), run_time=1.5)   # den gekrümmten Pfeil mit umgekehrter Krümmung zeichnen

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # eine Spitze an beiden Enden
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # die Beschriftung in das Tal setzen (die konkave Seite, damit sie im Bild bleibt)
        win.play(Create(cda), FadeIn(l3), run_time=1.5)   # den doppelköpfigen gekrümmten Pfeil zeichnen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Drei gekrümmte Pfeile werden von oben nach unten angeordnet.

- Der erste verwendet die Standardwerte (`angle=TAU/4`, Verlauf gegen den Uhrzeigersinn) und senkt sich zwischen den beiden Endpunkten zu einem „Tal“ ab.
- Der zweite übergibt `angle=-TAU/4`: gleiche Endpunkte, aber die Krümmung kehrt sich um und er wölbt sich zu einem „Hügel“ auf.
- Der dritte, `CurvedDoubleArrow`, hat dieselbe Form wie der erste, aber zusätzlich an jedem Ende eine Pfeilspitze, um eine „beidseitige Beziehung“ auszudrücken; seine Beschriftung liegt auf der konkaven Seite des Tals.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> Hinweis: Für einen geraden Pfeil verwenden Sie `Arrow` (siehe [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md)); `CurvedArrow` ist die Version „mit Krümmung“, und die Krümmung wird nur durch Vorzeichen und Größe von `angle` bestimmt. Um die Krümmung deutlicher zu machen, erhöhen Sie `angle` (etwa `PI`) oder übergeben Sie direkt `radius`.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (wird als `1.0` behandelt) | (`Circle`) Radius; eine beliebige positive Zahl |
| `color` | `ManimColor` | `RED` | (`Circle`) Konturfarbe — beachten Sie, dass der Standard **rot** ist und standardmäßig **keine Füllung** vorhanden ist |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) Mittelpunkt des Punkts |
| `radius` | `float` | `0.08` | (`Dot`) Radius; `0.12` ~ `0.2` ist für Annotationen üblich |
| `stroke_width` | `float` | `0` | (`Dot`) Konturbreite; standardmäßig keine Kontur |
| `fill_opacity` | `float` | `1.0` | (`Dot`) Füllopazität; `<1` ergibt einen halbtransparenten Punkt |
| `color` | `ManimColor` | `WHITE` | (`Dot`) Füllfarbe |

> **Rückgabe**: ein Kreis- / Punktobjekt. Häufige `Circle`-Methoden: `surround(mobject)` (skaliert ihn, bis er ein beliebiges Objekt umschließt), `point_at_angle(angle)` (einen Punkt auf dem Kreis entnehmen), `Circle.from_three_points(p1, p2, p3)` (der Kreis durch drei Punkte).

#### Beispiel: `surround` und Punktauswahl auf einem Kreis, der standardmäßige rote Kreis und drei Punkte

Links umschließt ein kleiner Kreis per `animate.surround(sq, buffer_factor=1.4)` ein Quadrat locker (der Standard 1.2 schmiegt sich enger an; 1.4 lässt einen deutlichen Abstand) und ein gelber Punkt wird bei 45° auf dem Kreis fixiert; in der Mitte zeigt ein bloßes `Circle()` „Standardradius 1, rote Kontur“; rechts demonstrieren drei `Dot`s den Standardstil, einen skalierten und umgefärbten sowie einen halbtransparenten.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Circle.surround(): einen Kreis skalieren, bis er ein beliebiges Objekt umschließt ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # das Quadrat, das umschlossen werden soll
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # der Kreis umschließt es anfangs nicht
        l1 = VGroup(
            Text("Circle.surround(sq,", font_size=22, color=GREY_B),
            Text("buffer_factor=1.4)", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(sq, DOWN, buff=1.0)   # two label lines below the circle, clear of the ring and left edge
        self.add(sq)   # das Quadrat zuerst statisch zur Szene hinzufügen
        win.play(FadeIn(cir), run_time=1.0)   # zuerst den kleinen Kreis sehen, der nichts umschließt
        win.play(cir.animate.surround(sq, buffer_factor=1.4), run_time=1.5)   # the circle moves and scales until it just encloses the square (1.2x margin)
        win.play(FadeIn(l1), run_time=0.8)   # die Beschriftung einblenden
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # einen Punkt bei 45° auf dem Kreis entnehmen
        win.play(FadeIn(pdot), run_time=0.8)   # diesen Punkt auf dem Kreis markieren

        # —— Circle-Standardwerte: radius=None bedeutet 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # Standard: Radius 1, rote Kontur
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # die Beschriftung unter dem roten Kreis platzieren
        win.play(Create(red_c), FadeIn(l2), run_time=1.3)   # den standardmäßigen roten Kreis zeichnen

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # Standard: Radius 0.08, weiß gefüllt
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # ein größerer orangefarbener Punkt
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # ein halbtransparenter türkisfarbener Punkt
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # die Beschriftung unter dem mittleren Punkt platzieren (frei von der Beschriftung des roten Kreises)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=1.0)   # alle drei Punkte zusammen einblenden
        win.play(FadeIn(l3), run_time=0.8)   # die Beschriftung einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Frame ist von links nach rechts in drei Blöcke aufgeteilt.

- Links erscheint zuerst das Quadrat, ein kleiner Kreis, der „nichts umschließt“, kommt von oben hinzu, dann verschiebt und skaliert `surround(sq, buffer_factor=1.4)` den Kreis, bis er das Quadrat locker umschließt (der Standard `buffer_factor=1.2` schmiegt sich enger an, während 1.4 einen deutlichen Abstand zwischen den Ecken des Quadrats und dem Kreis lässt); anschließend markiert `point_at_angle(45°)` den Umfang gelb.
- Der mittlere `Circle()` übergibt überhaupt keine Argumente und zeigt das Standardaussehen „Radius 1, rote Kontur, keine Füllung“.
- Rechts folgen drei Punkte von links nach rechts: der standardmäßige weiße Punkt, ein größerer umgefärbter orangefarbener Punkt und ein halbtransparenter türkisfarbener Punkt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> Hinweis:
>
> - `Circle.surround` nimmt `buffer_factor` (Standard `1.2`; größer lässt mehr Platz, wie `1.4` im Beispiel), nicht `buff`; es umschließt das Objekt selbst, nicht seine Beschriftung.
> - `Circle` hat standardmäßig **keine Füllung**, nur eine Kontur; für einen gefüllten Kreis rufen Sie selbst `.set_fill(colour, opacity)` auf.
> - Die Standardfarbe von `Circle` ist **rot**; verwechseln Sie sie nicht mit „standardmäßig weiß“.
> - Der Standardradius von `Dot` beträgt nur 0.08 und ist auf einem 1080p-Frame winzig; für Endpunkte und Knotenannotationen beginnen Sie mit `radius=0.12`.

---

Siehe auch: [Grundformen fortgeschritten](01b-Grundformen-2-Beschriftungspunkte-Kreisringsektoren-und-freie-Kurven.md) · [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md) · [Polygone und Sterne](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
