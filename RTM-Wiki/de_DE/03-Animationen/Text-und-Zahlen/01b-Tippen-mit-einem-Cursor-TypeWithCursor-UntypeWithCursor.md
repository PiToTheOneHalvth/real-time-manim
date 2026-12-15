# Tippen mit einem Cursor: TypeWithCursor / UntypeWithCursor

Der Schreibmaschinen-Effekt, bei dem ein Cursor-mobject dem Ende folgt, während Zeichen getippt werden, und seine Rückwärts-Version.

## Parameter

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

Tippt Zeichen für Zeichen, während **ein Cursor dem Ende folgt** und nach rechts wandert, während die Zeichen getippt werden (`buff` steuert den Abstand); am Ende kannst du wählen, ob der Cursor stehen bleibt oder ausgeblendet wird. Wird oft mit `Blink` zu einem vollständigen Eingabe-Effekt kombiniert (siehe [01-Indicate-und-Flash-Indicate-Flash-Blink](../Hervorhebung-und-Highlights/01-Indicate-und-Flash-Indicate-Flash-Blink.md)).

**Erbt von** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. Mit `run_time=None` wird sie automatisch als `time_per_char × number of characters` berechnet (die 0.14×9=1.26 s in den Kommentaren des Beispiels sind genau das).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `Text` | — | der Text, der getippt wird |
| `cursor` | `Mobject` | — (erforderlich, kein Standardwert) | der Cursor (z. B. ein dünnes Rechteck / Unterstrich); er wird während der Animation vorübergehend neu positioniert |
| `buff` | `float` | `0.1` | der Abstand zwischen dem Cursor und dem letzten Zeichen |
| `keep_cursor_y` | `bool` | `True` | `True` hält die y-Position des Cursors in der Mitte des gesamten Textes, andernfalls folgt er der Mitte des aktuellen Zeichens |
| `leave_cursor_on` | `bool` | `True` | ob der Cursor nach dem Ende der Animation erhalten bleibt (`False` blendet ihn aus) |
| `time_per_char` | `float` | `0.1` | das Intervall pro Zeichen (bestimmt auch die automatische Dauer, wenn `run_time=None`) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | explizites Setzen überschreibt den automatischen Wert |
| `rate_func` | `Callable` | `smooth` (`Animation`-Standardwert) | die RTM-eigene Version hat **nicht** den `linear`-Standardwert von CEs `AddTextLetterByLetter` |
| `reverse_rate_function` | `bool` | `False` | rückwärts (wird über `**kwargs` an `Animation` weitergegeben, **kein expliziter Parameter**) |
| `introducer` | `bool` | `False` (`Animation`-Standardwert) | die RTM-eigene Version **fixiert ihn nicht** (er läuft über den Standardwert `False` von `Animation` und kann explizit `True` übergeben werden, wie es das Beispiel tut) |
| `**kwargs` | — | — | gemeinsame Parameter von `Animation` (`suspend_mobject_updating`, …). Die RTM-Version hat nicht die Standardwerte `int_func` / `suspend_mobject_updating=False` von CEs `AddTextLetterByLetter` |

> **Rückgabe**: eine `TypeWithCursor`-Instanz.

Einzeiler:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor`

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

**Rückwärtstippen** mit einem Cursor (die Zeichen verschwinden nacheinander vom Ende, der Cursor folgt mit), am Ende aus der Szene entfernt — für die Aufnahme, in der „diese Eingabe gelöscht wird“. **Erbt von** `UntypeWithCursor(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `Text` | — | der Text, der Zeichen für Zeichen gelöscht wird |
| `cursor` | `VMobject` | — (**erforderlich, kein Standardwert**) | in der RTM-eigenen Version ist `cursor` der **zweite erforderliche Positionsparameter**, ohne `None`-Standardwert |
| `buff` | `float` | `0.1` | der Abstand zwischen dem Cursor und dem letzten Zeichen |
| `keep_cursor_y` | `bool` | `True` | fixiert die y-Position des Cursors |
| `leave_cursor_on` | `bool` | `True` | ob der Cursor am Ende erhalten bleibt |
| `time_per_char` | `float` | `0.1` | das Intervall pro Zeichen |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | explizites Setzen überschreibt den automatischen Wert |
| `reverse_rate_function` / `remover` | — | — | die RTM-eigene Version **hat keinen dieser beiden Parameter** (auch nicht `introducer`); die Rückwärtsrichtung ist in der Klasse hartcodiert (`index = n - floor(alpha*n)`), sodass `remover`/`introducer` nur über `**kwargs` an `Animation` durchgereicht werden können, und `clean_up_from_scene` ist das `pass` der Basisklasse, sodass am Ende nichts tatsächlich aus der Szene entfernt wird. Nur die Version von ManimCE hat diese beiden expliziten Parameter |
| `**kwargs` | — | — | gemeinsame Parameter von `Animation` (`rate_func` usw.) |

> **Rückgabe**: eine `UntypeWithCursor`-Instanz.

Einzeiler:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### Beispiel: TypeWithCursor / UntypeWithCursor Punkt für Punkt demonstriert

Der Seitenclip zeigt TypeWithCursor (inklusive zweimaligem Blinken des Cursors danach) → UntypeWithCursor in dieser Reihenfolge, jeweils ein Abschnitt, mit allen Parametern auf dem Bildschirm beschriftet.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird von __main__ am Dateiende verwendet


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   # der Titel verwendet nur ASCII: der Font-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                              leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # Cursor-Farbe: wird beim Erzeugen des Cursors festgelegt
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # Parameter text ✓
                cur01,                                # Parameter cursor ✓ (ein dünner rechteckiger Cursor, RED)
                buff=0.12,                            # Parameter buff=0.12 ✓ (Standardwert 0.1: der Abstand zwischen Cursor und letztem Zeichen)
                keep_cursor_y=True,                   # Parameter keep_cursor_y=True ✓ (y auf die Mitte des gesamten Textes fixiert)
                leave_cursor_on=True,                 # Parameter leave_cursor_on=True ✓ (der Cursor bleibt am Ende stehen)
                time_per_char=0.14,                   # Parameter time_per_char=0.14 ✓ (Standardwert 0.1)
                reverse_rate_function=False,          # Parameter reverse_rate_function=False ✓
                introducer=True,                      # Parameter introducer=True ✓ (wird vor dem Abspielen zur Szene hinzugefügt)
            ),
            Wait(2.5),                                # etwas länger als die automatische run_time (=0.14*9=1.26s), damit der letzte Frame alpha 1 erreicht
        )
        win.play(                                     # Seitenbeispiel: den Cursor nach dem Tippen zweimal blinken lassen
            Blink(
                cur01,                                # Parameter mobject ✓
                time_on=0.3,                          # Parameter time_on=0.3 ✓
                time_off=0.3,                         # Parameter time_off=0.3 ✓
                blinks=2,                             # Parameter blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— Schritt 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                                introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # Parameter introducer=False → vorher von Hand zur Szene hinzugefügt
        win.play(
            UntypeWithCursor(
                txt02,                                # Parameter text ✓
                cur02,                                # Parameter cursor ✓
                buff=0.12,                            # Parameter buff ✓ (von TypeWithCursor geerbt)
                keep_cursor_y=True,                   # Parameter keep_cursor_y ✓
                leave_cursor_on=True,                 # Parameter leave_cursor_on ✓
                time_per_char=0.14,                   # Parameter time_per_char=0.14 ✓
                reverse_rate_function=True,           # Parameter reverse_rate_function=True ✓ (anders als False beim Elternteil)
                introducer=False,                     # Parameter introducer=False ✓ (anders als True beim Elternteil)
                remover=True,                         # Parameter remover=True ✓ (wird am Ende aus der Szene entfernt)
            ),
            Wait(2.5),                                # wie oben: die Dauer strecken, damit der letzte Frame alpha 1 erreicht
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: zwei Abschnitte, einer tippt vorwärts, einer löscht rückwärts.

- Der erste Abschnitt ist eine Schreibmaschine: Ein dünner roter rechteckiger Cursor wird an den Anfang von „Inserting“ gesetzt; `TypeWithCursor` tippt den Text mit `time_per_char=0.14` Zeichen für Zeichen, während der Cursor rechts dahinter mitwandert (`buff=0.12` lässt einen Abstand); wenn das Tippen endet, bleibt der Cursor stehen (`leave_cursor_on=True`) und `Blink` lässt ihn zweimal aufblinken; `Wait(1.6)` streckt diesen Takt über die automatische Dauer (0.14×9=1.26 s) hinaus, damit der letzte Frame Fortschritt 1 erreicht.
- Der zweite Abschnitt läuft rückwärts: „Deleting“ und der Cursor werden zuerst per `self.add` zur Szene hinzugefügt (`introducer=False`); `UntypeWithCursor` löscht die Zeichen vom Ende her einzeln, während der Cursor mit ihnen zurückgezogen wird, und der gesamte Text wird am Ende aus der Szene entfernt.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Cursor ist einfach ein gewöhnliches mobject, daher werden **seine Farbe/Dicke beim Erzeugen festgelegt** (das Beispiel verwendet ein dünnes rotes Rechteck); die Animationssignatur hat keinen Farbparameter.
> - `UntypeWithCursor`s `introducer` ist in der RTM-eigenen Version **kein expliziter Parameter** (er erreicht `Animation` über `**kwargs` und ist standardmäßig `False`) — ohne ein vorheriges `self.add(text, cursor)` ist das Objekt nicht in der Szene und die Animation läuft ins Leere.
> - Wenn der Tipprhythmus deterministisch sein soll, komprimiere keine Animation, die ihre eigene Gesamtdauer mitbringt, wie `Blink`, mit einem `run_time` auf play-Ebene: Beide behandeln die „verkürzte Semantik“ unterschiedlich und die Blink-Phase driftet (das `Blink(..., run_time=1.2)` im Beispiel ist genau dieser Fall, siehe den Vergleichshinweis).

Nicht demonstriert:

- die „Farbe“ des Cursors steht nicht in der Animationssignatur — `cursor` ist einfach ein mobject, und seine Farbe wird beim Erzeugen des Rechtecks festgelegt (das Beispiel verwendet RED, das Seitenbeispiel GREY_A).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — die RTM-eigene Version **hat keinen dieser Parameter** (die Rückwärtsrichtung ist in der Klasse hartcodiert, und `remover` entfernt auch bei Übergabe nichts aus der Szene).
- die übrigen gemeinsamen Parameter in `**kwargs` haben keine visuelle Wirkung.

Siehe auch: [Schreiben und Zurückschreiben](01-Buchstabe-für-Buchstabe-Schreiben-und-Löschen-AddTextLetterByLetter-und-Verwandte.md) · [Zahlen-Animationen](02-Zahlenanimationen-ChangingDecimal-ChangeDecimalToValue.md)
