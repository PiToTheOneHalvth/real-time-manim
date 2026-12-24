# Zahlen und Variablen

Numerische Anzeigen, Zähler und „Variable = Wert“-Formelsatz befinden sich alle in `mobject/text/numbers.py`. Sie werden oft von einem `ValueTracker` (einer animierbaren Zahl, die im Handbuch in einem eigenen Abschnitt behandelt wird) zusammen mit `set_value()`-Aktualisierungen gesteuert.

Vier Klassen, je ein Beispiel; jedes Beispiel ändert jeden der **einstellbaren Parameter** dieser Klasse einmal.

> **`Integer` und `DecimalNumber` sind dieselben Parameter mit zwei unterschiedlichen Standardwerten**: `Integer` ist nur die Kurzversion mit `num_decimal_places=0`, und alle anderen Parameter werden geteilt.
> `show_ellipsis=True` hängt ein `...` an, wenn „die Zahl durch Rundung abgeschnitten wird“ (z. B. `3.14159` mit 2 Nachkommastellen → `3.14...`).
>
> **RTM-spezifisch: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — eine äquivalente Anzeigeklasse, die mit `Text` gerendert wird und **kein LaTeX benötigt**, für Szenen, die nicht von TeX abhängen.
> Sie ist **kein** Ersatz für `DecimalNumber`: Sie hat keine `unit`/`edge_to_fix` und andere Parameter, und ihre Konstruktorparameter sind nur `number`/`font_size`/`font`/`num_decimal_places`.
> ManimCE 0.21 **hat diese Klasse nicht**; nur RTM stellt sie bereit.

## Parameter

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | Anfangswert (das Beispiel verwendet `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | Nachkommastellen; das Beispiel probiert 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | die Klasse, die die Zahl rendert; das Beispiel wechselt sie zu `Text` (kein LaTeX nötig) |
| `include_sign` | `bool` | `False` | ob positive Zahlen auch ein `+`-Zeichen anzeigen |
| `group_with_commas` | `bool` | `True` | Tausendertrennzeichen (`1,234,567.89`); das Beispiel vergleicht `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | Faktor für den Ziffernabstand (skaliert mit der Schriftgröße); der Wert `0.02` im Beispiel zieht sie deutlich auseinander |
| `show_ellipsis` | `bool` | `False` | `...` anhängen, wenn die Zahl durch Rundung abgeschnitten wird |
| `unit` | `str \| None` | `None` | Einheitensuffix (die Zeichenkette durchläuft LaTeX, das Beispiel verwendet `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | Abstand zwischen Einheit und Zahl; das Beispiel verwendet `0.02` |
| `include_background_rectangle` | `bool` | `False` | ein eigenes Hintergrundrechteck (verbessert die Lesbarkeit in belebten Szenen) |
| `edge_to_fix` | `array-like` | `LEFT` | welche Kante stehen bleibt, wenn sich der Wert ändert (links/rechts ausgerichtet, damit die Zahl nicht „zittert“) |
| `font_size` | `float` | `48` | Schriftgröße |
| `stroke_width` | `float` | `0` | Konturbreite |
| `fill_opacity` | `float` | `1.0` | Deckkraft |

Methoden: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` ist ein lesbares und schreibbares Attribut. `digit_to_depth` und `show_tractable_zeros`, die in einigen Referenzen auftauchen, **existieren im aktuellen Quellcode nicht**.

#### Beispiel: Durchlaufen der 13 Konstruktorparameter + drei Methoden

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben
        def row(items, run_time=0.55):
            """Fade in one (number, caption) pair at a time, hold, then fade the row out together so nothing overlaps."""
            grp = VGroup(*[
                VGroup(mob, Text(text, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3))
                for mob, text in items

        # —— Standard 2 Nachkommastellen / eine längere num_decimal_places / show_ellipsis als Hinweis auf Kürzung ——
            ])
            grp.arrange(RIGHT, buff=1.2).move_to(UP * 0.35)
            for pair in grp:
                win.play(FadeIn(pair), run_time=run_time)
            win.play(Wait(0.75))
            win.play(FadeOut(grp), run_time=0.5)

        # —— include_sign / group_with_commas: Vorzeichen und Tausendertrennzeichen ——
        d1 = DecimalNumber(3.14159)
        d2 = DecimalNumber(3.14159, num_decimal_places=5)
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True)
        row([(d1, "default 2 places"), (d2, "num_decimal_places=5"), (d3, "show_ellipsis=True")])
        d4 = DecimalNumber(3.14, include_sign=True)
        d5 = DecimalNumber(1234567.89, group_with_commas=True)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d6 = DecimalNumber(1234567.89, group_with_commas=False)
        row([(d4, "include_sign=True"), (d5, "commas=True"), (d6, "commas=False")])
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.02, font_size=60)
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02)
        row([(d7, "digit_buff=0.02"), (d8, "unit=pi")])

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text)
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6, color=ORANGE)
        row([(d9, "mob_class=Text"), (d10, "bg rect + stroke + fill")])
        head_edge = Text("edge_to_fix: which edge stays fixed", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-2.9, 0.9, 0])
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([2.9, 0.9, 0])
        cap_l = VGroup(
            Text("edge_to_fix=LEFT", font_size=22, color=GREY_B),
            Text("left edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(left, DOWN, buff=0.35)
        cap_r = VGroup(
            Text("edge_to_fix=RIGHT", font_size=22, color=GREY_B),
            Text("right edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(right, DOWN, buff=0.35)
        win.play(FadeIn(head_edge), FadeIn(left), FadeIn(right), FadeIn(cap_l), FadeIn(cap_r), run_time=0.9)
        win.play(Wait(0.8))

        # —— edge_to_fix: welche Kante stehen bleibt, wenn sich der Wert ändert (die Zahl „zittert“ nicht) ——
        left.set_value(100.0)   # die Methode "set_value(number)"
        right.set_value(100.0)
        win.play(Wait(1.2))   # see which edge did not move
        win.play(FadeOut(VGroup(head_edge, left, right, cap_l, cap_r)), run_time=0.6)
        head_inc = Text("get_value / increment_value", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        n = DecimalNumber(5, num_decimal_places=0, font_size=72).move_to(UP * 0.4)
        cap_n = Text("get_value() = 5", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeIn(head_inc), FadeIn(n), FadeIn(cap_n), run_time=0.8)
        win.play(Wait(0.8))

        # —— get_value / increment_value ——
        n.increment_value(3)   # die Methode "increment_value(delta_t)"
        cap_n2 = Text("increment_value(3) = 8", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n), FadeIn(cap_n2), run_time=0.6)
        win.play(Wait(0.9))
        n.increment_value(-1)
        cap_n3 = Text("increment_value(-1) = 7", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n2), FadeIn(cap_n3), run_time=0.6)
        win.play(Wait(1.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: Integer —— ein Ganzzahlzähler =============================
```

Was dieser Code tut: Er geht die Parameter und Methoden von `DecimalNumber` Abschnitt für Abschnitt durch.

- Die obere Hälfte legt zuerst vier Zahlen an: die Standard-2 Nachkommastellen, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- Die nächste Zeile schaltet das Tausendertrennzeichen ein und aus, dazu `digit_buff_per_font_unit` und `unit`+`unit_buff_per_font_unit`.
- Dann wird eine Zahl mit `mob_class=Text` gerendert und eine andere erhält ein Hintergrundrechteck sowie Kontur und Füllung.
- Dann vergleicht ein separater Block `edge_to_fix=LEFT` mit `RIGHT`: beide wechseln von `9.99` zu `100.0`, und man sieht, dass die links ausgerichtete ihre linke Kante behält und die rechts ausgerichtete ihre rechte Kante.
- Schließlich gibt `get_value()` den Wert aus, und `increment_value(3)` / `increment_value(-1)` lassen die Zahl zweimal hintereinander springen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Hinweis:
>
> - `edge_to_fix` zeigt nur dann einen Effekt, wenn der **Wert länger oder kürzer wird** (`9.99 → 100.0`); wenn sich die Länge nicht ändert, bewegt sich keine der beiden Kanten.
> - `set_value`/`increment_value` **ändern das Objekt sofort**; um die Änderung zu animieren, verwendet man einen `ValueTracker` mit einem Updater (siehe das nächste Beispiel).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `number` | `int` | `0` | Anfangswert als Ganzzahl |
| `num_decimal_places` | `int` | `0` | Nachkommastellen (die Integer-Version legt diese auf 0 fest; das Beispiel stellt sie `DecimalNumber(5, num_decimal_places=2)` gegenüber) |
| Sonstige | — | — | alle Parameter von `DecimalNumber` (das Beispiel verwendet `font_size`, `color`, `include_sign`) |

Methoden: `get_value()` (von `DecimalNumber` geerbt).

#### Beispiel: Standard / negativ / `include_sign` / Vergleich mit der Dezimalversion / Zählen mit `ValueTracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard num_decimal_places=0: kein Dezimalpunkt ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # der Parameter "number"
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # die anderen Parameter werden mit DecimalNumber geteilt
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=1.0)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=1.0)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=1.0)

        # —— num_decimal_places muss bei der Integer-Version 0 sein (eine 2 bringt Nachkommastellen hervor) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # der Parameter "num_decimal_places"
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=1.2)

        # —— mit einem ValueTracker kombinieren, um „hochzuzählen“: set_value im Updater ——
        t = ValueTracker(0)   # die animierbare Zahl
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # die Methode "set_value"
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=1.2)
        win.play(t.animate.set_value(100), run_time=3.2)   # die Zahl bewegt sich und die Anzeige folgt
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.9)   # die Methode "get_value()"
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: Variable —— „Variable = Wert“ ============================
```

Was dieser Code tut: drei Blöcke, die nacheinander gezeigt werden.

- Zuerst drei statische Werte: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Dann `Integer(5)` und `DecimalNumber(5, num_decimal_places=2)` nebeneinander, was zeigt, dass die „Integer-Version“ einfach 0 Nachkommastellen hat.
- Schließlich wird ein `ValueTracker(0)` mit `counter.add_updater(lambda m: m.set_value(int(t.get_value())))` verbunden, sodass `t.animate.set_value(100)` den Zähler von 0 auf 100 hochzählt und am Ende `get_value()` als Wert ausgegeben wird.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Hinweis: `set_value` erwartet eine Zahl, daher sollte man im Updater am besten entsprechend dem runden, was angezeigt werden soll (`int(...)`). Der Updater läuft in jedem Frame, also keine neuen Objekte darin erzeugen, sonst sammelt sich Müll an.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `var` | `int \| float` | erforderlich | Anfangswert der Variablen |
| `label` | `str \| Tex \| Text \| MathTex` | erforderlich | Variablenname; eine Zeichenkette wird automatisch in `MathTex` umgewandelt (das Beispiel übergibt `"v"` und `r"{a}_{i}"`), und ein `Text` kann auch direkt übergeben werden |
| `var_type` | `class` | `DecimalNumber` | die Klasse, die den Wert rendert; das Beispiel wechselt sie zu `Integer` |
| `num_decimal_places` | `int` | `2` | Nachkommastellen; das Beispiel verwendet `4` |

Gibt eine `Variable` (eine `VGroup`) zurück; die Attribute `variable.label` (die Beschriftung), `variable.value` (das Wertobjekt) und `variable.tracker` (ein `ValueTracker`), und `tracker.animate.set_value(x)` aktualisiert den angezeigten Wert.

#### Beispiel: Standard / Formelbeschriftung + Nachkommastellen / `var_type=Integer` / `tracker`-Aktualisierung / die drei Attribute

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben
        v1 = Variable(2.5, "v").move_to([-4.4, 1.7, 0])   # the "var / label" parameters
        c1 = cap('Variable(2.5, "v")', v1, buff=0.35)
        win.play(FadeIn(v1), FadeIn(c1), run_time=0.9)
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.7, 0])   # the "label (LaTeX) / num_decimal_places" parameters
        c2 = cap("num_decimal_places=4", v2, buff=0.35)
        win.play(FadeIn(v2), FadeIn(c2), run_time=0.9)
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.7, 0])   # the "var_type" parameter
        c3 = cap("var_type=Integer", v3, buff=0.35)
        win.play(FadeIn(v3), FadeIn(c3), run_time=0.9)

        # —— Standard: var_type=DecimalNumber, num_decimal_places=2 ——

        # —— num_decimal_places + eine Formelbeschriftung ——

        # —— var_type: den Wert mit Integer rendern; die Beschriftung kann auch direkt als Text angegeben werden ——

        # —— tracker: den angezeigten Wert animieren ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=2.0)   # das Attribut "tracker": ein ValueTracker
        c4 = VGroup(
            Text("v1.tracker.animate", font_size=18, color=GREY_B),
            Text("set_value(8.75)", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.08).next_to(v1, DOWN, buff=0.35)
        win.play(FadeOut(c1), FadeIn(c4), run_time=0.7)
        info = VGroup(
            Text("label = %s" % type(v1.label).__name__, font_size=24, color=GREY_B),
            Text("value = %s" % type(v1.value).__name__, font_size=24, color=GREY_B),
            Text("tracker = %s" % type(v1.tracker).__name__, font_size=24, color=GREY_B),
            Text("value.get_value() = %s" % v1.value.get_value(), font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.2).move_to([0, -1.45, 0])
        win.play(FadeIn(info), run_time=1.0)
        win.play(Wait(1.5))   # hold to see the result

        # —— die drei Attribute: label / value / tracker ——
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: TextDecimalNumber —— Zahlen ohne LaTeX (RTM-spezifisch) ==
```

Was dieser Code tut: zuerst drei „Variable = Wert“-Stücke nebeneinander.

- `Variable(2.5, "v")`: die Standard-2 Nachkommastellen, mit einer `MathTex`-Beschriftung.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: eine LaTeX-Beschriftung + 4 Nachkommastellen.
- `Variable(2024, Text("count"), var_type=Integer)`: die Beschriftung wird direkt als `Text` angegeben, und der Wert wird als Ganzzahl gerendert.

Dann animiert `v1.tracker.animate.set_value(8.75)` den Wert innerhalb der Gleichung, und am Ende werden die Typen der drei Attribute `v1.label` / `v1.value` / `v1.tracker` und `value.get_value()` als Werte ausgegeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Hinweis: Animiert werden muss der **`tracker`** (`v.tracker.animate.set_value(...)`), nicht `value` — ein direkter Aufruf von `v.value.set_value(...)` ändert ihn sofort ohne Übergang. Außerdem durchläuft die Beschriftungszeichenkette von `Variable` LaTeX, sodass etwas wie `"{a}_{i}"` direkt geschrieben werden kann.

### `TextDecimalNumber` RTM-spezifisch

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `number` | `float` | `0` | Anfangswert (mit `f"{number:.Nf}"` formatiert und an `Text` übergeben) |
| `font_size` | `float` | `48` | Schriftgröße (Teil des Cache-Schlüssels) |
| `font` | `str` | `"Times New Roman"` | Schriftname (läuft über Pango, das Beispiel wechselt ihn zu `"Arial"`) |
| `num_decimal_places` | `int` | `2` | Nachkommastellen; das Beispiel macht 2 / 4 / 0 je einmal |
| `**kwargs` | — | — | der Rest wird an `Text` übergeben (etwa `color`) |

**ManimCE 0.21 hat diese Klasse nicht** (sie lebt nur in `real_time_manim.animations.text`; dieser Clip hat daher kein byte-vergleichbares offizielles ManimCE-Pendant, und Kompatibilitäts-Shims in anderen Versionen können sich bei Schriftart oder Elternklasse unterscheiden — verlassen Sie sich hier auf die RTM-Ausgabe). Sie ist eine Unterklasse von `Text`, und ihre Methode `set_value(number)` verwendet die Glyphen im internen `_value_cache` wieder, sodass eine Wertänderung kein Neusetzen erfordert.

Da sie eine Zeichenkette benötigt, **akzeptiert sie nur Zahlen**; sie hat keine der Parameter `unit`/`edge_to_fix`/`include_sign` von `DecimalNumber`.

#### Beispiel: `number` / `num_decimal_places` / `font_size`+`font` / von einem `tracker` gesteuert

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.animations.text import TextDecimalNumber
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— number / num_decimal_places: Anfangswert und Nachkommastellen ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # der Parameter "number" (Standard 2 Nachkommastellen)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # der Parameter "num_decimal_places"
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=1.0)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=1.0)

        # —— font_size / font: Schriftgröße und Schrift (beides mit Text gerendert, kein LaTeX nötig) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # die Parameter "font_size / font"
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=1.0)

        # —— den Wert ändern: set_value ändert ihn sofort, nur ein ValueTracker mit einem Updater animiert ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # die Methode "set_value"
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=1.2)
        win.play(tracker.animate.set_value(9.5), run_time=2.5)   # die Zahl ändert sich kontinuierlich
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([3.6, 1.6, 0])
        c5a = Text("RTM-only: Text subclass, no LaTeX", font_size=18, color=GREY_B).next_to(t5, DOWN, buff=0.3)
        c5b = VGroup(
            Text("args: number / font_size", font_size=15, color=GREY_B),
            Text("font / num_decimal_places", font_size=15, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(c5a, DOWN, buff=0.15)
        win.play(FadeIn(t5), FadeIn(c5a), FadeIn(c5b), run_time=1.2)

        # —— es ist wirklich ein Text: jedes Text-Attribut funktioniert ——
        win.play(Wait(1.6))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: vier Abschnitte (dies ist eine RTM-eigene Klasse — ManimCE hat kein `TextDecimalNumber`, dieser Abschnitt ist daher ein einseitiges Beispiel).

- Zuerst `TextDecimalNumber(3.14159)` (die Standard-2 Nachkommastellen) und `num_decimal_places=4` (zwei Stellen mehr).
- Dann werden `font_size=72` und `font="Arial"` gemeinsam angegeben, was zeigt, dass sowohl Schriftgröße als auch Schriftart geändert werden können und dass **kein LaTeX nötig ist**.
- Dann wird ein `ValueTracker(0)` mit seinem `set_value` verbunden, wodurch die Zahl kontinuierlich von 0 bis 9.5 läuft (intern tauscht er zwischengespeicherte Glyphen aus, statt LaTeX neu zu kompilieren, daher ist der Lauf sehr leicht).
- Schließlich wird `12.5` mit dem Hinweis gezeigt, dass es eine `Text`-Unterklasse ist, die kein LaTeX benötigt, und dass ihre Parameter nur `number/font_size/font/num_decimal_places` sind.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Hinweis: Sie ist **kein** Ersatz für `DecimalNumber` — die Ziffern von `DecimalNumber` durchlaufen LaTeX (Mathe-Schrift, kann `unit` schreiben, kann `edge_to_fix`), während dies gewöhnlicher Textsatz ist. Um Zahlen in einer Umgebung ohne TeX anzuzeigen, ist sie gut geeignet; für einen „mathematischen Geschmack“ von Zahlen verwendet man `DecimalNumber`.

---

Siehe auch: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Matrizen](13-Matrizen.md)
