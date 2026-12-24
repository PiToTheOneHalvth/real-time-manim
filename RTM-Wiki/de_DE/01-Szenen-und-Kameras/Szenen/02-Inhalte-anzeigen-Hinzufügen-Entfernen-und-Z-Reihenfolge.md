# Inhalte anzeigen: Hinzufügen/Entfernen und Z-Reihenfolge

Objekte auf den Bildschirm bringen, wieder entfernen und ihre Verdeckungsreihenfolge anpassen. RTM zeichnet jeden Frame in der Reihenfolge von `scene.mobjects`, das heißt: Die Hinzufüge-Reihenfolge ist die Zeichenreihenfolge – früher hinzugefügte Objekte liegen unten, später hinzugefügte überdecken sie. Die Vordergrundliste (`foreground_mobjects`) wird immer obenauf gezeichnet.

## Parameter

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | die Objekte, die auf den Bildschirm gebracht werden sollen; Sie können mehrere auf einmal übergeben. **akzeptiert** jedes `Mobject`; wird in Hinzufüge-Reihenfolge von hinten nach vorne gezeichnet (frühere unten) und gibt die `Scene` selbst zurück, um Verkettung zu ermöglichen. Ein Objekt, das bereits in der Szene ist und erneut `add`ed wird, wird nach oben verschoben |

#### Beispiel: `Scene.add`

Drei nacheinander hinzugefügte Formen, sodass auf einen Blick erkennbar ist, was was überdeckt; ein durch eine Animation neu hinzugefügtes Objekt (das kleine grüne Quadrat) landet direkt oben.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        back = Square(color=BLUE, side_length=2.5)   #das zuerst hinzugefügte Quadrat
        mid = Circle(color=RED, radius=1.6)   #der zweite hinzugefügte Kreis
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #das dritte hinzugefügte Dreieck
        self.add(back)   #früher hinzugefügte Objekte werden unten gezeichnet
        self.add(mid, top)   #später hinzugefügte überdecken sie; mehrere lassen sich auf einmal übergeben
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #der zuletzt hinzugefügte Text liegt oben
        win.play(Wait(1.0))   #1.0 s halten, um zu sehen, was was überdeckt
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=1.0)   #ein durch eine Animation neu hinzugefügtes Objekt landet direkt oben
        win.play(Wait(1.6))   #weitere 1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Er fügt zuerst ein blaues Quadrat hinzu, dann einen roten Kreis, dann ein gelbes Dreieck und schließlich eine Titelzeile. Da in Hinzufüge-Reihenfolge von unten nach oben gezeichnet wird, überdeckt der Kreis das Quadrat, das Dreieck den Kreis und der Titel alle Formen.

Anschließend spielt `FadeIn` ein kleines grünes Quadrat ein; es zählt als „ein durch eine Animation neu hinzugefügtes Objekt“ und landet ebenso direkt oben. Der gesamte Ablauf enthält keinen einzigen Aufruf zur Z-Reihenfolge – alles beruht auf der `add`-Reihenfolge.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> Hinweis: Auch das Hinzufügen eines Objekts über eine Animation folgt dieser Regel: Ist das `x` in `win.play(FadeIn(x))` nicht in der Szene, wird es registriert und an das Ende der Liste angehängt (also nach oben); ein Objekt, das bereits in der Szene ist (auch ein Kind einer `Group`), wird nicht neu sortiert, sondern bleibt an seinem Platz.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | die Objekte, die vom Bildschirm genommen werden sollen; Sie können mehrere auf einmal übergeben; gibt die `Scene` selbst zurück. Es behandelt auch Kindobjekte: Wird ein Kind aus einer `Group` entfernt, wird die Gruppe „aufgelöst“ und die verbleibenden Mitglieder bleiben als Objekte auf oberster Ebene erhalten |

#### Beispiel: `Scene.remove`

Der Kreis überdeckt das Quadrat; wird der Kreis mit `remove` entfernt, kommt das darunterliegende Quadrat zum Vorschein.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        back = Square(color=BLUE, side_length=2.5)   #das verdeckte Quadrat
        front = Circle(color=RED, radius=1.6)   #der Kreis obenauf
        self.add(back, front)   #den Kreis, der das Quadrat überdeckt, auf den Bildschirm bringen
        win.play(Wait(1.0))   #zuerst deutlich sehen, dass „der Kreis das Quadrat überdeckt“
        self.remove(front)   #den Kreis vom Bildschirm nehmen und das darunterliegende Quadrat freilegen
        win.play(Wait(1.6))   #weitere 1.6 s warten, um den Effekt zu sehen
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst werden Quadrat und Kreis in die Szene gesetzt (der Kreis später hinzugefügt und überdeckt das Quadrat) und 1.0 Sekunden gewartet, damit die Verdeckung sichtbar wird; dann nimmt `remove` den Kreis vom Bildschirm – das verdeckte blaue Quadrat wird sofort vollständig sichtbar – und es wird noch einmal 1.6 Sekunden gewartet, um abzuschließen.

`remove` wirkt sofort und benötigt keine Animation.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> Hinweis: Das an `remove` übergebene Objekt muss in der Szene sein (andernfalls passiert nichts). RTM nutzt intern denselben Einstiegspunkt: „Verschwinde“-Animationen wie `Uncreate` oder `FadeOut` rufen beim Abschluss `scene.remove` auf, um das Objekt zu entfernen.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (keine Parameter) | — | — | alles mit einem Schritt vom Bildschirm: leert sowohl die Liste `mobjects` als auch `foreground_mobjects`. Gibt die `Scene` selbst zurück. Wird oft für Szenenwechsel im Stil eines „Seitenumbruchs“ verwendet |

#### Beispiel: `Scene.clear`

Nach dem Leeren des Bildschirms wird ein neuer Titel gesetzt – wie beim Umblättern einer Seite.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #ein Quadrat aufstellen
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #einen Kreis aufstellen
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #einen Titel hinzufügen
        win.play(Wait(1.0))   #zuerst sehen, was auf dem Bildschirm ist
        self.clear()   #mit einem Schritt leeren: sowohl mobjects als auch foreground_mobjects verschwinden vom Bildschirm
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #einen neuen Titel aufstellen
        win.play(Wait(1.6))   #nur der neue Titel bleibt auf dem Bildschirm
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst werden ein Quadrat, ein Kreis und ein gelber Titel aufgestellt und 1.0 Sekunden gewartet, um den Inhalt zu sehen; dann nimmt `clear()` alles auf einmal vom Bildschirm (inklusive Leeren der Vordergrundliste), stellt einen neuen grünen Titel auf und wartet 1.6 Sekunden – der Bildschirm wechselt von „drei Objekten“ zu „einem Titel“, also ein Seitenumbruch.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> Hinweis: `clear()` nimmt die Objekte nur aus der Szene, es zerstört die Objekte selbst nicht; um sie wieder zu verwenden, genügt ein erneutes `add`. Es leert auch `foreground_mobjects`, daher muss der Vordergrund nach dem Leeren neu registriert werden.

### Anpassung der Z-Reihenfolge: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | die Objekte, deren Z-Reihenfolge angepasst werden soll. `bring_to_front` fügt sie erneut mit `add` oben ein; `bring_to_back` verschiebt sie nach unten; beide geben die `Scene` selbst zurück |
| `*to_remove` / `mobject` | `Mobject` | — | die Objekte, die als Vordergrund registriert/deregistriert werden sollen. Vordergrundobjekte werden immer obenauf gezeichnet (auch wenn später andere Objekte hinzugefügt werden oder Animationsobjekte kommen und gehen); gut geeignet für Titel, Legenden und Rahmen von Lupen-Frames |

#### Beispiel: Anpassung der Z-Reihenfolge

Ein Quadrat wechselt die Ebene und ein großer Kreis zieht unterhalb des Titels über die Demo-Beschriftung `front`: Zuerst ändert sich mit `bring_to_front` / `bring_to_back` sichtbar, „wer obenauf liegt“, dann ist zu sehen, wie die Beschriftung, sobald sie als Vordergrund registriert ist, den großen Kreis überdeckt und, sobald sie deregistriert ist, wieder von ihm überdeckt wird; der Seitentitel `z-order` bleibt oben und wird nie vom Kreis verdeckt.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #die Obenauf-Regel sortiert Objekte innerhalb von win.play neu, daher zuerst verbinden
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6 + DOWN * 0.25)   #the blue square added first (moved down to leave room above)
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6 + DOWN * 0.25)   #the red square added later, covering the blue
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #page title stays at the top, never covered by the circle
        self.add(blue, red)   #rot oben, blau unten
        win.play(Wait(1.0))
        self.bring_to_front(blue)   #das blaue Quadrat nach oben verschieben
        win.play(Wait(1.0))
        self.bring_to_back(blue)   #das blaue Quadrat wieder nach unten schieben
        win.play(Wait(1.0))
        self.add(title)   #the title stays fixed at the top, separate from the demo area below
        tag = Text("front", font_size=28, color=YELLOW).move_to(UP * 1.95)   #demo label swept by the circle (below the title)
        self.add(tag)   #put the tag on screen as an ordinary object first
        sweep = Circle(color=GREEN, radius=0.95, fill_opacity=1).shift(LEFT * 8.5 + UP * 1.95)   #solid green circle: sweeps below the title and never covers it
        self.add(sweep)   #the circle added later, covering the tag
        win.play(sweep.animate.shift(RIGHT * 8.5), run_time=1.5)   #the circle sweeps across and covers the tag
        self.add_foreground_mobject(tag)   #register the tag as foreground: it floats straight to the top
        win.play(Wait(1.0))   #hold 1.0s: the tag covers the circle
        self.remove_foreground_mobject(tag)   #unregister the foreground; but the tag was already moved to the end of the list by add, so it is still on top
        self.bring_to_back(tag)   #to get back down you still have to push it back yourself
        win.play(Wait(1.6))   #hold 1.6s: the tag is covered by the circle again
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Zwei sich überlappende Quadrate; `bring_to_front(blue)` lässt das blaue Quadrat das rote überdecken, und `bring_to_back(blue)` schiebt es wieder unter das rote – die Verdeckungsverhältnisse kippen entsprechend.

Danach zieht ein voll gefüllter grüner Kreis unterhalb des Titels (ohne ihn zu berühren) von links nach rechts und überdeckt die kleine Beschriftung `front`; in diesem Moment registriert `add_foreground_mobject(tag)` die Beschriftung als Vordergrund, und sie schwebt sofort über dem grünen Kreis. Schließlich deregistriert `remove_foreground_mobject(tag)` den Vordergrund und `bring_to_back(tag)` schiebt sie wieder nach unten, sodass die Beschriftung erneut vom grünen Kreis überdeckt wird. Der Titel `z-order` oben bleibt die ganze Zeit frei sichtbar.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> Hinweis: zwei Stolperfallen.
>
> ① `add_foreground_mobject` fügt das Objekt intern erneut mit `add` hinzu (die Vordergrundregel von `Scene.add` verschiebt es dabei ans Ende der Liste), daher wandert es oft „nebenbei“ nach oben; `remove_foreground_mobject` **verlässt nur die Vordergrundliste**, das Objekt bleibt am Ende der Liste und wird weiterhin obenauf gezeichnet – um es wirklich wieder nach unten zu bekommen, muss selbst `bring_to_back` aufgerufen werden (der letzte Teil des Beispiels zeigt genau diesen Schritt).
>
> ② Jedes `win.play` zieht Vordergrundobjekte gemäß der Vordergrundliste wieder nach oben, daher wird ein Vordergrundobjekt nicht von später hinzugefügten Animationsobjekten überdeckt (das Beispiel zeigt das mit der Beschriftung `front`; der Titel `z-order` oben liegt außerhalb der Reichweite des Kreises und bleibt lesbar).

### `Scene.replace` / Hilfsfunktionen für Szenenabfragen

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | das zu ersetzende Objekt; es muss bereits in der Szene sein, andernfalls wird ein `ValueError` ausgelöst. Ist es ein Kind einer `Group`, wird es an Ort und Stelle innerhalb der Gruppe ersetzt |
| `new_mobject` | `Mobject` | — | das neue Objekt, das seinen Platz einnimmt; es darf noch nicht in der Szene sein. Kein Rückgabewert; die Zeichenreihenfolge bleibt gleich und nur dieser eine Platz wird getauscht |

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*keys` | `str` | — | Attributnamen (nur `get_attrs`). Die drei Abfragefunktionen geben jeweils eine Liste von Attributwerten, eine Liste der Objekte auf oberster Ebene und eine abgeflachte Liste aller Objekte samt ihrer Kinder zurück |

#### Beispiel: `Scene.replace`

Das Dreieck wird an Ort und Stelle gegen ein Quadrat getauscht, während der rote Punkt daneben unverändert bleibt – gleiche Zeichenreihenfolge, ein Platz getauscht.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #das zu ersetzende Dreieck
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #der rote Punkt daneben, als Kontrolle
        self.add(tri, dot)   #beide Objekte auf den Bildschirm bringen
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #Abfrage-Hilfsfunktion get_top_level_mobjects
        win.play(Wait(1.0))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #das Dreieck an Ort und Stelle durch ein Quadrat ersetzen
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #die Anzahl bleibt unverändert; es wird nur an Ort und Stelle ersetzt
        win.play(Wait(1.6))
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Er stellt links ein grünes Dreieck und rechts als Kontrolle einen roten Punkt auf und zählt zuerst mit `get_top_level_mobjects()` die Objekte auf oberster Ebene (2). Nach 0.5 Sekunden Wartezeit ersetzt `replace` das Dreieck an Ort und Stelle durch ein oranges Quadrat, und die Zählung ergibt erneut 2 – es handelt sich also nur um einen Austausch ohne add/remove, und der rote Punkt daneben ist völlig unbeeinflusst.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> Hinweis: Nach `replace` das alte Objekt nicht mehr referenzieren (es ist nicht mehr in der Szene).
>
> Beim Zählen beachten: Wartezeiten über manims `Wait` wie `self.wait(...)` hinterlassen ein leeres `Mobject` in `scene.mobjects` (Upstream-Verhalten), wodurch `len(self.mobjects)` um 1 größer ist; bei `win.play(Wait(...))` passiert das nicht (Details siehe [Play und Warten](03-Abspielen-und-Warten-die-Familie-play-wait.md)).

---

Siehe auch: [Grundlagen der Szene](01-Grundlagen-der-Szene.md) · [Play und Warten](03-Abspielen-und-Warten-die-Familie-play-wait.md) · [Schnellstart](../../00-Erste-Schritte/02-Schnellstart.md) · [animate-Syntax](../../02-Mobject/07-Die-.animate-Syntax.md)
