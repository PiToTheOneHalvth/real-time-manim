# Weitere funktionsgetriebene Transformationen (Zentrum / komplex / Matrix)

Die fortgeschrittenen Einträge aus der funktionsgetriebenen Familie: Neupositionierung durch Verschieben des Mittelpunkts, eine konforme Abbildung durch eine komplexe Funktion und eine lineare Transformation durch eine Matrix.

## Parameter

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

Wendet eine `center -> center`-Funktion nur auf den **Mittelpunkt** an und führt anschließend ein `move_to` des gesamten Objekts auf das Ergebnis aus — gut für Animationen, die „per Regel neu positionieren“, ohne die Form zu verändern.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (erforderlich) | Zentrum -> neues Zentrum |
| `mobject` | `Mobject` | — (erforderlich) | das zu transformierende Objekt |
| `**kwargs` | … | — | enthält `run_time=3.0` und die üblichen `Transform`/`Animation`-Parameter |

> **Rückgabe**: eine Instanz von `ApplyPointwiseFunctionToCenter` (Unterklasse von `ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

Wendet die komplexe Funktion `z -> f(z)` auf jeden Punkt des Objekts an (ruft intern `mobject.apply_complex_function` auf); geeignet für konforme Abbildungen wie `exp`, Rotation und Skalierung. Außerdem wird der Rotationsbogen automatisch aus `log(f(1)).imag` gesetzt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (erforderlich) | eine Abbildung von der komplexen Ebene in die komplexe Ebene |
| `mobject` | `Mobject` | — (erforderlich) | das zu transformierende Objekt |
| `**kwargs` | … | — | übliche `Transform`/`Animation`-Parameter |

> **Rückgabe**: eine Instanz von `ApplyComplexFunction` (Unterklasse von `ApplyComplexFunction(ApplyMethod)` ← `Transform`).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

Wendet eine lineare Transformationsmatrix auf das Objekt an (`2x2` oder `3x3`; `2x2` wird automatisch zu `3x3` erweitert, andere Größen lösen `ValueError("Matrix has bad dimensions")` aus); geeignet für Scherung, Streckung und Spiegelung. Die Formel lautet `p' = (p - about_point) @ matrix.T + about_point`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (erforderlich) | eine lineare 2x2- oder 3x3-Transformationsmatrix |
| `mobject` | `Mobject` | — (erforderlich) | das zu transformierende Objekt |
| `about_point` | `np.ndarray` | `ORIGIN` | der Ursprung der Transformation |
| `**kwargs` | … | — | enthält `run_time=3.0` und die üblichen `Transform`/`Animation`-Parameter |

> **Rückgabe**: eine Instanz von `ApplyMatrix` (Unterklasse von `ApplyMatrix(ApplyPointwiseFunction)`).

## Beispiele

#### Beispiel: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): ein Abschnitt pro Klasse, wobei `run_time` immer explizit übergeben wird:

- Neupositionierung des Zentrums: `lambda c: c + UP * 2.2`, die Form bleibt an Ort und Stelle.
- eine konforme Abbildung durch eine komplexe Funktion: `lambda z: np.exp(z)`.
- eine 2x2-Schermatrix: `[[1, 1], [0, 2 / 3]]` plus der vom Standard abweichende Anker `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
    ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter,
)
# Die drei folgenden Klassen stehen nicht in der Exportliste von RTM; sie sind zusammen mit dem mitgelieferten ManimCE aus real_time_manim zu importieren; getestet und funktionsfähig
# (das __init__ von ApplyPointwiseFunctionToCenter wird beim Import von real_time_manim.compat korrigiert)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ApplyPointwiseFunctionToCenter: nur der Mittelpunkt ändert sich, die Form bleibt an Ort und Stelle ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(d), run_time=0.9)
        win.play(                                   # das Zentrum wird nach der angegebenen Regel neu positioniert
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=2.0),   # Parameter run_time ✓ (Standardwert 3.0)
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=1.0)

        # --- 2. ApplyComplexFunction: eine konforme Abbildung durch eine komplexe Funktion (relativ zu ORIGIN) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # Parameter function + mobject ✓
                                      run_time=2.4), run_time=2.4)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ApplyMatrix: eine lineare 2x2-Transformation um einen benutzerdefinierten Anker ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # Parameter matrix ✓ (2x2 wird automatisch zu 3x3 erweitert)
                        about_point=DOWN * 2.6,      # Parameter about_point ✓ (vom Standard abweichendes ORIGIN)
                        run_time=2.3),               # Parameter run_time ✓ (Standardwert 3.0)
            run_time=2.3,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02b_More_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02b-More-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: drei Abschnitte, jeweils eine Art „funktionsgetriebene“ Transformation.

- (1) Das Zentrum des gelben Punktes wird durch die Regel `c + UP * 2.2` neu positioniert — der Punkt selbst wird nicht skaliert oder verzerrt, er wird als Ganzes nach oben verschoben.
- (2) Das grüne Quadrat durchläuft eine konforme `exp(z)`-Abbildung relativ zu ORIGIN: gerade Kanten werden zu Bögen, und das Ganze breitet sich nach oben und nach rechts aus.
- (3) Der Text `Hello` wird durch die Schermatrix `[[1, 1], [0, 2/3]]` transformiert — horizontal nach rechts geschert, vertikal gestaucht —, wobei der Anker am unteren Rand des Frames liegt (`about_point=DOWN * 2.6`), sodass der Text um seine Unterkante statt um sein Zentrum geschert wird.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> Hinweis: Keine dieser drei Klassen steht in der Exportliste von RTM; sie sind einfach aus `real_time_manim` zu importieren.
>
> **`ApplyPointwiseFunctionToCenter` hat in ManimCE 0.21 einen Upstream-Bug im Konstruktor** (`super().__init__` übergibt `mobject` nicht, sodass die direkte Verwendung `TypeError` auslöst); RTM behebt dies automatisch, sobald `real_time_manim.compat` importiert wird — deshalb lautet der Beispielkommentar „fixed up by real_time_manim.compat at import time“.
>
> `ApplyMatrix` akzeptiert nur 2x2 / 3x3; jede andere Größe löst `ValueError("Matrix has bad dimensions")` aus.

Nicht demonstriert: keine — jeder sichtbare Parameter der drei Klassen auf dieser Seite wird explizit gezeigt.

Siehe auch: [Methoden- und funktionsgetriebene Transformationen](02-Methoden-und-funktionsgesteuerte-Transformationen.md) · [Kern-Transform](01-Transform-Kern-A-in-B-umwandeln.md) · [Zustand speichern / In-place-Stil](03-Zustand-speichern-In-Place-Stil-Restore-ScaleInPlace.md)
