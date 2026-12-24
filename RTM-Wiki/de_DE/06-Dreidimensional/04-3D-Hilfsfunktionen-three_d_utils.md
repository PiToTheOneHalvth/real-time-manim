# 3D-Hilfsfunktionen (three_d_utils)

`mobject/three_d/three_d_utils.py` ist eine Sammlung von Hilfsfunktionen auf Modulebene, die die Start-/End-Eckenkoordinaten eines `VMobject`, seine Gradient-Start-/Endpunkte und die Einheitsnormale an jedem Anker extrahieren; alle sind direkt über `from manim import ...` importierbar.

Diese Funktionen sind nur für eine **einzelne 3D-Fläche** (ein `VMobject`) sinnvoll: Das Übergeben einer `VGroup`-Hülle wie `Cube` oder `Sphere` degeneriert (Ecken fallen auf `ORIGIN` zurück, Normalen auf `UP`), daher sollte man zuerst eine Teilfläche wie `cube[i]` nehmen und diese dann abfragen.

## Start-/End-Ecken und Gradient-Start-/Endpunkte

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

Vier Abfragefunktionen für Ecken/Endpunkte: die Koordinaten der Start-Ecke (`points`-Index immer 0) und der End-Ecke (Index `((len(points)-1)//6)*3`), dieser Index selbst sowie die Gradient-Start-/Endpunkte (die den Start-/End-Ecken entsprechen, für `set_stroke`/`set_fill`-Gradienten).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | erforderlich | die abzufragende 3D-Vektorfläche (eine einzelne Fläche, keine `VGroup`-Hülle) |

> **Rückgabe**: Die Funktionen, die Koordinaten zurückgeben, liefern `Point3D` (`np.ndarray`); `get_3d_vmob_end_corner_index` liefert einen `int`-Index; bei einem leeren `vmob` liefern die Eckenfunktionen `ORIGIN`. Außerdem gibt es `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`, das immer 0 zurückgibt — siehe „Nicht demonstriert“ am Ende der Seite.

#### Beispiel: Start-/End-Ecken und Normalenmarker

Nimmt eine Fläche eines halbtransparenten Würfels, markiert ihre Start-Ecke (rote Kugel) und End-Ecke (gelbe Kugel) und gibt die Gradient-Endpunkte sowie die Start-/End-Normalen auf der Konsole aus.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # halbtransparenter Würfel
        face = cube[0]   # eine Fläche nehmen (ein einzelnes VMobject; diese Funktionen sind nur dafür sinnvoll)
        p0 = get_3d_vmob_start_corner(face)   # Koordinaten der Start-Ecke (Index ist immer 0)
        p1 = get_3d_vmob_end_corner(face)   # Koordinaten der End-Ecke
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # Gradient-Start-/Endpunkte = Start-/End-Ecken
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # Einheitsnormale an der Start-Ecke
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # Einheitsnormale an der End-Ecke
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # die Abfrageergebnisse auf der Konsole ausgeben
        print("gradient:", g0, g1)   # die Gradient-Start-/Endpunkte sind genau die Start-/End-Ecken
        print("normals:", n0, n1)   # Einheitsnormalen an den Start-/End-Ecken
        d0 = Dot3D(p0, radius=0.09, color=RED)   # rote Kugel markiert die Start-Ecke
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # gelbe Kugel markiert die End-Ecke
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # Normalenpfeil an der Start-Ecke
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # Normalenpfeil an der End-Ecke
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um die Marker zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # eine 90°-Drehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er erstellt einen halbtransparenten Würfel, nimmt seine erste Fläche mit `cube[0]` (ein einzelnes `VMobject`), liest die Start-Ecke `p0`, die End-Ecke `p1`, die Gradient-Start-/Endpunkte und die Start-/End-Einheitsnormalen aus und gibt sie auf der Konsole aus.

Auf dem Bildschirm markiert eine rote Kugel die Start-Ecke und eine gelbe die End-Ecke, und von jeder Ecke wird ein grüner Pfeil entlang ihrer Normalen gezeichnet. Eine Drehung um 90° zeigt, dass die beiden Normalenpfeile stets senkrecht aus der Fläche herauszeigen — die intuitive Bedeutung einer „flächenlokalen Normalen“.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> Hinweis:
>
> - In der Konsolenausgabe steht `end idx: 6` — der Index der End-Ecke wird gegen das `points`-Array berechnet (`((len-1)//6)*3`), nicht als Flächen-/Eckpunktnummer, daher sollte man ihn nicht als `faces[6]` verwenden.
> - Die beiden von den Gradient-Start-/Endpunkten zurückgegebenen Koordinaten sind genau die Start-/End-Ecken (`g0 == p0`); es ist ein Komfort-Eintrag für Schnittstellen wie „Gradientenschattierung entlang der Start→End-Richtung“.

## Einheitsnormalen-Abfragen

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

Schlägt die Einheitsnormale an einer beliebigen Position über den Ankerindex nach; die beiden Start-/End-Wrapper entsprechen dem ständigen Übergeben von 0 bzw. dem Index der End-Ecke. Die Normale stammt aus der 3D-Shading-Normalen der Fläche an diesem Punkt und fällt auf `UP` zurück, wenn `vmob` leer ist.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | erforderlich | die einzelne abzufragende 3D-Fläche |
| `point_index` | `int` | erforderlich (nur `get_3d_vmob_unit_normal`) | der Index des Ankers im `points`-Array |

> **Rückgabe**: `Vector3D` (ein Einheitsrichtungsvektor, `np.ndarray`).

#### Beispiel: `get_3d_vmob_unit_normal` an einem Ankerindex

Nimmt die Start-/Mittel-/End-Anker einer Seitenfläche des Würfels und zeichnet an jedem einen grünen Normalenpfeil senkrecht zur Fläche.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        face = Cube(side_length=2)[1]   # eine andere Fläche (eine Seite) verwenden, um mehrere Anker abzufragen
        end_idx = get_3d_vmob_end_corner_index(face)   # Index der End-Ecke in points
        idxs = [0, end_idx // 2, end_idx]   # die drei Anker: Start / Mitte / Ende
        arrows = VGroup()
        for i in idxs:   # an jedem Anker einen Normalenpfeil zeichnen
            p = face.points[i]   # Ankerkoordinaten
            n = get_3d_vmob_unit_normal(face, i)   # die Einheitsnormale über den Ankerindex nachschlagen
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # die drei Indizes in die Beschriftung einsetzen
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um die drei Normalenpfeile zu sehen
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # eine 90°-Drehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er nimmt nur eine Seitenfläche des Würfels (ohne den ganzen Würfel), verwendet `get_3d_vmob_end_corner_index`, um den Index der End-Ecke zu berechnen, nimmt dann die Start-/Mittel-/End-Anker, schlägt an jedem die Einheitsnormale nach und zeichnet einen grünen Pfeil, wobei die drei Indizes in der Beschriftung ausgegeben werden. Die drei Pfeile stehen alle senkrecht auf derselben Ebene und zeigen in dieselbe Richtung; eine Drehung um 90° zur Seite bestätigt, dass sie wirklich „an der Fläche befestigt“ sind und sich mit ihr drehen.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Index für `face.points[i]` und der `point_index` von `get_3d_vmob_unit_normal` sind derselbe `points`-Array-Index; Indizes außerhalb des Bereichs oder ungerade Indizes (Bézier-Kontrollpunkte) können eine geometrisch bedeutungslose Normale ergeben.
> - Bei einer ebenen Fläche sind die Start-/Mittel-/End-Normalen nahezu identisch (die Normale einer Ebene ist konstant); um die Normale variieren zu sehen, benötigt man eine gekrümmte Fläche.

Nicht demonstriert:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — gibt immer `0` zurück, es gibt keinen Parameter zum Variieren und keinen Frame, der sich ändert; selbst auf der Konsole ist es nur eine einzelne 0, daher lohnt sich kein Video.
- Diese Funktionsgruppe ist reine Berechnung (Eingabe eines `VMobject`, Rückgabe eines `ndarray`); die roten/gelben Kugeln und grünen Pfeile im Frame sind das gezeichnete Ergebnis ihrer Rückgabewerte — die Funktionen selbst sind nicht am Rendering beteiligt.
- Der direkte Aufruf auf einer `VGroup`-Hülle wie einem ganzen `Cube` oder `Sphere` degeneriert: Eine `VGroup` hat keine eigenen `points`, daher fallen Ecken auf `ORIGIN` und Normalen auf `UP` zurück — man muss zuerst eine einzelne Fläche wie `cube[i]` nehmen, so wie es die Beispiele tun.

---

Siehe auch: [Polyeder](03-Polyeder-die-Polyhedron-Familie-und-konvexe-Hüllen.md) · [Oberflächen](02-3D-Oberflächen-Surface-Sphere-Torus.md)
