# Methoden der Zahlenachse (Umrechnung, Beschriftungen und Teilstriche)

Alle häufig verwendeten Methoden auf `NumberLine` außer ihren Konstruktorparametern finden sich hier:

- Zweiseitige Umrechnung Wert ⇄ Szenenpunkt: `n2p` / `p2n`
- Nachträgliche hängende Zahlen und beliebige Beschriftungen: `add_numbers` / `add_labels`
- Teilstriche hinzufügen und alle auf einmal umfärben: `add_ticks` / `get_tick_marks`
- Rotation um einen Wert: `rotate_about_number`

## Methoden

### n2p / p2n (Wert ⇄ Szenenpunkt)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # Alias n2p
def point_to_number(point: Point3DLike) -> float:                # Alias p2n
```

Die zweiseitige Umrechnung „Wert ↔ Szenenkoordinate" auf einer Zahlenachse und der einzige korrekte Weg, ein beliebiges Element (`Dot`, `Text`, `next_to`) zu platzieren; bei einer skalierten Zahlenachse (`LogBase`) läuft sie zuvor durch `scaling.inverse_function`. Die Form `number_line @ value` wird ebenfalls unterstützt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | erforderlich | der Wert auf der Zahlenachse; es kann ein Array übergeben werden, um mehrere auf einmal umzurechnen |
| `point` | `Point3DLike` | erforderlich | Szenenkoordinatenpunkt `[x, y, z]`; es kann auch ein Array von Punkten übergeben werden |

> **Rückgabe**: `n2p` → ein `np.ndarray`-Szenenpunkt; `p2n` → `float` (bei einer Array-Eingabe wird ein `np.ndarray` zurückgegeben).

#### Beispiel: zweiseitige Umrechnung mit `n2p`/`p2n`/`@`

Der rote Punkt landet zunächst über `n2p(1.5)` (ein rotes `n2p(1.5)`-Tag darüber zeigt mit einem Pfeil auf den Punkt, während die Anzeige unten `p2n(red point) = 1.50` ausgibt); dann bewegt er sich nach `n2p(-1.5)`, das Tag wechselt auf `n2p(-1.5)`, und die Anzeige unten aktualisiert sich auf `p2n(red point) = -1.50` mit einer Beschriftung, die „point -> value (inverse of n2p)“ vermerkt. Der gelbe Punkt demonstriert `line @ 3 == n2p(3)`, wieder mit einem Pfeil-Tag und einer Beschriftung unten. Die feste Anzeige unten und die Schritt-Beschriftungen machen jede „Wert ⇄ Punkt“-Zuordnung direkt lesbar.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10).shift(UP * 0.5)   # half-unit-step number line with room below for captions
        line.add_numbers(x_values=[-2, 0, 2])   # nur -2/0/2 beschriften
        legend = Text("n2p: value -> point      p2n: point -> value", font_size=24,
                      color=GREY_B).next_to(title, DOWN, buff=0.3)   # both directions explained
        win.play(Create(line), FadeIn(legend), run_time=1.5)   # draw the number line and the two-way legend
        step = Text("n2p(1.5): value 1.5 -> red dot on the line", font_size=24,
                    color=YELLOW).to_edge(DOWN, buff=1.45)
        readout = Text("p2n(red point) = %.2f" % line.p2n(line.n2p(1.5)),
                       font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        red = Dot(line.n2p(1.5), color=RED, radius=0.1)   # "n2p": value 1.5 -> scene point
        tag1 = Text("n2p(1.5)", font_size=24, color=RED).next_to(red, UP, buff=1.05)
        arrow1 = Arrow(tag1.get_bottom(), red.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)   # arrow points at the red dot
        callout1 = VGroup(tag1, arrow1)
        win.play(FadeIn(red), FadeIn(callout1), FadeIn(step), FadeIn(readout), run_time=0.9)
        win.play(Wait(1.4))   # hold 1.4s to read the n2p result and the p2n read-back
        dest = Dot(line.n2p(-1.5))
        tag2 = Text("n2p(-1.5)", font_size=24, color=RED).next_to(dest, UP, buff=1.05)
        arrow2 = Arrow(tag2.get_bottom(), dest.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)
        callout2 = VGroup(tag2, arrow2)
        step_move = Text("n2p(-1.5): value -1.5 -> red dot moves", font_size=24,
                         color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_move)
        win.play(FadeOut(callout1), FadeOut(readout),
                 red.animate.move_to(line.n2p(-1.5)), run_time=1.7)   # move the red dot to -1.5
        readout2 = Text("p2n(red point) = %.2f" % line.p2n(red.get_center()),
                        font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        step_inv = Text("p2n(red point) = %.2f: point -> value (inverse of n2p)"
                        % line.p2n(red.get_center()), font_size=24,
                        color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_inv)
        win.play(FadeIn(callout2), FadeIn(readout2), run_time=0.8)   # new callout and read-out
        win.play(Wait(1.4))   # hold 1.4s to see the read-back result -1.50
        yel = Dot(line @ 3, color=YELLOW, radius=0.1)   # the "@" form: equivalent to n2p(3)
        tag3 = Text("line @ 3 == n2p(3)", font_size=24, color=YELLOW)
        tag3.next_to(yel, UP, buff=1.0)
        arrow3 = Arrow(tag3.get_bottom(), yel.get_top() + UP * 0.06, buff=0.05,
                       color=YELLOW, stroke_width=4, tip_length=0.18)
        step_at = Text("line @ 3 == n2p(3): value 3 -> yellow dot", font_size=24,
                       color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_at)
        win.play(FadeIn(yel), FadeIn(tag3), FadeIn(arrow3), run_time=0.9)


        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der rote Punkt entsteht bei `n2p(1.5)` (dem Szenenpunkt für den Wert 1.5), und die grüne Anzeige unten zeigt sofort `1.50` über `p2n(red.get_center())`; nachdem der rote Punkt zu `n2p(-1.5)` gewandert ist, wird die Anzeige zu `-1.50` und vermerkt, dass `p2n` einen Szenenpunkt wieder in einen Wert umkehrt — die beiden Methoden sind zueinander invers. Der gelbe Punkt sitzt mit `line @ 3` beim Wert 3, wobei das Pfeil-Tag und die Beschriftung erklären, dass dies äquivalent zu `n2p(3)` ist.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> Hinweis: `number_line @ value` akzeptiert nur einen skalaren Wert; umgekehrt kann `point @ number_line` nur eine einfache `list`/`tuple` annehmen — ein `np.ndarray` wird von numpy gegriffen und als Matrixmultiplikation interpretiert, was einen Fehler auslöst; um sicherzugehen, verwenden Sie `p2c`/`p2n`.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` hängt `DecimalNumber`-Beschriftungen an die angegebenen Werte; bei `x_values=None` wird jeder Teilstrichwert aus `get_tick_range()` verwendet, und nach der Erzeugung sind sie über `self.numbers` erreichbar. `add_labels` platziert beliebige Beschriftungen an gegebenen Positionen mithilfe eines `{value: label}`-Dicts (intern ruft `Axes.add_coordinates(dict)` es auf), und die Beschriftungsgruppe wird in `self.labels` gespeichert.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | zu beschriftende Werte; standardmäßig alle Teilstriche |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | auszuschließende Werte |
| `dict_values` | `dict[float, str \| float \| VMobject]` | erforderlich | z. B. `{1: "Monday"}`; ein `str` wird an `label_constructor` übergeben |
| `direction` | `Point3DLike \| None` | `label_direction` | Platzierungsrichtung der Beschriftungen relativ zur Zahlenachse |
| `buff` | `float \| None` | `line_to_number_buff` | Abstand zur Zahlenachse |
| `font_size` | `float \| None` | `font_size` | Schriftgröße (die Beschriftung muss ein `font_size`-Attribut besitzen, andernfalls wird ein `AttributeError` ausgelöst) |
| `label_constructor` | `type \| None` | der `label_constructor` der Zahlenachse | Klasse zum Rendern von `str`-Beschriftungen |
| `**kwargs` | — | — | `add_numbers` leitet sie an `get_number_mobject` weiter (z. B. `num_decimal_places`) |

> **Rückgabe**: `Self` (verkettbar).

#### Beispiel: `add_numbers` mit expliziten Werten + beliebige `add_labels`

Auf derselben Zahlenachse mit Halbschritten: `add_numbers([-2,0,2], num_decimal_places=1)` beschriftet nur drei Werte mit einer Nachkommastelle, und `add_labels({0:"start", 3:"end"}, direction=UP)` setzt zwei Textbeschriftungen über die Achse.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # Zahlenachse mit Halbschritten
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": nur die angegebenen Werte beschriften, eine Nachkommastelle beibehalten
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": Werte durch beliebige Textbeschriftungen ersetzen
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Methodenbeschreibung
        win.play(Create(line), run_time=1.5)   # die Zahlenachse zeichnen
        win.play(FadeIn(lab), run_time=0.9)   # die Beschriftung wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die Zahlenachse hat Teilstriche alle 0,5, aber `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` hängt Zahlen nur bei -2.0, 0.0 und 2.0 an. Die Zahlenpositionen müssen nicht eins zu eins mit den Teilstrichen übereinstimmen; `num_decimal_places` wird über `**kwargs` an den Zahlengenerator weitergegeben.

`add_labels({0: "start", 3: "end"}, direction=UP)` setzt anschließend zwei eigene Texte **über** die Achse, wobei die Schlüssel des Dicts die Position bestimmen und seine Werte genau der angezeigte Inhalt sind.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> Hinweis:
>
> - `add_labels` rendert `str`-Werte standardmäßig mit `MathTex` (mathematische Kursivschrift); für ein aufrechtes Aussehen übergeben Sie ein `Text`-Objekt als Wert oder wechseln zu `label_constructor=Text`.
> - `font_size` setzt voraus, dass das Beschriftungsobjekt ein gleichnamiges Attribut besitzt; `Text`/`MathTex`/`DecimalNumber` haben alle eines, ein reines `VMobject` hingegen nicht und löst `AttributeError` aus.

### Teilstriche und Rotation: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # das Array der Teilstrichwerte aus x_range berechnen
def add_ticks(self) -> None                             # die Teilstriche aus x_range zeichnen
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # die vollständige Teilstrichgruppe
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # wie viele Manim-Einheiten 1 Werteeinheit sind
def get_unit_vector(self) -> Vector3D                   # der gerichtete Schritt pro Einheit
```

`get_tick_range()` berücksichtigt `exclude_origin_tick` und `scaling` und ist die Berechnung im Hintergrund für `include_numbers`/`add_ticks`. `get_tick(x)` baut einen einzelnen Teilstrich, und `get_tick_marks()` ruft die gesamte Teilstrichgruppe ab, damit Sie sie alle auf einmal umfärben oder animieren können. `rotate_about_number` rotiert die gesamte Achse um den Punkt, der einem Wert entspricht (`ThreeDAxes` nutzt es auch, um die z-Achse zu platzieren).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` / `number` | `float` | erforderlich | der Wert, an dem der Teilstrich sitzt / der Wert im Rotationszentrum |
| `size` | `float \| None` | `tick_size` | Skalierungsfaktor eines einzelnen Teilstriches (nur `get_tick`) |
| `angle` | `float` | erforderlich | Rotationswinkel (Bogenmaß) |
| `axis` | `Vector3D` | `OUT` | Rotationsachse |

> **Rückgabe**: siehe die Signatur; `rotate_about_number` gibt `Self` zurück (verkettbar).

#### Beispiel: `add_ticks`/`get_tick_marks` zum Hinzufügen und Umfärben von Teilstrichen, `rotate` um null

Zuerst eine Zahlenachse ohne Teilstriche bauen, dann füllt `add_ticks()` sie nachträglich ein, `get_tick_marks()` greift jeden Teilstrich und färbt sie alle gelb, danach wird der Wert von `get_unit_size()` angezeigt und die gesamte Achse um 0,5 Radianten um den Wert 0 rotiert.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False).shift(UP * 0.5)   # no ticks at first; lift it to leave room to rotate
        line.add_ticks()   # "add_ticks": die Teilstriche nachträglich aus x_range einfügen
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": alle Teilstriche greifen und auf einmal umfärben
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B)   # method description label
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": die Bildschirmlänge von 1 Werteeinheit
                    font_size=26, color=GREEN)
        labels = VGroup(lab1, lab2).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.85)   # fixed at the bottom, clear of the rotating line
        win.play(Create(line), run_time=1.5)   # die Zahlenachse zeichnen (einschließlich der hinzugefügten gelben Teilstriche)
        win.play(FadeIn(labels), run_time=0.9)   # the two label lines fade in
        win.play(Wait(0.9))   # pausieren, um die Teilstrichfarbe zu betrachten
        win.play(line.animate(run_time=1.7).rotate(0.5, about_point=line.n2p(0)))   # die gesamte Achse um den Punkt für den Wert 0 rotieren
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `include_ticks=False` baut eine nackte Achse, `add_ticks()` setzt die Teilstriche anschließend aus `x_range` wieder ein, und `get_tick_marks()` greift sie alle auf einmal und färbt sie gelb (`get_tick(2.0)` kann auch einen einzelnen bauen oder bearbeiten). Unten auf dem Bildschirm wird `get_unit_size()` angezeigt — hier `length=6` über eine Spanne von 4, also genau 1,5 Manim-Einheiten pro Werteeinheit. Schließlich dreht `rotate(0.5, about_point=line.n2p(0))` die gesamte Achse um den Szenenpunkt für den Wert 0, mit demselben Effekt wie `rotate_about_number(0, 0.5)`. Die Achse ist angehoben und die beiden Beschriftungszeilen sind unten festgesetzt, sodass der vom linken Ende überstrichene Bogen die Beschriftungen nie verdeckt.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### Zahlen-mobjects: get_number_mobject / get_number_mobjects / get_labels (nur Tabelle)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

Erzeugt ein positionsplatziertes Zahlen-mobject, **ohne es** sofort zur Zahlenachse hinzuzufügen, was praktisch ist, um eine einzelne Zahl für sich zu animieren; `get_labels()` ist äquivalent zu `get_number_mobjects()` ohne Argumente.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | der Wert, für den eine Beschriftung erzeugt wird |
| `direction` | `Vector3D \| None` | `label_direction` | Platzierungsrichtung |
| `buff` | `float \| None` | `line_to_number_buff` | Abstand zur Achse |
| `font_size` | `float \| None` | `font_size` | Schriftgröße |
| `label_constructor` | `type \| None` | die Einstellung der Zahlenachse | Textkonstruktor-Klasse |
| `**number_config` | — | — | wird in `decimal_number_config` eingemischt, z. B. `num_decimal_places=2` |

---

Siehe auch: [Zahlenachse NumberLine](01-Zahlenstrahl-NumberLine.md) · [Koordinatenumrechnung](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md) · [Teilstriche und Skalierung](10-Ticks-und-Skalierung.md)
