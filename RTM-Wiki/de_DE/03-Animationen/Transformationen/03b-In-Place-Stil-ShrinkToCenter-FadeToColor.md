# In-Place-Stil: ShrinkToCenter / FadeToColor

Zwei Animations-Wrapper im „In-Place“-Stil: `ShrinkToCenter`, das ein Objekt in sein Zentrum schrumpfen lässt, bis es verschwindet, und `FadeToColor`, das die Farbe zu einer angegebenen Farbe überblendet.

## Parameter

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

Schrumpft das Objekt auf 0 (kollabiert in sein Zentrum, bis es verschwindet). **Hinweis**: Es ist kein Remover — wenn es fertig ist, befindet sich das Objekt noch in der Szene (nur unsichtbar); um es wirklich zu entfernen, rufen Sie danach `self.remove(m)` auf oder wechseln Sie zu `FadeOut` / `Uncreate`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das geschrumpft wird |
| `**kwargs` | … | — | setzt intern `scale_factor=0`; der Rest sind die üblichen `Transform`/`Animation`-Parameter |

> **Rückgabe**: eine Instanz von `ShrinkToCenter` (Unterklasse von `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

**Blendet** die Farbe des Objekts zur angegebenen Farbe über (entspricht `ApplyMethod(m.set_color, color)`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, dessen Farbe geändert wird |
| `color` | `str \| ManimColor` | — (erforderlich) | die Zielfarbe |
| `**kwargs` | … | — | übliche `Transform`/`Animation`-Parameter |

> **Rückgabe**: eine Instanz von `FadeToColor` (Unterklasse von `FadeToColor(ApplyMethod)` ← `Transform`).

## Beispiele

#### Beispiel: ShrinkToCenter / FadeToColor

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): Nachdem `ShrinkToCenter` das Objekt in das Zentrum kollabiert hat, folgt unmittelbar eine Zeile `self.remove(word)` (was zeigt, dass es kein Remover ist); `FadeToColor` blendet denselben Text zu zwei verschiedenen Zielfarben über (weiß → rot → gelb).

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor sind nicht in der Exportliste von RTM; importieren Sie sie aus real_time_manim mit dem mitgelieferten ManimCE; getestet und funktionsfähig
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: auf 0 schrumpfen, in das Zentrum kollabieren ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # Parameter ShrinkToCenter ✓
        self.remove(word)      # Hinweis: ShrinkToCenter ist kein Remover; wenn er fertig ist, ist das Objekt noch in der Szene (nur unsichtbar)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: die Farbe zu einer angegebenen Farbe überblenden (zwei verschiedene Zielfarben) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # Parameter color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # Parameter color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

**Was dieser Code tut**: Der erste Abschnitt schreibt `Bye` und spielt dann `ShrinkToCenter` ab — der Text schrumpft um sein eigenes Zentrum auf 0 und verschwindet; die folgende Zeile `self.remove(word)` demonstriert „es ist kein Remover“: Ohne diese Zeile würde das Objekt noch in der Szene sitzen und Platz einnehmen.

Der zweite Abschnitt nimmt `Hello World!` und blendet es mit `FadeToColor` zu Rot und dann zu Gelb über — beides sind sanfte Farbübergänge (kein sofortiger Farbwechsel), wobei die Zielfarbe direkt in das Argument geschrieben wird.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> Hinweis: Wenn `ShrinkToCenter` fertig ist, ist das Objekt **noch in der Szene** (`points` auf 0 geschrumpft, unsichtbar). Wenn Sie es später animieren oder die gesamte Szene ausblenden möchten, denken Sie daran, zuerst `self.remove` aufzurufen, oder wechseln Sie zu einem echten Remover (`FadeOut` / `Uncreate`).
>
> Keine der beiden Klassen steht in der Exportliste von RTM; importieren Sie sie einfach aus `real_time_manim`.

Nicht gezeigt: keine — jeder sichtbare Parameter der beiden Klassen auf dieser Seite wird explizit gezeigt.

Siehe auch: [Zustand speichern / Skalierung an Ort und Stelle](03-Zustand-speichern-In-Place-Stil-Restore-ScaleInPlace.md) · [Fade-Out-/Fade-In-Transforms](05-Fade-out-Fade-in-Transformationen.md) · [Kern-Transform](01-Transform-Kern-A-in-B-umwandeln.md)
