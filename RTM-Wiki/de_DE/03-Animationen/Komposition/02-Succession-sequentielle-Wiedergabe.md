# Succession: sequentielle Wiedergabe

Die zweite Hälfte von „8. Animationen zusammensetzen“ im Handbuch: eine serielle Komposition, bei der eine Animation beendet ist, bevor die nächste abspielt, sodass immer nur eine untergeordnete Animation gleichzeitig läuft. Sie nutzt RTMs eigene Implementierung und ist als renderbar verifiziert; `Wait` kann direkt als untergeordnete Animation verwendet werden, um eine Pause zu lassen.

## Parameter

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

Erbt von `Succession(AnimationGroup)`, Quelle `animation/composition.py`. **Eine ist beendet, bevor die nächste abspielt** (`lag_ratio` ist standardmäßig fest auf `1` gesetzt, d. h. 100 % Succession), gedacht zum Anordnen einer erzählerischen Reihenfolge: warten → hinzufügen → warten → transformieren…, um mehrere Aktionen in einem einzigen `play` zu bündeln.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | untergeordnete Animationen (Listen/Generatoren werden automatisch abgeflacht; jede durchläuft `prepare_animation`). **Was übergeben werden kann**: jede Animation, ein `.animate`-Builder und `Wait` |
| `lag_ratio` | `float` | `1` | fester Standardwert von 100 % Succession; wird er unter 1 gesetzt, überlappen benachbarte Animationen. RTMs eigene `Succession` erbt inzwischen von RTMs `AnimationGroup`, daher wirkt dieser Parameter |
| `**kwargs` | `Any` | — | wie bei `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` sowie die allgemeinen `Animation`-Parameter; `run_time` wird nun akzeptiert: ist er nicht `None`, streckt er die gesamte serielle Achse proportional (`None` = die Summe der `run_time` der untergeordneten Animationen) |

> **Gibt zurück**: eine `Animation` (an `play` übergeben).

> `Wait` (bereits unterstützt) kann direkt als untergeordnete Animation in die `Succession`-Zeitleiste gesetzt werden, um zwischen zwei Aktionen eine Pause zu lassen; die Basisklasse `Animation` kann ebenfalls direkt als Füller instanziiert werden (siehe [Wait, Rate und Geschwindigkeit](../Warten-und-Rate/01-Warten-Rate-und-Geschwindigkeit-Wait-ChangeSpeed-Animation.md)).
>
> Die gemessenen Schlussfolgerungen zu `AnimationGroup` und `LaggedStart`/`LaggedStartMap` finden Sie in [01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap](01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap.md).

#### Beispiel: verschieben → verschieben → Pause → umfärben, vier Segmente in einem play getaktet

Drei Quadrate stehen in einer Reihe, und ein einziges `play` legt alle vier Segmente „verschieben → verschieben → `Wait`-Pause → umfärben“ in die serielle Zeitleiste.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftungen
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   # blaues Quadrat
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   # grünes Quadrat
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   # graues Quadrat
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   # Beschriftungen und Quadrate einblenden
        win.play(Succession(                                      # Parameter "*animations" (4 untergeordnete Animationen)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            # Parameter "*animations" (Wait direkt als leeres Segment verwendet)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Das blaue Quadrat bewegt sich zur Position des grünen Quadrats (1 Sekunde), dann bewegt sich das grüne Quadrat zur Position des grauen Quadrats (1 Sekunde), dann lässt `Wait(0.6)` 0,6 Sekunden Pause, und schließlich färbt sich das graue Quadrat über 0,8 Sekunden rot.

Die vier Segmente werden in einem einzigen `play` gebündelt; jeweils bewegt sich nur ein kleines Segment, daher ist die Reihenfolge absolut zuverlässig (im Kontrast zum parallelen/versetzten Verhalten von `AnimationGroup`). Wird kein `run_time` auf Gruppenebene übergeben, ist die Gesamtdauer die Summe der `run_time` der untergeordneten Animationen.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> Hinweis: Wird `Succession` kein `run_time` auf Gruppenebene übergeben, gilt: Gesamtdauer = **Summe** der `run_time` der untergeordneten Animationen; ein übergebenes `run_time` streckt die gesamte serielle Achse proportional. `Wait` kann einfach als untergeordnete Animation übergeben werden. Sollen untergeordnete Animationen **überlappen**, setzen Sie `lag_ratio` unter 1 oder wechseln Sie zu `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`.

#### Beispiel: rate_func=smooth auf die gesamte serielle Zeitleiste angewendet

Zwei Kreise bewegen sich nacheinander nach oben; das `rate_func=smooth` auf Gruppenebene wirkt auf die gesamte serielle Zeitleiste.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftungen
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   # roter Kreis
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   # blauer Kreis
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   # Beschriftungen und Kreise einblenden
        win.play(Succession(                                      # Parameter "rate_func" (auf die gesamte serielle Zeitleiste angewendet)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zwei Kreise bewegen sich nacheinander nach oben, und `smooth` wirkt als **gruppenweites** `rate_func` über die gesamte serielle Zeitleiste — Anfang und Ende des Ganzen laufen weich ein und aus, und auch die Naht in der Mitte ist glatt, statt dass jede untergeordnete Animation für sich einmal ein- und ausläuft.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> Hinweis: Das `rate_func` auf Gruppenebene wirkt auf die **gesamte serielle Zeitleiste** (weiches Ein-/Auslaufen an Anfang und Ende, glatte Übergänge an den Nahtstellen); um den Rhythmus einer einzelnen untergeordneten Animation abzustimmen, schreiben Sie `rate_func` in den Konstruktor dieser untergeordneten Animation.

### Unterschied zu Lag-Ratios

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| Standardrhythmus | `lag_ratio=1`, vollständig seriell | `lag_ratio=0`, vollständig parallel | `lag_ratio=0.05`, leichter Versatz |
| Zu jedem Zeitpunkt | nur eine untergeordnete Animation | alle / überlappend gemäß Ratio | größtenteils überlappend |
| Typische Verwendung | erzählerische Reihenfolge, schrittweise Erklärung | nebeneinander ablaufende Aktionen, Gesamtkomposition | nacheinander erscheinendes Auftreten |

Nicht demonstriert: `lag_ratio` — unterstützt, hier nicht demonstriert; `run_time` — unterstützt (ist er nicht `None`, streckt er die gesamte serielle Achse proportional), hier nicht demonstriert (die Beispiele übergeben ihn nicht, daher gilt standardmäßig die Summe der `run_time` der untergeordneten Animationen).

---

Siehe auch: [AnimationGroup und Lag-Ratios](01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap.md) · [Wait, Rate und Geschwindigkeit](../Warten-und-Rate/01-Warten-Rate-und-Geschwindigkeit-Wait-ChangeSpeed-Animation.md) · [Updater-Animationen](../Updater-Animationen/01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md)
