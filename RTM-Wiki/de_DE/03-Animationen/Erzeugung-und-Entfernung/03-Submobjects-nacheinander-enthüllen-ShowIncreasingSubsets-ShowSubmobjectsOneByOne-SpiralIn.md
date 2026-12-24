# Submobjects nacheinander enthüllen: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

Dieser Abschnitt behandelt die drei Klassen, die unter „Submobjects nacheinander enthüllen“ eingeordnet sind; sie wirken alle auf jedes Submobject eines Containers:

- `ShowIncreasingSubsets`: ploppt eines nach dem anderen auf, die vorherigen bleiben.
- `ShowSubmobjectsOneByOne`: zeigt immer nur eines auf einmal.
- `SpiralIn`: fliegt entlang einer Spiralbahn ein.

## Parameter

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

Erbt von `ShowIncreasingSubsets(Animation)`. Es enthüllt Submobjects **eines nach dem anderen im Takt, und die bereits enthüllten bleiben auf dem Bildschirm** (die Opazität springt von 0 auf 1, es „ploppt“ also auf, statt einzublenden).

**Hinweis**: bei der Konstruktion setzt es sofort alle Submobjects auf `set_opacity(0)`, daher entweder zuerst `self.add(group)` und dann konstruieren, oder sicherstellen, dass es erst zur `play`-Zeit in die Szene eintritt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(erforderlich) | der Container, der eines nach dem anderen enthüllt wird (`VGroup` usw.) |
| `suspend_mobject_updating` | `bool` | `False` | **nicht empfohlen zu ändern**: standardmäßig wird der updater nicht ausgesetzt (die Opazität wird extern gesteuert) |
| `int_func` | `Callable` | `np.floor` | die Funktion, die den kontinuierlichen Fortschritt in eine „Anzahl enthüllter“ rundet. **akzeptiert** `np.floor`/`np.ceil`/ein eigenes Callable |
| `reverse_rate_function` | `bool` | `False` | `True` läuft in umgekehrter Richtung ab (von allen enthüllten zum Verschwinden eines nach dem anderen) |
| Rest | — | — | gemeinsame Parameter von `Animation` (`lag_ratio` wird in dieser Klasse durch `int_func` ersetzt) |

> **Rückgabe**: eine `ShowIncreasingSubsets`-Instanz.

#### Beispiel: Vier Formen ploppen im Takt auf, die vorherigen bleiben

Eine Reihe aus vier Formen wird zuerst mit `self.add` zur Szene hinzugefügt, dann werden die fünf Parameter einzeln benannt — `int_func=np.floor` rundet den Fortschritt in eine „Anzahl enthüllter“ und die Formen ploppen eines nach dem anderen auf und bleiben alle auf dem Bildschirm.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # die vier Formen, die nacheinander enthüllt werden
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        self.add(g1)   # die Submobjects werden bei der Konstruktion auf set_opacity(0) gesetzt, daher zuerst zur Szene hinzufügen
        win.play(
            ShowIncreasingSubsets(                  # Parameter "group"
                g1,
                suspend_mobject_updating=False,     # Parameter "suspend_mobject_updating"
                int_func=np.floor,                  # Parameter "int_func": die Anzahl enthüllter runden
                reverse_rate_function=False,        # Parameter "reverse_rate_function"
                run_time=3.2,                       # Parameter "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: die vier Formen werden in einer Reihe angeordnet, `self.add(g1)` fügt sie zuerst in die Szene ein (das Konstruieren von `ShowIncreasingSubsets` hat die Submobjects bereits auf `set_opacity(0)` gesetzt), dann wird `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` im Takt abgespielt. `int_func=np.floor` rundet den kontinuierlichen Fortschritt in eine „Anzahl enthüllter“; die Formen ploppen eines nach dem anderen auf und die früher aufgetauchten bleiben alle auf dem Bildschirm.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> Hinweis: `ShowIncreasingSubsets` setzt bei der Konstruktion alle Submobjects auf `set_opacity(0)` — die Zeile `self.add(g1)` im Beispiel ist dafür da, „zuerst zur Szene hinzuzufügen, dann die Animation abzuspielen“; lässt man die Zeile weg, sind die Objekte unsichtbar, wenn sie auf den Bildschirm kommen.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

Erbt von `ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`. Es ist das Gegenteil von `ShowIncreasingSubsets` — **es zeigt immer nur eines** gleichzeitig und blendet die vorherigen automatisch aus („abwechselndes Aufblinken“). Bei der Konstruktion verpackt es das übergebene Iterable in eine `Group`. Diese Klasse steht nicht auf der Exportliste von RTM; sie kommt mit dem gebündelten ManimCE, das aus `real_time_manim` importiert wird, und es wurde gemessen, dass sie abspielt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(erforderlich) | ein iterierbarer Container von Submobjects (intern in eine `Group` umgewandelt) |
| `int_func` | `Callable` | `np.ceil` | die Funktion zum Runden des Fortschritts. **akzeptiert** dasselbe wie oben |
| Rest | — | — | übernimmt von `ShowIncreasingSubsets` `suspend_mobject_updating=False`, `reverse_rate_function=False` sowie die gemeinsamen Parameter von `Animation` |

> **Rückgabe**: eine `ShowSubmobjectsOneByOne`-Instanz.

#### Beispiel: Immer nur eines leuchtet auf, vier Formen blinken abwechselnd auf

Dieselbe Gruppe von Formen wird auf `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` umgestellt — `int_func=np.ceil` ist genau das Gegenteil des vorherigen; es leuchtet immer nur eines auf und die vorherigen werden automatisch ausgeblendet. Auch hier zuerst mit `self.add` hinzufügen, dann abspielen.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # die vier Formen, die abwechselnd aufblinken
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        self.add(g2)   # bei der Konstruktion auf 0 gesetzt, daher zuerst zur Szene hinzufügen
        win.play(
            ShowSubmobjectsOneByOne(                # Parameter "group"
                g2,
                int_func=np.ceil,                   # Parameter "int_func": die Rundungsfunktion
                run_time=3.2,                       # Parameter "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: dieselbe Gruppe von Formen wird auf `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` umgestellt. `int_func=np.ceil` rundet den Fortschritt darauf, „welches gerade leuchten soll“; es leuchtet immer nur ein Submobject auf und die vorherigen werden automatisch ausgeblendet, sodass die vier Formen abwechselnd aufblinken. Es erbt von `ShowIncreasingSubsets` und setzt die Submobjects ebenfalls bei der Konstruktion auf 0, daher ist auch hier zuerst `self.add(g2)` nötig.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> Hinweis: `ShowSubmobjectsOneByOne` steht nicht auf der Exportliste von RTM; es wird aus `real_time_manim` importiert (siehe Codeblock), und es wurde gemessen, dass es abspielt; wechselt man `int_func` zu einem anderen Callable, ändert sich die Rundungsregel entsprechend.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

Erbt von `SpiralIn(Animation)`. **Jedes Submobject** von `shapes` fliegt entlang einer **Spiralbahn** von „einer um `scale_factor`-mal um den Mittelpunkt der gesamten Gruppe skalierten Position“ an seinen Platz und blendet während der ersten `fade_in_fraction` des Fortschritts ein; gut als aufwendiger Auftritt für eine Gruppe von Formen geeignet.

**Stolperfalle**: der Konstruktor **verschiebt die Submobjects sofort** (er bewegt sie an den Start der Spirale), daher `shapes` nicht vorab mit `self.add(shapes)` hinzufügen. Die Demo auf dieser Seite importiert aus der obersten Ebene von `real_time_manim`, sodass sie zur `play`-Zeit als Introducer in die Szene eintritt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(erforderlich) | der Container, der animiert wird; **jedes Submobject fliegt separat ein** |
| `scale_factor` | `float` | `8` | um wie viele Male die Startposition relativ zum Mittelpunkt der gesamten Gruppe nach außen erweitert wird. **akzeptiert** jede positive Zahl (größer = fliegt aus größerer Entfernung ein) |
| `fade_in_fraction` | `float` | `0.3` | wie viel des Fortschritts für das Einblenden verwendet wird. **akzeptiert** `0`~`1` |
| `introducer` | `bool` | `False` | RTMs eigene Version **akzeptiert** ihn (er wird über den Standardwert `False` von `Animation` abgewickelt; explizites Übergeben von `True` wirkt) |
| Rest | — | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: eine `SpiralIn`-Instanz.

#### Beispiel: Vier Formen fliegen entlang einer Spiralbahn ein

In `samples` ist `scale_factor=6` nicht der Standardwert (Standard 8), und `fade_in_fraction=0.3` blendet während der ersten 30 % ein; dieses Segment ruft **nicht** vorab `self.add` auf.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # die vier Formen, die entlang einer Spirale einfliegen
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        # nicht vorab hinzufügen: SpiralIn verschiebt die Submobjects bei der Konstruktion an den Start der Spirale und tritt als Introducer in die Szene ein
        win.play(
            SpiralIn(g3,                            # Parameter "shapes"
                     scale_factor=6,                # Parameter "scale_factor": nicht der Standardwert 8
                     fade_in_fraction=0.3,          # Parameter "fade_in_fraction"
                     run_time=2.9),                 # Parameter "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` lässt die vier Formen jeweils entlang einer Spiralbahn von einer Position aus an ihren Platz fliegen, die „um das 6-Fache um den Mittelpunkt der gesamten Gruppe erweitert“ ist, und blendet sie während der ersten 30 % des Fortschritts ein. Zu beachten ist, dass dieses Segment nicht vorab `self.add` aufruft — `SpiralIn` verschiebt die Submobjects bei der Konstruktion an den Start der Spirale und tritt zur `play`-Zeit als Introducer in die Szene ein.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> Hinweis: `SpiralIn` ist das Gegenteil der ersten beiden — **nicht** vorab `self.add` (bei der Konstruktion werden die Submobjects an den Start der Spirale verschoben; ein frühes Hinzufügen würde diese Startposition direkt auf den Bildschirm bringen).

Nicht demonstrierbar:

- `introducer`: RTMs eigenes `SpiralIn` **akzeptiert** ihn; `ShowIncreasingSubsets` hat keinen solchen Parameter, und die beiden Versionen stimmen überein.
- mobject-Typüberprüfung: RTMs eigene Version führt keine Typüberprüfung durch.

---

Siehe auch: [Create und die Zeichenfamilie](01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Umgekehrtes Entfernen](02-Rückwärts-Entfernen-Uncreate-Unwrite-Add.md) · [Lebenszyklus und gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md)
