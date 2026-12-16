# Tauschen / Kopieren von Transformationen

Diese Seite behandelt drei Arten von Transformationen:

- die „Copy“-Transformation, die das Original unverändert lässt (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, die zwei Objekte entlang eines Bogens tauschen
- `CyclicReplace` / `Swap`, die mehrere Objekte in die Plätze der jeweils anderen rotieren

## Parameter

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**Lässt das Original unverschoben** und sorgt dafür, dass `target_mobject` sich zuerst an die Form des Originals angleicht und dann zurück zu seiner eigenen Form und Position interpoliert; optisch sieht es aus wie „aus dem Original entsteht eine Kopie“. Ein Zielobjekt, das nicht in der Szene ist, wird automatisch hinzugefügt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Quellobjekt, **bleibt unverändert** |
| `target_mobject` | `Mobject` | — (erforderlich) | das Zielobjekt; es wird zur Szene hinzugefügt und gemorpht |
| `**kwargs` | … | — | gemeinsame `Transform`/`Animation`-Parameter |

> **Gibt zurück**: eine `TransformFromCopy`-Instanz (Unterklasse von `TransformFromCopy(Transform)`).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

Erzwingt, dass sich die Punkte entlang eines **Halbkreisbogens im Uhrzeigersinn / gegen den Uhrzeigersinn** zur Zielposition bewegen (Standard-Bogenwinkel `-π` / `+π`), sodass zwei Objekte „umeinander herum tauschen“, statt sich auf einer Geraden zu kreuzen. Beide nehmen exakt dieselben Parameter; nur der Standardwert von `path_arc` unterscheidet sich.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Quellobjekt |
| `target_mobject` | `Mobject` | — (erforderlich) | das Zielobjekt |
| `path_arc` | `float` | Clockwise `-np.pi` / Counterclockwise `+np.pi` | der Bogenwinkel; änderbar |
| `**kwargs` | … | — | `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) und die gemeinsamen `Animation`-Parameter |

> **Gibt zurück**: eine Instanz der entsprechenden Klasse (beide sind `Transform`-Unterklassen).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

Lässt mehrere Objekte **durch die Plätze der jeweils anderen rotieren**: das erste bewegt sich auf die Position des zweiten, das zweite auf die des dritten … und das letzte zurück auf die des ersten, standardmäßig entlang eines 90°-Bogens; bei zwei Objekten ist es einfach ein „Tausch“. `Swap` hat keinen eigenen Konstruktor — es ist dieselbe Sache unter einem schlichteren Namen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` oder mehrere `Mobject`s | — (erforderlich) | wird eine einzelne `Group` übergeben, wird sie direkt verwendet, andernfalls baut der Code intern `Group(*mobjects)` |
| `path_arc` | `float` | `90 * DEGREES` | der Bogenwinkel, dem die Rotation folgt |
| `**kwargs` | … | — | gemeinsame `Transform`/`Animation`-Parameter |

> **Gibt zurück**: eine Instanz der entsprechenden Klasse (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## Beispiele

#### Beispiel: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap` tauscht zwei Buchstaben mit dem vom Standard abweichenden `path_arc=180 * DEGREES`;
- `TransformFromCopy` verwendet MathTex-Formeln, um zu zeigen, dass das Original an Ort und Stelle bleibt;
- `Clockwise` / `Counterclockwise` tauschen zwei Punkte entlang von ±π-Halbkreisbögen;
- `CyclicReplace` rotiert drei Zahlen durch die Plätze der jeweils anderen.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# Die folgenden fünf Klassen stehen nicht in der Exportliste von RTM; importiere sie zusammen mit dem mitgelieferten ManimCE aus real_time_manim; getestet und funktionierend
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Swap: zwei Objekte tauschen die Plätze entlang eines Bogens ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=2.0), run_time=2.0)   # Parameter *mobjects / path_arc ✓
        # Hinweis: In RTM müssen Objekte, die mit self.add zur Szene hinzugefügt wurden, jeweils
        #     einzeln mit FadeOut ausgeblendet werden (ein VGroup-Fade betrifft nur Mitglieder, die
        #     durch eine win.play-Animation hinzugefügt wurden), daher werden sie hier einzeln ausgeblendet.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=1.0)

        # --- 2. TransformFromCopy: das Original bleibt, das Ziel entsteht daraus ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(eq1), run_time=1.2)
        win.play(TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth), run_time=2.0)   # Parameter ✓ (das Original bleibt)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=1.0)

        # --- 3. ClockwiseTransform: der Punkt tauscht entlang eines Halbkreisbogens im Uhrzeigersinn ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=2.0), run_time=2.0)   # Parameter path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=1.0)

        # --- 4. CounterclockwiseTransform: Tausch entlang eines Halbkreisbogens gegen den Uhrzeigersinn (entgegengesetzte Richtung zu (3)) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=2.0), run_time=2.0)   # Parameter ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=1.0)

        # --- 5. CyclicReplace: drei Objekte rotieren in die Plätze der jeweils anderen ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.9)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=2.3), run_time=2.3)   # Parameter ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_04_Swapping_and_Copy_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "04-Swapping-and-Copy-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: fünf Abschnitte, die fünf Arten von „Tausch / Kopie“ zeigen.

- (1) `Swap(a, b, path_arc=180°)` lässt A und B entlang eines Halbkreisbogens die Plätze tauschen.
- (2) `TransformFromCopy` „kopiert“ vom Original `x = 1` und lässt `x^2 = 1` daraus entstehen, wobei das Original links an Ort und Stelle bleibt.
- (3) (4) zwei Punkte fliegen entlang eines Halbkreisbogens im bzw. gegen den Uhrzeigersinn zu den Positionen des jeweils anderen (entgegengesetzte Richtungen, symmetrische Pfade).
- (5) `CyclicReplace` schickt 1 -> auf die Position von 2, 2 -> auf die Position von 3 und 3 zurück auf die Position von 1, wobei alle drei gleichzeitig entlang eines 90°-Bogens rotieren.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> Hinweis: Keine dieser fünf Klassen steht in der Exportliste von RTM; importiere sie einfach aus `real_time_manim` — im Test laufen sie einwandfrei.
>
> Das Beispiel enthält außerdem zwei RTM-spezifische Besonderheiten:
>
> - Objekte, die mit `self.add` zur Szene hinzugefügt werden, müssen **jeweils einzeln mit `FadeOut` ausgeblendet werden** (ein VGroup-Fade betrifft nur Mitglieder, die durch eine `win.play`-Animation hinzugefügt wurden; Objekte, die direkt mit `self.add` hinzugefügt wurden, blenden auch dann nicht aus, wenn du sie in eine VGroup packst).
> - um die Bogenrichtung von `Clockwise` / `CounterclockwiseTransform` umzukehren, muss nur `path_arc` geändert werden; das Beispiel übergibt die dokumentierten Standardwerte ±π explizit, damit der Bogen mit dem Auge sichtbar ist.

Siehe auch: [Kern-Transformation](01-Transform-Kern-A-in-B-umwandeln.md) · [Abwägungen zwischen Kopie und Fade-Through, siehe die Fade-Through-Seite](05-Fade-out-Fade-in-Transformationen.md) · [Die Grow-Familie](../Wachstum/01-Grow-Die-Grow-Familie-aus-einem-Punkt-Zentrum-Kante.md)
