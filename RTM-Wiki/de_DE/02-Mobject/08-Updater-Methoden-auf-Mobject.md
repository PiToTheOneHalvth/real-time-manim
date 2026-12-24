# Updater: Methoden auf Mobject

Hänge eine Funktion an ein Objekt, die „bei jedem Frame läuft": Folgen, akkumulierte Bewegung, Live-Anzeigen.

## Parameter

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` ist die nicht zeitbasierte Form, einmal pro Frame; `f(mob, dt)` ist die zeitbasierte Form, wobei `dt` die Sekunden seit dem vorherigen Frame sind |
| `index` | `int` oder `None` | `None` | Einfügeposition; `None` hängt am Ende an (dies entscheidet die Ausführungsreihenfolge) |
| `call_updater` | `bool` | `False` | mit `True` wird es sofort nach dem Anhängen einmal ausgeführt (`dt=0`) |

> **Gibt zurück**: self. **Ein Objekt mit einem Updater muss per `self.add(...)` in die Szene aufgenommen werden, um angetrieben zu werden** (`ValueTracker` ist da nicht anders, siehe [ValueTracker](10-ValueTracker-animierbare-Zahlen.md)). Updater laufen auch während Animationen weiter.

#### Beispiel: zeitbasiert vs. nicht zeitbasiert

Ein rotierendes Quadrat trägt einen zeitbasierten Updater (`f(mob, dt)`); ein Label trägt zwei nicht zeitbasierte — der eine schreibt jeden Frame die feste Seitenlänge `1.00` (er liest nicht die Bounding-Box-Breite, die sich mit der Rotation ändert, sodass die Zahl stabil bleibt statt zu zittern), der andere nutzt `index=0, call_updater=True`, um sich sofort an die Unterseite des Quadrats zu setzen und ihm überallhin zu folgen.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #blue square
        self.add(sq)   #add to the scene (an object with an updater must be in the scene to be driven)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #time-based f(mob, dt): rotate 90° per second
        sq.add_updater(spin)   #attach the updater
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #readout label
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #non-time-based: the label follows the square
        lbl.add_updater(val)   #appended to the end of the list by default
        lbl.add_updater(pos, index=0, call_updater=True)   #insert at the head and run once immediately on attach
        self.add(lbl)   #add the label to the scene
        win.play(Wait(1.7))   #hold for 1.7 second: the square keeps rotating and the number keeps refreshing
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #updaters keep driving during the animation
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

Was dieser Code tut: Das blaue Quadrat trägt einen **zeitbasierten** Updater — `f(mob, dt)` rotiert jeden Frame um `dt × 90°` (in einer Sekunde exakt 90°) — und dreht sich während des 1,7-sekündigen `Wait` sichtbar gleichmäßig.

Während das Quadrat rotiert, würde sich seine Bounding-Box-Breite fortlaufend ändern; der Updater des gelben Zahlenlabels schreibt aber jeden Frame die feste `sq.side_length` (`1.00`), sodass die Zahl stehen bleibt und nicht mehr umherspringt; der andere nicht zeitbasierte Updater hält das Label darunter am Quadrat befestigt. `index=0` fügt den Positions-Updater am Kopf der Ausführungsliste ein, und `call_updater=True` setzt ihn in dem Moment an Ort und Stelle, in dem er angehängt wird.

Während der abschließenden `animate.shift`-Animation läuft die Rotation weiter, das Label verschiebt sich mit dem Quadrat, und die Zahl bleibt eine stabile `1.00`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> Hinweis: **Cache keine Werte in den Parametern** eines nicht zeitbasierten Updaters — `d.next_to(sq, UP, buff=0.3)` so zu schreiben, dass die Position von `sq` jedes Mal neu gelesen wird, ist das, was mitkommt; dasselbe gilt für den Zucker `always.next_to`.
>
> Das Vergessen von `self.add` am Objekt ist der häufigste Grund dafür, dass „der Updater nichts tut".

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `update_function` | callable | — | übergeben werden muss **dasselbe Funktionsobjekt** (in einer Variablen halten) |
| `recursive` | `bool` | `True` | nur `clear_updaters`: ob auch Submobjects geleert werden sollen |

> **Gibt zurück**: self. `remove_updater` entfernt **einen** per Referenz; `clear_updaters` leert alle (wurde dieselbe Funktion mehrfach angehängt, werden alle entfernt).

#### Beispiel: anhängen, entfernen, erneut anhängen, leeren

Ein benanntes `spin` wird angehängt und rotiert; `remove_updater(spin)` nimmt es über dasselbe Funktionsobjekt wieder ab; eine anonyme Funktion wird ausgetauscht, um es fallen zu lassen, und schließlich räumt `clear_updaters()` alles mit einem Schlag weg — jeder Schritt wird durch Ausgeben der Anzahl überprüft.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #green square
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #keep it named: removal needs the same function object
        sq.add_updater(spin)   #attach
        self.add(sq)   #add to the scene
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #it starts rotating
        sq.remove_updater(spin)   #remove by the same function object
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #attach another anonymous function: fall 1 per second
        win.play(Wait(1.0))   #it falls
        sq.clear_updaters()   #clear every updater (recursive)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

Was dieser Code tut: Das grüne Quadrat hängt zuerst das benannte `spin` an und rotiert 1,2 s lang (Konsole `updaters after attach = 1`); `remove_updater(spin)` übergibt **dasselbe Funktionsobjekt**, um es abzunehmen, und das Quadrat hält sofort an (`0`); dann wird eine anonyme Funktion angehängt, um es 1,0 s lang gleichmäßig fallen zu lassen; schließlich leert `clear_updaters()` alles, und auch das Fallen hört auf (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> Hinweis: `remove_updater` benötigt dieselbe Funktion über **Referenzgleichheit** — ein anonymes `lambda m, dt: ...` lässt sich nicht erneut adressieren, also speichere es in einer Variablen, wenn du es entfernen willst.
>
> `clear_updaters(recursive=True)` leert Submobjects rekursiv; übergib `recursive=False`, um nur die eigenen zu leeren.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | ob rekursiv auf Submobjects gewirkt werden soll |
| `dt` | `float` | `0` | nur `update`: die an zeitbasierte Updater übergebenen Sekunden |

> **Gibt zurück**: self. `suspend_updating` pausiert die Ausführung, aber **die Funktion bleibt in der Liste**; `resume_updating` läuft beim Wiederaufnehmen sofort einmal mit `dt=0`; `update(dt)` löst sie einmal von Hand aus — normalerweise ruft die Render-Schleife es auf, und du brauchst es nur außerhalb einer `Scene` (interaktive Skripte, Unit-Tests); solange pausiert ist, überspringt `update` sie vollständig.

#### Beispiel: drehen → stoppen → wieder drehen → von Hand auslösen

Ein rotierendes Quadrat läuft 1,0 s und pausiert dann (1,0 s angehalten), dreht sich nach dem Wiederaufnehmen 0,8 s lang erneut und wird schließlich einmal von Hand mit `update(dt=0)` ausgelöst.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #red square
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #rotate 120° per second
        self.add(sq)   #add to the scene
        win.play(Wait(1.0))   #it starts rotating
        sq.suspend_updating(recursive=True)   #pause: the function is still in the list, it just does not run
        win.play(Wait(1.0))   #it stops spinning
        sq.resume_updating(recursive=True)   #resume: run once immediately with dt=0
        win.play(Wait(0.8))   #it spins again
        sq.update(dt=0, recursive=True)   #trigger once by hand (only needed outside the render loop)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

Was dieser Code tut: Nachdem das rote Quadrat seinen Rotations-Updater angehängt hat, durchläuft es vier Phasen.

- Während des ersten `Wait` dreht es sich gleichmäßig.
- Während des zweiten `Wait` nach `suspend_updating(recursive=True)` hört es vollständig auf (der Updater ist noch an der Liste befestigt, er läuft nur nicht).
- `resume_updating` setzt es fort, und in der dritten Phase dreht es sich wieder.
- Schließlich löst `sq.update(dt=0, recursive=True)` es einmal von Hand aus (`dt=0`, also ohne sichtbare Wirkung — diese API ist für die Verwendung außerhalb der Render-Schleife gedacht, und was das Video zeigt, ist, dass sie den normalen Rhythmus nicht stört).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> Hinweis:
>
> - Der typische Einsatz ist, **während einer Animation** `suspend_updating` aufzurufen, damit der Updater die Interpolation nicht stört, und am Ende `resume_updating`.
> - Beim Wiederaufnehmen führt er die nicht zeitbasierten Updater einmal mit `dt=0` aus, sodass folgende Labels sofort an ihren Platz zurückschnappen.
> - `update` braucht man selten — RTM treibt jeden Frame automatisch an.

### always (Property)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | Parameter, die direkt an die Zielmethode übergeben werden |

> **Gibt zurück**: einen `_UpdaterBuilder` (wirksam, sobald er angehängt wird). `t.always.next_to(sq, UP)` entspricht `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)`; jede Methode in der Kette ist ihr **eigener unabhängiger** Updater. Schreibe keine schreibgeschützten Methoden wie `mob.always.get_value(...)` — die Parameter werden beim Anhängen einmal ausgewertet, verwende also `add_updater` für Werte, die jeden Frame neu berechnet werden müssen.

#### Beispiel: ein folgendes Label

Eine Zeile, `tag.always.next_to(sq, UP, buff=0.3)`, richtet das Folgen ein — während sich das Quadrat bewegt, bleibt das Label die ganze Zeit über ihm kleben.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #blue square
        self.add(sq)   #add to the scene
        tag = Text("tag", font_size=28, color=YELLOW)   #the following label
        tag.always.next_to(sq, UP, buff=0.3)   #sugar: equivalent to add_updater(..., call_updater=True)
        self.add(tag)   #add to the scene
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #the label follows the whole time
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

Was dieser Code tut: Eine Zeile, `tag.always.next_to(sq, UP, buff=0.3)`, hängt „das Label immer 0,3 direkt über dem Quadrat" als Updater an (er läuft beim Anhängen einmal, ist also von Anfang an an der richtigen Stelle); während der 1,5 s, in denen sich das Quadrat nach rechts bewegt, bleibt das gelbe `tag` die ganze Zeit daran kleben. Das ist Zucker für `add_updater(lambda m: m.next_to(...), call_updater=True)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> Hinweis: Die Parameter von `.always.method(...)` werden **beim Anhängen einmal ausgewertet** — `t.always.next_to(sq, UP)` zu schreiben ist in Ordnung (`sq` ist eine Referenz, also wird seine Position bei jedem Lauf neu gelesen), aber erwarte nicht, dass es die Parameterausdrücke jeden Frame neu berechnet; für dynamische Parameter pro Frame verwende ehrlich `add_updater(lambda m: m.next_to(target(), UP))`.
>
> Es ist eine andere Sache als die `always`-Funktion auf Modulebene (siehe [Updater Utilities](08b-Updater-Dienstprogramme-Modulebene.md)).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | nur `match_updaters`: kopiert seine Updater-Liste (nur die des Objekts selbst) |

> **Gibt zurück**: die ersten drei geben Listen / einen `bool` zurück (ein Segen beim Debuggen); `match_updaters` gibt self zurück.

#### Beispiel: abfragen und kopieren

Nachdem das Quadrat eine Rotation angehängt hat, werden drei Abfrageergebnisse ausgegeben; nachdem `match_updaters(square)` des roten Punkts sie kopiert hat, dreht auch er sich.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #green square
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #keep it named
        sq.add_updater(spin)   #attach
        self.add(sq)   #add to the scene
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #red dot
        d2.match_updaters(sq)   #copy sq's updater list (only sq's own)
        self.add(d2)   #add to the scene
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #both of them are spinning
        win.close()   #close the RTM window
```

Was dieser Code tut: Nachdem das grüne Quadrat den zeitbasierten `spin` angehängt hat, bestehen alle drei Abfragen — `get_updaters` hat Länge 1, `get_time_based_updaters` hat Länge 1 und `has_time_based_updater` ist `True`.

Ein einziges `match_updaters(sq)` am roten Punkt rechts kopiert die Updater-Liste des Quadrats (`d2 updaters = 1`), sodass er sich ebenfalls gleichmäßig dreht — die beiden Objekte teilen sich dasselbe Funktionsobjekt, und beide drehen sich korrekt.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> Hinweis: `match_updaters` kopiert nur die **eigene** Liste des anderen (es rekursiert nicht in Submobjects); kopiert wird eine Funktionsreferenz — wenn dieselbe Funktion auf zwei Objekten läuft, erhält jedes sein eigenes `mob`, ohne Querverbindung.
>
> Um zu debuggen, „ob der Updater tatsächlich angehängt ist", sind die Ausgaben dieser drei Geschwister alles, was du brauchst.

---

Siehe auch: [Updater Utilities](08b-Updater-Dienstprogramme-Modulebene.md) | [ValueTracker](10-ValueTracker-animierbare-Zahlen.md)
