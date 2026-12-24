# 3D-Oberflächen: Surface, Sphere, Torus

`Surface` ist der allgemeine Einstiegspunkt für parametrische Oberflächen; `Sphere` / `Torus` (sowie [Cone / Cylinder](01b-Grundlegende-3D-Objekte-2-Liniensegmente-Pfeile-und-Rotationskörper.md)) sind allesamt Unterklassen davon. Um jede `Surface`-Unterklasse auf dieser Seite umzufärben, muss **`.set_color(...)` nach der Konstruktion** aufgerufen werden — der Konstruktorparameter `color=` wird upstream verschluckt und hat keine Wirkung (siehe den Hinweis in jedem Abschnitt).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

Definiere eine Oberfläche mit `func(u, v) -> (x, y, z)`; sie wird in `resolution` Schachbrettmuster-Zellen zerschnitten. Mit Achsen schreibt man üblicherweise `lambda u, v: axes.c2p(...)`.

Zwei Methoden werden häufig zum Färben verwendet: `set_fill_by_checkerboard(*colors, opacity=None)` durchläuft die Farben nach `(u_index + v_index) % n`, und `set_fill_by_value` wendet einen Gradienten nach Koordinatenwert an.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | erforderlich | parametrische Gleichung, die eine 3D-Koordinate liefert |
| `u_range` | `tuple[float,float]` | `(0, 1)` | Intervall für u |
| `v_range` | `tuple[float,float]` | `(0, 1)` | Intervall für v |
| `resolution` | `int \| Sequence[int]` | `32` | int setzt u und v gemeinsam; `(u_res, v_res)` setzt sie getrennt; **nicht empfohlen**, groß zu wählen — die Flächenzahl wächst wie `u_res × v_res` und damit auch die Renderzeit |
| `surface_piece_config` | `dict` | `{}` | zusätzliche Konfiguration für jede Fläche |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | Füllfarbe der Flächen (wird von `checkerboard_colors` überschrieben; um sie zu nutzen, zuerst das Schachbrettmuster deaktivieren) |
| `fill_opacity` | `float` | `1.0` | Deckkraft |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | abwechselnde Schachbrettmuster-Farben; `False` deaktiviert das Schachbrettmuster |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | Konturfarbe jeder Fläche |
| `stroke_width` | `float` | `0.5` | Konturbreite |
| `should_make_jagged` | `bool` | `False` | schaltet die Bézier-Anker von glatt auf Polylinie um (zackiges Aussehen) |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | Skalierungsfaktor für die Sample-Anker (unverändert lassen) |
| `**kwargs` | `Any` | — | wird an `VGroup` weitergegeben; `color=` wird hier verschluckt (siehe Hinweis) |

#### Beispiel: `Surface`-Variationen

Eine parametrische Spiralrampen-Oberfläche, standardmäßig mit blauem Schachbrettmuster; mittendrin färbt `set_fill_by_checkerboard` sie an Ort und Stelle auf ein grün/gelbes Schema um, danach vollführt sie einen 90°-Umlauf.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene „self“ an das RTM-Fenster „win“
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # Titel des Beispiels
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # parametrische Gleichung einer Spiralrampe
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u macht eine volle Umdrehung, v spannt den Innen-/Außenradius auf
                       resolution=(16, 8))   # niedrige Auflösung: hält die Renderzeit niedrig, während die Flächen lesbar bleiben
        self.add(surf)   # die Oberfläche zur Szene hinzufügen
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um das blaue Standard-Schachbrettmuster zu sehen
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # Methode: das Schachbrettmuster an Ort und Stelle umfärben
        win.play(Wait(1.2))   # 0,6 s pausieren, um die neuen Farben zu sehen
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # einen 90°-Umlauf animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er definiert mit `lambda u, v` eine Spiralrampe — `u` macht eine volle Umdrehung und legt den Azimut fest, während die Höhe mit `u * 0.5` ansteigt, und `v` bestimmt die „Speichen“-Länge vom Innenradius 0.3 bis zum Außenradius 1.8. Mit `resolution=(16, 8)` wird sie in Zellen niedriger Auflösung zerschnitten, sodass die Zellen klar erkennbar bleiben und das Rendern schnell geht.

Er pausiert 1,5 s, um das blaue Standard-Schachbrettmuster zu zeigen, dann färbt `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` sie an Ort und Stelle auf ein abwechselnd grün/gelbes Schema um (hält 1,2 s), und schließlich vollführt sie einen 90°-Umlauf, um die 3D-Form der Rampe zu zeigen.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> Hinweis:
>
> - `resolution` ist der erste Hebel bei der Renderzeit: Flächenzahl = `u_res × v_res`, jede Zelle ein eigenständiges Polygon. Eine illustrative Oberfläche mit `(16, 8)` (128 Zellen) reicht, um die Struktur zu erfassen; der Standardwert `32` (1024 Zellen) ist merklich langsamer.
> - **Nicht** auf `Surface(..., color=...)` zum Umfärben verlassen: `Mobject.__init__` wendet `color=` zuerst an und die Schachbrettmuster-Flächen werden danach erzeugt, daher wird die Farbe überschrieben (Upstream-Verhalten, in beiden Engines identisch); umfärben mit `set_fill_by_checkerboard(...)` oder `.set_fill(...)`.

### set_fill_by_value-Parameter

Färbt die Oberfläche nach dem Koordinatenwert (ein Gradient); in den Beispielen nicht gezeigt (er benötigt `ThreeDAxes`, um zurück in Datenkoordinaten zu invertieren — fortgeschrittene Nutzung):

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | erforderlich | wird verwendet, um Punktkoordinaten zurück in Datenkoordinaten abzubilden |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | Farbschema; die Tupelform erlaubt eigene Stützwerte |
| `axis` | `int` | `2` | nach dem Wert welcher Achse die Oberfläche gefärbt wird: 0=x, 1=y, 2=z |
| `colors` | (`**kwargs`-Alias) | - | entspricht `colorscale`; es darf nur eines von beiden angegeben werden |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

Eine Standardkugel; ändere `u_range` (Azimut) / `v_range` (Polarwinkel), um eine Kugelkappe, eine Halbkugel usw. herauszuschneiden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | Mittelpunkt |
| `radius` | `float` | `1` | Radius |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | Abtastauflösung; wie bei `Surface`, **nicht empfohlen**, groß zu wählen |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | Azimutbereich |
| `v_range` | `tuple[float,float]` | `(0, PI)` | Bereich des Polarwinkels (0 = Richtung Nordpol); `v_range=(0, PI/2)` schneidet die obere Halbkugel heraus |
| `**kwargs` | `Any` | — | wird an `Surface` weitergegeben; `color=` hat keine Wirkung, umfärben mit `.set_color(...)` (`Dot3D` macht intern genau das) |

#### Beispiel: `Sphere`-Variationen

Eine volle Kugel gegenüber der oberen Halbkugel (Kugelkappe), herausgeschnitten durch `v_range=(0, PI/2)`, mit einem 90°-Umlauf, um die Schnittgrenze zu zeigen.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene „self“ an das RTM-Fenster „win“
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # Titel des Beispiels
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        full = Sphere(radius=1, resolution=(24, 12))   # volle Kugel: u eine volle Umdrehung, v vom Nord- zum Südpol
        full.shift(LEFT * 2.5)   # links platzieren
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range schneidet die obere Halbkugel heraus
        half.set_color(RED)   # umfärben: der Parameter "color=" einer Surface-Unterklasse hat keine Wirkung; set_color nach der Konstruktion aufrufen
        half.shift(RIGHT * 2.5)   # rechts platzieren
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um die Kugelkappenform zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # einen 90°-Umlauf animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Links steht eine volle Kugel (`v_range` ist standardmäßig `(0, PI)`, vom Nordpol zum Südpol in einem Durchlauf); bei der rechten wird `v_range` auf `(0, PI/2)` verengt — der Polarwinkel erreicht nur den Äquator, wodurch die rote obere Halbkugel (eine Kugelkappe) entsteht, deren offene Unterseite das Innere schwach erkennen lässt. Beim 90°-Umlauf wird die Schnittgrenze (der Äquatorkreis) deutlich sichtbar.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> Hinweis: Die 0 von `v_range` ist die Richtung zum **Nordpol**; `(0, PI/2)` ist die obere und `(PI/2, PI)` die untere Halbkugel. `Sphere(..., color=RED)` hat keine Wirkung (`color=` wird upstream verschluckt, in beiden Engines identisch) — rufe `.set_color(RED)` nach der Konstruktion auf, was `Dot3D` intern genau so macht.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

Ein ring-/torusförmiger Körper wie ein Rettungsring; `major_radius` ist der Ringradius und `minor_radius` der Röhrenradius.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | großer Radius (Ringradius) |
| `minor_radius` | `float` | `1` | kleiner Radius (Röhrenradius) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | Winkelbereich um den Ring (einen Abschnitt zuschneiden ergibt eine „gebogene Röhre“) |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | Winkelbereich um die Röhre (halbieren ergibt eine halbe Röhre) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | Abtastauflösung; wie bei `Surface`, **nicht empfohlen**, groß zu wählen |
| `**kwargs` | `Any` | — | wird an `Surface` weitergegeben; `color=` hat keine Wirkung, umfärben mit `.set_color(...)` |

#### Beispiel: `Torus`-Variationen

Ein voller Ring gegenüber der halben Röhre, herausgeschnitten durch `v_range=(0, PI)` (quer zum Röhrenquerschnitt halbiert), mit einem 90°-Umlauf, um den Querschnitt zu zeigen.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene „self“ an das RTM-Fenster „win“
        self.play = win.play   # move_camera ruft intern self.play auf, daher zuerst an das Fenster anbinden
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # Titel des Beispiels
        self.add_fixed_in_frame_mobjects(title)   # den Titel am Bildschirm fixieren
        full = Torus(major_radius=1.6, minor_radius=0.5)   # standardmäßig voller Ring: Ringradius 1.6, Röhrenradius 0.5
        full.shift(LEFT * 2.5)   # links platzieren
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range schneidet die halbe Röhre heraus
        half.set_color(GREEN)   # umfärben: der Parameter "color=" einer Surface-Unterklasse hat keine Wirkung; set_color nach der Konstruktion aufrufen
        half.shift(RIGHT * 2.5)   # rechts platzieren
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # eine schräge Ansicht einstellen
        win.play(Wait(1.5))   # 0,8 s pausieren, um den Querschnitt der halben Röhre zu sehen
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # einen 90°-Umlauf animieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren und abschließen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Links steht ein verkleinerter voller Torus (Ringradius 1.6, Röhrenradius 0.5); beim rechten halbiert `v_range=(0, PI)` den Winkel um die Röhre und öffnet die grüne Röhre entlang ihres Längsschnitts, sodass der Röhrenwandquerschnitt sichtbar wird. Der 90°-Umlauf zur Seite macht den Unterschied zwischen den beiden Formen deutlich.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> Hinweis:
>
> - Beim `Torus` läuft `u` um den Ring und `v` um die Röhre: Das Zuschneiden von `u_range` ergibt ein „gebogenes Röhrensegment“, das Zuschneiden von `v_range` eine „aufgeschnittene Röhre“ — nicht vertauschen.
> - Der Standardwert `major_radius=3` ist breiter als der Frame; verkleinere ihn für deine Szene, wenn du ihn tatsächlich verwendest.
> - Das Umfärben ist wie bei `Sphere`: Nur `.set_color(...)` funktioniert.

## Tiefen-Mesh: `MeshBatch` (fortgeschritten)

Die Flächen von `Surface` werden standardmäßig in Painter-Reihenfolge gezeichnet. Diese Reihenfolge kann eine Oberfläche, die sich selbst durchdringt, oder einen Rand, der durch eine Fläche läuft, nicht auflösen. `MeshBatch` schickt die Quads stattdessen durch den Tiefenpuffer der GPU.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster öffnen
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), Weltkoordinaten
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # wird in jedem Frame übermittelt
        win.play(Wait(0.8))
        win.close()
```

Das orange Quad liegt bei `z = 0.6`, das blaue bei `z = -0.6`; durch den Tiefentest verdeckt Orange das Blau. Um das mit einer `Surface` zu nutzen, schreibe die vier Ecken jeder Fläche in `quads`.

### `MeshBatch`

| Member | Bedeutung |
| --- | --- |
| `MeshBatch()` | leerer Batch |
| `append(quads, colors)` | hängt Quads an; gibt self zurück |
| `quads` | `(Q, 4, 3)` float, vier Ecken in Weltkoordinaten |
| `colors` | `(Q, 4, 4)` float, RGBA pro Ecke in 0–1 |
| `build_vertices(viewport, width, height)` | wird vom Fenster in jedem Frame aufgerufen; projiziert nach NDC + Tiefe (selten von Hand aufgerufen) |

Eine flache `Surface` backen, statt Quads von Hand zu schreiben:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # das Mesh trägt flache Farben
surf.set_stroke(width=0)             # das Mesh zeichnet keine Konturen für Flächen
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| Member | Bedeutung |
| --- | --- |
| `MeshBatch.from_surface(surface)` | backt jede Fläche in einen indizierten Batch; gibt ein neues `MeshBatch` zurück |
| `append_indexed(vertices, quads, colors=None)` | eindeutige `(N, 3)`-Vertices + `(Q, 4)`-Indizes; gemeinsame Ecken werden nur einmal projiziert |
| `mark_geometry_dirty()` | verwirft die zwischengespeicherte Projektion nach Änderungen an den privaten Vertex-Arrays |
| `len(mesh)` / `mesh.quad_count` | Anzahl der Quads |

`from_surface` akzeptiert opake Flächen mit flacher Füllung und 3–4 Ecken. Eine schattierte Fläche (`shade_in_3d=True`), eine durchscheinende Füllung oder eine sichtbare Kontur löst einen `ValueError` mit dem Index der betroffenen Fläche aus; mit `ignore_strokes=True` werden Konturen bewusst verworfen (eine Warnung). Der Bake ist eine Momentaufnahme: Er folgt späteren Transformationen oder Farbänderungen der `Surface` nicht — neu backen oder die Arrays bearbeiten und `mark_geometry_dirty()` aufrufen.

Das Mesh ersetzt für diese Oberfläche den Painter, also nicht zusätzlich `self.add(surf)` aufrufen. Um die Geometrie zu bewegen oder zu animieren, verwende das unten beschriebene `MeshMobject`: Es ist ein Szenen-Mobject, sodass `shift`/`rotate`/`.animate` das Mesh bearbeiten. Eine standardmäßig schattierte `Surface` verwendet `MeshMobject.from_surface(surf, shade=True)`.

### Das Mesh animieren: `MeshMobject`

Ein `MeshBatch` ist eine Momentaufnahme: `shift`/`rotate`/`scale` auf der gebackenen `Surface` erreichen es nie. `MeshMobject` legt das Mesh als Mobject in die Szene, sodass gewöhnliche manim-Transformationen (und `.animate`) es bearbeiten und das Fenster es in jedem Frame übermittelt:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # kein win.set_mesh nötig
self.play(mesh.animate.shift(RIGHT * 2))
```

| Member | Bedeutung |
| --- | --- |
| `MeshMobject.from_surface(surface)` | backt eine flache `Surface` in ein Szenen-Mobject |
| `MeshMobject.from_surface(surface, shade=True)` | backt zusätzlich die Flächenbeleuchtung von `shade_in_3d` |
| `MeshMobject.from_surface(surface, lit=True)` | behält die Basisfarben und führt Normalen für `win.set_mesh_light` mit |
| `MeshMobject(vertices, quads, colors=None)` | explizite eindeutige Vertices + `(Q, 4)`-Indizes + RGBA pro Ecke |
| `mesh.quad_count` | Anzahl der Quads |
| `mesh.to_mesh_batch()` | das `MeshBatch` des Frames, nach einer Transformation aktualisiert |

- Füge das `MeshMobject` zur Szene hinzu; füge nicht zusätzlich die gebackene `Surface` hinzu.
- Jedes `MeshMobject` in der Szene (auch innerhalb einer `Group` verschachtelt) und ein expliziter `win.set_mesh(...)`-Batch werden in das eine native Mesh des Frames zusammengeführt. Die zusammengeführte Summe ist weiterhin durch `MeshBatch.MAX_QUADS` begrenzt.
- Das Mesh wird vor den Painter-Primitiven aufgezeichnet, daher bleiben 2D-Overlays oben; andere 3D-Mobjects werden unabhängig von der Tiefe nach dem Mesh gezeichnet (siehe Grenzen).
- Ein `Transform` zwischen zwei `MeshMobject`s, der die Farben pro Ecke ändert, interpoliert diese; eine reine Geometrie-Transformation behält den Projektions-Cache.
- `shade=True` akzeptiert die Standardflächen mit `shade_in_3d=True` und backt manims zweistufige Flächenbeleuchtung ein: Das Weltlicht wird im ersten Frame mit einer 3D-Kamera gelesen, die beiden Schattierungsstufen werden über die vier Ecken des Quads verteilt, und das Raster interpoliert sie dann wie den Gradienten pro Fläche beim Painter. Transformationen, die vor diesem Frame angewendet wurden (`shift`/`rotate`/`scale`), sind enthalten — die Schattierungs-Tangenten werden aus den aktuellen Ecken neu aufgebaut, sodass es dem Backen der transformierten Oberfläche entspricht. Die Beleuchtung wird aktualisiert, wenn sich die Mesh-Vertices oder das Weltlicht ändern, sodass spätere Transformationen und Lichtbewegungen ebenfalls folgen; eine reine Farbtransformation behält ihre interpolierten Farben, und eine reine Kamerabewegung führt zu keiner erneuten Schattierung (Schattierung ist kamerunabhängig). Ohne 3D-Kamera behält die Fläche ihre flache Füllfarbe.

An das Fenster anhängen:

| Methode | Bedeutung |
| --- | --- |
| `win.set_mesh(mesh)` | übermittelt das Mesh dieses Frames (ein `MeshBatch`, eine `MeshGroup` oder eine Liste von Batches); `None` entspricht `clear_mesh()` |
| `win.clear_mesh()` | löst das Mesh und kehrt zum Painter zurück |
| `MeshGroup(*batches)` | mehrere Batches, die als ein Mesh gezeichnet werden, in Listenreihenfolge |

Eine `MeshGroup` erlaubt es unabhängigen Teilen, ihre eigene Geometrie zu besitzen, ohne in die Arrays der anderen anzuhängen:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # oder win.set_mesh([terrain, markers])
```

Die Listenreihenfolge ist die Zeichenreihenfolge, was bei durchscheinenden Quads wichtig ist; opake Quads werden pro Pixel durch den Tiefenpuffer aufgelöst.

### Beleuchtete Meshes (`lit=True`)

Der obige `shade=True`-Pfad backt manims Beleuchtung auf der CPU in die Vertex-Farben ein. Der native Pfad behält die Basisfarben und schickt Flächennormalen an die GPU, sodass ein Material ein Highlight hinzufügen kann, das der Kamera folgt:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| Parameter | Standardwert | Bedeutung |
| --- | --- | --- |
| `direction` | `None` | Richtung zum Licht im Kameraraum; `None` folgt dem `light_source` der Kamera |
| `ambient` | 0.35 | gleichmäßiges Licht überall |
| `diffuse` | 0.75 | Lambert-Term |
| `specular` | 0.0 | Blinn-Phong-Highlight |
| `shininess` | 32 | Exponent des Highlights |

Für von Hand gebaute Geometrie berechnet `MeshBatch(lit=True)` eine flache Normale pro Quad; `append(quads, colors, normals=...)` und `append_indexed(vertices, quads, colors, normals=...)` nehmen explizite Normalen entgegen (`(N, 3)` pro eindeutigem Vertex für glatte Schattierung oder `(Q, 4, 3)` pro Ecke für flache Flächen). Normalen liegen im Weltraum vor und werden bei der Übermittlung in den Kameraraum rotiert. Der Shader dreht eine Normale zum Betrachter hin, sodass offene zweiseitige Oberflächen von beiden Seiten beleuchtet werden. `ambient=1, diffuse=0, specular=0` ist pixelidentisch zum unbeleuchteten Pfad; `shade=True` und `lit=True` lassen sich nicht auf einem Mesh kombinieren.

### Tiefe gegenüber dem Mesh

Das Mesh schreibt den Tiefenpuffer; Painter-Primitive (Vektoren, Text, Bilder) machen einen Tiefentest dagegen, **ohne Tiefe zu schreiben**. Standardmäßig bleiben Text und 2D-Overlays vorne, genau wie zuvor. Ein 3D-Vektor oder -Bild nimmt teil, wenn du es markierst:

```python
label.set_shade_in_3d(True)     # oder label.shade_in_3d = True
img.set_shade_in_3d(True)
```

Seine Paint-Unit-Tiefe (derselbe Schlüssel im Kameraraum, den manim zum Sortieren von 3D-Inhalten verwendet) wird auf den Bereich `[0, 1]` des Meshes abgebildet, sodass der Teil hinter dem Mesh verdeckt wird, während der Teil außerhalb seiner Silhouette weiterhin gezeichnet wird. Units ohne dieses Flag werden auf Tiefe 0 abgebildet und bleiben oben.

### Grenzen

- Nur Quads; Dreiecke selbst aufteilen oder `MeshBatch.from_surface` / `MeshMobject.from_surface` / den automatischen `Surface`-Pfad verwenden.
- Pro Frame: `MAX_MESH_VERTS = 524288` Vertices — bis zu 131072 Quads über den indizierten Übermittlungspfad (`MeshBatch.MAX_QUADS`).  Wird darüber hinaus angehängt, wird ein `ValueError` ausgelöst, statt das native Mesh abzuschneiden; nur direkt gewachsene Arrays werden abgeschnitten, mit einer `RuntimeWarning`.
- Ältere native Builds ohne `AddMeshIndexed` verwenden den erweiterten Fallback mit sechs Vertices: 87381 Quads.
- Mehrere Batches teilen sich dieses eine Frame-Budget; `MeshGroup` ändert nur Besitz und Reihenfolge, nicht die Kapazität.
- `append` hängt an; `win.set_mesh` übermittelt den aktuellen Batch in jedem Frame und stapelt keine Aufrufe.
- Das Mesh wird zuerst gezeichnet und 2D danach, daher liegen Text, Formeln und Bilder immer oben. Ein `MeshMobject` zeichnet selbst nichts: Der Painter überspringt es und das Fenster trägt seinen Batch bei.
- Überlappende durchscheinende Quads bleiben eine Näherung; es gibt keine Sortierung pro Pixel.
- Ein indizierter Batch projiziert jeden eindeutigen Vertex einmal und sammelt dann vier Eck-Vertices pro Quad (sechs Indizes) für den nativen Pfad; die Projektion und der Indexpuffer werden wiederverwendet, bis sich die Ansicht oder die Geometrie ändert (18k Quads: ~4,5 ms pro Neuaufbau, ~0,04 ms gecacht). Ein `append`-Batch wird weiterhin in jedem Frame neu projiziert. Auf einem nativen Build ohne `AddMeshIndexed` wird stattdessen der erweiterte Fallback mit sechs Vertices verwendet.
- Eine `Surface` mit Tausenden von Flächen, die beim Painter bleibt, gibt eine `RuntimeWarning` aus, die auf `MeshBatch.from_surface` verweist (`RTM_AUTO_DEPTH=1` ist die automatische Alternative).

### Automatische Tiefe (experimentell)

Seit RTM 2.0.3 kann eine geeignete `Surface` den Tiefenpuffer nutzen, ohne `MeshBatch` von Hand zu schreiben:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

Voraussetzungen: eine 3D-Kamera, eine `Surface` auf oberster Ebene, opake Flächen, `shade_in_3d=False`, Konturfarbe gleich Füllung und keine andere beleuchtete 3D-Geometrie im Frame.

Es behebt die Verdeckung; es beseitigt nicht die Python-Kosten von `set_fill` / `set_stroke` pro Fläche. Bei vielen Flächen die Farben stattdessen in einem einzigen Array-Schreibvorgang aktualisieren oder `MeshBatch` verwenden.

---

Siehe auch: [Grundlegende 3D-Objekte (1)](01-Grundlegende-3D-Objekte-1-die-Flächen-Basisklasse-und-Cube.md) · [Polyeder](03-Polyeder-die-Polyhedron-Familie-und-konvexe-Hüllen.md)
