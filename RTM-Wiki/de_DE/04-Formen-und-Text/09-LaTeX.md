# LaTeX

Dieser Abschnitt behandelt die drei Satzklassen `Tex` / `MathTex` / `SingleStringMathTex`: Fließtext mit eingemischten Formeln, reine Formeln (mit trennbaren Teilen) und die leichteste Einzelstring-Formel. Zu jeder Klasse gehört ein Beispiel.

> **Sowohl RTM als auch ManimCE nutzen LaTeX**: `Tex` / `MathTex` benötigen eine funktionierende LaTeX-Distribution auf dem Rechner; wenn Sie kein LaTeX installieren möchten, verwenden Sie [Typst](10-Typst.md) (`Typst` / `TypstMath`, oder schreiben Sie einfach `MathTex` und lassen Sie RTM es automatisch weiterleiten).
>
> **Der erste Render wartet auf den Compiler**: bei kaltem Cache kann ein LaTeX-Compile 1–2 Sekunden stocken; bei sichtbarem Fenster blendet RTM einen kleinen Hinweis „Formel wird kompiliert“ ein (siehe [Schnellstart](../00-Erste-Schritte/02-Schnellstart.md)); das ist kein Hänger.

## Parameter

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | erforderlich | Fließtext mit eingemischten Formeln; Formeln stehen in `$...$`, z. B. `r"The area is $A = \pi r^2$."` aus dem Beispiel |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 40 / 48 / 36 |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe (Fließtext und Formeln ändern sich gemeinsam); das Beispiel verwendet `TEAL` |
| `tex_environment` | `str` | `"document"` | äußere LaTeX-Umgebung; das Beispiel wechselt sie zu `"align*"` (einer Mathe-Umgebung) |

#### Beispiel: Schriftgröße / Farbe / Umgebung wechseln

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— Standard: Formeln in $...$ im Fließtext schreiben; font_size steuert die Gesamtgröße ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # die Parameter "*tex_strings / font_size"
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: die Gesamtfarbe (Fließtext und Formeln ändern sich gemeinsam) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # der Parameter "color"
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: wechselt zu einer Mathe-Umgebung (standardmäßig document) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # der Parameter "tex_environment"
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Sample 2: MathTex —— pure formulas with splittable parts ===========
```

Was dieser Code tut:

- Das erste ist gemischter Fließtext (`$A = \pi r^2$` ist eine Inline-Formel, Schriftgröße 40).
- Das zweite enthält nur eine Formel, als Ganzes in `TEAL` eingefärbt.
- Beim dritten wird `tex_environment` auf `"align*"` gesetzt, um zu sehen, wie derselbe Inhalt in einer Mathe-Umgebung gesetzt wird.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> Hinweis: Unter `tex_environment="document"` **keine** `\\` verwenden, um Zeilen manuell umzubrechen (das schlägt beim Kompilieren fehl, im Test mit beiden Engines konsistent); für einen Zeilenumbruch auf mehrere `Tex`-Objekte aufteilen oder zu einer Umgebung wie `align*`/`gather*` wechseln.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | erforderlich | jedes Positionsargument ist ein Teil; `{{ }}` zerlegt anschließend einen Teil in mehrere (siehe [Teil-Methoden](09b-Methoden-für-MathTex-Teile-Listen-und-Titel.md)) |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 48 / 44 |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe; das Beispiel verwendet `ORANGE` |

#### Beispiel: ein ganzer Formel-String / explizite Teile einfärben / Gesamtstil

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— Standard: jedes Positionsargument ist ein Teil; ein einzelner String kann mehrere $...$ enthalten ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # der Parameter "*tex_strings"
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— explizite Teile: jeder Teil ist eine eigene Einheit, praktisch, um später einen einzufärben ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # die Teile-Trennung mit "{{ }}"
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: der Gesamtstil ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # die Parameter "color / font_size"
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Sample 3: SingleStringMathTex —— a single formula string ===========
```

Was dieser Code tut: das erste schreibt direkt einen ganzen Formel-String; das zweite zerlegt `x^2+y^2=z^2` mit `{{ }}` in fünf Teile und färbt die Teile `x`/`y`/`z` rot, grün und blau ein; das dritte ist ein bestimmtes Integral mit `color=ORANGE` und Schriftgröße 44.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> Hinweis: In `MathTex` wird `$` nicht erneut geschrieben (es befindet sich bereits im Mathe-Modus); um nach Teil zuzugreifen, explizit aufteilen, denn `{{ }}` innerhalb eines einzelnen Strings trennt nur den ersten Teil heraus (im Test mit beiden Engines konsistent).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `tex_string` | `str` | erforderlich | nimmt nur **einen** String und trennt keine Teile; es ist das Glyph-Blatt von `Text` / `MathTex` |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 44 / 64 |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe; das Beispiel verwendet `TEAL` |

#### Beispiel: eine Summe / den ganzen String einfärben / die Schriftgröße vergrößern

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— nimmt nur einen einzelnen String: keine Teile-Trennung, das leichteste Formelobjekt ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # der Parameter "tex_string"
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— Unterschied zu MathTex: es hat nur einen Teil, daher kein Zugriff nach Teil möglich ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— font_size noch einmal ändern, um die Skalierung zu sehen ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut:

- Das erste ist eine Summenformel (Größe 44).
- Das zweite färbt den ganzen String in `TEAL` ein.
- Das dritte erhöht `font_size` auf 64, um die proportionale Skalierung zu sehen—alle drei sind ein einziger Teil ohne Unterteile zum Aufteilen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> Hinweis: `SingleStringMathTex` ist die leichteste der drei Klassen (eine einzige Ebene von Glyph-Blättern) und eignet sich für Fälle, in denen eine Formel nur angezeigt und nicht in Teile zerlegt werden muss; um nach Term einzufärben, `MathTex` verwenden und explizit aufteilen.

---

Siehe auch: [Teilstrings und Listen](09b-Methoden-für-MathTex-Teile-Listen-und-Titel.md) · [Typst](10-Typst.md) · [Text](08-Text.md)
