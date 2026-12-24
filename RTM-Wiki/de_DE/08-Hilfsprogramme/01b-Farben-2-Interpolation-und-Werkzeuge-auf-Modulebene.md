# Farben (2): Interpolation und Werkzeuge auf Modulebene

Weiterführend zu [Farben](01-Farben-1-das-ManimColor-Objekt-und-Farbtransformationen.md): Zweifarben-Interpolation für `ManimColor`, eine kurze Tabelle der Methoden pro Kanal sowie Interpolation / Mittelwertbildung / zufällige Farbauswahl plus eine Reihe von Funktionen zur Umwandlung zwischen Farbe und Float, alle verfügbar über `from manim import ...`. Beide Beispiele auf dieser Seite wurden in RTM gerendert (das Beispiel zur zufälligen Farbauswahl verwendet einen festen Seed, damit beide Engines dieselben Farben zeichnen).

## Parameter

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

Lineare Interpolation im RGBA-Raum: `alpha=0` entspricht der Farbe selbst, `alpha=1` entspricht `other`; Gradienten, wertgesteuerte Färbung und animierte Farbübergänge basieren alle darauf.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `other` | `ManimColor` | erforderlich | Zielfarbe; jede parsbare Farbe funktioniert |
| `alpha` | `float` | erforderlich | Interpolationsposition 0–1; 0 = Ausgangsfarbe, 1 = Zielfarbe, dazwischen linear |

> **Gibt zurück**: ein neues `ManimColor` (das Original bleibt unverändert).

#### Beispiel: ein neunstufiges `RED → BLUE`-Interpolationsband

`alpha` wird gleichmäßig in 9 Schritte von 0 bis 1 aufgeteilt und Block für Block eingeblendet; der mittlere Block wechselt zur Funktionsform auf Modulebene `interpolate_color(...)` — seine Farbe ist bitidentisch mit der von `interpolate`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #schreibt den Titel

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha gleichmäßig in 9 Schritte von 0 bis 1 aufgeteilt
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 Farbblöcke
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #als Interpolationsband anordnen, von links nach rechts
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #der mittlere Block wechselt zur Funktionsform; die Farbe ist bitidentisch zu interpolate
        lab = MathTex(r"\text{RED.interpolate}(\text{BLUE},\, i/8)", font_size=28, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #beschriftet den Aufruf über dem Band
        l0 = MathTex(r"\alpha = 0\;\; \text{RED}", font_size=28, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #left end = self
        l1 = MathTex(r"\alpha = 1\;\; \text{BLUE}", font_size=28, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #right end = target color
        lm = MathTex(r"\text{interpolate_color}(\text{RED}, \text{BLUE}, 0.5)", font_size=24, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #der mittlere Block = dasselbe Ergebnis wie die Funktionsform
        self.add(lab, l0, l1, lm)   #fügt die Beschriftungen zuerst zur Szene hinzu (die Blöcke werden später einzeln eingeblendet)
        for m in sq:   #Block für Block mit steigendem alpha einblenden, damit die Farbänderung sichtbar ist
            win.play(FadeIn(m), run_time=0.4)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=1.0)   #die drei Beschriftungen werden eingeblendet
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Neun Blöcke leuchten nacheinander von Rot nach Blau auf, bei `alpha = 0, 1/8, …, 1`; der mittlere Block wird absichtlich als `interpolate_color(RED, BLUE, 0.5)` neu geschrieben — es ist kein Farbunterschied sichtbar, was beweist, dass beide Formen dasselbe Ergebnis liefern. Das linke Ende ist mit `alpha=0` (Original) beschriftet und das rechte Ende mit `alpha=1` (Ziel), was zeigt, dass die Interpolation jeweils um eine Stufe weiterschreitet. Die Interpolationsformel, die `α = 0/1`-Beschriftungen und der Funktionsname sind alle mit `MathTex` (Typst-Route) als mathematischer Text gesetzt.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> Hinweis: `interpolate` interpoliert im **RGBA**-Raum — wenn die beiden Enden unterschiedliche Deckkraft haben, verschiebt sich auch das dazwischenliegende `alpha` linear; um nur die Farbe und nicht die Deckkraft zu ändern, kombiniert man es mit `opacity(...)`.

### Weitere häufig verwendete `ManimColor`-Methoden (Schnelltabelle)

Unterstützt die Operatoren `+ - * / // % **`, `~color`, `int()`, `color[i]` und `==` (Indexierung und Vergleich); die als abgedeckt markierten Einträge erscheinen in den beiden Beispielen unten.

| Signatur | Häufigkeit | Bedeutung |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 Floats 0–1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 Ganzzahlen 0–255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 Floats 0–1 (mit Alpha) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 Ganzzahlen 0–255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | RGBA-Array mit anderem Alpha |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | wie oben, Integer-Form |
| `to_integer() -> int` | ⚪ | `0xRRGGBB`-Integer (verwirft Alpha) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, jeweils 0–1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, jeweils 0–1 |
| `invert(with_alpha=False) -> Self` | 🟡 | lineare Inversion pro Kanal (gibt ein neues Objekt zurück) — **in Beispiel 2 gezeigt** |
| `opacity(opacity) -> Self` | 🟡 | ersetzt nur Alpha, behält die Farbe bei — **in Beispiel 2 gezeigt** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | gibt anhand der Luminanz die besser lesbare Farbe eines Paares zurück (standardmäßig Weiß/Schwarz) — dunkler Hintergrund: weißer Text, heller Hintergrund: schwarzer Text — **in Beispiel 2 gezeigt** |
| `into(class_type) -> Self` | ⚪ | in eine andere Farbraumklasse umwandeln (z. B. `HSV`), interner Wert unverändert |
| `gradient(colors, length)` | ⚪ | **löst `NotImplementedError` aus** — stattdessen `color_gradient` auf Modulebene verwenden |
| `ManimColorDType` | ⚪ | interner Float-Dtype, nur für Arbeit auf numpy-Ebene |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

Die Funktionen zur Farbauswahl machen jeweils etwas anderes:

- `interpolate_color(c1, c2, alpha)` ist die Funktionsform von `c1.interpolate(c2, alpha)`, praktisch für `lambda`s;
- `average_color(*colors)` mittelt pro Kanal zur mittleren Farbe (**ignoriert Alpha**; Ergebnisdeckkraft 1.0);
- `random_color()` wählt zufällig eine Farbe aus der gesamten Manim-Palette aus;
- `random_bright_color()` ist eine zufällige Farbe, die zur Hälfte mit `WHITE` gemischt wird (**aufwändig** — nicht massenhaft in einer Schleife aufrufen).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | erforderlich | die beiden Enden der Interpolation; jede parsbare Farbe funktioniert |
| `alpha` | `float` | erforderlich | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | erforderlich | zu mittelnde Farben (≥1) |

> **Gibt zurück**: ein `ManimColor`.

#### Beispiel: Farbauswahlfunktionen und drei Instanzmethoden zusammen

Drei Zeilen, die jeweils eine Gruppe demonstrieren:

- Die erste Zeile enthält drei Farbauswahlfunktionen (Durchschnitt / zufällig / hell zufällig, wobei der Zufallsteil durch `random.seed(7)` fixiert wird);
- Die zweite Zeile zeigt `invert()` / `opacity(0.35)`;
- Die dritte Zeile zeigt die Textfarbe, die `contrasting()` auf dunklen und hellen Panels automatisch wählt.

```python
import random
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #schreibt den Titel

        random.seed(7)   #fixiert den Zufalls-Seed, damit jeder Lauf (auf beiden Engines) dieselben Farben zeichnet
        # —— Zeile 1: drei Farbauswahlfunktionen ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #Durchschnitt / zufällig / hell zufällig
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #drei Blöcke in einer Reihe, mit Abstand für die Beschriftungen
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #Funktionsname unter jedem Block
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #Hex-Ergebnis über jedem Block
        # —— Zeile 2: drei Instanzmethoden ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #Original / Inversion pro Kanal / nur Alpha getauscht
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #drei Blöcke in einer Reihe
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #Methodenname unter jedem Block
        # —— Zeile 3: contrasting wählt eine lesbare Textfarbe ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #dunkles Hintergrundpanel
        dtx = MathTex(r"\text{dark bg} \to \text{white text}", font_size=30,
                      color=ManimColor("#333333").contrasting()).move_to(dark)   #picks white text on the dark panel
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #helles Hintergrundpanel
        ltx = MathTex(r"\text{light bg} \to \text{black text}", font_size=30,
                      color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #picks black text on the light panel
        self.add(gt, gh, mt)   #Beschriftungen kommen zuerst hinein
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=1.2)   #Blöcke und Beschriftungen von Zeile 1
        win.play(FadeIn(msw), FadeIn(mt), run_time=1.2)   #Blöcke und Beschriftungen von Zeile 2
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=1.2)   #Kontrastpanels von Zeile 3
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Drei Zeilen, die jeweils eine Gruppe demonstrieren.

- Die drei Blöcke der ersten Zeile sind der „Rot-Blau-Durchschnitt“ (ein Rosaviolett), die von `random_color()` gezogene Farbe und die blasse Farbe, die `random_bright_color()` durch Mischen zur Hälfte mit Weiß erzeugt; über jedem Block steht sein `to_hex()`.
- Die zweite Zeile beginnt mit reinem Rot: `invert()` ergibt das cyanblaue Komplement, `opacity(0.35)` ergibt ein durchscheinendes Rot (Dunkelrot auf dem schwarzen Hintergrund).
- Die beiden Panels der dritten Zeile sind dunkel und hell, und `contrasting()` wählt weißen bzw. schwarzen Text dafür — die Beschriftungen sind mit `MathTex` als Mathetext mit `\to`-Pfeilen gesetzt (dunkler Hintergrund → weißer Text, heller Hintergrund → schwarzer Text), nicht mehr als schlichtes ASCII `->`.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> Hinweis:
>
> - `random_color()` / `random_bright_color()` verwenden den globalen Zufallszustand von Python, daher **unterscheiden sich die Farben bei jedem Lauf** — das `random.seed(7)` am Anfang des Beispiels ist dafür da, dass beide Engines und jeder Render dieselben Farben zeichnen; in echten Projekten sollte man den Seed selbst kontrollieren.
> - `random_bright_color()` ist offiziell als „aufwändig“ markiert — nicht in einer großen Schleife verwenden.

### Weitere Werkzeuge im Farbmodul

| Signatur | Bedeutung |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | jede parsbare Farbe → 3 Floats 0–1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 Floats 0–1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 Ganzzahlen 0–255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 Ganzzahlen 0–255 |
| `rgb_to_color(rgb) -> ManimColor` | 3er-Array → Farbe |
| `rgba_to_color(rgba) -> ManimColor` | 4er-Array → Farbe |
| `rgb_to_hex(rgb) -> str` | 3er-Array → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 Floats |
| `invert_color(color) -> ManimColor` | Funktionsform von `color.invert()` |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | Schattierung anhand der Oberflächenausrichtung relativ zur Lichtquelle (benutzerdefiniertes 3D-Shading) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` mit les- und schreibbaren Attributen `hue/saturation/value` (Aliase `h/s/v`); `RGBA` ist ein Alias von `ManimColor` |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | seedbarer Farbgenerator; `sample_colors` schränkt die Kandidatenpalette ein |

Nicht demonstriert: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — alle sind Wertabfragen / Darstellungsänderungen, die Zahlen zurückgeben und nichts Visuelles erzeugen.

`ManimColor.gradient` — löst immer `NotImplementedError` aus; stattdessen `color_gradient` verwenden.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — bitgenau äquivalent zu den entsprechenden Methoden, die bereits in den Beispielen gezeigt wurden (`RandomColorGenerator(seed=...)` ist lediglich ein steuerbares `random_color()`), daher liefert ein separater Clip keine neuen Informationen.

---

Siehe auch: [Farben](01-Farben-1-das-ManimColor-Objekt-und-Farbtransformationen.md) | [Rate Functions](02-Rate-Funktionen.md)
