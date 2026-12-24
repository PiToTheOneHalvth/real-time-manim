# Skalieren, Rotation und Strecken

Ein Objekt gleichmäßig skalieren, rotieren, spiegeln und entlang einer Dimension strecken. Alle unten aufgeführten Methoden geben `self` zurück und können verkettet werden.

## Parameter

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | Skalierungsfaktor. **Akzeptiert** `0<\|a\|<1` zum Verkleinern, `>1` zum Vergrößern, und ein **negativer Wert spiegelt** |
| `about_point` | Punkt oder `None` (Keyword) | `None` | Punkt, um den skaliert wird; `None` verwendet den eigenen Mittelpunkt |
| `about_edge` | Vektor oder `None` (Keyword) | `None` | Kante, um die skaliert wird (z. B. `DOWN` hält die untere Kante fixiert) |

> **Rückgabe**: `self`. `about_point` / `about_edge` **müssen als Keyword übergeben werden**; sind beide angegeben, gewinnt `about_point`.

#### Beispiel: drei Angelpunkte für `scale`

Das blaue Quadrat wird zuerst um 1,6× um seinen eigenen Mittelpunkt vergrößert, dann um einen roten Punkt herum verkleinert (der Punkt bleibt stehen) und schließlich um die untere Kante herum vergrößert (die untere Kante bleibt fixiert).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # blaues Quadrat
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # Markierung für den Skalierungs-Angelpunkt
        self.add(sq, anchor)   # beide zur Szene hinzufügen
        win.play(sq.animate.scale(1.6), run_time=1.2)   # skaliert standardmäßig um den eigenen Mittelpunkt
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=1.2)   # um den roten Punkt skalieren: die Position des Punktes bleibt unverändert
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=1.2)   # um die untere Kante skalieren: die untere Kante bleibt fixiert
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das blaue Quadrat wird in drei Schritten skaliert, und der rote Punkt ist eine visuelle Markierung für den „Angelpunkt“.

- Der erste Schritt übergibt keine Argumente und vergrößert um 1,6× um **den eigenen Mittelpunkt**.
- Der zweite, `about_point=RIGHT * 2.5`, verkleinert um 0,6× um den roten Punkt — der Punkt bewegt sich nie und das Quadrat schrumpft auf ihn zu.
- Der dritte, `about_edge=DOWN`, vergrößert um 1,8× um die untere Kante, sodass die untere Kante fixiert bleibt und das Quadrat nach oben wächst.

Der Unterschied zwischen den drei Angelpunkten ist auf dem Bildschirm deutlich zu sehen.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> Hinweis: Ein negativer `scale_factor` bewirkt „Skalieren + Spiegeln“, skaliert also effektiv in die negative Richtung; im Allgemeinen ist `flip` direkter, wenn Sie eine Spiegelung wünschen. `scale` ist eine reine geometrische Transformation, daher wird die Konturbreite dadurch **nicht** dicker (um auch die Linienbreite zu skalieren, verwenden Sie etwa `scale_stroke` oder passen Sie anschließend `stroke_width` an).

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `angle` | `float` | — | Bogenmaß. **Akzeptiert** `PI / 2`, `90 * DEGREES` (beide sind äquivalent) |
| `axis` | Vektor | `OUT` | Richtung der Rotationsachse; eine 2D-Rotation in der Ebene verwendet den Standardwert `OUT`, die Achse ändern Sie nur für eine **3D-Rotation** |
| `about_point` | Punkt oder `None` (Keyword) | `None` | Punkt, um den rotiert wird; `None` verwendet den eigenen Mittelpunkt |
| `about_edge` | Vektor oder `None` (Keyword) | `None` | Kante, um die rotiert wird |
| `**kwargs` | `Any` | — | das Basis-`Mobject.rotate` ignoriert diese Keywords; reale Klassen wie `Square`/`Circle` laufen jedoch über `VMobject.rotate`, das **keinen `**kwargs`-Parameter** hat, sodass ein zusätzliches Kwarg sofort `TypeError` auslöst |

> **Rückgabe**: `self`. `rotate_about_origin(angle, axis)` ist äquivalent zu `rotate(angle, axis, about_point=ORIGIN)` — rotiert also um den **Szenenursprung** statt um den eigenen Mittelpunkt.

#### Beispiel: der Unterschied zwischen `rotate` und der `Rotate`-Animation

Das Rechteck dreht sich zuerst um 90° mit `animate.rotate` (beachten Sie, dass dies eine Interpolation ist, keine kontinuierliche Drehung), dann um 60° um einen gegebenen Punkt, dann kontinuierlich um 180° mit der `Rotate`-Animation und schließlich um 90° um den Ursprung mit `rotate_about_origin`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # ein Rechteck: gut sichtbar, wenn es sich dreht
        self.add(rect)   # zur Szene hinzufügen
        win.play(rect.animate.rotate(90 * DEGREES), run_time=1.2)   # um 90° um den eigenen Mittelpunkt drehen (Bogenmaß = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=1.2)   # um einen gegebenen Punkt drehen
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=1.5)   # "animate.rotate" interpoliert nur; für eine kontinuierliche Drehung die Rotate-Animation verwenden
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=1.2)   # um den Szenenursprung (0, 0, 0) rotieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das grüne Rechteck durchläuft vier Schritte.

- `animate.rotate(90°)` dreht um den eigenen Mittelpunkt (auf dem Bildschirm sehen Sie eine „überblendende“ Interpolation, bei der die Zwischenbilder gestaucht werden, keine Drehung durch die Bewegung!).
- `about_point=LEFT * 2` lässt es um 60° um den linken Punkt drehen und dabei einen Fächer aufspannen.
- `Rotate(rect, angle=180°)` ist eine **Animationsklasse**, und es dreht sich auf dem Bildschirm kontinuierlich durch einen halben Kreis.
- Schließlich lässt `rotate_about_origin(90°)` es um 90° um den Ursprung in der Mitte des Frames kreisen.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> Hinweis: `.animate.rotate(...)` **interpoliert nur zum rotierten Zustand** (ein punktweiser linearer Übergang, bei dem die Zwischenbilder kollabieren), es dreht sich nicht kontinuierlich um den Winkel; für eine echte Drehung verwenden Sie die Animationsklassen `Rotate` / `Rotating`. `axis` ist ein 3D-Parameter, und eine Änderung in 2D hat meist keine sichtbare Wirkung (eine Ausnahme ist 180° um die `RIGHT`-Achse, was einer Oben-Unten-Spiegelung entspricht, siehe `flip`).

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `axis` | Vektor | `UP` | Spiegelachse (um 180° darum drehen). `UP` (vertikale Achse) = **Links-Rechts**-Spiegelung, `RIGHT` (horizontale Achse) = **Oben-Unten**-Spiegelung — kontraintuitiv |
| `about_point` | Punkt oder `None` (Keyword) | `None` | Spiegel-Angelpunkt; `None` verwendet den eigenen Mittelpunkt |
| `about_edge` | Vektor oder `None` (Keyword) | `None` | Spiegel-Angelpunktkante |

> **Rückgabe**: `self`. Die Implementierung ist einfach `rotate(PI, axis, ...)` — um 180° um `axis` drehen, also ist `axis` die **Rotationsachse**, nicht „die Kante, an der gespiegelt wird“.

#### Beispiel: die Richtung der beiden Achsen von `flip`

Eine Linie rechts hoch und links tief: `axis=UP` spiegelt sie zu links hoch/rechts tief (eine Links-Rechts-Spiegelung), dann spiegelt `axis=RIGHT, about_point=RIGHT * 2` sie zurück zu rechts hoch/links tief (eine Oben-Unten-Spiegelung um einen Angelpunkt rechts).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # eine Linie rechts hoch und links tief: eine Spiegelung ist gut sichtbar
        self.add(s)   # zur Szene hinzufügen
        win.play(s.animate.flip(axis=UP), run_time=1.2)   # um 180° um die vertikale Achse drehen = eine Links-Rechts-Spiegelung
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=1.2)   # um 180° um die horizontale Achse drehen = eine Oben-Unten-Spiegelung, Angelpunkt rechts
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Eine gelbe Linie, rechts hoch und links tief, dient als „Pfeil“ — `flip(axis=UP)` dreht sie um 180° um die vertikale Achse, und die Linie wird links hoch/rechts tief (**Links-Rechts** vertauscht); dann dreht `flip(axis=RIGHT, about_point=RIGHT * 2)` sie um 180° um die horizontale Achse mit dem Angelpunkt rechts, sodass die Linie zurück zu rechts hoch/links tief kippt, aber die gesamte Linie nach rechts versetzt ist, weil der Angelpunkt rechts liegt. Die beiden Schritte machen „die Achse ist die Rotationsachse“ deutlich.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> Hinweis: `axis=UP` ist eine **Links-Rechts**-Spiegelung und `axis=RIGHT` ist eine **Oben-Unten**-Spiegelung — verstehen Sie es nicht so, dass „die Kante, auf die `axis` zeigt, diejenige ist, die gekippt wird“; es ist die Rotationsachse (eine halbe Drehung um eine vertikale Achse vertauscht naturgemäß links und rechts). Um Text eine Spiegelung zu geben (ihn vertikal zu kippen), verwenden Sie `flip(axis=RIGHT)`.

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `factor` | `float` | — | Streckungsfaktor entlang dieser Richtung (bewahrt das Seitenverhältnis nicht) |
| `dim` | `int` | — | **nur** `0`=x, `1`=y, `2`=z |
| `about_point` | Punkt oder `None` (Keyword) | `None` | Referenzpunkt; `None` verwendet den eigenen Mittelpunkt |
| `about_edge` | Vektor oder `None` (Keyword) | `None` | Referenzkante |
| `point` | Punkt | — | nur `stretch_about_point`: der Punkt, der fixiert bleibt (Positionsargument-Form) |

> **Rückgabe**: `self`. `stretch_about_point(factor, dim, point)` ist die Positionsargument-Form von `stretch(factor, dim, about_point=point)`. Sie ist die Grundlage für Methoden wie `stretch_to_fit_width`.

#### Beispiel: Streckung entlang einer einzelnen Dimension mit `stretch`

Das violette Quadrat wird zuerst horizontal um 2,2× gestreckt, dann vertikal um den Ursprung auf die Hälfte gestaucht und schließlich mit `stretch_about_point` nach rechts gestreckt, wobei das linke Ende fixiert bleibt.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # violettes Quadrat
        self.add(sq)   # zur Szene hinzufügen
        win.play(sq.animate.stretch(2.2, 0), run_time=1.2)   # nur horizontal strecken: dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=1.2)   # dim=1 stauchen, um den Ursprung
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=1.2)   # nach rechts strecken, linkes Ende fixiert
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das violette Quadrat wird jeweils entlang einer Dimension gestreckt — `stretch(2.2, 0)` skaliert nur in x um 2,2× (es wird zu einem flachen Balken); `stretch(0.5, 1, about_point=ORIGIN)` staucht es in y auf die Hälfte, mit dem **Ursprung** als Angelpunkt (die untere Kante des Quadrats kommt nach oben); `stretch_about_point(1.8, 0, sq.get_left())` verwendet die linke Kante als fixierten Punkt und streckt nach rechts, wodurch das linke Ende des Quadrats an Ort und Stelle bleibt. Durchgehend bewegt sich nur eine Dimension, die andere bleibt vollkommen still — das ist der wesentliche Unterschied zu `scale`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> Hinweis: `stretch` **bewahrt das Seitenverhältnis nicht**, `scale` schon; für Zielgrößenanpassungen wie „Breite wird 5“ verwenden Sie `stretch_to_fit_width` / `scale_to_fit_width` (siehe [04b-Skalieren-Rotieren-und-Strecken-Fortgeschritten](04b-Skalieren-Rotieren-und-Strecken-Fortgeschritten.md)). `dim` ist eine absolute Achse (`0`/`1`/`2`), daher zieht das Strecken eines rotierten Objekts weiterhin entlang der Weltkoordinatenachse und verzerrt es.

---

Siehe auch: [Skalieren, Rotation und Strecken (fortgeschritten)](04b-Skalieren-Rotieren-und-Strecken-Fortgeschritten.md) · [Positionierung](02-Positionierung.md)
