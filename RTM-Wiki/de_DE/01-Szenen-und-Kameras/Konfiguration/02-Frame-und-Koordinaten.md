# Frame und Koordinaten

Das **logische Koordinatensystem** des Bildes: Standardmäßig ist es 8,0 hoch und 14,222... breit (= 8×16/9), mit dem Mittelpunkt im Ursprung — Koordinaten wie `to_edge(UP)` und `[7.11, 0, 0]` werden alle innerhalb dieses Rahmens berechnet.

Diese Gruppe von Schlüsseln dient in RTM als **Layout-Referenzwerte**: Das Lesen ist unproblematisch (Layout-Funktionen arbeiten wie gewohnt, und die Bilder beider Engines stimmen überein), aber **das Schreiben ist nicht kontrolliert** — RTMs Bildausgabe ist nicht garantiert identisch mit ManimCE (der frühere Bug „Kurven skalieren nicht mit Geraden“ wurde am 2026-10-16 behoben, aber die beiden Engines lesen sie weiterhin zu unterschiedlichen Zeitpunkten, siehe die Beispiele unten).

Wenn Sie die Kamera bewegen möchten, verwenden Sie `self.camera.frame` von `MovingCameraScene` (siehe [Spezielle Szenen / 01-MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md)).

## Parameter

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (logische Frame-Größe)

```python
config.frame_width: float = 14.222222   # logische Bildbreite; frame_x_radius = die Hälfte davon
config.frame_height: float = 8.0        # logische Bildhöhe; frame_y_radius = die Hälfte davon
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | logische Bildhöhe (Manim-Einheiten). Lesbar: die Ränder von `to_edge` / `next_to` werden daraus berechnet. **Nicht empfohlen zum Schreiben**: CE liest sie beim Konstruieren der Kamera, RTM liest sie erst bei der Bildausgabe-Konvertierung, daher sind die Bilder der beiden Engines nicht garantiert identisch (siehe das Beispiel unten; der Fehler, bei dem Kurven/Geraden inkonsistent skaliert wurden, wurde am 2026-10-16 behoben) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | logische Bildbreite. Lesbar; **nicht empfohlen zum Schreiben**, wie oben |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`. Das Schreiben ändert auch `frame_height`, dieselbe Problematik wie oben |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`. Das Schreiben ändert auch `frame_width`, dieselbe Problematik wie oben |

#### Beispiel: Standard-Frame

Platzieren Sie rote Punkte an den vier Ecken des Bildes und legen Sie ein Quadrat und einen Kreis in die Mitte: Die roten Punkte sitzen genau an den vier Ecken des Frames, das Quadrat ist quadratisch und der Kreis ist rund — der sichtbare Bereich ist der 14,222×8,0-Kasten im 16:9-Format, und die Koordinatenumrechnung ist gleichmäßig und unverzerrt.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das Manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        edge_x = 14.222222 / 2   # x der rechten Bildkante: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # y der oberen Bildkante: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # die Frame-Größe auf dem Bildschirm beschriften
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # ein roter Punkt an jeder Ecke: die vier Ecken des Frames
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # Quadrat: Beleg dafür, dass der Frame unverzerrt ist
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # Kreis: wie oben
        self.add(label)   # die Beschriftung in die Szene einfügen
        win.play(FadeIn(corners), run_time=1.2)   # die roten Punkte an den vier Ecken einblenden
        win.play(Create(sq), Create(circ), run_time=1.5)   # das Quadrat und den Kreis zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst berechnet er die vier Ecken des sichtbaren Bereichs aus `frame_width/2 ≈ 7.111` und `frame_height/2 = 4.0` und platziert an jeder einen roten Punkt; dann zeichnet er ein Quadrat und einen Kreis in die Mitte.

Wäre das Seitenverhältnis des Frames falsch, würde der Kreis zu einer Ellipse und das Quadrat zu einem Rechteck gestreckt; im Video haben beide Standardformen und die roten Punkte sitzen genau in den vier Ecken, was zeigt, dass der sichtbare Bereich der 14,222×8,0-Kasten im 16:9-Format ist. Der Text oben gibt die aktuelle Frame-Größe aus.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> Hinweis: Konstanten wie `edge_x = 14.222222 / 2`, die direkt im Code stehen, sind am robustesten (sie stimmen mit den `config`-Standardwerten von Manim überein); Sie können auch direkt `config.frame_x_radius` lesen, was unter den Standardwerten dasselbe Ergebnis liefert.
>
> Die roten Punkte sind um 0,25 nach innen gezogen, sodass sie gerade die Grenze sichtbar machen, ohne vom Bildschirm zu verschwinden — zu nah dran und der Bildschirmrand schneidet einen halben Punkt ab.

#### Beispiel: Frame überschreiben (die beiden Engines verhalten sich unterschiedlich)

Derselbe Code halbiert `config.frame_x_radius` / `frame_y_radius` in `__init__` (Frame 7,11×4,0) und platziert dann dieselben Objekte.

- **In ManimCE halbiert sich das Sichtfeld tatsächlich** (die Kamera liest config beim Konstruieren, und das Bild wird vergrößert, um den gesamten Bildschirm auszufüllen).
- **In RTM skalieren Geraden und Kurven mit demselben Faktor** (der Fehler bei der Kurvenkonvertierung wurde am 2026-10-16 behoben; RTM liest denselben `config`-Schlüssel bei der Bildausgabe-Konvertierung).

Beide Seiten stimmen am Ende überein; dieses Beispielvideo wurde am 2026-10-17 neu gerendert (`mean|diff|` 0,417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # zuerst die beiden Standardradien merken
        config.frame_x_radius = 3.555   # "frame_x_radius" neu schreiben: die Bildbreite wird 7.11
        config.frame_y_radius = 2.0     # "frame_y_radius" neu schreiben: die Bildhöhe wird 4.0
        super().__init__(**kwargs)   # hier wird die Kamera konstruiert, CE liest den geänderten Frame

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das Manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=18,
                     color=WHITE).to_edge(UP, buff=0.3)   # die neu geschriebenen Radien auf dem Bildschirm beschriften
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # die Eckpunkte für den neu geschriebenen Frame
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # Quadrat: wie im vorherigen Beispiel
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # Kreis: wie im vorherigen Beispiel
        self.add(label)   # die Beschriftung in die Szene einfügen
        win.play(FadeIn(corners), run_time=1.2)   # die roten Punkte an den vier Ecken einblenden
        win.play(Create(sq), Create(circ), run_time=1.5)   # das Quadrat und den Kreis zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
        config.frame_x_radius, config.frame_y_radius = self._saved   # die Standardwerte wiederherstellen, damit spätere Beispiele nicht beeinflusst werden
```

Was dieser Code tut: Er platziert genau dieselben Objekte wie das vorherige Beispiel, nur ändert er zuerst die beiden Frame-Radien in `__init__` auf 3,555 / 2,0 (d. h. Frame 7,11×4,0), bevor er die Szene konstruiert, und stellt sie am Ende wieder her.

Die Änderung liegt vollständig in der Bildausgabe: ManimCE liest den neuen Frame, das Sichtfeld halbiert sich, und dieselben Objekte füllen den gesamten Bildschirm; RTM liest denselben `config.frame_height` bei der Bildausgabe-Konvertierung, Geraden und Kurven skalieren mit demselben Faktor, und das endgültige Bild stimmt mit ManimCE überein (Inkonsistenz bei der Konvertierung von Kurven/Geraden am 2026-10-16 behoben, Clip am 2026-10-17 neu gerendert).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> Hinweis:
>
> - **Passen Sie den Frame nicht durch Ändern der Frame-Schlüssel von `config` an** — CE und RTM haben jeweils ihr eigenes Verständnis (CE liest sie beim Konstruieren der Kamera, RTM bei der Bildausgabe-Konvertierung), und die Bilder sind nicht garantiert identisch.
> - Verwenden Sie für das gewünschte Sichtfeld `self.camera.frame.animate.set(width=...)` von `MovingCameraScene` ([Spezielle Szenen / 01-MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md)); dieser Weg ist in beiden Engines konsistent.
> - `config` ist global: Denken Sie daran, es nach dem Beispiel wiederherzustellen, sonst schrumpft auch das Layout jeder späteren Szene.

### `top` / `bottom` / `left_side` / `right_side` (Kantenmittelpunkte), `aspect_ratio` / `frame_size` (schreibgeschützt)

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | schreibgeschützt: die Koordinaten des Mittelpunkts der oberen/unteren Kante; beim Platzieren von Beschriftungen einfach `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | schreibgeschützt: die Koordinaten des Mittelpunkts der linken/rechten Kante, wie oben |
| `aspect_ratio` | `float` | `1.777...` | schreibgeschützt: Pixel-Seitenverhältnis. Es folgt `MLWindow(w, h)` (bei 16:9 ist es 16/9) und ist kein fester Wert; um das Bildformat zu ändern, ändern Sie die Fenstergröße |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | schreibgeschützt: `(pixel_width, pixel_height)`, wie oben |

#### Beispiel: Kantenmittelpunkte

Vier rote Punkte werden an den Positionen von `top` / `bottom` / `left_side` / `right_side` platziert und mit ihren Namen beschriftet, und ein weißer Cursor läuft in einer Schleife um sie herum — diese vier Koordinaten sind die nützlichsten Anker beim Layouten.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das Manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        edge_x = 14.222222 / 2   # x der rechten Bildkante: die x-Koordinate von "right_side"
        edge_y = 8.0 / 2   # y der oberen Bildkante: die y-Koordinate von "top"
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: der Mittelpunkt der oberen Kante
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: der Mittelpunkt der rechten Kante
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: der Mittelpunkt der unteren Kante
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: der Mittelpunkt der linken Kante
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # Cursor: startet bei "left_side"
        self.add(pts, names, walker)   # die vier Kantenpunkte, die vier Namenszeilen und den Cursor in die Szene einfügen
        win.play(FadeIn(pts), FadeIn(names), run_time=1.2)   # die vier Kantenpunkte und Namen einblenden
        win.play(walker.animate.move_to(pts[0]), run_time=1.0)   # der Cursor läuft zu "top"
        win.play(walker.animate.move_to(pts[1]), run_time=1.0)   # der Cursor läuft zu "right_side"
        win.play(walker.animate.move_to(pts[2]), run_time=1.0)   # der Cursor läuft zu "bottom"
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert die vier roten Punkte jeweils an den Mittelpunkten der oberen, rechten, unteren und linken Kante (die Koordinaten sind `±frame_x_radius`, `±frame_y_radius`), beschriftet sie daneben mit ihren Namen und lässt dann einen weißen Cursor bei `left_side` starten und der Reihe nach zu `top`, `right_side`, `bottom` laufen.

Im Video sieht man deutlich, dass diese vier Anker genau die Mitten der vier Bildkanten berühren — beim Erstellen des Layouts können Sie sie verwenden, um sich an eine Kante zu legen, oder einfach `move_to(config.top)`.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> Hinweis:
>
> - `top` / `bottom` / `left_side` / `right_side` sind berechnete schreibgeschützte Eigenschaften; versuchen Sie nicht, ihnen Werte zuzuweisen. Um etwas an die Kante zu setzen, funktioniert entweder `move_to(config.top)` oder `to_edge(UP, buff=...)`.
> - `aspect_ratio` / `frame_size` sind ebenfalls schreibgeschützt — um „den Frame zu ändern“, ändern Sie `MLWindow(w, h)`: Das Pixel-Seitenverhältnis bestimmt `frame_width = frame_height * w / h` (Demonstration im `MLWindow`-Beispiel in [05-RTMs-Aufzeichnungs-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)).

Von den drei Beispielen sind `frame_layout` und `edge_points` pixelgenau identisch (114 Frames / 1,90 s, 156 Frames / 2,60 s); `frame_override` hat dieselbe Frame-Anzahl (114 Frames), und beide Seiten stimmen am Ende überein (der Fehler bei der Inkonsistenz der Konvertierung von Kurven/Geraden wurde am 2026-10-16 behoben, Clip am 2026-10-17 neu gerendert); den Vergleich finden Sie in `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`.

---

Siehe auch: [01-Qualität-und-Ausgabe](01-Qualität-und-Ausgabe.md) | [03-Pfade-und-Fenster](03-Pfade-und-Fenster.md) | [05-RTM-Aufzeichnung-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)
