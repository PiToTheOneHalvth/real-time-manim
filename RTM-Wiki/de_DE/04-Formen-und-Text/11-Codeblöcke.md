# Codeblöcke

`Code` rendert einen Quelltextausschnitt in einen **syntaxhervorgehobenen** Codeblock (basierend auf Pygments, 50 Farbschemata), um Code auf dem Bildschirm anzuzeigen. Je ein Beispiel für die beiden Funktionen.

> **Zwei Möglichkeiten zur Konstruktion**: `code_string=` nimmt den Quelltext-String direkt (jedes Beispiel verwendet ihn), während `code_file=` einen Dateipfad nimmt (und die Datei liest); wählen Sie eine der beiden. Wenn `language` ausgelassen wird, wird es aus der Dateiendung abgeleitet, daher ist es bei der String-Konstruktion am besten, es explizit anzugeben.

## Parameter

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | eine Datei als Quelle lesen; eine Alternative zu `code_string` |
| `code_string` | `str \| None` | `None` | den Quelltext-String direkt angeben (das Beispiel verwendet ihn; `\n` für einen Zeilenumbruch, `\t` für einen Einzug) |
| `language` | `str \| None` | `None` | der Sprachname für die Syntaxhervorhebung (`"python"`, `"javascript"`…); wenn ausgelassen, wird er aus der Dateiendung abgeleitet |
| `formatter_style` | `str \| Style` | `"vim"` | das Farbschema; das Beispiel verwendet `"vim"` / `"monokai"`; siehe `Code.get_styles_list()` für die Optionen |
| `tab_width` | `int` | `4` | Tab-Breite (wie viele Zeichen breit ein `\t` ist); das Beispiel verwendet `8` |
| `add_line_numbers` | `bool` | `True` | ob Zeilennummern angezeigt werden |
| `line_numbers_from` | `int` | `1` | die erste Zeilennummer; das Beispiel beginnt bei `10` |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | der Hintergrundstil: `rectangle` ist ein einfarbiger Block, `window` sieht aus wie ein Fenster mit Titelleiste |
| `background_config` | `dict \| None` | `None` | Stil, der an das Hintergrundrechteck durchgereicht wird (z. B. `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | Konfiguration, die an den internen `Paragraph` durchgereicht wird (z. B. die Schriftart) |

Gibt ein `Code` zurück (eine `VGroup`: der Hintergrund plus jede Textzeile), das Sie als Ganzes mit `scale`/`move_to` skalieren/verschieben oder Teilobjekte zeilenweise abrufen können, um sie einzeln einzufärben.

#### Beispiel: Sprache / Zeilennummern / Tabs / Hintergrundstil / Farbschema / beide configs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— code_string + language: standardmäßig tab_width=4, Zeilennummern an, Rechteck-Hintergrund ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # die Parameter "code_string / language"
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=1.5)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # der Parameter "tab_width"
                  add_line_numbers=True, line_numbers_from=10)   # die Parameter "add_line_numbers / line_numbers_from"
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        cap2 = Text("tab_width=8, numbering from 10", font_size=18, color=GREY_B).next_to(c2, UP, buff=0.3)
        win.play(Write(c2), FadeIn(cap2), run_time=1.3)
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: ein Hintergrund im Fensterstil und ein Farbschema ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # der Parameter "background"
                  formatter_style="monokai")   # der Parameter "formatter_style"
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        cap3 = Text('background="window"', font_size=18, color=GREY_B).next_to(c3, DOWN, buff=0.3)
        win.play(Write(c3), FadeIn(cap3), run_time=1.3)

        # —— background_config / paragraph_config: Stile durchreichen ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # der Parameter "background_config"
                  paragraph_config={"font": "monospace"})   # der Parameter "paragraph_config"
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=1.2)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: Code.get_styles_list —— die verfügbaren Farbschemata =====
```

Was dieser Code tut: Jeder der vier Codeblöcke demonstriert eine Parametergruppe.

- Der erste ist der schlichteste `language="python"` (standardmäßig 4 breite Tabs, Zeilennummern an, Rechteck-Hintergrund).
- Unten links wird `tab_width` auf 8 gesetzt und die Zeilennummerierung bei 10 begonnen.
- Unten rechts werden `background="window"` und `formatter_style="monokai"` kombiniert, was deutlich den Untergrund im Fensterstil und das dunkle Farbschema zeigt.
- Der letzte Block übergibt sowohl `background_config` (türkisfarbene Kontur, 0.3 Füllung) als auch `paragraph_config` (Monospace-Schrift).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> Hinweis: Rücken Sie die Zeilen innerhalb von `code_string` entweder mit Leerzeichen oder mit `\t` ein – eine Mischung lässt `tab_width` so aussehen, als würde es „nicht funktionieren“; `background="window"` fügt eine Titelleiste hinzu und benötigt mehr Höhe als `rectangle`, daher sollten Sie beim Layout etwas zusätzlichen Platz lassen.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (keine Parameter) | — | — | gibt jeden verfügbaren Namen eines Farbschemas zurück (derzeit 50, z. B. `vim`, `monokai`, `friendly`…) |

Dies ist eine **Klassenmethode**: Rufen Sie sie direkt als `Code.get_styles_list()` auf; sie gibt eine Liste von Strings zurück, die angibt, welche Werte `formatter_style` akzeptiert.

#### Beispiel: die ersten 6 auflisten + derselbe Code in drei Farbschemata

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        styles = Code.get_styles_list()   # die Methode "get_styles_list()": gibt jeden verfügbaren Farbschemanamen zurück
        # —— die ersten sechs Namen erscheinen nacheinander auf dem Bildschirm (was auch zeigt, dass es weit mehr als die üblichen wenigen gibt) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=1.3)

        # —— derselbe Codeblock in drei Stilen, um den Unterschied auf einen Blick zu sehen ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # der Parameter "formatter_style"
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=1.2)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Links werden die ersten 6 Namen aus `get_styles_list()` in einer Spalte angeordnet, darunter die Gesamtzahl (derzeit 50); rechts wird dasselbe Python-Stück in drei Werten für `formatter_style` gerendert, `vim`, `monokai` und `friendly`, sodass der Unterschied im Farbschema auf einen Blick deutlich wird.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> Hinweis: Die von `get_styles_list()` zurückgegebene Liste ändert sich mit der Pygments-Version; rufen Sie die Methode daher einmal auf, um zu bestätigen, dass ein Name existiert, bevor Sie ihn fest im Code hinterlegen; das Beispiel zeigt nur die ersten 6, um nicht den gesamten Bildschirm zu füllen.

---

Siehe auch: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [Tabellen](14-Tabellen.md)
