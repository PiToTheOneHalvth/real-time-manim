# Kopieren, Ableiten und Zustand

Dieser Abschnitt behandelt das Kopieren von Objekten, das Umwandeln eines Objekts in ein anderes, das Speichern und Wiederherstellen von Zuständen sowie die Interpolations- und Ausrichtungsschnittstellen hinter `Transform`.

Von diesen Methoden geben – abgesehen von `copy` (die ein neues Objekt zurückgibt) und `generate_target` (die `self.target` zurückgibt) – alle self zurück und können verkettet werden.

## Parameter

### copy

```python
def copy() -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (keine Parameter) | — | — | eine tiefe Kopie (einschließlich aller Submobjects und Styles) |

> **Rückgabewert**: ein neues, unabhängiges Objekt. Die neue Kopie **erscheint nicht automatisch in der Szene** – füge sie mit `self.add(...)` von Hand hinzu oder übergib sie an eine Animation; spätere Änderungen am Original wirken sich nicht auf die Kopie aus.

#### Beispiel: eine tiefe Kopie lässt beide unabhängig

Ein blaues Quadrat wird in einen roten Zwilling kopiert, und das Original wird anschließend grün – der Zwilling bleibt rot, was beweist, dass die beiden vollständig unabhängig sind.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #das Original
        self.add(sq)   #zur Szene hinzufügen
        twin = sq.copy()   #tiefe Kopie: eine unabhängige Kopie, die nicht automatisch in die Szene gelangt
        twin.set_color(RED).shift(RIGHT * 2.0)   #die Kopie umfärben und wegbewegen: unabhängig vom Original
        self.add(twin)   #die Kopie zur Szene hinzufügen
        win.play(FadeIn(twin), run_time=1.0)   #die Kopie einblenden
        win.play(sq.animate.set_color(GREEN), run_time=1.0)   #das Original umfärben: die Kopie bewegt sich überhaupt nicht
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das blaue Quadrat auf der linken Seite `copy()`t zunächst einen Zwilling, der sofort rot umgefärbt und nach rechts bewegt wird, bevor er in die Szene gelangt (`copy` selbst gelangt nicht in die Szene).

Dann spielt das **Original** eine Animation zum Grünwerden ab – die Kopie auf der rechten Seite bewegt sich überhaupt nicht und bleibt rot. Das bedeutet „tiefe Kopie“: Scheitelpunkte, Farben und Submobjects sind alle unabhängig, sodass eine Änderung am einen das andere nie beeinflusst.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> Hinweis: `copy` ist eine **tiefe** Kopie, daher klont die Kopie auch alle Updater – denke also daran, vor der Verwendung `clear_updaters` aufzurufen.
>
> Für „zwei identische Kopien, die sich synchron ändern“ verwende eine Referenz / `VGroup`; verwende `copy` nur, wenn du unabhängige Änderungen brauchst.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | Zielform |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | behält die **eigene** Höhe/Breite/Tiefe bei (das Ziel wird proportional skaliert) |
| `match_center` | `bool` | `False` | behält die eigene Mittelposition bei (andernfalls übernimmt es auch die Position des Ziels) |
| `stretch` | `bool` | `False` | ignoriert die drei `match_*` und **streckt das Ziel entlang jeder der drei Dimensionen** auf die eigene Höhe/Breite/Tiefe (verzerrt) |

> **Rückgabewert**: self. `become` ändert die Form **sofort** – ein direkter Aufruf liefert keinen Übergang; nur mit `.animate` bekommst du eine Animation.

#### Beispiel: die Position von `become` und `stretch`

Ein Kreis `become`t zuerst direkt das Rechteck auf der rechten Seite (Form und Position gehen beide mit über); dann `become`t er mit `match_center=True, stretch=True` den kleinen Kreis auf der linken Seite – der kleine Kreis wird zu einer Ellipse von 3,0×1,4 gestreckt, während die Position unverändert bleibt.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #Kreis
        self.add(circ)   #zur Szene hinzufügen
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #das Zielrechteck liegt rechts
        win.play(circ.animate.become(rect), run_time=1.2)   #Form und Position werden beide zu denen des Ziels
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3,0, es ist nach rechts gewandert
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #der kleine Zielkreis liegt links
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=1.0)   #stretch zieht das Ziel auf die eigenen 3,0×1,4 (kleiner Kreis → Ellipse), match_center hält die Position fest
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3,0 1,4, Position unverändert
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Der erste `become(rect)` des orangen Kreises – Scheitelpunkte und Farbe werden alle gegen das violette Rechteck auf der rechten Seite ausgetauscht, und sogar die **Position** wandert mit über (Konsole `width=3.0`, der Mittelpunkt ist nach rechts gewandert).

Der zweite Aufruf kombiniert `match_center=True, stretch=True`: `stretch` streckt den kleinen Zielkreis entlang **seiner eigenen aktuellen 3,0×1,4** zu einer Ellipse, während `match_center` die Position an Ort und Stelle fixiert – so wird aus dem kleinen Zielkreis auf der linken Seite eine türkisfarbene Ellipse, die oben rechts sitzt.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> Hinweis: Mit `stretch=True` werden **alle drei Dimensionen** an die eigenen angeglichen, und die drei `match_*` wirken nicht mehr (im Quellcode überschreibt der `stretch`-Zweig sie schlichtweg); ohne `stretch` skaliert `match_*` das Ziel **proportional**.
>
> Ein direkter Aufruf von `become` ist ein sofortiger Sprung; für einen Übergang schreibe `animate.become(...)` oder `Transform`.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (beide nehmen keine Parameter) | — | — | Ersteres speichert Position/Größe/Farbe/Struktur in `self.saved_state`; Letzteres stellt mit `become(saved_state)` wieder her |

> **Rückgabewert**: self. Ein Aufruf von `restore` ohne vorheriges Speichern löst einen Fehler aus; du kannst `save_state` wiederholt aufrufen, um den Schnappschuss zu überschreiben.

#### Beispiel: Speichern und Wiederherstellen

Das Quadrat oben links ruft zuerst `save_state` auf, wird dann vergrößert, grün gefärbt und nach rechts bewegt, und `animate.restore()` bringt es vollständig zum gespeicherten Zustand zurück.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #blaues Quadrat
        self.add(sq)   #zur Szene hinzufügen
        sq.save_state()   #Position/Größe/Farbe/Struktur in saved_state speichern
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=1.3)   #vergrößern, grün färben, nach rechts bewegen
        win.play(sq.animate.restore(), run_time=1.2)   #zum Zustand zum Zeitpunkt des Speicherns zurückkehren
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das blaue Quadrat auf der linken Seite ruft zuerst `save_state()` für das gesamte Set auf – „Position, Größe, Farbe, Scheitelpunktstruktur“; dann wird es in einem Zug um das 1,8-fache skaliert, grün gefärbt und um 3 nach rechts bewegt (drei Änderungen, gestapelt auf derselben `animate`-Kette); schließlich spielt `sq.animate.restore()` die Wiederherstellungsanimation ab – Größe, Farbe und Position kehren alle zu dem Augenblick zurück, in dem gespeichert wurde. Das ist das Standardmuster „ausgehen und spielen, dann mit einem Klick nach Hause kommen“.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> Hinweis: `save_state` ist ein **referenzartiger Schnappschuss** (`become`-Semantik), daher werden auch strukturelle Änderungen wiederhergestellt; `restore()` ohne Schnappschuss löst direkt einen Fehler aus, also verlasse dich in einem bedingten Zweig nicht darauf. Mehrfache `save_state`-Aufrufe überschreiben den alten Schnappschuss; für mehrere Slots solltest du selbst mehrere Kopien aufbewahren.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` verwendet `deepcopy`; der Standard verwendet `copy()` |

> **Rückgabewert**: der `self.target`-Schnappschuss selbst (nicht self!). Kombiniere ihn mit einer `MoveToTarget`-Animation, um „das Objekt in diesen umzuwandeln“ – der Zielzustand kann alles ändern: Position, Größe, Farbe, Submobjects.

#### Beispiel: `generate_target` + `MoveToTarget`

Ein gelbes Quadrat erzeugt einen Ziel-Schnappschuss; der Schnappschuss wird nach rechts bewegt, vergrößert und umgefärbt, und `MoveToTarget` spielt die Animation ab, in der sich das Objekt in diesen verwandelt.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #gelbes Quadrat
        self.add(sq)   #zur Szene hinzufügen
        sq.generate_target(use_deepcopy=False)   #erzeugt den self.target-Schnappschuss (das Objekt selbst verschwindet nicht)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #die Zielform auf dem Schnappschuss anordnen
        win.play(MoveToTarget(sq), run_time=1.3)   #das Objekt zur Zielform animieren
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Nach `generate_target()` hält das gelbe Quadrat einen zusätzlichen `self.target`-Schnappschuss (das Objekt selbst ist weiterhin auf dem Bildschirm); nimm beliebige Änderungen direkt am **Schnappschuss** vor – verschiebe ihn um 3 nach rechts, skaliere ihn um das 1,6-fache, färbe ihn türkis; schließlich spielt `MoveToTarget(sq)` die Animation ab, in der das Objekt „in Richtung des Zielzustands übergeht“. Das ist intuitiver als `Transform(object, copy)`: Der Zielzustand ist einfach ein Schnappschuss, den du frei bearbeiten kannst.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> Hinweis: `generate_target` gibt `self.target` zurück, nicht self (eine direkte Zuweisung würde dein Objekt austauschen), also sei bei verketteten Schreibweisen vorsichtig. `use_deepcopy=True` geht weiter (einschließlich unveränderlicher Attribute); das standardmäßige `copy()` reicht normalerweise aus.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | Startzustand / Endzustand |
| `alpha` | `float` | — | 0 = Start, 1 = Ende |
| `*args` / `**kwargs` | `Any` | — | werden an das innere manim-Original weitergegeben; `path_func` (`straight_path()`, die `arc_path`-Familie) funktioniert weiterhin |

> **Rückgabewert**: self. Die Schicht unter `Transform`: Sie wandelt das Objekt **sofort** in den interpolierten Zustand der beiden Zustände bei `alpha` um. RTM benennt die Originalmethode in `compat.py` in `original_interpolate` um und umschließt sie: Nicht übereinstimmende Punktzahlen führen nun **automatisch** zu `align_points` (das `path_func`-Bogenverhalten des Originals bleibt unverändert).

#### Beispiel: einen interpolierten Zustand von Hand nehmen

Ein grünes Quadrat behält je eine Kopie seines Start- und Endzustands; `interpolate(s1, s2, 0.5)` nimmt den mittleren Zustand sofort, dann vergleicht `become(s2)` gegen das Ende.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=GREEN, side_length=1.2)   #grünes Quadrat
        self.add(sq)   #zur Szene hinzufügen
        win.play(Wait(0.9))   #den Startzustand sehen
        s1 = sq.copy()   #Startzustand
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #Endzustand
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #den interpolierten Zustand bei alpha=0,5 direkt nehmen (sofort)
        win.play(Wait(1.0))   #den mittleren Zustand sehen
        win.play(sq.animate.become(s2), run_time=0.9)   #dann zum Endzustand animieren, um zu vergleichen
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das grüne Quadrat in der Mitte der Leinwand pausiert zuerst 0,9 s (der Start), dann definieren zwei `copy`s den Start- und den Endzustand (um 2,5 nach rechts bewegt, um das 1,5-fache skaliert, um 45° gedreht); `interpolate(s1, s2, 0.5, straight_path())` platziert es **sofort** genau auf halbem Weg – Position/Größe/Winkel alle exakt im Mittelpunkt, dann hält es 1,0 s; schließlich animiert `animate.become(s2)` es zum Ende, wodurch der Positionsunterschied zwischen „mittlerem Zustand“ und „Endzustand“ leicht zu vergleichen ist.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> Hinweis:
>
> - `interpolate` ist eine **sofortige** Funktion (sie landet in einem einzigen Frame); für einen kontinuierlichen Übergang übergib sie an `Transform` / `MoveToTarget`, die sie einmal pro Frame aufrufen.
> - Eine Nichtübereinstimmung der Punktzahlen zwischen den dreien löst einen Fehler aus – rufe `align_points` auf, bevor du über Formen hinweg interpolierst (siehe unten).
> - `alpha` darf über 0–1 hinausgehen (Extrapolation), aber das ist im Allgemeinen nicht empfohlen.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Referenzobjekt |
| `dim` | `int` | — | nur `match_dim_size`: `0` Breite, `1` Höhe, `2` Tiefe |
| `**kwargs` | `Any` | — | werden an `rescale_to_fit` durchgereicht, etwa `stretch=True` |

> **Rückgabewert**: self. Standardmäßig skaliert es **proportional** auf dieselbe Größe wie die Referenz (`match_width` ändert Breite und Höhe gemeinsam); `stretch=True` passt nur diese eine Dimension an.

#### Beispiel: proportionale vs. gestreckte Anpassung

Ein graues Rechteck dient als Lineal: `match_width` des blauen Quadrats skaliert proportional auf dieselbe Breite (die Höhe folgt auf 2,6); `match_dim_size(ref, 1, stretch=True)` des roten Quadrats staucht nur die Höhe zur Anpassung.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #das Referenzrechteck
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #der proportionale Vergleich
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #der gestreckte Vergleich
        self.add(ref, m1, m2)   #zur Szene hinzufügen
        win.play(m1.animate.match_width(ref), run_time=1.0)   #proportional auf die Breite der Referenz skalieren
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2,6 2,6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=1.0)   #match_dim_size: dim=1, nur diese Dimension stauchen
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1,8 1,0
        m2.match_depth(ref)   #match_depth: bei flachen Objekten ein sicherer No-Op (alle Dimensionslängen sind 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #unverändert
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Ein graues Rechteck (2,6×1,0) dient als Lineal.

- `match_width(ref)` des blauen Quadrats skaliert **proportional** auf die Breite 2,6, sodass auch die Höhe 2,6 wird (Konsole `2.6 2.6`).
- `match_dim_size(ref, 1, stretch=True)` des roten Quadrats – `dim=1` bedeutet Höhe, und `stretch=True` staucht nur diese Dimension, wodurch aus dem 1,8-Quadrat ein flacher Balken von 1,8×1,0 wird.
- Schließlich ist `match_depth` bei flachen Objekten ein sicherer No-Op (die Breite bleibt unverändert).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> Hinweis: Diese Familie ist die Version von `rescale_to_fit`, bei der „jemand anderes als Lineal dient“ – `match_width` entspricht `rescale_to_fit(reference.width, 0)`. `match_width` / `match_height` sind standardmäßig proportional; um eine einzelne Dimension zu erzwingen, musst du ausdrücklich `stretch=True` übergeben.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Referenzobjekt |
| `dim` | `int` | — | nur `match_coord`: `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | an welchem Schlüsselpunkt des eigenen Objekts ausgerichtet wird (`DOWN` = an der Unterkante ausrichten) |
| `copy_submobjects` | `bool` | `True` | ein aus Gründen der Signaturkompatibilität beibehaltener Parameter |

> **Rückgabewert**: self. `match_coord` setzt die Schlüsselpunktkoordinate des eigenen Objekts entlang einer Dimension auf die der Referenz (`match_x` und Verwandte sind Zucker dafür); `match_points` **kopiert die Scheitelpunkte schlichtweg** (Form und Größe übernehmen beide die der Referenz); `align_points` gleicht nur die **Scheitelpunktanzahl** an (eine Voraussetzung für die `Transform`-Interpolation), ohne das sichtbare Erscheinungsbild zu ändern.

#### Beispiel: Koordinatenanpassung, Scheitelpunktkopie und Punktanzahlausrichtung

Ein grauer Kreis dient als Referenz: `match_x` des blauen Quadrats (x ausrichten), `match_coord(ref, 1, direction=DOWN)` des roten Quadrats (an der Unterkante ausrichten); `match_points(ref)` des kleinen Kreises macht ihn zum selben Kreis wie die Referenz, dann gibt `align_points` beide Punktanzahlen aus.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #der Referenzkreis
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #der x-Ausrichtungsvergleich
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #der y-Kanten-Ausrichtungsvergleich
        self.add(ref, m1, m2)   #zur Szene hinzufügen
        win.play(m1.animate.match_x(ref), run_time=1.0)   #match_x: x am Mittelpunkt der Referenz ausrichten
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=1.0)   #match_coord: dim=1, an der Unterkante ausrichten
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x ist gleich
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #der umzuformende Kreis
        win.play(FadeIn(mp), mp.animate.match_points(ref), run_time=1.0)   #fade in first, then copy the points -- don't let it pop in
        print("after match_points width =", round(mp.width, 2))   #1,6, passend zur Referenz
        mp.align_points(ref)   #align_points: die Scheitelpunktanzahlen angleichen (eine Voraussetzung für die Interpolation)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #beide gleich
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Der graue Kreis oben rechts dient als Referenz.

- `match_x(ref)` des blauen Quadrats verschiebt nur x, um ihn am Mittelpunkt des Kreises auszurichten (y bewegt sich nicht).
- `match_coord(ref, 1, direction=DOWN)` des roten Quadrats richtet y anhand des Schlüsselpunkts `DOWN` aus – seine **Unterkante** fluchtet mit dem unteren Rand des Kreises (die Konsole gibt die x/y-Werte beider Mittelpunkte zur Kontrolle aus).
- Der kleine Kreis oben links hat nur den halben Radius der Referenz, und `match_points(ref)` kopiert das **Scheitelpunkt-Array** der Referenz en bloc, sodass der kleine Kreis sofort derselbe Kreis wie die Referenz wird (Breite 1,6).
- `align_points(ref)` gleicht die Scheitelpunktanzahlen auf beiden Seiten an und gibt je 32 Punkte aus – genau das, was `Transform` vor der Interpolation über Formen hinweg tut.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> Hinweis:
>
> - `match_coord` richtet die Koordinate **einer Dimension** aus, nicht die gesamte Position.
> - `match_points` kopiert **alle Scheitelpunkte** (alles außerhalb der Farbstruktur), sodass ein Kreis exakt den Kreis des anderen übernimmt.
> - `align_points` garantiert nur übereinstimmende Punktanzahlen; das Erscheinungsbild kann dazwischen eine Füllungs-Nichtübereinstimmung aufblitzen lassen, daher wird es im Allgemeinen nur als Vorstufe für Animationen verwendet.

---

Siehe auch: [animate-Syntax](07-Die-.animate-Syntax.md) | [Updater](08-Updater-Methoden-auf-Mobject.md)
