# Die Fade-Familie: FadeIn / FadeOut

Die am häufigsten verwendeten Einblend- und Verschwinde-Animationen: `FadeIn` blendet von „vollständig transparent + (optionalem) Offset/Skalierung“ in den Normalzustand ein, `FadeOut` blendet umgekehrt aus und entfernt sich automatisch aus der Szene; `shift` / `target_position` / `scale` verbinden sich zu einem kombinierten Effekt aus Verschiebung, Skalierung und Deckkraft.

## Parameter

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Im Quelltext: `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (RTMs eigene Implementierung, `real_time_manim/animations/fade_in.py`). Die Zeile oben ist die **tatsächlich verwendbare zusammengeführte Signatur**, in beiden Versionen identisch.

Erbt von `FadeIn(Animation)`. Die drei optionalen Parameter decken jeweils eine Sache ab:

- `shift` bestimmt die Richtung;
- `target_position` bestimmt die Startposition;
- `scale` bestimmt die Startgröße.

Auf der RTM-Seite ist `introducer` **nicht fixiert** (Standard `False`; wird explizit `True` übergeben, wirkt das und ist harmlos).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(erforderlich) | eines oder mehrere (mehr als 1 wird in eine `Group` verpackt). Mindestens eines übergeben: die CE-Version wirft `ValueError("At least one mobject must be passed.")`, während RTMs eigene Version bei einem leeren `mobjects` keinen Fehler wirft und einfach kein Objekt zum Animieren hat |
| `shift` | `np.ndarray \| None` | `None` | der Verschiebungsvektor beim Einblenden (tritt aus `-shift` ein). **akzeptiert** `UP`/`DOWN`/`LEFT`/`RIGHT`/jeden Vektor; bei `None` und ohne `target_position` ist er `ORIGIN` (eine reine Deckkraftänderung) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | die Startposition des Einblendens. **akzeptiert** Koordinaten oder ein Mobject (nimmt dessen **Zentrum** und berechnet automatisch `shift = target_position - mobject.get_center()`) |
| `scale` | `float` | `1` | der Startskalierungsfaktor: blendet ein, während von `scale`-facher Größe zurück auf die Originalgröße skaliert wird. **akzeptiert** jede positive Zahl. Seit 2026-10-16 wirkt er auch auf **Blatt-VMobjects** (`Circle`/`Square`/`Dot`) (zuvor funktionierte er nur auf Containern mit Submobjects, Blätter wurden stillschweigend ignoriert) |
| `introducer` | `bool` | `False` | auf der RTM-Seite **nicht fixiert** und kann übergeben werden (Standard `False`) |
| rest | — | — | `Animation`-gemeinsame Parameter (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). RTMs eigenes `FadeIn` **ist keine `Transform`-Unterklasse** und hat keine `path_arc` / `path_func`-Parameter (werden sie übergeben, werden sie von `**kwargs` verschluckt und haben keine Wirkung) |

> **Rückgabe**: eine `FadeIn`-Instanz.

#### Beispiel: die drei Einblendstile shift / scale / target_position

Das Quadrat `FadeIn(sq, shift=DOWN, scale=0.5, ...)` wächst in halber Größe von unten an seinen Platz zurück, und der Kreis `FadeIn(ci, target_position=ORIGIN, ...)` gleitet aus der Bildmitte herein.

Dieselbe Zeile benennt außerdem die `Animation`-gemeinsamen Parameter `run_time` / `lag_ratio` / `name` usw. einzeln und packt die beiden `FadeIn`s in ein einziges `win.play`, um gemeinsam fertig zu werden.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # Demo-Objekt "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # Demo-Objekt "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        win.play(
            FadeIn(sq,                               # eines der "*mobjects"
                   shift=DOWN,                       # Parameter "shift": tritt von unten ein
                   scale=0.5,                        # Parameter "scale": wächst von halber Größe auf volle Größe zurück
                   run_time=1.8,                     # Parameter "run_time"
                   lag_ratio=0.0,                    # Parameter "lag_ratio"
                   name="FadeIn(Square)",            # Parameter "name"
                   suspend_mobject_updating=True,    # Parameter "suspend_mobject_updating"
                   reverse_rate_function=False,      # Parameter "reverse_rate_function"
                   use_override=True),               # Parameter "use_override"
            FadeIn(ci,                               # das zweite der "*mobjects" (eine weitere Instanz)
                   target_position=ORIGIN,           # Parameter "target_position": gleitet aus der Mitte herein
                   run_time=1.8),                    # Parameter "run_time"
            run_time=1.8, rate_func=smooth,          # "rate_func" auf play-Ebene
        )
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das Label zeigt zuerst den vollständigen Aufruf an, danach blenden die beiden Objekte getrennt ein.

- Das Quadrat „wächst“ in halber Größe von unten an seinen Platz zurück — `shift` liefert die Richtung, `scale` die Startgröße.
- Der Kreis gleitet aus der Bildmitte `ORIGIN` herein — `target_position` liefert den Startpunkt.

In den Klammern sind `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` allesamt `Animation`-gemeinsame Parameter; eine zeilenweise Erklärung findet sich unter [Lebenszyklus und gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md). Wenn das Einblenden abgeschlossen ist, bleiben die Objekte unverändert in der Szene.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Wie bei `FadeIn`: RTMs eigenes `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)`, wobei die drei optionalen Parameter von der Elternklasse `_Fade` übernommen werden. Die Zeile oben ist die **tatsächlich verwendbare zusammengeführte Signatur**, in beiden Versionen identisch.

Erbt von `FadeOut(Animation)`. Das Objekt **blendet aus**, bis es verschwindet, und wird nach Abschluss automatisch aus der Szene entfernt.

`remover=True` ist in RTMs eigener Version ein **fester Wert**: Sie ruft zuerst `super.__init__` auf und überschreibt dann `self.remover = True`, sodass ein übergebenes `remover=False` überschrieben wird.

Etwas wie `shift=UP*2` kann einen „Weggleiten“-Effekt erzeugen, und `target_position=other` kann ein Objekt zu einem anderen Objekt hin ausblenden lassen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(erforderlich) | eines oder mehrere (mehr als 1 wird in eine `Group` verpackt). Mindestens eines übergeben: die CE-Version wirft `ValueError`, während RTMs eigene Version keinen Fehler wirft, aber kein Objekt zum Animieren hat |
| `shift` | `np.ndarray \| None` | `None` | der Verschiebungsvektor beim Ausblenden (gleitet in diese Richtung hinaus). **akzeptiert** dasselbe wie `FadeIn`; bei `None` und ohne `target_position` ist er `ORIGIN` (an Ort und Stelle ausblenden) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | die Endposition des Ausblendens. **akzeptiert** Koordinaten oder ein Mobject (nimmt das Zentrum und berechnet `shift` automatisch) |
| `scale` | `float` | `1` | der Endskalierungsfaktor: schrumpft während des Ausblendens auf `scale`-fache Größe. **akzeptiert** jede positive Zahl. Seit 2026-10-16 wirkt er auch auf **Blatt-VMobjects** (wie bei `FadeIn`) |
| rest | — | — | wie bei `FadeIn`: `Animation`-gemeinsame Parameter (`introducer` ist standardmäßig `False` und kann übergeben werden, `remover` ist **fixiert auf `True`**). RTMs eigene Version hat zusätzlich die interne Methode `_park_opacity(mob, value)` (sie legt die Animations-Deckkraft auf dem Knoten ab, den der Paint-Durchlauf besucht, sodass nur Unterklassen mit losgelösten Wrappern sie überschreiben müssen), ein nicht-öffentlicher Parameter |

> **Rückgabe**: eine `FadeOut`-Instanz.

#### Beispiel: shift-Weggleiten / scale-Schrumpfen / target_position-Ausblenden

Das Quadrat und der Kreis, die vom vorherigen Abschnitt übrig geblieben sind, werden zuerst statisch in die Szene gesetzt und dann mit zwei `FadeOut`s demonstriert:

- `FadeOut(sq, shift=UP, ...)` lässt das Quadrat nach oben gleiten;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` lässt den Kreis auf 30 % schrumpfen, während er zur Mitte hin ausblendet.

Auch das Austauschlabel wird mit einem `FadeOut` durch ein neues ersetzt.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel herausschreiben

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # das vom vorherigen Abschnitt übrig gebliebene Signaturlabel
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # das auszublendende Objekt "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # das auszublendende Objekt "ci"
        self.add(lab1, sq, ci)   # die Demo-Objekte zuerst statisch in die Szene setzen (der Star dieses Beispiels ist "FadeOut")
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # das Austauschlabel (an derselben Stelle wie lab1)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # das alte Label blendet aus und das neue wird an Ort und Stelle getauscht
        win.play(
            FadeOut(sq,                              # eines der "*mobjects"
                    shift=UP,                        # Parameter "shift": gleitet nach oben hinaus
                    run_time=1.7,                    # Parameter "run_time"
                    lag_ratio=0.0),                  # Parameter "lag_ratio"
            FadeOut(ci,                              # das zweite der "*mobjects"
                    scale=0.3,                       # Parameter "scale": schrumpft während des Ausblendens auf das 0.3-Fache
                    target_position=ORIGIN,          # Parameter "target_position": blendet zur Mitte hin aus
                    run_time=1.7,                    # Parameter "run_time"
                    name="FadeOut(Circle)"),         # Parameter "name"
            run_time=1.7, rate_func=linear,          # "rate_func" auf play-Ebene
        )
        win.play(FadeOut(l3), run_time=0.9)   # auch das Label blendet aus
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das „Ergebnis“ des vorherigen Abschnitts wird mit `self.add` direkt in die Szene gesetzt (der Star dieses Abschnitts ist das Ausblenden, daher muss der Eintritt nicht erneut vorgespielt werden), und ein `FadeOut(lab1)` zu Beginn tauscht das alte Label gegen ein neues aus.

Dann gleitet das Quadrat mit `shift=UP` nach oben, und der Kreis schrumpft mit `scale=0.3` auf 30 % und blendet mit `target_position=ORIGIN` zur Mitte hin aus.

Wenn `FadeOut` fertig ist, entfernt es das Objekt automatisch aus der Szene (`remover=True`), sodass das Bild nach dem abschließenden Ausblenden des Labels sauber schließt.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### Manueller „Seitentausch“: `AnimationGroup` eins zu eins

Die klassische Seitentausch-Redewendung des Handbuchs: `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` tauscht das alte Objekt nach oben hinaus, während die neuen Objekte gleichzeitig von unten hereintauschen (siehe [AnimationGroup und Lag-Ratios](../Komposition/01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap.md) für die eigenen Parameter von `AnimationGroup` und weitere Verwendungen).

Das von der obersten Ebene von `real_time_manim` importierte `AnimationGroup` funktioniert unter RTM normal, und das Beispiel verwendet es. RTMs **eigene Version** hat diese Kombination zuvor zu „tauscht wie gewohnt aus, aber der Eintausch fehlt“ gemacht; das wurde am 2026-10-16 behoben, und beide Versionen funktionieren jetzt (siehe den Hinweis unten).

#### Beispiel: eines tauscht aus, eines tauscht ein

Ein rotes Quadrat wird zuerst mit `Create` gezeichnet, dann tauscht ein `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` es gegen „gelber Kreis + grünes Dreieck“ aus.

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel herausschreiben

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Kombinations-Signaturlabel
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # das auszutauschende rote Quadrat "x"
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # Eintausch-Objekt eins: gestapelt an "x"' ursprünglicher Position
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # Eintausch-Objekt zwei
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # Label blendet von unten ein
        win.play(Create(x), run_time=1.3)   # zuerst das auszutauschende Quadrat zeichnen
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # austauschen: gleitet nach oben hinaus
                FadeIn(ya, yb, shift=UP),            # eintauschen: die neuen Objekte blenden von unten ein
                lag_ratio=0.0,                       # Parameter "lag_ratio": steigen und fallen gemeinsam
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `AnimationGroup` packt das „Austauschen“ und das „Eintauschen“ in dasselbe `win.play`, und `lag_ratio=0.0` lässt die beiden Hälften gemeinsam steigen und fallen — im Video gleitet das rote Quadrat nach oben davon, während der gelbe Kreis und das grüne Dreieck an „x“‘ ursprünglicher Position von unten einblenden, visuell wie eine alte Karte, die durch neue Karten ersetzt wird.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> Hinweis:
>
> - `FadeIn`/`FadeOut`'s `introducer`/`remover` sind **in der CE-Version** feste Konstruktorwerte, also nicht explizit übergeben (das ist ein `TypeError`); RTMs eigene Version akzeptiert `FadeIn(introducer=...)`.
> - `FadeTransform` / `FadeTransformPieces` gehören zum Kapitel „Transforms“ und stehen nicht auf dieser Seite.

Nicht demonstrierbar:

- `introducer`: RTMs eigenes `FadeIn` **fixiert** ihn **nicht**, und er kann übergeben werden (Standard `False`); nur die CE-Version fixiert ihn auf `True`, und ein Übergeben ist ein `TypeError`; zwischen den beiden Versionen gibt es keinen Bildunterschied. `FadeOut`s `remover` ist auf beiden Seiten fixiert auf `True`, kein Unterschied.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: RTMs eigene `FadeIn`/`FadeOut` sind keine `Transform`-Unterklassen und haben keinen dieser Parameter (werden sie übergeben, werden sie verschluckt und sind bei einem reinen Ein-/Ausblenden nicht sichtbar).
- leeres `*mobjects`: die CE-Version wirft `ValueError`, RTMs eigene Version wirft keinen Fehler, und keine von beiden hat ein sichtbares Bild.

---

Siehe auch: [Lebenszyklus und gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md) · [Create und die Zeichen-Familie](../Erzeugung-und-Entfernung/01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Umgekehrtes Entfernen](../Erzeugung-und-Entfernung/02-Rückwärts-Entfernen-Uncreate-Unwrite-Add.md)
