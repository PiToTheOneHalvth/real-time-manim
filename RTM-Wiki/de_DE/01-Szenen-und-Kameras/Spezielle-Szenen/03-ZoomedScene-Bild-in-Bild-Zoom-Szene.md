# ZoomedScene (Bild-in-Bild-Zoom-Szene)

Eine Bild-in-Bild-Zoom-Szene: eine Unterklasse von `MovingCameraScene` mit einer eingebauten „Zoom-Kamera“ (`self.zoomed_camera`, selbst eine `MovingCamera`) und einem kleinen Fenster, das das gezoomte Ergebnis anzeigt (`self.zoomed_display`); `setup()` erzeugt beide Objekte automatisch.

Sobald das Zoomen aktiviert ist, zeigt das kleine Fenster fortlaufend das, was die Zoom-Kamera erfasst – legt man den Sichtrahmen über ein kleines Ziel, wächst dieses Ziel im Fenster. Im RTM-Test funktioniert die gesamte Bild-in-Bild-Kette (einschließlich der Eingangsanimation mit `animate=True` und der manuellen Sequenzierung).

## Parameter

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | Haupt-Kameraklasse. **Nicht empfohlen** zu ändern: Das Registrieren des kleinen Fensters in der Hauptkamera beruht auf `add_image_mobject_from_camera` von `MultiCamera` |
| `zoomed_display_height` | `float` | `3` | Höhe des Zoom-Fensters (im Bildschirmraum, keine proportionale Beziehung zum Haupt-Frame); **akzeptiert** jede positive Zahl |
| `zoomed_display_width` | `float` | `3` | Breite des Zoom-Fensters; **akzeptiert** jede positive Zahl, Beispiel 2 verwendet `4` |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | Mittelpunkt-Koordinate des kleinen Fensters; ist sie `None` (der Standardwert), wird es über `corner` positioniert, normalerweise leer lassen |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | in welcher Ecke das kleine Fenster sitzt; **akzeptiert** `UP + RIGHT` (oben rechts, Standard), `DOWN + LEFT` (unten links) und andere Richtungskombinationen |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | Abstand zwischen dem kleinen Fenster und der Ecke; **akzeptiert** positive Zahlen, Beispiel 2 verwendet `0.3` |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | Konfiguration der Zoom-Kamera (Sichtrahmen), normalerweise unverändert lassen |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | Konfiguration des `ImageMobject` des kleinen Fensters, normalerweise leer lassen |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | Startposition des Zoom-Sichtrahmens (entscheidet, was direkt nach dem Einschalten gezoomt wird); man kann sie ändern, doch die Beispiele verschieben ihn an Ort und Stelle mit `frame.move_to()` |
| `zoom_factor` | `float` | `0.15` | der Kehrwert des Zoom-Faktors: Sichtrahmen-Größe = kleines Fenster × `zoom_factor`, also **je kleiner, desto größer der Zoom**; **akzeptiert** `0.05` ~ `0.5`, die Beispiele vergleichen `0.15` und `0.08` |
| `image_frame_stroke_width` | `float` | `3` | Konturbreite des weißen Rahmens des kleinen Fensters; **akzeptiert** `0` (kein Rahmen) ~ `6` |
| `zoom_activated` | `bool` | `False` | **nicht empfohlen, von Hand zu setzen**: wird von `activate_zooming()` verwaltet; setzt man es manuell auf `True`, wird nur der Registrierungsschritt übersprungen, und es schlägt schlicht fehl |
| `**kwargs` | `Any` | — | wird an `MovingCameraScene.__init__` weitergegeben (der Sichtrahmen und so weiter, siehe [MovingCameraScene](01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md)) |

> **Rückgabe**: keine (erzeugt eine Instanz).

#### Beispiel: Ändern der Konstruktorparameter

Dieselbe Szene und dieselbe Menge an Animationen, nur vier Konstruktorparameter getauscht: die Standardstufe (`0.15`, `3×3`, oben rechts) und eine härtere (`0.08`, `4×2.5`, unten links).

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ein "kleines und dichtes" Ziel: kleiner Text und Punkte, ohne Zoom unlesbar
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # sehr kleiner Titeltext
        Dot(radius=0.04, color=GREEN),              # zwei kleine Punkte
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # links unterhalb der Mitte im Frame platzieren

class ZoomBase(ZoomedScene):
    LABEL = ""   # Unterklassen tragen den Titeltext dieses Clips hier ein
    KW = {}      # Unterklassen tragen die an ZoomedScene.__init__ zu übergebenden Konstruktorparameter hier ein

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # die Schlüssel aus "KW" an ZoomedScene.__init__ übergeben

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        target = make_target()   # das kleine Ziel, in das hineingezoomt wird
        self.add(target)   # zur Szene hinzufügen (es ist hier zu klein, um es zu lesen)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # der obere Titel zeigt die aktuellen Konstruktorparameter
        self.add(cap)   # zur Szene hinzufügen (in einer 2D-Szene wird Text standardmäßig an den Bildschirm geheftet)
        self.activate_zooming(animate=False)   # Zoomen einschalten: das kleine Fenster erscheint sofort, ohne Animation
        self.zoomed_camera.frame.move_to(target)   # den Sichtrahmen der Lupe über das Ziel legen
        win.play(Wait(0.8))   # 0.8s pausieren, um das gezoomte Ergebnis zu sehen
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # das Ziel nach rechts, aus dem Sichtrahmen heraus, bewegen
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # der Sichtrahmen folgt ihm
        win.play(Wait(0.4))   # 0.4s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # die Standardstufe: Rahmen bei 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # die härtere Stufe: Rahmen bei 8% = etwa 12-facher Zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

Was dieser Code tut: Jeder Clip platziert ein Ziel, das zu klein zum Lesen ist (kleiner Text + zwei kleine Punkte), `activate_zooming(animate=False)` lässt das kleine Fenster sofort erscheinen, und dann bewegt sich der Zoom-Sichtrahmen mit `move_to` über das Ziel – das kleine Fenster zeigt unmittelbar das gezoomte Bild. Anschließend bewegt sich das Ziel nach rechts aus dem Sichtrahmen heraus (das Fenster wird leer), und der Sichtrahmen folgt mit `animate.move_to`, um sich wieder auszurichten.

Der einzige Unterschied zwischen den beiden Clips sind die Konstruktorparameter: Der erste ist die Standardstufe `0.15` / `3×3` / oben rechts, der zweite `0.08` / `4×2.5` / unten links bündig bei `0.3`, etwa 12-facher Zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> Hinweis: `zoom_factor` ist „der Sichtrahmen relativ zum kleinen Fenster“, also **je kleiner, desto größer der Zoom** (`0.15` ≈ 6,7-fach, `0.08` ≈ 12,5-fach), nicht „Zoom 0,15-fach“.
>
> Der Sichtrahmen `self.zoomed_camera.frame` ist einfach der Sichtrahmen von `MovingCamera`; `.animate.move_to(...)` darauf lässt die Lupe dem Ziel folgen (das Ziel zuerst herausrutschen zu lassen und den Rahmen dann aufholen zu lassen, ist der Beweis dafür, dass sich der Sichtrahmen bewegt).
>
> Breite und Höhe des kleinen Fensters stehen in überhaupt keiner proportionalen Beziehung zum Haupt-Frame, also kann man beliebige Werte einsetzen; das Ändern der Ecke ändert nur `zoomed_display_corner`.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

Aktiviert das Zoomen: Es registriert das kleine Fenster in der Hauptkamera, legt es auf die Vordergrundebene und setzt `zoom_activated` auf `True`. Erst danach ist `self.zoomed_camera.frame` „der Sichtrahmen der Lupe“, und durch `animate`-ing darauf wählt man, wohin gezoomt wird.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: das kleine Fenster erscheint in einem Frame; `True`: es spielt zuerst „Kamera fährt hinein“ und dann „kleines Fenster ploppt heraus“ als zwei Eingangsanimationen (intern `self.play`, also unter RTM zuerst `self.play = win.play` setzen) |

> **Rückgabe**: keine.

#### Beispiel: Ändern von `activate_zooming(animate)`

Dieselbe Szene mit nur getauschtem `animate`-Parameter, ausgeführt als zwei Clips: sofortiges Erscheinen vs. mit Eingangsanimationen.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ein "kleines und dichtes" Ziel: kleiner Text und Punkte, ohne Zoom unlesbar
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # sehr kleiner Titeltext
        Dot(radius=0.04, color=GREEN),              # zwei kleine Punkte
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # links unterhalb der Mitte im Frame platzieren

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # Unterklassen ändern es auf True, um die Eingangsanimation des kleinen Fensters zu sehen
    LABEL = ""        # Unterklassen tragen den Titeltext dieses Clips hier ein

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # beide Klassen teilen denselben zoom_factor und vergleichen nur animate

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # bei animate=True ruft activate_zooming intern self.play auf, also zuerst an das Fenster anbinden
        target = make_target()   # das kleine Ziel, in das hineingezoomt wird
        self.add(target)   # zur Szene hinzufügen
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # der obere Titel zeigt den Wert von animate
        self.add(cap)   # zur Szene hinzufügen
        self.activate_zooming(animate=self.ANIMATE)   # False = das kleine Fenster erscheint sofort; True = zuerst die Kamera hineinfahren, dann das Fenster herausploppen lassen
        self.zoomed_camera.frame.move_to(target)   # den Sichtrahmen der Lupe über das Ziel legen
        win.play(Wait(0.8))   # 0.8s pausieren, um das gezoomte Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # das kleine Fenster erscheint direkt
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # die Eingangsanimationen abspielen
    LABEL = "activate_zooming(animate=True)"
```

Was dieser Code tut: Die Basisklasse legt `zoom_factor` auf `0.15` fest und lässt nur die Unterklassen `ANIMATE` umschalten. Im ersten Clip `animate=False`: Das kleine Fenster erscheint in einem Frame und der Sichtrahmen geht direkt auf das Ziel und beginnt zu zoomen; im zweiten `animate=True`: Es spielt zuerst „Kamera fährt hinein“ (der Sichtrahmen schrumpft vom Vollbild auf die Zoom-Größe), dann „kleines Fenster ploppt heraus“ (das Fenster entfaltet sich aus der Ecke), und erst nach Abschluss der Animationen richtet es sich auf das Ziel aus.

Die beiden Clips enden mit demselben Frame; der einzige Unterschied ist, wie das kleine Fenster seinen Auftritt hat.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> Hinweis: Bei `animate=True` spielt `activate_zooming` zwei Animationen hintereinander ab, also muss man unter RTM zuerst `self.play = win.play` schreiben, sonst werden die Animationen nicht abgespielt.
>
> Vor `activate_zooming` ist das kleine Fenster noch nicht in der Hauptkamera registriert und im Frame überhaupt nicht zu sehen, also muss `frame.move_to(target)` **danach** kommen. Die beiden Unterklassen unterscheiden sich nur durch ein einziges Boolean, man kann also `ANIMATE` umschalten und sie nebeneinander erneut ausführen.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

Sie geben jeweils die Animation „Kamera fährt hinein“, die Animation „kleines Fenster ploppt heraus“ und das aktuelle Zoom-Verhältnis zurück; wenn man den Auftritt selbst sequenzieren möchte, verwendet man dieses Trio statt `activate_zooming(animate=True)`.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | Dauer der Hineinfahr-Animation (nur `get_zoom_in_animation`, das Beispiel verwendet `1.2`) |
| `**kwargs` | `Any` | — | wird an `ApplyMethod` weitergegeben (beide Animationsmethoden akzeptieren es, z. B. `run_time=0.8`) |

> **Rückgabe**: Die beiden Animationsmethoden geben `ApplyMethod` zurück (an `win.play` übergeben, um sie abzuspielen); `get_zoom_factor` gibt das `float`-Zoom-Verhältnis zurück (keine Parameter), gemessen als `= Höhe des Sichtrahmens ÷ Höhe des kleinen Fensters`, passend zum Konstruktorparameter `zoom_factor`.

#### Beispiel: `get_zoom_in_animation` von Hand ausführen

Die drei Schritte von `activate_zooming(animate=True)` von Hand ausführen, das Tempo vollständig kontrollieren und am Ende `get_zoom_factor()` ausgeben.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ein "kleines und dichtes" Ziel: kleiner Text und Punkte, ohne Zoom unlesbar
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # sehr kleiner Titeltext
        Dot(radius=0.04, color=GREEN),              # zwei kleine Punkte
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # links unterhalb der Mitte im Frame platzieren

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # die Standardstufe 0.15

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # alle unten von Hand sequenzierten Animationen laufen über win.play
        target = make_target()   # das kleine Ziel, in das hineingezoomt wird
        self.add(target)   # zur Szene hinzufügen

        # die drei Schritte von activate_zooming(animate=True) von Hand ausführen und selbst takten:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) das kleine Fenster in der Hauptkamera registrieren
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "Kamera fährt hinein": der Sichtrahmen schrumpft vom Vollbild auf die Zoom-Größe
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "kleines Fenster ploppt heraus": es entfaltet sich aus der Fensterposition
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # Sichtrahmen und kleines Fenster nach oben legen

        ratio = self.get_zoom_factor()   # Zoom-Verhältnis = Höhe des Zoom-Sichtrahmens / Höhe des kleinen Fensters
        print("get_zoom_factor() =", ratio)   # das Zoom-Verhältnis in der Konsole ausgeben
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # oben zusätzlich eine Kopie anzeigen
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # zur Szene hinzufügen
        self.zoomed_camera.frame.move_to(target)   # den Sichtrahmen der Lupe über das Ziel legen
        win.play(Wait(0.8))   # 0.8s pausieren, um das gezoomte Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er zerlegt `activate_zooming(animate=True)` und baut es selbst auf – (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` registriert das kleine Fenster in der Hauptkamera (das ist das Erste, was `activate_zooming` intern tut), (2) er spielt `get_zoom_in_animation(run_time=1.2)` ab, sodass der Sichtrahmen vom Vollbild auf die Zoom-Größe schrumpft, (3) er spielt `get_zoomed_display_pop_out_animation(run_time=0.8)` ab, sodass das kleine Fenster aus der Ecke herausploppt, und dann legt `add_foreground_mobjects` den Sichtrahmen und das kleine Fenster auf die oberste Ebene.

Danach gibt `get_zoom_factor()` das Zoom-Verhältnis sowohl in der Konsole als auch oben auf dem Bildschirm aus, und schließlich richtet er sich auf das Ziel aus, um das gezoomte Ergebnis zu zeigen.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> Hinweis: Die Reihenfolge der drei Schritte darf nicht vertauscht werden – das kleine Fenster muss registriert sein, bevor die beiden Animationen abgespielt werden, und schließlich legt `add_foreground_mobjects(...)` den Sichtrahmen und das kleine Fenster auf die oberste Ebene, sonst drückt der Szeneninhalt auf das kleine Fenster.
>
> `get_zoom_in_animation` hat standardmäßig `run_time=2`; beim manuellen Sequenzieren übergibt man einen eigenen Wert, um zum Tempo zu passen.
>
> Gemessen gibt `get_zoom_factor()` `0.15` zurück, genau den Wert des Konstruktorparameters `zoom_factor` (Höhe des Sichtrahmens ÷ Höhe des kleinen Fensters).

---

Siehe auch: [MovingCameraScene](01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md), [MovingCamera](../Kameras/02-MovingCamera-die-bewegliche-Kamera.md), [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)
