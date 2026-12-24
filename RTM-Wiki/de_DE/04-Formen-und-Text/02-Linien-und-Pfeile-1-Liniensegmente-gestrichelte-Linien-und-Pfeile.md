# Linien und Pfeile (1): Liniensegmente, gestrichelte Linien und Pfeile

„Linien“ und „Pfeile“ sind zwei Arten grundlegender Bausteine: die `Line`-Familie (gerade Linien, geschwungene Linien, gestrichelte Linien, Tangenten, rechtwinklige Knicke) und die `Arrow`-Familie (Pfeile mit einer bzw. zwei Spitzen, Vektoren). Diese Klassen sind alle in `mobject/geometry/line.py` definiert und nehmen alle Füll- und Konturstile an (siehe [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)); Pfeile können außerdem ihre Spitzenform ändern (siehe [Pfeilspitzen](02b-Linien-und-Pfeile-2-die-Basisklasse-für-Spitzen-und-sieben-Pfeilspitzenformen.md)).

Auf dem Renderpfad:

- `Line` / `DashedLine` / `Arrow` verwenden den nativen Pfad (Kernklassen bereits render-verifiziert, 2026-10-11);
- `TangentLine` (`line.py:413`, eine `Line`-Unterklasse) verwendet das native `_send_line` (`paint.py:996`);
- `Vector` / `DoubleArrow` (`line.py:714/819`, `Arrow`-Unterklassen) verwenden das native `_send_arrow` (`paint.py:967`; `DoubleArrow` hat außerdem eine eigene `tests/test_double_arrow.py`);
- nur `Elbow` (`line.py:465`, ein direkter `VMobject`-Nachkomme) fällt auf den generischen Fallback zurück.

Alle vier wurden mit den beiden Beispielen gerendert und verifiziert.

## Parameter

### Line, DashedLine, TangentLine (in `02-Lines-and-Arrows-lines.mp4`), Elbow (in `02-Lines-and-Arrows-lines.mp4`, generischer Fallback)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

Liniensegmente und gestrichelte Linien (die Positionsargumente von `DashedLine` sind dieselben wie bei `Line`):

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | Start / Ende; **akzeptiert** Koordinaten und auch ein `Mobject` (die Linie heftet sich automatisch an das Objekt) |
| `buff` | `float` | `0` | Einzug an beiden Enden |
| `path_arc` | `float` | `0` | Winkel (Bogenmaß), der das Segment zu einem Bogen biegt; `0` ist eine gerade Linie, und das Vorzeichen steuert die Biegerichtung |
| `dash_length` | `float` | `0.05` | (`DashedLine`) Länge jedes durchgezogenen Strichs |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) der **Anteil des durchgezogenen Teils einer Periode aus „Strich + Lücke“**: `0.5` macht Striche und Lücken gleich lang, und je näher an 1, desto durchgehender wirkt es |

> **Rückgabe von Line / DashedLine**: ein Linienobjekt (`Line` erbt von `VMobject`). Seit 0.21 hat `DashedLine` nur noch die beiden oben genannten Strichparameter — es gibt kein `num_dashes=` (kopieren Sie keine alten Referenzen; es wird entweder von `**kwargs` verschluckt oder löst eine Ausnahme aus).

Tangenten und rechte Winkel:

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | erforderlich | (`TangentLine`) die Kurve, deren Tangente genommen wird (jedes `VMobject` funktioniert) |
| `alpha` | `float` | erforderlich | (`TangentLine`) Positionsverhältnis entlang der Kurve; `0` ist der Anfang, `1` das Ende, der Mittelpunkt ist `0.5` |
| `length` | `float` | `1` | (`TangentLine`) Gesamtlänge des Tangentensegments |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) Schrittweite der numerischen Differentiation; **nicht ändern** |
| `width` | `float` | `0.2` | (`Elbow`) Länge der beiden kurzen Segmente |
| `angle` | `float` | `0` | (`Elbow`) Gesamtdrehung (Bogenmaß); `PI/2` dreht ihn um 90°, um die Ausrichtung zu ändern |

> **Rückgabe von TangentLine / Elbow**: ein Objekt aus einem geraden Segment.

#### Beispiel: gerade, gebogen, gestrichelt, dazu eine Tangente und ein rechter Winkel

Die linke Spalte enthält von oben nach unten vier Linien: die standardmäßige gerade Linie, einen Bogen, der aus denselben Endpunkten mit `path_arc=0.6` gebogen wird, und eine türkisfarbene gestrichelte Linie mit `dash_length=0.15`; oben rechts trägt ein Bogen in seinem Mittelpunkt eine rote Tangente, und unten rechts sind zwei `Elbow`s mit `angle=0` und `angle=PI/2` gezeichnet.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Line: start und end + path_arc biegt die "gerade Linie" ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # standardmäßig path_arc=0: gerade
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=1.2)   # die gerade Linie + Beschriftung zeichnen

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # dieselben Endpunkte, path_arc≠0 biegt sie zu einem Bogen
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=1.2)   # den Bogen + Beschriftung zeichnen

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # Strich 0.15, durchgezogener Anteil 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=1.2)   # die gestrichelte Linie + Beschriftung zeichnen

        # —— TangentLine: die Tangente an die Kurve bei alpha ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # einen Bogen oben rechts platzieren
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # die Tangente am Mittelpunkt des Bogens (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # unterhalb der Tangente
        win.play(Create(arc), run_time=1.0)   # zuerst den Bogen zeichnen
        win.play(Create(tl), FadeIn(c4), run_time=1.2)   # dann die Tangente + Beschriftung

        # —— Elbow: eine rechtwinklige Ecke (angle dreht die Richtung) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # ursprüngliche Ausrichtung
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # um 90° gedreht
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=1.0)   # beide Ecken erscheinen gemeinsam
        win.play(FadeIn(c5), run_time=0.8)   # die Beschriftung einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Frame ist in drei Blöcke aufgeteilt.

- Die drei Linien in der linken Spalte teilen sich ein Endpunktpaar: Die erste verwendet die Standardwerte (eine gerade gelbe Linie), die zweite fügt nur `path_arc=0.6` hinzu und biegt sich zu einem orangefarbenen Bogen, und die dritte, eine `DashedLine`, erzeugt eine türkisfarbene gestrichelte Linie mit `dash_length=0.15`.
- Oben rechts wird zuerst ein blauer Bogen gezeichnet, dann eine rote Tangente der Länge 2,4 am Mittelpunkt des Bogens (`alpha=0.5`) erzeugt.
- Unten rechts stellen zwei rechtwinklige Knicke — einer in ursprünglicher Ausrichtung und einer um 90° gedreht — die Wirkung von `angle` direkt gegenüber.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> Hinweis:
>
> - Wenn `start` / `end` ein `Mobject` erhalten, heftet sich die Linie an das Objekt (sehr verbreitet für „Verbindungslinien“).
> - Die Biegerichtung von `path_arc` wird durch das Vorzeichen bestimmt — positiv und negativ biegen zu entgegengesetzten Seiten.
> - `alpha` von `TangentLine` ist ein **Kurvenparameter-Verhältnis**, keine x-Koordinate — wenn die Kurve weit ausschweift, ist der „Mittelpunkt“ nicht unbedingt der geometrische Mittelpunkt.
> - `Elbow` ist standardmäßig nur 0,2 lang; er ist eine kleine Eckmarkierung, keine Koordinatenachse.

### Arrow, Vector (in `02-Lines-and-Arrows-arrows.mp4`), DoubleArrow (in `02-Lines-and-Arrows-arrows.mp4`, eigene `tests/test_double_arrow.py`)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) die ersten beiden Positionsargumente sind `start` und `end`, d. h. `Arrow(LEFT*2, RIGHT*2)`; ein `Mobject` funktioniert ebenfalls |
| `stroke_width` | `float` | `6` | Linienbreite (einschließlich des Schafts) |
| `buff` | `float` | `0.25` | Einzug an beiden Enden — beachten Sie, dass der Standardwert von `Arrow` **0.25** ist (bei `Line` ist er 0), sodass die Spitze vollständig innerhalb des Endpunkts endet |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | Obergrenze für Spitzenlänge / Pfeillänge; je kürzer der Pfeil, desto stärker schrumpft die Spitze automatisch, **nicht von Hand justieren** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | Obergrenze für Konturbreite / Pfeillänge, damit ein kurzer Pfeil nicht zu einem „dicken Klumpen“ wird; **nicht von Hand justieren** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) Richtung / Endkoordinaten, die vom Ursprung aus zeigen |
| `buff` | `float` | `0` | (`Vector`) Einzug am Start; standardmäßig beginnt er direkt im Ursprung |

> **Rückgabe**: eine Linie mit einer Pfeilspitze. Häufige Methoden: `Arrow.scale(factor, scale_tips=True)` (ob die Spitze mit skaliert wird), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` gibt eine Beschriftung der Endkoordinaten zurück (eine `Matrix`). `DoubleArrow` nimmt genau dieselben Parameter wie `Arrow`, hat nur an beiden Enden eine Spitze.

#### Beispiel: ein normaler Pfeil, ein kurzer dicker Pfeil, ein doppelköpfiger und eine Vektor-Koordinatenbeschriftung

Vier Pfeilgruppen:

- ein blauer `Arrow` mit normaler Länge;
- ein roter Pfeil, der kurz und dick ist — die `max_*_ratio`-Obergrenzen verkleinern die Spitze und begrenzen die Konturbreite automatisch, sodass Kopf und Schaft im Verhältnis bleiben;
- ein violetter `DoubleArrow`, der eine Maßlinie zeigt;
- zwei `Vector`s darunter; der rechte beschriftet `(2, 1)` neben seinem Endpunkt mit `coordinate_label()`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Arrow: Die Verhältnisse werden automatisch gesteuert, eine kurze Linie wirkt nie kopflastig ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # normale Länge
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=1.3)   # den normalen Pfeil + Beschriftung zeichnen

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # kurz und dick: Das Spitzenverhältnis wird automatisch begrenzt
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=1.3)   # den kurzen dicken Pfeil + Beschriftung zeichnen

        # —— DoubleArrow: eine Spitze an beiden Enden ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # doppelköpfig (eine Maßlinie, nach rechts verschoben, um Platz für die Koordinatenbeschriftung zu schaffen)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=1.3)   # den doppelköpfigen Pfeil + Beschriftung zeichnen

        # —— Vector: beginnt im Ursprung + coordinate_label beschriftet die Koordinaten ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # Richtungsvektor (vom "Ursprung" in Richtung direction)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=1.3)   # den Vektor + Beschriftung zeichnen

        v2 = Vector([2, 1, 0], color=TEAL)   # im Ursprung platzieren: coordinate_label rundet die Weltkoordinaten des Endpunkts
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # (2, 1) neben dem Endpunkt beschriften
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=1.0)   # den Vektor zeichnen
        win.play(FadeIn(lab), FadeIn(c5), run_time=1.0)   # die Koordinatenbeschriftung + Beschriftung
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Vier Pfeilgruppen erscheinen nacheinander.

- Die erste Zeile ist ein blauer normaler Pfeil (`buff=0` sorgt dafür, dass die Spitze mit dem Endpunkt abschließt).
- Der rote Pfeil in der zweiten Zeile ist nur 3,2 lang, erhält aber `stroke_width=14` — die `max_*_ratio`-Obergrenzen verkleinern die Spitze und begrenzen die Konturbreite automatisch, sodass er trotzdem ausgewogen wirkt.
- Der violette `DoubleArrow` oben rechts hat an beiden Enden eine Spitze und ist die Standardmethode, um einen „Abstand zwischen zwei Punkten“ zu annotieren.
- Von den beiden `Vector`s darunter platziert der zweite mit `coordinate_label()` eine Koordinatenbeschriftung `(2, 1)` neben seiner Pfeilspitze.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Standardwert von `buff` bei `Arrow` ist **0.25** (bei `Line` ist er 0); damit die Spitze genau am Endpunkt anliegt, schreiben Sie ausdrücklich `buff=0`.
> - Die beiden `max_*_ratio`-Parameter sind ein „Sicherheitsnetz“ — sie sind der einzige Grund, warum ein kurzer dicker Pfeil nicht verformt wird, daher **nicht** verringern.
> - `Vector` entsteht im Ursprung mit `buff=0`; um ihn zu verschieben, verwenden Sie `.shift(...)`; `coordinate_label()` gibt eine gewöhnliche `Matrix` zurück, die Sie selbst mit `.next_to(...)` platzieren (was das Beispiel tut).
> - **Stolperfalle**: `coordinate_label()` beschriftet die **aktuellen Weltkoordinaten des Endpunkts** und rundet sie, weil `integer_labels=True` — das Beispiel setzt den Vektor absichtlich in den Ursprung, damit der Endpunkt genau `(2,1)` ist; wenn Sie ihn vor dem Beschriften mit `.shift(...)` verschieben, wird die verschobene Koordinate beschriftet (beim Testen hat diese Seite einmal nach `shift([2.8,-2.6])` `(5, -2)` beschriftet).

---

Siehe auch: [Pfeilspitzen](02b-Linien-und-Pfeile-2-die-Basisklasse-für-Spitzen-und-sieben-Pfeilspitzenformen.md) · [Winkel und Callout-Boxen](04-Winkel-und-Callout-Boxen-1-Winkel-und-Hervorhebungsboxen.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
