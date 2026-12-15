# Methoden- und funktionsgesteuerte Transformationen

Statt ein Ziel von Hand zu schreiben, verwandeln Sie „einen Methoden-/Funktionsaufruf“ direkt in eine Animation: Sie kopiert das Objekt, führt den Aufruf auf der Kopie aus und interpoliert dann das Original dorthin. Ein Schritt weniger als bei `Transform` („zuerst das Ziel einrichten“).

## Parameter

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

Verwandelt „einen Mobject-Methodenaufruf“ in eine Animation: Intern kopiert sie das Objekt, führt `method(*args)` auf der Kopie aus, um das Ziel zu erhalten, und interpoliert dann das Original dorthin. **Sie müssen eine gebundene Methode übergeben, und die Methode muss ein Mobject zurückgeben**; das Schreiben von `sq.shift(RIGHT)` (bereits aufgerufen) löst `ValueError` aus.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `method` | `Callable` (eine gebundene Methode) | — (erforderlich) | z. B. `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | beliebig | — | Positionsargumente, die an die Methode übergeben werden; **der letzte Slot kann ein Dict enthalten**, das als Schlüsselwortargumente der Methode behandelt wird |
| `**kwargs` | … | — | an `Transform`/`Animation` weitergegeben (`run_time`, `rate_func`, `path_arc`…) |

> **Rückgabe**: eine `ApplyMethod`-Instanz (Unterklasse von `ApplyMethod(Transform)`).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

Verwandelt jede **reine Funktion** `mobject copy -> mobject` in eine Animation (mehr Freiheit als bei `ApplyMethod`); wenn der Rückgabewert kein `Mobject` ist, wird `TypeError` ausgelöst.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (erforderlich) | nimmt eine Kopie des Mobjects und gibt ein neues Mobject zurück |
| `mobject` | `Mobject` | — (erforderlich) | das zu transformierende Objekt |
| `**kwargs` | … | — | gängige Parameter von `Transform`/`Animation` |

> **Rückgabe**: eine `ApplyFunction`-Instanz (Unterklasse von `ApplyFunction(Transform)`).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

Wendet eine `point -> point`-Funktion auf **jeden Punkt** an (ruft intern `mobject.apply_function` auf), zum Verzerren / Biegen von Formen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (erforderlich) | Koordinate -> Koordinate |
| `mobject` | `Mobject` | — (erforderlich) | das zu transformierende Objekt |
| `run_time` | `float` | `3.0` | Dauer (Konstante `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | gängige Parameter von `Transform`/`Animation` |

> **Rückgabe**: eine `ApplyPointwiseFunction`-Instanz (Unterklasse von `ApplyPointwiseFunction(ApplyMethod)` ← `Transform`).

## Beispiele

#### Beispiel: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

Das seitenspezifische Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) deckt vier Verwendungen ab:

- `ApplyMethod`, zwei Segmente: eine gebundene Methode + ein Positionsargument + Weiterleitung von `run_time` / `path_arc` / `rate_func`; ein Dict im letzten `*args`-Slot als Schlüsselwortargument der Methode `{'about_edge': UP}`.
- `ApplyPointwiseFunction`, ein Segment: punktweises Verzerren in eine Welle, wobei `run_time=1.5` den Standardwert 3.0 überschreibt.
- `ApplyFunction`, ein Segment: eine reine Funktion, Kopie -> neues Objekt.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    ApplyFunction, ApplyMethod, ApplyPointwiseFunction,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction sind nicht in RTMs Exportliste;
# importieren Sie sie aus real_time_manim (= die mitgelieferte native ManimCE-Version); getestet, und win.play spielt sie problemlos ab
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: eine gebundene Methode + ein Positionsargument + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.8, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(m), run_time=1.0)
        win.play(                                   # „Aufruf einer Methode“ in eine Animation verwandelt
            ApplyMethod(m.shift, RIGHT * 4.5,       # Parameter method + *args ✓ (gebundene Methode + Positionsargument)
                        run_time=1.8,               # Parameter run_time ✓
                        path_arc=0.6,               # Parameter path_arc ✓ (**kwargs an Transform weitergegeben)
                        rate_func=smooth),          # Parameter rate_func ✓
            run_time=1.8,
        )
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. ApplyMethod: ein Dict im letzten *args-Slot wird als Schlüsselwortargumente der Methode behandelt ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(                                   # Skalieren mit fixierter Oberkante (about_edge=UP gilt nur für die Kopie)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.7),
            run_time=1.7,
        )
        win.play(FadeOut(lab2), run_time=1.0)

        # --- 3. ApplyPointwiseFunction: jeder Punkt geht seinen eigenen Weg ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(                                   # jeder Punkt verschiebt sich horizontal um seine eigene y-Koordinate -> das Quadrat wird zu einer Welle
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=2.4),    # Parameter run_time ✓ (Standard 3.0)
            run_time=2.4,
        )
        win.play(FadeOut(lab3), run_time=1.0)

        # --- 4. ApplyFunction: eine beliebige reine Funktion (Kopie -> neues Objekt) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(                                   # reine Funktion: nimmt die Kopie und gibt ein neues Objekt zurück
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.8),
            run_time=1.8,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02_Method_and_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Method-and-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: Dasselbe blaue Quadrat wird auf vier verschiedene Arten „in eine andere Form gebracht“.

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` verschiebt es entlang eines Bogens von 0,6 Radiant nach rechts.
- (2) danach skaliert `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` es mit fixierter Oberkante (das letzte Dict wird unverändert an `scale` übergeben).
- (3) `ApplyPointwiseFunction` verschiebt jeden Punkt horizontal um seine eigene y-Koordinate und verwindet das Quadrat zu einer Welle.
- (4) schließlich skaliert die reine Funktion von `ApplyFunction` die Kopie auf das 0,6-Fache und färbt sie grün.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> Hinweis: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` sind **nicht in RTMs Exportliste**; importieren Sie sie direkt aus `real_time_manim`, und `win.play(...)` spielt sie im Test problemlos ab.
>
> - Schreiben Sie das `ApplyMethod`-Argument nicht als `sq.shift(RIGHT)` — das ist ein bereits aufgerufener Rückgabewert, keine gebundene Methode, und löst `ValueError` aus; `m.shift` (ohne Klammern) ist die richtige Form.
> - Der Standardwert von `ApplyPointwiseFunction` für `run_time` ist 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`), deutlich länger als bei anderen Animationen; das Beispiel überschreibt ihn explizit mit 1.5.

Siehe auch: [Kern-Transformation](01-Transform-Kern-A-in-B-umwandeln.md) · [Weitere funktionsgesteuerte Transformationen](02b-Weitere-funktionsgetriebene-Transformationen-Zentrum-komplex-Matrix.md) · [Zustand speichern / Stil an Ort und Stelle](03-Zustand-speichern-In-Place-Stil-Restore-ScaleInPlace.md)
