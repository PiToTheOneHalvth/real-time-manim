# Grundlegende 3D-Objekte (1): die Flächen-Basisklasse und Cube

Ein 3D-Objekt muss in eine `ThreeDScene` eingefügt und die Kameraperspektive gesetzt werden (`set_camera_orientation(phi=..., theta=...)`), bevor seine feste Form sichtbar wird.

Diese Seite behandelt die 3D-Vektorflächen-Basisklasse `ThreeDVMobject` sowie drei gängige Primitive `Cube` / `Prism` / `Dot3D`.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

Die 3D-Variante von `VMobject` und die Basisklasse jeder 3D-Vektorfläche; sie wird durch 3D-Beleuchtung schattiert (der 3D-Look mit „heller Vorderseite / dunkler Seite" stammt von ihr). Im Alltag greift man direkt zu ihren Unterklassen (den Flächen von `Cube`, einem in 3D gebrachten `Polygon` usw.) und konstruiert sie nur selten selbst.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | ob sie an der 3D-Beleuchtungsschattierung teilnimmt; bei `False` wird sie wie ein gewöhnliches flaches Objekt schattiert (alle sechs Flächen gleich hell, der 3D-Look verschwindet) |
| `**kwargs` | `Any` | — | wird an `VMobject.__init__` weitergegeben (`stroke_width`, `fill_color`, …) |

> **Rückgabe**: keine (konstruiert eine Instanz). Die Basisklasse hat kein eigenes Beispielvideo; der Beleuchtungseffekt ist direkt im `Cube`-Beispiel unten sichtbar (die Flächen der beiden Würfel werden unterschiedlich hell beleuchtet).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

Ein Würfel aus 6 `Square`-Flächen (eine Unterklasse von `VGroup`), standardmäßig durchscheinend blau ohne Kontur.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | Kantenlänge; **akzeptiert** jede positive Zahl |
| `fill_opacity` | `float` | `0.75` | Füllungsdeckkraft (0–1); bei geringerem Wert scheinen die hinteren Flächen durch |
| `fill_color` | `ParsableManimColor` | `BLUE` | Füllfarbe; **akzeptiert** jede Farbkonstante oder jeden Hex-Wert |
| `stroke_width` | `float` | `0` | Konturbreite der Flächen; **akzeptiert** jede nicht-negative Zahl, standardmäßig keine Kontur |
| `**kwargs` | `Any` | — | wird an `VGroup`/`Mobject` weitergegeben |

#### Beispiel: `Cube`-Variationen

Ein standardmäßiger durchscheinend blauer Würfel, gegenübergestellt einem kleinen massiven grünen mit dickerer Kontur; `move_camera` rotiert um 90°, um die andere Seite zu zeigen.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, also zuerst an das Fenster anbinden
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren, damit er stets zum Betrachter zeigt
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # Standardwerte: Kantenlänge 2, durchscheinend blau, keine Kontur
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # massiv grün, dickere Kontur
        b.next_to(a, RIGHT, buff=1.2)   # rechts neben dem Standardwürfel platzieren
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine Schrägansicht einstellen
        win.play(Wait(1.5))   # 2.4s pausieren, um den 3D-Effekt zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # eine 90°-Rotation animieren, um die andere Seite zu sehen
        win.play(Wait(1.6))   # 1.6s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er öffnet zunächst ein RTM-Fenster, bindet die Szene daran und fixiert den Beispieltitel am Bildschirm.

Dann platziert er zwei Würfel: links die Standardwerte (Kantenlänge 2, durchscheinend blau, keine Kontur), rechts den angepassten (Kantenlänge 1.2, massiv grün, Kontur 6), jeweils mit einer Beschriftung am Boden.

`set_camera_orientation` springt in einem Frame zur Schrägansicht und pausiert 1.5s; dann animiert `move_camera` eine 90°-Rotation, und man kann sehen, wie sich die Helligkeit der Seitenflächen des Würfels beim Drehen ändert — das ist die 3D-Beleuchtungsschattierung in Aktion.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> Hinweis:
>
> - `move_camera` ruft intern `self.play` auf; in RTM muss zuerst `self.play = win.play` geschrieben werden, sonst bewegt sich die Kamera nicht.
> - `Cube` hat standardmäßig `fill_opacity=0.75` (durchscheinend), sodass die hinteren Flächen schwach durchscheinen; für einen massiven Würfel `1.0` übergeben.
> - Die Beschriftungen sind gewöhnlicher 3D-Text (auf dem Boden liegend) und neigen sich mit der Ansicht — genau der Beweis, dass sie im 3D-Raum liegen.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

Die Verallgemeinerung von `Cube`: ein Quader, der auf die drei Seitenlängen `[x, y, z]` gestreckt wird.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | die drei Seitenlängen `[x, y, z]`; **akzeptiert** drei beliebige positive Zahlen |
| `**kwargs` | `Any` | — | wie bei `Cube` (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### Beispiel: `Prism`-Variationen

Der standardmäßige flache Quader `[3, 2, 1]`, gegenübergestellt einem hohen schmalen roten Prisma `[1, 1, 3]`, mit einer 90°-Rotation, um die drei Seitenverhältnisse zu zeigen.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, also zuerst an das Fenster anbinden
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        a = Prism(dimensions=[3, 2, 1])   # Standard-Seitenlängen [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # hohes schmales rotes Prisma
        b.next_to(a, RIGHT, buff=1.2)   # rechts neben dem Standardprisma platzieren
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # eine Schrägansicht einstellen
        win.play(Wait(1.5))   # 2.4s pausieren, um den Unterschied der Seitenlängen zu sehen
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # eine 90°-Rotation animieren
        win.play(Wait(1.6))   # 1.6s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert zwei Prismen — links das Standardprisma `[3, 2, 1]` (breit und flach) und rechts `[1, 1, 3]` in durchscheinendem Rot umgefärbt (schmal und hoch) —, jeweils mit einer Bodenbeschriftung, die seine Seitenlängen auflistet. Nachdem die Schrägansicht 1.5s pausiert, rotiert er um 90°, und wenn er die Seite erreicht, sieht man deutlich, dass die „hohe Säule" `[1, 1, 3]` aufrecht steht.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> Hinweis: `Prism` ist lediglich ein entlang der drei Seiten skalierter `Cube`; `dimensions` ist als `[x, y, z]` geordnet (z ist vertikal), also nicht vertauschen. Die Übergabe von `[1, 1, 1]` ergibt einen `Cube` mit Kantenlänge 1.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

Eine Spezialisierung von `Sphere`: eine kleine Kugel mit niedriger Auflösung, die einen Punkt im 3D-Raum markiert (das 3D-Analogon des 2D-`Dot`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | Kugelmittelpunkt; **akzeptiert** `[x, y, z]` oder einen Richtungsvektor wie `UR` |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | Radius; **akzeptiert** jede positive Zahl, das Beispiel verwendet `0.4` / `0.5`, damit sie leichter zu sehen ist |
| `color` | `ParsableManimColor` | `WHITE` | Farbe |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | Anzahl der u/v-Abtastungen; größer ist glatter und langsamer; das Beispiel verwendet `(4, 2)`, um den facettierten Look gegenüberzustellen |
| `**kwargs` | `Any` | — | wird an `Sphere` weitergegeben |

#### Beispiel: `Dot3D`-Variationen

Drei vergrößerte Kugeln: eine große rote markiert einen Punkt, und zwei grüne vergleichen die Glattheit der sehr niedrigen Auflösung `(4, 2)` mit der Standardauflösung `(8, 8)`.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, also zuerst an das Fenster anbinden
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # große rote Kugel, die einen 3D-Punkt markiert
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # sehr niedrige Auflösung: scharfe Facetten
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # Standard (8, 8): etwas glatter
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # eine Schrägansicht einstellen
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert drei vergrößerte Kugeln im 3D-Raum.

- Eine große rote Kugel oben rechts (`radius=0.5`), die zeigt, wie man einen Punkt anhand von Koordinaten markiert.
- Eine grüne Kugel unten links mit `resolution=(4, 2)`, mit sehr wenigen Flächen und scharfen Facetten.
- Eine grüne Kugel unten rechts mit der Standardauflösung `(8, 8)`, deutlich glatter.

Eine 90°-Rotation zeigt die „polygonalen Kanten" der Kugel mit niedriger Auflösung neben der glatten Oberfläche der Kugel mit hoher Auflösung.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Standardwert `radius=0.08` von `Dot3D` ist sehr klein; der Clip vergrößert ihn auf 0.4–0.5, nur um sie sichtbar zu machen. Beim Markieren echter Punkte sollte der Radius zum Maßstab der Szene passen.
> - Je niedriger die `resolution`, desto geringer die Renderzeit; für Markierungszwecke ist sie so bereits ausreichend.

---

Siehe auch: [Grundlegende 3D-Objekte (2)](01b-Grundlegende-3D-Objekte-2-Liniensegmente-Pfeile-und-Rotationskörper.md) · [Oberflächen](02-3D-Oberflächen-Surface-Sphere-Torus.md)
