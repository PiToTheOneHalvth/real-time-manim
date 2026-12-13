# ThreeDCamera (die 3D-Kamera)

Die 3D-Kamera: Die Ansicht ist in fünf `ValueTracker`s (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`) gespeichert, sodass sich sowohl das Ganze `set`/`get` als auch die Tracker direkt animieren lassen; Beleuchtung, Schattierung und der Projektionsmodus liegen ebenfalls in ihrer Verantwortung.

Die Ansicht wird normalerweise über `ThreeDScene`'s `set_camera_orientation` / `move_camera` gesetzt (siehe [ThreeDScene](../Spezielle-Szenen/02-ThreeDScene-3D-Szene.md)), und diese Seite behandelt die **eigenen** Konstruktorparameter und Methoden der Kamera.

## Parameter

### Klasse ThreeDCamera (Konstruktorparameter)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | Brennweite; **akzeptiert** jede positive Zahl, ein größerer Wert ergibt eine flachere Perspektive; `set_focal_distance` zur Laufzeit verwenden |
| `shading_factor` | `float` | `0.2` | Stärke der Hell-/Dunkel-Schattierung; **nicht übergeben**: in 0.21 wird es gespeichert, aber nicht verwendet (nichts in der Codebasis liest es), sodass kein Wert das Bild verändert |
| `default_distance` | `float` | `5.0` | Standardabstand; **nicht übergeben**: wie oben, gespeichert, aber ungenutzt |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | Position der Lichtquelle; **akzeptiert** beliebige Koordinaten — auf die gegenüberliegende Seite verschieben und die hellen/dunklen Flächen des Würfels wechseln (Beispiel Segment 2) |
| `should_apply_shading` | `bool` | `True` | ob 3D-Objekte schattiert werden; **akzeptiert** `True`/`False`, und das Ändern des Attributs zur Laufzeit funktioniert ebenfalls (Beispiel Segment 3) |
| `exponential_projection` | `bool` | `False` | exponentielle Projektion verwenden, um Verzerrung in der Ferne zu reduzieren; **akzeptiert** `True`/`False` (siehe den Projektabschnitt für das Beispiel) |
| `phi` | `float` | `0` | anfänglicher Polarwinkel (Winkel zur Z-Achse, Bogenmaß); **akzeptiert** Bogenmaß (wirksam, wie im Konstruktor übergeben, Beispiel Segment 1) |
| `theta` | `float` | `-90 * DEGREES` | anfänglicher Azimut (um die Z-Achse, Bogenmaß); wie oben |
| `gamma` | `float` | `0` | anfänglicher Rollwinkel (Bogenmaß); wie oben |
| `zoom` | `float` | `1` | anfänglicher Zoomfaktor; wie oben |
| `**kwargs` | `Any` | — | weitergeleitet an `Camera.__init__` (siehe [Camera](01-Camera-die-Cairo-Basiskamera.md)) |

**Rückgabe**: keine (erzeugt eine Instanz).

Wie Konstruktorparameter durchgereicht werden: `camera_class` von `Scene` akzeptiert nur eine **Klasse**, und der Renderer baut die Kamera mit einem argumentlosen `camera_class()`-Aufruf — um Konstruktorparameter hineinzubekommen, muss `functools.partial(ThreeDCamera, ...)` oder eine Unterklasse, die die Standardwerte überschreibt, verwendet werden (die Beispiele verwenden `partial`).

Beachte auch die Unterscheidung: der Parameter „default angled camera orientation“ im Konstruktor von `ThreeDScene` (`default_angled_camera_orientation_kwargs`) ist **gespeichert, aber ungenutzt** (beide Engines rendern eine Frontalansicht, siehe die [ThreeDScene](../Spezielle-Szenen/02-ThreeDScene-3D-Szene.md)-Seite), also nicht mit den eigenen `phi`/`theta` von `ThreeDCamera` verwechseln.

#### Beispiel: Klasse ThreeDCamera (Konstruktorparameter)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #„camera_class“ akzeptiert nur eine Klasse (der Renderer ruft sie ohne Argumente auf, um die Kamera zu bauen),
        #Konstruktorparameter müssen in functools.partial verpackt werden, um durchzukommen
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #Beschriftung oben
        self.camera.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften, damit er sich nicht mit der Kamera dreht
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cube, cap)   #die Achsen, den Würfel und den Titel zur Szene hinzufügen
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein: die Ansicht ist bereits angewinkelt
        win.play(Wait(1.2))   #1,2 s halten: die initiale Ansicht aus den Konstruktorparametern wirkt direkt
        win.close()   #das RTM-Fenster schließen


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #auch "light_source_start_point" mit partial in den Konstruktor übergeben: das Licht wechselt nach oben-rechts-vorne
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #Beschriftung oben
        self.camera.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cube, cap)   #die Achsen, den Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit auf den Winkel des vorherigen Segments zurücksetzen, um nur die Beleuchtung zu vergleichen
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein: seine hellen/dunklen Flächen sind entgegengesetzt zum vorherigen Segment
        win.play(Wait(1.0))   #1,0 s halten
        win.close()   #das RTM-Fenster schließen


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #Beschriftung oben
        self.camera.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cube, cap)   #die Achsen, den Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein: die Flächen haben unterschiedliche Helligkeit
        win.play(Wait(0.7))   #0,7 s halten
        self.camera.should_apply_shading = False   #Schattierung ausschalten: alle Flächen werden zur gleichen Farbe
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #den Beschriftungstext entsprechend austauschen
        win.play(Wait(1.0))   #1,0 s halten, um die flache Farbe zu sehen
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: drei gegenübergestellte Segmente.

- Segment 1 verwendet nur den Konstruktorparameter `partial(ThreeDCamera, phi=70°, theta=-60°)`, um eine angewinkelte Ansicht zu setzen — ganz **ohne** `set_camera_orientation`-Aufruf ist das Bild von Anfang an angewinkelt, was beweist, dass die Ansichts-Konstruktorparameter von `ThreeDCamera` wirklich funktionieren.
- Segment 2 dreht die Lichtquelle vom Standard „unten-links-hinten“ auf „oben-rechts-vorne“ (`9*UP + 7*RIGHT + 10*OUT`), setzt die Ansicht mit einem expliziten Aufruf auf denselben Winkel zurück und vergleicht nur die Beleuchtung: die hellen/dunklen Flächen des Würfels wechseln vollständig.
- Segment 3 demonstriert `should_apply_shading`: In der ersten Hälfte haben die Flächen unterschiedliche Helligkeit (Schattierung an), und nach dem Ausschalten in der Mitte werden alle Flächen zum gleichen Blau (flache Farbe).

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> Hinweis:
>
> - eine durch Frame-Extraktion verifizierte Schlussfolgerung: Die eigenen Konstruktorparameter `phi`/`theta`/`gamma`/`zoom` von `ThreeDCamera` **wirken beide** unter RTM und ManimCE (Segment 1); was wirklich „gespeichert, aber ungenutzt“ ist, sind `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` auf der `ThreeDScene`-Seite.
> - trotzdem ist es im Alltag immer noch am besten, `self.set_camera_orientation(...)` explizit in `construct` aufzurufen — es hängt nicht von der Konstruktorkette ab und ist am direktesten und am einfachsten zu ändern.
> - `shading_factor`/`default_distance` sind tote Parameter in 0.21, also nicht versuchen, sie abzustimmen.
> - `MLWindow(w, h)` gibt aus, was angefordert wird; gültige, aber ungetestete Kombinationen geben eine Hinweiszeile aus.

### ThreeDCamera-Ansichtsparameter (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| Parameter / Rückgabe | Typ | Beschreibung |
| --- | --- | --- |
| `value` (die fünf `set_*`) | `float` | **akzeptiert** jede Zahl: `set_phi`/`set_theta`/`set_gamma` im Bogenmaß (oft mit `DEGREES`), `set_zoom` einen Multiplikator, `set_focal_distance` eine Längeneinheit; alle wirken **sofort** (keine Animation) |
| fünf `get_*` | `float` | liest die aktuelle Ansicht zurück, gibt einen `float` zurück |
| `get_value_trackers()` | `list[ValueTracker]` | gibt die 5 Tracker `[phi, theta, focal_distance, gamma, zoom]` zurück; einen Tracker zu `animate`n ist eine animierte Ansichtsänderung |

#### Beispiel: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #Beschriftung oben
        cam.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #Messwerte der fünf Ansichtsparameter
        cam.add_fixed_in_frame_mobjects(info)   #die Messwerte ebenfalls an den Bildschirm anheften
        self.add(axes, cube, cap, info)   #die Achsen, den Würfel, den Titel und die Messwerte zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein
        cam.set_focal_distance(18.0)   #die Brennweite ändern: wirkt sofort
        cam.set_zoom(1.15)   #den Zoom ändern: wirkt sofort
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #die Messwerte aktualisieren
        win.play(Wait(1.2))   #1,2 s halten, um das gezoomte Bild zu sehen
        win.close()   #das RTM-Fenster schließen


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #Beschriftung oben
        cam.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cube, cap)   #die Achsen, den Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        trackers = cam.get_value_trackers()   #5 ValueTrackers: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #den Theta-Tracker animieren: die Kamera umkreist
        win.play(Wait(0.6))   #0,6 s halten und abschließen
        win.close()   #das RTM-Fenster schließen


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   #ein blauer Würfel als Referenz
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #Beschriftung oben
        cam.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cube, cap)   #die Achsen, den Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        win.play(FadeIn(cube), run_time=0.5)   #der Würfel blendet ein
        cam.set_phi(0.6)   #den Polarwinkel ändern: wirkt sofort, eine flachere Draufsicht
        cam.set_gamma(0.25)   #den Rollwinkel ändern: wirkt sofort, das Bild rollt um die Ansichtsachse
        win.play(Wait(1.2))   #1,2 s halten, um die Ansicht nach dem Sprung zu sehen
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Jedes Segment demonstriert eine Art der Verwendung.

- Segment 1 liest die fünf Ansichtsparameter auf den Bildschirm; die beiden Zeilen `set_focal_distance(18.0)` + `set_zoom(1.15)` schieben das Bild **sofort** näher heran — die Messwerte aktualisieren sich im Gleichschritt zu `zoom=1.15 focal=18.0`.
- Segment 2 spielt mit den Trackern: `get_value_trackers()` gibt die 5 `ValueTracker`s in der Reihenfolge `[phi, theta, focal_distance, gamma, zoom]` zurück; das Animieren von Index 1, dem Theta-Tracker, lässt die Kamera die Szene sanft umkreisen.
- Segment 3 demonstriert einen sofortigen Ansichtssprung: `set_phi(0.6)` lässt die Kamera flacher nach unten blicken und `set_gamma(0.25)` rollt das Bild um die Ansichtsachse; beide Zeilen wirken in einem Schritt ohne Übergangsanimation.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> Hinweis:
>
> - alle `set_*` sind sofortige Sprünge; für einen sanften Übergang entweder einen Tracker `animate`n (Segment 2) oder `move_camera` von `ThreeDScene` verwenden (siehe die [ThreeDScene](../Spezielle-Szenen/02-ThreeDScene-3D-Szene.md)-Seite).
> - ein Tracker ist ein gewöhnlicher `ValueTracker` und kann auch in eine `AnimationGroup` aufgenommen und zusammen mit anderen Animationen abgespielt werden.
> - Winkel sind immer im Bogenmaß — ob `0.6` von Hand geschrieben oder `70 * DEGREES`, beides sind Bogenmaßwerte.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | die zu fixierenden (oder zu lösenden) Objekte |
| `use_static_center_func` | `bool` | `False` | nur `add_fixed_orientation_mobjects`: das Rotationszentrum auf das Zentrum zum Aufrufzeitpunkt festlegen (spart eine `get_center`-Berechnung pro Frame) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | nur `add_fixed_orientation_mobjects`: ein benutzerdefiniertes Rotationszentrum für die Orientierungssperre |

**Rückgabe**: Keine von ihnen gibt etwas zurück. `add_fixed_in_frame_mobjects` **heftet das Objekt an den Bildschirm** (sowohl Position als auch Orientierung sind gesperrt, und es bewegt sich nicht, wie auch immer die Kamera sich dreht; gut für Titel und Formeln in einer 3D-Szene); `add_fixed_orientation_mobjects` sperrt nur die **Orientierung** (das Objekt sitzt weiterhin im 3D-Raum und folgt der Perspektive, aber es kippt nicht vollständig um wie ein gewöhnliches 3D-Objekt); `remove_*` macht das rückgängig.

#### Beispiel: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #move_camera ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cube = Cube(side_length=1.2).set_color(BLUE)   #ein blauer Würfel als Referenz
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #ein Titel, der das Anheften an den Bildschirm demonstriert
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #eine Beschriftung, die die Orientierungssperre demonstriert
        tag.next_to(cube, UP)   #die Beschriftung im 3D-Raum über dem Würfel platzieren
        cam.add_fixed_in_frame_mobjects(title)   #Titel: sowohl Position als auch Orientierung an den Bildschirm gesperrt
        title.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        cam.add_fixed_orientation_mobjects(tag)   #Beschriftung: nur die Orientierung ist gesperrt, die Position bleibt im 3D-Raum
        self.add(axes, cube, tag, title)   #die vier Objekte zur Szene hinzufügen: die add_fixed_* der Kamera registrieren nur den Zeichenmodus, sie fügen nicht automatisch hinzu
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #die Ansicht explizit setzen
        win.play(Wait(0.8))   #0,8 s halten, um die Positionen der beiden Objekte zu sehen
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #um 90° kreisen: der Titel bewegt sich nicht, die Beschriftung bewegt sich mit dem Würfel über das Bild
        win.play(Wait(0.4))   #0,4 s halten
        cam.remove_fixed_in_frame_mobjects(title)   #das Anheften an den Bildschirm rückgängig machen
        cam.remove_fixed_orientation_mobjects(tag)   #die Orientierungssperre rückgängig machen
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #erneut kreisen: beide Objekte werden zu gewöhnlichen 3D-Objekten
        win.play(Wait(0.4))   #0,4 s halten und abschließen
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert eine grüne Beschriftung im 3D-Raum über dem Würfel und heftet einen gelben Titel an den oberen Rand des Bildschirms, dann kreist `move_camera` um 90°: der Titel bewegt sich nicht, und die Beschriftung bewegt sich mit dem Würfel über das Bild, während sie ihre Orientierung behält, ohne umzukippen.

Dann löst `remove_fixed_*` beide Sperren und es kreist erneut — diesmal werden beide Texte zu gewöhnlichen 3D-Objekten und neigen sich mit der Ansicht. Der Unterschied zwischen gesperrt und nicht gesperrt ist offensichtlich.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> Hinweis:
>
> - **die `add_fixed_*` der Kamera registrieren nur den Zeichenmodus; sie fügen das Objekt nicht selbst zur Szene hinzu** — `self.add` vergessen und es erscheint überhaupt nicht (deshalb setzt das Beispiel den Titel absichtlich auch in `self.add`); `ThreeDScene` hat auch gleichnamige Szenenmethoden, und diese Version fügt unterwegs selbst hinzu, also eines der beiden wählen.
> - die Position eines orientierungsgesperrten Objekts liegt weiterhin im 3D-Raum, und die Perspektivverschiebung lässt es etwas gekippt aussehen; das ist normal.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | der/die zu projizierenden 3D-Punkt(e) (eine einzelne Koordinate oder ein Array von Koordinaten) |

**Rückgabe**: Bildschirmkoordinaten, projiziert gemäß der **aktuellen Ansicht** (ein `[x, y, z]`-Array; `project_points` gibt eine Zeile pro Punkt zurück). Wird oft verwendet, um eine 3D-Position für Anmerkungen in Bildschirmkoordinaten umzuwandeln.

#### Beispiel: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #Beschriftung oben
        cam.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, cap)   #die Achsen und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        p1 = cam.project_point(ORIGIN)   #die projizierte Koordinate des Ursprungs
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #die projizierten Koordinaten der drei Punkte
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #das Projektionsergebnis auf den Bildschirm bringen
        cam.add_fixed_in_frame_mobjects(info)   #die Messwerte an den Bildschirm anheften
        self.add(info)   #die Messwerte zur Szene hinzufügen
        win.play(Wait(1.2))   #1,2 s halten, um die Projektionswerte zu sehen
        win.close()   #das RTM-Fenster schließen


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst an das Fenster verbinden
        cam = self.camera   #die eingebaute ThreeDCamera von ThreeDScene
        axes = ThreeDAxes()   #die standardmäßigen 3D-Achsen
        near = Cube(side_length=1.2).set_color(BLUE)   #der nahe Würfel
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #der ferne Würfel
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #Beschriftung oben
        cam.add_fixed_in_frame_mobjects(cap)   #den Titel an den Bildschirm anheften
        cap.to_edge(UP)   #den Titel an den oberen Rand des Bildes verschieben
        self.add(axes, near, far, cap)   #die Achsen, die beiden Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #die Ansicht explizit setzen
        cam.set_focal_distance(6.0)   #die Brennweite näher heranziehen: stärkere Perspektive, damit der Unterschied zwischen den beiden Projektionen sichtbar wird
        win.play(FadeIn(near, far), run_time=0.5)   #die beiden Würfel blenden ein
        win.play(Wait(0.8))   #0,8 s halten, um die gewöhnliche Projektion zu sehen
        cam.exponential_projection = True   #zur exponentiellen Projektion wechseln: entfernte Objekte werden nicht mehr übermäßig vergrößert
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #den Beschriftungstext entsprechend austauschen
        win.play(Wait(1.0))   #1,0 s zum Vergleichen halten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Segment 1 projiziert den Ursprung und die beiden Einheitsvektoren `RIGHT` und `UP` in Bildschirmkoordinaten und gibt sie aus — beachte, dass die Projektion für die **aktuelle Ansicht** berechnet wird, sodass es nur sinnvoll ist, danach zu fragen, nachdem die angewinkelte Ansicht eingerichtet wurde.

Segment 2 zieht die Brennweite auf 6.0, um die Perspektive zu verstärken; die erste Hälfte ist gewöhnliche Projektion (lineare Perspektive, bei der der ferne grüne Würfel übertrieben vergrößert wird), und in der Mitte wird `exponential_projection` auf `True` umgeschaltet und das entfernte Objekt schrumpft sofort auf eine normale Größe zurück — das ist der Unterschied zwischen den beiden Projektionsformeln.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> Hinweis:
>
> - `project_*` gibt Koordinaten unter der aktuellen Projektionsmatrix zurück, und die Werte ändern sich, sobald sich die Ansicht dreht — die Messwerte und das Bild stimmen immer überein.
> - `exponential_projection` wirkt, sobald es zur Laufzeit zugewiesen wird, und je kleiner die Brennweite (je stärker die Perspektive), desto offensichtlicher ist der Unterschied zwischen den beiden Projektionen; die standardmäßige lineare Projektion ist ausreichend, und exponentielle Projektion ist nur für extrem breite, tiefe Szenen eine Überlegung wert.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | die zu erfassenden Objekte |
| `**kwargs` | `Any` | — | weitergeleitet an `get_mobjects_to_display` |

**Rückgabe**: keine. Upstream-Semantik: zuerst die Rotationsmatrix für die aktuelle Ansicht aktualisieren, dann die Objekte in das Pixel-Array der Kamera „schießen“.

**Kein Video**: Dies ist der Einstiegspunkt der Cairo-Pixel-Capture-Pipeline; RTM verwendet Vulkan-Vektorrendering und hat kein Pixel-Array, in das geschossen werden könnte, genauso wie die `capture_*`-Familie auf der [Camera](01-Camera-die-Cairo-Basiskamera.md)-Seite.

Unter den anderen niederfrequenten Methoden sind `get_rotation_matrix` (die aktuelle 3×3-Rotationsmatrix) und das obige `project_*` reine Berechnungen und immer verfügbar; siehe die entsprechenden Abschnitte für `add_fixed_*`.

---

Siehe auch: [ThreeDScene](../Spezielle-Szenen/02-ThreeDScene-3D-Szene.md), [Camera](01-Camera-die-Cairo-Basiskamera.md), [MovingCamera](02-MovingCamera-die-bewegliche-Kamera.md), [Szene-Grundlagen](../Szenen/01-Grundlagen-der-Szene.md)
