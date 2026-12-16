# Polygone und Sterne (2): Rechtecke und spezielle Polygone

Anknüpfend an [Polygone und Sterne (1)](03-Polygone-und-Sterne-1-die-Polygram-Familie.md): die Rechteckfamilie, abgerundete Ecken, Ausschnitte und konvexe Hüllen. Jedes Beispiel ändert jeden der **einstellbaren Parameter** der Funktion einmal, in einem Video zur besseren Vergleichbarkeit aneinandergereiht.

## Parameter

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | Farbe. **Akzeptiert** jede Farbe (`BLUE`, `"#33AADD"`, (r,g,b)); das erste Rechteck des Beispiels ändert sie |
| `height` | `float` | `2.0` | Höhe. **Akzeptiert** jede positive Zahl; das zweite Rechteck des Beispiels verwendet `height=1.6` |
| `width` | `float` | `4.0` | Breite. **Akzeptiert** jede positive Zahl; das zweite Rechteck des Beispiels verwendet `width=2.4` |
| `grid_xstep` | `float \| None` | `None` | **nicht ändern**: Wenn er gesetzt wird, hängt er eine Gruppe von Gitterlinien-Submobjects in das Rechteck (`submobjects` erhält eine Ebene, und danach verhalten sich `set_color` / `MoveToTarget` / `Create` alle anders als bei einem reinen Rechteck). Eine besser kontrollierbare Möglichkeit, ein „Rechteck mit Gitter“ zu erhalten, ist `VGroup(rectangle, hand-drawn lines)`; das dritte Rechteck des Beispiels setzt ihn nur, um den Effekt zu demonstrieren |
| `grid_ystep` | `float \| None` | `None` | **nicht ändern**: wie oben |
| `mark_paths_closed` | `bool` | `True` | **nicht ändern**: Flag für geschlossene Pfade; eine Änderung beeinflusst den Füllungstest |
| `close_new_points` | `bool` | `True` | **nicht ändern**: ob neue Punkte automatisch schließen |

#### Beispiel: Ändern der Farbe / der Breite und Höhe / Hinzufügen eines internen Gitters

Drei Rechtecke nebeneinander: das Standard-4×2, explizite `width` / `height` und ein internes Gitter mit `grid_xstep` / `grid_ystep`. Die Parameterwerte werden auf jeder Beschriftung ausgegeben.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Standard 4x2 ——
        r1 = Rectangle(color=BLUE)   # der Parameter color: standardmäßig WHITE
        r1.move_to([-4.4, 1.4, 0])   # Standard width=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=1.2)   # das Standardrechteck + Beschriftung zeichnen

        # —— width / height explizit angegeben ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # die Parameter "width / height"
        r2.move_to([0, 1.4, 0])   # schmal und kurz
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=1.2)   # die benutzerdefinierte Größe + Beschriftung zeichnen

        # —— grid_xstep / grid_ystep: ein Gitter im Rechteck zeichnen ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # die Parameter "grid_xstep / grid_ystep"
        r3.move_to([4.4, 1.4, 0])   # das Innere wird in kleine Zellen unterteilt
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=1.2)   # das Rechteck mit Gitter + Beschriftung zeichnen
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: Square —— side_length ist lesbar und schreibbar ============
```

Was dieser Code tut: Alle drei Rechtecke werden mit `Create` gezeichnet, jedes mit einer Beschriftungszeile, die seine Parameterwerte angibt. Das erste verwendet nur `color` (die Größe nimmt den Standard 4×2 an); das zweite ändert `width` / `height` explizit auf 2.4/1.6, sodass man auf einen Blick sieht, dass „Breite und Höhe genau diese beiden Zahlen sind“; das dritte setzt sowohl `grid_xstep=0.8` als auch `grid_ystep=0.6`, wodurch das Rechteck eine zusätzliche Ebene von Gitter-Submobjects im Inneren erhält (weshalb die Tabelle auch dazu rät, sie nicht zu ändern). `mark_paths_closed` / `close_new_points` bleiben bei ihren Standardwerten.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> Hinweis: `width` / `height` sind nur die Größe zum Konstruktionszeitpunkt; um die Größe danach zu ändern, verwenden Sie `scale()` / `stretch()`; nur `grid_*step` hängt Submobjects in das Rechteck, und `get_vertices()`, `Create` sowie `set_color` wirken ebenfalls auf diese Gitterlinien.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | Seitenlänge. Jede positive Zahl kann bei der Konstruktion übergeben werden; **sie ist außerdem ein lesbares und schreibbares Attribut** — das Schreiben von `sq.side_length = 2.6` nach der Konstruktion skaliert die Form an Ort und Stelle auf die neue Seitenlänge (über `scale()`, ohne das Objekt neu aufzubauen). Das Beispiel demonstriert beides |

#### Beispiel: `side_length` bei der Konstruktion übergeben / `side_length` danach ändern

Eines hat den Standardwert 2.0, einem wird bei der Konstruktion 1.2 übergeben, und das dritte schreibt `side_length = 2.6` direkt nach dem Zeichnen.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # Standard side_length=2.0
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=1.2)   # das Standardquadrat + Beschriftung zeichnen

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # der Parameter "side_length"
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=1.2)   # das kleine Quadrat + Beschriftung zeichnen

        # —— side_length ist ein lesbares und schreibbares Attribut: eine Zuweisung ändert die Form an Ort und Stelle ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=1.2)   # zuerst in der Standardgröße zeichnen
        sq3.side_length = 2.6   # Standard 2.0; eine Zuweisung ändert die Form sofort (kein Neuaufbau)
        win.play(Wait(1.6))   # nach der Zuweisung halten, damit die Änderung sichtbar ist
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: RoundedRectangle —— Eckradius (einzeln / vier verschiedene) ==
```

Was dieser Code tut: Die ersten beiden Quadrate unterscheiden sich nur in `side_length` (der Standardwert 2.0 und 1.2), und nebeneinander sieht man, dass die Seitenlänge genau diese eine Zahl ist. Das dritte wird zuerst in der Standardgröße gezeichnet, und nach dem Zeichnen wird `sq3.side_length = 2.6` geschrieben — im Video wächst es an Ort und Stelle, weil der Setter intern `scale()` mit `value / current side length` ausführt. So sind beide Wege, „bei der Konstruktion angeben“ und „danach ändern“, in einem Video deutlich zu sehen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> Hinweis: `side_length` liest den **tatsächlichen Abstand zwischen zwei benachbarten Punkten**, der auch nach einer 3D-Rotation korrekt bleibt; das Schreiben entspricht `scale(new value / old value)`, sodass Füllung und Konturbreite ebenfalls proportional skalieren.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | Eckradius. **Akzeptiert** eine einzelne Zahl (alle vier Ecken mit demselben Radius) oder eine Liste der Länge 4 (in der Reihenfolge oben links → oben rechts → unten rechts → unten links, ein Wert pro Ecke); das Beispiel demonstriert beides |
| `width` / `height` | `float` | `4.0` / `2.0` | von `Rectangle` geerbt; das Beispiel gibt explizit 3.4×1.6 an |

#### Beispiel: ein Radius / ein anderer Radius pro Ecke

Oben ist `corner_radius=0.5` (alle vier Ecken gleich), unten ist `corner_radius=[0.05, 0.35, 0.65, 1.0]` (von oben links nach unten links zunehmend runder).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # der Parameter "corner_radius=0.5"
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=1.2)   # alle vier Ecken mit demselben Radius + Beschriftung

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # der Parameter "corner_radius=[vier Werte]"
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=1.2)   # ein anderer Radius an jeder Ecke + Beschriftung
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: Cutout —— Löcher aus einer Hauptform stanzen ==============
```

Was dieser Code tut: zwei abgerundete Rechtecke derselben Größe 3.4×1.6, deren einziger Unterschied darin besteht, wie `corner_radius` geschrieben wird. Oben wird ein einzelner Wert 0.5 angegeben, sodass alle vier Ecken mit demselben Radius abgerundet werden; unten wird eine Liste mit vier Elementen angegeben, und die Ecken gehen von 0.05 bis 1.0, zunehmend runder, was auf einen Blick zeigt, dass die Listenreihenfolge oben links → oben rechts → unten rechts → unten links ist.

Die abgerundeten Ecken sind echte Bögen (durch Bezier-Tessellierung erzeugt, keine Fasen); die Schreibweise `Rectangle(..., corner_radius=0.3)` wird ebenfalls in diese Klasse umgewandelt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> Hinweis: Wenn der Radius größer als die halbe Breite / halbe Höhe ist, fressen sich die Bögen zweier benachbarter Ecken gegenseitig auf und die Form entartet zu einer „Kapsel“; um den Unterschied zwischen den vier Ecken deutlich zu sehen, vergrößern Sie `width` / `height` und versuchen Sie es erneut.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | erforderlich | die Hauptform. **Akzeptiert** jedes `VMobject`; das Beispiel übergibt ein gefülltes Rechteck |
| `*mobjects` | `VMobject...` | erforderlich | die auszuschneidenden Formen; **akzeptiert** beliebig viele davon; das Beispiel schneidet ein rundes Loch + ein dreieckiges Loch aus |

#### Beispiel: ein rundes Loch + ein dreieckiges Loch

Das Hauptrechteck wird zuerst gezeichnet und dann gegen `Cutout(main, Circle, Triangle)` ausgetauscht — jede der drei Formen behält ihre eigene Farbe / Kontur (die Löcher erhalten nur eine Kontur).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # die Hauptform (mit Füllung)
        # die Parameter "main_shape / *mobjects": jede Form danach wird aus der Hauptform ausgeschnitten
        hole1 = Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0])   #circle to cut out
        hole2 = Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0])   # cut a round hole
        cut = Cutout(main, hole1.copy(), hole2.copy())   # and cut a triangular hole
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=1.0)   #draw the main shape first
        win.play(FadeIn(hole1), FadeIn(hole2), run_time=1.0)   #then show the two outlines to cut out
        win.play(FadeOut(hole1), FadeOut(hole2), FadeIn(cut),   #the subtraction moment: outlines vanish, holes remain
                 FadeIn(cap), run_time=1.5)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: ConvexHull —— die konvexe Hülle einer Punktfamilie =======
```

Was dieser Code tut: Das gefüllte Hauptrechteck wird zuerst gezeichnet, dann setzt der zweite Schritt `Create(cut)` `Cutout(main, circle, triangle)` ein — `main_shape` ist die Hauptform, und jede folgende Form wird als **umgekehrter Unterpfad** in dieselbe Füllung eingebunden. Im Video sieht man, dass das Innere des Rechtecks nach dem Austausch zwei Konturensätze erhält, für den Kreis und das Dreieck; die Anzahl von `*mobjects` ist unbegrenzt, und das Beispiel übergibt zwei.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> Hinweis: Ob ein Loch „ausgehöhlt“ wird, entscheidet allein die Füllregel, nicht „wo die Form platziert ist“ — wenn die Lochformen nur eine Kontur erhalten (`fill_opacity=0`), bedeckt die Füllung der Hauptform das Innere der Löcher, und es sieht nur so aus, als wäre „ein Kreis gezeichnet worden“; damit die Löcher tatsächlich den Hintergrund zeigen, aktivieren Sie auch bei den Löchern `fill_opacity`, oder wechseln Sie das Ganze zu `Difference` (siehe [Boolesche Operationen](05-Boolesche-Operationen.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*points` | `array-like...` | erforderlich | die Eingabepunktmenge. **Akzeptiert** eine beliebige Anzahl von Punkten (Listen, Arrays und `Dot`s können alle gemischt werden); die Reihenfolge der Punkte spielt keine Rolle, und innere Punkte werden verworfen |
| `tolerance` | `float` | `1e-05` | **nicht ändern**: die Toleranz für den Kollinearitätstest; eine Erhöhung kann nahezu kollineare Punkte als eine Kante behandeln |

#### Beispiel: die konvexe Hülle von sieben verstreuten Punkten

Zuerst werden die sieben Punkte als gelbe Punkte gezeichnet, dann wird das minimale konvexe Polygon aus `ConvexHull(*pts)` (grün, halbtransparent) darübergelegt.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # sieben unregelmäßige Punkte
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # zuerst die Punkte zeichnen
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # die Parameter "*points / tolerance"
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=1.0)   # die verstreuten Punkte
        win.play(FadeIn(hull), FadeIn(cap), run_time=1.5)   # die konvexe Hülle + Beschriftung
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `pts` sind sieben unregelmäßig verstreute Punkte; `FadeIn(dots)` zeichnet zuerst die Punkte, dann legt `FadeIn(hull)` `ConvexHull(*pts)` darüber — das grüne Polygon umschließt alle Punkte genau: die fünf äußeren Punkte werden zu Eckpunkten, und die beiden in der Mitte werden im Inneren verworfen. Die Reihenfolge der Punktmenge spielt keine Rolle, und `tolerance` bleibt bei seinem Standardwert.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> Hinweis: Geben Sie mindestens 3 Punkte an, weniger entartet zu einem Liniensegment / Punkt; `tolerance` ist die Kollinearitätstoleranz, daher sollten Sie sie nicht anfassen, es sei denn, die Punktanzahl ist riesig und Sie haben von Hand geprüft.

---

Siehe auch: [Polygone und Sterne (1)](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [Boolesche Operationen](05-Boolesche-Operationen.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
