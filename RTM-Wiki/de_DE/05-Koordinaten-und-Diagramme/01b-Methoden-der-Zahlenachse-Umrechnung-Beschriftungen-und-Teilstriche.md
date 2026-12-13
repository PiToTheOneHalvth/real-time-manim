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

Der rote Punkt landet zunächst über `n2p(1.5)` und bewegt sich dann entlang der Achse; sobald er angekommen ist, liest `p2n` die Szenenkoordinate wieder in einen numerischen Text ein. Der gelbe Punkt demonstriert die `@`-Form `number_line @ value`.

```python
from real_time_manim import Scene, NumberLine, Dot, Text, \
    YELLOW, RED, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # Zahlenachse mit Halbschritten
        line.add_numbers(x_values=[-2, 0, 2])   # nur -2/0/2 beschriften
        lab = Text("n2p/p2n  value <-> point", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Methodenbeschreibung
        win.play(Create(line), run_time=0.8)   # die Zahlenachse zeichnen
        win.play(FadeIn(lab), run_time=0.3)   # die Beschriftung wird eingeblendet

        red = Dot(line.n2p(1.5), color=RED)   # "n2p": Wert 1.5 -> Szenenpunkt
        readout = Text("p2n=0.00", font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35)
        win.play(FadeIn(red), FadeIn(readout), run_time=0.4)   # der rote Punkt und die Ablesebeschriftung werden eingeblendet
        win.play(red.animate.move_to(line.n2p(-1.5)), run_time=1.0)   # den roten Punkt zum Wert -1.5 bewegen
        point = red.get_center()   # die aktuelle Szenenkoordinate des roten Punktes nehmen
        readout.become(Text("p2n=%.2f" % line.p2n(point),   # "p2n": Szenenpunkt -> Wert, als Text zurückgelesen
                            font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35))
        win.play(Wait(0.6))   # 0,6 s pausieren, um das Rückleseergebnis zu sehen

        yel = Dot(line @ 3, color=YELLOW)   # die "@"-Form: äquivalent zu n2p(3)
        tag = Text("line @ 3", font_size=28, color=YELLOW).next_to(yel, UP, buff=0.3)
        win.play(FadeIn(yel), FadeIn(tag), run_time=0.4)   # der gelbe Punkt und die Beschriftung werden eingeblendet
        win.play(Wait(0.6))   # 0,6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der rote Punkt entsteht bei `n2p(1.5)` (dem Szenenpunkt für den Wert 1.5); nachdem er sich zu -1.5 bewegt hat, kehrt `p2n(red.get_center())` seine Szenenkoordinate wieder in einen Wert um, und `-1.50` wird direkt unten auf dem Bildschirm angezeigt — die beiden Methoden sind zueinander invers. Der gelbe Punkt sitzt mit `line @ 3` beim Wert 3, mit genau demselben Effekt wie `n2p(3)`.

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
from real_time_manim import Scene, NumberLine, Text, \
    YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # Zahlenachse mit Halbschritten
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": nur die angegebenen Werte beschriften, eine Nachkommastelle beibehalten
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": Werte durch beliebige Textbeschriftungen ersetzen
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Methodenbeschreibung
        win.play(Create(line), run_time=0.8)   # die Zahlenachse zeichnen
        win.play(FadeIn(lab), run_time=0.4)   # die Beschriftung wird eingeblendet
        win.play(Wait(0.6))   # 0,6 s warten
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
from real_time_manim import Scene, NumberLine, Text, VGroup, \
    YELLOW, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False)   # zunächst keine Teilstriche zeichnen
        line.add_ticks()   # "add_ticks": die Teilstriche nachträglich aus x_range einfügen
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": alle Teilstriche greifen und auf einmal umfärben
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # Beschriftung der Methodenbeschreibung
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": die Bildschirmlänge von 1 Werteeinheit
                    font_size=26, color=GREEN).next_to(lab1, DOWN, buff=0.3)
        win.play(Create(line), run_time=0.8)   # die Zahlenachse zeichnen (einschließlich der hinzugefügten gelben Teilstriche)
        win.play(FadeIn(VGroup(lab1, lab2)), run_time=0.4)   # die beiden Beschriftungszeilen werden eingeblendet
        win.play(Wait(0.4))   # pausieren, um die Teilstrichfarbe zu betrachten
        win.play(line.animate(run_time=1.0).rotate(0.5, about_point=line.n2p(0)))   # die gesamte Achse um den Punkt für den Wert 0 rotieren
        win.play(Wait(0.6))   # 0,6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `include_ticks=False` baut eine nackte Achse, `add_ticks()` setzt die Teilstriche anschließend aus `x_range` wieder ein, und `get_tick_marks()` greift sie alle auf einmal und färbt sie gelb (`get_tick(2.0)` kann auch einen einzelnen bauen oder bearbeiten). Unten auf dem Bildschirm wird `get_unit_size()` angezeigt — hier `length=6` über eine Spanne von 4, also genau 1,5 Manim-Einheiten pro Werteeinheit. Schließlich dreht `rotate(0.5, about_point=line.n2p(0))` die gesamte Achse um den Szenenpunkt für den Wert 0, mit demselben Effekt wie `rotate_about_number(0, 0.5)`.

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
