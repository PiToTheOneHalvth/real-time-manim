# VMobject-Stile (2): Deckkraft, Sheen und Pfadbehandlung

Anknüpfend an [VMobject-Stile (1)](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md): die übrigen Stilmethoden von `VMobject` — Deckkraft, Sheen-Verläufe, Pfadglättung/-kürzung, Endkappenstile und so weiter. Jede Methode erhält ein Beispiel, und jedes Beispiel ändert alle **einstellbaren Parameter** dieser Methode einmal.

## Parameter

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `opacity` | `float` | erforderlich | 0 bis 1. **Akzeptiert** jede Zahl von 0 bis 1; sie ändert Füllung und Kontur gleichzeitig (das Beispiel vergleicht 0.25 / 0.6 / 1.0) |
| `family` | `bool` | `True` | ob auch Submobjects geändert werden sollen. Mit `True` werden der Container und seine Submobjects gemeinsam abgesenkt; mit `False` ändert sich nur der Container selbst, und die Submobjects behalten ihre eigene Deckkraft (das Beispiel vergleicht beide nebeneinander) |

#### Beispiel: drei Deckkraftstufen + die beiden Werte von `family`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— drei Deckkraftstufen: 0.25 / 0.6 / 1.0 (1.0, wenn nicht aufgerufen) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # der Parameter "opacity": Füllung und Kontur ändern sich gemeinsam
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # nacheinander zeichnen + Beschriftung

        # —— family: bei derselben VGroup ändert True auch die Submobjects, False nur den Container ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # der Parameter "family=True": Container und Submobjects werden gemeinsam abgesenkt
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # beide Submobjects blenden ab

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # der Parameter "family=False": nur der Container ändert sich
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # die Submobjects behalten ihre eigenen 0.9
        win.play(Wait(1.6))   # halten, um die beiden Gruppen zu vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: set_sheen / set_sheen_direction —— der Sheen-Verlauf =======
```

Was dieser Code tut: Die drei Quadrate in der ersten Reihe erhalten `opacity` 0.25 / 0.6 / 1.0, je weiter rechts, desto deckender.

Die beiden `VGroup`s darunter (ein Quadrat + ein Kreis) verwenden beide 0.3, und der einzige Unterschied ist `family`: links blendet `True` auch die Submobjects ab; rechts ändert `False` nur den Container selbst, und die beiden Submobjects behalten ihre eigenen 0.9, sehen also weiterhin deckend aus.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> Hinweis: `set_opacity` ändert Füllung und Kontur **gleichzeitig**, was es von `set_fill(BLUE, 0.3)` unterscheidet. Bei einem Blattobjekt macht `family` keinen sichtbaren Unterschied; nur bei einem Container (`VGroup`/`Text`) lassen sich die beiden Werte unterscheiden.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `factor` | `float` | erforderlich | Sheen-Stärke. 0 schaltet ihn aus (zurück zu einer flachen Farbe); 0.2 bis 1.5 ist der übliche Bereich; das Beispiel verwendet 0.0 / 0.6 / 1.5 |
| `direction` | `array-like \| None` | `None` | Verlaufsrichtung; wenn weggelassen, wird die vorhandene `sheen_direction` des Objekts wiederverwendet; das Beispiel verwendet `UP` / `RIGHT` je einmal |
| `family` | `bool` | `True` | ob es auf Submobjects angewendet werden soll |
| `set_sheen_direction(direction, family=True)` | Methode | — | nur die Richtung ändern und dabei den letzten `factor` für die Stärke wiederverwenden (das Beispiel ruft zuerst `set_sheen(1.0, UP)` auf und ändert dann die Richtung auf `DOWN`) |

#### Beispiel: drei Stärkestufen + zwei Richtungen + Richtungsänderung separat

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— drei Stufen von factor ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # die Parameter "factor / direction=UP"
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 schaltet ihn aus / 0.6 / 1.5

        # —— Richtung auf RIGHT geändert, sodass der Sheen von links nach rechts verläuft ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # der Parameter "direction=RIGHT"
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: nur die Richtung ändern, letzten factor für die Stärke wiederverwenden ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # zuerst UP verwenden
        sq3.set_sheen_direction(DOWN)   # dann nur die Richtung ändern (family ist standardmäßig True)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # halten, um die Verlaufsrichtung zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: make_smooth —— eine Polylinie in eine glatte Kurve verwandeln ======
```

Was dieser Code tut: Die drei blauen Quadrate oben unterscheiden sich nur in `factor` — 0 ist eine flache Farbe, 0.6 hat einen schwachen Glanzpunkt, und 1.5 wird fast zu einem Verlauf von Weiß nach Blau.

Die beiden unteren zeigen die Richtung separat: Das türkisfarbene Quadrat mit `direction=RIGHT` wird zu einem Verlauf von links nach rechts; das violette Quadrat ruft zuerst `set_sheen(1.0, UP)` auf und dreht die Richtung dann mit `set_sheen_direction(DOWN)` um, ohne die Stärke erneut zu übergeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> Hinweis: Der Sheen ist ein Verlauf der **Füllung**; die Kontur ist nicht beteiligt. `direction` gibt die Ausrichtung des Verlaufs an (der Glanzpunkt liegt am **entgegengesetzten** Ende), daher wirkt `UP` wie „oben hell, nach unten hin dunkel“. Auch benutzerdefinierte Verläufe mit mehreren Stützstellen können gezeichnet werden (die Engine nimmt die erste und letzte Stützstelle und führt einen nativen linearen Verlauf aus).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

Keine Parameter; direkt auf einem Objekt aufrufen. Es wandelt die Eckpunkte des aktuellen Pfads in glatte Anker um (entspricht `change_anchor_mode("smooth")`), um „eine Polylinie in eine Kurve zu verwandeln“.

#### Beispiel: dieselbe Polylinie, unverändert und geglättet, nebeneinander

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # die Eckpunkte der Polylinie
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # unverändert (mit Ecken)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # die zu glättende Kopie
        smoothed.make_smooth()   # Eckpunkte in glatte Anker umwandeln: Die Polylinie wird zur Kurve
        raw.shift(DOWN * 1.4)   # oben: unverändert
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # zuerst die Polylinie ansehen
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # dann derselbe Pfad nach der Glättung
        win.play(Wait(1.6))   # halten zum Vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: make_jagged —— eine glatte Kurve zurück in eine Polylinie verwandeln ===
```

Was dieser Code tut: Derselbe Satz von Eckpunkten wird zweimal gezeichnet — der graue Pfad behält seine Ecken, der grüne ruft `make_smooth()` auf. Die beiden Pfade werden nacheinander gezeichnet, und der grüne wölbt sich an jeder ursprünglichen Ecke zu Bögen: Das ist „eine Polylinie in eine Kurve verwandeln“; Anzahl und Position der Eckpunkte bleiben unverändert, nur der Ankermodus unterscheidet sich.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> Hinweis: `make_smooth()` ändert das Objekt **an Ort und Stelle** (es gibt `self` zurück, ist also verkettbar); um die ursprüngliche Polylinie zu behalten, verwendet man `poly.copy().make_smooth()`.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

Keine Parameter. Die Umkehrung von `make_smooth()`: Es wandelt glatte Anker wieder in Ecken um (entspricht `change_anchor_mode("jagged")`).

#### Beispiel: derselbe Kreis, unverändert und in seiner „Polylinien-Version“

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # ein Kreis ist von Haus aus glatt
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # glatte Anker zurück in Ecken umwandeln: Der Kreis wird zum Polygon
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # zuerst den Kreis ansehen
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # dann der „Polylinien-Kreis“ mit demselben Radius
        win.play(Wait(1.6))   # halten zum Vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: pointwise_become_partial —— einen Abschnitt entlang eines Pfads kürzen ===
```

Was dieser Code tut: Zwei Kreise mit demselben Radius; nachdem der rechte `make_jagged()` aufgerufen hat, wird sein Umriss zu einem Polygon (die Punktanzahl bleibt unverändert, und die Segmente gehen nicht mehr glatt ineinander über), was unmittelbar zeigt, dass es den Ankermodus auf demselben Satz von Punkten umschaltet, statt wirklich ein Polygon neu aufzubauen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> Hinweis: Nach `make_jagged` ist das Objekt weiterhin ein VMobject und weiterhin füllbar; nur sein Umriss ist keine Kurve mehr. Um die Kurve wiederherzustellen, ruft man erneut `make_smooth()` auf.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | erforderlich | das Quellobjekt (sein Pfad wird gelesen) |
| `a` | `float` | erforderlich | Startanteil 0 bis 1 (entlang des Pfads) |
| `b` | `float` | erforderlich | Endanteil 0 bis 1; `[0, 1]` ist der gesamte Pfad |

#### Beispiel: vier Viertelabschnitte + der gesamte Pfad

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— derselbe Kreis, jeweils einen [a, b]-Abschnitt viermal kürzen ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # die Parameter "a / b"
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # das Quellobjekt
            part = Circle(radius=0.9)   # das Objekt, das das gekürzte Ergebnis erhält
            part.pointwise_become_partial(src, a, b)   # die Parameter "vmobject / a / b"
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # vier Viertelbögen

        # —— [0, 1] ist der gesamte Pfad (dieselbe Länge wie beim Quellobjekt) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: der gesamte Pfad
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 6: get_stroke_width —— die aktuelle Konturbreite lesen =======
```

Was dieser Code tut: Ein Kreis mit demselben Radius dient als Quelle, und vier „Empfängerobjekte“ rufen jeweils `pointwise_become_partial(src, a, b)` auf, sodass jedes nur einen Viertelbogen erhält, mit seinem eigenen `[a, b]` in der Beschriftung. Das letzte, `[0, 1]`, erhält den gesamten Pfad mit einer Bogenlänge, die mit dem Quellobjekt identisch ist — dies ist die zugrunde liegende Methode hinter Effekten wie „nur einen Abschnitt zeigen“, etwa `ShowPassingFlash`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> Hinweis: `a > b` löst keinen Fehler aus, aber man erhält einen umgekehrten (leeren / rückwärts laufenden) Pfad; `a == b` degeneriert zu einem Punkt. Bei einem tatsächlichen Sweep-Effekt hält man üblicherweise `b - a` fest und verschiebt dieses Fenster entlang des Pfads.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` liest die aktuelle Konturbreite; `True` liest die Hintergrund-Konturbreite (0, wenn sie nie gesetzt wurde) |

Gibt einen `float` zurück.

#### Beispiel: Konturbreite lesen → ändern → erneut lesen

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # die anfängliche Konturbreite ist 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # die Anzeige ist 4.0

        ln.set_stroke(width=14)   # die Konturbreite ändern
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # die Linie wird dicker
        win.play(FadeIn(info), run_time=0.8)   # die Anzeige wird 14.0

        # —— background=True: liest die „Hintergrund-Konturbreite“ (standardmäßig 0 und 0, wenn sie nie gesetzt wurde) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # der Parameter "background=True"
        win.play(Wait(1.6))   # halten, um die Anzeigen zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 7: set_cap_style —— die drei Endkappenstile für Linien ============
```

Was dieser Code tut: Zuerst wird eine Linie mit `stroke_width=4` gezeichnet und die `get_stroke_width()`-Anzeige in die Beschriftung gesetzt (4.0); dann verdickt `set_stroke(width=14)` die Linie, und dieselbe Anzeige wird 14.0; die letzte Zeile zeigt die Anzeige für `background=True` — das ist der Kanal „Hintergrund-Kontur“, den dieses Objekt nie gesetzt hat, daher ist er 0.0.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> Hinweis: Die Anzeige entspricht genau dem Wert, den man bei der Konstruktion / in `set_stroke` angegeben hat (sie ändert sich nicht mit `scale()`); wenn man sie zum Ausgleich der Konturbreite verwendet, muss man daher selbst mit dem Skalierungsfaktor multiplizieren.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | erforderlich | der Endkappenstil der Linie. Akzeptierte Werte sind `CapStyleType.ROUND` (rund) / `BUTT` (flach, endet genau am Endpunkt) / `SQUARE` (quadratisch, ragt an beiden Enden um die halbe Konturbreite hinaus) / `AUTO` (folgt dem Standard der Kontur) |

#### Beispiel: drei Endkappenstile, nur auf einer dicken Linie sichtbar

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        from manim import CapStyleType   # die Enum der drei Endkappenstile
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # der Parameter "cap_style"
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # nur eine dicke Linie macht die Endkappen sichtbar
            ln.set_cap_style(style)   # der Parameter "cap_style=CapStyleType.%s" % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # die drei Endkappen erscheinen nacheinander
        win.play(Wait(1.6))   # halten zum Vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 8: change_anchor_mode —— die beiden Modi smooth / jagged ======
```

Was dieser Code tut: Drei Linien gleicher Länge und Dicke (`stroke_width=40`) werden von oben nach unten auf `ROUND` / `BUTT` / `SQUARE` gesetzt: Die runde Kappe wölbt sich an beiden Enden zu einem Halbkreis, die flache Kappe endet genau am Endpunkt, und die quadratische Kappe ragt an jeder Seite um die halbe Konturbreite hinaus (dadurch wirkt sie am längsten). Bei einer dünnen Linie sind diese drei kaum zu unterscheiden, daher braucht man eine dicke Linie, um sie zu demonstrieren.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> Hinweis: Es ist eine **Kontur**-Eigenschaft und betrifft nur die beiden Enden eines offenen Pfads; ein geschlossener Pfad (ein Kreis, ein Rechteck) hat keine Endpunkte, daher macht das Setzen keinen sichtbaren Unterschied.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mode` | `str` | erforderlich | akzeptiert nur die beiden Werte `"smooth"` (glatt) und `"jagged"` (Ecke), die genau der zugrunde liegende Schalter hinter `make_smooth`/`make_jagged` sind |

#### Beispiel: derselbe Satz von Eckpunkten im glatten Modus und im Eckenmodus

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # der Parameter mode="smooth"
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # der Parameter mode="jagged"
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # der glatte Modus
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # der Eckenmodus
        win.play(Wait(1.6))   # halten zum Vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 9: apply_function —— benutzerdefinierte Verformung und der Bezugspunkt ===
```

Was dieser Code tut: Derselbe Satz von Eckpunkten wird zweimal gezeichnet, einmal mit `change_anchor_mode("smooth")` und einmal mit `"jagged"`, die beiden Modi übereinander — der grüne ist an den Ecken gekrümmt, der orange hat harte Ecken; `make_smooth()` / `make_jagged()` sind lediglich Wrapper um diese beiden Werte.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> Hinweis: `mode` akzeptiert nur die beiden Zeichenketten `"smooth"`/`"jagged"` (das in frühen Dokumenten geschriebene `"corners"` ist falsch und löst `ValueError` aus).

### `VMobject.apply_function` (`about_point` / `about_edge` haben upstream keine Wirkung)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `callable` | erforderlich | eine Funktion, die einen Punkt nimmt und einen neuen Punkt zurückgibt; **akzeptiert** jede punktweise Abbildung (das Beispiel gibt vier an: eine Welle, eine Skalierung, eine Skalierung + Translation und ein Stauchen nur von y) |
| `about_point` | `array-like \| None` | `None` | **Nicht darauf verlassen**: Die `apply_function` von ManimCE 0.21 liest diesen Parameter nicht — ihn zu übergeben oder nicht, ergibt exakt dasselbe Ergebnis (im Test landen alle vier Varianten am selben Ort zentriert), während RTM um den Bezugspunkt transformiert, sodass **die beiden Engines unterschiedlich zeichnen**; deshalb demonstriert das Beispiel ihn nicht |
| `about_edge` | `array-like \| None` | `None` | wie oben (wird upstream ebenfalls ignoriert) |

#### Beispiel: vier punktweise Abbildungen

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— punktweise Verzerrung: eine Sinuswelle, die x ändert ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # der Parameter "function": x Punkt für Punkt ändern
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # der Parameter "function"
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # das Quadrat wird zu einer welligen Kante verzerrt

        # —— alles hochskalieren: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # der Parameter "function": eine gleichmäßige Skalierung
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # das ganze Quadrat wird größer

        # —— Skalierung + Translation: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # der Parameter "function": skalieren und dann alles nach oben verschieben
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # verkleinert und nach oben bewegt

        # —— nur eine Koordinate ändern: y stauchen ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # der Parameter "function": nur y stauchen
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # das Quadrat wird gestaucht
        win.play(Wait(1.6))   # halten zum Vergleichen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Jedem der vier Quadrate wird eine `function` gegeben.

- Die Sinuswelle verzerrt die vertikalen Kanten zu einer Welle;
- `p * 1.5` skaliert alles hoch;
- `p * 0.8 + UP * 0.4` verkleinert es und verschiebt es nach oben;
- `p * [1, 0.5, 1]` staucht nur y auf die Hälfte.

Alle vier schreiben die neuen Koordinaten Punkt für Punkt, sodass sich das Quadrat tatsächlich verformt (es ist keine Übersetzung des gesamten Objekts), und `function` muss drei Zahlen `[x, y, z]` zurückgeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> Hinweis: `function` erhält **absolute Koordinaten** (keine Koordinaten relativ zum Objektmittelpunkt), daher schiebt `p * 1.5` das Objekt vom Ursprung weg — um es an Ort und Stelle zu skalieren, muss man selbst `center + (p - center) * 1.5` schreiben (zuerst `center` berechnen und in einer Variablen speichern).

---

Siehe auch: [VMobject-Stile (1)](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md) · [Grundformen](01-Grundformen-1-Bögen-Kreise-und-Punkte.md) · [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md)
