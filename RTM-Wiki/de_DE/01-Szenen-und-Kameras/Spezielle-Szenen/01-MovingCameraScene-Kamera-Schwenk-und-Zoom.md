# MovingCameraScene (Kamera-Schwenk und Zoom)

Eine Szene, deren Kamera sich bewegen kann: Der Sicht-Frame `self.camera.frame` ist ein `ScreenRectangle`, und wenn man ihn animiert, schwenkt und zoomt man die Aufnahme. Solange sich `frame` bewegt, gilt die ganze Szene als „in Bewegung“ und wird Frame für Frame neu gezeichnet.

## Parameter

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | Kamera-Klasse. **Übergeben werden kann**: `MovingCamera` (Standard), `MultiCamera` (hat ebenfalls ein `frame`, plus eine zusätzliche Zoom-Kamera), jede andere `Camera`-Unterklasse; **nicht empfohlen**: `Camera` — sie hat kein `frame`, und der ganze Schwenk und Zoom funktioniert nicht mehr |
| `**kwargs` | `Any` | — | wird an `Scene.__init__` weitergegeben; **nur die vier Schlüsselwörter unten** dürfen übergeben werden (`camera_class` ist bereits durch den gleichnamigen Parameter in der Zeile darüber belegt), alles andere löst `TypeError` aus |

> **Rückgabe**: keine (konstruiert eine Instanz).

Die vier Schlüsselwörter, die `**kwargs` akzeptiert:

| Schlüsselwort | Typ / Standardwert | Akzeptierte Werte | Ändern sinnvoll? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (nimmt `config.seed`) | jede ganze Zahl | kann geändert werden; für Reproduzierbarkeit eine Zahl fest eintragen; die Frame-Unterschiede stehen im Beispiel unten |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **nicht sinnvoll zu ändern**: RTM ruft Updater jeden Frame auf, und beide Werte rendern im Test identisch |
| `skip_animations` | `bool` / `False` | `True`, `False` | **nicht sinnvoll zu ändern**: RTM nutzt manims Skip-Pfad nicht, `animate` läuft wie gewohnt, und die Frames sind im Test identisch |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | normalerweise leer lassen | **nicht sinnvoll zu ändern**: RTM kümmert sich selbst um Fenster und Aufzeichnung; ein eigener Renderer wurde nicht getestet, also nicht in dieses Fettnäpfchen treten |

#### Beispiel: `camera_class` ändern

Der Sicht-Frame `self.camera.frame` existiert nur, wenn `camera_class` gleich `MovingCamera` ist (der Standard); wechselt man zu einer einfachen `Camera`, ist `frame` weg, und der ganze Schwenk und Zoom funktioniert nicht mehr.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # Kamera-Klasse: auf "Camera" ändern und neu ausführen, der Sicht-Frame verschwindet

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # "camera_class" an Scene.__init__ weitergeben

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # blaues Quadrat links im Frame
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # rotes Quadrat rechts im Frame
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # Zeile 1: der Name der aktuellen Kamera-Klasse
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # Zeile 2: gibt es einen Sicht-Frame
        ).arrange(DOWN, buff=0.08)   # die beiden Zeilen vertikal stapeln
        head.move_to(left)   # die beiden Zeilen ins linke Quadrat legen; sie skalieren beim Hineinzoomen der Kamera mit
        self.add(left, right, head)   # die drei Objekte zur Szene hinzufügen
        win.play(FadeIn(left), run_time=0.9)   # das linke Quadrat einblenden
        if hasattr(self.camera, "frame"):   # nur "MovingCamera" hat "frame"; eine einfache "Camera" betritt diesen Zweig nie
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # Frame auf 4 verkleinern und nach links bewegen = hineinzoomen
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # Frame auf 14 vergrößern und wieder zentrieren = herauszoomen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er öffnet zuerst ein RTM-Fenster und bindet die aktuelle Szene daran, platziert dann je ein Quadrat auf jeder Seite des Frames und legt zwei Textzeilen — „welche Kamera wird verwendet“ und „hat diese Kamera einen Sicht-Frame“ — ins linke Quadrat.

Während der Wiedergabe blendet er das linke Quadrat ein und prüft dann, ob `self.camera` ein `frame` hat: Wenn ja, verkleinert er den Frame auf 4 und verschiebt ihn zum linken Quadrat (Hineinzoomen), vergrößert ihn dann auf 14 und zentriert wieder (Herauszoomen); wenn nicht, tut er nichts und wartet nur 0,5 s. Ändert man also `CAM` zu `Camera` und führt es erneut aus, findet der Schwenk und Zoom nie statt, während die beiden Zeilen von `frame=True` zu `frame=False` wechseln.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> Hinweis: `MLWindow(w, h)` gibt genau die angeforderte Größe aus; eine gültige, aber ungetestete Kombination gibt eine Hinweiszeile aus, und eine Größe außerhalb der Grenzen löst `OutputFormatError` aus.
>
> Die beiden Beschriftungen liegen **innerhalb** des Quadrats (Weltkoordinaten), skalieren beim Hineinzoomen der Kamera also mit — was genau der Beweis dafür ist, dass „die Kamera sich wirklich bewegt“.
>
> Außerdem existiert nach dem Wechsel zu `Camera` `self.camera.frame` nicht, und das Beispiel fällt auf den `hasattr`-Zweig zurück — wenn eigener Code direkt auf `self.camera.frame` zugreift, löst er `AttributeError` aus.

#### Beispiel: `**kwargs` ändern

`**kwargs` wird unverändert an `Scene.__init__` weitergegeben. `random_seed` verändert die Zufallssequenz, was direkt sichtbar ist; im Test verändern `always_update_mobjects` / `skip_animations` die Frames von RTM nicht (siehe die `**kwargs`-Tabelle am Anfang dieses Abschnitts).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # Zufalls-Seed: auf 7 ändern und neu ausführen, die Farbreihenfolge der Quadratreihe ändert sich

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # "random_seed" an Scene.__init__ weitergeben

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # den aktuellen Seed oben am Bildschirm anzeigen
        order = [0, 1, 2, 3, 4]   # eine Indexliste 0~4 vorbereiten
        random.shuffle(order)   # mischen; das Ergebnis wird durch den Konstruktorparameter "random_seed" bestimmt
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # fünf Farben
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # die Reihenfolge zum Vergleich in der Konsole ausgeben
        win.play(FadeIn(g), run_time=1.0)   # die ganze Reihe einblenden
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er mischt `[0, 1, 2, 3, 4]` mit der durch `random_seed` bestimmten Zufallssequenz und blendet dann fünf farbige Quadrate ein, die in der gemischten Reihenfolge von links nach rechts angeordnet sind, während oben am Bildschirm der aktuelle Seed angezeigt und das Mischergebnis zusätzlich in der Konsole ausgegeben wird.

Die Szene hat keine andere Zufallsquelle, also wird die Farbreihenfolge der Reihe vollständig durch die eine Zahl `random_seed` bestimmt.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> Hinweis: `random_seed` beeinflusst nur die Zufallszahlen, nicht die Animation selbst; trägt man `SEED` fest ein, kommt jeder Lauf identisch heraus, und eine andere ganze Zahl ergibt eine andere Anordnung. Außerdem ist `Square` standardmäßig nur mit Kontur und ohne Füllung; für ein solides Quadrat selbst `.set_fill(color, 0.6)` hinzufügen.

Wird in derselben Szene nur diese eine Zahl geändert, unterscheiden sich die beiden Videos Pixel für Pixel — während das Ändern nur der anderen Parameter (etwa `always_update_mobjects`, `skip_animations`) RTM zwei byte-identische Frames ausgeben lässt:

| `**kwargs` | RTM-Messung |
| --- | --- |
| `random_seed` | die Frames ändern sich mit dem Seed (Tabelle oben) |
| `always_update_mobjects` | kein Unterschied: RTM ruft Updater jeden Frame auf, anders als manims „ein stilles Wait friert alles ein“ |
| `skip_animations` | kein Unterschied: RTM nutzt manims Skip-Pfad nicht, `animate` läuft wie gewohnt |

### self.camera.frame (der Sicht-Frame)

**Was er tut**: das Sicht-Frame-Mobject der Kamera (`ScreenRectangle`). Ruft man darauf `save_state()` / `animate.set(width=...)` / `Restore(...)` auf, schwenkt und zoomt man die Aufnahme; er wird von `MovingCamera` bereitgestellt und hat keinen eigenen Konstruktorparameter.

Die Eigenschaften, die direkt gelesen und geschrieben werden können, stehen unten (Ändern mit `.animate` erzeugt Kamerabewegung):

| Parameter | Typ | Standardwert | Akzeptierte Werte | Ändern sinnvoll? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | jede positive Zahl, üblich `2` ~ `14` | kann geändert werden (Zoomen ist genau das); nicht so klein machen, dass kein einziges Objekt mehr hineinpasst, sonst wird der ganze Bildschirm schwarz |
| `height` | `float` | `8.0` | jede positive Zahl | **nicht sinnvoll, direkt zu setzen**: `width` / `height` sind auf 16:9 festgelegt, ändert man das eine, folgt das andere automatisch (`width=4` → `height=2.25`) |
| Position (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (Frame-Mitte) | beliebige Koordinaten | kann geändert werden (Schwenken ist genau das); beachten, dass `center()` eine Methode ist und nicht zugewiesen werden kann |

**Rückgabe**: die Eigenschaft selbst ist ein `ScreenRectangle`; ihre Position und Größe können gelesen und geschrieben werden (standardmäßig `height=8.0`, `width=14.222`).

#### Beispiel: `self.camera.frame`

`set(width=...)` ändert nur den Zoom und `move_to(...)` nur die Mitte — die beiden Aufgaben sind klar getrennt; `save_state()` + `Restore(...)` holt die Kamera zur anfänglichen Vollansicht zurück.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # Breite des Sicht-Frames: auf 2.0 für einen näheren Schritt, auf 14.0 für die Vollansicht setzen

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # das linke Ziel
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # das rechte Ziel
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # die aktuelle Breite des Sicht-Frames anzeigen

        def pin(m):   # die Beschriftung am unteren Rand des Sicht-Frames halten und mit der Frame-Breite skalieren, damit ihre Bildschirmgröße nie ändert
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # die Breitenbeschriftung am unteren Rand des Sicht-Frames anheften
        self.add(a, b, t)   # die drei Objekte zur Szene hinzufügen
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # Standard: height 8.0, width 14.222
        self.camera.frame.save_state()   # den aktuellen (Vollansicht-)Zustand merken, damit Restore ihn später zurückholen kann
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # nur die Breite ändern = nur zoomen, die Frame-Mitte bleibt stehen
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # nur die Mitte ändern = nur schwenken, der Zoom ändert sich nicht
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # die Breite ist noch der oben gesetzte Wert, die Mitte ist zu a gewandert
        win.play(Restore(self.camera.frame), run_time=1.5)   # aus save_state zurück zur Vollansicht
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er legt zuerst je ein Quadrat auf jede Seite und eine Breitenbeschriftung, die der Kamera am unteren Rand folgt, und gibt die Anfanggröße des Sicht-Frames aus (`height=8.0`, `width=14.222`), dann merkt sich `save_state()` die Vollansicht.

Danach folgen drei Schritte der Reihe nach — nur `width` ändern (die Frame-Mitte bleibt stehen, nur der Zoom), nur `move_to` ändern (der Zoom bleibt, nur der Schwenk) und per `Restore` in einem Zug zur ursprünglichen Vollansicht zurückkehren, dann 0,5 s warten und fertig. Die Konsole gibt die Größe vor und nach dem Zoomen aus, wo man sieht, dass die Breite zu `WIDTH` wird und die Höhe im 16:9-Verhältnis automatisch folgt.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> Hinweis: Der Sicht-Frame ist 16:9, also berechnet `set(width=...)` die `height` für einen (`width=4` → `height=2.25`); deshalb `height` **nicht** selbst ändern, sonst bricht das Seitenverhältnis.
>
> Auch nicht zu stark hineinzoomen — ist `width` so klein, dass kein einziges Objekt mehr hineinpasst, ist der ganze Bildschirm schwarz; das Beispiel legt die beiden Quadrate genau bei `±1.5` ab, damit bei `width=2.0` noch etwas im Frame ist.
>
> Die Breitenbeschriftung ist am unteren Rand des Sicht-Frames angeheftet und skaliert mit der Frame-Breite, sodass sie auf dem Bildschirm immer gleich groß aussieht, egal wie man zoomt.

Die drei Sicht-Frame-Breiten ergeben drei sichtbar unterschiedliche Frames; in jedem Clip bewegt `move_to(a)` nur die Mitte und `Restore` setzt sowohl Zoom als auch Mitte zurück.

---

Siehe auch: [MovingCamera](../Kameras/02-MovingCamera-die-bewegliche-Kamera.md), [ZoomedScene](03-ZoomedScene-Bild-in-Bild-Zoom-Szene.md), [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)
