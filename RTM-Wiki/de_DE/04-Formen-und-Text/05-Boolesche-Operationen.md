# Boolesche Operationen

Diese Klassen sind in `mobject/geometry/boolean_ops.py` definiert; Ein- und Ausgabe sind jeweils `VMobject` — die Pfade der Formen müssen geschlossen und füllbar sein.

Jede der vier Funktionen erhält ein Beispiel; jedes zeichnet „Eingabeformen → Ergebnis“ nebeneinander und ändert dabei einmal den Stil über `**kwargs`.

> **Das Ergebnis ist ein neues Objekt**: Alle vier Funktionen geben ein **brandneues** `VMobject` zurück, d. h. die Kontur der Vereinigung / Differenz / Schnittmenge / symmetrischen Differenz. Die übergebenen Originalobjekte werden nicht verändert — jedes Beispiel legt die Originale `a`/`b` unverändert zum Vergleich wieder auf den Bildschirm.
>
> Die Stil-`**kwargs` (`color`, `stroke_width`, `.set_fill(...)` usw.) wirken direkt auf den Rückgabewert.

## Parameter

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | erforderlich | die am Zusammenführen beteiligten Formen (mindestens 2); das Beispiel zeigt sowohl den Fall mit 2 als auch mit 3 Formen |
| `**kwargs` | — | — | Stil, der an das Ergebnis-`VMobject` übergeben wird; das Beispiel verwendet `color=GOLD, stroke_width=6` sowie `.set_fill(GOLD, 0.85)` |

Union: Mehrere Formen zu einer Kontur zusammenführen, wobei im Überlappungsbereich nur eine Ebene erhalten bleibt.

#### Beispiel: 2 Formen / 3 Formen / Stil-kwargs / die Originale bleiben unverändert

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— die Vereinigung zweier Formen: Die Überlappung behält nur eine Konturebene ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # der Parameter "*vmobjects"
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=1.2)

        # —— die Vereinigung dreier Formen: weiterhin nur eine Kontur ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=1.2)

        # —— Stil-kwargs: Die Vereinigung ist ebenfalls ein gewöhnliches VMobject ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # der Parameter "**kwargs"
        win.play(FadeIn(src2), run_time=0.9)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.2)

        # —— die Originale bleiben unberührt: a / b wie zuvor zum Vergleich wieder auslegen ——
        originals = VGroup(a.copy(), b.copy()).move_to([3.35, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=1.2)
        win.play(Wait(1.6))   # warten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: Difference —— die Differenz ===============================
```

Was dieser Code tut: Auf dem Bildschirm werden vier Vergleichsblöcke angeordnet.

- Oben links werden zunächst der beteiligte Kreis und das Quadrat angeordnet (mit schwacher Füllung zum Vergleich), rechts daneben steht das Ergebnis von `Union(a, b, color=GREEN)`.
- Anschließend wird `Union(c, d, e)` auf drei Formen angewendet, und das Ergebnis besitzt weiterhin nur eine äußere Kontur.
- Unten links werden sowohl `color=GOLD, stroke_width=6` als auch `.set_fill(GOLD, 0.85)` angewendet, was belegt, dass der Rückgabewert ein gewöhnliches `VMobject` ist.
- Zum Schluss werden die Originale `a`/`b` wieder auf dem Bildschirm angezeigt; ihre Formen sind vollständig unverändert.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> Hinweis:
>
> - Die beteiligten Formen müssen **geschlossen** sein; `Circle`/`Square`/`Polygon` funktionieren alle; bei einem nicht geschlossenen Objekt wie `Line` ist das Ergebnis unzuverlässig.
> - Die Anzahl der Konturpfade in der Vereinigung entspricht der Anzahl der „sichtbaren Begrenzungen“; es handelt sich also nicht um ein einfaches „Übereinanderlegen“ von Formen.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `subject` | `VMobject` | erforderlich | die Hauptform, von der subtrahiert wird |
| `clip` | `VMobject` | erforderlich | die zum Subtrahieren verwendete Form (aus der Hauptform ausschneiden) |
| `**kwargs` | — | — | Ergebnisstil; das Beispiel verwendet `color=PURPLE, stroke_width=6` |

Differenz: Von `subject` wird der Teil abgezogen, der sich mit `clip` überschneidet. **Die Subtraktion ist gerichtet**, daher ergibt das Vertauschen der beiden Parameter ein anderes Ergebnis.

#### Beispiel: Kreis minus Quadrat / Quadrat minus Kreis / Stil-kwargs / ein Loch ausschneiden und einen Ring erzeugen

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— subject minus clip: Das Quadrat beißt ein Stück aus dem Kreis heraus ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # die Parameter "subject / clip"
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=1.3)

        # —— vertauscht: Quadrat minus Kreis (die Subtraktion ist gerichtet) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=1.3)

        # —— Stil-kwargs ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # der Parameter "**kwargs"
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=1.3)

        # —— Ausschnitt: Liegt clip vollständig innerhalb von subject, ist das Ergebnis ein "Loch" ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([3.45, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([3.45, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # der innere Kreis bleibt leer = ein Ring
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # warten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: Intersection —— die Schnittmenge ===========================
```

Was dieser Code tut: Die vier Beispiele greifen nacheinander die Kernpunkte der Differenz auf.

- Das erste ist „das Quadrat beißt ein Stück aus dem Kreis heraus“.
- Das zweite vertauscht die Parameter (Quadrat minus Kreis), und die resultierende Form ist deutlich anders; das zeigt, dass die Reihenfolge eine Rolle spielt.
- Das dritte wendet `color`/`stroke_width`/`.set_fill` an.
- Das vierte legt `clip` vollständig in `subject` und stanzt ein Loch in der Größe des inneren Kreises aus — was genau einen Ring zeichnet.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> Hinweis:
>
> - `Difference` führt eine einzelne boolesche Subtraktion aus und „stanzt“ nicht automatisch „ein Loch in einen Ring“; der Ring ist das natürliche Ergebnis davon, dass „der innere Kreis vollständig ausgeschnitten wird“.
> - Um mehrere Löcher zu stanzen, wiederholt subtrahieren oder für die symmetrische Differenz zu `Exclusion` wechseln.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | erforderlich | die an der Schnittmenge beteiligten Formen (mindestens 2); das Beispiel verwendet 2 und 3 |
| `**kwargs` | — | — | Ergebnisstil; das Beispiel verwendet `color=ORANGE, stroke_width=6` |

Schnittmenge: Nur der gemeinsame Bereich behalten, in dem sich alle Formen überschneiden.

#### Beispiel: zwei Kreise / drei Kreise / Stil-kwargs / ein vollständig getrenntes leeres Ergebnis

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— zwei Formen: nur den gemeinsamen Bereich behalten ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # der Parameter "*vmobjects"
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.95, color=TEAL).move_to([1.30, 1.45, 0])
        d = Circle(radius=0.95, color=GREEN).move_to([2.20, 1.45, 0])
        e = Circle(radius=0.95, color=PURPLE).move_to([1.75, 0.66, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8)
        three.scale(1.8).move_to([4.85, 1.25, 0])

        # —— drei Formen: der gemeinsame Bereich ist kleiner ——
        win.play(FadeIn(inputs(c, d, e)), FadeIn(three),   #draw the three input circles too, or only the intersection shows
                 FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.35)), run_time=1.3)

        # —— Stil-kwargs ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # der Parameter "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.3)

        # —— ohne Überlappung ist die Schnittmenge leer: einen kleinen Hinweis geben (ein leeres Ergebnis zeichnet nichts) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=1.0)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=1.0)
        win.play(Wait(1.6))   # warten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: Exclusion —— die symmetrische Differenz ======================
```

Was dieser Code tut: Die vier Beispiele zeichnen jeweils einen Fall.

- Die beiden Kreise links erzeugen den „linsenförmigen“ Bereich in der Mitte.
- Die drei Kreise oben rechts werden mit größerem Radius näher zusammengebracht, sodass die gemeinsame Schnittmenge größer wird; das Ergebnis wird vergrößert und separat rechts platziert, mit seiner Beschriftung darunter, sodass nichts verdeckt wird.
- Unten links wird zu einem Quadrat und einem Kreis gewechselt und ein Stil angewendet.
- Unten rechts werden zwei Kreise vollständig voneinander getrennt platziert; in der Schnittmenge ist nichts enthalten, daher bleibt nur eine Erklärungszeile auf dem Bildschirm — dass im Bild keine neue Form erscheint, ist also ein **normales Ergebnis** und kein Renderfehler.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> Hinweis:
>
> - Wenn sich die Formen überhaupt nicht schneiden, ist das Ergebnis ein leeres Objekt: Es wird weiterhin ein `VMobject` zurückgegeben, es besitzt nur keine sichtbaren Punkte.
> - Beim Schreiben einer Animation sollte nicht erst nach dem Ausführen von `Create`/`Write` auffallen, dass „nichts“ vorhanden ist — zuerst bestätigen, dass sich die beiden Figuren tatsächlich überlappen.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `subject` | `VMobject` | erforderlich | die Hauptform |
| `clip` | `VMobject` | erforderlich | die Form, mit der die symmetrische Differenz zur Hauptform gebildet wird |
| `**kwargs` | — | — | Ergebnisstil; das Beispiel verwendet `color=PURPLE, stroke_width=6` |

Symmetrische Differenz (XOR): Die Teile von `subject` und `clip`, die sich **nicht** überschneiden, behalten und die Überlappung ausschneiden.

#### Beispiel: Kreis und Quadrat / Kreis und Kreis (zwei Mondsicheln) / Stil-kwargs

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Kreis und Quadrat: nur die nicht überlappenden Teile behalten (die Überlappung ausschneiden) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # die Parameter "subject / clip"
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.85, color=ORANGE).move_to([1.20, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([1.80, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.9, 1.2, 0])
        cap2 = VGroup(
            Text("Exclusion(circle, circle)", font_size=18, color=GREY_B),
            Text("= two crescents", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(ex2, DOWN, buff=0.25)
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2), FadeIn(cap2), run_time=1.3)

        # —— zwei Kreise: Es entstehen zwei Mondsicheln (XOR) ——

        # —— Stil-kwargs ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # der Parameter "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # warten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: drei Beispiele.

- Das erste bildet die symmetrische Differenz aus einem Kreis und einem Quadrat; der Überlappungsbereich wird ausgeschnitten.
- Das zweite bildet die symmetrische Differenz zweier sich schneidender Kreise und ergibt zwei Mondsicheln links und rechts — die Eingaben liegen näher beieinander und das Ergebnis wird separat rechts mit etwas Luft platziert, sodass beide Mondsicheln gut zu sehen sind.
- Das dritte wendet `color`/`stroke_width`/`.set_fill` an und zeigt, dass der Rückgabewert wie bei den anderen drei Funktionen ein gewöhnliches `VMobject` ist.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> Hinweis: `Exclusion(a, b)` und `Union(a, b)` sind exakte Komplemente — das eine behält nur die nicht überlappenden Teile, das andere nur die Kontur der Vereinigung.
>
> Dieses Paar wird häufig zusammen für „Ausschnitt-Hervorhebung“ verwendet: zuerst `Union` zeichnen, dann `Exclusion` darüberlegen; visuell erhält man „Gesamtkontur + ausgeschnittene Schnittmenge“.

---

Siehe auch: [Polygone und Sterne](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [Rechtecke und spezielle Polygone](03b-Polygone-und-Sterne-2-Rechtecke-und-spezielle-Polygone.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
