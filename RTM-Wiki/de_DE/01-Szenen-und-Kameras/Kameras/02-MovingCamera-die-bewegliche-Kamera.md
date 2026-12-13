# MovingCamera (die bewegliche Kamera)

Eine Kamera, die dem Sucher `frame` folgt: Wo immer der `frame` liegt und wie groß er auch ist, das Bild zeigt genau diesen Ausschnitt des Raums. Diese Seite behandelt die **eigenen** Konstruktorparameter, Attribute und `auto_zoom` der Kamera; das Animieren des Suchers für Schwenken/Zoomen/Neigen (`frame.animate`, `Restore`) wird auf der Seite [MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md) behandelt.

## Parameter

### class MovingCamera (Konstruktorparameter)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | das Sucher-Mobject; **nicht übergeben**: Selbst wenn Sie es tun, setzt `Camera.__init__` es auf den Standardwert zurück — am Ende der Konstruktion schreibt es nacheinander `frame_height`/`frame_width`/`frame_center` und zieht einen benutzerdefinierten Sucher wieder auf 8.0×14.222 und verschiebt ihn zurück in den Ursprung; gemessen ist das Übergeben genauso gut wie das Nicht-Übergeben (byte-identische Bilder in beiden Engines) |
| `fixed_dimension` | `int` | `0` | welche Seite beim Anpassen des Frames fixiert ist (0 = Höhe aus Breite ableiten); **nicht übergeben**: in 0.21 wird es gespeichert, aber nicht verwendet (der Code, der es liest, ist auskommentiert), sodass nichts, was Sie übergeben, das Bild verändert |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | Konturfarbe des Suchers; wirkt auf die eigene Kontur des Suchers: standardmäßig ist der Frame nicht in der Szene und wird auch nicht gezeichnet; wenn Sie explizit `self.add(self.camera.frame)` ausführen und die Kontur sichtbar ist, **zeichnet RTM sie jetzt ebenfalls** |
| `default_frame_stroke_width` | `int` | `0` | Konturbreite des Suchers; wie oben (Standardwert `0` = keine Pixelausgabe, keine Änderung an bestehenden Renders) |
| `**kwargs` | `Any` | — | wird an `Camera.__init__` weitergegeben (z. B. `background_color`, siehe [Camera](01-Camera-die-Cairo-Basiskamera.md)) |

**Rückgabe**: keine (konstruiert eine Instanz). Häufige Attribute (alle les- und schreibbar, siehe nächster Abschnitt): `frame_height`, `frame_width`, `frame_center`; `frame` selbst ist das Sucher-Mobject (Schwenken/Zoomen/Neigen durch Ändern, siehe MovingCameraScene-Seite).

Warum dieser Abschnitt kein Video hat: `frame` wird von `Camera.__init__` auf den Standardwert zurückgezogen und `fixed_dimension` wird gespeichert, aber nicht verwendet (beide Engines gleichermaßen); die beiden Konturparameter zeichnen den Sucher nur, wenn Sie `self.camera.frame` explizit zur Szene `add`en, und ein Frame mit der Standardkonturbreite 0 und Füllung 0 erzeugt in keiner der beiden Engines Pixelausgabe, sodass das Rendern eines Segments mit den Standardwerten keinen Unterschied zeigt.

Übrigens: `camera_class` von `Scene` akzeptiert nur eine **Klasse**, und der Renderer baut die Kamera mit einem argumentlosen Aufruf `camera_class()`. Um wirklich Konstruktorparameter zu übergeben, müssen Sie `functools.partial(MovingCamera, ...)` oder eine Unterklasse verwenden, die die Standardwerte überschreibt — für diese Parameter lohnt der Aufwand nicht.

### MovingCamera.frame_height / frame_width / frame_center (Eigenschaften)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | aktuelle Bildhöhe (manim-Einheiten); **akzeptiert** jede positive Zahl; die Zuweisung **zusammen mit** `frame_width` in einem 16:9-Paar ergibt einen proportionalen Zoom |
| `frame_width` | `float` | `14.222` | aktuelle Bildbreite; **akzeptiert** jede positive Zahl; das alleinige Ändern von ihr / `frame_height` verzerrt das Bild (siehe Hinweis) |
| `frame_center` | `Point3DLike` oder `Mobject` | `[0, 0, 0]` (Bildmitte) | Sucherzentrum; **akzeptiert** beliebige Koordinaten, oder Sie übergeben direkt ein Mobject (die Kamera schwenkt darauf) |

**Rückgabe**: der Getter gibt `float` / `Point3D` zurück; der Setter gibt nichts zurück (wirkt sofort).

#### Beispiel: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #die gewünschte Bildhöhe: auf 2.0 ändern und erneut ausführen, um 4× hineinzuzoomen

    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        cam = self.camera   #die eingebaute bewegliche Kamera von MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #das Ziel links
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #das Ziel rechts
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #Höhe und Breite des Suchers (im Bild platziert: nach dem Hineinzoomen verschwindet ein am Rand klebendes Label vom Bildschirm)
        self.add(a, b, info)   #die beiden Quadrate und die Anzeige zur Szene hinzufügen
        win.play(FadeIn(a, b), run_time=0.5)   #die beiden Quadrate blenden ein: zu diesem Zeitpunkt noch der Standard-Frame
        win.play(Wait(0.4))   #0,4 s halten
        cam.frame_height = self.HEIGHT   #die Höhe ändern
        cam.frame_width = self.HEIGHT * 16 / 9   #die Breite passend auf 16:9 ändern: nur eine gepaarte Zuweisung ergibt einen proportionalen Zoom
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #die Anzeige aktualisieren
        win.play(Wait(1.0))   #1,0 s halten, um das hineingezoomte Bild zu sehen
        win.close()   #das RTM-Fenster schließen


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        cam = self.camera   #die eingebaute bewegliche Kamera von MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #das Ziel links
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #das Ziel rechts
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #Sucherzentrum
        self.add(a, b, info)   #die beiden Quadrate und die Anzeige zur Szene hinzufügen
        win.play(FadeIn(a, b), run_time=0.5)   #die beiden Quadrate blenden ein
        win.play(Wait(0.4))   #0,4 s halten
        cam.frame_center = b   #das Sucherzentrum auf das rote Quadrat verschieben (ein Koordinatenarray wird ebenfalls akzeptiert)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #die Anzeige aktualisieren
        win.play(Wait(1.0))   #1,0 s halten: die Kamera schwenkt nach rechts
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das erste Segment zeigt zunächst zwei Quadrate im Abstand von 5 Einheiten beim Standard-Frame (`8.00 × 14.22`) und setzt dann `frame_height` auf 4.0 und `frame_width` auf 7.11 bei 16:9 — beide zuzuweisen ergibt einen sauberen proportionalen Zoom, das Bild wird sofort zu einer 2×-Nahaufnahme, und die Anzeige wird passend aktualisiert.

Das zweite Segment demonstriert das Schwenken: `cam.frame_center = b` verschiebt das gesamte Sucherzentrum auf das rote Quadrat (diese Zeile akzeptiert auch ein Koordinatenarray, z. B. `cam.frame_center = [4, 0, 0]`), das Bild schwenkt nach rechts, das rote Quadrat wird zentriert und das blaue Quadrat verlässt das Bild.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> Hinweis:
>
> - `frame_height`/`frame_width` sind zwei **unabhängige** Setter — das alleinige Ändern von **einem** verzerrt den Sucher weg von 16:9: CE skaliert jede der beiden Achsen separat (verzerrt das Bild), während RTM proportional nach der Höhe skaliert und die Breite völlig ignoriert, sodass sich die beiden Engines unterscheiden.
> - für einen sicheren proportionalen Zoom: weisen Sie das Paar bei 16:9 zu (wie im Beispiel), oder verwenden Sie `frame.animate.set(width=...)` (es rastet automatisch auf 16:9 ein, siehe MovingCameraScene-Seite).
> - das Platzieren des Anzeigetexts im Bild (`move_to(UP * 1.6)`) ist ebenfalls eine kleine Stolperfalle: nach dem Hineinzoomen geht ein am Rand klebender `to_edge(UP)`-Text direkt vom Bildschirm.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

Richtet die Kamera automatisch auf eine Gruppe von Objekten aus und zoomt so, dass sie genau ins Bild passen. Nur gültig für 2D-Inhalte in der XY-Ebene (es ist ungenau, wenn die Kamera gedreht wurde).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | die Objekte, auf die fokussiert werden soll; ein einzelnes Mobject oder eine Liste funktionieren beide |
| `margin` | `float` | `0` | zusätzlicher Sucherrand (manim-Einheiten); jede nicht-negative Zahl; wird **nur auf der „engeren" Seite** hinzugefügt (die Größe wird von derjenigen Seite aus Breite/Höhe bestimmt, die das größere Verhältnis hat) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: nur Objekte berücksichtigen, die **aktuell auf dem Bildschirm** sind, außerhalb liegende ignorieren |
| `animate` | `bool` | `True` | `True` gibt einen abspielbaren Animations-Builder zurück (zum Übergeben an `win.play`); `False` wirkt sofort, das Bild springt direkt dorthin |

**Rückgabe**: bei `animate=True` ein abspielbarer Animations-Builder; andernfalls der aktualisierte Sucher.

#### Beispiel: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        cam = self.camera   #die eingebaute bewegliche Kamera von MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #das Quadrat links
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #der Kreis rechts
            Dot(color=YELLOW).shift(DOWN * 2),   #der kleine Punkt unten
        )   #die drei Objekte als eine Gruppe
        self.add(group)   #die drei Objekte zur Szene hinzufügen
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #mit einer Animation hineinzoomen, sodass die drei Objekte genau ins Bild passen
        win.play(Wait(0.6))   #0,6 s halten
        win.close()   #das RTM-Fenster schließen


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        cam = self.camera   #die eingebaute bewegliche Kamera von MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #das Quadrat links
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #der Kreis rechts
            Dot(color=YELLOW).shift(DOWN * 2),   #der kleine Punkt unten
        )   #die drei Objekte als eine Gruppe
        self.add(group)   #die drei Objekte zur Szene hinzufügen
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: wirkt sofort, das Bild springt direkt dorthin
        win.play(Wait(1.0))   #1,0 s halten
        win.close()   #das RTM-Fenster schließen


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        cam = self.camera   #die eingebaute bewegliche Kamera von MovingCameraScene
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #ein weit links liegendes Quadrat
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #der Kreis rechts
        self.add(sq, circ)   #das Quadrat und den Kreis zur Szene hinzufügen
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #zuerst auf den Kreis zoomen: das Quadrat verlässt den Frame
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #das Quadrat ist außerhalb des Bildschirms und wird ignoriert: die Kamera bewegt sich nicht
        win.play(Wait(0.5))   #0,5 s halten
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #ohne Einschränkung: das Quadrat zählt mit, also zoomt die Kamera heraus
        win.play(Wait(0.5))   #0,5 s halten und abschließen
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das Video hat nacheinander drei Segmente.

- Das erste packt drei Objekte (Quadrat, Kreis, kleiner Punkt) in eine Gruppe; `cam.auto_zoom(group, margin=0.5)` gibt eine Animation zurück, die „den Sucher um sie herum einpasst", und das Abspielen mit `win.play` ist ein sanftes Hineinzoomen plus eine halbe Einheit Rand.
- Das zweite verwendet dieselbe Gruppe und denselben Rand, aber `animate=False` — es wird keine Animation zurückgegeben, und das Bild springt im Moment des Aufrufs direkt zur Zielansicht.
- Das dritte behandelt `only_mobjects_in_frame`: Es zoomt zuerst auf den Kreis rechts (wodurch das Quadrat links aus dem Frame gedrängt wird), ruft dann `[circ, sq]` mit `only_mobjects_in_frame=True` auf — das Quadrat ist außerhalb des Bildschirms und wird ignoriert, also bewegt sich die Kamera nicht; schließlich zählt derselbe Aufruf ohne Einschränkung das Quadrat mit, sodass die Kamera herauszoomt, um beide einzupassen.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> Hinweis:
>
> - `auto_zoom` gibt einen `frame.animate`-Animations-Builder zurück, und er **muss** an `win.play` übergeben werden, um sich zu bewegen (bei `animate=False` setzt er einfach den Sucher zurecht und kehrt zurück, also nicht in `play` einwickeln).
> - `margin` wird nicht je zur Hälfte auf die vier Seiten verteilt — er wird vollständig zur Größe derjenigen Seite addiert, die proportional enger ist.
> - der typische Einsatz von `only_mobjects_in_frame=True` ist „auf das fokussieren, was bereits in der aktuellen Aufnahme ist, die Kamera nicht herumreißen, um Objekte außerhalb des Bildschirms zu erreichen".

---

Siehe auch: [Camera](01-Camera-die-Cairo-Basiskamera.md), [MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md), [ZoomedScene](../Spezielle-Szenen/03-ZoomedScene-Bild-in-Bild-Zoom-Szene.md), [Scene basics](../Szenen/01-Grundlagen-der-Szene.md)
