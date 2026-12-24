# Konstruktion, Container und add/remove

`Mobject` ist die Basisklasse jedes sichtbaren Objekts. Diese Seite behandelt seine Konstruktorparameter, den Container `Group` sowie das Hinzufügen, Entfernen und den Indexzugriff auf Kinder — vier Einstiegspunkte, an denen kein Animationsskript vorbeikommt.

## Parameter

### class Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | Farbstring / `ManimColor` / Farbliste | `WHITE` | Objektfarbe. **Akzeptiert**: `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")`; nimmt auch eine Farbliste entgegen (manche Unterklassen färben jedes Kind aus der Liste). Unterklassen verarbeiten sie in `init_colors()`, um Kontur und Füllung einzurichten |
| `name` | `str \| None` | `None` | Objektname. **Akzeptiert** jede Zeichenkette; standardmäßig der Klassenname (z. B. `Square`); beeinflusst nur Debug-Ausgaben wie `repr`, kann also frei geändert werden |
| `dim` | `int` | `3` | Dimension der Scheitelpunktkoordinaten. **Nicht ändern**: In der Praxis funktioniert nur `3`; jeder andere Wert führt zu einer Dimensionsabweichung des Punkt-Arrays. Ein rein interner Parameter benutzerdefinierter Unterklassen |
| `target` | `Mobject \| None` | `None` | der Cache-Slot `.target`. **Nicht manuell setzen**: Er wird von `generate_target()` gefüllt (siehe [06-Kopieren-Ableiten-und-Zustand](06-Kopieren-Ableiten-und-Zustand.md)); ein erzwungener Wert kollidiert leicht mit `MoveToTarget` |
| `z_index` | `float` | `0` | Zeichenreihenfolge beim Rendern. **Akzeptiert** jede Zahl, größere Werte liegen weiter oben; unabhängig von der `add`-Reihenfolge (nur bei gleichem `z_index` wird auf die add-Reihenfolge zurückgegriffen) |

> **Rückgabe**: keine (erzeugt eine Instanz). Diese 5 Parameter werden von jeder Unterklasse (`Square`, `Text`, `Circle`, …) unverändert durch `**kwargs` durchgereicht, sodass Sie sie im Konstruktor **jeder** Unterklasse schreiben können.

#### Beispiel: Ändern von `color` / `name` / `z_index`

Zwei gleich große, versetzt überlappende Quadrate: Das später zur Szene hinzugefügte ist blau, doch Rot hat den größeren `z_index=2`, daher liegt Rot an der Überlappung stets über Blau — das bewirkt `z_index`. `name` ändert nicht den Frame, sondern nur den Objektnamen in der Konsolenausgabe. `dim` / `target` sind interne Parameter; das Beispiel gibt nur ihre aktuellen Werte zur Ansicht aus.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # Name "hero", Ebene 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # alles andere Standard: Name von der Klasse übernommen, z_index=0
        back.shift(RIGHT * 1.2)   # etwas nach rechts verschieben, sodass sich die beiden Quadrate überlappen
        self.add(front, back)   # "front" vor "back" hinzugefügt, doch die höhere Ebene wird weiterhin oben angezeigt
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # Farbe, Name, Dimension der Scheitelpunktkoordinaten
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # der target-Cache ist standardmäßig leer
        win.play(FadeIn(front), FadeIn(back), run_time=1.2)   # beide Quadrate gemeinsam einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Es öffnet zunächst ein RTM-Fenster und bindet die Szene daran, dann erzeugt es zwei identische Quadrate — das rote heißt `hero` und hat Ebene 2, das blaue übergibt nichts und übernimmt alle Standardwerte. Das blaue wird um 1.2 nach rechts versetzt, sodass sie sich überlappen, anschließend werden beide zur Szene hinzugefügt – „rot zuerst, blau danach“.

Die Konsole gibt die tatsächlichen Werte der Konstruktorparameter `color` / `name` / `dim` / `target` / `z_index` aus. Im Frame ist zu sehen, dass Blau, obwohl es später zur Szene hinzugefügt wurde, Rot an der Überlappung **nicht** überdeckt — weil der größere `z_index` oben gerendert wird.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> Hinweis:
>
> - `Square` hat standardmäßig nur eine Kontur und keine Füllung; das Beispiel übergibt ausdrücklich `fill_opacity=0.8`, sonst wären beide Quadrate hohl und Sie könnten an der Überlappung nicht erkennen, welches welches überdeckt.
> - `z_index` greift nur bei Gleichheit auf die `add`-Reihenfolge zurück, daher ist die Aussage „das später per `add` hinzugefügte Objekt liegt oben“ nur ein Zufall des Standardwerts `z_index` = 0 für alle.
> - Weisen Sie `target` nicht von Hand zu; es ist das Territorium von `generate_target()`.

### class Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | beliebige `Mobject` | — | Objekte, die in die Gruppe aufgenommen werden; **akzeptiert jeden Typ** (auch nicht rein geometrische wie `Text`, `ImageMobject`) |
| `**kwargs` | `Any` | — | werden an `Mobject.__init__` weitergeleitet, daher funktionieren auch die 5 Parameter [des vorherigen Abschnitts](#class-mobject) (etwa `color=`, `z_index=`) hier |

> **Rückgabe**: eine neue `Group` ohne eigene Methoden (sie verwendet weiterhin den `Mobject`-Satz). Unterschied zu `VGroup`: `VGroup` akzeptiert nur Vektorobjekte (`VMobject`-Unterklassen) und wirft für alles andere `TypeError`, während `Group` alles akzeptiert. Das Hinzufügen desselben Objekts zu einer Gruppe wird ignoriert (für zwei Kopien zuerst `.copy()` aufrufen).

#### Beispiel: `Group` mit verschiedenen Typen

Ein Quadrat, ein Text und ein Punkt — drei Objekte unterschiedlichen Typs — werden in eine `Group` gesteckt, dann als einzelnes Objekt platziert und eingeblendet; das Beispiel zeigt außerdem, dass ein doppeltes Hinzufügen ignoriert wird und dass `VGroup` Nicht-Vektorobjekte zurückweist.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.2)   # Quadrat
        label = Text("G", font_size=48, color=YELLOW)   # Text: eine andere Klasse als das Quadrat
        dot = Dot(color=GREEN, radius=0.35)   # Punkt: noch ein anderer Typ
        g = Group(sq, label, dot, z_index=1)   # "Group" akzeptiert jeden Typ; "z_index" wird an Mobject weitergeleitet
        g.arrange(RIGHT, buff=0.6)   # die drei Kinder in einer Reihe anordnen
        self.add(g)   # die gesamte Gruppe zur Szene hinzufügen
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # alle drei Kinder sind vorhanden
        g.add(sq)   # dasselbe Objekt erneut hinzufügen: ignoriert, nur eine Kopie bleibt
        print("len(g) after duplicate add =", len(g))   # weiterhin 3
        try:
            VGroup(Mobject())   # "VGroup" akzeptiert nur Vektorobjekte
        except TypeError as exc:   # ein bloßes "Mobject" hat keine Vektordaten
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=1.2)   # die gesamte Gruppe einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Es steckt ein Quadrat, den Text `G` und einen Punkt — drei Objekte unterschiedlichen Typs — in eine `Group`, ordnet sie mit `arrange` in einer Reihe an, fügt dann die gesamte Gruppe zur Szene hinzu und blendet sie als eine Einheit ein. Die Konsole gibt aus, dass die Gruppe 3 Kinder enthält und welchen Typ jedes einzelne hat. Dann wird das Quadrat noch einmal per `add` hinzugefügt — die Gruppe enthält weiterhin nur 3, das Duplikat wird ignoriert. Schließlich wird ein bloßes `Mobject` verwendet, um eine `VGroup` zu konstruieren, was `TypeError` auslöst und belegt, dass `VGroup` nur Vektorobjekte akzeptiert.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> Hinweis: Platzierungsmethoden wie `Group.arrange` verwenden die Bounding-Box jedes Kindes, daher ist das Mischen von Text und geometrischen Objekten unproblematisch; das Slicen einer `Group` (`g[1:3]`) liefert jedoch ebenfalls eine `Group`, nie eine `VGroup`. Für Vektoroperationen wie `set_fill` auf einer gesamten Gruppe ist eine `VGroup` praktischer.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | hinzuzufügende/entfernende Objekte (`add` / `remove` / `add_to_back`); `add` ignoriert Duplikate und gibt eine Warnung aus, `remove` ignoriert fehlende Objekte stillschweigend |
| `index` | `int` | — | Position für `insert`; negative Werte folgen den Regeln von Python-Listen |
| `mobject` | `Mobject` | — | Objekt, das `insert` einfügen soll |

> **Rückgabe**: Alle geben `self` für Verkettung zurück. **Renderreihenfolge = Reihenfolge der `submobjects`-Liste**: Der Kopf der Liste wird zuerst gezeichnet (unten), das Ende zuletzt (überdeckt).
>
> - `add` hängt ans Ende an (oben).
> - `add_to_back` stellt an den Anfang (unten).
> - `insert` setzt die Position exakt.
>
> Wenn das Elternelement bereits in der Szene ist, erscheinen neu hinzugefügte Kinder automatisch.

#### Beispiel: `add` / `remove` / `add_to_back` / `insert`

Ein rotes Quadrat und eine blaue Scheibe ändern wiederholt ihre Schichtung: ans Ende angehängt überdeckt die Scheibe das Quadrat, `remove` nimmt sie heraus und lässt nur das Quadrat übrig, `add_to_back` stellt sie an den Anfang, sodass sie unter das Quadrat wandert, und `insert(1, ...)` setzt sie wieder ans Ende.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # rotes Quadrat (mit Füllung)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # blaue Scheibe (mit Füllung)
        g = Group(box)   # das Quadrat zuerst in eine "Group" stecken
        g.add(disc)   # add: die Scheibe hängt sich ans Ende an und erscheint über dem Quadrat
        self.add(g)   # die gesamte Gruppe zur Szene hinzufügen
        win.play(FadeIn(g), run_time=1.0)   # einblenden: die Scheibe überdeckt die Mitte des Quadrats
        g.remove(disc)   # remove: die Scheibe verlässt die Gruppe, nur das Quadrat bleibt auf dem Bildschirm
        win.play(Wait(0.9))   # 0,5.5 s pausieren, um das Ergebnis zu sehen
        g.add_to_back(disc)   # add_to_back: die Scheibe wird an den Anfang gestellt und erscheint unter dem Quadrat
        win.play(Wait(0.9))   # 0,5.5 s pausieren, um das Ergebnis zu sehen
        g.remove(disc)   # zuerst herausnehmen: insert dedupliziert nicht, ein vorhandenes Objekt erhält eine zweite Referenz
        g.insert(1, disc)   # insert: per Index ans Ende einfügen, die Scheibe überdeckt das Quadrat wieder
        win.play(Wait(1.6))   # 0,1.6 s pausieren, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Ein rotes Quadrat und eine blaue Scheibe kommen in eine `Group`, und einige Änderungen an der Listenreihenfolge zeigen, wie sich die Schichtung ändert.

- `add` hängt die Scheibe ans Ende an, sie überdeckt das Quadrat.
- `remove` nimmt sie heraus, nur das Quadrat bleibt auf dem Bildschirm.
- `add_to_back` stellt sie an den Anfang, sodass sie unter das Quadrat wandert (ihre Mitte wird vom roten Quadrat überdeckt).
- Schließlich wird sie zuerst per `remove` entfernt und dann mit `insert(1, disc)` per Index ans Ende eingefügt, und die Scheibe liegt wieder über dem Quadrat.

Die ersten beiden `Wait`s pausieren jeweils 0,9 Sekunden und das letzte 1,6 Sekunden, nur damit Sie das Ergebnis jedes Schritts sehen.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> Hinweis:
>
> - Diese Methoden wirken **sofort**, ohne Übergangsanimation; um dem „Hinzufügen“ einen Ablauf zu geben, verwenden Sie eine Animationsklasse wie `FadeIn` / `Write`.
> - `remove` löst nur die Eltern-Kind-Beziehung; das Objekt selbst existiert weiterhin und kann jederzeit anderswo per `add` hinzugefügt werden.
> - Das zweimalige `add` desselben Objekts wird ignoriert, aber `insert` entfernt **keine** Duplikate — ein bereits in der Liste vorhandenes Objekt erhält eine zweite Referenz; um es zu verschieben, zuerst `remove` und dann `insert`.

### Indizierung, Slicing und Iteration

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | Kindindex oder Slice; negative Indizes folgen den Regeln von Python-Listen |

> **Rückgabe**: Ein `int`-Index liefert ein Kind-`Mobject`, ein `slice` liefert eine neue Gruppe **desselben Typs** (das Slicen einer `VGroup` ergibt weiterhin eine `VGroup`), `len()` liefert die Anzahl der Kinder, und eine `for`-Schleife liefert die direkten Kinder der Reihe nach. Das basiert auf `split()` („self + direkte Kinder“) und erweitert tiefere Ebenen nicht automatisch.

#### Beispiel: `mob[i]` / `mob[a:b]` / Iteration

Fünf Quadrate werden in einer Reihe angeordnet: Ein Index holt das 3. heraus und bewegt es nach oben, ein Slice nimmt die beiden mittleren und färbt sie um, und schließlich wird die gesamte Gruppe durchlaufen, um die Typen auszugeben.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # fünf Farben
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # fünf Quadrate in eine "VGroup" stecken
        g.arrange(RIGHT, buff=0.35)   # sie in einer Reihe anordnen
        self.add(g)   # die gesamte Gruppe zur Szene hinzufügen
        print("len(g) =", len(g))   # Anzahl der Kinder
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # ein Slice liefert eine neue Gruppe desselben Typs
        win.play(g[2].animate.shift(UP * 1.2), run_time=1.0)   # ein per Index herausgeholtes Kind kann direkt animiert werden
        part = g[1:3]   # die beiden mittleren Quadrate herausslicen
        win.play(part.animate.set_color(ORANGE), run_time=1.0)   # nur diese beiden umfärben
        print("iteration =", [type(m).__name__ for m in g])   # eine for-Schleife liefert die Kinder der Reihe nach
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Fünf verschiedenfarbige Quadrate werden in einer Reihe angeordnet und auf den Bildschirm gebracht. Zuerst gibt es `len(g)` für die Anzahl der Kinder und `type(g[1:3])` aus, um zu sehen, ob ein Slice eine neue Gruppe desselben Typs liefert. Dann holt `g[2]` das 3. Quadrat per Index heraus und spielt sein `animate` ab, das es nach oben bewegt; als Nächstes schneidet `g[1:3]` die beiden mittleren heraus (es sind Referenzen auf die Kinder der Originalgruppe, keine Kopien) und färbt beide orange. Schließlich durchläuft eine `for`-Schleife die gesamte Gruppe und gibt die Typen aus.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> Hinweis: Ein Slice liefert **Kindreferenzen**, keine Kopien, daher ändert `part.animate.set_color(...)` genau diese beiden Quadrate in der Originalgruppe; für unabhängige Kopien `.copy()` verwenden. Außerdem sieht Slicing/Iteration nur die Ebene der „direkten Kinder“ — eine in einer `VGroup` verschachtelte `VGroup` wird nicht automatisch erweitert, und ihr Index bleibt ein einzelnes Ganzes.

---

Siehe auch: [Positionierung](02-Positionierung.md) · [Kopieren, Ableiten und Zustand](06-Kopieren-Ableiten-und-Zustand.md)
