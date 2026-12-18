# Methoden für MathTex-Teile, Listen und Titel

Aufbauend auf [LaTeX](09-LaTeX.md): die Methoden zum Einfärben / Abrufen / zur Deckkraft für Formelteile, plus die LaTeX-Aufzählungsliste und der Seitentitel. Ein Beispiel pro Methode, wobei jedes Mal jeder **befüllbare Parameter** dieser Methode einmal geändert wird.

> **Wie Teile aufgeteilt werden**: Die `{{ }}`-Markierung wirkt nur **innerhalb eines einzelnen String-Arguments**; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` wird tatsächlich nur in zwei Teile aufgeteilt, `x` und `^2+{{y}}^2={{z}}^2` (in Tests mit beiden Engines konsistent). Um nach Teil einzufärben oder abzurufen, schreiben Sie jeden Teil als **separates Argument**: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. Jedes der folgenden Beispiele verwendet die letztgenannte Form.

## Parameter

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `tex` | `str` | erforderlich | der Teiltext (muss **exakt gleich** dem `tex_string` dieses Teils sein, z. B. `"x"`); das Beispiel färbt `x`/`y`/`z` nacheinander ein |
| `color` | `ManimColor` | erforderlich | die Zielfarbe; derselbe Teil kann in verschiedenen Formeln unterschiedlich eingefärbt werden (die letzte Formel des Beispiels verkettet `x→ORANGE`, `z→PURPLE` zweimal) |

#### Beispiel: x / y / z nacheinander einfärben + zweimal verketten

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— dieselbe Formel, jeder der drei einmal eingefärbt (jeweils ein "tex / color"-Paar) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # die Parameter "tex / color"
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # die Parameter "tex = Teiltext / color = Zielfarbe"
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # x rot, y grün, z blau nacheinander einfärben

        # —— ein Teil kann in verschiedenen Formeln unterschiedlich eingefärbt werden ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # dasselbe "x", diesmal orange
        eq2.set_color_by_tex("z", PURPLE)   # noch einmal, violett
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # zweimal verkettet
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: set_color_by_tex_to_color_map —— viele Teile auf einmal einfärben
```

Was dieser Code tut: Dieselbe Menge von Formeln wird dreimal gezeichnet, wobei jeweils genau ein Teil eingefärbt wird (rotes `x`, grünes `y`, blaues `z`) und die Bildunterschrift den diesmal verwendeten `tex` nennt. Die letzte Formel ruft `set_color_by_tex` zweimal hintereinander auf **demselben Objekt** auf, wodurch `x` orange und `z` violett wird, während `y` weiß bleibt – sie färbt also an Ort und Stelle um und kann verkettet werden.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> Hinweis: `tex` muss **exakt gleich** dem `tex_string` des Teils sein (kein Teilstring-Abgleich und keine Toleranz bei Leerzeichenunterschieden); das Einfärben ändert nur die Farbe, nicht die Geometrie, und beeinflusst daher `get_part_by_tex`-Abfragen nicht.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | erforderlich | ein Wörterbuch Teil → Farbe, das viele Teile auf einmal einfärbt; entspricht dem wiederholten Aufruf von `set_color_by_tex`. Es kann auch als Konstruktorargument `MathTex(..., tex_to_color_map={...})` angegeben werden (das Beispiel zeigt beides) |

#### Beispiel: die Methodenform + die Konstruktorargument-Form

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Methodenform: ein Wörterbuch auf einmal übergeben ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # der Parameter "texs_to_color_map"
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # drei Teile auf einmal einfärben

        # —— Konstruktorargument-Form: vollständig gleichwertig, einfach in MathTex(...) schreiben ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # der Parameter "tex_to_color_map"
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # bereits beim Erstellen eingefärbt
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: get_part_by_tex —— einen Teil abrufen =====================
```

Was dieser Code tut: Die obere Formel übergibt `{"x": RED, "y": GREEN, "z": BLUE}` in der Methodenform und färbt drei Teile auf einmal ein; die untere schreibt dasselbe Wörterbuch in das Konstruktorargument `tex_to_color_map=` und hat exakt dieselbe Wirkung – der einzige Unterschied besteht darin, ob es beim Erstellen des Objekts oder danach angegeben wird.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> Hinweis: Teile, die im Wörterbuch genannt werden, aber in der Formel nicht existieren, werden **stillschweigend ignoriert** (kein Fehler); ein Tippfehler im Schlüssel stürzt also nicht ab, färbt aber auch nichts ein – ein Blick auf den Frame danach ist die sicherste Prüfung.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `tex` | `str` | erforderlich | der Teiltext; **gibt `None` zurück, wenn nichts übereinstimmt** (es tritt kein Fehler auf – ein `AttributeError` kommt erst, wenn anschließend `part.width` verwendet wird, in Tests mit beiden Engines konsistent) |

Gibt das Unterobjekt des übereinstimmenden Teils zurück.

#### Beispiel: einen Teil abrufen, um ihn einzurahmen / eigenständig zu bewegen

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— das abgerufene Unterobjekt kann eigenständig animiert werden (hier eingerahmt) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # der Parameter "tex = Teiltext"
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # nur das "y" einrahmen
        win.play(Write(eq), run_time=1.2)   # zuerst die Formel schreiben
        win.play(Create(box), run_time=1.0)   # den abgerufenen Teil einrahmen

        # —— der abgerufene Teil kann auch eigenständig bewegt werden ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # das "b" eigenständig anheben
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: set_opacity_by_tex —— eines hervorheben, den Rest abdunkeln =========
```

Was dieser Code tut: Die erste Formel ruft den Teil `y` ab und baut aus seiner Breite und Höhe eine gelbe Box, die genau passt; die zweite ruft den Teil `b` ab und verwendet `.animate.shift(UP * 1.2)`, um ihn **eigenständig** anzuheben – beide zeigen, dass man ein echtes Unterobjekt erhält, das separat gemessen und animiert werden kann.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> Hinweis: Zurückgegeben wird **das Unterobjekt selbst in der Szene** (keine Kopie); eine Transformation ändert also direkt die Formel auf dem Bildschirm. Wenn nichts übereinstimmt, erhält man `None`; prüfen Sie daher vor der Verwendung auf null.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `tex` | `str` | erforderlich | der Teil, dessen Deckkraft gesetzt werden soll |
| `opacity` | `float` | `0.5` | die Deckkraft dieses Teils; das Beispiel verwendet zuerst den Standardwert 0.5 und gibt dann explizit `1.0` an |
| `remaining_opacity` | `float \| None` | `None` | die Deckkraft der übrigen Teile; weglassen für „nur diesen ändern“, angeben für „eines hervorheben und den Rest abdunkeln“ (das Beispiel verwendet `0.25` / `0.3`) |

#### Beispiel: Standard / explizites Hervorheben / Wechsel des Fokus

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Deckkraft ist standardmäßig 0.5; ohne remaining_opacity ändert sich nichts weiter ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # nur der Parameter "tex": opacity=0.5 standardmäßig
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity explizit + remaining_opacity: der Fokus hell, der Rest dunkler ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # die Parameter "opacity / remaining_opacity"
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— zwei Aufrufe auf derselben Formel: verschiedene Teile nacheinander hervorheben ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: MathTexPart —— Teile durchlaufen und tex_string lesen =====
```

Was dieser Code tut:

- Die linke Formel gibt nur `tex="y"` an, daher wird `y` auf den Standardwert 0.5 abgeblendet und der Rest bleibt unverändert.
- Die rechte Formel gibt sowohl `opacity=1.0` als auch `remaining_opacity=0.25` an, daher ist `y` am hellsten und alles andere wird abgedunkelt („Hervorheben des Fokus“).
- Die untere wiederholt dieselbe Verwendung an einer anderen Formel.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> Hinweis: `remaining_opacity` und `opacity` sind **zwei unabhängige** Werte – lässt man ersteren weg, bleiben die anderen Teile, wie sie sind; gibt man ihn an, ändern sie sich; aufeinanderfolgende Aufrufe überschreiben die zuletzt auf diesen Teilen gesetzten Werte.

### `MathTexPart`

```python
# nicht direkt konstruiert: eine interne Klasse, die einen einzelnen Teil nach der Aufteilung durch MathTex repräsentiert
```

| Element | Typ | Beschreibung |
| --- | --- | --- |
| `.tex_string` | `str` | der LaTeX-Text dieses Teils, verwendbar zum Abgleichen / Anzeigen |
| (nicht direkt konstruiert) | — | Instanzen werden innerhalb von `MathTex` erzeugt; man begegnet ihnen beim Durchlaufen von `MathTex.submobjects` oder `.family_members_with_points()` |

#### Beispiel: die Teile durchlaufen und den `tex_string` jedes einzelnen auflisten

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Unterobjekte durchlaufen: jedes MathTexPart trägt seinen eigenen .tex_string ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # zuerst die Formel schreiben

        labels = VGroup()   # den tex_string jedes Teils nacheinander darunter ausgeben
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # das Attribut "tex_string"
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # die Teilttexte einzeln auflisten
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 6: BulletedList —— eine Aufzählungsliste =========================
```

Was dieser Code tut: Er durchläuft die `submobjects` der Formel eines nach dem anderen, liest den `tex_string` jedes `MathTexPart` und ordnet sie als Beschriftungsliste darunter an – auf dem Bildschirm sieht man Paare wie `0: x`, `1: ^2`, `2: +`… und genau dieser Text wird von den obigen Methoden zum Abgleichen von Teilen verwendet.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> Hinweis: Die **Reihenfolge der `submobjects` ist die Schreibreihenfolge von LaTeX** (einschließlich Nicht-Buchstaben-Teilen wie `^2` und `+`); zählen Sie in dieser Reihenfolge, wenn Sie indexbasierte Abfragen durchführen.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*items` | `str...` | erforderlich | ein String pro Element; das Beispiel verwendet drei / drei Elemente |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | Elementabstand; das Beispiel verringert ihn zum Vergleich auf `0.6 ×` |
| `dot_scale_factor` | `float` | `2` | Skalierung des Aufzählungspunkts; das Beispiel vergrößert ihn auf 4 |
| `tex_environment` | `str \| None` | `None` | **nicht ändern**: die äußere LaTeX-Umgebung; normalerweise einfach beim Standardwert belassen (eine Änderung tauscht die Satzumgebung der gesamten Liste aus) |
| `fade_all_but(index_or_string, opacity=0.5)` | Methode | — | nur **Indizes** werden unterstützt: Übergibt man einen String, wird `Exception: Could not locate part by provided tex string '…'` ausgelöst (der `tex_string` eines `BulletedList`-Elements enthält einen abschließenden `\\`-Zeilenumbruch, daher passt weder reiner Text noch `\item x`; **konsistent in beiden Engines**). Das Beispiel verwendet nur Indizes |

#### Beispiel: Standardabstand / verringerter Abstand + vergrößerter Punkt / `fade_all_but` wechselt den Fokus

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— buff auf Standardwert, dot_scale_factor auf Standardwert 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # der Parameter "*items"
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # Standardabstand und Punktgröße

        # —— buff verkleinert + dot_scale_factor vergrößert ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # der Parameter "buff": Elementabstand
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # der Parameter "dot_scale_factor": Punktvergrößerung
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: jedes Element außer einem abdunkeln, per "index" ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # der Parameter "index_or_string=1": nur Element 1 bleibt unverändert
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # Parameter auf 2 wechseln: jetzt Elemente 0 und 1 abdunkeln
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 7: Title —— der Seitentitel und seine Unterstreichung ==========
```

Was dieser Code tut:

- Links steht eine Liste mit Standardparametern.
- Rechts wird `buff` auf 0.6× verringert und `dot_scale_factor` auf 4 vergrößert, sodass die Elemente enger beieinanderstehen und die Punkte größer sind.
- Die untere Liste demonstriert die beiden Indizes von `fade_all_but` – zuerst `1` (nur `beta` hell), dann `2` (sowohl `alpha` als auch `beta` abgedunkelt, sodass nur `gamma` übrig bleibt).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> Hinweis: `fade_all_but` ändert nur die **abgedunkelten** Elemente auf die angegebene `opacity`; Elemente, die zuvor abgedunkelt wurden und nicht zum „Rest“ dieses Aufrufs gehören, **werden nicht automatisch wiederhergestellt** (nach dem zweiten Aufruf des Beispiels ist `beta` noch immer abgedunkelt); um sie einzeln wiederherzustellen, rufen Sie `set_opacity` für jedes Element selbst auf.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | erforderlich | der Titeltext; er kann in mehrere Teile aufgeteilt werden (damit sie separat eingefärbt werden können); das Beispiel gibt vier Varianten mit einem einzelnen Teil an |
| `include_underline` | `bool` | `True` | ob die Unterstreichung gezeichnet wird; `False` bedeutet, dass die Linie überhaupt nicht vorhanden ist |
| `match_underline_width_to_text` | `bool` | `False` | Breite der Unterstreichung: `False` erstreckt sich über die Bildschirmbreite, `True` entspricht der Textbreite |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | der Abstand zwischen Unterstreichung und Text; das Beispiel verwendet `0.55` für einen sichtbar größeren Abstand |

#### Beispiel: vier Kombinationen (Standard / textbreites Band / keine Unterstreichung / weiter Abstand)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden

        # —— Standard: kommt mit einer Unterstreichung über die Bildschirmbreite ——
        t1 = Title("Chapter 1")   # der Parameter "*text_parts"
        win.play(Write(t1), run_time=1.2)   # die Standardunterstreichung erstreckt sich über die Bildschirmbreite
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: die Unterstreichung ist nur so breit wie der Text ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # der Parameter "match_underline_width_to_text=True"
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: überhaupt keine Unterstreichung ——
        t3 = Title("Chapter 3", include_underline=False)   # der Parameter "include_underline=False"
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: der Abstand zwischen Unterstreichung und Text ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # der Parameter "underline_buff=0.55" (standardmäßig MED_SMALL_BUFF)
        win.play(Write(t4), run_time=1.5)   # die Unterstreichung sitzt sichtbar weiter vom Text entfernt
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Vier Titel erscheinen nacheinander und blenden aus.

- Der erste übergibt nichts, daher erstreckt sich die Unterstreichung über die Bildschirmbreite.
- Der zweite verwendet `match_underline_width_to_text=True`, daher entspricht die Unterstreichung der Textbreite.
- Der dritte verwendet `include_underline=False`, daher gibt es keine Unterstreichung.
- Der vierte erhöht `underline_buff` auf 0.55 und vergrößert so sichtbar den Abstand zum Text.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> Hinweis: Standardmäßig sitzt `Title` an der **Oberkante** des Bildschirms und erstreckt sich über die volle Breite, sodass er als Seitenkopf dient; mehrere Textteile (`Title("A", "B")`) werden zu einer Zeile zusammengefügt und können separat eingefärbt werden.

---

Siehe auch: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Klammern](16-Klammer-Annotationen.md)
