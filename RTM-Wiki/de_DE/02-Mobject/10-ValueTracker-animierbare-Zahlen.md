# ValueTracker: animierbare Zahlen

`ValueTracker` ist ein **unsichtbarer** "Zahlencontainer", der einen Wert in Vertex-Koordinaten kodiert, sodass er mit `.animate` animiert und von einem Updater gelesen werden kann.

Es ist der Knotenpunkt, der sich ändernde Parameter in Animationen einbindet.

## Parameter

### ValueTracker-Konstruktor

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` | `float` | `0` | Anfangswert |
| `**kwargs` | `Any` | — | weitergegeben an `Mobject.__init__` |

> **Rückgabe**: eine neue `ValueTracker`-Instanz.
>
> **Anwendungshinweise**: um ihn mit einem Updater anzutreiben, **musst du `self.add(tracker)`** (sonst wird die Szene ihn nicht weiterbewegen); um den Wert während der Wiedergabe zu ändern, verwende `win.play(tracker.animate.set_value(...))`; du kannst ihn auch sofort mit `tracker += 1.5` ändern (ohne Animation). Er zeigt selbst nichts an — um die Zahl zu zeichnen, verwende `DecimalNumber` + einen Updater oder `always_redraw`.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` | `float` | — | Zielwert (nur `set_value`) |
| `d_value` | `float` | — | Inkrement, darf negativ sein (nur `increment_value`) |

> **Rückgabe**: `get_value` gibt einen `float` zurück; die anderen beiden geben das Objekt selbst zurück und können verkettet werden. Liest / setzt / addiert zum aktuellen Wert.

#### Beispiel: Werte setzen, Arithmetik und die `+=`-Falle

Eine Anzeige oben zeigt den Wert des Trackers in Echtzeit an: animiere 0→5, animiere -2, `+= 2` zur sofortigen Änderung; dann werden verschiedene arithmetische Ergebnisse ausgegeben (alle **neue Objekte**).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        tracker = ValueTracker(0.0)   # Anfangswert 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # den Wert in jedem Frame lesen und anzeigen
        self.add(lbl, tracker)   # der Tracker muss zur Szene hinzugefügt werden, um angetrieben zu werden
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # animierte Wertänderung: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # animiertes Inkrement: -2
        tracker += 2.0   # den Wert sofort an Ort und Stelle ändern (die +=-In-Place-Version)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → ein neues Objekt, das Original bleibt unverändert
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #jeder arithmetische Operator → ein neuer ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool ist äquivalent zu bool(get_value())
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das Anzeige-Label ruft in jedem Frame `get_value()` auf, um den aktuellen Wert anzuzeigen, sodass die beiden Animationen (0→5, dann -2) als scrollende Zahl erscheinen; dann ändert `tracker += 2.0` den Wert **an Ort und Stelle** sofort — die Zahl springt innerhalb eines Frames von 3.0 auf 5.0. Die Konsolenausgaben verifizieren die Arithmetik: `tracker * 3`, `tracker - 1`, `/ // % **` geben alle einen **neuen** `ValueTracker` zurück (das Original hält weiterhin 5.0), und `bool(tracker)` ist äquivalent zu `bool(get_value())`.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> Hinweis: `tracker += 1.5` und `tracker = tracker + 1.5` bedeuten völlig unterschiedliche Dinge: Ersteres modifiziert das ursprüngliche Objekt **an Ort und Stelle** (der angehängte Updater referenziert es weiterhin), Letzteres tauscht ein neues Objekt ein — alte Referenzen lesen weiterhin den alten Wert, was der häufigste "die Zahl bewegt sich nicht"-Unfall ist.
>
> Das häufigste Idiom ist `tracker += dt` innerhalb eines zeitbasierten Updaters.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | Start- / Endzustand (normalerweise temporäre `ValueTracker`) |
| `alpha` | `float` | — | 0 = Start, 1 = Ende |
| `path_func` | callable | `straight_path()` | Interpolationspfad |

> **Rückgabe**: das Objekt selbst. Es überschreibt `Mobject.interpolate` und interpoliert nur das **Punktarray** (`ValueTracker` hat kein Konzept von Farbe).

#### Beispiel: den interpolierten Zustand sofort übernehmen

Nach der Animation auf 4 setzt `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` den Wert sofort auf 1.0 (den Mittelpunkt von 0 und 2) — die Anzeige springt in einem einzigen Frame.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        tracker = ValueTracker(0.0)   # Zahlen-Tracker
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # den Wert in jedem Frame lesen und anzeigen
        self.add(lbl, tracker)   # zur Szene hinzufügen
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # zuerst auf 4.0 animieren
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # die Interpolation von 0 und 2 bei 0.5 direkt übernehmen (sofort)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die Anzeige scrollt zunächst zusammen mit der Animation von 0 auf 4.0.

Dann verwendet `interpolate` zwei temporäre `ValueTracker` (0 und 2), um den Mittelpunkt bei `alpha=0.5` zu berechnen und setzt den Wert dieses Objekts **sofort** auf 1.0 — die Zahl springt innerhalb eines Frames von 4.0 auf 1.0.

Genau das macht `Transform` intern beim Transformieren zweier `ValueTracker`; der manuelle Aufruf eignet sich für den Fall, "einfach direkt einen Zwischenwert zu setzen".

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> Hinweis: `interpolate` ist eine sofortige Funktion; für einen kontinuierlichen Übergang überlasse das `animate` dem `Transform`.
>
> Die beiden temporären Objekte `ValueTracker(0)` / `ValueTracker(2)` werden nach der Erstellung verworfen; nur ihre Punktarrays werden verwendet.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | komplexer Anfangswert |

> **Rückgabe**: ein neuer `ComplexValueTracker`. Er verfolgt einen **komplexen** Parameter und speichert den Wert intern als `[real, imaginary, 0]`, sodass `dot.move_to(ct.points)` ihn als geometrische Position verwenden kann. Er überschreibt `get_value -> complex` und `set_value(value) -> Self`.
>
> Die geerbten arithmetischen Operatoren sind **nachweislich unbrauchbar** auf 0.21 (`tracker * 1j` / `tracker + 1` lösen beide `TypeError: float argument must be a string or a real number, not 'complex'` aus), konsistentes Upstream-Verhalten auf beiden Engines.

#### Beispiel: eine komplexe Zahl als Koordinate

Ausgehend von `ComplexValueTracker(-2 + 1j)` folgt ein blauer Punkt mit einem Updater direkt `ct.points`; `animate.set_value(3 + 2j)` bewegt den Punkt sanft von (-2, 1) nach (3, 2).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        ct = ComplexValueTracker(-2 + 1j)   # komplexer Tracker: der Wert wird intern als [real, imaginary, 0] gespeichert
        cdot = Dot(color=BLUE, radius=0.12)   # blauer Punkt
        cdot.add_updater(lambda x: x.move_to(ct.points))   # der Punkt folgt direkt der internen Koordinate
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # Folgen beenden
        print("ct.get_value() =", ct.get_value())   #3+2j
        #kann nicht demonstriert werden: Arithmetik wie ct * 1j / ct + 1
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `ComplexValueTracker(-2 + 1j)` speichert seinen Wert in Punktkoordinaten als `[real, imaginary, 0]`, und der Updater des blauen Punktes ruft direkt `move_to(ct.points)` auf — die komplexe Zahl ist buchstäblich die Bildschirmkoordinate.

`ct.animate.set_value(3 + 2j)` zieht den Realteil von -2 auf 3 und den Imaginärteil von 1 auf 2 über 1.7 Sekunden, und der blaue Punkt fliegt sanft nach oben und rechts entlang einer geraden Linie; sobald die Wertänderung abgeschlossen ist, wird das Folgen beendet und `ct.get_value()` (`3+2j`) ausgegeben.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> Nicht demonstrierbar: die Arithmetik von `ComplexValueTracker` `ct * 1j` / `ct + 1` / `ct * 2` — **Upstream-Verhalten**: `TypeError: float argument must be a string or a real number, not 'complex'` (ein komplexer Skalar, der in realen Punktkoordinaten gespeichert ist, wird als Float zurückgelesen).
>
> `set_value` / `get_value` / `.animate` funktionieren alle einwandfrei und jeder andere Parameter auf dieser Seite wurde gerendert; wenn du komplexe Arithmetik benötigst, nimm `get_value`, rechne selbst und `set_value` es zurück.

---

Siehe auch: [Updaters](08-Updater-Methoden-auf-Mobject.md) | [Updater Utilities](08b-Updater-Dienstprogramme-Modulebene.md)
