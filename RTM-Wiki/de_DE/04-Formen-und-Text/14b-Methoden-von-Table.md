# Methoden von Table

Die vier Instanzmethoden von [Tabellen](14-Tabellen.md): das Hinzufügen eines Hervorhebungsblocks zu einer Zelle, das Herausnehmen einer Zelle, das Abrufen eines „bereits hervorgehobenen“ Hintergrundblocks und die eigene arrangierte Eingangsanimation der Tabelle. Ein Beispiel pro Methode.

> **Die Position `pos` ist `(row, column)`, 1-basiert**: `(1, 1)` ist die obere linke Zelle – anders als bei der Python-Indizierung (die bei 0 beginnt) verwenden alle vier Methoden dasselbe Koordinatensystem.

## Parameter

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | die Zellposition `(row, column)`, 1-basiert; das Beispiel fügt eine bei `(1, 2)` und eine bei `(2, 1)` hinzu |
| `color` | `ManimColor` | `YELLOW` | Farbe des Hervorhebungsblocks; das Beispiel verwendet `YELLOW` / `BLUE` |
| `**kwargs` | `Any` | — | wird an den Hintergrundblock (`BackgroundRectangle`) weitergegeben; das Beispiel verwendet `fill_opacity=0.4` |

Fügt der Tabelle an Ort und Stelle eine **Hintergrundhervorhebung** hinzu und gibt die Tabelle selbst zurück (sodass sie verkettet werden kann); der Hervorhebungsblock wird dann zusammen mit der Tabelle transformiert.

#### Beispiel: zwei Zellen, zwei Farben, `fill_opacity` hinzufügen

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos lokalisiert mit (row, column) (1-basiert), color ist die Farbe des Hervorhebungsblocks ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # die Parameter „pos / color“
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs wird an den Hintergrundblock weitergegeben (z. B. fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # der Parameter „**kwargs“
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen


# ===== Beispiel 2: get_cell / get_highlighted_cell —— eine Zelle herausnehmen =====
```

Was dieser Code tut: Er platziert zuerst eine 2×2-Tabelle, dann hebt `add_highlighted_cell((1, 2), color=YELLOW)` die obere rechte Zelle hervor. Danach hebt `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` die untere linke Zelle hervor und macht sie halbtransparent – `**kwargs` landet direkt auf dem Hintergrundblock.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> Hinweis: Der Hervorhebungsblock ist ein **Teilobjekt der Tabelle**, daher verschiebt ihn ein späteres `scale`/`shift`/`set_row_colors` auf der Tabelle mit; wiederholtes Aufrufen auf derselben Zelle stapelt einen neuen Hintergrundblock (er ersetzt nicht den alten).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | die Zellposition `(row, column)`, 1-basiert; das Beispiel verwendet `(1, 2)` |
| `**kwargs` | `Any` | — | wird an das zurückgegebene `Polygon` weitergegeben (z. B. `color=`, `fill_opacity=`) |

Gibt das **Polygon** der Zelle (`Polygon`) zurück, das eigenständig eingefärbt oder animiert werden kann – gut geeignet, um „nur Kontur/Füllung dieser Zelle hervorzuheben“.

#### Beispiel: eine Zelle herausnehmen und sie eigenständig einfärben

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: das Zellpolygon holen und seinen Stil eigenständig ändern ——
        cell = t.get_cell((1, 2))   # der Parameter „pos“
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: den „bereits hervorgehobenen“ Hintergrundblock direkt holen ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # die Parameter „pos / color“
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen


# ===== Beispiel 3: create —— die arrangierte Eingangsanimation der Tabelle ========
```

Was dieser Code tut: Er baut eine 2×2-Tabelle, `cell = t.get_cell((1, 2))` entnimmt das Polygon der oberen rechten Zelle, und `cell.animate.set_fill(RED, 0.45)` färbt nur diese Zelle rot. Danach holt `get_highlighted_cell((2, 2), TEAL)` den Hintergrundblock der unteren rechten Zelle direkt und blendet ihn ein.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Hinweis: `get_cell` gibt das **Zellpolygon** (mit sichtbarer Kontur) zurück, was nicht dasselbe ist wie das **Hintergrundrechteck** von `get_highlighted_cell`; für „eine Zelle mit Hintergrundfarbe“ ist Letzteres einfacher (es übernimmt `buff`/`fill_opacity` von `BackgroundRectangle` für Sie).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | die Zellposition `(row, column)`, 1-basiert; das Beispiel verwendet `(2, 2)` |
| `color` | `ManimColor` | `YELLOW` | Farbe des Hintergrundblocks; das Beispiel verwendet `TEAL` |
| `**kwargs` | `Any` | — | wird an `BackgroundRectangle` weitergegeben (z. B. `fill_opacity=`, `buff=`) |

Gibt ein **Hintergrundrechteck**-Objekt zurück (es fügt sich nicht selbst zur Tabelle hinzu; `FadeIn`/`add` müssen Sie selbst ausführen), gut, wenn Sie es zuerst erhalten und selbst entscheiden möchten, wann es angezeigt wird.

#### Beispiel: den Hintergrundblock holen und einblenden

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: das Zellpolygon holen und seinen Stil eigenständig ändern ——
        cell = t.get_cell((1, 2))   # der Parameter „pos“
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: den „bereits hervorgehobenen“ Hintergrundblock direkt holen ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # die Parameter „pos / color“
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen


# ===== Beispiel 3: create —— die arrangierte Eingangsanimation der Tabelle ========
```

Was dieser Code tut: die zweite Hälfte derselben Szene wie im vorherigen Eintrag – `hl = t.get_highlighted_cell((2, 2), color=TEAL)` holt den Hintergrundblock der unteren rechten Zelle, dann lässt `win.play(FadeIn(hl))` ihn erscheinen. Da das Rückgabeobjekt ein gewöhnliches mobject ist, können Sie auch zuerst `hl.set_opacity(0)` setzen und später animieren.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Hinweis: Das zurückgegebene Objekt wird **nicht** automatisch zur Tabelle hinzugefügt – damit die Hervorhebung sich mit der Tabelle mitbewegt, führen Sie `t.add(hl)` aus; um es nur vorübergehend anzuzeigen, blenden Sie es direkt mit `FadeIn` ein.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | das Verzögerungsverhältnis zwischen den Gruppen (Linien / Beschriftungen / Zellen); der Wert `0.15` im Beispiel lässt sie nahezu gleichzeitig erscheinen |
| `line_animation` | `class` | `Create` | die Eingangsanimation für die Gitterlinien; das Beispiel wechselt sie zu `Write` |
| `label_animation` | `class` | `Write` | die Eingangsanimation für die Zeilen- und Spaltenbeschriftungen |
| `element_animation` | `class` | `Create` | die Eingangsanimation für den Zellinhalt |
| `entry_animation` | `class` | `FadeIn` | die Animation für die Einträge ganzer Zellen |
| `**kwargs` | `Any` | — | wird an die interne `AnimationGroup` weitergegeben (z. B. `run_time=`) |

Gibt eine **`AnimationGroup`** zurück, die direkt an `win.play(...)` übergeben werden kann – sie vermittelt eher das Schichtgefühl „zuerst Linien, dann die Schrift“ als `Create(table)`.

#### Beispiel: das Standard-`create()` und `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— Standard-create(): Linien Create, Beschriftungen Write, Elemente Create, Einträge FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation können ersetzt werden ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # die Parameter „lag_ratio / line_animation“
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Die erste Tabelle ist einfach `win.play(t1.create())` und zeigt die Standardreihenfolge „Linien → Beschriftungen → Zellen“. Die zweite Tabelle wechselt zu `t2.create(lag_ratio=0.15, line_animation=Write)` – mit heruntergesetztem `lag_ratio` starten die Gruppen nahezu gleichzeitig, und die Linien erhalten das schreibende Gefühl von `Write`; der Kontrast zwischen beiden ist sehr deutlich.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> Hinweis: `create()` gibt eine **Animationsgruppe** zurück, nicht die Tabelle selbst – das Tabellenobjekt muss trotzdem zuerst erstellt werden (fügen Sie die Tabelle nicht vor `win.play` mit `add` zur Szene hinzu, sonst erscheint sie doppelt).

---

Siehe auch: [Tabellen](14-Tabellen.md) · [Matrizen](13-Matrizen.md) · [Text](08-Text.md)
