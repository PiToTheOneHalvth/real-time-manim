# Polyeder: die `Polyhedron`-Familie und konvexe Hüllen

Alle Polyeder sind Unterklassen von `Polyhedron` (`VGroup`): Intern sind `.faces` die Flächenpolygone, dazu kommt ein `.graph`, dessen Knoten `Dot3D` sind; beide sind über einen updater verknüpft — zieht man `polyhedron.graph[v]`, verformt sich der gesamte Körper mit.

Diese Seite behandelt das benutzerdefinierte Polyeder `Polyhedron`, die vier platonischen Körper `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron` sowie die automatische konvexe Hülle `ConvexHull3D`.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

Ein konvexes Polyeder, definiert durch eine „Eckpunkt-Koordinatentabelle + Flächen-Indextabelle“ (die Idee hinter OFF-Dateien): Die Eckpunkte jeder Fläche werden automatisch vom ersten bis zum letzten in Listenreihenfolge geschlossen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | erforderlich | Liste der Eckpunktkoordinaten; der Index ist die Eckpunktnummer |
| `faces_list` | `list[list[int]]` | erforderlich | welche Eckpunktindizes jede Fläche bilden |
| `faces_config` | `dict` | `{}` | Konstruktionsparameter für die `Polygon`-Flächen; standardmäßig wird `{"fill_opacity": 0.5, "shade_in_3d": True}` injiziert |
| `graph_config` | `dict` | `{}` | Konstruktionsparameter für den Eckpunkt-`Graph`; standardmäßig wird `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` injiziert |

> **Rückgabe**: keine (erzeugt eine Instanz). Auf `.faces` (eine `VGroup` der Flächen) und `.graph` (einen `Graph`) kann direkt zugegriffen werden, ebenso auf `.layout` und `.edges`.

#### Beispiel: `Polyhedron`-Variationen

Eine von Hand geschriebene quadratische Pyramide mit 5 Eckpunkten (4 Seitenflächen + 1 Grundfläche); die 3. Seitenfläche wird gelb und die Spitze rot gefärbt, danach zieht `graph[4].animate` die Spitze — der updater überträgt die Verformung auf den gesamten Körper.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        self.play = win.play   # Sicherheitsverdrahtung: animate wird direkt von win.play abgespielt (nur Szenenmethoden wie move_camera rufen wirklich self.play auf)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # heftet den Titel an den Bildschirm
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 Grundflächen-Eckpunkte + 1 Spitze
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 Seitenflächen + 1 Grundfläche
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # Flächenkonfiguration: durchscheinendes Blau
        )
        pyramid.shift(LEFT * 2)   # als Ganzes nach links verschieben, um Platz für die Verformung zu lassen
        pyramid.faces[2].set_color(YELLOW)   # färbt die 3. Fläche (eine Seitenfläche) um
        pyramid.graph[4].set_color(RED)   # färbt den Spitzen-Eckpunkt
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # bestätigt die Struktur auf der Konsole
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # stellt eine schräge Ansicht ein
        win.play(Wait(1.5))   # 0,8 s pausieren, um die gefärbte Fläche und den Eckpunkt zu sehen
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # zieht die Spitze: der updater verformt den gesamten Körper
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Zuerst wird aus der Eckpunkt- und Flächentabelle eine durchscheinende blaue quadratische Pyramide gebaut und nach links verschoben, um Platz für die Verformung zu lassen; dann werden `faces[2]` gelb und `graph[4]` (die Spitze) rot gefärbt und die Flächen-/Eckpunktanzahl auf der Konsole ausgegeben, um die Struktur zu bestätigen. Nachdem die schräge Ansicht 1,5 s pausiert hat, zieht `graph[4].animate.shift(...)` die Spitze 1,7 s lang nach unten rechts — da die Flächen über den updater den Eckpunkten folgen, sackt die gesamte Pyramide in Echtzeit zu einem schiefen Kegel zusammen.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> Hinweis:
>
> - **Getestet am 2026-10-17**: Eine `.animate`-Animation wie `graph[4].animate.shift(...)` wird von `_AnimationBuilder` gebaut und direkt mit `win.play(builder)` abgespielt; sie ruft **nicht** in `self.play` zurück — das `self.play = win.play` in der ersten Zeile ist Sicherheitsverdrahtung (was `self.play` wirklich aufruft, ist eine Szenenmethode wie `move_camera`, die dieses Beispiel nicht verwendet).
> - Die Indizes in `faces_list` beziehen sich auf die Reihenfolge von `vertex_coords`; stimmen sie nicht, erhält man sich selbst schneidende, kaputte Flächen.
> - `fill_color` wird über `faces_config` gesetzt (ein `Polygon`-Parameter), nicht über die `set_color`-Falle einer Surface.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

Die vier platonischen Körper (4 / 8 / 20 / 12 Flächen), alle Presets von `Polyhedron`; sie unterstützen ebenfalls den Zugriff über `.graph` / `.faces` sowie die Verformung über Eckpunkte.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | Kantenlänge |
| `**kwargs` | `Any` | — | wird an `Polyhedron` weitergegeben (`faces_config`, `graph_config`, …) |

#### Beispiel: die vier platonischen Körper

Tetraeder / Oktaeder / Ikosaeder / Dodekaeder in einer Reihe, wobei ein Eckpunkt des Oktaeders rot und eine Fläche gelb gefärbt werden; eine 90°-Umkreisung zeigt die vier Formen.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster verdrahten
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # heftet den Titel an den Bildschirm
        solids = VGroup(
            Tetrahedron(edge_length=1),      # Tetraeder mit 4 Flächen
            Octahedron(edge_length=1),       # Oktaeder mit 8 Flächen
            Icosahedron(edge_length=0.9),    # Ikosaeder mit 20 Flächen
            Dodecahedron(edge_length=0.7),   # Dodekaeder mit 12 Flächen
        ).arrange(RIGHT, buff=1.2)   # von links nach rechts in einer Reihe anordnen
        solids.to_edge(DOWN, buff=1.4)   # etwas nach unten setzen, um Platz für den Titel zu lassen
        octa = solids[1]   # nimmt das Oktaeder, um den Attributzugriff zu demonstrieren
        octa.graph[0].set_color(RED)   # färbt einen Eckpunkt (graph ist der Eckpunkt-Graph)
        octa.faces[2].set_color(YELLOW)   # färbt eine Fläche (faces ist die Flächen-VGroup)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # stellt eine schräge Ansicht ein
        win.play(Wait(1.5))   # 0,8 s pausieren, um die vier Körper zu sehen
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # animiert eine 90°-Umkreisung
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er legt die vier platonischen Körper mit abnehmender Kantenlänge in einer Reihe entlang des unteren Frame-Rands aus und fügt ein Label am Boden hinzu; dann nimmt er den zweiten (das Oktaeder), um den Strukturzugriff zu demonstrieren — `graph[0]` wird rot und `faces[2]` gelb gefärbt. Nachdem die schräge Ansicht 1,5 s pausiert hat, umkreist sie 90° und zeigt dabei die nahezu kugelförmige Gestalt des Ikosaeders und die Verschiebung der Schattierung auf den großen fünfeckigen Flächen des Dodekaeders während der Drehung.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> Hinweis: Bei gleicher `edge_length` unterscheiden sich die vier Körper optisch stark in der Größe (unterschiedliche Eckpunktanzahl), daher verringert das Beispiel sie, um sie ausgewogen zu halten. `graph` ist ein `Graph` und `faces` eine `VGroup`, auf die per ganzzahligem Index zugegriffen wird; Eckpunkte sind standardmäßig `Dot3D` und Kanten haben standardmäßig keine Kontur (`stroke_opacity: 0`), sodass sich Färbung nur auf Punkten und Flächen zeigt.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

Aus einer Menge von 3D-Punkten wird automatisch die konvexe Hülle als `Polyhedron` berechnet (Eckpunkte + Flächen + Kanten vollständig ermittelt), um die „von verstreuten Punkten umschlossene Form“ zu visualisieren.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*points` | `Point3D` | erforderlich | die Punkte, die an der Hülle beteiligt sind (Positionsargumente, keine Liste) |
| `tolerance` | `float` | `1e-5` | numerische Toleranz von quickhull |
| `**kwargs` | `Any` | — | wird an `Polyhedron` weitergegeben (`faces_config`, `graph_config`, …) |

#### Beispiel: `ConvexHull3D` berechnet eine konvexe Hülle

6 verstreute Punkte (mit kleinen roten Kugeln markiert), automatisch von einer durchscheinenden grünen konvexen Hülle umschlossen; eine 90°-Umkreisung zeigt die Hülle.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster verdrahten
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # heftet den Titel an den Bildschirm
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 3D-Punkte
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # berechnet automatisch die konvexe Hülle als Polyeder
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # markiert die ursprünglichen Punkte mit kleinen roten Kugeln
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # stellt eine schräge Ansicht ein
        win.play(Wait(1.5))   # 0,8 s pausieren, um die Hülle zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # animiert eine 90°-Umkreisung
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er verteilt 6 Punkte im Raum und markiert sie mit kleinen roten Kugeln; `ConvexHull3D(*pts)` berechnet in einem Schritt die Hülle, die alle umschließt (durchscheinendes Grün, wobei die inneren roten Punkte sichtbar bleiben), dazu ein Label am Boden. Nachdem die schräge Ansicht 1,5 s pausiert hat, umkreist sie 90°, und von der Seite sieht man, wie die Hülle die äußersten Punkte „umschmiegt“ und sich nach außen wölbt, während die inneren Punkte hinter den durchscheinenden Flächen liegen.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> Hinweis:
>
> - `ConvexHull3D` nimmt Positionsargumente entgegen (`ConvexHull3D(*pts)`); keine einzelne Liste übergeben.
> - Bei weniger als 4 Punkten oder wenn alle Punkte koplanar sind, lässt sich keine solide Hülle berechnen und das Ergebnis degeneriert; `tolerance` sollte beim Standardwert bleiben, sofern die Punktmenge nicht numerisch schlecht konditioniert ist.

---

Siehe auch: [Oberflächen](02-3D-Oberflächen-Surface-Sphere-Torus.md) · [3D-Werkzeuge](04-3D-Hilfsfunktionen-three_d_utils.md)
