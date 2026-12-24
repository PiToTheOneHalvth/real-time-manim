# Messung: Größen und Positionen lesen

Das Lesen der Größen von Begrenzungsrahmen und der Koordinaten der verschiedenen kritischen Punkte — die Grundlage für Platzierung, Ausrichtung und das Schreiben von Updater. Es handelt sich durchweg um schreibgeschützte Abfragen (außer bei den drei Eigenschaften wie `width`), die keinen Objektzustand ändern.

## Parameter

### width / height / depth (Eigenschaften, lesen/schreiben)

```python
mob.width / mob.height / mob.depth -> float
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (Lesen) | `float` | — | gibt die Breite / Höhe / Tiefe des Begrenzungsrahmens zurück; `depth` ist `0` für ein flaches Objekt |
| (Zuweisen) | `float` | — | Die Zuweisung entspricht `scale_to_fit_width(...)` usw. — einer **uniformen** Skalierung auf die Zielgröße; die Anweisung gibt nichts zurück |

> **Rückgabe**: Das Lesen liefert einen `float`. Für „die Breite wird x ohne Verzerrung“ verwenden Sie `stretch_to_fit_width` (siehe [04b-Skalieren-Rotieren-und-Strecken-Fortgeschritten](04b-Skalieren-Rotieren-und-Strecken-Fortgeschritten.md)).

#### Beispiel: Lesen und Zuweisen

Ein Rechteck mit 4×2: Zuerst werden die drei Größen ausgegeben, dann wird `width` auf 2.0 gesetzt (die Höhe skaliert gleichmäßig auf 1.0), anschließend wird `height` auf 3.0 gesetzt (die Breite skaliert gleichmäßig auf 6.0).

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # ein 4×2-Rechteck
        self.add(rect)   # zur Szene hinzufügen
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=1.2)   # Zuweisen von "width" = eine uniforme Skalierung
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: die Höhe skaliert ebenfalls gleichmäßig
        win.play(rect.animate.set(height=3.0), run_time=1.2)   # Zuweisen von "height": gleichmäßiges Hochskalieren
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(1.6))   # 1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Ein 4×2-Rechteck erscheint auf dem Bildschirm, zuerst werden `width=4.0 height=2.0 depth=0.0` ausgegeben; das Abspielen von `set(width=2.0)` macht die Breite zu 2 — beachten Sie, dass die Höhe **gleichmäßig** auf 1.0 skaliert, sodass das Seitenverhältnis unverändert bleibt; anschließend lässt das Abspielen von `set(height=3.0)` die Breite entsprechend auf 6.0 anwachsen. Die beiden Konsolenzeilen belegen, dass „Zuweisen eine uniforme Skalierung ist“.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> Hinweis: Das Zuweisen einer Eigenschaft ist eine **uniforme** Skalierung (darunter läuft `scale_to_fit_*`); um nur zu verbreitern, ohne die Höhe zu ändern, verwenden Sie `stretch_to_fit_width` oder `stretch`. Lesevorgänge liefern immer die Größe des Begrenzungsrahmens — `Text` misst auch den Zeilenabstand mit ein, daher ist Vorsicht bei einem eng anliegenden Layout geboten.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right gleiche Form
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (alle ohne Argumente) | — | — | — |

> **Rückgabe**: `np.ndarray`, Form `(3,)`. Die Koordinaten des Zentrums des Begrenzungsrahmens bzw. der vier Kantenmittelpunkte; für einen bündigen Abschluss mit `next_to(..., UP, buff=0)` kombinieren.

#### Beispiel: Zentrum und die vier Kantenmittelpunkte markieren

Ein Quadrat mit 2.4 × 2.4; fünf rote Punkte markieren `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`, und die Koordinaten werden ebenfalls ausgegeben.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # ein Quadrat mit 2.4 × 2.4
        self.add(sq)   # zur Szene hinzufügen
        marks = VGroup()   # Markierungen für kritische Punkte
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # das Zentrum und die vier Kantenmittelpunkte
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # einen roten Punkt auf den kritischen Punkt setzen
            print(name, "=", p.round(2))   # die Koordinate zur Prüfung ausgeben
        self.add(marks)   # die Markierungen zur Szene hinzufügen
        win.play(FadeIn(marks), run_time=1.0)   # die fünf roten Punkte einblenden
        win.play(Wait(1.6))   # 1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Auf jeden der fünf kritischen Punkte des Quadrats mit 2.4 × 2.4 wird ein roter Punkt gesetzt — das Zentrum, den Mittelpunkt der oberen Kante, den Mittelpunkt der unteren Kante, den Mittelpunkt der linken Kante und den Mittelpunkt der rechten Kante —, sodass auf einen Blick klar ist, welche Position jede Methode zurückgibt; die Konsole gibt zusätzlich die Koordinaten aus (z. B. `top = [0. 1.2 0.]`) und bestätigt damit den Frame.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> Hinweis: Dies sind die Kantenmittelpunkte des **Begrenzungsrahmens**, nicht Punkte auf der Kontur der Form — bei einem Kreis ist `get_top()` der Tangentenpunkt ganz oben, was in Ordnung ist, aber bei einer schrägen Linie ist `get_left()` der linke Mittelpunkt des Rahmens statt des linken Endpunkts der Linie (für Endpunkte `get_start` / `get_end` verwenden, siehe [11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich](11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z gleiche Form
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `direction` | Vektor | `ORIGIN` (erforderlich für `get_corner` usw.) | Die **Vorzeichen** der Komponenten wählen den kritischen Punkt aus (eine Nullkomponente nimmt den mittleren Wert), z. B. `UR`=obere rechte Ecke, `DOWN`=Mittelpunkt der unteren Kante |
| `dim` | `int` | — | **nur** `0`=x, `1`=y, `2`=z (nur bei `get_coord`) |

> **Rückgabe**: `get_x` / `get_y` / `get_z` / `get_coord` geben `float` zurück; die letzten drei geben `np.ndarray` zurück. `get_corner` / `get_edge_center` sind semantische Aliase von `get_critical_point` (gleiche Implementierung); `get_coord` ist die allgemeine Version von `get_x` / `get_y` / `get_z`. Die Einzelkomponenten-Lesevorgänge wie `get_x()` sind beim Schreiben von Updater am gebräuchlichsten.

#### Beispiel: Einzelne Koordinaten und Eckpunkte lesen

Ein um 1.5 nach rechts verschobenes Quadrat: Es werden `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord` ausgegeben, anschließend werden rote Punkte auf `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)` gesetzt.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # ein um 1.5 nach rechts verschobenes Quadrat
        self.add(sq)   # zur Szene hinzufügen
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # die x-Koordinate der UR-Ecke
        marks = VGroup()   # Markierungen für kritische Punkte
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # Ecke / Kantenmittelpunkt / allgemeiner kritischer Punkt
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # einen roten Punkt auf den kritischen Punkt setzen
            print(name, "=", p.round(2))   # die Koordinate zur Prüfung ausgeben
        self.add(marks)   # die Markierungen zur Szene hinzufügen
        win.play(FadeIn(marks), run_time=1.0)   # die roten Punkte einblenden
        win.play(Wait(1.6))   # 1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Ein Quadrat der Seitenlänge 2 wird um 1.5 nach rechts verschoben, sodass sein Zentrum bei x=1.5 und seine linke Kante bei x=0.5 liegt — `get_x()` ohne Argument liest das Zentrum, `get_x(direction=LEFT)` liest die linke Kante, genau die Rückleseversion von `set_x(..., direction=...)`. Anschließend landen drei rote Punkte auf der oberen rechten Ecke, dem Mittelpunkt der unteren Kante und dem Mittelpunkt der linken Kante, wobei `get_corner` / `get_edge_center` / `get_critical_point` jeweils ihre Entsprechung haben; `get_coord(0, UR)` ist äquivalent zu `get_x(UR)` und wird zur Prüfung ausgegeben.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> Hinweis: `direction` betrachtet nur das Vorzeichen, nicht den Betrag; `UR` und `UP + RIGHT` sind dasselbe; `get_critical_point` ist die zugrunde liegende allgemeine Version, und `get_corner` / `get_edge_center` sind lediglich einprägsame Aliase ohne Performance-Unterschied. `get_z` ist bei flachen Objekten immer 0 und nur in einer 3D-Szene nützlich.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `dim` | `int` | — | **nur** `0` Breite, `1` Höhe, `2` Tiefe |

> **Rückgabe**: `length_over_dim` gibt die Länge entlang dieser Dimension zurück (die zugrunde liegende Implementierung von `width` / `height`) und `0` für ein leeres Objekt; `get_all_points` gibt ein Array der Form `(N, 3)` zurück — die Vertices von self und **aller Nachfahren** in Tiefensuche aneinandergereiht, möglicherweise mit Duplikaten.

#### Beispiel: Dimensionslängen und die Punktwolke

Ein Kreis mit Radius 1.2: Es werden die drei Dimensionslängen (2.4 / 2.4 / 0.0) ausgegeben, anschließend wird auf jeden der 32 Vertices von `get_all_points()` ein roter Punkt mit Radius `0.07` gesetzt (bei 1080p etwa 19 px groß, nicht mehr zu klein zum Erkennen) — die Verteilung der Bézier-Kontrollpunkte ist deutlich zu erkennen.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        circ = Circle(radius=1.2, color=YELLOW)   # ein Kreis mit Radius 1.2
        self.add(circ)   # zur Szene hinzufügen
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # alle Vertices von self und allen Nachfahren
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.07).move_to(p) for p in pts])   # ein kleiner roter Punkt auf jedem Vertex
        self.add(cloud)   # die Punktwolke zur Szene hinzufügen
        cap = VGroup(
            Text("length_over_dim = 2.40 / 2.40 / 0 (width / height / depth)", font_size=24, color=GREY_B),
            Text("red dots = get_all_points() Bézier control points; handles lie off the circle", font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).to_edge(DOWN)   #spell out the measured values and why the red dots miss the circle
        self.add(cap)
        win.play(FadeIn(cloud), FadeIn(cap), run_time=1.2)   #fade in the point cloud: Bézier control points
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Bei einem Kreis mit Radius 1.2 ergibt `length_over_dim` über die drei Dimensionen Breite 2.4, Höhe 2.4 und Tiefe 0.0 (ein flaches Objekt); `get_all_points()` holt alle 32 Bézier-Kontrollpunkte des Kreises heraus (Form `(32, 3)`), und auf jeden wird ein roter Punkt mit Radius 0.07 gesetzt — auf dem Bildschirm sieht man deutlich, dass die Ankerpunkte auf dem Kreis liegen, während die Handles etwas außerhalb sitzen, was „Vertices“ wirklich bedeutet.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> Hinweis: `get_all_points` verkettet die Vertices des **gesamten Stammbaums** (einschließlich der Kinder), daher wächst N bei tief verschachtelten Objekten stark an; wenn Sie nur die Größe messen möchten, verwenden Sie `width` / `length_over_dim`, statt aus dem Array einen Begrenzungsrahmen zu berechnen. Kontrollpunkte ≠ Punkte auf der Kontur; um eine Position auf einer Kurve zu erhalten, verwenden Sie `point_from_proportion` (siehe [11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich](11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich.md)).

### Massenschwerpunkt, die Familie der Randpunkte und Low-Level-Statistiken

```python
def get_center_of_mass() -> Point3D   # Vertex-Mittelwert
def get_midpoint() -> Point3D          # Punkt bei 50 % des Pfads
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # Flächenzentrum OUT / IN in 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `direction` | Vektor | — | nur `get_boundary_point`: der am weitesten in Richtung liegende Vertex |
| `array_attr` | `str` | — | Attributnamens-String, z. B. `"points"`, der dieses Array über den Stammbaum verkettet |
| `points` | Punkt-Array oder `None` | `None` | die zu verwendende Punktmenge; `None` verwendet die eigenen Punkte |
| `dim` | `int` | `0` | Dimension |
| `key` | `int` | `0` | `1` Maximum, `-1` Minimum, `0` Median |
| `reduce_func` | Callable | — | Reduktionsfunktion, z. B. `max` |

> **Rückgabe**: Die ersten Methoden geben `np.ndarray` zurück (`get_midpoint` entspricht `point_from_proportion(0.5)`); `get_points_defining_boundary` verwendet standardmäßig dasselbe wie `get_all_points` in der Basisklasse, während die `VMobject`-Familie nur Kontur-Stichprobenpunkte nimmt (ein Kreis misst insgesamt 16 statt 32); `get_extremum_along_dim` / `reduce_across_dimension` geben `float` zurück (`None` für ein leeres Objekt). **Die meisten Nutzer müssen diese Methoden nie direkt aufrufen** (`get_top` / `length_over_dim` kapseln sie bereits).

#### Beispiel: Massenschwerpunkt, Randpunkte und Statistiken

Ein Kreis mit Radius 1.4: Fünf rote Punkte markieren den Vertex-Mittelwert, den Pfadmittelpunkt, den am weitesten in UR-Richtung liegenden Punkt, den Zenit und den Sortierreferenzpunkt; anschließend werden die Werte von `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary` auf der Konsole ausgegeben.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        c = Circle(radius=1.4, color=BLUE)   # ein Kreis mit Radius 1.4
        self.add(c)   # zur Szene hinzufügen
        marks = VGroup()   # Markierungen für kritische Punkte
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # Massenschwerpunkt und die Familie der Randpunkte (der Zenit eines flachen Objekts fällt auf das Zentrum)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # einen roten Punkt auf den kritischen Punkt setzen
            print(name, "=", p.round(2))   # die Koordinate zur Prüfung ausgeben
        self.add(marks)   # die Markierungen zur Szene hinzufügen
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # rechteste / linkeste x-Koordinate
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # Maximum über x reduzieren
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # Verkettung der Vertices der Familie
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # Kontur-Stichprobenpunkte
        win.play(FadeIn(marks), run_time=1.0)   # die roten Punkte einblenden
        win.play(Wait(1.6))   # 1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Auf einen Kreis mit Radius 1.4 werden fünf rote Punkte gesetzt — `get_center_of_mass` (der Vertex-Mittelwert, der auf dem Kreismittelpunkt landet), `get_midpoint` (der Punkt bei 50 % des Pfads, der auf dem **Umfang** landet, anders als der erstgenannte!), `get_boundary_point(UR)` (der am weitesten in UR-Richtung liegende Vertex), `get_zenith` (ein flaches Objekt hat keine z-Dicke, daher landet er auf dem Zentrum) und `get_z_index_reference_point` (der Sortierreferenzpunkt, ebenfalls das Zentrum). Anschließend gibt die Konsole vier Low-Level-Statistiken aus: die rechteste/linkeste x-Koordinate, das über x reduzierte Maximum, die Form der Familienverkettung des `points`-Arrays (32, 3) und die Form der Kontur-Stichprobenpunkte (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> Hinweis:
>
> - `get_center_of_mass` ist der **Vertex-Mittelwert** und `get_midpoint` ist der **Pfadmittelpunkt**; bei einem Kreis liegt einer im Zentrum und der andere auf dem Umfang, daher nicht verwechseln.
> - `get_zenith` / `get_nadir` sind nur für 3D-Objekte sinnvoll.
> - `get_extremum_along_dim` / `reduce_across_dimension` sind die Grundlage für Methoden wie `get_top`; bei einem leeren Objekt geben sie `None` statt 0 zurück, daher vor der Verwendung in Berechnungen gegen leere Objekte absichern.

---

Siehe auch: [Positionierung](02-Positionierung.md) · [Updater](08-Updater-Methoden-auf-Mobject.md)
