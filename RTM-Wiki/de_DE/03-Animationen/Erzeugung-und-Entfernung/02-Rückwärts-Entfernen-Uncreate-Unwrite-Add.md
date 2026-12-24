# Rückwärts-Entfernen: Uncreate / Unwrite / Add

Dieser Abschnitt behandelt die Klassen, die unter „Rückwärts-Entfernen“ eingeordnet sind:

- `Uncreate`: rückwärts abgespieltes `Create`.
- `Unwrite`: simuliert das händische Löschen von Text.
- `Add`: die animierte Version von „in die Szene setzen“ — es löscht nichts, steuert aber wie die beiden oben das Betreten und Verlassen der Szene durch eine Animation und kann auf einer Zeitleiste sequenziert werden.

## Parameter

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

Erbt von `Uncreate(Create)`. Es ist rückwärts abgespieltes `Create`: Es **löscht ein bereits gezeichnetes Objekt rückwärts entlang des Pfads** und entfernt das Objekt standardmäßig am Ende aus der Szene. Der Unterschied zu `FadeOut`: Es ist ein „umgekehrtes Neuzeichnen“, das den Konturpfad offenlegt, während `FadeOut` die Deckkraft des Ganzen ausblendet.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(erforderlich) | das zu löschende Vektorobjekt |
| `reverse_rate_function` | `bool` | `True` | rückwärts abspielen. Seit 2026-10-16 standardmäßig die Kurve `smooth(1-t)` von CE (dieser Parameter kann explizit übergeben werden); es ist kein linearer Rückwärtslauf mehr |
| `remover` | `bool` | `True` | am Ende aus der Szene entfernen; **nicht empfohlen**, ihn auf `False` zu setzen (nach dem Löschen ist Verbleib in der Szene meist nicht gewünscht) |
| `introducer` | `bool` | `False` | Die RTM-Version **akzeptiert** ihn (er läuft über den Standardwert `False` von `Animation`; explizites Übergeben von `True` wirkt) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | gleiche Standardwerte wie bei `Create` |
| Übrige | — | — | gemeinsame Parameter von `Create`/`Animation` (`rate_func=smooth` usw.) |

> **Rückgabe**: eine `Uncreate`-Instanz.

#### Beispiel: zuerst zeichnen, dann rückwärts entlang des Pfads löschen

Zuerst zeichnet `Create` ein blaues Quadrat, dann werden die fünf `Uncreate`-Parameter einzeln benannt, um es rückwärts abzuspielen und zu löschen, wobei es am Ende aus der Szene entfernt wird.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label "Uncreate"
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # das blaue Quadrat, das zuerst gezeichnet und später gelöscht wird
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # zuerst das Quadrat zeichnen
        win.play(
            Uncreate(sq,                            # Parameter "mobject"
                     reverse_rate_function=True,    # Parameter "reverse_rate_function": rückwärts abspielen
                     remover=True,                  # Parameter "remover": aus der Szene entfernt, sobald gelöscht
                     lag_ratio=1.0,                 # Parameter "lag_ratio"
                     run_time=2.0,                  # Parameter "run_time"
                     rate_func=smooth),             # Parameter "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zuerst zeichnet `Create(sq, run_time=1.0)` das blaue Quadrat vollständig, dann löscht `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` rückwärts entlang desselben Pfads — auf dem Bildschirm „verschwindet es Strich für Strich“, und das ganze Quadrat verlässt die Szene, sobald es gelöscht ist. Die Rückwärtswiedergabe kommt von `reverse_rate_function=True` (es ist der Standardwert; er wird hier nur einzeln benannt, um es deutlich zu machen).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

Erbt von `Unwrite(Write) ← DrawBorderThenFill(Animation)`. Es simuliert das händische Löschen von Text/Formen: Das Bild geht **von vollständig → verschwunden** (`_apply_two_phase` berechnet `rate_func(1 - sub_alpha)` von Hand).

`reverse` entscheidet nur, **von welchem Ende gelöscht wird** — `True` (Standard) löscht zuerst das letzte Submobject, `False` beginnt beim ersten Submobject. `run_time` **hat explizit den Standardwert `1.0`** (die RTM-Version übernimmt nicht das „aus der Länge wählen“ von `Write`), und `lag_ratio` wird bei Nichtübergabe weiterhin automatisch als `min(4/length, 0.2)` gewählt.

Das geerbte `DrawBorderThenFill.interpolate` **liest `reverse_rate_function`** (es kehrt zuerst `alpha` um und übergibt es dann der obigen Rückwärtsberechnung), daher kehrt die Übergabe von `True` das Bild noch einmal um.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(erforderlich) | das zu löschende Objekt |
| `rate_func` | `Callable` | `linear` | **nicht empfohlen zu ändern**: Löschen mit konstanter Geschwindigkeit entspricht am besten der Intuition von „händischem Löschen“ |
| `reverse` | `bool` | `True` | `True`: vom letzten Submobject löschen; `False`: vom ersten. In der RTM-Version **zieht `reverse` `remover` nicht mehr mit** (`remover` steht in der nächsten Zeile) |
| `run_time` | `float` | `1.0` | **akzeptiert** jede positive Zahl. Die RTM-Version **hartcodiert den Standardwert auf `1.0`** und wählt nicht aus der Länge |
| `lag_ratio` | `float \| None` | `None` (→ automatisch) | **akzeptiert** `0`~`1`; bei Nichtübergabe ist es `min(4/max(1,length), 0.2)` |
| `remover` | `bool` | `False` | In der RTM-Version ist er standardmäßig **immer `False`** und **nicht mehr mit `reverse` verknüpft**. Auf der RTM-Seite werden Fortschritt von Kontur/Submobject auf 0 gesetzt, sodass es unsichtbar wird, aber `Unwrite` hat kein eigenes `clean_up_from_scene` (die Basisklasse ist `pass`), daher **wird es am Ende nicht aus der Szene gelöst** — selbst explizites Übergeben von `remover=True` kann es nicht lösen, nur der Attributwert ändert sich |
| `reverse_rate_function` | `bool` | `False` | laut Messung **funktioniert** (das geerbte `DrawBorderThenFill.interpolate` kehrt zuerst `alpha` damit um und übergibt es dann der Rückwärtsberechnung): Der Standardwert `False` = von vollständig nach verschwunden löschen; Übergabe von `True` kehrt noch einmal um, sodass das Bild zurück zu „von nichts zu vollständig“ geht. Die RTM-Version verwendet standardmäßig `False`, die ManimCE-Version `True` (die beiden Standardwerte sind entgegengesetzt); das fertige `unwrite` auf dieser Seite verwendet die **auf oberster Ebene importierte CE-Version** (siehe Hinweis „import“ oben), daher richtet es sich Frame für Frame an CE aus und impliziert nicht, dass die Zwischenframes der RTM-Version ebenfalls Frame für Frame übereinstimmen |
| Übrige | — | — | gemeinsame Parameter von `Write`/`DrawBorderThenFill`/`Animation` |

> **Rückgabe**: eine `Unwrite`-Instanz.

#### Beispiel: händisches Löschen mit konstanter linearer Geschwindigkeit, reverse=False löscht vom Anfang

Zuerst „Goodbye Manim“ ausschreiben, dann mit dem nicht standardmäßigen `reverse=False` vom ersten Buchstaben an händisch löschen, wobei `run_time`/`lag_ratio` die automatischen Werte explizit überschreiben.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label "Unwrite"
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # der Text, der zuerst geschrieben und später gelöscht wird
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # zuerst den Text schreiben
        win.play(
            Unwrite(txt,                            # Parameter "vmobject"
                    rate_func=linear,               # Parameter "rate_func": händisches Löschen mit konstanter Geschwindigkeit
                    reverse=False,                  # Parameter "reverse": nicht standardmäßig, vom Anfang löschen
                    run_time=2.3,                   # Parameter "run_time"
                    lag_ratio=0.2),                 # Parameter "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zuerst schreibt `Write(txt, rate_func=linear, run_time=1.0)` „Goodbye Manim“ aus, dann löscht `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` händisch; `reverse=False` ist die nicht standardmäßige Richtung — vom **ersten** Submobject löschen (der Standardwert `True` löscht vom letzten). Die RTM-Version entfernt es am Ende **nicht** automatisch aus der Szene (`remover` ist immer `False`, er setzt nur den Fortschritt auf 0), daher bleibt der Text nach dem Löschen auf dem Bildschirm sichtbar.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> Hinweis: Die Umkehrung von `Unwrite` wird innerhalb der Klasse von Hand als `rate_func(1-alpha)` berechnet. Obwohl `reverse_rate_function` kein Parameter von `Unwrite` selbst ist, liest die Vererbungskette ihn: Der Standardwert `False` löscht von vollständig nach verschwunden, und die Übergabe von `True` kehrt noch einmal um (siehe Parametertabelle). In der RTM-Version **hat `run_time` standardmäßig den hartcodierten Wert `1.0`** und wird nicht aus der Länge gewählt; `lag_ratio` bleibt bei Nichtübergabe automatisch.
>
> Die `Uncreate` / `Unwrite` / `Create` / `Write` der Demo auf dieser Seite werden aus der **obersten Ebene** von `real_time_manim` importiert; die **RTM-Version muss `from real_time_manim.vulkan_bind import` verwenden**, und die beiden Versionen haben mehrere entgegengesetzte Standardwerte. Das Beispiel übergibt explizit `run_time=1.4, lag_ratio=0.2` und `reverse=False`, daher ist die Bildrichtung dieselbe.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

Erbt von `Add(Animation)`. Es ist die Animationsversion davon, einen oder mehrere Mobjects **sofort in die Szene zu setzen**, äquivalent zu `Scene.add`, aber weil es eine Animation ist, kann es durch `Succession`/`AnimationGroup` kombiniert und auf einer Zeitleiste sequenziert werden. Mehrere Mobjects werden zu einem `Group` zusammengefasst; der Standardwert `run_time=0.0` bedeutet „Einfügen ist Abschluss“, und `run_time>0` macht daraus „nach dem Einfügen so lange bleiben“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(erforderlich) | eines oder mehrere; mehr als 1 wird intern in eine `Group` verpackt |
| `run_time` | `float` | `0.0` | wie lange nach dem Hinzufügen geblieben wird (das Einfügen selbst ist augenblicklich). **akzeptiert** `0` oder jede positive Zahl |
| `introducer` | `bool` | `False` | Das `Add` der RTM-Version **korrigiert diesen Parameter nicht** (er läuft über den Standardwert `False` von `Animation`; explizites Übergeben von `True` wirkt) |
| Übrige | — | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: eine `Add`-Instanz.

#### Beispiel: Add auf einer Succession-Zeitleiste sequenziert, sofortiges Hinzufügen vs. halbe Sekunde Halten

Drei Punkte in einem gelben Kasten betreten die Szene in zwei Stapeln: Der grüne Punkt wird mit `run_time=0.0` sofort hinzugefügt, und nach 0,4 Sekunden werden der rote und der blaue Punkt in eine `Group` verpackt, gemeinsam hinzugefügt und eine halbe Sekunde gehalten — alles auf einer `Succession`-Zeitleiste sequenziert.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # der gelbe Kasten, der die Punkte enthält
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # der erste hinzuzufügende Punkt
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # der zweite hinzuzufügende Punkt
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # in derselben Gruppe wie "dot_b" hinzugefügt
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # den gelben Kasten zeichnen
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # Parameter "run_time=0.0": sofort hinzugefügt
                Wait(0.9),                          # 0,5.5 s Pause
                Add(dot_b, dot_c, run_time=1.0),    # mehr als 1 wird in eine Group verpackt; run_time=0.5 hält eine halbe Sekunde
            ),
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Nachdem der gelbe Kasten gezeichnet wurde, reiht eine `Succession` drei Schritte auf — `Add(dot_a, run_time=0.0)` bringt den grünen Punkt sofort in die Szene (Einfügen ist Abschluss), `Wait(0.4)` wartet 0,4 Sekunden, und `Add(dot_b, dot_c, run_time=0.5)` verpackt den roten und den blauen Punkt in eine `Group`, fügt sie gemeinsam hinzu und hält eine halbe Sekunde. Die drei Punkte erscheinen jeweils erst, wenn ihr eigener Zeitpunkt erreicht ist, und stellen so sauber `run_time=0` (sofort) `run_time>0` (Halten nach dem Hinzufügen) gegenüber.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> Hinweis: Zwei oder mehr Mobjects werden von `Add` in eine `Group` verpackt und als eine Animation abgespielt (im Beispiel `dot_b` und `dot_c`).
>
> Die Demo auf dieser Seite behält den Stil bei, `Add` / `Succession` aus `real_time_manim.vulkan_bind` zu importieren. Das frühere Interop-Problem — „manim `Succession` mit einem RTM `Wait` löste `TypeError` aus, und manim `Add` wurde nicht in die Szene registriert“ — **wurde behoben** (`window/patches.py`: `prepare_animation`-Neubindung in den Kompositions-/Szenenmodulen + Semantik-Brücke von `_RtmAnimationAdapter` + Erkennung von manim `Add`, Test `tests/test_gap_interop.py`), und der Import beider aus `manim` funktioniert jetzt ebenfalls. `win.play(Add(x))` direkt abzuspielen ist äquivalent zu `self.add(x)`, kann aber `run_time` annehmen.

---

Siehe auch: [Create und die Zeichenfamilie](01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Teilmengen aufdecken](03-Submobjects-nacheinander-enthüllen-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [Die Fade-Familie](../Überblendungen/01-Die-Fade-Familie-FadeIn-FadeOut.md)
