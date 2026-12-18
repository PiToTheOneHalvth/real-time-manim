# Polar- und 3D-Koordinaten

Dieser Abschnitt behandelt nicht-kartesische Koordinaten und 3D:

- `PolarPlane`, die Polar-Ebene (`plot_polar_graph` zeichnet eine Linie für `r=f(θ)`);
- `ThreeDAxes`, das 3D-Koordinatensystem (`c2p(x,y,z)`-Konvertierung, `move_camera` dreht die Ansicht);
- `Axes.plot_surface`, parametrische Oberflächen.

Alle drei Beispiele werden tatsächlich gerendert (`surface` wird im letzten Abschnitt behandelt).

> Hinweis: Eine 3D-Szene muss `ThreeDScene` verwenden, und Sie müssen `self.play = win.play` vor `move_camera` verbinden. `move_camera` ruft `self.play` intern auf; wenn Sie es nicht verbinden, tritt ein Fehler auf oder das Bild friert ein.

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

Polar-Ebene: konzentrische Kreise = Radius-Ticks, radiale Linien = Winkel-Ticks; unterstützt `add_coordinates()` (Radius-Zahlen + Winkel-Beschriftungen).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | maximaler Radius |
| `size` | `float \| None` | `None` | Durchmesser der Ebene (sobald angegeben, überschreibt er die automatische Skalierung aus dem Radius) |
| `radius_step` | `float` | `1` | Abstand zwischen den konzentrischen Kreisen |
| `azimuth_units` | `str` | `"PI radians"` | Einheit der Winkelbeschriftung: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | Abstand der radialen Linien (Anzahl der π-Brüche) |
| `azimuth_direction` | `str` | `"CCW"` | positive Winkelrichtung (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | Schriftgröße der Winkelbeschriftung |
| `background_line_style` | `dict \| None` | `None` | Stil der konzentrischen Kreise und radialen Linien (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | Dichte der ausgeblendeten Unterteilungslinien (`0` deaktiviert sie) |

#### Beispiel: `plot_polar_graph` zeichnet eine fünfblättrige Rose

`PolarPlane(size=6)` beschriftet Winkel in π-Brüchen, `add_coordinates()` fügt Tick-Zahlen hinzu; `plot_polar_graph(lambda th: 2*sin(5θ))` zeichnet eine fünfblättrige Rose.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #den Titel schreiben

        plane = PolarPlane(size=5,   #Parameter "size": Durchmesser der Ebene
                           azimuth_units="PI radians",   #Parameter "azimuth_units": Azimutwinkel in π-Brüchen beschriften
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #Stil der konzentrischen Kreise und radialen Linien
                           ).add_coordinates()   #"add_coordinates": Radius-Zahlen + Winkelbeschriftungen
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": eine Polarkurve für r=f(θ) zeichnen
                                      theta_range=[0, TAU], color=ORANGE)   #fünfblättrige Rose
        lab = VGroup(
            Text("plot_polar_graph", font_size=18, color=GREY_B),
            MathTex(r"(2\sin(5\theta))", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN, buff=0.3)   #Beschriftung des Parameter-Untertitels
        win.play(Create(plane), FadeIn(lab), run_time=1.7)   #die Polar-Ebene (mit Beschriftungen) und der Untertitel erscheinen zusammen
        win.play(Create(rose), run_time=2.0)   #die Rosenkurve zeichnen
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen


# ===== Beispiel 2: ThreeDAxes 3D-Koordinatensystem ==========================
```

Was dieser Code tut:

- Die konzentrischen Kreise und radialen Linien von `PolarPlane` sind ein Raster, das einheitlich durch `background_line_style` gestaltet wird.
- `plot_polar_graph` akzeptiert eine skalare `r(θ)`-Funktion (keinen `(x,y)`-Vektor), tastet sie über `theta_range=[0, TAU]` ab und wandelt sie in kartesische Punkte um, um sie zu verbinden; `2*sin(5θ)` ist die klassische fünfblättrige Rose.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> Hinweis:
>
> - Die an `plot_polar_graph` übergebene Funktion gibt einen **Radius** (Skalar) zurück, keine Koordinaten.
> - RTM und CE unterscheiden sich geringfügig in der Zeichenreihenfolge der Zwischen-Frames von `Create(PolarPlane)` (das endgültige Bild ist identisch); beim Frame-für-Frame-Vergleich ist das endgültige Frame maßgeblich.

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

3D-Koordinatensystem (die 3D-Version von `Axes`): x/y/z-Achsen + `c2p(x, y, z)`-3D-Konvertierung, `add_coordinates(x, y, z)` fügt Ticks pro Achse hinzu.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | Datenbereich und Tick-Schritt jeder Achse |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | Bildschirmlänge jeder Achse |
| `z_axis_config` | `dict \| None` | `None` | Stil der z-Achse |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | Ausrichtung der z-Achse |
| `gloss` | `float` | `0.5` | **Upstream-Parameter; der Vulkan-Renderpfad von RTM liest ihn nicht (keine visuelle Auswirkung)** — er erscheint nur in manims eigenen OpenGL-Shadern (`manim/renderer/shaders/**/*.glsl`); RTM nutzt diesen Pfad nicht, daher hat eine Änderung dieses Werts keine Wirkung |

#### Beispiel: `ThreeDAxes` + `move_camera` zur Sichtbarmachung der Tiefe

Nach dem Einrichten der Ticks auf `ThreeDAxes` werden zwei Raumpunkte `c2p(1,1,2)` / `c2p(-2,2,-3)` platziert; `move_camera(theta=-0.6, phi=1.1)` dreht in eine 3D-Ansicht, und der Tiefenunterschied zwischen den beiden Punkten wird sofort sichtbar.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        self.play = win.play   #move_camera ruft self.play intern auf, daher zuerst verbinden
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        self.add_fixed_in_frame_mobjects(title)
        win.play(Write(title), run_time=1.0)   #den Titel schreiben

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #Datenbereich der drei Achsen
                        x_length=7, y_length=7, z_length=5)   #Bildschirmlänge jeder Achse
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": Ticks für x/z angegeben, Standard für y
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": 3D-Datenkoordinaten -> Szenenpunkt
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = MathTex(r"\mathrm{ThreeDAxes} + \mathrm{c2p}(1,1,2)\ \text{/}\ \mathrm{c2p}(-2,2,-3)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   #Beschriftung des Methoden-Untertitels
        self.add_fixed_in_frame_mobjects(lab)
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #die 3D-Achsen und der Untertitel erscheinen zusammen
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.9)   #die beiden Raumpunkte werden eingeblendet
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #"move_camera": in eine 3D-Ansicht drehen, um die Tiefe zu zeigen
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen


# ===== Beispiel 3: Axes.plot_surface parametrische Oberfläche =====================
```

Was dieser Code tut:

- `self.play = win.play` verbindet manims `self.play` mit dem RTM-Fenster (`move_camera` ruft es intern auf).
- `c2p(1,1,2)` wandelt 3D-Datenkoordinaten in einen Szenenpunkt um, der direkt an `Dot` übergeben wird.
- `move_camera(theta=-0.6, phi=1.1)` dreht die Kamera — in der Ausgangsansicht verdeckt die Überlappung des roten und grünen Punkts die Tiefe, doch nach dem Drehen wird der Abstand entlang z sofort sichtbar.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> Hinweis:
>
> - Die **Reihenfolge** ist zuerst `win.scene = self`, dann `self.play = win.play`, damit `move_camera` wirksam wird.
> - Die drei Argumente von `add_coordinates` entsprechen den x/y/z-Achsen (`None` = Standard-Ticks).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` tastet `f(u, v)` zu einer parametrischen Oberfläche ab (`resolution=(u-Segmente, v-Segmente)`) und gibt eine `Surface` zurück. Sie kann wie ein gewöhnliches mobject mit `FadeIn` eingeblendet, mit `Create` erzeugt oder transformiert werden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | erforderlich | parametrische Höhenfunktion `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | die beiden Parameterintervalle |
| `resolution` | `Sequence[int]` | `(32,32)` | wie viele Segmente entlang u/v geschnitten werden (weniger Segmente, gröbere Flächen) |

#### Beispiel: `plot_surface(sin(u)·cos(v))` zur Sichtbarmachung der Oberflächenwelligkeit

`sin(u)*cos(v)` wird auf denselben `ThreeDAxes` gezeichnet; `resolution=(12, 12)` hält die Flächen deutlich sichtbar; abschließend dreht `move_camera` in eine 3D-Ansicht, um die Welligkeit zu zeigen.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster "self" an das RTM-Fenster "win" binden
        self.play = win.play   #move_camera ruft self.play intern auf, daher zuerst verbinden
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        self.add_fixed_in_frame_mobjects(title)   #pin the title to the screen: text stays upright when the camera turns
        win.play(Write(title), run_time=1.0)   #write the title

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #Datenbereich der drei Achsen
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": parametrische Oberfläche
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #u/v-Bereiche und Rasterauflösung
        lab = VGroup(
            Text("plot_surface", font_size=24, color=GREY_B),
            MathTex(r"(\sin(u)\cos(v))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   #Beschriftung des Methoden-Untertitels
        self.add_fixed_in_frame_mobjects(lab)   #pin the caption too, so the camera cannot tilt it
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and caption arrive together
        win.play(FadeIn(surf), run_time=1.2)   #fade the surface in
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #turn to a 3D view to see the surface
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: `plot_surface` schneidet zunächst `u_range × v_range` gemäß `resolution` in ein parametrisches Raster; für jede Rasterzelle nimmt es die vier Ecken `c2p(u, v, f(u,v))`, fügt sie zu einer Fläche zusammen und übergibt diese dem Renderer.

`resolution=(12, 12)` ergibt insgesamt 144 Flächen; nach dem `FadeIn` wird jede Fläche anhand ihrer eigenen Normale schattiert, sodass nach dem Drehen der Ansicht die Gipfel und Täler von `sin(u)·cos(v)` sichtbar werden. Dies ist eine **parametrische Oberfläche** — `u` / `v` durchlaufen nicht `c2p`, sondern werden direkt an die Höhenfunktion von `plot_surface` übergeben.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> Hinweis:
>
> - `plot_surface` ist eine **parametrische Oberfläche** (`(u,v) → f(u,v)`), nicht dasselbe wie `plot` (`x → f(x)`).
> - `resolution` zählt **Segmente**, nicht Punkte: `(12, 12)` ergibt 12×12 = 144 Flächen; zu wenige Segmente lassen die Oberfläche polygonartig aussehen.
>
> Die RTM-Version dieser Seite ist Frame für Frame mit der ManimCE-Version abgeglichen (198 Frames / 3,30 s, `frames>4.0: 0`, abgedeckt durch `tests/test_plot_surface.py`).

---

Siehe auch: [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Raster und die komplexe Ebene](04-Gitter-und-die-komplexe-Ebene-NumberPlane-ComplexPlane.md) · [Funktionskurven zeichnen](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md)
