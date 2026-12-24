# Rotationsanimationen: Rotate und Rotating

Das Handbuchkapitel „7.1 Rotation" enthält zwei Klassen: `Rotate` dreht ein Objekt um `angle` **in einem Zug** (die RTM-native Version backt eine echte Frame-für-Frame-Rotation, wenn ein expliziter Drehpunkt oder eine nicht-z-Achse angegeben wird); `Rotating` ist eine kontinuierliche Drehung, die „tatsächlich Frame für Frame rotiert".

Beide Klassen sind als renderbar verifiziert (`Rotate`/`Rotating` laufen über die RTM-native Implementierung), und die drei Beispiele haben jeweils einen eigenen Clip.

## Parameter

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

Erbt von `Rotate(Animation)` (RTM-native Implementierung, `real_time_manim/animations/rotate.py`; **keine** `Transform`-Unterklasse). Es dreht das Objekt um `angle` Radiant **in einem Zug** (Standard `PI`).

RTM verwendet **Per-Frame-Baking** — wenn ein explizites `about_point`/`about_edge` (oder eine nicht-z-Achse) angegeben ist, wendet jeder Frame eine echte Rotation der Punktmenge / eine Kreisbahn um den Drehpunkt an, und der Endzustand stimmt Punkt für Punkt mit CE überein; wenn es nur um das eigene Zentrum des Objekts mit achsenparalleler z-Achse dreht, fällt es auf den skalaren Zeichenkanal des Renderers zurück (der günstigste).

Wenn `about_point` nicht angegeben ist, wird das Zentrum des Objekts verwendet; `about_edge` lässt eine Kante der Bounding-Box als Rotationszentrum wirken (z. B. `about_edge=UP`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das zu drehende Objekt |
| `angle` | `float` | `PI` | Rotationswinkel (Radiant). **akzeptiert** Radiantwerte wie `PI`, `2*PI/3`, `90 * DEGREES` |
| `axis` | `Vector3DLike` | `OUT` | Rotationsachse (in 2D ist das die z-Achse). Bereits verdrahtet (fertiggestellt 2026-10-16, Test `tests/test_gap_transform_motion.py`): Bei achsenparalleler ±z-Achse wird der skalare Zeichenkanal verwendet und der Winkel um das Achsenvorzeichen umgekehrt (`axis=IN` dreht in die andere Richtung, was zuvor gar nichts bewirkte); andere Achsen nehmen eine Per-Frame-3D-Rodrigues-Rotation vor (in einer 2D-Szene zeigt sich das als perspektivische Stauchung, in einer 3D-Szene als vollständige Rotation). **Verwendungshinweis**: `axis` ist grundsätzlich ein 3D-Parameter, daher hat eine Änderung in 2D meist keine sichtbare Wirkung (parallel zu z entspricht sie einer Spiegelung/Umkehr) |
| `about_point` | `Point3DLike \| None` | `None` | Rotationszentrum; `None` verwendet `mobject.get_center()`; **akzeptiert** einen Koordinatenpunkt |
| `about_edge` | `Vector3DLike \| None` | `None` | wenn `about_point` `None` ist, kann eine Kante der Bounding-Box das Zentrum ersetzen (z. B. `UP`). Bereits verdrahtet (fertiggestellt 2026-10-16): Priorität `about_point` > `about_edge` (verwendet `get_critical_point(about_edge)`) > wenn keines angegeben ist, bleibt das standardmäßige eigene Zentrum erhalten |
| `**kwargs` | `Any` | — | gemeinsame `Animation`-Parameter (`run_time`, `rate_func`…). Das RTM-native `Rotate` ist keine `Transform`-Unterklasse, daher werden die beiden kwargs `path_arc`/`path_func` bei `Rotate` weiterhin verschluckt — ein Bogenpfad erfordert den Weg über `Transform` (siehe [Transform Core](../Transformationen/01-Transform-Kern-A-in-B-umwandeln.md)) |

> **Rückgabe**: `Animation` (an `play` übergeben, um es abzuspielen).

#### Beispiel: 120° um einen orangefarbenen Fixpunkt drehen

Der orangefarbene Punkt ist das Rotationszentrum; das blaue Quadrat kreist um 120° darum; `rate_func=smooth` beschleunigt und bremst sanft ab.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write the title

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # signature label
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # rotation centre
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # blue square
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # fade in the label and the shapes
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # parameter "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # parameter "run_time / rate_func"
        win.play(Wait(1.6))   # hold to see the result
        win.close()   # close the RTM window
```

Was dieser Code tut: Das RTM-native `Rotate` **backt bei Angabe eines expliziten `about_point` eine echte Rotation pro Frame** — jeder Punkt des blauen Quadrats kreist um 120° um den orangefarbenen Punkt; nur wenn `about_point` nicht angegeben ist, fällt es auf die Drehung um das eigene Zentrum des Objekts zurück.

Die 120°-Drehung dauert 1,6 Sekunden, und `rate_func=smooth` beschleunigt und bremst sanft ab.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> Hinweis:
>
> - `Rotate` dreht zu einem **interpolierten Endzustand**; die RTM-native Version backt jedoch bei Angabe eines expliziten `about_point`/`about_edge` (wie im Beispiel) **die echte Rotation/Kreisbahn pro Frame**, sodass der Endzustand Punkt für Punkt mit CE übereinstimmt. Nur wenn es um das eigene Zentrum mit achsenparalleler z-Achse dreht, verwendet es den skalaren Kanal des Renderers.
> - `axis`/`about_edge` sind auf der RTM-Seite bereits verdrahtet (in der Parametertabelle markiert, Test `tests/test_gap_transform_motion.py`). In 2D hat `axis` nur bei achsenparalleler ±z-Achse eine sichtbare Wirkung (`axis=IN` dreht in die andere Richtung); für eine kontinuierliche Drehung, die „wirklich jeden Frame rotiert", siehe die beiden `Rotating`-Beispiele unten.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

Erbt von `Rotating(Animation)` (**keine** Unterklasse von `Rotate`, noch von `Transform`), aus `real_time_manim/animations/rotating.py`. Es ist eine **kontinuierliche Rotation**-Animation: Jeden Frame setzt sie das Objekt auf seinen Ausgangszustand zurück und dreht es dann um `rate_func(alpha)*angle` (bei explizitem `about_point`/`about_edge` oder einer nicht-z-Achse backt sie eine echte 3D- / drehpunktzentrierte Rotation pro Frame).

So „rotiert sie tatsächlich" und verzerrt nicht durch Interpolation. Standardmäßig dreht sie in 5 Sekunden mit konstanter Rate einen vollen Kreis, gut für Zahnräder, Uhrzeiger und 3D-Objekte.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das zu drehende Objekt |
| `angle` | `float` | `TAU` | Gesamtrotationswinkel (Radiant). **akzeptiert** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | Der Standardwert der RTM-nativen Signatur ist **`None`** (semantisch äquivalent zu `OUT`: `_is_3d_axis()` behandelt `None` als Nicht-3D-Achse, und `interpolate` behandelt es wie `OUT`); **der Standardwert der ManimCE-Signatur wird als `OUT` geschrieben** — beide verhalten sich gleich, nur die Schreibweise des Standards unterscheidet sich. **akzeptiert** `OUT` (vorwärts) und `IN` (umgekehrte Drehung in einem 2D-Frame) |
| `about_point` | `Point3DLike \| None` | `None` | Rotationszentrum; `None` verwendet das Zentrum des Objekts. Bei expliziter Angabe wird pro Frame eine echte Kreisbahn gebacken |
| `about_edge` | `Vector3DLike \| None` | `None` | wenn `about_point` `None` ist, wirkt eine Kante der Bounding-Box als Drehpunkt (z. B. `UP` = die obere Kante als Scharnier) |
| `run_time` | `float` | `5` | Gesamtdauer (Sekunden) |
| `rate_func` | `Callable` | `linear` | Fortschrittsfunktion. **akzeptiert** `linear` (konstante Rate), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | gemeinsame `Animation`-Parameter. Keine `Transform`-Unterklasse, daher werden `path_arc`/`path_func` verschluckt und bewirken nichts |

> **Rückgabe**: `Animation` (an `play` übergeben, um es abzuspielen).

#### Beispiel: axis=IN kehrt die Drehung in einem 2D-Frame um

Ein goldener Pfeil dreht mit `Rotating` kontinuierlich um 180°, und `axis=IN` kehrt die Drehrichtung im 2D-Frame um.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write the title

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # signature label
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # gold arrow
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # fade in the label and the arrow
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # parameter "angle / axis=IN" (reverse turn in the 2D frame)
                          run_time=2.3, rate_func=linear))       # parameter "run_time / rate_func"
        win.play(Wait(1.6))   # hold to see the result
        win.close()   # close the RTM window
```

Was dieser Code tut: `Rotating` setzt das Objekt jeden Frame auf seinen Ausgangszustand zurück und dreht es dann um `rate_func(alpha)*angle`, sodass es „tatsächlich rotiert" und nicht durch Interpolation verzerrt; `linear` ist konstante Rate. Bei gleichem `angle=180*DEGREES` kehrt das Umschalten von `axis` vom Standard `OUT` auf `IN` die Drehrichtung im 2D-Frame um.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### Beispiel: about_edge klappt 90° mit der oberen Kante als Scharnier

Ein türkisfarbenes Dreieck klappt um 90° um seine obere Kante als Scharnier.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write the title

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # signature label
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # teal triangle
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # fade in the label and the triangle
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # parameter "about_edge=UP" (the top edge as a hinge)
                          run_time=2.5, rate_func=rush_into))       # parameter "run_time / rate_func"
        win.play(Wait(1.6))   # hold to see the result
        win.close()   # close the RTM window
```

Was dieser Code tut: `about_edge=UP` verwendet bei nicht angegebenem `about_point` die obere Kante der Bounding-Box als Drehpunkt — das Dreieck schwingt wie ein an seiner oberen Kante aufgehängtes Scharnier herum; `rate_func=rush_into` ist erst langsam und dann schnell und endet knackig.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

Nicht demonstriert: `Rotate`s `axis` / `about_edge` — bereits verdrahtet (fertiggestellt 2026-10-16, der Test `tests/test_gap_transform_motion.py` deckt die `axis=IN`-Umkehrdrehung, die `about_edge`-Drehpunktpriorität und den 3D-Rodrigues-Pfad für nicht-z-Achsen ab), aber diese Seite hat noch keinen eigenen Clip. `Rotating`s gleichnamige Parameter werden durch die beiden obigen Beispiele demonstriert.

---

Siehe auch: [Along Path und Homotopy](02-Bewegung-entlang-eines-Pfads-und-Homotopie-MoveAlongPath-Homotopy.md) · [Wait, Rate und Speed](../Warten-und-Rate/01-Warten-Rate-und-Geschwindigkeit-Wait-ChangeSpeed-Animation.md) · [Skalierung, Rotation und Streckung (Mobject-Methoden)](../../02-Mobject/04-Skalieren-Rotation-und-Strecken.md)
