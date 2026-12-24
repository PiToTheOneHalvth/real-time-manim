# Positionierung

Platzieren Sie ein Objekt dort, wo Sie es im Frame haben möchten: verschieben, ausrichten, an eine Kante andocken, an eine Ecke andocken. Alle unten aufgeführten Methoden geben `self` zurück und lassen sich verketten.

## Parameter

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / Koordinaten-Tupel | — | Verschiebungsvektor(en). **Akzeptiert** Kombinationen von Vektorkonstanten wie `RIGHT * 2`, `UP + LEFT`; **nimmt mehrere entgegen**, die intern zu einer Bewegung summiert werden |

> **Rückgabe**: `self`. Wirkt auf sich selbst und alle Kinder (was sich tatsächlich bewegt, ist die Menge der Vertices in `family_members_with_points()`). Dies ist die grundlegendste Platzierungsmethode; `next_to` / `to_edge` und die übrigen laufen letztlich darauf hinaus.

#### Beispiel: `shift` mit einem Vektor und mit mehreren

Das Quadrat bewegt sich zunächst entlang eines Vektors nach rechts, erhält dann zwei Vektoren auf einmal (intern summiert zu einer Bewegung um 4 nach links und 1,2 nach oben) und wird schließlich ohne `animate` in einem Schritt sofort verschoben.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # blaues Quadrat
        self.add(sq)   # zur Szene hinzufügen
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   # entlang eines Vektors verschieben: 2 nach rechts
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=1.2)   # mehrere Vektoren: intern summiert, Bewegung 4 nach links und 1,2 nach oben
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # ohne "animate" erfolgt die Bewegung sofort: 2,4 nach unten + 1,2 nach rechts
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Ein blaues Quadrat gleitet zunächst sanft entlang `RIGHT * 2` nach rechts; dann übergibt `shift(UP * 1.2, LEFT * 4.0)` zwei Vektoren auf einmal und addiert sie intern (entspricht `LEFT * 4 + UP * 1.2`), bevor es sich bewegt; der letzte Schritt hat kein `.animate`, eine sofortige direkte Verschiebung. Jeder Schritt beginnt dort, wo der vorige endete — `shift` ist eine relative Bewegung, daher summieren sich wiederholte Aufrufe.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> Hinweis: `shift` ist ein **relativer** Betrag: `shift(RIGHT * 2)` bedeutet „noch 2 weiter nach rechts“, nicht „zu x=2“; für absolute Koordinaten verwenden Sie `move_to` oder `set_x` / `set_y`. Mehrere Vektorargumente entsprechen einem Vektor `a + b`; wählen Sie die Variante, die sich besser liest.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point_or_mobject` | Punktkoordinaten / `Mobject` | — | Zielpunkt. **Akzeptiert** Koordinaten wie `[2, 1, 0]`, `RIGHT * 2` oder ein anderes Objekt (verwendet dessen kritischen Punkt) |
| `aligned_edge` | Vektor | `ORIGIN` | welcher **eigene** kritische Punkt ausgerichtet wird: `ORIGIN`=Mitte, `UR`=obere rechte Ecke, `UP`=Mittelpunkt der oberen Kante, … |
| `coor_mask` | Vektor | `[1, 1, 1]` | nur Achsen, deren Maske 1 ist, werden wirksam. **Akzeptiert** Dinge wie `np.array([1, 0, 0])` (nur x ausrichten) |

> **Rückgabe**: `self`. Der allgemeine Einstieg für „an etwas ausrichten“: Der kritische Punkt an `aligned_edge` von self wird zum Zielpunkt bewegt, anschließend werden mit `coor_mask` die Achsen herausgefiltert, die nicht bewegt werden sollen.

#### Beispiel: drei Arten der Ausrichtung mit `move_to`

Das Quadrat visiert einen Zielpunkt oben links an: zuerst die Standardausrichtung Mitte-zu-Mitte, dann das Ausrichten seiner oberen rechten Ecke auf einen oben rechts gelegenen Zielpunkt und schließlich `coor_mask`, das nur x ausrichtet, während y unverändert bleibt.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        dot = Dot(color=YELLOW, radius=0.12)   # Zielpunkt
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # den Zielpunkt oben links platzieren
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # das zu bewegende Quadrat
        self.add(dot, sq)   # beide zur Szene hinzufügen
        win.play(sq.animate.move_to(dot), run_time=1.2)   # Standard: Mitte-zu-Mitte
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=1.2)   # die eigene obere rechte Ecke am Zielpunkt ausrichten
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=1.2)   # nur x ausrichten, y bleibt unverändert
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Ein kleiner gelber Punkt wird oben links im Frame als Ziel platziert, und das rote Quadrat bewegt sich in drei Schritten. Der erste, `move_to(dot)`, fügt nichts hinzu, sodass die **Mitte** des Quadrats zum Zielpunkt wandert; der zweite, `aligned_edge=UR`, richtet stattdessen die **obere rechte Ecke** des Quadrats an einem oben rechts gelegenen Zielpunkt aus, sodass das Quadrat links unten vom Zielpunkt sitzt; der dritte, `coor_mask=np.array([1, 0, 0])`, maskiert die y-Achse, sodass sich das Quadrat, obwohl der Zielpunkt darunter liegt, nur in x bewegt und seine Höhe behält.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> Hinweis: `aligned_edge` verwendet den **eigenen** kritischen Punkt (`UR` = die eigene obere rechte Ecke auf das Ziel setzen), und nur wenn ein `Mobject` übergeben wird, wird der kritische Punkt des anderen Objekts verwendet. `coor_mask` ist eine achsenweise Multiplikatormaske; `[1, 0, 0]` bedeutet „nur x“, praktisch für Effekte wie „x folgt, y bleibt unverändert“.

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / Punktkoordinaten | — | die Referenz. **Akzeptiert** ein anderes Objekt oder einen Punkt |
| `direction` | Vektor | `RIGHT` | auf welcher Seite der Referenz es sitzen soll. **Akzeptiert** `UP` / `DOWN` / `LEFT` / `RIGHT` sowie diagonale Richtungen |
| `buff` | `float` | `0.25` | der Abstand zwischen beiden |
| `aligned_edge` | Vektor | `ORIGIN` | welcher eigene kritische Punkt zum Ansetzen verwendet wird. Abgeglichen werden „der kritische Punkt `aligned_edge+direction` der Referenz“ gegen „der eigene kritische Punkt `aligned_edge-direction`“ — z. B. setzt `aligned_edge=DOWN` + `direction=RIGHT` die eigene untere linke Ecke an die untere rechte Ecke der Referenz (untere Kanten bündig) |
| `submobject_to_align` | `Mobject` oder `None` | `None` | benennt eines der **eigenen** Kinder, an dem ausgerichtet wird; das Elternteil verschiebt sich als Ganzes |
| `index_of_submobject_to_align` | `int` oder `None` | `None` | richtet nach Index am „eigenen i-ten Kind“ aus; wenn die Referenz ein `Mobject` ist, wird **ebenfalls** deren i-tes Kind als Ziel genommen |
| `coor_mask` | Vektor | `[1, 1, 1]` | nur Achsen, deren Maske 1 ist, werden wirksam |

> **Rückgabe**: `self`. Die gebräuchlichste Methode für Beschriftungen und Layout: Intern berechnet sie die Verschiebung als „kritischer Punkt der Referenz - eigener kritischer Punkt + buff×direction“ und übergibt sie an `shift`.

#### Beispiel: Richtung, Abstand und Ausrichtung mit `next_to`

Ein blaues Quadrat sitzt in der Mitte, und jede Seite demonstriert eine Art der Ausrichtung: Der rechte Nachbar erhält `buff=0.3` (vertikal zentriert), der obere Nachbar `direction=UP` (horizontal zentriert), und ein weiterer rechter Nachbar verwendet `aligned_edge=DOWN`, um die Ausrichtung an der unteren Kante zu zeigen. Die Gruppe links verwendet `submobject_to_align`, um an ihrem zweiten Kind anzusetzen; unten wird `index_of_submobject_to_align` demonstriert, wobei auf beiden Seiten ein Kind mit demselben Index genommen wird.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # die Referenz
        self.add(box)   # zur Szene hinzufügen
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff: rechts vertikal zentriert
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: oben horizontal zentriert
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: untere Kanten bündig, nicht vertikal zentriert
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # zwei kleine Quadrate als eine Gruppe
        duo.arrange(DOWN, buff=0.2)   # vertikal stapeln
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # an seinem eigenen zweiten Kind ansetzen
        self.add(right, up, low, duo)   # die vier Nachbarn zur Szene hinzufügen
        win.play(FadeIn(right), FadeIn(up), run_time=1.0)   # rechten und oberen Nachbarn einblenden
        win.play(FadeIn(low), FadeIn(duo), run_time=1.0)   # den unten ausgerichteten und die linke Gruppe einblenden
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # Referenzgruppe: zwei Kinder
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # unten platzieren
        self.add(ref)   # zur Szene hinzufügen
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # zweiteilige Markierung
        tag.arrange(RIGHT, buff=0.1)   # in einer Reihe anordnen
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # sowohl self als auch die Referenz richten sich am 2. Kind aus
        self.add(tag)   # zur Szene hinzufügen
        win.play(FadeIn(ref), FadeIn(tag), run_time=1.0)   # Referenzgruppe und Markierung einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Ein blaues Quadrat kommt als Referenz in die Mitte, und ringsum werden die Parameter von `next_to` demonstriert.

- Das rote Quadrat rechts erhält nur `direction` und `buff` und ist vertikal zur Referenz zentriert.
- Das grüne Quadrat oben hat `direction=UP` und ist horizontal zentriert.
- Das orange Quadrat dockt ebenfalls rechts an, erhält aber `aligned_edge=DOWN`, sodass seine **untere Kante** an der Referenz ausgerichtet wird, statt vertikal zentriert zu sein.
- Die linke Gruppe aus zwei kleinen Quadraten verwendet `submobject_to_align=duo[1]`, setzt am **zweiten Kind** an, und die gesamte Gruppe verschiebt sich entsprechend nach links.

Die Referenzgruppe unten hat zwei Kinder, und `index_of_submobject_to_align=1` sorgt dafür, dass sowohl die Markierungsgruppe als auch die Referenz ihr 2. Kind für den Abgleich nehmen, sodass die gelb-weiße Markierung direkt über der rechten Hälfte der Referenzgruppe sitzt.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> Hinweis:
>
> - `aligned_edge` ist nicht so einfach wie „welche Ecke von self setzt an“ — tatsächlich abgeglichen werden der `aligned_edge+direction`-Punkt der Referenz und der `aligned_edge-direction`-Punkt von self, die Richtung spielt also mit; rechnen Sie diese Formel durch, bevor Sie sie schreiben, sonst stimmt das Ergebnis nicht.
> - `submobject_to_align` hat Vorrang vor `index_of_submobject_to_align`.
> - `index_of_submobject_to_align` verwendet auf self und der Referenz den **gleichen Index**, daher wird bei unterschiedlicher Kinderanzahl leicht der falsche Platz gewählt.
> - `buff` ist der Abstand entlang `direction`; ist die Richtung diagonal, wird der Abstand ebenfalls entlang der Diagonalen gemessen.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `edge` | Vektor | `LEFT` | **nur** `UP` / `DOWN` / `LEFT` / `RIGHT` werden akzeptiert |
| `corner` | Vektor | `DL` | **nur** `UL` / `UR` / `DL` / `DR` werden akzeptiert |
| `buff` | `float` | `0.5` | Randabstand zur Kante/Ecke |

> **Rückgabe**: `self`. `to_edge` ändert nur die Koordinate der Achse der jeweiligen Kante und lässt die andere Achse unangetastet (intern ist es `align_on_border`, siehe [02b-Positionierung-fortgeschritten](02b-Positionierung-fortgeschritten.md)).

#### Beispiel: Andocken an Kanten und Ecken mit `to_edge` / `to_corner`

Vier kleine Quadrate docken an der oberen, der unteren und der linken Kante sowie an der oberen rechten Ecke an; das links andockende wird zuvor um 1,2 angehoben, um zu prüfen, dass seine y-Koordinate nicht verändert wird.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("to_edge / to_corner", font_size=26, color=YELLOW)
        title.to_corner(UL, buff=0.15)   # top-left title, clear of the top square and frame
        win.play(Write(title), run_time=1.0)
        frame = ScreenRectangle(height=6.8, color=GREY)   # ein Hinweis auf den Frame-Rand
        self.add(frame)   # zur Szene hinzufügen
        top = Square(color=RED, side_length=0.9)   # das Quadrat an der oberen Kante
        bottom = Square(color=BLUE, side_length=0.9)   # das Quadrat an der unteren Kante
        side = Square(color=GREEN, side_length=0.9)   # das Quadrat an der linken Kante
        corner = Square(color=YELLOW, side_length=0.9)   # das Quadrat an der oberen rechten Ecke
        top.to_edge(UP, buff=0.3)   # an der oberen Kante andocken, Randabstand 0,3
        bottom.to_edge(DOWN, buff=0.3)   # an der unteren Kante andocken
        side.shift(UP * 1.2)   # zunächst etwas anheben
        side.to_edge(LEFT, buff=0.3)   # an der linken Kante andocken: die y-Koordinate bleibt unberührt
        corner.to_corner(UR, buff=0.5)   # an der oberen rechten Ecke andocken, Randabstand 0,5
        l_top = Text("top: to_edge(UP, buff=0.3)", font_size=20, color=RED).next_to(top, DOWN, buff=0.2)
        l_bottom = Text("bottom: to_edge(DOWN, buff=0.3)", font_size=20, color=BLUE).next_to(bottom, UP, buff=0.2)
        l_side = Text("left: to_edge(LEFT, buff=0.3)", font_size=20, color=GREEN).next_to(side, RIGHT, buff=0.25)
        l_corner = Text("top-right: to_corner(UR, buff=0.5)", font_size=20, color=YELLOW).next_to(corner, LEFT, buff=0.25)
        self.add(top, bottom, side, corner)   # alle zur Szene hinzufügen
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner),
                 FadeIn(l_top), FadeIn(l_bottom), FadeIn(l_side), FadeIn(l_corner), run_time=1.2)   # fade in the four squares with their labels
        win.play(Wait(2.2))
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird oben links ein Titel mit `to_edge / to_corner` geschrieben (Schriftgröße 26, oberhalb des Frames, damit er nie den Rand kreuzt); dann deutet ein graues `ScreenRectangle` den Frame-Rand an (woran die Quadrate tatsächlich andocken, ist der Rand des gesamten Frames, nicht dieses Kästchen), und die vier kleinen Quadrate nehmen ihre Plätze ein — rot an der oberen Kante, blau an der unteren Kante, grün an der linken Kante, gelb an der oberen rechten Ecke, jeweils mit dem Aufruf direkt daneben (`to_edge(UP/DOWN/LEFT, buff=0.3)`, `to_corner(UR, buff=0.5)`), damit Sie nicht raten müssen, was die vier farbigen Blöcke zeigen; das grüne wird **zuerst um 1,2 angehoben** und dann mit `to_edge(LEFT)` behandelt, und Sie sehen, dass es seine angehobene Höhe nach dem Andocken links behält, was beweist, dass `to_edge` nur die Achse der Kante bewegt.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> Hinweis: Kanten-Andocken bezieht sich auf den **Frame** (Frame-Breite/-Höhe von `config`), nicht auf einen Sucher wie `self.camera.frame` — wenn eine MovingCamera die Aufnahme verschiebt, sind kantenangedockte Objekte an den Bildschirm in Weltkoordinaten geheftet und können den Frame verlassen, während sich die Kamera bewegt. Für einen Effekt „an den Bildschirm geheftet“ müssen Sie sie am Kamera-Frame befestigen (siehe [01-MovingCameraScene-Kamera-Schwenk-und-Zoom](../01-Szenen-und-Kameras/Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md)).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (`center` nimmt keine Argumente) | — | — | verschiebt die Mitte zum Ursprung `(0, 0, 0)` |
| `mobject_or_point` | `Mobject` / Punktkoordinaten | — | Ausrichtungsziel |
| `direction` | Vektor | `ORIGIN` | nur die Achsen der **von null verschiedenen Komponenten** dieser Richtung werden angepasst: `UP`/`DOWN` richten y aus, `LEFT`/`RIGHT` richten x aus, `ORIGIN` bringt vollständig zur Deckung |

> **Rückgabe**: `self`. `align_to` bedeutet „bündig entlang der angegebenen Richtung“: `mob1.align_to(mob2, UP)` bringt ihre oberen Kanten bündig, wobei nur die y-Achse bewegt wird.

#### Beispiel: erneutes Zentrieren mit `center` und Bündigstellen mit `align_to`

Das blaue Quadrat kehrt von oben links zum Ursprung zurück; das gelbe Quadrat wird über `align_to(big, UP)` bündig mit der oberen Kante des großen roten Quadrats, wobei seine x-Koordinate unverändert bleibt.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # blaues Quadrat
        sq.shift(LEFT * 3.2 + UP * 1.4)   # zunächst nach oben links bewegen
        self.add(sq)   # zur Szene hinzufügen
        win.play(sq.animate.center(), run_time=1.2)   # center: zurück zum Ursprung (0, 0, 0)
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # das große Referenzquadrat
        big.shift(RIGHT * 3.2)   # rechts platzieren
        small = Square(color=YELLOW, side_length=1.0)   # das auszurichtende kleine Quadrat
        small.shift(RIGHT * 3.2 + UP * 1.8)   # zunächst etwas höher platzieren
        self.add(big, small)   # zur Szene hinzufügen
        win.play(small.animate.align_to(big, UP), run_time=1.2)   # align_to: obere Kanten bündig, x unverändert
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird das blaue Quadrat nach oben links bewegt, dann wird `center()` abgespielt, um es zurück in die Mitte des Frames zu schicken — wo auch immer es war, `center` nullt es in einem Schritt. Das große rote Quadrat und das kleine gelbe Quadrat rechts starten auf unterschiedlichen Höhen, und `align_to(big, UP)` passt nur das y des kleinen Quadrats an, sodass es bündig mit der oberen Kante des großen Quadrats ist, während x völlig unangetastet bleibt; das ist der Unterschied zwischen `align_to` und `move_to`: Es werden nur die Achsen bewegt, die in `direction` von null verschieden sind.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> Hinweis: `center()` bedeutet **die Mitte des Frames**, nicht „sein eigener Mittelpunkt“ — der eigene Mittelpunkt eines Objekts ist immer sein eigener Mittelpunkt und muss nicht bewegt werden. Um mehrere Achsen mit `align_to` auszurichten, übergeben Sie eine diagonale Richtung, z. B. richtet `align_to(other, UR)` sowohl x als auch y an der oberen rechten Ecke bündig aus.

---

Siehe auch: [Positionierung (fortgeschritten)](02b-Positionierung-fortgeschritten.md) · [Messung](03-Messung-Größen-und-Positionen-lesen.md)
