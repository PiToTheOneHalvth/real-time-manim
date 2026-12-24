# Bewegung entlang eines Pfads und Homotopie (MoveAlongPath / Homotopy)

Die beiden Hauptklassen aus dem Handbuch „7.2 Entlang eines Pfads bewegen“ und „7.3 Homotopie (punktweise funktionsgetrieben)“: Die eine bewegt ein Objekt proportional entlang eines Vektorpfads, die andere bildet die gesamte Form Punkt für Punkt mit `(x, y, z, t) -> (x', y', z')` ab.

Beide Klassen sind als renderbar verifiziert (sie durchlaufen die RTM-native Implementierung), und die beiden Beispiele haben jeweils ihren eigenen Clip. Die anderen drei Klassen im selben Abschnitt finden sich in [Weitere Homotopie-Klassen](02b-Die-übrigen-Homotopie-Klassen-Smoothed-Complex-PhaseFlow.md).

## Parameter

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

Erbt von `MoveAlongPath(Animation)`, aus `animation/movement.py`. Die Klasse bewegt ein Objekt **proportional entlang des Pfads eines anderen VMobject** (in jedem Frame nimmt sie `path.point_from_proportion(rate_func(alpha))` und führt `move_to` aus); das ist die Standardlösung für „einen Punkt, der eine Trajektorie nachzeichnet“ und „ein Objekt, das sich entlang einer Kurve bewegt“.

Hinweis: Sie ändert nur die Position, nicht die Ausrichtung.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das bewegte Objekt |
| `path` | `VMobject` | — | der Pfad. **akzeptiert** nur Vektorobjekte: `Line`, `Arc`, `Circle`, ein benutzerdefiniertes `VMobject`… |
| `suspend_mobject_updating` | `bool` | `False` | ob updater ausgesetzt werden sollen (bei einem Pfad, der updater benötigt, `False` beibehalten; bei einem Pfad ohne updater wirken `True`/`False` gleich) |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`run_time`, `rate_func`, `lag_ratio`…) |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen).

#### Beispiel: Ein oranger Punkt umrundet einmal einen gezeichneten kreisförmigen Pfad

Zuerst wird ein grauer kreisförmiger Pfad gezeichnet (damit die Trajektorie sichtbar ist), danach läuft ein oranger Punkt mit konstanter Geschwindigkeit eine volle Runde auf ihm entlang.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signaturbezeichnung
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # grauer kreisförmiger Pfad
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # oranger Punkt am Startpunkt
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # blendet Bezeichnung und Punkt ein
        win.play(Create(path, run_time=1.5, rate_func=linear))   # zeichnet den Pfad (damit die Trajektorie sichtbar ist)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # Parameter "path / run_time / rate_func"
        win.play(Wait(1.6))   # wartet, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Zuerst zeichnet er mit `Create` den grauen kreisförmigen Pfad selbst, dann bewegt `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` den orangen Punkt in jedem Frame über `path.point_from_proportion(alpha)` auf die Trajektorie — nur die Position ändert sich, die Ausrichtung nicht. `rate_func=linear` macht die gesamte Runde gleichmäßig.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> Hinweis:
>
> - `rate_func` bestimmt direkt die Geschwindigkeitskurve entlang des Pfads: `linear` steht für konstante Rate, `smooth` ist an beiden Enden langsam und in der Mitte schnell.
> - Ändert man die Form des Pfads, ändert sich auch der nächste abgetastete Punkt; deshalb ergibt ein Pfad als sichtbare Trajektorienlinie Sinn.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Erbt von `Homotopy(Animation)`, aus `animation/movement.py`. Die Klasse **bildet die gesamte Form Punkt für Punkt** durch die angegebene Funktion ab, `(x, y, z, t) -> (x', y', z')`, wobei `t` von 0 bis 1 läuft.

Sie kann kontinuierliche Verformungen des gesamten Körpers erzeugen, wie „ein in eine Welle gedrückter Block“ oder „fließender Schleim“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | nimmt die alten Koordinaten und die Zeit entgegen und gibt die neuen Koordinaten aus. **akzeptiert** jede Funktion mit vier Argumenten (z. B. `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | das verformte Objekt (wird in jedem Frame aus einer Kopie des Ausgangszustands neu berechnet) |
| `run_time` | `float` | `3` | Dauer (Sekunden) |
| `apply_function_kwargs` | `dict \| None` | `None` | Parameter, die an `Mobject.apply_function` weitergegeben werden (z. B. `about_point` / `about_edge`). Bereits akzeptiert und weitergegeben (abgeschlossen am 2026-10-16, Test `tests/test_gap_transform_motion.py`): Ein ungültiger Schlüssel löst zur Konstruktionszeit einen `TypeError` aus; wenn nicht übergeben, ist das Verhalten bitgenau identisch wie zuvor |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`rate_func`…) |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen).

#### Beispiel: Ein Rechteck wird Punkt für Punkt in ein welliges Band abgebildet

Ein gelbes Rechteck wird über 2 Sekunden Frame für Frame durch `wave(x, y, z, t)` in ein wellig schwingendes Band abgebildet.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signaturbezeichnung
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # gelbes Rechteck
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # blendet Bezeichnung und Rechteck ein

        def wave(x, y, z, t):   # Parameter "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # Parameter "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # wartet, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` bildet jeden Eckpunkt des Rechtecks über 2 Sekunden Frame für Frame durch `wave(x, y, z, t)` ab — eine Sinusfunktion, die mit `x` und der Zeit variiert, wird entlang `y` addiert, sodass aus dem Rechteck ein welliges Band wird, das vor und zurück schwingt.

`t` läuft von 0 bis 1, und die Funktion hinterlässt keine Restverschiebung; daher kehrt die Form am Ende in ihre ursprüngliche Gestalt zurück.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> Hinweis: `Homotopy` berechnet jeden Frame aus einer **Kopie des Ausgangszustands** neu; daher sollte man nicht erwarten, dass sie am Ende „in einem Zwischenzustand stehen bleibt“; für die geglättete Version (die in jedem Frame `make_smooth()` aufruft) siehe `SmoothedVectorizedHomotopy` in [Weitere Homotopie-Klassen](02b-Die-übrigen-Homotopie-Klassen-Smoothed-Complex-PhaseFlow.md).

---

Siehe auch: [Rotationsanimationen](01-Rotationsanimationen-Rotate-und-Rotating.md) · [Weitere Homotopie-Klassen](02b-Die-übrigen-Homotopie-Klassen-Smoothed-Complex-PhaseFlow.md) · [Updater-Animationen](../Updater-Animationen/01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md)
