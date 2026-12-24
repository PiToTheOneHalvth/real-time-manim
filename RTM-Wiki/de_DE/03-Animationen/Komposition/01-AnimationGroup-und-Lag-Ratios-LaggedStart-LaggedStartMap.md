# AnimationGroup und Lag-Ratios: LaggedStart / LaggedStartMap

Die erste Hälfte des Handbuchkapitels „8. Animationen zusammensetzen“: das grundlegende Kompositionstool, das mehrere Animationen als eine abspielt, sowie seine beiden gestaffelten Streaming-Varianten.

`AnimationGroup` verwendet RTMs eigene Implementierung. `LaggedStart` / `LaggedStartMap` stehen nicht auf RTMs eigener Exportliste; sie verwenden manims native Klassen, die über RTMs Timeline gerendert werden, und sowohl die Streaming-Staffelung als auch die Batch-Animations-Effekte wurden als identisch gemessen.

## Parameter

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

Erbt von `AnimationGroup(Animation)`, Quelle `animation/composition.py`. Es spielt mehrere Animationen **als eine Animation** ab: Bei `run_time=None` ist die Gesamtdauer automatisch die maximale Endzeit der durch `lag_ratio` ausgelegten Timeline; wenn `run_time` angegeben ist, wird das Ganze auf diese Dauer gestreckt/gestaucht. `lag_ratio` entscheidet, **bei welchem Bruchteil der vorherigen Animation die nächste startet** (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

Die Kindanimationen können jede Animation oder ein `.animate`-Builder sein, und `AnimationGroup`s können **verschachtelt** werden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | Kindanimationen (Listen/Generatoren werden automatisch abgeflacht; jede durchläuft `prepare_animation`). **Was übergeben werden kann**: jede Animation und ein `.animate`-Builder |
| `group` | `Group \| None` | `None` | Container für die gesamte Gruppe manuell angeben; standardmäßig werden die Mobjects aller Nicht-Introducer-Kindanimationen in einer `Group` gesammelt. Akzeptiert mit CE-Semantik (Container-Mobjects werden in der Gruppe gesammelt und von `get_all_mobjects()` zurückgegeben) |
| `run_time` | `float \| None` | `None` | Gesamtdauer; `None` = automatisch aus der Kind-Timeline berechnet. Übergabe im Konstruktor wird jetzt unterstützt: wenn nicht `None`, wird die Kind-Timeline als Ganzes mit CE-Semantik gestreckt/gestaucht; die Attributzuweisung `ag.run_time = 1.8` funktioniert weiterhin (das Beispiel verwendet sie) |
| `rate_func` | `Callable` | `linear` | **rate function auf Gruppenebene** (wird auf die gesamte Timeline angewendet; Kindanimationen haben weiterhin ihre eigene `rate_func`). **Was übergeben werden kann**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` alle starten gemeinsam; `0.5` die nächste startet, wenn die vorherige zur Hälfte fertig ist; `1` vollständig nacheinander |
| `**kwargs` | `Any` | — | gemeinsame `Animation`-Parameter (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock` wird nicht unterstützt und **explizit abgelehnt**: `True` löst `ValueError` aus |

> **Rückgabe**: eine `Animation` (an `play` übergeben).

Kompositionstipps (gleicher Handbuchabschnitt):

- `run_time=1.5` auf der `play`-Ebene zu übergeben, vereinheitlicht mehrere Animationen gleichmäßig;
- `lag_ratio=0.3` erzeugt einen Effekt des „nacheinander Startens“;
- beim Verschachteln formt die äußere Ebene den großen Rhythmus und die innere Ebene die kleinen Bewegungen;
- ein äußeres `lag_ratio=1` bedeutet „die vorherige Gruppe ist vollständig fertig, bevor die nächste abgespielt wird“.

#### Beispiel: drei .animate-Builder starten nacheinander, die gesamte Achse auf 1,8 Sekunden gestreckt

Ein rotes Quadrat, ein blauer Kreis und ein grünes Dreieck erhalten jeweils ein `.animate.shift`, gepackt in eine `AnimationGroup`; `lag_ratio=0.5` lässt die drei Aktionen nacheinander starten; die Attributzuweisung `ag.run_time = 1.8` streckt die gesamte Timeline auf 1,8 Sekunden.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster „self“ an das RTM-Fenster „win“
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signatur-Beschriftungen
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   # rotes Quadrat
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   # blauer Kreis
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   # grünes Dreieck
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   # Beschriftungen und Formen werden eingeblendet
        ag = AnimationGroup(                                      # Parameter "*animations" (3 .animate-Builder)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        # Parameter "lag_ratio" (Rot → Blau → Grün starten nacheinander)
            rate_func=linear,                                     # Parameter "rate_func" (Gruppenebene)
        )
        ag.run_time = 1.8                                         # Parameter "run_time" (Attributzuweisung streckt die gesamte Achse auf 1,8 s)
        win.play(ag)   # die drei Aktionen starten nacheinander
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Das rote Quadrat bewegt sich zuerst, der blaue Kreis startet erst, wenn das rote Quadrat zur Hälfte fertig ist, und das grüne Dreieck wartet eine weitere Runde — `lag_ratio=0.5` bedeutet „die nächste startet, wenn die vorherige zu 50 % fertig ist“.

Nachdem die drei Aktionen in einem einzigen `play` gesammelt wurden, streckt die Attributzuweisung `ag.run_time = 1.8` die gesamte Timeline auf 1,8 Sekunden.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> Hinweis: `lag_ratio` gibt an, „**bei welchem Bruchteil der vorherigen Animation** die nächste startet“, nicht um eine Lücke in Sekunden.
>
> - `0.5` = zur Hälfte fertig
> - `1` = vollständig nacheinander
> - `0` = alle gemeinsam
>
> Sowohl das Übergeben von `run_time` an den Konstruktor als auch die Attributzuweisung `ag.run_time = 1.8` funktionieren.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

Erbt von `LaggedStart(AnimationGroup)`, Quelle `animation/composition.py`. Es ist eine Komfortvariante von `AnimationGroup`: `lag_ratio` ist standardmäßig **0.05**, d. h. „die nächste startet, nachdem die vorherige zu 5 % abgespielt wurde“, und dient dem Erzeugen eines **Streaming-Staggers**. Die Semantik ist exakt dieselbe wie bei `AnimationGroup`; nur der Standardwert ist gestaffelt statt gleichzeitig.

Das Beispiel verwendet manims eigenes `LaggedStart`, das über RTMs Timeline gerendert wird; die Staffelung funktioniert normal.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | Kindanimationen wie in `AnimationGroup`. **Was übergeben werden kann**: z. B. `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | Lag-Ratio (anders als `0` bei `AnimationGroup`). **Was übergeben werden kann**: 0~1 |
| `**kwargs` | `Any` | — | wie bei `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` und die gemeinsamen `Animation`-Parameter |

> **Rückgabe**: eine `Animation` (an `play` übergeben).

#### Beispiel: 5 farbige Punkte werden mit einem Streaming-Stagger eingeblendet

Fünf `FadeIn`s in verschiedenen Farben gehen an `LaggedStart`, wobei die Lag-Ratio auf 0,3 erhöht wird; die Punkte werden wie in einem Strom nacheinander eingeblendet.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster „self“ an das RTM-Fenster „win“
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signatur-Beschriftungen
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   # Farben der 5 Bahnen
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   # 5 farbige Punkte
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   # Beschriftungen werden eingeblendet
        win.play(LaggedStart(                                    # Parameter "*animations" (5 FadeIns in verschiedenen Farben)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       # Parameter "lag_ratio" (Streaming-Stagger)
            run_time=2.5,                                        # Parameter "run_time"
        ))
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Der einzige Unterschied zu `AnimationGroup` ist der Standardwert — `LaggedStart` setzt `lag_ratio` standardmäßig auf 0,05, und hier wird er auf 0,3 erhöht. Die fünf Punkte werden nacheinander wie in einem Strom eingeblendet, und `run_time=1.6` steuert die Gesamtdauer der Gruppe.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> Hinweis: `LaggedStart` / `LaggedStartMap` stehen nicht auf RTMs eigener Exportliste der 39 Klassen. Das Beispiel (siehe Codeblock) kann einfach `from real_time_manim import LaggedStart` ausführen; man erhält die **eingebaute ManimCE-Version** (die oberste Ebene = `from manim import *`, daher ist `from manim import LaggedStart` dieselbe Klasse). Die Timeline treibt sie wie gewohnt an, Frame für Frame identisch zu CE.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

Erbt von `LaggedStartMap(LaggedStart)`, Quelle `animation/composition.py`. Für **jedes Submobject** von `mobject` wird eine `animation_class` erzeugt und gestaffelt abgespielt — der kürzeste Weg, „eine Animation per Klasse auf eine ganze Familie anzuwenden“. `arg_creator(submob)` wandelt ein Submobject in die Argumentliste dieser Animation um; wenn er nicht angegeben ist, wird standardmäßig das Submobject selbst übergeben.

Das Beispiel verwendet ebenfalls manims eigene Klasse und wurde tatsächlich gerendert.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | die Animationsklasse, die massenhaft instanziiert werden soll. **Was übergeben werden kann**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | das durchlaufene Mobject, **Submobject** für **Submobject** |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (animation argument tuple)`; bei `None` wird `submob` als einziges Argument übergeben. **Was übergeben werden kann**: z. B. `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | Gesamtdauer der Gruppe |
| `lag_ratio` | `float` | `0.05` | Lag-Ratio (wird sie erneut in `**kwargs` übergeben, wird sie entfernt; dieser Parameter hat Vorrang) |
| `**kwargs` | `Any` | — | Parameter, die an **jede** `animation_class`-Instanz übergeben werden (z. B. `rate_func=there_and_back`) |

> **Rückgabe**: eine `Animation` (an `play` übergeben).

#### Beispiel: arg_creator färbt jeden Buchstaben nacheinander gelb und dann zurück

`arg_creator` wandelt jeden Buchstaben von „manim“ in `ApplyMethod(set_color)` um; jeder Buchstabe wird gelb eingefärbt und kehrt dann über `there_and_back` zu seiner eigenen Farbe zurück.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster „self“ an das RTM-Fenster „win“
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signatur-Beschriftungen
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   # das Wort, Buchstabe für Buchstabe eingefärbt
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   # Beschriftungen und Wort werden eingeblendet
        win.play(LaggedStartMap(                                 # Parameter "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     # Parameter "arg_creator" (submob -> Argumenttupel)
            lag_ratio=0.15,                                      # Parameter "lag_ratio"
            run_time=3.2,                                        # Parameter "run_time"
            rate_func=there_and_back,                            # Parameter "**kwargs" (an jede Kindanimation durchgereicht)
        ))
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Man muss nicht 5 `ApplyMethod`s von Hand schreiben — `LaggedStartMap` durchläuft jeden Buchstaben von „manim“, und `arg_creator` wandelt ein Submobject in Animationsargumente um (hier: Gelb einfärben). `there_and_back` wird über `**kwargs` an jede Kindanimation übergeben, sodass ein Buchstabe nach dem Einfärben zu seiner ursprünglichen Farbe zurückkehrt.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> Hinweis: Die `**kwargs` von `LaggedStartMap` werden an **jede Kindanimation** übergeben (wie hier `rate_func=there_and_back`), nicht an gruppenweite Parameter; wenn `arg_creator` nicht angegeben ist, wird das Submobject selbst als einziges Argument verwendet.

---

Siehe auch: [Succession](02-Succession-sequentielle-Wiedergabe.md) · [Spezielle Eingänge](../Bewegung-und-Rotation/03-Spezielle-Einstiege-Broadcast.md) · [play- und wait-Parameter](../Allgemein/02-Parameter-von-Scene.play-wait-pause-wait_until.md)
