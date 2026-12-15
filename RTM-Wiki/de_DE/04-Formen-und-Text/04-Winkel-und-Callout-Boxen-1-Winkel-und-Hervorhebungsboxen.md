# Winkel und Callout-Boxen (1): Winkel und Hervorhebungsboxen

`Angle`/`RightAngle` befinden sich in `line.py`, die Callout-Box-Klassen in `shape_matchers.py`. Jedes Beispiel ändert jeden der **befüllbaren Parameter** der Funktion einmal, in einem Video zur Vergleichbarkeit aneinandergereiht.

## Parameter

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `line1` | `Line` | erforderlich | die erste Seite. **Akzeptiert** jede `Line`/`Arrow` (im Beispiel starten beide Seiten am selben Punkt) |
| `line2` | `Line` | erforderlich | die zweite Seite. Ein Objekt kann nur zum Markieren eines Winkels verwendet werden; um zwei Winkel zu markieren, übergeben Sie zwei Kopien |
| `radius` | `float \| None` | `None` | Radius des Markierungsbogens. **Akzeptiert** jede positive Zahl; wenn ausgelassen, wird er aus den beiden Seiten abgeleitet (das Beispiel verwendet 0.45 bis 1.5 über drei Fälle) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | eines von vier Quadranten wählen: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; das Beispiel zeichnet alle vier |
| `other_angle` | `bool` | `False` | die andere Seite (den überstumpfen Winkel) zeichnen. Das Beispiel liefert den großen roten Bogen für `True` |
| `dot` | `bool` | `False` | einen Punkt innerhalb des Bogens hinzufügen (um die „Größe des Winkels“ anzugeben) |
| `dot_radius` | `float \| None` | `None` | Punktradius; wenn ausgelassen, beträgt er 1/10 des Bogenradius |
| `dot_distance` | `float` | `0.55` | relative Punktposition: 0 am Scheitelpunkt, 1 auf dem Bogen |
| `dot_color` | `ManimColor` | `WHITE` | Punktfarbe (das Beispiel verwendet einen gelben Punkt) |
| `elbow` | `bool` | `False` | einen rechtwinkligen Knick anstelle eines Bogens verwenden (der einfachste Weg, einen rechten Winkel zu zeichnen) |
| `get_value(degrees=False)` | Methode | — | **nicht verwenden**: ein Upstream-Fehler in ManimCE 0.21 — `Angle` hat kein `angle_value`-Attribut, daher stürzen beide Engines ab. Um den Winkel zu lesen, verwenden Sie die Differenz der `get_angle()` der beiden Seiten (genau das macht der letzte Block des Beispiels) |

#### Beispiel: Radius / vier Quadranten / überstumpfer Winkel / Punkt / rechtwinkliger Knick

Vier `quadrant`-Werte in einer Reihe, dann `other_angle=True`, die `dot`-Familie und `elbow=True` der Reihe nach, jede Zelle mit einer Parameterbeschriftung.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— vier Quadrantenwerte: derselbe Winkel, der Markierungsbogen in einem anderen Quadranten gezeichnet ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # der "quadrant"-Parameter
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # der "line1"-Parameter
            l2 = Line(ORIGIN, LEFT * 0.9 + UP * 1.3)   # the "line2" parameter
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # die "radius / quadrant"-Parameter
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.9, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=1.0)   # die Winkel nacheinander zeichnen + Quadrantenbeschriftungen

        # —— other_angle (der überstumpfe Winkel) + die dot-Familie: einen Punkt innerhalb des Bogens hinzufügen und Radius/Position/Farbe ändern ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # der "other_angle=True"-Parameter
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.9, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # überstumpfer Winkel + Beschriftung

        l1b = Line(ORIGIN, RIGHT * 1.6)   # eine weitere Kopie der zweiten Seite (ein Objekt kann nur einen Winkel markieren)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # die "dot / dot_radius / dot_distance / dot_color"-Parameter
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.9, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # mit Punkt + Beschriftung

        # —— elbow=True: einen rechtwinkligen Knick anstelle eines Bogens verwenden; get_value() liest den Winkelwert aus ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # der "elbow=True"-Parameter
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() ist in ManimCE 0.21 upstream defekt (Angle hat kein angle_value-Attribut,
        # beide Engines stürzen ab), daher lesen wir hier denselben Wert aus der Differenz der Richtungswinkel der beiden Seiten
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # die Differenz der beiden Richtungswinkel = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=1.2)   # Knick + Winkelanzeige
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: Angle.from_three_points —— ein Winkel aus drei Punkten ======
```

Was dieser Code tut: Die erste Reihe besteht aus vier Gruppen mit denselben beiden Seiten, wobei nur `quadrant` geändert wird, sodass die Markierungsbögen der vier Quadranten nacheinander erscheinen — ein Blick zeigt, dass dieser Parameter auswählt, „auf welcher Seite der Bogen gezeichnet wird“. Danach:

- `other_angle=True` zeichnet den roten überstumpfen Winkel auf der anderen Seite;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` platzieren einen Punkt innerhalb des Bogens, dessen Position, Größe und Farbe alle einstellbar sind;
- zuletzt ersetzt `elbow=True` den Bogen durch einen rechtwinkligen Knick und liest `90.0` aus der Differenz der Richtungswinkel der beiden Seiten in die Beschriftung (`get_value()` selbst ist upstream defekt, siehe die Parametertabelle).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> Hinweis: Wenn `radius` weggelassen wird, wird er aus den beiden Seiten abgeleitet; bei sehr kurzen Seiten klebt der Markierungsbogen am Scheitelpunkt, daher übergeben Sie ihn explizit, wenn Sie eine feste Größe wünschen; `quadrant` und `other_angle` sind zwei verschiedene Dinge — Ersterer wählt den Quadranten, Letzterer wählt „die Seite des Ergänzungswinkels“, und zusammen decken sie jede Art ab, die vier Richtungen zu zeichnen.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | erforderlich | Endpunkt der ersten Seite (nicht der Scheitelpunkt) |
| `B` | `Point3DLike` | erforderlich | der **Scheitelpunkt**: der Winkel wird bei B markiert, und die beiden Seiten sind B→A und B→C |
| `C` | `Point3DLike` | erforderlich | Endpunkt der zweiten Seite |
| `**kwargs` | — | — | die übrigen Parameter sind dieselben wie bei `Angle` (das Beispiel gibt `radius=0.7, color=GOLD` an) |

#### Beispiel: einen Winkel aus drei Punkten markieren

Drei weiße Punkte platzieren A/B/C auf dem Bildschirm, und der Winkel wird am mittleren Punkt B markiert — Sie müssen nicht zuerst eine `Line` zeichnen.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # der "A"-Parameter: Startpunkt
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # der "B"-Parameter: Scheitelpunkt
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # der "C"-Parameter: Endpunkt
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # die drei Eckpunkte mit kleinen Punkten markieren
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # ein Winkel aus drei Punkten (B ist der Scheitelpunkt)
        names = VGroup(
            Text("A", font_size=24, color=WHITE).next_to(dots[0], DOWN, buff=0.2),
            Text("B", font_size=24, color=GOLD).next_to(dots[1], DOWN, buff=0.2),
            Text("C", font_size=24, color=WHITE).next_to(dots[2], UP, buff=0.2),
        )   #label A / B / C: B is the vertex
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), FadeIn(names), run_time=0.9)   # show the dots first
        win.play(Create(ang), FadeIn(cap), run_time=1.3)   # dann den Winkel zeichnen
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: RightAngle —— Länge und Farbe der Rechtwinkelmarkierung =====
```

Was dieser Code tut: `a`/`b`/`c` sind drei Bildschirmkoordinaten; zuerst zeichnet `FadeIn(dots)` die drei Punkte (damit Sie die Positionen prüfen können), dann `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — beachten Sie, dass der **Winkel am mittleren Punkt B markiert wird**, wobei die beiden Seiten B→A und B→C sind. `**kwargs` ist genau dasselbe wie bei `Angle`, daher funktionieren Radius, Farbe, `dot` und Ähnliches weiterhin.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> Hinweis: Die Reihenfolge der drei Punkte ist A (ein Punkt auf der einen Seite) → B (der Scheitelpunkt) → C (ein Punkt auf der anderen Seite), legen Sie den Scheitelpunkt also in die Mitte; vertauschen Sie die Reihenfolge, wird der Winkel an einem anderen Punkt markiert, was das Bild sofort zeigt.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `line1` | `Line` | erforderlich | die erste Seite |
| `line2` | `Line` | erforderlich | die zweite Seite |
| `length` | `float \| None` | `None` | Seitenlänge der kleinen quadratischen Ecke. **Akzeptiert** jede positive Zahl; wenn ausgelassen, wird sie aus den beiden Seiten abgeleitet (das Beispiel verwendet 0.25 / 0.6 / ausgelassen) |
| `**kwargs` | — | — | gängige Parameter wie Farbe (das Beispiel verwendet Rot/Grün/Blau) |

#### Beispiel: eine kleine quadratische Ecke von 0.25 / 0.6 / Standard

Drei identische rechte Winkel, wobei nur `length` und die Farbe geändert werden: `0.25`, `0.6` und nicht übergeben (automatisch).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— length explizit als 0.25 / 0.6, mit unterschiedlichen Farben ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # der "length=0.25"-Parameter
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # kleine Rechtwinkelmarkierung + Beschriftung

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # der "length=0.6"-Parameter
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # große Rechtwinkelmarkierung + Beschriftung

        # —— length weggelassen: aus den beiden Seiten abgeleitet ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # length nicht übergeben (Standard None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=1.0)   # automatische Länge + Beschriftung
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: SurroundingRectangle —— Farbe / buff / Eckenradius ======
```

Was dieser Code tut: drei rechte Winkel nebeneinander; `length` geht von 0.25 über 0.6 bis ausgelassen, und die kleine quadratische Ecke wächst mit dem Parameter und nimmt schließlich eine aus den beiden Seiten abgeleitete Größe an; die Farben sind Rot/Grün/Blau, um zu bestätigen, dass `**kwargs` wie gewohnt funktioniert. Es ist eine Kurzform für `Angle(..., elbow=True)`, und einen rechten Winkel auf diese Weise zu zeichnen ist weniger mühsam, als den Bogenradius von Hand abzustimmen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> Hinweis: `length` ist die **Seitenlänge** der beiden kurzen Kanten der quadratischen Ecke (kein Radius); machen Sie sie zu groß, überschreitet sie die Länge der beiden Seiten selbst, sodass es aussieht, als „umwickle“ sie den Winkel; wenn die beiden Seiten besonders kurz sind, übergeben Sie einen kleineren expliziten Wert.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | erforderlich | die einzurahmenden Objekte; **akzeptiert** eine beliebige Anzahl; bei mehreren Objekten wird die **Gesamt-Bounding-Box** verwendet (das Beispiel gibt einmal eines und einmal zwei an) |
| `color` | `ManimColor` | `PURE_YELLOW` | Frame-Farbe (das Beispiel verwendet einmal Rot und einmal Petrol) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | Abstand zum Objekt; Sie können auch ein `(horizontal, vertical)`-Paar übergeben |
| `corner_radius` | `float` | `0.0` | Eckenradius; 0 bedeutet scharfe Ecken |

#### Beispiel: ein einzelnes Objekt / ein großer buff mit abgerundeten Ecken / zwei Objekte

Von links nach rechts: der Standard-Frame, `buff=0.45` plus abgerundete Ecken und „zwei Objekte gemeinsam einrahmen“ (die Gesamt-Bounding-Box).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— ein einzelnes Objekt: standardmäßig leuchtendes Gelb, buff 0.1, keine abgerundeten Ecken ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # der "*mobjects"-Parameter mit nur einem Objekt
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)   # zuerst das eingerahmte Objekt zeichnen
        win.play(Create(f1), FadeIn(cap), run_time=1.0)   # dann den Standard-Frame + Beschriftung hinzufügen

        # —— ein größerer buff + abgerundete Ecken + eine andere Farbe ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # die "color / buff / corner_radius"-Parameter
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(f2), FadeIn(cap2), run_time=1.0)   # ein breiter, abgerundeter Frame + Beschriftung

        # —— mehrere Objekte: die Gesamt-Bounding-Box verwenden ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # der "*mobjects"-Parameter mit zwei Objekten: die Gesamt-Bounding-Box
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.9)
        win.play(Create(f3), FadeIn(cap3), run_time=1.0)   # Gesamt-Bounding-Box + Beschriftung
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: BackgroundRectangle —— Hintergrund / Kontur / Deckkraft / buff ===
```

Was dieser Code tut: Drei Frames erscheinen nacheinander.

- Der erste übergibt nichts und erhält das standardmäßige leuchtende Gelb, buff 0.1, scharfe Ecken.
- Der zweite erhöht `buff` auf 0.45, setzt `corner_radius` auf 0.25 und wechselt zu Rot, sodass der Frame deutlich weiter vom Objekt entfernt ist und abgerundete Ecken hat.
- Der dritte übergibt zwei Objekte gleichzeitig (ein Dreieck + einen Punkt) und der Frame umschließt beide — egal wie viele Objekte `*mobjects` sammelt, es wird die Gesamt-Bounding-Box verwendet.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> Hinweis: `buff` kann auch ein `(horizontal, vertical)`-Paar sein, um die beiden Richtungen getrennt abzustimmen; der Frame zeichnet nur eine Kontur (keine Füllung), daher blockiert das Überlagern auf einem Objekt den Inhalt nicht — wenn Sie wirklich blockieren möchten, kombinieren Sie es mit `z_index` oder wechseln Sie zu `BackgroundRectangle`.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | erforderlich | die zu hinterlegenden Objekte; mehrere sind erlaubt (als eine Bounding-Box hinterlegt) |
| `color` | `ManimColor \| None` | `None` (als Schwarz behandelt) | Hintergrundfarbe; wenn ausgelassen, ist es ein schwarzer Hintergrund, gut um die Lesbarkeit auf einem dunklen Bild zu verbessern |
| `stroke_width` | `float` | `0` | Konturbreite des Hintergrundblocks; 0 bedeutet keine Kontur |
| `stroke_opacity` | `float` | `0` | Konturdeckkraft |
| `fill_opacity` | `float` | `0.75` | Fülldeckkraft; 0.75 = 25 % des Hintergrunds scheinen durch |
| `buff` | `float \| tuple[float, float]` | `0` | um wie viel größer als das Objekt es ist |

#### Beispiel: der standardmäßige schwarze Hintergrund / ein getönter mit Kontur / ein größerer buff

Drei Hintergründe: der Standard (75 % Schwarz), ein violetter mit einer halbtransparenten Kontur und ein petrolfarbener mit einem größeren `buff`, einem Ring, der größer als der Text ist.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Standard: ein 75 % opaker schwarzer Hintergrund unter weißem Text ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # Standardparameterwerte: color=None (als Schwarz behandelt), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.9)   # zuerst den Hintergrund legen
        win.play(FadeIn(t1), run_time=0.9)   # dann den Text hinzufügen

        # —— die Farbe ändern + eine Kontur hinzufügen + die Deckkraft abstimmen ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # die "color / stroke_width / stroke_opacity / fill_opacity"-Parameter
        win.play(FadeIn(b2), run_time=0.9)
        win.play(FadeIn(t2), run_time=0.9)

        # —— ein größerer buff: der Hintergrund ist ein Ring, der größer als der Text ist ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # der "buff=0.35"-Parameter
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.9)
        win.play(FadeIn(t3), run_time=0.9)   # der Hintergrund ist ein Ring, der größer als der Text ist
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 6: Cross / Underline —— zwei Möglichkeiten zu negieren ====================
```

Was dieser Code tut: Jeder Block ist „zuerst den Hintergrundblock mit `FadeIn` einblenden, dann den Text mit `FadeIn` einblenden“, und diese Reihenfolge ist die Stapelreihenfolge.

- Der erste übergibt nichts: ein 75 % opaker schwarzer Hintergrund (auf einem dunklen Bild nicht unbedingt sichtbar, aber offensichtlich, sobald Sie zu einer helleren Farbe wechseln oder eine Kontur hinzufügen).
- Der zweite wechselt zu Violett, fügt eine 4px-Kontur hinzu und senkt die Füllung auf 0.5.
- Der dritte setzt `buff` auf 0.35, sodass der Hintergrundblock ringsum größer als der Text ist.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> Hinweis: Der Hintergrund ist ein **unabhängiges mobject**, daher müssen Sie es später sortieren lassen (`add`-Reihenfolge oder `z_index`), um etwas bereits in der Szene Befindliches zu überdecken; das standardmäßige `color=None` wird als Schwarz behandelt und ist auf einem rein schwarzen Hintergrund fast unsichtbar — was genau seinem Einsatz zur „Verbesserung der Lesbarkeit“ auf einem dunklen Bild entspricht.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | das durchzustreichende Objekt: Position und Größe des Kreuzes folgen ihm; wenn ausgelassen, erhalten Sie ein Kreuz in der Standardgröße |
| `Cross.stroke_color` | `ManimColor` | `RED` | Farbe des Kreuzes |
| `Cross.stroke_width` | `float` | `6.0` | Konturbreite |
| `Cross.scale_factor` | `float` | `1.0` | Skalierung relativ zum durchgestrichenen Objekt |
| `Underline.mobject` | `Mobject` | erforderlich | das zu unterstreichende Objekt: die Linienlänge entspricht automatisch seiner Breite |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | vertikaler Abstand zum Objekt |

#### Beispiel: Farbe / Breite / Skalierung des Kreuzes + zwei Unterstreichungs-Buffs

Zwei Kreuze links (Standard vs. ein dickes gelbes, um den Faktor 1.4 skaliert), zwei Unterstreichungen rechts (eng am Text vs. weit davon entfernt).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Cross: Position und Größe werden vom durchgestrichenen Objekt bestimmt ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # der "mobject=sq"-Parameter: das Kreuz sitzt auf dem Quadrat und seine Größe folgt dem Quadrat
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)
        win.play(Create(x1), FadeIn(cap1), run_time=1.0)

        # —— eine andere Farbe / Breite / Skalierung ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # die "stroke_color / stroke_width / scale_factor"-Parameter
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(x2), FadeIn(cap2), run_time=1.0)

        # —— Underline: nur die Breite und buff angeben (die Länge folgt der Breite des Objekts) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # der "buff=0.08"-Parameter
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.9)
        win.play(Create(u1), FadeIn(cap3), run_time=1.0)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # der "buff=0.5"-Parameter: weiter vom Text entfernt
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.9)
        win.play(Create(u2), FadeIn(cap4), run_time=1.0)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das Kreuz von `Cross(sq)` füllt automatisch das Quadrat; das zweite Kreuz wechselt zu Gelb mit Konturbreite 14 und `scale_factor=1.4`, deutlich größer und dicker als der Kreis. `Underline` nimmt nur das Objekt und `buff` — die Linienlänge entspricht immer der Breite des Objekts, daher liegt `buff=0.08` eng am Text und `buff=0.5` weit davon entfernt; nebeneinander machen die beiden den buff-Parameter auf einen Blick offensichtlich.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> Hinweis: Der `scale_factor` von `Cross` ist relativ zur Größe des **durchgestrichenen Objekts**, keine absolute Länge; um Farbe/Breite von `Underline` zu ändern, gehen Sie einfach über `**kwargs` (`color=`, `stroke_width=`) und lassen die Länge unverändert.

---

Siehe auch: [Winkel und Callout-Boxen (2)](04b-Winkel-und-Callout-Boxen-2-beschriftete-Annotationen.md) · [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
