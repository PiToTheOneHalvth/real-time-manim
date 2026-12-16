# Tabellen

Erzeugt eine Tabelle mit Linien aus einer 2D-Liste; definiert in `mobject/table.py`. Ein Beispiel pro Klasse, und das `Table`-Beispiel durchläuft **alle seine Konstruktorparameter**; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` waren früher „nicht separat gefilmt“ und sind nun hinzugefügt.

> **Die Zell-Rendering-Klasse entscheidet, „was hineinpasst“**:
>
> - `Table` verwendet standardmäßig `Paragraph` (reiner Text)
> - `MathTable` verwendet standardmäßig `MathTex` (läuft über LaTeX)
> - `MobjectTable` verwendet standardmäßig die Identitätsfunktion (fertige Objekte direkt platzieren)
> - `IntegerTable`/`DecimalTable` verwenden standardmäßig `Integer`/`DecimalNumber` (**Zahlen**)
>
> Wenn der Typ eines Elements nicht zur Rendering-Klasse passt, wird ein Fehler ausgelöst (ein numerisches Element, das an `Text`/`MathTex` übergeben wird, löst `AttributeError` aus – dieselbe Falle wie bei [Matrizen](13-Matrizen.md)).
>
> **`Table` erbt von `VGroup`**: Daher funktioniert jede allgemeine `VGroup`-Technik (`arrange`, `scale`, das Ganze einfärben, Indexierung per Subskript); siehe [Tabellenmethoden](14b-Methoden-von-Table.md) für die drei tabellenspezifischen Methoden `get_cell` / `add_highlighted_cell` / `create`.

## Parameter

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `table` | `list[list]` | required | 2D-Inhalt (die Elemente müssen für `element_to_mobject` akzeptabel sein) |
| `row_labels` | `list[Mobject] \| None` | `None` | Zeilenbeschriftungen (das Beispiel verwendet zwei `Text`-Objekte) |
| `col_labels` | `list[Mobject] \| None` | `None` | Spaltenbeschriftungen |
| `top_left_entry` | `Mobject \| None` | `None` | die obere linke Zelle; **nur verwendbar, wenn sowohl Zeilen- als auch Spaltenbeschriftungen angegeben sind** |
| `v_buff` | `float` | `0.8` | Zeilenabstand; das Beispiel verwendet `1.6` |
| `h_buff` | `float` | `1.3` | Spaltenabstand; das Beispiel verwendet `2.6` |
| `include_outer_lines` | `bool` | `False` | ob die äußersten Rahmenlinien gezeichnet werden; das Beispiel vergleicht es in Kombination mit `include_inner_lines` |
| `include_inner_lines` | `bool` | `True` | ob die inneren Gitterlinien gezeichnet werden |
| `add_background_rectangles_to_entries` | `bool` | `False` | fügt **jeder Zelle** einen Hintergrund hinzu |
| `entries_background_color` | `ManimColor` | `BLACK` | Hintergrundfarbe pro Zelle; das Beispiel verwendet `TEAL` |
| `include_background_rectangle` | `bool` | `False` | fügt einen Hintergrund für die **gesamte Tabelle** hinzu |
| `background_rectangle_color` | `ManimColor` | `BLACK` | Hintergrundfarbe der gesamten Tabelle; das Beispiel verwendet `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | Zell-Rendering-Klasse; das Beispiel wechselt zu `Text` |
| `element_to_mobject_config` | `dict` | `{}` | die an die Rendering-Klasse übergebene Config (z. B. `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | Config für die Gitteranordnung; das Beispiel verwendet `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | Linienstil; das Beispiel verwendet `{"stroke_width": 4, "color": YELLOW}` |

Methoden: `get_rows()` / `get_columns()` / `get_entries()` (geben die Teilstrukturen zurück), `get_horizontal_lines()` / `get_vertical_lines()` (geben die Linienobjekte zurück), `set_row_colors(*colors)` / `set_column_colors(*colors)` (färbt nach Zeile/Spalte), `add_background_to_entries(color)` (fügt anschließend jeder Zelle einen Hintergrund hinzu).

#### Beispiel: Durchlaufen der 15 Konstruktorparameter + sechs Methoden

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        stage = VGroup()   # Tabelle + Beschriftung des aktuellen Abschnitts: zuerst den vorherigen Abschnitt ausblenden, damit nichts überlappt
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— Standard: nur die inneren Gitterlinien werden gezeichnet, Zellen werden mit Paragraph gerendert ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # der Parameter "table"
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: äußerer Rahmen und innere Linien ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # die Parameter "include_outer_lines / include_inner_lines"
        show(t2, "outer=True inner=False")

        # —— line_config: Linienstil ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # der Parameter "line_config"
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # der Parameter "row_labels"
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # der Parameter "col_labels"
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # der Parameter "top_left_entry"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # die Parameter "v_buff / h_buff"
                   arrange_in_grid_config={"cell_alignment": UP},   # der Parameter "arrange_in_grid_config"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— zwei Arten von Hintergrund: Hintergrund pro Zelle + Hintergrund der gesamten Tabelle ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # die Parameter "add_background_rectangles_to_entries / entries_background_color"
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # die Parameter "include_background_rectangle / background_rectangle_color"
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.7)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— Methoden: Zeilen/Spalten/Zellen lesen, Zeilen und Spalten einfärben, Rahmen und innere Segmente, anschließend einen Hintergrund hinzufügen ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # die Methoden "get_rows / get_columns / get_entries"
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # die Methoden "get_horizontal_lines / get_vertical_lines"
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=1.0)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.8)
        t7.set_column_colors(RED, BLUE)   # die Methode "set_column_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # die Methode "set_row_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # die Methode "add_background_to_entries(color)"
        win.play(Write(t7), run_time=1.0)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: MathTable —— eine Formeltabelle =============================
```

Was dieser Code tut: Es wird jeweils ein Parameter oder eine Parametergruppe ausgetauscht, jeder Abschnitt mit einer Beschriftungszeile.

- Standard: nur die inneren Gitterlinien, Zellen laufen über `Paragraph`.
- `include_outer_lines=True` + `include_inner_lines=False`: nur der äußere Rahmen.
- `line_config` auf dicke gelbe Linien geändert.
- `row_labels`/`col_labels`/`top_left_entry` gemeinsam angegeben.
- `v_buff`/`h_buff` auseinandergezogen, dazu `arrange_in_grid_config={"cell_alignment": UP}`.
- „Hintergrund pro Zelle `TEAL`“ demonstriert.
- „Hintergrund der gesamten Tabelle `GREEN`“ demonstriert.
- Der letzte Abschnitt führt die Methoden aus: Die Zählungen aus `get_rows/get_columns/get_entries` und `get_horizontal_lines/get_vertical_lines` werden als Messwerte ausgegeben, dann `set_column_colors`, `set_row_colors` und `add_background_to_entries(TEAL)` der Reihe nach.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> Hinweis: `top_left_entry` wird nur angezeigt, wenn **sowohl** Zeilen- als auch Spaltenbeschriftungen angegeben sind (die Tabelle muss in der oberen linken Ecke Platz dafür lassen); `set_row_colors`/`set_column_colors` sind „Farbe nach Zeile/Spalte auftragen“, und ein späterer Aufruf überschreibt die Farbe eines früheren auf denselben Zellen.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | required | Zelltext (läuft durch den LaTeX-Mathematikmodus, daher kann `r"\frac{a}{b}"` direkt geschrieben werden) |
| `element_to_mobject` | `class` | `MathTex` | Zell-Rendering-Klasse; das Beispiel wechselt zu `Text` (Wechsel zu gewöhnlichem Textsatz) |
| Andere | — | — | genau wie bei `Table` (das Beispiel verwendet Beschriftungen, `line_config`, `v_buff`/`h_buff`, einen Hintergrund pro Zelle) |

#### Beispiel: Formelzellen / auf `Text` umgestellt / Beschriftungen + Linienstil + Abstand + Hintergrund

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard: Zellen werden mit MathTex gerendert (LaTeX-Mathematikmodus) ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True, fill_opacity=0)   # the "table" parameter
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: auf Text umstellen (nur sinnvoll für Zellen, die als Text lesbar sind) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # der Parameter "element_to_mobject"
                        include_outer_lines=True, fill_opacity=0)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=1.3)

        # —— die übrigen Parameter sind wie bei Table: Beschriftungen, Linien, Abstand, Hintergrund ——
        self.clear()   # Bühne leeren: Tabelle und Beschriftung des vorherigen Abschnitts gemeinsam entfernen
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: MobjectTable —— Formen in den Zellen =====================
```

Was dieser Code tut: drei Blöcke.

- Links werden vier Formeln mit `MathTex` gerendert (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), was den Satz im LaTeX-Mathematikmodus zeigt.
- Rechts wird `element_to_mobject` auf `Text` umgestellt, und derselbe Zellinhalt wird als gewöhnlicher Text gesetzt.
- Unten steht eine vollständige Konfiguration: Zeilen- und Spaltenbeschriftungen + `top_left_entry`, alle mit `MathTex`, ein dicker oranger `line_config`, auseinandergezogene `v_buff`/`h_buff` und ein `BLUE`-Hintergrund pro Zelle.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> Hinweis: Die Zell-Strings von `MathTable` **müssen gültiges LaTeX sein** (ein nicht maskierter Unterstrich, `%` usw. führt zu einem Kompilierungsfehler); für gewöhnlichen Text `Text` oder `element_to_mobject=Text` verwenden.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | required | jede Zelle ist ein fertiges Mobject (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | die Identitätsfunktion | Elementumwandlungsfunktion; das Beispiel gibt `lambda m: m.copy().scale(0.5)` an, um einheitlich zu verkleinern |
| Andere | — | — | wie bei `Table` (das Beispiel verwendet `v_buff`/`h_buff`/`line_config`) |

#### Beispiel: fertige Objekte platzieren / mit einer Umwandlungsfunktion verkleinern / Formen und Text mischen

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— das Standard-element_to_mobject ist die Identitätsfunktion: fertige Objekte direkt platzieren ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # der Parameter "table"
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=1.6)

        # —— element_to_mobject: eine einheitliche Umwandlung (hier wird jedes Objekt um die Hälfte verkleinert) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # der Parameter "element_to_mobject"
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=1.6)

        # —— Formen + Text gemischt: eine Zelle ein Objekt, eine Zelle Text ——
        self.clear()   # Bühne leeren: Tabelle und Beschriftung des vorherigen Abschnitts gemeinsam entfernen
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: IntegerTable —— eine Ganzzahltabelle ========================
```

Was dieser Code tut: drei Blöcke.

- Links werden vier Formen direkt platziert (Kreis, Quadrat, Punkt, Stern).
- Rechts werden die Elemente zuerst vergrößert und dann an `element_to_mobject=lambda m: m.copy().scale(0.5)` übergeben; auf dem Bildschirm sind die beiden Gruppen gleich groß, was zeigt, dass dieser Parameter „die Umwandlungsfunktion für das Objekt jeder Zelle“ ist.
- Unten werden Text und Formen in derselben Tabelle gemischt, eine Zelle Text und eine Zelle Form.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> Hinweis: Innerhalb der Umwandlungsfunktion vor dem Ändern `m.copy()` aufrufen; wird das übergebene Objekt direkt geändert, ändert sich auch das beim Aufrufer gehaltene Objekt. Die Linien der Tabelle sind **separate Objekte** und skalieren nicht mit den Zellen.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | required | ganzzahlige Daten |
| `element_to_mobject` | `class` | `Integer` | Zell-Rendering-Klasse; das Beispiel wechselt zu `DecimalNumber` (numerische Elemente werden akzeptiert, mit `num_decimal_places=0`) |
| Andere | — | — | wie bei `Table` (das Beispiel verwendet Zeilen- und Spaltenbeschriftungen + `color`) |

#### Beispiel: Standard / Wechsel zu `DecimalNumber` / beschriftet und eingefärbt

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard: Zellen werden mit Integer gerendert ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # der Parameter "table"
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: auf DecimalNumber umstellen (jedes numerische Element wird akzeptiert) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # die Parameter "element_to_mobject / config"
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=1.5)

        # —— die übrigen Parameter sind wie bei Table: Zeilen- und Spaltenbeschriftungen + Farbe ——
        self.clear()   # Bühne leeren: Tabelle und Beschriftung des vorherigen Abschnitts gemeinsam entfernen
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: DecimalTable —— eine Dezimaltabelle =========================
```

Was dieser Code tut: drei Blöcke.

- Links eine 2×3-Ganzzahltabelle, gerendert mit dem Standard `Integer`.
- Rechts wird mit `element_to_mobject_config={"num_decimal_places": 0}` auf `DecimalNumber` umgestellt, optisch identisch zur Ganzzahlversion, was zeigt, dass beide äquivalent sind.
- Unten werden Zeilen- und Spaltenbeschriftungen hinzugefügt, `v_buff`/`h_buff` auseinandergezogen und der gesamten Tabelle `color=TEAL` gegeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> Hinweis: Numerische Elemente nicht auf `Text`/`MathTex` umstellen (diese erwarten Strings); stattdessen auf eine andere Zahlenklasse umstellen; `color` wirkt gleichzeitig auf die Zellen und die Gitterlinien.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | required | Dezimaldaten |
| `element_to_mobject` | `class` | `DecimalNumber` | Zell-Rendering-Klasse; das Beispiel wechselt zu `Integer` (gerundete Anzeige) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | Zell-Config; das Beispiel verwendet 3 Dezimalstellen und `{"font_size": 40}` |
| Andere | — | — | wie bei `Table` |

#### Beispiel: Standard 1 Stelle / 3 Stellen / Wechsel zu `Integer`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # der Parameter "table"
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 3 Dezimalstellen ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # der Parameter "element_to_mobject_config"
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: auf Integer umstellen (jedes numerische Element wird akzeptiert; hier wird gerundet) ——
        self.clear()   # Bühne leeren: Tabelle und Beschriftung des vorherigen Abschnitts gemeinsam entfernen
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # der Parameter "element_to_mobject"
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=1.5)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: drei Blöcke.

- Links die Standardeinstellung mit 1 Dezimalstelle.
- Rechts wird `element_to_mobject_config` auf `{"num_decimal_places": 3}` geändert, und die Daten behalten mehr Stellen.
- Unten wird `element_to_mobject` auf `Integer` mit `{"font_size": 40}` umgestellt, sodass die Zellen gerundet werden – was zeigt, dass diese Tabellenklasse nur entscheidet, „wie Zahlen standardmäßig gerendert werden“.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> Hinweis: `element_to_mobject_config` ist ein **vollständiger Ersatz** (wird nicht mit den Standardwerten zusammengeführt); beim Ändern der Stellenzahl ist es daher am sichersten, `font_size` ebenfalls anzugeben (was das Beispiel tut).

---

Siehe auch: [Tabellenmethoden](14b-Methoden-von-Table.md) · [Matrizen](13-Matrizen.md) · [Text](08-Text.md)
