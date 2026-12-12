# ThreeDScene (3D-Szene)

Eine Szene zur 3D-Ansichtssteuerung: Sie tauscht `Scene` gegen eine `ThreeDCamera` aus und erlaubt jederzeit das Ändern der Ansicht (`phi` / `theta` / `gamma`), des Zooms (`zoom`) und des Frame-Zentrums, dazu kommen Umgebungsrotation, das 3D-Illusions-Wackeln, die Fixed-Familie, die Objekte am Bildschirm festnagelt, sowie die erweiterte Unterklasse `SpecialThreeDScene`. Winkel sind immer in **Radiant** (`70 * DEGREES` entspricht 70°).

Unter RTM wird all das gerendert und funktioniert nachweislich; zu beachten ist, dass beide „Ansichts“-Konstruktorparameter lediglich gespeichert werden und für sich allein keine Wirkung entfalten (siehe Beispiel 1).

## Parameter

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | Kamera-Klasse. **Möglich ist**: `ThreeDCamera` (Standard); **nicht empfohlen**, sie auszutauschen — jedes `phi`/`theta`/`gamma`/`zoom` weiter unten arbeitet mit den Eigenschaften von `ThreeDCamera` |
| `ambient_camera_rotation` | `dict \| None` | `None` | **gespeichert, aber ungenutzt**: hat die Form `{"theta": 0.15}`; upstream wird es lediglich an `self.ambient_camera_rotation` gehängt, nichts in der gesamten Bibliothek liest es, und im Test bewegt sich der Frame nicht; zum Rotieren in `construct` `begin_ambient_camera_rotation()` aufrufen (Beispiel 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **gespeichert, erst später genutzt**: Es wird ebenfalls zunächst nur gespeichert und erst gelesen und angewendet, wenn `set_to_default_angled_camera_orientation()` aufgerufen wird (Beispiel 1); um einen Winkel direkt zu setzen, `set_camera_orientation` verwenden |
| `**kwargs` | `Any` | — | wird an `Scene.__init__` weitergereicht (`random_seed` und so weiter, siehe [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)) |

> **Rückgabe**: keine (erzeugt eine Instanz).

Die zugehörige Methode (die einzige Stelle, die `default_angled_camera_orientation_kwargs` liest):

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

Sie übergibt das gespeicherte Schrägansicht-Dict (`kwargs` kann es an Ort und Stelle überschreiben, z. B. `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) an `set_camera_orientation`; **Rückgabe**: keine.

#### Beispiel: Ändern der Konstruktorparameter

Ohne Übergabe ist die Startansicht tatsächlich **frontal** (`phi=0°`, `theta=0°`; der klassische Schrägwinkel erscheint nicht von selbst). Beide Ansichts-Konstruktorparameter werden gespeichert, aber nicht genutzt — `default_angled_camera_orientation_kwargs` wartet auf `set_to_default_angled_camera_orientation()`, bevor es wirkt, und `ambient_camera_rotation` wird upstream schlicht von niemandem gelesen.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den Text der oberen Bildunterschrift sofort aus, ohne Animationszeit zu verbrauchen
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # Szenenmethoden rufen intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   # ein blauer Würfel als Referenz
        cap = Text("", font_size=30, color=YELLOW)   # Text der oberen Bildunterschrift (Inhalt wird später ersetzt)
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln, damit er dem Betrachter zugewandt bleibt, egal wie die Ansicht sich dreht
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, cube, cap)   # die Achsen, den Würfel und den Titel zur Szene hinzufügen
        say(cap, "default phi=0° theta=0°")   # nichts übergeben: der Start ist die frontale Ansicht
        win.play(FadeIn(cube), run_time=0.5)   # den Würfel einblenden
        win.play(Wait(1.4))   # 1.4s pausieren, um die Standardansicht zu sehen
        self.set_to_default_angled_camera_orientation()   # die gespeicherte Standard-Schrägansicht {phi:70°, theta:-135°} anwenden
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # zur klassischen Schrägansicht von manim springen
        win.close()   # das RTM-Fenster schließen


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # der Konstruktorparameter wird nur in self.default_angled_camera_orientation_kwargs gespeichert; niemand nutzt ihn für sich allein
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # Szenenmethoden rufen intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   # ein blauer Würfel als Referenz
        cap = Text("", font_size=30, color=YELLOW)   # Text der oberen Bildunterschrift (Inhalt wird später ersetzt)
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, cube, cap)   # die Achsen, den Würfel und den Titel zur Szene hinzufügen
        say(cap, "ctor kwarg stored ... view unchanged")   # ein Konstruktorparameter wurde übergeben, aber niemand liest ihn
        win.play(FadeIn(cube), run_time=0.5)   # den Würfel einblenden
        win.play(Wait(1.4))   # weiterhin die frontale Ansicht: allein das Übergeben des Parameters hat keine Wirkung
        self.set_to_default_angled_camera_orientation()   # erst der Aufruf dieser Methode liest und wendet ihn an
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # diesmal springt sie auf das benutzerdefinierte phi=60° theta=-45°
        win.close()   # das RTM-Fenster schließen


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # dieser Konstruktorparameter wird ebenfalls nur in self.ambient_camera_rotation gespeichert; niemand in der Bibliothek liest ihn (upstream verhält sich so)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # Szenenmethoden rufen intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   # ein blauer Würfel als Referenz
        cap = Text("", font_size=30, color=YELLOW)   # Text der oberen Bildunterschrift (Inhalt wird später ersetzt)
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, cube, cap)   # die Achsen, den Würfel und den Titel zur Szene hinzufügen
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # zuerst eine Schrägansicht setzen, damit man erkennt, ob rotiert wird
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # den Würfel einblenden
        win.play(Wait(1.5))   # der Frame bewegt sich nicht: niemand liest diesen Parameter
        self.begin_ambient_camera_rotation(rate=0.15)   # Umgebungsrotation funktioniert nur über die Methode
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # jetzt beginnt sie zu drehen
        self.stop_ambient_camera_rotation()   # stoppen
        win.play(Wait(0.3))   # 0.3s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: drei Clips hintereinander, alle zu Konstruktorparametern.

- Der erste übergibt nichts, startet frontal und ruft dann `set_to_default_angled_camera_orientation()` auf, um zur gespeicherten klassischen Schrägansicht (70° / -135°) zu springen.
- Der zweite übergibt beim Konstruieren ein benutzerdefiniertes `{phi: 60°, theta: -45°}`, und der Frame **bewegt sich trotzdem nicht** (der Parameter allein bleibt ungenutzt), bis dieselbe Methode aufgerufen wird, die dann auf den benutzerdefinierten Winkel springt.
- Der dritte übergibt `ambient_camera_rotation={"theta": 0.15}` und der Frame bewegt sich nicht, dann wechselt er zum Aufruf von `begin_ambient_camera_rotation()` und die Drehung beginnt — eine Kontrolle, die belegt, dass beide Parameter „gespeichert, aber ungenutzt“ sind.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> Hinweis: Dass die Konstruktorparameter nicht wirken, ist bestehendes Verhalten von upstream `manim` 0.21; Kommandozeilen-Rendering und RTM verhalten sich exakt gleich, es ist also kein RTM-Problem.
>
> Im Alltag ist der direkteste Weg zu einer Schrägansicht `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` in `construct`; der Sinn von `default_angled_camera_orientation_kwargs` ist es, „einen Schritt vorab einzustellen und jederzeit dorthin zurückzuspringen“.
>
> Der Parameter `ambient_camera_rotation` kann getrost ignoriert werden; der richtige Weg für Umgebungsrotation ist `begin_ambient_camera_rotation()` aus Beispiel 3.

### set_camera_orientation / move_camera

`set_camera_orientation` setzt die Ansicht **sofort** (keine Animation, ein Sprung in einem Frame); `move_camera` bewegt **mit Animation** (es ruft intern `self.play(...)` auf, daher muss unter RTM zuerst `self.play = win.play` gesetzt werden). Die Parameter bedeuten in beiden dasselbe, und jeder als `None` übergebene Parameter bleibt unverändert.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (unverändert) | Polarwinkel (Radiant): `0` = frontal von vorn, `70 * DEGREES` ≈ die klassische Schrägansicht; **akzeptiert** jeden Radiant-Wert |
| `theta` | `float \| None` | `None` (unverändert) | Azimut (Radiant): wie weit um die vertikale Achse gedreht wird, der klassische Wert ist `-135 * DEGREES` |
| `gamma` | `float \| None` | `None` (unverändert) | Rollwinkel (Radiant): der Frame „neigt den Kopf“ um die Blickachse; **nicht empfohlen**, ihn groß zu machen, sonst steht der Text auf dem Kopf |
| `zoom` | `float \| None` | `None` (unverändert, d. h. `1.0`) | Zoomfaktor: `>1` zoomt hinein, `<1` zoomt heraus; **akzeptiert** üblicherweise `0.5` ~ `3`, bei zu großem Wert bleibt nur Schwarz übrig |
| `focal_distance` | `float \| None` | `None` (unverändert) | Brennweite (Perspektivstärke), normalerweise leer lassen, nur zusammen mit `zoom` abstimmen |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (Frame-Zentrum) | verschiebt das Frame-Zentrum auf ein Objekt oder eine Koordinate; **akzeptiert** ein Mobject oder `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | nur bei `move_camera`: weitere Animationen, die **gleichzeitig** mit der Kamerabewegung abgespielt werden |
| `**kwargs` | `Any` | — | nur bei `move_camera`: wird an `self.play` weitergereicht (z. B. `run_time=1.2`); `set_camera_orientation` hat keine Animation, daher bewirkt die Übergabe nichts |

> **Rückgabe**: keine.

#### Beispiel: Ändern von `set_camera_orientation` / `move_camera`

`set_camera_orientation` gelangt in einem Schritt ans Ziel, `move_camera` gleitet hinüber; ein Beispiel geht fünf Einstiegspunkte durch — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — und setzt am Ende alles zurück.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den Text der oberen Bildunterschrift sofort aus, ohne Animationszeit zu verbrauchen
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   # ein blauer Würfel als Referenz
        cap = Text("", font_size=30, color=YELLOW)   # Text der oberen Bildunterschrift (Inhalt wird später ersetzt)
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, cube, cap)   # die drei Objekte zur Szene hinzufügen

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # sofort in eine neue Ansicht springen, ohne Animation
        win.play(Wait(0.8))   # 0.8s pausieren, um das Ergebnis zu sehen

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # den Orbit animiert auf das neue phi/theta bewegen
        win.play(Wait(0.3))   # 0.3s pausieren

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # den Frame um 25° um die Blickachse rollen
        win.play(Wait(0.3))   # 0.3s pausieren

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # auf das 1.8-fache hineinzoomen
        win.play(Wait(0.3))   # 0.3s pausieren

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # das Frame-Zentrum auf den Würfel verschieben
        win.play(Wait(0.6))   # 0.6s pausieren

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # phi/theta/gamma/zoom in einem Schritt zurücksetzen
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # 0.5s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst springt er mit `set_camera_orientation` in einem Frame in eine Draufsicht mit `phi=30°`, gleitet dann mit `move_camera` hinüber zu `70°/-45°` und demonstriert anschließend mit demselben `move_camera` nacheinander drei „lokale“ Parameter: `gamma` rollt den Frame um 25°, `zoom=1.8` zoomt hinein, und `frame_center=cube` verschiebt das Frame-Zentrum auf den Würfel (die ersten beiden bewegen das Zentrum nicht, dieser ändert den Zoom nicht).

Zum Schluss setzt ein `set_camera_orientation` `phi`/`theta`/`gamma`/`zoom`/`frame_center` auf einmal zurück, und die Kamera kehrt zur klassischen Schräg-Gesamtansicht zurück.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> Hinweis: `set_camera_orientation` hat keine Animation (ein Sprung in einem Frame); für einen weichen Übergang `move_camera` verwenden. `move_camera` ruft intern `self.play` auf, daher muss unter RTM zuerst `self.play = win.play` geschrieben werden, sonst bewegt sich die Kamera nicht. Winkel sind alle in Radiant, `25 * DEGREES` sind also 25°.
>
> Beim Zurücksetzen nicht `frame_center=ORIGIN` vergessen — allein mit `phi/theta` bleibt das zuvor verschobene Frame-Zentrum dort, wo es war.
>
> Außerdem: Der **Konstruktorparameter** `zoom` funktionierte schon immer, aber zur Laufzeit wirken `move_camera(zoom=…)` / `set_zoom` in RTM erst seit dem 2026-10-17 (davor las `camera_state` `camera.zoom`, ein nur einmal schreibbares totes Attribut von `ThreeDCamera`, während die Animation `zoom_tracker` / `get_zoom` steuerte), daher hatte das Hineinzoomen mit `zoom=1.8` in diesem Clip damals keine Wirkung; dieser Eintrag steht nach der Korrektur.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

Die Umgebungsrotation dreht gleichmäßig um eine Achse (ein negativer Wert kehrt die Richtung um), und die Drehung schreitet nur „während der Wiedergabe“ voran, daher ergibt die Kombination mit `Wait` den vertrauten umkreisenden Übergang; die 3D-Illusionsrotation wackelt leicht um die aktuelle Ansicht, um einen Tiefeneindruck zu erzeugen.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (Illusionsrotation `1`) | Radiant pro Sekunde / Wackelgeschwindigkeit; **akzeptiert** jede reelle Zahl, das Beispiel verwendet `0.15`, `0.2`; ein negativer Wert kehrt die Richtung um |
| `about` | `str` | `"theta"` | um welche Achse gedreht wird: eines von `"theta"` (Umlauf um die vertikale Achse), `"phi"` (Neigung), `"gamma"` (Rollen) |
| `origin_phi` | `float \| None` | `None` (übernimmt den aktuellen Wert) | der Polarwinkel, um den die Illusion wackelt, normalerweise leer lassen |
| `origin_theta` | `float \| None` | `None` (übernimmt den aktuellen Wert) | der Azimut, um den die Illusion wackelt, normalerweise leer lassen |

> **Rückgabe**: keine (das `about` von `stop_*` und `begin_*` muss paarweise übereinstimmen).

#### Beispiel: Ändern der Umgebungsrotation / 3D-Illusion

Die Umgebungsrotation dreht gleichmäßig um eine Achse, und während sie dreht, muss der Frame „in der Wiedergabe“ sein (unter RTM bedeutet das: während `win.play(Wait(...))`); die 3D-Illusion wackelt leicht um die aktuelle Ansicht.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den Text der oberen Bildunterschrift sofort aus, ohne Animationszeit zu verbrauchen
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # Szenenmethoden rufen intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.5).set_color(BLUE)   # ein blauer Würfel als Referenz
        cap = Text("", font_size=30, color=YELLOW)   # Text der oberen Bildunterschrift (Inhalt wird später ersetzt)
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, cube, cap)   # die drei Objekte zur Szene hinzufügen
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # zuerst eine Schrägansicht setzen

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # gleichmäßig um die vertikale Achse umlaufen, 0.15 Radiant pro Sekunde
        win.play(Wait(1.6))   # weiter warten, während sie dreht, damit der Frame sich weiterdreht
        self.stop_ambient_camera_rotation()   # stoppen (about muss dem bei begin übergebenen entsprechen)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # auf Drehung um die Polarwinkel-Richtung umschalten
        win.play(Wait(1.6))   # weiter warten, während sie dreht
        self.stop_ambient_camera_rotation(about="phi")   # stoppen

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # leicht um die aktuelle Ansicht wackeln für einen Tiefeneindruck
        win.play(Wait(1.6))   # weiter warten, während es wackelt
        self.stop_3dillusion_camera_rotation()   # stoppen
        win.play(Wait(0.3))   # 0.3s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst setzt er die Kamera auf eine Schrägansicht und startet dann drei Rotationsabschnitte: Der erste umläuft 1.6 Sekunden lang gleichmäßig um die vertikale Achse (`about="theta"`) und stoppt; der zweite schaltet auf `about="phi"` um und dreht weitere 1.6 Sekunden in Neigungsrichtung, wobei `stop` dasselbe `about` übergeben bekommt; der dritte startet die 3D-Illusionsrotation (`rate=1`), der Frame wackelt leicht um die aktuelle Ansicht, um einen Tiefeneindruck zu erzeugen, und schließlich stoppt sie und der Clip endet.

Durchgehend bleibt der obere Titel dem Betrachter zugewandt, weil er am Bildschirm festgenagelt ist.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> Hinweis: Das `about` von `stop_*` muss dem bei `begin_*` übergebenen entsprechen (`theta` und `phi` stoppen jeweils ihre eigene Drehung; bei falscher Angabe stoppt sie nicht).
>
> Die Rotation schreitet nur „während der Wiedergabe“ voran, was unter RTM bedeutet, dass sie während Wartezeiten wie `win.play(Wait(1.6))` dreht — nicht auf eine Form wechseln, die nicht in die Wiedergabeschleife eintritt. Der Konstruktorparameter `ambient_camera_rotation` hat diesen Effekt nicht (siehe Beispiel 1); zum Rotieren muss die Methode aufgerufen werden.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` „nagelt“ ein Objekt am Bildschirm fest (Position und Orientierung sind beide fixiert, es bewegt sich also nicht, egal wie die Kamera dreht — gut für Titel und Formeln in einer 3D-Szene); `add_fixed_orientation_mobjects` fixiert nur die **Orientierung** (der Text ist immer der Kamera zugewandt, seine Position liegt aber weiterhin im 3D-Raum und verschiebt sich mit der Kamera-Perspektive); `remove_*` löst die entsprechende Fixierung.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | die festzunagelnden (oder freizugebenden) Objekte; mehrere können auf einmal übergeben werden |
| `**kwargs` | `Any` | — | nur bei `add_fixed_orientation_mobjects`: `use_static_center_func: bool`, `center_func: Callable`, die den Mittelpunkt-Algorithmus der Orientierungsfixierung steuern, normalerweise leer lassen |

> **Rückgabe**: keine.

#### Beispiel: Ändern von `add_fixed_in_frame_mobjects`

Zwei Objekte in derselben Szene: Der Titel verwendet `fixed_in_frame` (Position und Orientierung beide fixiert), die Beschriftung verwendet `fixed_orientation` (nur die Orientierung); nach einem Umlauf werden sie freigegeben und beide werden sofort wieder gewöhnliche 3D-Objekte.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        axes = ThreeDAxes()   # Standard-3D-Achsen
        cube = Cube(side_length=1.2).set_color(BLUE)   # ein blauer Würfel als Referenz
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # Titel, der das Anheften an den Bildschirm demonstriert
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # Beschriftung, die die Orientierungsfixierung demonstriert
        tag.next_to(cube, UP)   # die Beschriftung im 3D-Raum über den Würfel setzen
        self.add_fixed_in_frame_mobjects(title)   # Titel: Position und Orientierung beide am Bildschirm fixiert
        title.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add_fixed_orientation_mobjects(tag)   # Beschriftung: nur die Orientierung fixiert, Position weiterhin im 3D-Raum
        self.add(axes, cube, tag)   # die Achsen, den Würfel und die Beschriftung zur Szene hinzufügen (der Titel ist bereits angeheftet)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # eine Schrägansicht setzen
        win.play(Wait(0.8))   # 0.8s pausieren, um die Position der beiden Objekte zu sehen

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # um 90° umkreisen: der Titel bewegt sich nicht, die Beschriftung wandert mit dem Würfel im Frame
        win.play(Wait(0.4))   # 0.4s pausieren

        self.remove_fixed_in_frame_mobjects(title)   # die Bildschirmfixierung lösen
        self.remove_fixed_orientation_mobjects(tag)   # die Orientierungsfixierung lösen
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # noch einmal umkreisen: beide Objekte werden gewöhnliche 3D-Objekte und kippen mit der Ansicht
        win.play(Wait(0.4))   # 0.4s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst setzt er eine Schrägansicht, um den Ausgangszustand der beiden Objekte zu sehen — der gelbe Titel klebt am oberen Bildschirmrand, die grüne Beschriftung hängt im 3D-Raum über dem Würfel.

Das erste `move_camera` umkreist um 90°: Der Titel bewegt sich nicht (er ist fixiert), während die Beschriftung ihre Position im Frame mit dem Würfel verschiebt (weil ihre Position weiterhin im 3D-Raum liegt). Dann werden beide Fixierungen gelöst, und beim zweiten Umlauf werden beide zu gewöhnlichen 3D-Objekten und kippen mit der Ansicht, drehen sich also mit zur Rückseite.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> Hinweis: `add_fixed_in_frame_mobjects` fügt das Objekt **direkt zur Szene** hinzu, ein erneutes `self.add(...)` ist also nicht nötig (deshalb erscheint der Titel im Beispiel nicht unter den Argumenten von `self.add`); `remove_*` löst nur die Fixierung, und das Objekt bleibt in der Szene.
>
> Für Text, der „immer zur Kamera schauen, aber trotzdem von der Perspektive mitgezogen werden soll“ (etwa eine an einem Objekt klebende Beschriftung) `fixed_orientation` verwenden; für etwas völlig Unbewegliches (Titel, Bildunterschriften) `fixed_in_frame`.

### class SpecialThreeDScene

Eine erweiterte `ThreeDScene`: Shading und exponentielle Projektion sind standardmäßig aktiv, und sie bringt eigene Standardparameter für einen Satz 3D-Achsen und eine Kugel mit.

Zugehörige Methoden: `get_axes()` baut 3D-Achsen, `get_sphere(**kwargs)` baut eine Kugel, `get_default_camera_position()` liefert das Dict der Standardansicht, und `set_camera_to_default_position()` setzt die Kamera zurück auf die Standard-Schrägansicht.

> Upstream `manim` 0.21 hat in dieser Unterklasse **drei Bugs** (sie liest `self.renderer` während der Konstruktion, die Standard-`three_d_axes_config` enthält das entfernte `tick_frequency`, und `get_axes` verwendet das entfernte `axis.tick_marks`); eine unveränderte Vererbung stürzt auch beim Kommandozeilen-Rendering ab.
>
> Das Beispiel zeigt drei Workarounds; kopiert man sie, funktioniert das Rendering.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | schneidet die Achsen am Radius der Kugel ab (statt sie endlos weiterlaufen zu lassen); **akzeptiert** `False`, damit die Achsen durch die Kugel hindurchlaufen |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | Shading + exponentielle Projektion; normalerweise unverändert lassen |
| `three_d_axes_config` | `dict` | siehe Quellcode | die Parameter von `get_axes()`; der Upstream-Standard enthält das nicht mehr vorhandene `tick_frequency`, daher setzt das Beispiel sein eigenes `AXIS_CFG` ein |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | die Standardparameter von `get_sphere()`, die `get_sphere(**kwargs)` an Ort und Stelle überschreiben kann |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | die eigene Standard-Schrägansicht der Unterklasse (beachte: `-110°`, nicht die von `ThreeDScene` gespeicherten `-135°`) |
| `low_quality_config` | `dict` | siehe Quellcode | **nicht weiter beachten**: Das ist die Überschreibungs-Konfiguration, die ManimCE für die `-ql`-Stufe verwendet; RTM hat keine Stufen, das Feld wird nie gelesen |
| `**kwargs` | `Any` | — | wird an `ThreeDScene.__init__` weitergereicht |

> **Rückgabe**: keine (erzeugt eine Instanz).

#### Beispiel: Ändern von `SpecialThreeDScene`

`SpecialThreeDScene` bringt abgeschnittene Achsen, eine durchscheinende Kugel und eine eigene Standardansicht mit; die drei Workarounds entsprechen den drei Upstream-Bugs und stehen in den Kommentaren.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# Bug 2 von upstream manim 0.21: das tick_frequency in der Standard-three_d_axes_config
# existiert in der NumberLine von 0.21 nicht mehr, daher löst das Übergeben einen TypeError aus; diesen Eintrag entfernen
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # Bug 1 von upstream manim 0.21: SpecialThreeDScene liest self.renderer
        # vor super().__init__(), daher einen Stellvertreter einsetzen, der nur camera_config trägt
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # die Standard-Achsenkonfiguration, die tick_frequency enthält, austauschen

    def get_axes(self):
        # Bug 3 von upstream manim 0.21: NumberLine hat kein Attribut tick_marks mehr,
        # daher stattdessen get_tick_marks() verwenden; der Rest ist wortwörtlich aus dem manim-Quellcode
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        axes = self.get_axes()   # aus three_d_axes_config aufgebaut; die Achsen sind am Radius der Kugel abgeschnitten
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config: Standardwerte radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # oberer Titel
        self.add_fixed_in_frame_mobjects(cap)   # den Titel am Bildschirm festnageln
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(axes, sphere, cap)   # die Achsen, die Kugel und den Titel zur Szene hinzufügen
        self.set_camera_to_default_position()   # zurück zu default_angled_camera_position (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # die Standardansicht auf der Konsole ausgeben
        win.play(Wait(0.8))   # 0.8s pausieren, um die Standard-Schrägansicht zu sehen
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # umkreisen, um den Tiefeneindruck zu zeigen
        win.play(Wait(0.4))   # 0.4s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst überbrückt er die Upstream-Bugs mit drei Workarounds (ein `renderer`-Stellvertreter, das Weglassen von `tick_frequency`, das Überschreiben von `get_axes`), dann baut er aus der Konfiguration die „am Kugelradius abgeschnittenen“ Achsen und die durchscheinende Kugel und nagelt den Titel fest.

`set_camera_to_default_position()` kehrt zur eigenen Standard-Schrägansicht dieser Unterklasse zurück (die Konsole gibt außerdem den Inhalt von `get_default_camera_position()` aus), und nach einer Pause von 0.8 Sekunden umkreist `move_camera` einmal, um den Tiefeneindruck zu zeigen.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> Hinweis: Alle drei Workarounds sind nötig (der `self.renderer`-Stellvertreter, das Weglassen von `tick_frequency`, `get_tick_marks()`); fehlt einer davon, stürzt es ab, also einfach kopieren — es sind keine RTM-spezifischen Patches, auch das reine Kommandozeilen-Rendering braucht sie.
>
> Die Standardansicht von `SpecialThreeDScene` ist `phi=70° theta=-110°`, was nicht mit den `-135°` übereinstimmt, die im Konstruktor von `ThreeDScene` gespeichert werden — nicht vermischen.
>
> `low_quality_config` ist für die `-ql`-Niedrigqualitätsstufe von ManimCE gedacht; RTM hat keine Stufen, dieses Feld wird nie gelesen.

---

Siehe auch: [ThreeDCamera](../Kameras/03-ThreeDCamera-die-3D-Kamera.md), [MovingCameraScene](01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md), [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)
