# Zahlenanimationen: ChangingDecimal / ChangeDecimalToValue

Zwei Animationsklassen, die eine Änderung des angezeigten Werts eines `DecimalNumber` bewirken — die eine bezieht ihren Wert aus einer beliebigen Funktion, die andere springt linear vom aktuellen Wert zu einem Zielwert.

## Parameter

### `ChangingDecimal` 

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

Ändert kontinuierlich die Zahl, die ein `DecimalNumber` anzeigt, gemäß der bereitgestellten Funktion `f(alpha) -> value` (pro Frame `set_value(f(rate_func(alpha)))`), sodass jede Abbildung von Zeit zu Wert möglich ist. Eine Eingabe, die kein `DecimalNumber` ist, löst `TypeError` aus. **Erbt** `ChangingDecimal(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | das animierte Zahlenobjekt (muss ein `DecimalNumber` sein) |
| `number_update_func` | `Callable[[float], float]` | — | nimmt den Fortschritt `alpha` entgegen und gibt den anzuzeigenden Wert zurück |
| `suspend_mobject_updating` | `bool` | `False` | ob Updater ausgesetzt werden sollen (standardmäßig nicht ausgesetzt, sodass er mit einem `ValueTracker` koexistieren kann) |
| `**kwargs` | … | — | gemeinsame Parameter von `Animation` (`run_time`, `rate_func`, …) |

> **Rückgabe**: eine `ChangingDecimal`-Instanz.

Einzeiler:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue` 

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**Interpoliert ein `DecimalNumber` linear vom aktuellen Wert zu einem Zielwert** (intern `lambda a: interpolate(start, target, a)`); dies ist das gebräuchlichste Idiom für „Zähler springt auf X“. **Erbt** `ChangeDecimalToValue(ChangingDecimal)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | das animierte Zahlenobjekt |
| `target_number` | `int` | — | der Zielwert; die Quelle annotiert `int`, tatsächlich läuft es aber durch `interpolate`, sodass auch die Übergabe eines float genauso funktioniert |
| `**kwargs` | … | — | `suspend_mobject_updating=False` von `ChangingDecimal` und gemeinsame Parameter von `Animation` (z. B. `run_time=3`) |

> **Rückgabe**: eine `ChangeDecimalToValue`-Instanz.

Einzeiler:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> Tipp: Um **einem `ValueTracker` zu folgen**, der einen Wert langfristig anzeigt, ist ein Updater besser geeignet: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — genau das ist das dritte Segment des Clips dieser Seite.
>
> Dieser Abschnitt des Handbuchs behandelt nur die beiden oben genannten Klassen. RTM exportiert außerdem `TextDecimalNumber` (bereits unterstützt, `real_time_manim.animations.text`), aber das Handbuch dokumentiert seine Signatur nicht, daher geht diese Seite nicht darauf ein.

#### Beispiel: ChangingDecimal / ChangeDecimalToValue / ValueTracker folgen

Der Clip dieser Seite demonstriert in dieser Reihenfolge ChangingDecimal → ChangeDecimalToValue → ValueTracker+Updater, jeweils ein Segment, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird von __main__ am Dateiende verwendet


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   # Titel verwendet nur ASCII: Schriftart-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # Parameter decimal_mob ✓ (muss ein DecimalNumber sein)
                lambda a: 5 * a,                      # Parameter number_update_func ✓: f(alpha) -> Wert
                suspend_mobject_updating=False,       # Parameter suspend_mobject_updating=False ✓ (kann mit einem ValueTracker koexistieren)
                run_time=3.7,                         # Parameter **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # Parameter **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— Schritt 2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # Parameter decimal_mob ✓
                10,                                   # Parameter target_number=10 ✓ (die Quelle annotiert int; ein float funktioniert genauso gut)
                run_time=3.7,                         # Parameter **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # Parameter **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # Parameter **kwargs: von ChangingDecimal geerbt ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— Schritt 3: der „Tipp“ dieser Seite — ValueTracker + Updater zum langfristigen Folgen verwenden ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Alle drei Segmente sind „eine Zahl, die sich ändert“.

- Segment 1: Das blaue `DecimalNumber` verwendet `ChangingDecimal` mit `lambda a: 5 * a`, um gleichmäßig von 0.00 auf 5.00 zu steigen (`rate_func=linear`, 2,4 s).
- Segment 2: Die rote Zahl verwendet `ChangeDecimalToValue`, um direkt vom aktuellen Wert auf 10.00 zu springen.
- Segment 3 demonstriert das Idiom des langfristigen Folgens — ein `ValueTracker` wird von 0 auf 7.5 geschoben, und `num.add_updater(...)` sorgt dafür, dass die grüne Zahl in jedem Frame ihren Wert liest (wenn fertig, entbindet `clear_updaters()` sie).

Die ersten beiden Segmente sind „einmalige“ Animationen, während das dritte eine „Bindung“ ist, und das ist die nützlichste Lektion auf dieser Seite.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> Hinweis:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` akzeptieren nur ein `DecimalNumber`; wird ihnen ein anderer Typ übergeben, wird `TypeError` ausgelöst.
> - Sie sind **einmalige** Animationen: Wenn sie enden, bleibt die Zahl am Endpunkt stehen; es ist nicht zu erwarten, dass sie weiter folgt.
> - Für „eine Zahl, die immer einer Größe folgt“, verwenden Sie das `add_updater`-Idiom aus dem dritten Segment, und denken Sie vor dem Entbinden an `clear_updaters()`; andernfalls werden spätere Operationen wie `FadeOut` durch den Updater weiterhin auf den alten Wert zurückgezogen.

Siehe auch: [Updater-Animationen](../Updater-Animationen/01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md) · [Schreiben und Zurückschreiben](01-Buchstabe-für-Buchstabe-Schreiben-und-Löschen-AddTextLetterByLetter-und-Verwandte.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-animierbare-Zahlen.md)
