# Typst

RTM hat einen eingebauten **Typst**-Renderingpfad: Formeln und Text setzen, ohne LaTeX zu installieren. Die drei Beispiele sind `Typst` (einen ganzen Inhaltsblock setzen), `TypstMath` (nur einen mathematischen Ausdruck schreiben) und die **automatische Weiterleitung** von `MathTex` (LaTeX wie gewohnt schreiben – intern wird es in Typst-Typographie umgewandelt).

> **Nur RTM**: `Typst` / `TypstMath` sind RTM-Typographieklassen; ManimCE 0.21 hat **kein** `TypstMath`, daher sind alle drei Beispiele in diesem Abschnitt **nur RTM-Renders** (es gibt kein ManimCE-Gegenstück).
>
> **Der erste Render wartet auf den Compiler**: Bei kaltem Cache dauert eine Typst-Kompilierung (oder LaTeX als Fallback) einige hundert Millisekunden bis ein bis zwei Sekunden; bei sichtbarem Fenster blendet RTM einen kleinen Hinweis „Formel wird kompiliert“ ein (siehe [Schnellstart](../00-Erste-Schritte/02-Schnellstart.md)); es ist kein Hänger.

## Parameter

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `typst_code` | `str` | erforderlich | die Typst-Quelle; Mathematik steht in `$...$` (z. B. `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 40 / 36 |
| `typst_preamble` | `str` | `""` | **vorangestellte Definitionen** zur Quelle (`#set`, `#let` usw.); das Beispiel nutzt sie, um die Textgröße zu setzen |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe; das Beispiel verwendet `TEAL` |
| `stroke_width` | `float \| None` | `None` | Konturbreite; das Beispiel verwendet `1` |
| `font_paths` | `list \| None` | `None` | zusätzliche Schriftverzeichnisse (für eigene Schriften) |
| `track_baselines` | `bool` | `False` | ob an Grundlinien ausgerichtet wird (nützlich für mehrzeiligen Text) |
| `should_center` | `bool` | `True` | ob das Ergebnis im Ursprung zentriert wird; `False` behält im Beispiel die ursprüngliche Position bei |
| `height` | `float \| None` | `None` | auf eine gegebene Höhe skalieren (eine Alternative zu `font_size`) |

#### Beispiel: Schriftgröße / Farbe und Kontur / Präambel / nicht zentriert + Höhe

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard: font_size=48, zentriert; Typst-Syntax ($...$ enthält Mathematik) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # die Parameter "typst_code / font_size"
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: Gesamtfarbe und Kontur ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # die Parameter "color / stroke_width"
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: dem gesamten Block Definitionen voranstellen (hier wird eine Farbe definiert) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # der Parameter "typst_preamble"
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: nicht zentriert, über die Höhe skaliert ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # die Parameter "should_center / height"
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: TypstMath —— nur einen mathematischen Ausdruck schreiben =============
```

Was dieser Code tut: vier `Typst`-Objekte, die jeweils eine Parametergruppe demonstrieren.

- Das erste ist der einfachste Typst-Text (`$pi r^2$` ist Mathematik).
- Das zweite ergänzt `color=TEAL` und `stroke_width=1`.
- Das dritte nutzt `typst_preamble`, um zuerst `#set text(size: 12pt)` zu schreiben, wodurch das `#text(fill: hot)[hot]` im Rumpf wirksam wird.
- Das Objekt oben rechts setzt `should_center=False` und `height=1.2`, zeigt also nur das skalierte Ergebnis, ohne in den Ursprung zurückzukehren.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> Hinweis: Typst-Mathematik wird in `$...$` eingefasst (anders als LaTeX' `$`, das innerhalb des Strings paarweise geschrieben werden muss), und Dinge wie mit `#let` definierte Farben müssen in `typst_preamble` oder vor dem Rumpf stehen; wenn sowohl `height` als auch `font_size` angegeben sind, gewinnt `height`.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `math_expression` | `str` | erforderlich | nur den mathematischen Ausdruck schreiben (er wird intern in `$ ... $` eingefasst); das Beispiel verwendet `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` |
| `**kwargs` | `Any` | — | an `Typst` durchgereicht (`font_size` / `color` / `stroke_width` …); das Beispiel gibt `color=ORANGE` an |

#### Beispiel: Summe / Integral / Matrix / Quadratwurzel

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard: den Ausdruck direkt schreiben (er wird automatisch in $ ... $ eingefasst) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # der Parameter "math_expression"
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— die übrigen Parameter werden an Typst durchgereicht: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # der Parameter "**kwargs (color)"
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— Brüche / Quadratwurzeln / Matrizen ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: automatische Weiterleitung —— MathTex läuft unter RTM über Typst =
```

Was dieser Code tut:

- Oben steht die Summenformel (Standardgröße 44).
- In der Mitte steht ein bestimmtes Integral mit `color=ORANGE` (durchgereichte Parameter).
- In der unteren Reihe setzt links `mat(1, 2; 3, 4)` eine Matrix und rechts `sqrt(2) approx 1.414`; das zeigt die Mathematikfunktions-Syntax von Typst (`mat` / `sqrt` / `integral` / `approx`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> Hinweis: Die Typst-Mathematiksyntax unterscheidet sich von LaTeX (`sqrt(x)` statt `\sqrt{x}`, Brüche als `a/b`, Matrizen als `mat(...)`); innerhalb von `TypstMath` **kein** `$` selbst schreiben, sonst entstehen zwei verschachtelte Ebenen.

### Automatische Weiterleitung: `MathTex` schreibt LaTeX wie gewohnt

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # unter RTM wird es intern in Typst-Typographie umgewandelt
```

| Element | Beschreibung |
| --- | --- |
| `MathTex` | wie LaTeX geschrieben (`\frac`, `\sqrt`…), und RTM **wandelt es intern in Typst um**, sodass lokal keine LaTeX-Installation nötig ist |
| Teil-Schnittstelle | Die Teilfärbung / das Abrufen von Teilen bei `MathTex` (`set_color_by_tex`, `get_part_by_tex` usw.) funktioniert wie gewohnt; siehe [Teil-Methoden](09b-Methoden-für-MathTex-Teile-Listen-und-Titel.md) |
| `TypstMath`-Gegenstück | dieselbe Formel in Typst-Syntax geschrieben (`a/b + sqrt(x)`), mit gleicher Form und Position |

#### Beispiel: `MathTex` / `TypstMath` nebeneinander zur selben Formel / Teilfärbung

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— MathTex schreibt LaTeX wie gewohnt; RTM wandelt es intern in Typst-Typographie um (kein lokales LaTeX nötig) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # der Parameter "MathTex (automatische Weiterleitung)"
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— dieselbe Formel mit TypstMath geschrieben, gleiche Form und Position ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— die Teilfärbung und andere Schnittstellen von MathTex funktionieren weiterhin wie gewohnt ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: oben schreibt `MathTex(r"\frac{a}{b} + \sqrt{x}")` LaTeX; unten schreibt `TypstMath("a/b + sqrt(x)")` denselben Ausdruck, und beide werden nahezu identisch gesetzt – die LaTeX-Syntax wird unter RTM also in Typst umgewandelt; schließlich färbt `MathTex(r"E = mc^2")` mit `mt2[0].set_color(YELLOW)` einen Teil, was zeigt, dass die Teil-Schnittstelle weiterhin funktioniert.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> Hinweis: Die automatische Weiterleitung funktioniert für **gängige LaTeX-Befehle**, aber einige wenige Makros (eigene `\newcommand`, komplexe im `tikz`-Stil) haben keine Entsprechung; wenn etwas nicht gesetzt wird, auf `TypstMath` umsteigen und die Typst-Syntax direkt schreiben.

---

Siehe auch: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Teil-Methoden](09b-Methoden-für-MathTex-Teile-Listen-und-Titel.md)
