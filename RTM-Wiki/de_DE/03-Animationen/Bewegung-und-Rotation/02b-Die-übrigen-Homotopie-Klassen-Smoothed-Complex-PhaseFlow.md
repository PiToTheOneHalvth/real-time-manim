# Die übrigen Homotopie-Klassen: Smoothed / Complex / PhaseFlow

Die drei Klassen aus „7.3 Homotopy“ des Handbuchs neben `Homotopy`: eine geglättete punktweise Neuzuordnung, eine Ansteuerung über komplexe Funktionen und ein Vektorfeld, das Verschiebung akkumuliert.

Alle drei Klassen sind als renderbar verifiziert (Signaturen aus dem Handbuch übernommen, Quelle `animation/movement.py`), und die drei Beispiele haben jeweils ihren eigenen Clip. `SmoothedVectorizedHomotopy` benötigt unter reinem Kommandozeilen-Rendering einen Workaround für einen Upstream-Fehler (siehe Beispiel und Hinweis).

## Parameter

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Erbt von `SmoothedVectorizedHomotopy(Homotopy)` (**kein eigenes `__init__`**, die Signatur wird vollständig von `Homotopy` geerbt), aus `animation/movement.py` (kein Docstring; aus dem Quelltext zusammengestellt). Wird wie `Homotopy` verwendet, ruft aber in jedem Frame `make_smooth()` auf dem Ergebnis auf, um die Kurve glatt zu halten (nur für `VMobject` gültig, andernfalls schlägt ein `assert` fehl).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | nimmt die alten Koordinaten und die Zeit entgegen, gibt die neuen Koordinaten aus (wie bei `Homotopy`). **akzeptiert** jede Funktion mit vier Argumenten |
| `mobject` | `Mobject` | — | das deformierte Objekt, **muss ein `VMobject` sein** (ein Vektorobjekt) |
| `run_time` | `float` | `3` | Dauer (Sekunden) |
| `apply_function_kwargs` | `dict \| None` | `None` | Parameter, die an `Mobject.apply_function` weitergegeben werden. Behoben (2026-10-16, Test `tests/test_gap_transform_motion.py`): Die eigentliche Ursache war, dass das Upstream-`VMobject.apply_function` `about_point` / `about_edge` deklarierte, ohne sie an die Elternklasse weiterzugeben (durchgängig in 0.19–0.21 der Fall), und RTM behebt dies mit einer einzeiligen Änderung in der eingebetteten Kopie plus einem idempotenten Laufzeit-Patch (der auch bei einem bereits importierten externen manim wirksam wird) |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`rate_func`…) |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen).

#### Beispiel: ein Kreis, der glatt gestaucht und dann gestreckt wird

Ein blauer Kreis wird durch `squash(x, y, z, t)` Punkt für Punkt abgebildet: Er streckt sich entlang x und staucht sich entlang y, während `t` fortschreitet, und seine Kontur bleibt durchgehend glatt.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # blauer Kreis
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # blendet Beschriftung und Kreis ein

        def squash(x, y, z, t):   # Parameter "homotopy": x strecken, y stauchen
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: `squash(x, y, z, t)` bildet jeden Punkt auf `(x*(1+0.9t), y*(1-0.45t))` ab – über 1,8 Sekunden streckt sich der blaue Kreis seitlich auf das 1,9-Fache, während er auf die Hälfte seiner Höhe gestaucht wird.

`SmoothedVectorizedHomotopy` ruft in jedem Frame `make_smooth()` auf dem Ergebnis auf, sodass die Kontur während des Streckens eine glatte Kurve bleibt und nie Ecken entstehen.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> Hinweis: Das Upstream-manim 0.21 verwendet in `SmoothedVectorizedHomotopy.interpolate_submobject` `VMobject`, ohne es zu importieren, sodass unter reinem manim die erste Interpolation `NameError` auslöst; das Hinzufügen von `movement.VMobject = VMobject` behebt dies (RTMs `compat.py` enthält diesen Fix bereits, und das Beispiel rendert problemlos).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

Erbt von `ComplexHomotopy(Homotopy)`, aus `animation/movement.py`. Sie beschreibt die Deformation mit einer komplexen Funktion `C × [0,1] -> C`: Intern wird `(x, y)` als komplexe Zahl `z` behandelt, `complex_homotopy(complex(x, y), t)` berechnet und anschließend Real- und Imaginärteil genommen (die `z`-Koordinate bleibt unverändert).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | nimmt eine komplexe Zahl und die Zeit entgegen, gibt eine neue komplexe Zahl aus. **akzeptiert** z. B. `lambda z, t: z * np.exp(1j * t * PI / 2)` (eine Drehung in der komplexen Ebene) |
| `mobject` | `Mobject` | — | das deformierte Objekt |
| `**kwargs` | `Any` | — | `run_time=3` von `Homotopy`, `apply_function_kwargs` und gemeinsame Parameter von `Animation` |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen).

#### Beispiel: Multiplikation mit e^(i*t*PI/2) dreht ihn an Ort und Stelle in der komplexen Ebene um 90°

Jeder Punkt des roten Quadrats wird als komplexe Zahl behandelt; nach der Multiplikation mit dem Rotationsfaktor dreht es sich an Ort und Stelle um 90°.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # rotes Quadrat
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # blendet Beschriftung und Quadrat ein
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # Parameter "complex_homotopy" (Drehung in der komplexen Ebene)
                                 run_time=2.9))
        win.play(Wait(1.6))   # hält an, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` bedeutet „eine komplexe Zahl mit einer Zahl vom Betrag 1 multiplizieren, deren Argument mit `t` von 0 bis PI/2 wächst“, was geometrisch einer Drehung jedes Punktes um 90° gegen den Uhrzeigersinn um den Ursprung entspricht.

Über 1,8 Sekunden vollendet das rote Quadrat seine 90°-Drehung an Ort und Stelle, und die `z`-Koordinate (senkrecht zur Seite) bleibt unberührt.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

Erbt von `PhaseFlow(Animation)`, aus `animation/movement.py` (kein Docstring; aus dem Quelltext zusammengestellt). Sie **akkumuliert Verschiebung Frame für Frame** entlang des Vektorfelds `function(point) -> velocity` (Verschiebung pro Frame `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), sodass sich eine Form entlang des Phasenflusses bewegt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | das Vektorfeld: nimmt einen Punkt entgegen, gibt eine Geschwindigkeit aus. **akzeptiert** z. B. `lambda p: np.array([-p[1], p[0], 0])` (ein Feld, das um den Ursprung rotiert) |
| `mobject` | `Mobject` | — | das bewegte Objekt |
| `virtual_time` | `float` | `1` | Verschiebungsmultiplikator |
| `suspend_mobject_updating` | `bool` | `False` | ob Updater ausgesetzt werden sollen (in einer Szene ohne Updater sehen `True`/`False` gleich aus) |
| `rate_func` | `Callable` | `linear` | Fortschrittsfunktion |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen).

#### Beispiel: ein Punkt, der von einem Vektorfeld geschoben wird und einen Bogen um ein Zentrum beschreibt

Ein grauer Punkt wird von einem rotierenden Vektorfeld geschoben und beschreibt einen Bogen um einen Mittelpunkt unten links.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # der vom Vektorfeld geschobene Punkt
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # das Rotationszentrum des Vektorfelds
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # blendet Beschriftung und Punkte ein
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # Parameter "function" (das Vektorfeld)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # Parameter "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # hält an, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Das Vektorfeld `lambda p: [-p[1]-1.3, p[0], 0]` ist das Feld der „Drehung gegen den Uhrzeigersinn um den Punkt `(-1.3, 0)`“ – `PhaseFlow` integriert in jedem Frame einen kleinen Schritt mit der aktuellen Geschwindigkeit, und der graue Punkt wird mitgeschoben und beschreibt einen Bogen um den grauen Punkt-Mittelpunkt darunter.

`virtual_time=1.2` ist der Schrittmultiplikator (größer läuft schneller), und `rate_func=linear` hält den gesamten Lauf auf einer konstanten Rate.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

Nicht demonstriert:

- `apply_function_kwargs` von `SmoothedVectorizedHomotopy` – behoben und verwendbar (2026-10-16, Test `tests/test_gap_transform_motion.py`); mit dem Standardwert `None` entspricht das Bild der alten Version, daher hat diese Seite keinen separaten Clip dafür.
- `suspend_mobject_updating` von `PhaseFlow` – kein Video: In einer Szene ohne Updater sehen `True`/`False` exakt gleich aus (`PhaseFlow` hat überhaupt keinen Parameter `apply_function_kwargs`, siehe seine `**kwargs`-Zeile).

---

Siehe auch: [Entlang eines Pfads und Homotopie](02-Bewegung-entlang-eines-Pfads-und-Homotopie-MoveAlongPath-Homotopy.md) · [Rotationsanimationen](01-Rotationsanimationen-Rotate-und-Rotating.md)
