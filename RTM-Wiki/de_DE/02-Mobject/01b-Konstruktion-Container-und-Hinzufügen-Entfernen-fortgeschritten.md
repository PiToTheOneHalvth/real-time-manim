# Konstruktion, Container und Hinzufügen/Entfernen (fortgeschritten)

Traversierung des Familienbaums, Massenattributzuweisung und Konstruktions-Hooks — APIs, zu denen man nur greift, wenn man benutzerdefinierte Unterklassen oder Hilfsfunktionen schreibt; gewöhnliche Animationsskripte müssen nur wissen, dass es sie gibt.

## Parameter

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | nur zur Signaturparität mit der OpenGL-Version beibehalten; jeder Wert verhält sich gleich |
| (die anderen beiden nehmen keine Argumente) | — | — | — |

> **Rückgabe**: `get_family` liefert eine flache Liste aus **Selbst + allen Nachfahren** (tiefensuchend, dedupliziert); `family_members_with_points` behält nur Objekte, die **tatsächlich Vertices besitzen** (Container selbst und leere Gruppen werden verworfen); `split` liefert „Selbst (falls es Punkte hat) + **direkte** Kinder“, die Grundlage von Indizierung und Iteration.

#### Beispiel: drei Traversierungen des Familienbaums

Eine äußere `Group` enthält eine `VGroup` aus zwei Quadraten, eine leere `Group` und ein einzelnes Quadrat: Was die drei Traversierungen jeweils zurückgeben, ist klar zu sehen, und schließlich wird jedes Objekt aus `family_members_with_points` eingefärbt — nur die drei echten Quadrate werden eingefärbt.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # innere Ebene: zwei Quadrate
        inner.arrange(RIGHT, buff=0.4)   # die innere Ebene anordnen
        empty = Group()   # leerer Container: kein einziger Vertex
        solo = Square(color=GREEN, side_length=1.0)   # einzelnes Quadrat
        outer = Group(inner, empty, solo)   # äußere Ebene: die innere Gruppe, die leere Gruppe, ein Quadrat
        inner.shift(LEFT * 2.2)   # die innere Gruppe nach links verschieben (kein arrange verwenden: die leere Gruppe ist null breit und sie würden zusammengedrückt)
        solo.shift(RIGHT * 2.2)   # das einzelne Quadrat nach rechts verschieben
        outer.shift(UP * 1.0)   # den gesamten Baum etwas anheben
        self.add(outer)   # den gesamten Baum zur Szene hinzufügen
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # Selbst + alle Nachfahren
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # nur diejenigen, die Vertices besitzen
        print("split =", [type(m).__name__ for m in outer.split()])   # Selbst (falls es Punkte hat) + direkte Kinder
        for i, m in enumerate(outer.family_members_with_points()):   # die Objekte, auf die shift/scale tatsächlich wirken
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # sie einzeln einfärben: nur die drei Quadrate werden eingefärbt
        win.play(Wait(0.6))   # 0,6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er baut einen dreistufigen Objektbaum auf (äußere `Group` → innere `VGroup` aus zwei Quadraten + leere `Group` + einzelnes Quadrat) und gibt dann, sobald er auf dem Bildschirm ist, das Ergebnis der drei Traversierungen aus:

- `get_family` flacht den gesamten Baum ab (einschließlich jedes Containers selbst).
- `family_members_with_points` lässt nur die drei Quadrate übrig, die Vertices besitzen.
- `split` sieht nur eine Ebene.

Schließlich werden die drei Quadrate in der Reihenfolge von `family_members_with_points` orange, gelb und lila eingefärbt — diejenigen, die auf dem Bildschirm ihre Farbe ändern, sind genau die drei, die „wirklich geometrische Daten besitzen“.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> Hinweis: Die Menge der Objekte, auf die geometrische Transformationen wie `shift` / `scale` / `rotate` tatsächlich wirken, ist `family_members_with_points()`, daher werden leere Container nicht gestreckt, und Text bewegt sich als Ganzes, während seine Glyph-Punktmenge folgt. Das Argument `recurse` von `get_family` ist dekorativ (nur die OpenGL-Version verwendet es); erwarten Sie nicht, dass die Übergabe von `False` Ihnen nur eine Ebene liefert.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (alle nehmen keine Argumente) | — | — | ein leerer Container (eine frisch erzeugte `Group`) hat 0 Punkte; geometrische Objekte wie `Square` besitzen Vertices; `Text` selbst hat 0 Punkte — diese liegen alle in seinen Glyph-Kindern |

> **Rückgabe**: `has_points` / `has_no_points` liefern `bool`, `get_num_points` liefert `int`.

#### Beispiel: Punktzahlen eines leeren Containers / eines Quadrats / von Text

Bei jedem der drei Objekte wird die Punktzahl abgefragt: Die leere `Group` ist durchweg „leer“, `Square` besitzt 16 Vertices, und `Text` selbst hat 0 Punkte, wobei die Punkte über seine Glyph-Kinder verteilt sind.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        g = Group()   # leerer Container
        sq = Square(color=BLUE, side_length=1.6)   # ein Quadrat mit Vertices
        txt = Text("points", font_size=36, color=YELLOW)   # Text: die Punkte liegen in seinen Glyph-Kindern
        sq.shift(LEFT * 3.2)   # das Quadrat nach links verschieben
        txt.shift(RIGHT * 2.4)   # den Text nach rechts verschieben
        self.add(sq, txt)   # beide Objekte zur Szene hinzufügen
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # durchweg "leer"
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # das Quadrat besitzt Vertices
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # die Punkte liegen in den Glyphen
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # beide Objekte einblenden
        win.play(Wait(0.5))   # 0,5 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er fragt die Punktzahlen der leeren `Group`, des `Square` und von `Text("points")` ab und gibt sie auf der Konsole aus — die leere Gruppe ist `has_points=False` / `has_no_points=True` / Anzahl 0; die Anzahl des Quadrats ist 16 (Form-Abtastpunkte); der Text **selbst** hat 0 Punkte, und nur das Glyph-Kind jedes Buchstabens besitzt Vertices. Das Quadrat und der Text werden auf dem Bildschirm eingeblendet, damit Sie die Konsolenzahlen den Objekten zuordnen können.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> Hinweis: Um die Gesamtzahl der Vertices eines komplexen Objekts zu zählen, verwenden Sie `get_all_points().shape[0]` (siehe [03-Messung](03-Messung-Größen-und-Positionen-lesen.md)), statt `get_num_points` direkt auf `Text` aufzurufen — Letzteres sagt Ihnen nur 0. Diese drei Methoden sind reine Abfragen und ändern keinen Zustand.

### set

```python
def set(**kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | any | — | „Attributname=Wert“-Paare, äquivalent zum einzelnen Schreiben von `mob.foo = v`; **akzeptiert** Attribute, die tatsächlich auf dem Objekt existieren, wie `width=`, `color=`, `fill_opacity=` |

> **Rückgabe**: `self`, verkettbar. Hauptsächlich mit `.animate` verwendet (siehe [07-Die-.animate-Syntax](07-Die-.animate-Syntax.md)): `win.play(rect.animate.set(width=7))`. Die veralteten `mob.get_foo()` / `mob.set_foo(v)` funktionieren weiterhin, geben aber eine `DeprecationWarning` aus; bevorzugen Sie den Attributzugriff oder `set`.

#### Beispiel: `set` mit `.animate`

`rect.animate.set(width=..., color=...)` ändert mehrere Attribute gleichzeitig und spielt einen Übergang ab; ein `set` ohne `animate` ändert sofort; anschließend zeigt das veraltete `set_width` die `DeprecationWarning`.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # ein Rechteck
        self.add(rect)   # es zur Szene hinzufügen
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # "set" mit animate: mehrere Attribute gleichzeitig ändern
        rect.set(fill_opacity=1.0)   # ohne "animate" wirkt die Änderung sofort
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # durch Zurücklesen der Attribute überprüfen
        with warnings.catch_warnings(record=True) as w:   # das veraltete get_foo / set_foo gibt eine Warnung aus
            warnings.simplefilter("always")
            rect.set_width(4.0)   # veralteter Stil: funktioniert, gibt aber eine DeprecationWarning aus
            print("legacy warning =", [str(x.message)[:24] for x in w])   # einen Blick auf den Warnungstext werfen
        win.play(Wait(0.5))   # 0,5 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Ein halbtransparentes blaues Rechteck erscheint auf dem Bildschirm. `rect.animate.set(width=5.0, color=ORANGE)` fasst „breiter werden“ und „orange werden“ zu **einer** Übergangsanimation zusammen; anschließend ist `rect.set(fill_opacity=1.0)` ohne `animate` eine direkte Zuweisung, die sofort wirkt. Die Konsole gibt die zurückgelesenen `width` / `color` aus, um die Änderung zu überprüfen. Schließlich ändert das veraltete `rect.set_width(4.0)` die Breite einmal, und der von ihm ausgegebene `DeprecationWarning`-Text wird abgefangen und ausgegeben.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> Hinweis: Die Attribute in `.animate.set(...)` müssen zwischen Start- und Endzustand interpolierbar sein (Zahlen und Farben sind in Ordnung); ein String-Attribut kann nur sofort springen. `set` führt keine Gültigkeitsprüfung durch, daher ist ein falsch geschriebener Attributname einfach eine gewöhnliche dynamische Zuweisung — keine Reaktion auf dem Bildschirm und kein Fehler zum Nachverfolgen. Wenn Sie sich nicht sicher sind, ob ein Attribut existiert, führen Sie `dir(mob)` aus, um einen Blick darauf zu werfen.

### set_default (Klassenmethode)

```python
def set_default(**kwargs: Any) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | any | — | `__init__`-Schlüsselwortargumente, die überschrieben werden sollen, z. B. `side_length=1.0` |

> **Rückgabe**: `None`. Ändert den Standardwert für nachfolgende Konstruktionen **dieser Klasse**; betrifft nur danach erzeugte Objekte, niemals bestehende. Der Aufruf ohne Argumente **stellt die ursprünglichen Standardwerte wieder her**.

#### Beispiel: `set_default` ändert die Standard-Seitenlänge

Ein Quadrat konstruieren → die Standard-Seitenlänge von `Square` auf 1 und die Farbe auf Gelb ändern → ein weiteres konstruieren (mit den neuen Standardwerten) → ohne Argumente aufrufen, um wiederherzustellen → noch eines konstruieren; die drei Quadrate werden für den Vergleich in einer Reihe angeordnet.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        before = Square()   # Standardquadrat: Seitenlänge 2, weiß
        Square.set_default(side_length=1.0, color=YELLOW)   # die Standard-Seitenlänge von "Square" auf 1 und die Standardfarbe auf Gelb ändern
        after = Square()   # das neue Objekt verwendet die neuen Standardwerte
        Square.set_default()   # ohne Argumente aufgerufen: die ursprünglichen Standardwerte wiederherstellen
        back = Square()   # noch eines konstruieren: zurück zu den Standardwerten
        trio = VGroup(before, after, back)   # die drei Quadrate als eine Gruppe
        trio.arrange(RIGHT, buff=0.8)   # anordnen, damit der Größenunterschied deutlich wird
        self.add(trio)   # sie zur Szene hinzufügen
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # die gesamte Gruppe einblenden
        win.play(Wait(0.5))   # 0,5 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird ein weißes Quadrat mit den Standardwerten konstruiert (die Standard-Seitenlänge von `Square` ist **2**), dann ändert `Square.set_default(side_length=1.0, color=YELLOW)` die Konstruktionsstandardwerte von `Square`, und das direkt danach konstruierte Quadrat ist ein kleines gelbes. Der Aufruf `Square.set_default()` ohne Argumente stellt die ursprünglichen Standardwerte in einem Schritt wieder her, und das dritte Quadrat ist wieder ein großes weißes. Die drei Quadrate werden in einer Reihe angeordnet und eingeblendet, und die Konsole gibt die Seitenlängen `2.0 1.0 2.0` aus — bereits konstruierte Objekte sind nicht betroffen, nur die danach konstruierten verwenden die neuen Standardwerte.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> Hinweis:
>
> - `set_default` ist eine **globale Änderung auf Klassenebene** und wirkt sich weiter auf den gesamten späteren Code aus; denken Sie daran, sie mit `set_default()` wiederherzustellen oder die alten Werte manuell wieder zu übergeben.
> - Sie hat keine Auswirkung auf bestehende Objekte; um bestehende Objekte in Massen zu ändern, verwenden Sie eine Instanzmethode wie `set` oder `set_color`.
> - Die Standard-Seitenlänge von `Square` ist 2, nicht 1; planen Sie das Layout nicht mit einer angenommenen Größe.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | nur `init_colors`: ob die Farbe entlang der Familie nach unten weitergegeben werden soll |

> **Rückgabe**: Alle geben `self` zurück. Dies sind die drei Hooks, die im Konstruktor der Reihe nach aufgerufen werden: `points` leeren → Form erzeugen → Stil aus `color` initialisieren. **Sie müssen sie nur überschreiben, wenn Sie eine benutzerdefinierte `Mobject`-Unterklasse schreiben**; normale Skripte rufen sie nie auf.

#### Beispiel: eine benutzerdefinierte Unterklasse und die drei Hooks

Eine benutzerdefinierte `WideCircle` überschreibt `generate_points`, um einen Kreis zu einer breiten Ellipse zu strecken; ein einfacher Kreis zum Vergleich wird manuell durch „Leeren → Neu erzeugen → Neu einfärben“ geführt, wobei man beobachtet, wie er verschwindet und am Ursprung wieder erscheint.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # benutzerdefinierte Unterklasse: die Form in einem Konstruktions-Hook ändern
    def generate_points(self):   # der Konstruktor ruft dies auf, um die Form zu erzeugen
        super().generate_points()   # zuerst die Standardform von "Circle" erzeugen
        self.stretch(1.6, 0)   # dann horizontal zu einer "breiten Ellipse" strecken


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        wc = WideCircle(radius=0.9, color=GREEN)   # benutzerdefinierte Unterklasse: nach der Erzeugung gestreckt
        c = Circle(radius=0.9, color=BLUE)   # ein einfacher Kreis zum Vergleich
        duo = VGroup(wc, c)   # die beiden Kreise als eine Gruppe
        duo.arrange(DOWN, buff=0.6)   # sie vertikal stapeln
        self.add(duo)   # sie zur Szene hinzufügen
        win.play(FadeIn(duo), run_time=0.5)   # einblenden: die breite Ellipse ist oben
        c.reset_points()   # alle Vertices löschen: der Kreis verschwindet
        win.play(Wait(0.5))   # 0,5 s pausieren, um das Verschwinden zu sehen
        c.generate_points()   # die Form neu erzeugen: der Standardkreis erscheint wieder am Ursprung
        c.init_colors()   # den Stil aus "color" neu initialisieren
        win.play(Wait(0.5))   # 0,5 s pausieren, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die benutzerdefinierte `WideCircle` überschreibt `generate_points`, erzeugt zuerst den Standardkreis und streckt ihn dann horizontal um das 1,6-Fache, sodass das obere Objekt auf dem Bildschirm eine breite Ellipse und der untere einfache Kreis der Vergleich ist. Anschließend werden die drei Hooks der Reihe nach auf dem einfachen Kreis aufgerufen:

- `reset_points()` löscht die Vertices (der Kreis verschwindet sofort).
- `generate_points()` erzeugt die Form neu.
- `init_colors()` färbt ihn anhand von `color` neu ein.

Der Kreis erscheint wieder am **Ursprung** (`generate_points` erzeugt eine Form um den Ursprung und erinnert sich nicht an die alte Position).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> Hinweis: `generate_points` funktioniert nur dort, wo eine Unterklasse es **wirklich überschreibt**: `Circle` / `Arc` erzeugen ihre Form in einem Hook, daher funktionieren sowohl das Überschreiben als auch das erneute Aufrufen; `Square` / `Triangle` / `Polygon` setzen ihre Punkte direkt in `__init__`, und `generate_points` der Basisklasse ist ein No-op, sodass der Aufruf von `reset_points()` und danach `generate_points()` bei ihnen die Form **nicht** zurückbringt (gemessen mit 0.21). Außerdem sitzt eine neu erzeugte Form am Ursprung und ihr Vertex-Layout kann sich ändern; um Position und Stil zu behalten, fügen Sie selbst `move_to` / `init_colors` hinzu.

---

Siehe auch: [Konstruktion und Container](01-Konstruktion-Container-und-add-remove.md) · [Stil und Farbe](05-Stil-und-Farbe-Mobject-Ebene.md)
