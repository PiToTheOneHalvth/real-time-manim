# Text

Die drei Textklassen `Text` / `MarkupText` / `Paragraph` sowie `register_font` (registriert vorübergehend eine Schriftdatei). Für jede der vier gibt es ein Beispiel.

> **`remove_invisible_chars` ist nicht verfügbar**: Die aktuelle Version exportiert diese Funktion nicht aus `real_time_manim` (`from real_time_manim import remove_invisible_chars` löst direkt einen `ImportError` aus); wenn Sie unsichtbare Zeichen entfernen müssen, filtern Sie selbst nach Glyphen.

## Parameter

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `str` | erforderlich | der Textinhalt; `\n` für einen Zeilenumbruch |
| `font` | `str` | `""` (Standardschrift) | Name der Schriftfamilie; das Beispiel verwendet `"Arial"` |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 40 / 34 |
| `weight` | `str` | `"NORMAL"` | Schriftgewicht; das Beispiel verwendet `"BOLD"` |
| `slant` | `str` | `"NORMAL"` | Neigung (kursiv); das Beispiel verwendet `"ITALIC"` |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe; das Beispiel verwendet `TEAL` |
| `line_spacing` | `float` | `-1` (automatisch) | Zeilenabstand; das Beispiel verwendet `1.2` |
| `t2c` | `dict \| None` | `None` | Teilzeichenkette → Farbe (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | Teilzeichenkette → Schrift / Gewicht / Neigung |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | Füllung und Kontur |

#### Beispiel: Schrift / Schriftgröße / Gewicht / Neigung / Zeilenabstand / Farbe pro Teilzeichenkette

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— Standard: eine einzelne Textzeile ——

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing: Gesamtfarbe und Zeilenabstand zweier Zeilen ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c: eine bestimmte Teilzeichenkette eigens einfärben ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: MarkupText —— Pango-Markup-Text ==========================
```

Was dieser Code tut: Jede der vier Textzeilen zeigt eine Gruppe von Parametern.

- Die erste Zeile ist der Standardtext.
- Die zweite setzt `font="Arial"`, `font_size=40`, `weight="BOLD"` und `slant="ITALIC"` auf einmal.
- Die dritte besteht aus zwei Textzeilen und nutzt `color=TEAL` und `line_spacing=1.2`, um den Zeilenabstand zu zeigen.
- Die vierte färbt mit `t2c` die Wörter `red`/`green`/`blue` jeweils rot, grün und blau ein.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> Hinweis: Die Schlüssel von `t2c`/`t2f`/`t2w`/`t2s` sind **Teilzeichenketten** und werden in der Reihenfolge ihres Auftretens abgeglichen; `line_spacing=-1` bedeutet „automatisch“, sodass nur eine explizite positive Zahl als Multiplikator behandelt wird.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `text` | `str` | erforderlich | Pango-Markup-Text; das Beispiel verwendet nur `<b>` / `<i>` |
| `font_size` | `float` | `48` | Schriftgröße; das Beispiel verwendet 36 / 32 / 30 |
| `color` | `ManimColor \| None` | `None` | Gesamtfarbe; das Beispiel verwendet `TEAL` |
| `line_spacing` | `float` | `-1` | Zeilenabstand; das Beispiel verwendet `1.4` |
| `font` / `weight` / `slant` | `str` | Standard / `NORMAL` | wie bei `Text` |
| `justify` | `bool` | `False` | Pango-Blocksatz an beiden Rändern (mehrzeilig) |
| `gradient` | `Iterable[color] \| None` | `None` | Farbverlauf über die gesamte Zeichenkette |
| `height` / `width` | `int \| None` | `None` | den Text in die angegebene Größe einpassen (`should_center` steuert die Zentrierung) |
| `tab_width` | `int` | `4` | Leerzeichen pro `\t` |
| `warn_missing_font` | `bool` | `True` | warnen, wenn `font` nicht ladbar ist |

#### Beispiel: `<b>`/`<i>` / Gesamtfarbe / Zeilenabstand

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Markup-Syntax: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # der Parameter "text" (Pango-Markup)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size: die Gesamtfarbe und Schriftgröße (Farben im Markup haben Vorrang) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # die Parameter "color / font_size"
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify: mehrere Zeilen und Ausrichtung ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # der Parameter "line_spacing"
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: Paragraph —— mehrere Textblöcke, Zeile für Zeile ausgerichtet ===
```

Was dieser Code tut: Die erste Zeile verwendet die Tags `<b>` und `<i>` für Fett- und Kursivschrift; die zweite färbt die gesamte Zeichenkette `TEAL` ein; die dritte besteht aus zwei Textzeilen, die `line_spacing=1.4` auseinanderzieht.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> Hinweis: RTM parst Markup über den Pango→SVG-Pfad, und **Attribute wie `<span foreground=…>` lassen sich nicht parsen** (`ElementTree.ParseError: no element found`, weshalb das Beispiel nur `<b>`/`<i>` verwendet); um eine einzelne Stelle eigens einzufärben, geben Sie der gesamten Zeichenkette eine `color` oder verwenden Sie `t2c` bei `Text`.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*text` | `str...` | erforderlich | jedes Positionsargument ist ein Block; das Beispiel verwendet 3 Blöcke / 2 Blöcke |
| `line_spacing` | `float` | `-1` | Blockabstand; das Beispiel verwendet `0.6` |
| `alignment` | `str \| None` | `None` | Ausrichtung des gesamten Blocks (`left`/`center`/`right`); das Beispiel verwendet `"left"` / `"center"` |
| `**kwargs` | `Any` | — | an den Text durchgereicht (`font_size` / `color` / `font`); das Beispiel verwendet `color=ORANGE, font="Arial"` |

#### Beispiel: drei Blöcke linksbündig / Blockabstand 0.6 / Farbe und Schrift durchgereicht

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— jedes Positionsargument ist ein Block; alignment steuert den gesamten Block ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # die Parameter "*text / alignment"
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing: Abstand zwischen den Blöcken ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # der Parameter "line_spacing"
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— **kwargs durchgereicht: Farbe / Schrift ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # die Parameter "**kwargs (color / font)"
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: register_font —— eine Schriftdatei vorübergehend registrieren ========
```

Was dieser Code tut: Oben links stehen drei Textblöcke mit `alignment="left"`; die beiden darunter verringern `line_spacing` auf 0.6 und wechseln auf zentriert; der zweite Block rechts reicht `color=ORANGE` und `font="Arial"` mit `**kwargs` an den gesamten Block durch.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> Hinweis: `alignment` richtet den **gesamten Block** aus, nicht jeden Block einzeln; der Abstand zwischen den Blöcken wird mit `line_spacing` gesteuert, nicht mit `\n` (`\n` wird zu einem Zeilenumbruch innerhalb desselben Blocks).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | erforderlich | Pfad zur Schriftdatei; das Beispiel verwendet `C:\Windows\Fonts\arial.ttf` |

**Kontextmanager**: Wird innerhalb eines `with register_font(path):`-Blocks registriert, kann ein im Block erzeugtes `Text` die Schrift über ihren Familiennamen verwenden.

#### Beispiel: Registrieren in einem `with`-Block + Wiederverwendung außerhalb + Fallback ohne Registrierung

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Verwendung: eine Schriftdatei in einem with-Block registrieren; ein im Block erzeugtes Text kann diesen Familiennamen verwenden ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # der Parameter "font_file": Pfad zur Schriftdatei
        with register_font(font_file):   # der Parameter "font_file"
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— derselbe Familienname außerhalb des Blocks: bereits im Schrift-Cache, daher wird weiterhin gelayoutet ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— Kontrollfall ohne Registrierung: ein Familienname, den das System nicht kennt, warnt und fällt zurück ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Innerhalb von `with register_font(r"C:\Windows\Fonts\arial.ttf"):` wird eine Zeile mit `font="Arial"` gelayoutet; nach dem Verlassen des `with`-Blocks wird derselbe Familienname weiterhin gelayoutet (der Schrift-Cache kennt ihn bereits); die letzte Zeile lässt `font` weg und verwendet die Standardschrift als Kontrolle — was zeigt, dass registriert wird, welche Zuordnung vom Familiennamen zur Datei gilt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> Hinweis: Die Registrierung wirkt über den **Familiennamen innerhalb der Schriftdatei** (nicht über den Dateinamen); der `with`-Block beeinflusst nur, wann registriert wird, nicht die spätere Verwendung (sie wird innerhalb desselben Prozesses zwischengespeichert), sodass ein anderer Prozess erneut registrieren muss. Das Beispiel verwendet den Windows-Schriftpfad `C:\Windows\Fonts\arial.ttf`; unter macOS verwenden Sie z. B. `/System/Library/Fonts/Supplemental/Arial.ttf` und unter Linux zeigen Sie auf Ihre installierte Arial- oder Liberation-Sans-Datei (etwa `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`).

---

Siehe auch: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [Containers and grouping](06-Container-VGroup-und-Gruppierung.md)
