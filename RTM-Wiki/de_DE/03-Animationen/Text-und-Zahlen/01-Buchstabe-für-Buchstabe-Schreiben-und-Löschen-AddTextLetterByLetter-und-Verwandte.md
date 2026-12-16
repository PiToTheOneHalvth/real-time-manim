# Buchstabe-für-Buchstabe-Schreiben und -Löschen: AddTextLetterByLetter und Verwandte

Drei Animationsklassen, die einen `Text` Zeichen für Zeichen ein-/ausblenden. `AddTextLetterByLetter` und `RemoveTextLetterByLetter` sind render-verifiziert (Frame für Frame in beiden Engines deckungsgleich); `AddTextWordByWord` ist eine fehlerhafte Upstream-Implementierung und nicht empfohlen (siehe unten).

Für den Schreibmaschineneffekt mit Cursor siehe [01b-Tippen-mit-einem-Cursor-TypeWithCursor-UntypeWithCursor](01b-Tippen-mit-einem-Cursor-TypeWithCursor-UntypeWithCursor.md). `Write`/`Unwrite` sind „Schreiben/Löschen in einem Zug“ und gehören zum Kapitel Erzeugen und Entfernen, siehe [Create and the drawing family](../Erzeugung-und-Entfernung/01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md) und [Reverse removal](../Erzeugung-und-Entfernung/02-Rückwärts-Entfernen-Uncreate-Unwrite-Add.md); diese Seite behandelt sie nicht.

## Parameter

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

Lässt einen `Text` **Buchstabe für Buchstabe erscheinen** (zeigt ihn Zeichen für Zeichen statt ihn weich einzublenden); `time_per_char` steuert die Tippgeschwindigkeit. Wenn `run_time` nicht übergeben wird, wird es automatisch als `max(1/frame rate, time_per_char) * number of characters` berechnet. **Unterstützt nur `Text`, nicht `MathTex`**; leerer Text löst `ValueError` aus. **Erbt von** `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `Text` | — | der Text, der Buchstabe für Buchstabe enthüllt wird (darf nicht leer sein) |
| `suspend_mobject_updating` | `bool` | `False` | ob Updater ausgesetzt werden |
| `int_func` | `Callable` | `np.ceil` | die Rundungsfunktion für den Fortschritt (`ceil` = anzeigen, sobald erreicht) |
| `rate_func` | `Callable` | `linear` | gleichmäßige Tippgeschwindigkeit |
| `time_per_char` | `float` | `0.1` | das minimale Anzeigeintervall pro Zeichen (Sekunden) |
| `run_time` | `float \| None` | `None` | wenn nicht übergeben, automatisch = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | wenn `True`, sammelt es sich in umgekehrter Reihenfolge |
| `introducer` | `bool` | `True` | vor dem Abspielen zur Szene hinzufügen |
| `**kwargs` | — | — | gemeinsame Parameter von `ShowIncreasingSubsets`/`Animation` |

> **Rückgabe**: eine `AddTextLetterByLetter`-Instanz.

Einzeiler:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

Die umgekehrte Wiedergabe des Elternteils — **verschwindet Buchstabe für Buchstabe** und wird am Ende aus der Szene entfernt. Der einzige Unterschied zum Elternteil sind die Standardwerte, die die Signatur bereits zeigt. **Erbt von** `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `Text` | — | der Text, der Buchstabe für Buchstabe entfernt wird |
| `suspend_mobject_updating` | `bool` | `False` | ob Updater ausgesetzt werden |
| `int_func` | `Callable` | `np.ceil` | die Rundungsfunktion für den Fortschritt |
| `rate_func` | `Callable` | `linear` | gleichmäßig |
| `time_per_char` | `float` | `0.1` | das Intervall pro Zeichen (Sekunden) |
| `run_time` | `float \| None` | `None` | wird automatisch wie beim Elternteil berechnet |
| `reverse_rate_function` | `bool` | `True` | umgekehrt abspielen (anders als `False` beim Elternteil) |
| `introducer` | `bool` | `False` | wird vor dem Abspielen nicht zur Szene hinzugefügt (anders als `True` beim Elternteil) |
| `remover` | `bool` | `True` | am Ende aus der Szene entfernen |
| `**kwargs` | — | — | gemeinsame Parameter von `ShowIncreasingSubsets`/`Animation` |

> **Rückgabe**: eine `RemoveTextLetterByLetter`-Instanz.

Einzeiler:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (fehlerhafte Upstream-Implementierung, nicht empfohlen)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

Es soll „Wort für Wort“ erscheinen, aber die Upstream-Quelle ist mit `# TODO, this is broken...` annotiert und auch der Docstring sagt *derzeit defekt*: Das Aufteilen eines einfachen `Text` in Wörter ergibt nichts, daher rendert es einen statischen Frame — dasselbe Ergebnis; das ist ein Upstream-Bug, keine Lücke in RTM. **In neuen Skripten nicht empfohlen**; für einen Wort-für-Wort-Effekt nutze man das zeilenweise Slicing von `Text` plus `LaggedStart(FadeIn)`. **Erbt von** `AddTextWordByWord(Succession)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | der Text, der Wort für Wort enthüllt wird |
| `run_time` | `float \| None` | `None` | die Gesamtdauer (wird bei Nichtangabe aus der internen Sequenz berechnet) |
| `time_per_char` | `float` | `0.06` | das Intervall pro Wort |
| `**kwargs` | — | — | gemeinsame Parameter von `Succession`/`AnimationGroup` |

> **Rückgabe**: eine `AddTextWordByWord`-Instanz (vom Konstruieren wird abgeraten).

#### Beispiel: AddTextLetterByLetter / RemoveTextLetterByLetter Punkt für Punkt demonstriert

Der Clip auf dieser Seite demonstriert AddTextLetterByLetter → RemoveTextLetterByLetter in dieser Reihenfolge, je ein Abschnitt, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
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


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   #title verwendet nur ASCII: der Font-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # Parameter text ✓ (nur Text wird unterstützt)
                suspend_mobject_updating=False,        # Parameter suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # Parameter int_func=np.ceil ✓ (angezeigt, sobald erreicht)
                rate_func=linear,                      # Parameter rate_func=linear ✓ (gleichmäßige Tippgeschwindigkeit)
                time_per_char=0.25,                    # Parameter time_per_char=0.25 ✓ (Standardwert 0.1)
                run_time=3.7,                          # Parameter run_time=2.4 ✓ (wird bei Nichtangabe aus der Zeichenzahl berechnet)
                reverse_rate_function=False,           # Parameter reverse_rate_function=False ✓
                introducer=True,                       # Parameter introducer=True ✓ (wird vor dem Abspielen zur Szene hinzugefügt)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— Schritt 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # Parameter introducer=False → wird zuerst von Hand zur Szene hinzugefügt
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # Parameter text ✓
                suspend_mobject_updating=False,        # Parameter suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # Parameter int_func=np.ceil ✓
                rate_func=linear,                      # Parameter rate_func=linear ✓
                time_per_char=0.2,                     # Parameter time_per_char=0.2 ✓
                run_time=3.2,                          # Parameter run_time=2.0 ✓
                reverse_rate_function=True,            # Parameter reverse_rate_function=True ✓ (anders als False beim Elternteil)
                introducer=False,                      # Parameter introducer=False ✓ (anders als True beim Elternteil)
                remover=True,                          # Parameter remover=True ✓ (wird am Ende aus der Szene entfernt)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Er schreibt zuerst den Titel und demonstriert dann zwei Tipp-Abschnitte.

- Abschnitt 1: Das blaue „Typing...“ erscheint Zeichen für Zeichen mit `time_per_char=0.25` (`run_time=2.4` überschreibt die automatische Dauer).
- Abschnitt 2: Das rote „Vanishing“ wird zuerst per `self.add` zur Szene hinzugefügt (`introducer=False` führt es nicht automatisch ein) und verschwindet dann mit `reverse_rate_function=True` Zeichen für Zeichen von hinten; `remover=True` entfernt den gesamten Text aus der Szene, sobald dies abgeschlossen ist.

Nach dem Lauf in der Konsole lässt es sich nachzählen: Zeichenzahl jedes Abschnitts × `time_per_char` ergibt seinen Rhythmus.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> Hinweis:
>
> - `RemoveTextLetterByLetter` hat standardmäßig `introducer=False`: **ohne vorheriges `self.add(...)` ist das Objekt gar nicht in der Szene** und die Animation läuft ins Leere; beim Elternteil `AddTextLetterByLetter` ist es umgekehrt (`introducer=True` führt es automatisch ein).
> - Beide Klassen **unterstützen nur `Text`**; übergibt man ihnen einen `MathTex`, geht es schief.
> - Für `run_time` gilt: Wer „gleichmäßiges Tippen“ will, sollte mindestens `time_per_char * number of characters` ansetzen; ist es zu knapp, erscheinen die Zeichen gedrängt hintereinander.
