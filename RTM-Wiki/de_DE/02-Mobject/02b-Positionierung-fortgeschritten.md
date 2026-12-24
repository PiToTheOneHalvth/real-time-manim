# Positionierung (fortgeschritten)

Anordnung, Raster, Umschließen und Feinabstimmung von Koordinaten – Platzierungswerkzeuge, die sich für die Massenverarbeitung besser eignen als `next_to`. Alle unten aufgeführten Methoden geben `self` zurück.

## Parameter

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `direction` | Vektor | — | Richtung zur Kante/Ecke, **muss kein Einheitsvektor sein**. **Akzeptiert** Kantenrichtungen wie `UP` / `LEFT` (an eine Kante schnappen) oder diagonale Richtungen wie `UL` / `DR` (an eine Ecke schnappen) |
| `buff` | `float` | `0.5` | Rand. Die tatsächliche Verschiebung subtrahiert `buff * direction`, sodass eine Nicht-Einheitsrichtung den Rand komponentenweise skaliert |

> **Gibt zurück**: `self`. Richtet den eigenen kritischen Punkt gemäß `direction` an `sign(direction) × (frame_x_radius, frame_y_radius)` aus – `to_edge` / `to_corner` (siehe [02-Positionierung](02-Positionierung.md)) sind zwei Wrapper darüber.

#### Beispiel: `align_on_border` an einer Kante und einer Ecke einrasten

Das rote Quadrat rastet an der oberen Kante ein, das blaue an der unteren rechten Ecke, beide mit einem Rand von 0,4.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        a = Square(color=RED, side_length=0.9)   # das Quadrat an der oberen Kante
        b = Square(color=BLUE, side_length=0.9)   # das Quadrat an der unteren rechten Ecke
        a.align_on_border(UP, buff=0.4)   # der kritische Punkt rastet an der oberen Grenze ein, Rand 0,4
        b.align_on_border(DR, buff=0.4)   # der kritische Punkt rastet an der unteren rechten Ecke ein
        self.add(a, b)   # zur Szene hinzufügen
        win.play(FadeIn(a), FadeIn(b), run_time=1.2)   # beide Quadrate einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zwei gleich große Quadrate rasten jeweils an ihrer eigenen Stelle ein – beim roten Quadrat verschiebt `direction=UP` den Mittelpunkt seiner oberen Kante auf 0,4 innerhalb der oberen Frame-Grenze; beim blauen Quadrat rastet `direction=DR` seine untere rechte Ecke an der Begrenzung in Richtung unten rechts ein. Genau das machen `to_edge` / `to_corner` im Hintergrund, nur wird die Richtung hier in einem Zug angegeben, statt auf zwei Methoden aufgeteilt zu werden.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> Hinweis: Die Implementierungsdetails von `buff * direction` bedeuten, dass ein Nicht-Einheitsvektor (etwa `UP * 2`) den Rand verdoppelt; wenn Sie den Richtungsvektor nur wegen seines Vorzeichens verwenden, denken Sie daran, ihn zu normalisieren. Im Alltag ist es weniger umständlich, direkt `to_edge` / `to_corner` zu verwenden.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | Zielkoordinate (Absolutwert, kein Delta) |
| `dim` | `int` | — | **nur** `0`=x, `1`=y, `2`=z (nur bei `set_coord`) |
| `direction` | Vektor | `ORIGIN` | Welcher kritische Punkt auf diese Koordinate zielt: standardmäßig die Mitte; `LEFT` bedeutet „die x-Koordinate der linken Kante auf diesen Wert setzen“ |

> **Gibt zurück**: `self`. `set_x` / `set_y` / `set_z` sind `set_coord` mit festem `dim`. Nur eine Achse ändert sich, die andere bleibt stehen; praktisch zusammen mit `get_x` beim Schreiben von updater-Funktionen.

#### Beispiel: Koordinaten Achse für Achse mit `set_x` / `set_y` / `set_coord` setzen

In drei Schritten setzt das Quadrat x auf -3 und y auf 1,5, verwendet dann `set_coord`, um x auf 2,5 zu setzen; schließlich berücksichtigt `direction=LEFT` nur die linke Kante, und die z-Änderung wird in der Konsole ausgegeben.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # blaues Quadrat
        self.add(sq)   # zur Szene hinzufügen
        win.play(sq.animate.set_x(-3.0), run_time=1.0)   # set_x: x auf -3 gesetzt, y unverändert
        win.play(sq.animate.set_y(1.5), run_time=1.0)   # set_y: y auf 1.5 gesetzt, x unverändert
        win.play(sq.animate.set_coord(2.5, 0), run_time=1.0)   # set_coord: dim=0, d. h. x auf 2.5 gesetzt
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: x der linken Kante auf 0 setzen (die Mitte bleibt bei 0.6 stehen)
        sq.set_z(0.5)   # set_z: z-Koordinate ändern, in einem 2D-Frame unsichtbar
        print("get_z =", sq.get_z())   # prüfen, ob z wirklich 0.5 geworden ist
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Bei einem blauen Quadrat werden die Koordinaten in drei Schritten „gesetzt“ – `set_x(-3)` verschiebt nur x, `set_y(1.5)` nur y, `set_coord(2.5, 0)` entspricht `set_x(2.5)`; anschließend ändert `set_x(0.0, direction=LEFT)` die Ausrichtung so, dass die x-Koordinate der **linken Kante** auf 0 zielt, sodass die Mitte des Quadrats bei 0,6 statt bei 0 stehen bleibt. Schließlich ändert `set_z(0.5)` die z-Achse – in einem 2D-Frame unsichtbar –, und die Konsole gibt `get_z` aus, um zu prüfen, ob es wirklich wirksam geworden ist.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> Hinweis: Dies sind **absolute Koordinaten** (`set_x(2)` = x wird 2); verwechseln Sie sie nicht mit der relativen Verschiebung von `shift`. Mit `direction` können Sie nach Kante/Ecke ausrichten, praktisch für Layouts wie „die linke Kante auf die Hilfslinie setzen“; ohne Angabe wird die Mitte verwendet.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `direction` | Vektor | `RIGHT` | Anordnungsrichtung. **Akzeptiert** `RIGHT` (eine Zeile), `DOWN` (eine Spalte) und so weiter |
| `buff` | `float` | `0.25` | Abstand zwischen benachbarten Elementen |
| `center` | `bool` | `True` | ob die gesamte Gruppe anschließend zum Ursprung verschoben wird; `False` übergeben, um die Position zu behalten |
| `**kwargs` | `Any` | — | wird an jedes `next_to` weitergegeben (z. B. `aligned_edge=`) |

> **Gibt zurück**: `self`. Jedes Kind wird der Reihe nach per `next_to` am vorherigen ausgerichtet; die erste Wahl für Massenlayouts.

#### Beispiel: `arrange` in einer Zeile und einer Spalte sowie `center`

Drei Quadrate reihen sich zunächst in einer zentrierten Zeile auf, animieren dann in eine Spalte (Abstand 0,6) und werden schließlich mit `center=False` an Ort und Stelle wieder zu einer Zeile angeordnet.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # drei Quadrate
        row.arrange(RIGHT, buff=0.35)   # Standard center=True: das Ganze zentrieren
        self.add(row)   # zur Szene hinzufügen
        win.play(FadeIn(row), run_time=1.0)   # die Zeile einblenden
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=1.2)   # in eine Spalte ändern, Abstand 0,6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=1.2)   # center=False: nicht erneut zentrieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Drei Quadrate reihen sich zunächst mit den Standardparametern in einer Zeile auf (`center=True`, die Zeile wandert in die Mitte des Frames); dann wird `arrange(DOWN, buff=0.6)` abgespielt, und die drei Quadrate bewegen sich aufeinander zu, während sie sich in eine Spalte verwandeln; schließlich ordnet `arrange(RIGHT, buff=1.0, center=False)` sie wieder zu einer Zeile an – beachten Sie, dass die Zeile mit `center=False` **nicht** erneut zentriert wird, sondern sich an Ort und Stelle ausbreitet und dort bleibt, wo die Spalte war.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> Hinweis: `arrange` legt immer in der **aktuellen** Reihenfolge der Kinder aus – um die Reihenfolge festzulegen, zuerst `sort` verwenden oder sie schon beim Erzeugen anordnen (siehe [11b-Sonstige-APIs](11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich.md)). `**kwargs` wird an das `next_to` jedes benachbarten Paars weitergegeben, sodass `aligned_edge=DOWN` und Ähnliches die gesamte Zeile an der Unterkante ausrichten kann.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` oder `None` | `None` | Anzahl der Zeilen / Spalten; geben Sie nur eines an, wird das andere automatisch ergänzt, geben Sie keines an, wird ein nahezu quadratisches Raster abgeleitet; löst `ValueError` aus, wenn `rows*cols` nicht alle Elemente aufnehmen kann |
| `buff` | `float` oder `(row, col)`-Tupel | `0.25` | Zellenabstand; die Tupelform gibt Zeilen- und Spaltenabstand getrennt an |
| `cell_alignment` | Vektor | `ORIGIN` | Ausrichtung eines Elements innerhalb seiner Zelle |
| `row_alignments` | `str` oder `None` | `None` | Ausrichtung pro Zeile: `"u"` oben / `"c"` Mitte / `"d"` unten |
| `col_alignments` | `str` oder `None` | `None` | Ausrichtung pro Spalte: `"l"` links / `"c"` Mitte / `"r"` rechts |
| `row_heights` | iterable oder `None` | `None` | Höhe pro Zeile; `None` verwendet die höchste in dieser Zeile |
| `col_widths` | iterable oder `None` | `None` | Breite pro Spalte; `None` verwendet die breiteste in dieser Spalte |
| `flow_order` | `str` | `"rd"` | Füllreihenfolge. **Akzeptiert** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=rechts, l=links, d=unten, u=oben) |

> **Gibt zurück**: `self`. Die Kinder werden gemäß der „Füllreihenfolge“ nacheinander in die Rasterzellen gesetzt; die Farbreihenfolge ist die Füllreihenfolge.

#### Beispiel: `arrange_in_grid`-Raster und `flow_order`

Sechs verschiedenfarbige Quadrate ordnen sich zunächst zu 2×3 an (Zeilenabstand 0,4, Spaltenabstand 0,8), dann animieren sie zu 3×2, spaltenweise gefüllt – wo welche Farbe landet, ist der Effekt von `flow_order`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # sechs Farben = die Füllreihenfolge
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # sechs Quadrate
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 Zeilen, 3 Spalten, Zeilenabstand 0,4, Spaltenabstand 0,8
        self.add(cells)   # zur Szene hinzufügen
        win.play(FadeIn(cells), run_time=1.2)   # das Raster einblenden: Rot, Orange, Gelb in der ersten Zeile
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=1.3)   # 3 Zeilen, 2 Spalten, spaltenweise füllen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Sechs farbige Quadrate gelangen in der Reihenfolge „Rot, Orange, Gelb, Grün, Blau, Violett“ in die Gruppe; das erste `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` füllt zeilenweise mit dem Standardwert `flow_order="rd"` – Rot, Orange, Gelb in der ersten Zeile; das zweite animiert zu `rows=3, cols=2, flow_order="dr"`, spaltenweise und nach unten, sodass Rot und Grün eine Spalte bilden, Orange und Blau eine weitere, Gelb und Violett eine weitere. Um die Füllreihenfolge zu prüfen, ist es am klarsten, zu beobachten, wo jede Farbe landet.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> Hinweis:
>
> - `rows*cols` muss alle Kinder aufnehmen, sonst wird sofort `ValueError` ausgelöst.
> - Wenn Elemente unterschiedlich groß sind, mit `row_heights` / `col_widths` oder `cell_alignment` feinjustieren, andernfalls werden die Zellen nach dem größten Element bemessen.
> - Wenn `buff` ein Tupel ist, lautet es „(Zeilenabstand, Spaltenabstand)“; verwechseln Sie es nicht mit `(col, row)`.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Ziel, das umschlossen / auf das Bezug genommen wird |
| `dim_to_match` | `int` | `0` | welche Dimension angepasst wird: `0` Breite, `1` Höhe, `2` Tiefe |
| `stretch` | `bool` | `False` | `False` skaliert einheitlich zur Anpassung; `True` streckt Breite und Höhe unabhängig voneinander (verzerrt) |
| `buff` | `float` | `0.25` | Umschließungsrand (nur `surround`) |

> **Gibt zurück**: `self`. `surround` lässt das eigene Objekt das Ziel umschließen (gleiche Mitte, entlang `dim_to_match` auf Zielgröße plus Rand bemessen); `replace` macht das eigene Objekt gleich groß und mittig wie das Ziel (oft als Hintergrundplatte verwendet).

#### Beispiel: mit `surround` einen Rahmen und mit `replace` eine Hintergrundplatte erzeugen

Ein Textstück wird zunächst mit `surround` von einem roten Rahmen umschlossen, dann wird ein blaues Quadrat mit `replace` zu einer gleich großen durchscheinenden Hintergrundplatte gestreckt.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        txt = Text("target", font_size=36, color=YELLOW)   # der umschlossene Text
        self.add(txt)   # zur Szene hinzufügen
        frame = Rectangle(color=RED)   # ein leeres Rechteck
        frame.surround(txt, buff=0.25)   # surround: den Text anhand der Breite umschließen, Rand 0,25
        self.add(frame)   # zur Szene hinzufügen
        win.play(FadeIn(frame), run_time=1.0)   # den Rahmen einblenden
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # ein kleines Quadrat
        panel.replace(txt, stretch=True)   # replace: gleiche Mitte, Breite und Höhe unabhängig voneinander an den Text angepasst
        self.add(panel)   # zur Szene hinzufügen
        win.play(FadeIn(panel), run_time=1.0)   # die Hintergrundplatte einblenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Nachdem der gelbe Text `target` auf dem Bildschirm erscheint, wird ein leeres rotes Rechteck durch `surround(txt, buff=0.25)` zu einem Rahmen, der den Text umschließt (Anpassung anhand der Breite, standardmäßig einheitliche Skalierung); anschließend werden bei einem kleinen blauen Quadrat durch `replace(txt, stretch=True)` Breite und Höhe **getrennt** gestreckt, um die Begrenzungsbox des Textes zu treffen, wobei die Mitten zusammenfallen, sodass es zu einer durchscheinenden Hintergrundplatte hinter dem Text wird. Beide Methoden „nehmen ein anderes Objekt als Lineal, um sich selbst zu vermessen“.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> Hinweis:
>
> - Mit `stretch=False` (dem Standardwert) ist die Skalierung einheitlich, daher ergibt `surround` bei einem breiten, flachen Text eine Box, die viel höher ist als der Text; für einen passgenauen Abschluss `stretch=True` verwenden (die Box verzerrt) oder mit `dim_to_match=0` plus `buff` nachjustieren.
> - `replace` hat kein `buff`; für eine etwas größere Hintergrundplatte zuerst `replace` und dann `stretch_to_fit_width(width + 2*buff)` verwenden.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start` | Punkt | — | Ziel-Startkoordinate |
| `end` | Punkt | — | Ziel-Endkoordinate |

> **Gibt zurück**: `self`. Intern führt die Methode ein Trio aus „anhand der Länge skalieren + um den eingeschlossenen Winkel drehen + verschieben“ aus, um eigenen Start und eigenes Ende **exakt** auf die beiden Punkte zu legen. Bei einem geschlossenen Pfad (start=end, etwa `Circle`) wird nur zu `start` verschoben und eine Warnung ausgegeben – es gibt keine Richtung, an die angepasst werden könnte.

#### Beispiel: beide Enden mit `put_start_and_end_on` fixieren

Die beiden Enden einer horizontalen Linie werden exakt auf zwei roten Punkten fixiert (Skalieren + Drehen + Verschieben in einem Aufruf).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # anfangs: eine horizontale Linie der Länge 4
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # Zielstart
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # Zielende
        self.add(line, p1, p2)   # zur Szene hinzufügen
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=1.3)   # skalieren + drehen + verschieben, um beide Enden auf den zwei Punkten zu fixieren
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Eine horizontale blaue Linie der Länge 4, mit zwei roten Punkten, die Zielstart und Zielende markieren. `put_start_and_end_on(p1, p2)` erledigt drei Dinge in einem Aufruf: einheitlich um „Ziellänge / aktuelle Länge“ skalieren, um den Start in die Zielrichtung drehen und dann so verschieben, dass der Start auf p1 landet – wenn die Animation endet, liegen die beiden Enden der Linie exakt auf den beiden roten Punkten.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> Hinweis: Die Reihenfolge ist „um den Start skalieren → um den Start drehen → verschieben“, was für **pfadartige** Objekte (`Line`, `Arrow`, `Arc`) am wirksamsten ist; ein geschlossener Pfad wie `Circle` hat `get_start()==get_end()`, daher wird nur verschoben und eine Warnung `put_start_and_end_on has been called on a closed loop` ausgegeben; zum Größenändern eines Kreises `scale` / `surround` verwenden.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | wird an das interne `to_edge` weitergegeben (z. B. `buff=`); `is_off_screen` akzeptiert keine Argumente |

> **Gibt zurück**: `shift_onto_screen` gibt `self` zurück, `is_off_screen` gibt `bool` zurück. Ersteres zieht nur **außerhalb des Frames** liegende Kanten zurück (bereits sichtbare Seiten bleiben unberührt); letzteres ist nur `True`, wenn das Objekt **vollständig** außerhalb des Frames liegt – jeder sichtbare Splitter zählt als `False`.

#### Beispiel: zurück auf den Bildschirm ziehen plus die Prüfung

Das Quadrat wird zunächst weit außerhalb des Frames verschoben (`is_off_screen=True`), `shift_onto_screen` zieht es hinter die linke Kante zurück, und das Prüfergebnis wird erneut ausgegeben.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=RED, side_length=1.2)   # rotes Quadrat
        sq.shift(LEFT * 12)   # weit außerhalb des Frames verschieben
        print("is_off_screen =", sq.is_off_screen())   # True: vollständig außerhalb des Frames
        self.add(sq)   # zur Szene hinzufügen
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=1.3)   # zurück auf den Bildschirm ziehen, Rand 0,5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das rote Quadrat wird zunächst durch `shift(LEFT * 12)` weit aus dem Frame geschleudert (an diesem Punkt wird `is_off_screen = True` ausgegeben und auf dem Bildschirm ist nichts sichtbar); das Abspielen von `shift_onto_screen(buff=0.5)` schiebt es zurück auf den Bildschirm – diese Methode bewegt nur die außerhalb der Grenzen liegenden Kanten, sodass das Quadrat mit einem Rand von 0,5 von der linken Kante entfernt stehen bleibt, statt in die Mitte zu springen; nachdem es zurückgeholt wurde, wird erneut `is_off_screen = False` ausgegeben.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> Hinweis:
>
> - `shift_onto_screen` ist keine Garantie für „zentriert“ oder „vollständig sichtbar“ – es zieht Kante für Kante **über Kantenmittelpunkte** zurück, sodass ein überdimensioniertes Objekt nach dem Zurückziehen möglicherweise immer noch mit allen vier Seiten außerhalb des Frames liegt.
> - `is_off_screen` basiert ebenfalls auf den vier Kanten der Begrenzungsbox.
> - Auch sie beziehen sich auf den Frame (`config`), nicht auf den Sucher der Kamera.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | Abstands-Multiplikator: `>1` spreizt, `<1` zieht zusammen |
| `**kwargs` | `Any` | — | wird an das interne `scale` weitergegeben (z. B. legt `about_point=` den Drehpunkt für die Spreizung fest) |

> **Gibt zurück**: `self`. Die Implementierung ist „die gesamte Gruppe um `factor` skalieren + jedes Kind um `1/factor` skalieren“: Die **Positionen** der Kinder werden hochskaliert, während sich ihre **Größen** aufheben, sodass sich nur der Abstand ändert, nicht die Größe.

#### Beispiel: `space_out_submobjects` zum Spreizen und Zusammenziehen

Drei fast aneinanderliegende Quadrate werden zunächst um den Faktor 1,8 gespreizt (Größe unverändert), dann um den Faktor 0,5 wieder zusammengezogen.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # drei Quadrate
        g.arrange(RIGHT, buff=0.05)   # fast aneinanderliegend
        self.add(g)   # zur Szene hinzufügen
        win.play(g.animate.space_out_submobjects(1.8), run_time=1.2)   # factor>1: nur der Abstand wird größer, die Quadrate wachsen nicht
        win.play(g.animate.space_out_submobjects(0.5), run_time=1.2)   # factor<1: zusammenziehen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Drei blaue Quadrate nebeneinander spielen zunächst `space_out_submobjects(1.8)` ab – mit dem Zentrum der gesamten Gruppe als Drehpunkt werden die **Positionen** der Kinder um den Faktor 1,8 hochskaliert, während sich ihre **Größen** exakt aufheben, sodass sich die Quadrate auseinanderbewegen, ohne zu wachsen; anschließend zieht `factor=0.5` sie wieder zusammen. Um eine Ecke als Drehpunkt für die Spreizung zu verwenden, übergeben Sie `about_point=`, das an das interne `scale` weitergegeben wird.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> Hinweis: Die Implementierung skaliert zuerst die gesamte Gruppe hoch und dann jedes Kind wieder herunter, sodass das **relative Layout** zwischen den Kindern einheitlich um `factor` skaliert wird – das Spreizen einer Zeile skaliert auch die Spaltenrichtung hoch; außerdem hebt sich die Skalierung des Kindes nur auf, wenn beide Skalierungen denselben Drehpunkt verwenden, achten Sie also auf das Ergebnis, wenn Sie andere Skalierungsargumente als `about_point` hinzufügen.

---

Siehe auch: [Positionierung](02-Positionierung.md) · [Skalierung, Rotation und Streckung](04-Skalieren-Rotation-und-Strecken.md)
