# Skalieren, Rotieren und Strecken (Fortgeschritten)

An eine Zielgröße anpassen und benutzerdefinierte Transformationen pro Punkt — ein Mobject über eine Metrik wie „Breite = 7“ dimensionieren oder eine eigene Abbildung auf jeden Vertex anwenden. Alle unten stehenden Methoden geben `self` zurück.

## Parameter

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `length` | `float` | — | Ziellänge |
| `dim` | `int` | — | **nur** `0`=Breite, `1`=Höhe, `2`=Tiefe |
| `stretch` | `bool` | `False` | `False` skaliert proportional auf diese Länge; `True` streckt nur diese Dimension auf diese Länge (verzerrt) |
| `**kwargs` | `Any` | — | wird an das zugrunde liegende `scale` / `stretch` durchgereicht (etwa `about_point=`) |

> **Rückgabe**: self. Dies ist der allgemeine Einstiegspunkt für „**die Länge einer Dimension**“ — die sechs Methoden `scale_to_fit_*` / `stretch_to_fit_*` sind alle nur Zucker dafür.

#### Beispiel: `rescale_to_fit` proportional vs. gestreckt

Ein 1×1-Quadrat erhält zuerst die Breite 4 (`stretch=False`, proportional, sodass auch die Höhe 4 wird), anschließend wird seine Höhe auf 1 gezwungen (`stretch=True`, Breite bleibt 4).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #ein 1×1-Quadrat
        self.add(sq)   #zur Szene hinzufügen
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=1.2)   #Breite auf 4.0 setzen: stretch=False, proportional
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=1.2)   #Höhe auf 1.0 zwingen: nur diese Dimension stauchen
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Ein 1×1-Quadrat ruft zuerst `rescale_to_fit(4.0, 0)` auf — `dim=0` bedeutet eine Zielbreite von 4, und `stretch=False`, also skaliert es proportional, wodurch aus dem Quadrat ein großes 4×4-Quadrat wird (Konsole `4.0 4.0`); dann `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` zielt auf die Höhe 1, `stretch=True` staucht nur diese Dimension, was einen flachen 4×1-Balken ergibt (Konsole `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> Hinweis: Bei `stretch=False` (dem Standardwert) ist die Skalierung entlang dieser Dimension proportional und die anderen beiden folgen; `dim=2` (Tiefe) hat bei flachen Objekten keine Wirkung und wird nur in 3D verwendet. Für das alltägliche „Mach die Breite 5“ ist es bequemer, direkt `stretch_to_fit_width(5)` oder `scale_to_fit_width(5)` zu schreiben — siehe den nächsten Abschnitt.

### scale_to_fit_* / stretch_to_fit_* (sechs davon)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | Zielgröße |
| `**kwargs` | `Any` | — | wird durchgereicht (etwa `about_point=`) |

> **Rückgabe**: self. **`scale_*` bewahrt das Seitenverhältnis** (entspricht `rescale_to_fit(..., stretch=False)`), während **`stretch_*` verzerrt** (passt nur diese Dimension an, entspricht `stretch=True`). `*_depth` ist bei 2D-Objekten ein sicherer No-op.

#### Beispiel: `scale_to_fit` vs `stretch_to_fit`

Zwei 1×1-Rechtecke: Das linke verwendet `scale_to_fit_*` (proportional; der zweite Aufruf hebt den ersten wieder auf 1×1 auf), das rechte verwendet `stretch_to_fit_*` (verzerrend; endet bei 3×1).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #links: das Paar, das das Seitenverhältnis bewahrt
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #rechts: das Paar, das verzerrt
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #zur Szene hinzufügen
        cap = Text("scale_to_fit_width(3.0) -> uniform, height becomes 3", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #left: uniform scale
        self.add(cap)
        win.play(a.animate.scale_to_fit_width(3.0), run_time=1.2)   #uniform: width 3 makes height 3
        win.play(Wait(0.6))   #pause: it is 3×3 now
        cap.become(Text("scale_to_fit_height(1.0) -> uniform, width returns to 1", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        a.scale_to_fit_height(1.0)   #proportional: Höhe auf 1 setzen, die Breite kommt ebenfalls auf 1 zurück
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(Wait(1.0))   #instant methods also need a pause or they look like a jump
        cap.become(Text("stretch_to_fit_width(3.0) -> width only, height unchanged", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=1.2)   #width only, height unchanged
        win.play(Wait(0.6))
        cap.become(Text("stretch_to_fit_height(1.0) -> height only, width stays 3", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        b.stretch_to_fit_height(1.0)   #nur die Höhe stauchen
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(1.0))
        win.play(Wait(1.6))
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Zwei nebeneinanderliegende 1×1-Rechtecke durchlaufen zum Vergleich dieselben zwei „Auf-Größe-Anpassen“-Aufrufe. Das blaue linke verwendet `scale_to_fit_*`: Die Breite auf 3 zu setzen macht es 3×3, weil **das Seitenverhältnis bewahrt wird**, und das anschließende Setzen der Höhe auf 1 schrumpft das Ganze wieder auf 1×1; das rote rechte verwendet `stretch_to_fit_*`: Die Breite auf 3 zu setzen streckt nur die Breite (ein flacher 3×1-Balken), und das Setzen der Höhe auf 1 lässt es so, wie es bereits war. Die Konsole gibt `1.0 1.0` und `3.0 1.0` aus — das eine bewahrt das Verhältnis, das andere eine einzelne Dimension.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> Hinweis: Die **Namen der beiden Familien unterscheiden sich um einen einzigen Buchstaben**, und ein Tippfehler verzerrt dein Objekt: Verwende `scale_to_fit_*`, um die Form zu bewahren, `stretch_to_fit_*`, um eine Dimension präzise zu steuern. `*_depth` ist bei 2D-Objekten sicher (`length_over_dim(2)` ist 0, also keine Division durch null — ein getesteter No-op).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | wird an `rotate` durchgereicht (etwa `about_point=`) |

> **Rückgabe**: self. Entspricht `rotate(TAU / 14, RIGHT + UP, **kwargs)` — einer Drehung um 360°/14 ≈ 25,7° um die diagonale Achse, der „natürliche Anzeigewinkel“ für 3D-Objekte.

#### Beispiel: Posieren mit `pose_at_angle`

Ein Dreieck wird um 25,7° um die diagonale Achse posiert (seine Bounding-Box schrumpft nach der Schrägprojektion); das graue Dreieck rechts bleibt als Referenz stehen.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #das Dreieck, das posiert wird
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #die nicht posierte Referenz
        self.add(tri, flat)   #zur Szene hinzufügen
        print("before pose: width =", round(tri.width, 2))   #Breite vor dem Posieren
        win.play(tri.animate.pose_at_angle(), run_time=1.3)   #entspricht rotate(TAU/14, RIGHT + UP)
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #nach der Schrägprojektion kleiner
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das gelbe Dreieck spielt `pose_at_angle()` — eine Drehung um 25,7° um die Diagonale `RIGHT + UP`, die das Objekt kippt und auf einer 2D-Leinwand als schräge Stauchung sichtbar wird; die Konsole gibt eine Breite aus, die von 2,08 auf 1,98 schrumpft. Das graue Dreieck rechts bleibt zum Vergleich unverändert, und der Unterschied zwischen den beiden Umrissen auf dem Bildschirm ist genau dieser Winkel.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> Hinweis: Der Name ist etwas irreführend — er „sieht nur unter einem 3D-Blickwinkel gut aus“. Auf einer 2D-Leinwand staucht er das Objekt lediglich schräg; sein eigentlicher Zweck ist, 3D-Objekten wie Würfeln und Kugeln einen Standardwinkel zu geben. Die Achse ist `RIGHT + UP` (die obere rechte Diagonale) und der Winkel ist fest auf `TAU / 14` gesetzt; um den Winkel zu ändern, verwende direkt `rotate`.

### apply_function / apply_matrix / apply_complex_function (und die beiden Positionsvarianten)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | callable | — | eine Punkt-zu-Punkt-Abbildung `f(point) -> point` (`apply_matrix` nimmt eine Matrix; `apply_complex_function` behandelt `(x, y)` als komplexe Zahl) |
| `about_point` | point oder `None` (Schlüsselwort) | `None` | der Referenzpunkt der Transformation; wird er weggelassen, gilt standardmäßig **der Ursprung**. Plain ManimCE 0.21's `VMobject.apply_function` / `apply_complex_function` **ignorieren ihn stillschweigend** (ein Upstream-Bug); in einem RTM-Prozess **wird er berücksichtigt** (die eingebettete Kopie reicht ihn weiter, plus ein Laufzeit-Patch in `homotopy.py` — siehe den Hinweis). Die Beispiele verformen alle um den Ursprung, damit sie Bild für Bild mit ungepatchtem CE vergleichbar sind |
| `about_edge` | vector oder `None` (Schlüsselwort) | `None` | die Referenzkante der Transformation |

> **Rückgabe**: self. Die ersten drei wirken auf **jeden Vertex** (eine echte Verformung); die letzten beiden verschieben nur **Zentren** (`apply_function_to_position` verschiebt das eigene Zentrum des Mobjects, `apply_function_to_submobject_positions` verschiebt das Zentrum jedes Submobjects) und ändern die Form nicht.

#### Beispiel: fünf Transformationen pro Punkt / pro Position

Drei Kreise demonstrieren nacheinander eine Scherung pro Punkt (`apply_function`), eine Matrixscherung (`apply_matrix`) und eine komplexe Abbildung (`apply_complex_function`) — **alle verformen um den Ursprung** und werden anschließend wegbewegt; die beiden Punkte unten demonstrieren die beiden Positionsvarianten, die nur das Zentrum bewegen.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #erster Kreis: zuerst im Ursprung verformen
        self.add(c1)   #zur Szene hinzufügen
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=1.2)   #Abbildung pro Punkt: y steigt mit x = eine Scherung
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.9)   #nach dem Verformen nach oben links bewegen
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #zweiter Kreis: ebenfalls zuerst im Ursprung
        self.add(c2)   #zur Szene hinzufügen
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=1.2)   #lineare Transformation: Scherung
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.9)   #nach dem Verformen nach oben mittig bewegen
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #dritter Kreis: ebenfalls zuerst im Ursprung
        self.add(c3)   #zur Szene hinzufügen
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=1.2)   #komplexe Abbildung: der Kreis wird zu einer Bohnenform
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.9)   #nach dem Verformen nach oben rechts bewegen
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #ein Punkt, bei dem sich nur das Zentrum bewegt
        self.add(d1)   #zur Szene hinzufügen
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=1.0)   #nur das eigene Zentrum verschieben
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #zwei Submobjects
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #zur Szene hinzufügen
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=1.0)   #das Zentrum jedes Submobjects um seinen eigenen Betrag verschieben
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Alle drei Kreise **verformen zuerst im Ursprung und werden dann wegbewegt** — beim blauen Kreis hebt `apply_function` das y jedes Punktes um sein x an (der Kreis verzerrt sich zu einer Scherung), beim roten Kreis schert `apply_matrix` mit einer 3×3-Matrix (dieselbe Verzerrung, mathematischer geschrieben), und beim grünen Kreis behandelt `apply_complex_function` `(x, y)` als komplexe Zahl und wendet die Abbildung `0.5·e^{z}` an (der Kreis wird zu einer Bohnenform); jeder wird anschließend mit einem einzigen `move_to` oben links / oben mittig / oben rechts platziert. In der unteren Reihe verschiebt `apply_function_to_position` beim gelben Punkt nur dessen eigenes Zentrum (ein Punkt hat keine Form zum Verformen), und das türkise Paar verwendet `apply_function_to_submobject_positions`, um das Zentrum jedes Submobjects um 0,8 nach oben zu verschieben, während der Abstand erhalten bleibt.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> Hinweis: **Ein Upstream-Bug in plain ManimCE 0.21; auf der RTM-Seite behoben**.
>
> Die Implementierung von `VMobject.apply_function` verwirft `about_point` / `about_edge` (sie ruft intern nur `super.apply_function(function)` auf), sodass **in plain CE** `apply_function` und `apply_complex_function` bei Vektorobjekten wie `Circle` / `Square` / `Text` **keine Wirkung zeigen, selbst wenn du `about_point` übergibst** — sie verwenden immer den Ursprung (in Tests wird das Objekt vollständig weggeschleudert); `apply_matrix` und `apply_points_function_about_point` sind nicht betroffen und berücksichtigen den Referenzpunkt normal.
>
> **In einem RTM-Prozess gilt dies nicht**: Die eingebettete Kopie `real_time_manim/manim/mobject/types/vectorized_mobject.py` reicht den Referenzpunkt bereits an `super` weiter, und der idempotente Laufzeit-Patch in `animations/homotopy.py` behebt außerdem den Fall, dass **zuerst ein externes manim importiert wurde**, sodass unter RTM `apply_function(about_point=)` berücksichtigt wird. Die Beispiele behalten den Workaround „**das Objekt zum Ursprung bewegen, dann verformen**“ nur bei, damit sie Bild für Bild mit ungepatchtem CE vergleichbar sind.
>
> Die beiden „Positions“-Funktionen ändern das Zentrum **sofort**; einen Übergang erhältst du nur in Kombination mit `.animate`. Sie ändern die Form nicht — um die Form zu ändern, verwende die ersten drei.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | callable | — | eine Funktion, die ein **Punkt-Array** en bloc verarbeitet: `f(points) -> points`, wobei `points` die Form `(N, 3)` hat |
| `about_point` | point oder `None` | `None` | der Referenzpunkt der Transformation |
| `about_edge` | vector oder `None` | `None` | die Referenzkante der Transformation |

> **Rückgabe**: self. Intern erfolgt dies in drei Schritten — „zum Referenzpunkt verschieben → `func` anwenden → zurückverschieben“ — und ist die **gemeinsame Grundlage** fast jeder geometrischen Transformation wie `scale` / `rotate` / `stretch`. Im Alltag genügen `scale` / `rotate`; greife nur dann direkt darauf zu, wenn du einen ganzen Punktblock auf einmal ändern musst.

#### Beispiel: Verarbeitung eines Punkt-Arrays en bloc

Eine horizontale Linie multipliziert ihr Punkt-Array zuerst um ihren eigenen Mittelpunkt mit 1,6 (Skalierung des Ganzen nach oben) und verschiebt anschließend das Ganze um 1,4 nach unten.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #ein horizontales Segment
        ln.shift(UP * 1.5)
        self.add(ln)   #zur Szene hinzufügen
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=1.2)   #Punkte en bloc verarbeiten: um 1,6 um das Zentrum skalieren
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=1.2)   #en bloc verschieben: das Ganze nach unten bewegen
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Eine horizontale Linie ruft zuerst `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` auf — sie multipliziert das **gesamte Punkt-Array** (Form `(N, 3)`) mit 1,6; da der Referenzpunkt das eigene Zentrum der Linie ist, ergibt sich eine proportionale Skalierung um dieses Zentrum. Der zweite Aufruf übergibt `lambda pts: pts + [0, -1.4, 0]`, um den ganzen Punktblock um 1,4 nach unten zu verschieben (eine Translation ist unempfindlich gegenüber dem Referenzpunkt). `func` erhält das gesamte Array auf einmal und berechnet alle Punkte in einem Durchgang — schneller als eine Schleife über `f(point)` pro Punkt.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> Hinweis: `func` nimmt ein `(N, 3)`-Array entgegen und gibt eines zurück und **muss dieselbe Form zurückgeben**; eine Änderung der Punktanzahl macht das Rendering kaputt. Der Unterschied zu `apply_function` ist „der ganze Punktblock auf einmal“ gegenüber „ein Callback pro Punkt“ — Ersteres ist flüssiger für das Skalieren/Verschieben ganzer Objekte, Letzteres für die Berechnung aus der Position jedes Punktes. Für eine „benutzerdefinierte Transformation“ bevorzuge zuerst die fertigen Methoden `scale` / `stretch`.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `count` | `int` | — | wie oft die Vertex-Sequenz wiederholt wird (nur bei `repeat`) |

> **Rückgabe**: self. `repeat(n)` kopiert die Vertex-Sequenz n-mal unverändert — **das Erscheinungsbild bleibt gleich**, während sich die Punktanzahl verdoppelt, was manche Übergangsanimationen flüssiger machen kann; `reverse_points()` vertauscht Anfang und Ende des Pfads (in der Regel bleibt auch hier das Erscheinungsbild unverändert, aber `get_start` / `point_from_proportion` kippen alle). Beide wirken auf den gesamten Familienbaum.

#### Beispiel: `reverse_points` kehrt die Richtung um, `repeat` verdoppelt die Punktanzahl

Ein offener Bogen: Ein roter Punkt markiert den 25%-Punkt des Pfads, und nach `reverse_points()` springt er an das andere Ende des Bogens, da sich die Richtung umkehrt; anschließend erhöht `repeat(2)` die Punktanzahl von 32 auf 64.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #ein offener Bogen: Anfang und Ende klar unterscheidbar
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #ein Marker bei 25% des Pfads
        self.add(arc, mark)   #zur Szene hinzufügen
        arc.reverse_points()   #Pfadrichtung umkehren: Anfang und Ende tauschen (das Erscheinungsbild des Bogens bleibt gleich)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=1.0)   #der 25%-Punkt springt mit der Richtung an das andere Ende
        print("points before repeat =", len(arc.points))   #die Punktanzahl nach der Umkehrung
        arc.repeat(2)   #die Vertex-Sequenz zweimal wiederholen: das Erscheinungsbild bleibt gleich
        print("points after repeat =", len(arc.points))   #verdoppelt
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Auf einem gelben 252°-Bogen markiert der rote Punkt die Position „25 % des Weges vom Anfang“ (oben rechts am Bogen). `reverse_points()` vertauscht Anfang und Ende des Pfads — die Form des Bogens ändert sich überhaupt nicht, aber „25 %“ zählt nun vom **neuen Anfang** (dem alten Ende), sodass der rote Punkt an die untere linke Seite des Bogens springt: ein visueller Beweis für die Richtungsänderung. Anschließend fügt `repeat(2)` die Vertex-Sequenz erneut unverändert an, der Bogen sieht identisch aus, und die Konsole gibt aus, dass die Punktanzahl von 32 auf 64 steigt.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> Hinweis: `repeat` / `reverse_points` ändern die **Punkt-Sequenz**, nicht das Erscheinungsbild, also erwarte nicht, dass sich das Bild ändert (die Beispiele überprüfen dies durch Ausgeben der Punktanzahl und der Position des Punktes). Nach einer Umkehrung tauschen `get_start()` / `get_end()`, und `point_from_proportion` / `proportion_from_point`, die von der Pfadrichtung abhängen, berechnen alle entlang der neuen Richtung; nach `repeat` ändert sich auch die Bedeutung des an `point_from_proportion` übergebenen Anteils (der Pfad ist nun verdoppelt), also denke daran, nicht weiterhin alte Anteile als Anker zu verwenden.

---

Siehe auch: [Skalieren, Rotieren und Strecken](04-Skalieren-Rotation-und-Strecken.md) | [Messung](03-Messung-Größen-und-Positionen-lesen.md)
