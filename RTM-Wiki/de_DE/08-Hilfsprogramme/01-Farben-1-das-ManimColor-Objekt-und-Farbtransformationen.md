# Farben (1): das ManimColor-Objekt und Farbtransformationen

`ManimColor` ist Manims einheitliches Farbobjekt; nahezu jeder `color=`- / `fill_color=`-Parameter nimmt es direkt entgegen. Es ist recht tolerant gegenüber der Schreibweise einer Farbe: Farbnamen-Strings, Hex, Ganzzahlen und Tupel funktionieren alle.

Es lebt in `utils/color/core.py` und alles ist über `from manim import ...` verfügbar. Für handgeschriebene Farben sollten Sie die vordefinierten Konstanten (`RED`, `BLUE_C`, …) bevorzugen und nur dann direkt damit arbeiten, wenn Sie Berechnungen, Verläufe oder programmatische Erzeugung benötigen.

Alle drei Beispiele auf dieser Seite wurden in RTM gerendert (RTM hat kein eigenes Farbmodul; Farben laufen zusammen mit Vektorgeometrie über das generische Rendering mit).

## Parameter

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

Intern sind es vier 0-1-Floats `[r, g, b, a]`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | erforderlich (`None` = reines Schwarz) | Was übergeben werden kann, steht in der Tabelle unten: ein `ManimColor` selbst, ein vordefinierter Farbnamen-String, ein Hex-String, ein int, ein int/float-Tupel… |
| `alpha` | `float` | `1.0` | Deckkraft 0-1; wenn `value` bereits einen 8-stelligen Hex oder ein 4-Tupel enthält, ist alpha darin enthalten — **ein erneut übergebenes `alpha` überschreibt es** |

> **Rückgabe**: eine `ManimColor`-Instanz.

**Unterstützte `value`-Formen (`ParsableManimColor`)**:

| Form | Beispiel | Beschreibung |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | verwendet den internen Wert direkt wieder |
| vordefinierter Farbnamen-String | `"RED"`, `"blue_e"` | Groß-/Kleinschreibung egal; ein unbekannter Name wirft `ValueError` |
| Hex-String | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | 3-/4-stellige Formen werden automatisch erweitert; die letzten beiden von 8 Stellen sind alpha |
| int | `0xFF8800`, `16744448` | wird als `0xRRGGBB` interpretiert |
| int-Tupel/-Array | `(255, 0, 0)`, `np.array([255,0,0])` | wird als 0-255 interpretiert |
| float-Tupel/-Array | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | wird als 0-1 interpretiert; ein 4-Tupel enthält alpha |
| Objekt mit `get_hex()` | — | ruft es auf und parst das Ergebnis dann als Hex |

**Statische / Klassenmethoden zum Erzeugen**:

| Signatur | Bedeutung |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | eine Farbe → ein `ManimColor`; eine Sequenz → `list` (**ein Tupel wird als Sequenz behandelt** und elementweise geparst) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | aus einem 3-elementigen RGB erzeugen (int oder float automatisch erkannt) |
| `ManimColor.from_rgba(rgba)` | aus einem 4-elementigen RGBA erzeugen |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | aus `"#XXXXXX"` erzeugen |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | aus `[h, s, v]` erzeugen (jeweils 0-1); RTM-getestet: **ein Tupel übergeben** — eine `list` wird fälschlich als int-RGB-Array geparst und ergibt eine falsche Farbe |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | aus `[h, l, s]` erzeugen (jeweils 0-1) |

#### Beispiel: fünf `value`-Formen und `to_hex`

Fünf Blöcke in einer Reihe, jeder mit einer anderen `value`-Form erzeugt; über jedem Block steht die Quellform und darunter die Ausgabe von `to_hex()`. Der letzte Block demonstriert außerdem den transparenten Effekt des `alpha`-Parameters.

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, YELLOW, WHITE, \
    GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=0.5)   #den Titel schreiben

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   #Hex-String / 0-255-int-Tupel / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   #vordefinierter Farbname / Farbname + "alpha"-Parameter
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   #wie jede Farbe im Quelltext geschrieben wird
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   #fünf Farbblöcke, mit Deckkraft 0.9 gefüllt
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   #von links nach rechts in einer Reihe anordnen
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   #über jedem Block: wie der Wert geschrieben wird
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   #unter jedem Block: das Ergebnis von to_hex()
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   #Hinweis, dass die untere Reihe von to_hex stammt
        self.add(sw, src, hx, hint)   #die Blöcke, beide Label-Reihen und den Hinweis zur Szene hinzufügen
        win.play(FadeIn(sw), run_time=0.6)   #die ganze Blockreihe wird eingeblendet
        win.play(FadeIn(src), FadeIn(hx), run_time=0.6)   #Quellform- und Hex-Ergebnis-Reihe werden eingeblendet
        win.play(Wait(0.6))   #0.6s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: fünf Blöcke werden aus einem Hex-String, einem `0-255`-int-Tupel, einem int, einem Farbnamen-String und einem Farbnamen + `alpha=0.4` erzeugt und in einer Reihe angeordnet.

Die obere Reihe zeigt, wie jeder Block im Quelltext geschrieben wird; die untere Reihe ist das von `to_hex()` zurückgegebene `#RRGGBB` — die beiden Darstellungen derselben Farbe stehen genau untereinander.

Der letzte Block wirkt auf dem schwarzen Hintergrund wegen `alpha=0.4` sichtbar dunkler — der Beweis, dass die Deckkraft gewirkt hat.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> Hinweis:
>
> - Der `alpha`-Parameter kollidiert mit einem alpha innerhalb von `value`: in `ManimColor("#FF880080")` ist die `80` bereits alpha, ein zusätzliches `alpha=0.9` überschreibt es also.
> - Farbnamen sind unabhängig von der Groß-/Kleinschreibung (`"RED"`, `"blue_e"` funktionieren beide); ein falscher Name wirft direkt `ValueError`.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

Gibt `"#RRGGBB"` in Großbuchstaben aus; die gebräuchlichste Konvertierung beim Ausgeben / Schreiben von configs / Logging. **Gibt** `str` **zurück**. Seine visuelle Wirkung ist in das vorherige Beispiel eingeflossen — die Reihe unter jedem Block ist seine Ausgabe.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` gibt das 6-stellige `#RRGGBB` aus; `True` gibt das 8-stellige `#RRGGBBAA` aus |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` interpoliert in Richtung `BLACK` für eine tiefere Farbe; `lighter` interpoliert in Richtung `WHITE` für eine hellere Farbe (vollständig symmetrische Verwendung). **Gibt ein neues Objekt zurück, lässt das Original unverändert**, wobei die Deckkraft erhalten bleibt. Der einfachste Weg, Schattierungen innerhalb eines Farbtons zu erzeugen (Kopfzeilen / Zellen / Schatten).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = unverändert, 1 = reines Schwarz; `lighter`: 0 = unverändert, 1 = reines Weiß. Jeder Float 0-1 funktioniert |

> **Rückgabe**: ein neues `ManimColor` (das Original bleibt unberührt).

#### Beispiel: Schattierungen innerhalb eines Farbtons

Ausgehend von `RED` zwei Stufen heller und zwei Stufen dunkler, mit dem Original in der Mitte — der Verlauf in Richtung Weiß / in Richtung Schwarz ist auf einen Blick erkennbar.

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, YELLOW, GREY_B, \
    UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=0.5)   #den Titel schreiben

        base = ManimColor("RED")   #Basisfarbe: vordefinierter Name "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   #zwei Stufen in Richtung Weiß + Original
                base.darker(0.3), base.darker(0.6)]   #zwei Stufen in Richtung Schwarz
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   #woher jeder Block stammt
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   #fünf Farbblöcke
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   #von links nach rechts in einer Reihe anordnen
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   #den blend-Aufruf über jedem Block beschriften
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   #"gibt ein neues Objekt zurück" betonen
        self.add(sw, src, note)   #die Blöcke, Labels und den Hinweis zur Szene hinzufügen
        win.play(FadeIn(sw), run_time=0.6)   #die ganze Blockreihe wird eingeblendet
        win.play(FadeIn(src), FadeIn(note), run_time=0.6)   #Labels und Hinweis werden eingeblendet
        win.play(Wait(0.6))   #0.6s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: mit `ManimColor("RED")` als Basis sind die beiden linken Blöcke `lighter(0.6)` / `lighter(0.3)` (weiter links liegt näher an zartem Rosa), die Mitte ist das Original selbst und die beiden rechten Blöcke sind `darker(0.3)` / `darker(0.6)` (weiter rechts liegt näher an dunklem Rot). Der mittlere Block bleibt reines Rot, was zeigt, dass diese Methoden **ein neues Objekt zurückgeben** und `base` selbst nie verändern.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> Hinweis:
>
> - Ein `blend` über 1 oder unter 0 wirft keinen Fehler, wird aber auf die Endpunktwirkungen von 0/1 begrenzt.
> - `darker` / `lighter` berühren nur die Farbe, nicht die Deckkraft: eine Farbe mit alpha ändert weiterhin den Farbton, ihre Deckkraft bleibt unverändert.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

Expandiert eine Liste von Referenzfarben gleichmäßig zu `length_of_output` Farben (lineare Interpolation zwischen benachbarten Stützstellen); verwenden Sie es für Hitzebalken, Farbskalen und zum Einfärben eines `VGroup` Element für Element. **Gibt** `list[ManimColor]` **zurück**.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | erforderlich | Referenzfarben (≥1; eine einzelne wird repliziert, um die Ausgabe zu füllen); jede parsbare Farbe funktioniert |
| `length_of_output` | `int` | erforderlich | Anzahl der Ausgabefarben (`0` liefert eine leere Liste); jede nicht-negative Ganzzahl funktioniert |

#### Beispiel: gleiche Referenzfarben, zwei `length_of_output`

Drei Referenzfarben `RED → YELLOW → BLUE` werden zu zwei Verläufen mit 6 und 14 Farben expandiert; nur die Anzahl unterscheidet sich.

```python
from real_time_manim import Scene, Square, Text, VGroup, color_gradient, RED, YELLOW, \
    BLUE, GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=0.5)   #den Titel schreiben

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   #drei Referenzfarben zu 6 expandieren
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   #6 große Farbblöcke
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   #zu einem dicken Verlauf anordnen
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   #den Aufruf über dem dicken Verlauf beschriften

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   #gleiche Referenzfarben zu 14 expandiert
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   #14 kleine Farbblöcke
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   #zu einem dünnen Verlauf anordnen
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   #den Aufruf über dem dünnen Verlauf beschriften
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   #die beiden Reihen unterscheiden sich nur in der Anzahl
        self.add(sq6, lab6, sq14, lab14, note)   #beide Verläufe und den Hinweis zur Szene hinzufügen
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=0.6)   #zuerst der dicke Verlauf
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=0.6)   #dann der dünne Verlauf und der Hinweis
        win.play(Wait(0.6))   #0.6s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: dieselben Referenzfarben `[RED, YELLOW, BLUE]` durchlaufen zweimal `color_gradient` — eine 6-Zellen-Reihe oben und eine 14-Zellen-Reihe unten, beide verlaufen von Rot über Gelb nach Blau. Die Referenzfarben bleiben unverändert und nur `length_of_output` variiert, sodass sich einzig die Abtastdichte ändert: mehr Zellen bedeuten feinere Farbstufen, für einen Hitzebalken wählen Sie also eine so große Zahl, wie Sie es glatt haben möchten.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> Hinweis: `color_gradient` ist eine **Funktion auf Modulebene** (`from manim import color_gradient`); die gleichnamige Methode `ManimColor.gradient(...)` wirft direkt `NotImplementedError` — nicht verwechseln.

Nicht demonstriert: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — alle sechs sind Konstruktions-Abkürzungen, deren Farben bit-identisch zum direkten Aufruf von `ManimColor(...)` sind (Beispiel 1 deckt das Endergebnis bereits ab), ein separater Clip trägt also keine zusätzliche Information.

`to_hex(with_alpha=True)` gibt lediglich zwei zusätzliche alpha-Stellen aus und hat ebenfalls keine eigenständige visuelle Darstellung; ob `alpha` oder ein 8-stelliger Hex gewinnt, ist nur an den Zahlen sichtbar, und der transparente Block in Beispiel 1 liefert bereits die visuelle Schlussfolgerung.

---

Siehe auch: [Colors Advanced](01b-Farben-2-Interpolation-und-Werkzeuge-auf-Modulebene.md) | [Rate Functions](02-Rate-Funktionen.md)
