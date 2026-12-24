# Vektor- und Geometrie-Hilfsfunktionen (1): space_ops

`utils/space_ops.py` bietet Geometrie-Hilfsfunktionen für Vektorrotation, Winkel, Normalisierung, Schwerpunkte, Umwandlung komplexer Zahlen und mehr; alle verfügbar über `from manim import ...`. RTM nutzt die manim-Implementierung direkt und erzeugt bitidentische numpy-Berechnungen.

Die drei Beispiele auf dieser Seite zeigen das Drehen eines Vektors um eine Achse, Winkel und Schwerpunkt sowie die Fläche per Shoelace-Formel mit Eckpunkten eines regelmäßigen Vielecks; alle wurden in RTM gerendert. Die übrigen Funktionen finden sich in der Übersichtstabelle in der zweiten Hälfte der Seite.

## Namensfallen (zuerst lesen)

Der Quellcode enthält die folgenden Namen **nicht**, die in anderen Manim-Forks/Tutorials verbreitet sind — rufen Sie diese nicht direkt auf:

| In Tutorials evtl. anzutreffen | Korrekte Form in dieser Version (0.21.0) |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | selbst kombinieren: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` ist eine 2D-Methode von `Line` |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — einen Vektor um eine Achse drehen

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

Dreht einen Vektor um `angle` Bogenmaß um `axis` und gibt einen neuen Vektor zurück (der ursprüngliche bleibt unverändert); das gebräuchlichste Werkzeug für „eine neue Position über einen Winkel berechnen“, z. B. `rotate_vector(RIGHT, TAU/8)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | erforderlich | zu drehender Vektor (2D füllt z=0 automatisch auf; >3 Dimensionen lösen `ValueError` aus) |
| `angle` | `float` | erforderlich | Drehwinkel (Bogenmaß, CCW positiv) |
| `axis` | `Vector3DLike` | `OUT` | Drehachse |

> **Rückgabe**: `Vector3D` (`np.ndarray`).

#### Beispiel: derselbe Vektor um 45° und 90° gedreht

Ausgehend von `RIGHT` wird ein grauer Pfeil gezeichnet; `rotate_vector(RIGHT, PI / 4)` ergibt einen gelben 45°-Pfeil und `rotate_vector(RIGHT, PI / 2)` einen grünen 90°-Pfeil (der genau auf `UP` landet), wobei zwei Bögen die gedrehten Winkel markieren.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #Titel schreiben

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #Koordinatenursprung
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #Basisvektor: RIGHT selbst
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #zuerst den Basisvektor zeichnen

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #um 45° CCW um die Standardachse OUT drehen
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #Bogen von 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #das Ergebnis der Drehung um 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #um 90° drehen: RIGHT wird genau UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #Bogen von 0 → 90° (ein größerer Durchlauf)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #das Ergebnis der Drehung um 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #Hinweis unten: der ursprüngliche Vektor bleibt unverändert
        win.play(FadeIn(note), run_time=0.8)   #Hinweis wird eingeblendet
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #RTM-Fenster schließen
```

Was dieser Code tut: Der graue `RIGHT`-Pfeil ist der ungedrehte Vektor, Gelb das Ergebnis für 45° und Grün das Ergebnis für 90° (`RIGHT` um 90° gedreht ergibt genau `UP` und zeigt direkt nach oben). Die beiden Bögen haben unterschiedliche Radien und überlappen sich nicht, wodurch klar wird, dass `angle` CCW um die bildschirmnormale `OUT`-Achse gemessen wird; nach der Drehung bleibt das ursprüngliche `RIGHT` unverändert — die Funktion gibt einen **neuen** Vektor zurück.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> Hinweis:
>
> - `angle` ist **Bogenmaß**, nicht Grad (`45°` entspricht `PI / 4` oder `45 * DEGREES`).
> - Um „um eine beliebige Achse“ zu drehen, übergeben Sie das dritte Argument `axis`; in 3D nutzen Sie meist `X_AXIS` / `Y_AXIS`.
> - Für die Matrixform verwenden Sie `rotation_matrix(angle, axis)`.

## Winkel, Polarwinkel und Mittelpunkt: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| Signatur | Bedeutung |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | Winkel zwischen zwei Vektoren, **immer in `[0, π]`** (arctan2-Halbwinkelformel, numerisch stabil) |
| `angle_of_vector(vector) -> float` | Polarwinkel des auf die xy-Ebene projizierten Vektors (`atan2`, `(-π, π]`); akzeptiert auch eine Punktmenge `(2, n)` und gibt ein Winkelarray pro Punkt zurück |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | arithmetisches Mittel der Punkte (gleichgewichteter Schwerpunkt) |
| `midpoint(point1, point2)` | Mittelpunkt zweier Punkte (Kurzform für `center_of_mass([p1, p2])`) |

#### Beispiel: Winkel zwischen zwei Vektoren und Schwerpunkt eines unregelmäßigen Vierecks

Rechts werden zwei rote und blaue Vektoren gezeichnet, `angle_between_vectors` misst den Winkel zwischen ihnen und markiert ihn mit einem Bogen (der Wert steht daneben); unten links werden vier Punkte der Reihe nach zu einem unregelmäßigen Viereck verbunden, `center_of_mass` setzt einen goldenen Schwerpunkt-Punkt und der `midpoint` der Unterkante setzt einen grünen Mittelpunkt.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #Titel schreiben

        a = Vector([2.6, 0.9, 0], color=RED)   #Vektor 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #Vektor 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #Winkel zwischen den beiden Vektoren, immer in [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #ihre Polarwinkel, verwendet zur Platzierung des Bogens
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #Bogen zwischen den beiden Pfeilen
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #Winkelwert
        win.play(Create(a), FadeIn(la), run_time=1.0)   #zuerst v1 zeichnen
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #dann v2 zeichnen
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #den Winkel messen

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #vier Punkte unten links (ein unregelmäßiges Viereck)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #die Punkte der Reihe nach zu einem Viereck verbinden
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #vier Eckpunkte
        com = center_of_mass(pts)   #Schwerpunkt = arithmetisches Mittel der Punkte
        star = Dot(com, radius=0.12, color=GOLD)   #Schwerpunkt-Punkt
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #Mittelpunkt der Unterkante
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #das unregelmäßige Viereck
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #Schwerpunkt-Markierung
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #Mittelpunkt-Markierung
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #Hinweis unten wird eingeblendet
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #RTM-Fenster schließen
```

Was dieser Code tut: Nachdem die beiden Vektoren rechts gezeichnet wurden, liefert `angle_between_vectors` einen Bogenmaß-Wert (`0.808 rad` auf dem Bildschirm, wobei die Beschriftung in die Lücke zwischen den Vektoren verschoben wurde, sodass sie weder den Bogen noch den Vektor `v1` noch die Beschriftungen überdeckt), und Start- und Endwinkel des Bogens werden mithilfe von `angle_of_vector` platziert, um den Polarwinkel jedes Vektors zu messen — der Winkel liegt maximal in `[0, π]`, daher ist die Reihenfolge egal. Die vier roten Punkte unten links verbinden sich zu einem unregelmäßigen Viereck; der goldene `center_of_mass` landet im „Schwerpunkt“ (dem arithmetischen Mittel der vier Punkte, die Beschriftung in der Lücke links des Vierecks), und der grüne `midpoint` sitzt genau in der Mitte der Unterkante (die Beschriftung nach außen unter die Form verschoben) — der Schwerpunkt funktioniert auch bei unregelmäßigen Formen.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> Hinweis:
>
> - Alle diese Funktionen nehmen **numpy-Arrays** entgegen — für ein mobject wie `Vector` rufen Sie zuerst `.get_end()` auf, um die Koordinaten zu erhalten.
> - `angle_of_vector` betrachtet nur die xy-Ebene (die z-Komponente wird ignoriert); für einen 3D-Winkel verwenden Sie immer `angle_between_vectors`.

## Polygone: `regular_vertices` / `shoelace` / `shoelace_direction`

| Signatur | Bedeutung |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | erzeugt `n` gleichmäßig verteilte Eckpunkte auf einem Kreis mit Radius `radius` und gibt `(vertex array, start angle)` zurück; bei `start_angle=None` beginnt gerades `n` bei 0 und ungerades `n` bei 90° |
| `shoelace(x_y) -> float` | Shoelace-Formel für die **vorzeichenbehaftete** Fläche; es muss `np.array` übergeben werden, und die Implementierung ist `np.trapezoid(y, x)` — sie **hängt die schließende Kante nicht automatisch an**, daher beim geschlossenen Polygon den ersten Punkt selbst erneut anhängen |
| `shoelace_direction(x_y) -> str` | ob der Umlaufsinn `"CW"` oder `"CCW"` ist (Upstream-Konvention: positive Fläche → `"CW"`) |

#### Beispiel: die Fläche eines regelmäßigen Fünfecks und eines im Uhrzeigersinn angeordneten Quadrats

Links werden mit `regular_vertices(5, radius=1.4, start_angle=PI / 2)` die Eckpunkte des Fünfecks ermittelt und verbunden; nach manuellem Schließen der Schleife liefert `shoelace` die vorzeichenbehaftete Fläche (angezeigt: `-4.660`) und `shoelace_direction` ergibt `CCW`. Rechts ergibt ein im Uhrzeigersinn geordnetes Quadrat „unten links → oben links → oben rechts → unten rechts“ auf dieselbe Weise `4.0` und `CW` — Kehren Sie die Eckpunktreihenfolge um, kehrt sich auch das Vorzeichen der Fläche um.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #Titel schreiben

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #Eckpunkte eines regelmäßigen Fünfecks mit Radius 1.4 + Startwinkel
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #linke Hälfte: regelmäßiges Fünfeck
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #Punkte auf den fünf Eckpunkten
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #Titel der linken Abbildung
        area = shoelace(np.array(list(verts) + [verts[0]]))   #Shoelace-Formel: vorzeichenbehaftete Fläche (np.array übergeben, ersten Punkt zum Schließen anhängen)
        dire = shoelace_direction(np.array(verts))   #Umlaufsinn: "CW" oder "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #Flächenwert
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #Richtung
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #das gesamte Fünfeck erscheint
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #die Zeilen für Fläche und Richtung

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #rechte Hälfte: ein im Uhrzeigersinn geordnetes Quadrat
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(unten links → oben links → oben rechts → unten rechts)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #Titel der rechten Abbildung
        sarea = shoelace(np.array(sq + [sq[0]]))   #Uhrzeigersinn-Reihenfolge + geschlossener erster Punkt → vorzeichenbehaftete Fläche ist positiv
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #das Quadrat im Uhrzeigersinn
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #seine Fläche und Richtung
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #Hinweis unten: muss geschlossen sein, muss np.array sein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #RTM-Fenster schließen
```

Was dieser Code tut: Links gibt `regular_vertices` die fünf Eckpunkte des Fünfecks aus; nach dem Verbinden und erneutem Anhängen des ersten Punkts kann `shoelace` die vollständige Fläche berechnen (`-4.660`, genau das Negative von `½·n·r²·sin(2π/n)`). Rechts erhält das Quadrat seine Eckpunkte absichtlich in Uhrzeigersinn-Reihenfolge, sodass die Fläche positiv `4.0` wird und `shoelace_direction` als `CW` markiert wird. Zusammen liefern die beiden Beispiele die Schlussfolgerung: Der **Betrag** der Fläche ist die Größe des Polygons, und das **Vorzeichen** wird durch den Umlaufsinn bestimmt. Die Flächen-/Richtungszeilen beider Spalten sind auf eine gemeinsame Grundlinie weiter unten ausgerichtet, und der Hinweis unten liegt innerhalb eines sicheren Randes, sodass sich die beiden `shoelace_direction`-Zeilen und der Hinweis nicht mehr überlappen.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> Hinweis: Im Beispiel werden beide Fallstricke berührt.
>
> - Wenn `shoelace` eine einfache Python-`list` erhält, wird `TypeError` ausgelöst (es muss `np.array` sein), und es **erfolgt keine automatische Schließung** (der erste Punkt muss manuell ans Ende angehängt werden, sonst fehlt der Beitrag der letzten Kante).
> - `shoelace_direction` betrachtet nur das Vorzeichen, daher ist es egal, ob der schließende Punkt übergeben wird.

## Weitere `space_ops`-Funktionen (Übersichtstabelle)

Darunter Rotationsmatrizen, Z-Achsen-Ausrichtung, Umwandlung komplexer Zahlen und selten genutzte Werkzeuge (Parameter und Standardwerte sind in die Signaturen und Beschreibungen eingebettet):

| Signatur | Bedeutung |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | 3×3-Rotationsmatrix um eine beliebige Achse (verwendet scipy `Rotation.from_rotvec`); `homogeneous=True` gibt eine 4×4-homogene Form zurück, `axis` wird zuerst normalisiert |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | gibt eine SO(3)-Matrix `M` mit `M @ [0,0,1] = normalize(vector)` zurück; richtet „Z-Standard“-Flächen/Kreise/Kegel beliebig aus, wird in `Cube.generate_points` verwendet, um seine 6 Flächen zu platzieren |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | auf einen Einheitsvektor normalisieren; für einen Nullvektor wird `fall_back` zurückgegeben (Standard: alles null) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | `start_vect` jeweils um `TAU/n` drehen, um `n` gleichmäßig verteilte Richtungen zu erhalten (Standard 4 = oben, rechts, unten, links) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | komplexe Zahl → 3D-Punkt: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | 3D-Punkt → komplexe Zahl (nur die ersten beiden Komponenten) |
| `complex_func_to_R3_func(complex_func) -> Callable` | eine komplexe Funktion in eine 3D-Funktion umwandeln, die direkt an `ParametricFunction`/`Surface` übergeben werden kann (praktisch zum Plotten von `e^z`, `z²`) |
| `norm_squared(v) -> float` | quadrierte Vektorlänge (ohne Quadratwurzel) |
| `cross(v1, v2) -> Vector3D` | 3D-Kreuzprodukt (manuell geschriebene `np.cross`-Variante) |
| `rotation_about_z(angle) -> np.ndarray` | 3×3-Rotationsmatrix um Z |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | Transponierte (inverse Drehung) einer Rotationsmatrix |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | Quaternion → Rotationsmatrix |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | Quaternion → transponierte Rotationsmatrix |
| `normalize_along_axis(array, axis) -> np.ndarray` | Normalisierung an Ort und Stelle entlang einer gegebenen Achse |
| `quaternion_mult(*quats)` | Hamilton-Produkt von Quaternionen; ohne Argumente wird die Identität `[1,0,0,0]` zurückgegeben |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | Winkel + Achse → Quaternion |
| `angle_axis_from_quaternion(quaternion)` | Quaternion → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | Quaternion-Konjugierte (Imaginärteil negieren) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | Einheitsnormale der Ebene zweier Vektoren; `DOWN` bei Entartung |
| `line_intersection(line1, line2) -> np.ndarray` | Schnittpunkt zweier Geraden in der **xy-Ebene** (jede durch zwei Punkte definiert); parallele Geraden oder eine z-Komponente lösen einen Fehler aus |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | nächstgelegene Punkte zweier Geraden (oder Strahlen) im Raum; unterstützt Batch-Arrays |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | die beiden Endpunkte der Mittelsenkrechten einer Zwei-Punkte-Geraden (Normale kann angegeben werden) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` Azimut, `phi` polar) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | Windungszahl eines Polygons um den Ursprung (1 = enthält den Ursprung) |
| `cross2d(a, b)` | 2D-Kreuzprodukt/Determinante; unterstützt `(n,2)`-Batches |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | eine gebänderte 0/1-Matrix erzeugen (1 nahe der Diagonalen) |
| `earclip_triangulation(verts, ring_ends) -> list` | Ear-Clipping-Triangulationsindizes für Polygone mit Löchern (interner Algorithmus, für Füllungen/Meshes) |

Nicht demonstriert: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / die Quaternion-Familie / `normalize` / `norm_squared` / `cross` / `cross2d` und andere reine numpy-Matrixfunktionen — ihre Ausgabe sind Zahlen oder Arrays, die bitgenau dem Rotationsbeispiel und der Trig-Tabelle entsprechen, ohne eigenständige Visualisierung.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — visuell identisch mit „zwei Geraden, ein Schnittpunkt“, wobei die Werte direkt aus den Koordinaten abgelesen werden.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — Umwandlungen zwischen Koordinatensystemen; visuell gleichbedeutend mit „der Punkt bleibt an Ort und Stelle“.

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — interne Algorithmen oder selten genutzte Werkzeuge ohne eigenständige visuelle Semantik.

---

Siehe auch: [Pfad- und Sequenz-Hilfsfunktionen](04b-Transform-Pfade-und-Sequenz-Hilfsfunktionen-paths-simple_functions-iterables.md) | [Richtungen und Konstanten](03-Richtungen-und-mathematische-Konstanten.md)
