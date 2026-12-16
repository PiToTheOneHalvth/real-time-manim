# Zustand speichern / In-Place-Stil (Restore, ScaleInPlace)

Das Paar `save_state()` + `Restore` für „erst durcheinanderbringen, dann zurückversetzen“, dazu `ScaleInPlace`, die Skalierungsanimation an Ort und Stelle, deren Bedeutung am klarsten zu lesen ist.

## Parameter

### Restore

```python
Restore(mobject, **kwargs)
```

Stellt das Objekt auf **den Zustand wieder her, der vom letzten `save_state()` gespeichert wurde** (Position, Größe, Farbe, Deckkraft …), oft kombiniert mit `.animate` für „erst durcheinanderbringen, dann zurückversetzen“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | `mobject.save_state()` **muss vorher aufgerufen worden sein**, andernfalls wird auf den Standardzustand zurückgesetzt |
| `**kwargs` | … | — | gängige `Transform`/`Animation`-Parameter |

> **Rückgabewert**: eine `Restore`-Instanz (Unterklasse von `Restore(ApplyMethod)` ← `Transform`).

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

Ein Animations-Wrapper für die Skalierung an Ort und Stelle (entspricht `ApplyMethod(m.scale, factor)`); die Bedeutung ist klarer zu lesen als bei `.animate.scale()`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das zu skalierende Objekt |
| `scale_factor` | `float` | — (erforderlich) | der Skalierungsfaktor |
| `**kwargs` | … | — | gängige `Transform`/`Animation`-Parameter |

> **Rückgabewert**: eine `ScaleInPlace`-Instanz (Unterklasse von `ScaleInPlace(ApplyMethod)` ← `Transform`).

## Beispiele

#### Beispiel: Restore / ScaleInPlace

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): zuerst `sq.save_state()`, dann mit `.animate` das Quadrat lila färben und vergrößern, und `Restore` mit `run_time` / `rate_func` setzt es zurück; `ScaleInPlace` verwendet die beiden vom Standard abweichenden Faktoren 1.8 / 0.6, um Vergrößerung und Verkleinerung an Ort und Stelle zu zeigen.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace stehen nicht in der Exportliste von RTM; Import aus real_time_manim mit dem mitgelieferten ManimCE; getestet und funktionsfähig
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate zum Durcheinanderbringen ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # Parameter save_state() ✓ (die Voraussetzung für Restore)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # Parameter .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: zurück zum letzten save_state() ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # Parameter Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: Skalierung an Ort und Stelle, der Faktor ist klar lesbar ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # Parameter scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # Parameter scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: Zuerst wird ein blaues Quadrat erzeugt und `save_state()` aufgerufen, solange es noch „normal“ ist; dann wird es mit `.animate` lila gefärbt und auf das 1,8-Fache vergrößert (die Phase des Durcheinanderbringens); anschließend bringt ein einziges `Restore(sq)` das Quadrat auf seine archivierte Größe, Farbe und Position zurück. Das dritte Segment verwendet `ScaleInPlace` auf grünem Text, vergrößert ihn zuerst auf das 1,8-Fache und verkleinert ihn dann auf das 0,6-Fache — der Faktor steht direkt im Argument, sodass die Zielgröße nie selbst berechnet werden muss.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> Hinweis: `Restore` stellt **den letzten** `save_state()`-Schnappschuss wieder her — `save_state()` kann beliebig oft aufgerufen werden, wobei jeder Aufruf den vorherigen überschreibt; wird `save_state()` vergessen und `Restore` direkt aufgerufen, so wird der Standardzustand des Objekts wiederhergestellt, was wie „nichts passiert“ aussieht.
>
> `Restore` / `ScaleInPlace` stehen nicht in der Exportliste von RTM; sie lassen sich einfach aus `real_time_manim` importieren — im Test laufen sie einwandfrei.

Nicht gezeigt: keine — jeder sichtbare Parameter der beiden Klassen auf dieser Seite wird explizit gezeigt.

Siehe auch: [Verkleinern und Umfärben](03b-In-Place-Stil-ShrinkToCenter-FadeToColor.md) · [Methoden- und funktionsgetriebene Transformationen](02-Methoden-und-funktionsgesteuerte-Transformationen.md) · [Kern-Transform](01-Transform-Kern-A-in-B-umwandeln.md)
