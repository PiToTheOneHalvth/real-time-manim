# Grundlegende 3D-Objekte (2): Liniensegmente, Pfeile und Rotationskörper

Aufbauend auf der vorherigen Seite behandelt diese Seite das dicke 3D-Liniensegment `Line3D`, den 3D-Pfeil `Arrow3D` sowie die beiden Rotationskörper `Cone` / `Cylinder`, die aus einer überstrichenen Fläche erzeugt werden.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

Ein Zylinder mit Dicke, der als „Linie“ im 3D-Raum dient; `Arrow3D` ist seine Unterklasse. Die Klassenmethoden `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` erzeugen ein paralleles bzw. senkrechtes Segment.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start` | `Point3DLike` oder `Mobject` | `LEFT` | Startpunkt; **akzeptiert** `[x, y, z]` oder ein anderes Mobject (dessen Zentrum automatisch übernommen wird) |
| `end` | `Point3DLike` oder `Mobject` | `RIGHT` | Endpunkt |
| `thickness` | `float` | `0.02` | Zylinderradius (Linienstärke); **akzeptiert** jede positive Zahl, im Beispiel wird `0.06` verwendet, damit es leichter zu sehen ist |
| `color` | `ParsableManimColor \| None` | `None` | Farbe; `None` behält das Standardweiß bei |
| `resolution` | `int \| tuple[int,int]` | `24` | int = Anzahl der Abtastpunkte; die Übergabe von `(u, v)` steuert zusätzlich die Anzahl der Schachbrettmuster-Felder |
| `**kwargs` | `Any` | — | wird an `Cylinder` weitergegeben (`stroke_width`, `fill_opacity`, …) |

#### Beispiel: Varianten von `Line3D`

Ein dickerer gelber Hauptabschnitt, der mit `Create` Stück für Stück gezeichnet wird, zusammen mit zwei Referenzsegmenten, die mit den Klassenmethoden `parallel_to` / `perpendicular_to` erzeugt werden; eine 90°-Kameradrehung zeigt die räumliche Beziehung.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden (das Create dieses Beispiels läuft über win.play und benötigt keine Anbindung)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # dickerer gelber Hauptabschnitt
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # ein Segment durch den gegebenen Punkt, parallel zum Hauptsegment
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # ein Segment durch den gegebenen Punkt, senkrecht zum Hauptsegment
        self.add(para, perp)   # zuerst die beiden Referenzsegmente zur Szene hinzufügen
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Create(line), run_time=1.5)   # das Hauptsegment Stück für Stück zeichnen
        win.play(Wait(1.0))   # 0,7.0 s pausieren, um die Parallel-/Senkrecht-Beziehung zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # eine 90°-Kameradrehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert zunächst die beiden Referenzsegmente.

- Eines wird mit `Line3D.parallel_to(Hauptsegment, point=..., length=4)` erzeugt, verläuft durch den gegebenen Punkt und ist parallel zum Hauptsegment.
- Das andere wird mit `perpendicular_to` erzeugt und steht senkrecht auf dem Hauptsegment.

Anschließend zeichnet `Create` das gelbe Hauptsegment Stück für Stück vom Start- zum Endpunkt; nach einer Pause von 1,0 s wird die Kamera um 90° gedreht, wodurch aus der Seitenansicht bestätigt wird, dass die Parallel-/Senkrecht-Beziehung der drei Segmente im 3D-Raum gilt.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> Hinweis:
>
> - `Create` funktioniert in RTM (`Line3D` unterstützt das stückweise Zeichnen).
> - **Getestet am 2026-10-17**: In diesem Beispiel ist das Einzige, was wirklich die Anbindung `self.play = win.play` benötigt, `move_camera` (es ruft intern `self.play` auf, daher bewegt sich die Kameradrehung ohne die Anbindung nicht); `Create` wird direkt als `win.play(Create(...))` abgespielt und umgeht `Scene.play`, sodass es auch ohne die Anbindung zeichnet.
> - Die Standardeinstellung `thickness=0.02` ist sehr dünn; im Clip wird sie auf 0.06 vergrößert, damit sie sichtbar ist.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

Ein 3D-Pfeil aus zylindrischem Schaft + konischer Spitze (eine Unterklasse von `Line3D`), verwendet für Achsenvektoren, Kraft-/Geschwindigkeitsrichtungen; `get_end()` liefert die Koordinaten der Spitze.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | Startpunkt |
| `end` | `Point3DLike` | `RIGHT` | Endpunkt (Position der Pfeilspitze) |
| `thickness` | `float` | `0.02` | Schaftradius |
| `height` | `float` | `0.3` | Kegelhöhe; **akzeptiert** jede positive Zahl |
| `base_radius` | `float` | `0.08` | Basisradius des Kegels |
| `color` | `ParsableManimColor` | `WHITE` | Farbe des gesamten Pfeils |
| `resolution` | `int \| tuple[int,int]` | `24` | Abtastanzahl des Schafts |
| `**kwargs` | `Any` | — | wird an `Line3D`/`Cone` weitergegeben |

#### Beispiel: Varianten von `Arrow3D`

Der standardmäßige weiße Pfeil im Kontrast zu einem roten Pfeil mit „großem Kegel“ (`height=0.6`, `base_radius=0.18`), mit einem mitwandernden Label, das aus den von `get_end()` ausgelesenen Spitzenkoordinaten erstellt wird.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # standardmäßiger weißer 3D-Pfeil
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # roter Pfeil: größerer Kegel
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # die Koordinaten der Pfeilspitze in ein Label formatieren
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # neben der Pfeilspitze platzieren
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        self.add(a, b)   #add the two arrows to the scene
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        print("arrow tip:", a.get_end())   # zusätzlich eine Kopie in der Konsole ausgeben
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um die beiden Pfeile zu sehen
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # eine 90°-Kameradrehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert zwei 3D-Pfeile.

- Der weiße verwendet alle Standardwerte.
- Der rote verdickt den Schaft (`thickness=0.08`) und vergrößert den Kegel (`height=0.6`, `base_radius=0.18`), was auf einen Blick zeigt, dass der Kegel separat einstellbar ist.

Dann liest `a.get_end()` die Spitzenkoordinaten des weißen Pfeils aus und formatiert sie zu einem Textlabel, das neben der Spitze fixiert wird (`add_fixed_orientation_mobjects` fixiert nur die Ausrichtung, sodass der Text stets zur Kamera zeigt). Während der 90°-Drehung folgt das Label der Spitze durch den Frame.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> Hinweis: `end` ist die Position der **Pfeilspitze**, nicht das Ende des Schafts – der Kegel ragt daher ein wenig über `end` hinaus (um die Kegelhöhe `height`). Um „von A nach B“ zu zeigen, geben Sie die Koordinaten von B direkt als `end` an.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

Ein Kegel, definiert durch Basisradius und Höhe (eine Unterklasse von `Surface`), mit der Spitze entlang `direction`; `set_direction()` ändert die Ausrichtung, und `get_start()/get_end()` liefern Basiszentrum / Spitze.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | Basisradius; **akzeptiert** jede positive Zahl |
| `height` | `float` | `1` | Höhe von der Basis zur Spitze |
| `direction` | `Vector3DLike` | `Z_AXIS` | Spitzenrichtung (der Kegel wird darauf gedreht) |
| `show_base` | `bool` | `False` | ob die Basisfläche gezeichnet wird; **akzeptiert** `True` / `False` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | Azimutbereich; Sie können einen fächerförmigen Kegelausschnitt erzeugen (z. B. `(0, PI)` für eine halbe Umdrehung) |
| `u_min` | `float` | `0` | Radius an der Spitze (>0 ergibt einen „abgestumpften“ Kegelstumpf) |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | Farben des Schachbrettmusters; `False` bedeutet eine einfarbige Füllung |
| `**kwargs` | `Any` | — | wird an `Surface` weitergegeben (`fill_color`, `resolution`, …) |

#### Beispiel: Varianten von `Cone`

Links ein Standardkegel mit Basisfläche (`show_base=True`); rechts ein fächerförmiger Kegel, der durch `u_min=0.5` (oben abgestumpft) + `v_range=(0, PI)` (nur eine halbe Umdrehung) beschnitten ist.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        a = Cone(base_radius=1, height=2, show_base=True)   # ein Standardkegel mit Basisfläche
        a.shift(LEFT * 2.5)   # links platzieren
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # oben abgestumpft + nur eine halbe Umdrehung
        b.set_color(GREEN)   # Umfärben: Der Parameter "color=" einer Surface-Unterklasse hat keine Wirkung; set_color nach der Konstruktion aufrufen
        b.shift(RIGHT * 2.5)   # rechts platzieren
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cones to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um den Formunterschied zu sehen
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # eine 90°-Kameradrehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Links wird ein Standardkegel mit `show_base=True` platziert, dessen Basis durch eine Scheibe geschlossen ist; der rechte ändert drei Dinge gleichzeitig:

- `u_min=0.5` flacht die Spitze zu einem Kegelstumpf ab.
- `v_range=(0, PI)` erzeugt nur eine halbe Umdrehung im Azimut und wird zu „einem halben, aufgeschnittenen Kegel“.
- und er wird mit `.set_color(GREEN)` grün umgefärbt (der Parameter `color=` hat keine Wirkung; siehe Hinweis unten).

Eine 90°-Drehung zur Seite zeigt den aufgeschnittenen Querschnitt und die abgeflachte Oberseite.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> Hinweis:
>
> - `u_min > 0` stumpft die Spitze des Kegels zu einem Kegelstumpf ab, sodass oben ein kreisförmiges Loch mit Radius `u_min` verbleibt.
> - Nach dem Beschneiden von `v_range` ist der Kegel „offen“, und man kann direkt hineinsehen.
> - `direction` ist standardmäßig `Z_AXIS` (Spitze nach oben); die Übergabe von `RIGHT` legt ihn seitlich.
> - Zum Umfärben **nicht** `Cone(..., color=GREEN)` schreiben – eine `Surface`-Unterklasse verschluckt `color=` während der Konstruktion, bevor die Flächen erzeugt werden, sodass die Farbe keine Wirkung hat (Upstream-Verhalten, in beiden Engines identisch); die korrekte Form ist, nach der Konstruktion `.set_color(...)` aufzurufen (wie im Beispiel) oder `checkerboard_colors=False, fill_color=...` zu übergeben.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

Ein Zylinder mit `direction` als Mittelachse (eine Unterklasse von `Surface`), standardmäßig mit Deckel und Boden; er ist die Basisklasse von `Line3D`. Häufig verwendet werden `set_direction()` und `add_bases()`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | Radius |
| `height` | `float` | `2` | Höhe entlang der Mittelachse |
| `direction` | `Vector3DLike` | `Z_AXIS` | Richtung der Mittelachse; **akzeptiert** Richtungsvektoren wie `Z_AXIS`, `RIGHT` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | Azimutbereich; ein Halbzylinder ist möglich (z. B. `(0, PI)`) |
| `show_ends` | `bool` | `True` | ob Deckel und Boden gezeichnet werden; **akzeptiert** `True` / `False` |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | Abtastauflösung |
| `**kwargs` | `Any` | — | wird an `Surface` weitergegeben |

#### Beispiel: Varianten von `Cylinder`

Links der Standardzylinder (mit Deckel und Boden); rechts `show_ends=False` + `v_range=(0, PI)` halbe Umdrehung Wand + `direction=RIGHT` horizontal gelegt.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # Beispieltitel
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        a = Cylinder(radius=0.8, height=2.5)   # ein Standardzylinder mit Deckel und Boden
        a.shift(LEFT * 2.5)   # links platzieren
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # keine Deckel + eine halbe Umdrehung Wand
                     direction=RIGHT)   # die Mittelachse horizontal ausrichten
        b.set_color(RED)   # Umfärben: Der Parameter "color=" einer Surface-Unterklasse hat keine Wirkung; set_color nach der Konstruktion aufrufen
        b.shift(RIGHT * 2.5 + UP * 0.4)   # rechts platzieren, etwas höher
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cylinders to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um den Formunterschied zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # eine 90°-Kameradrehung animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Links steht ein Zylinder mit den Standardwerten (`show_ends=True`, oben und unten verschlossen, ein geschlossener Zylinderkörper); der rechte ändert drei Dinge:

- `show_ends=False` entfernt die Deckel.
- `v_range=(0, PI)` behält nur eine halbe Umdrehung Wand und wird zu einem rinnenförmigen Halbzylinder.
- `direction=RIGHT` legt die Mittelachse von vertikal nach horizontal.

Schließlich färbt `.set_color(RED)` ihn rot um. Eine 90°-Drehung zeigt die Innenseite der Wand von der offenen Seite.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> Hinweis:
>
> - `direction` ändert die **Richtung der Mittelachse**: Nach der Übergabe von `RIGHT` wird `height` entlang der x-Achse gemessen; behandeln Sie es daher nicht weiter als vertikale Höhe.
> - `Cylinder` ist die Basisklasse von `Line3D`, daher werden alle Parameter von `Line3D` (`thickness` ist eigentlich `radius`) von hier geerbt.
> - Das Umfärben funktioniert wie bei `Cone`: Der Parameter `color=` hat keine Wirkung (er wird von den Schachbrettmuster-Flächen überschrieben, Upstream-Verhalten); rufen Sie nach der Konstruktion `.set_color(...)` auf.

---

Siehe auch: [Grundlegende 3D-Objekte (1)](01-Grundlegende-3D-Objekte-1-die-Flächen-Basisklasse-und-Cube.md) · [Oberflächen](02-3D-Oberflächen-Surface-Sphere-Torus.md)
