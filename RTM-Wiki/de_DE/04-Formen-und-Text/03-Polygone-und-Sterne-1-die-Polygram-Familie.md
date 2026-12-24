# Polygone und Sterne (1): die Polygram-Familie

Die Klassen in diesem Abschnitt sind in `mobject/geometry/polygram.py` definiert und erben alle von `Polygram` → `VMobject`: frei gezeichnete Polygone, regelmäßige Polygone, Sterne und die universelle Methode zum Abrunden von Ecken.

`Polygram` / `Polygon` / `Triangle` verwenden den nativen Pfad. `Star(Polygon)` (`polygram.py:465`) ist ebenfalls ein Polygon und nutzt das **native** `_send_polygon` (`paint.py:1036`), mit einer eigenen Assertion in `tests/test_polygram_groups.py:195` („ein `Star` ist eine Gruppe aus 10 Eckpunkten“), also kein „generischer Bezier-Fallback“ mehr; `RegularPolygram` / `RegularPolygon` / `round_corners` werden mit den Beispielen dieser Seite gerendert.

Die beiden Beispiele dieser Seite (`polygons` / `stars_round`) wurden am 2026-10-17 gerendert und (`frames>4.0` alle 0).

## Parameter

### Polygram, Polygon, RegularPolygon (in den Beispielen dieser Seite), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | erforderlich | (`Polygram`) **jedes Positionsargument = eine Gruppe von Eckpunkten**, und jede Gruppe ist selbst eine Liste von Punkten: `Polygram([p1, p2, p3, p4])` schreiben; werden einzelne Punkte direkt übergeben (`Polygram(p1, p2, ...)`), wird `IndexError` ausgelöst (verifiziert) |
| `color` | `ManimColor` | `BLUE` | Farbe (standardmäßig Blau; die Beispiele ändern sie alle explizit) |
| `*vertices` | `array-like...` | erforderlich | (`Polygon`) Koordinaten der Eckpunkte; nach dem Verbinden in der gegebenen Reihenfolge **schließt es automatisch**; `[x, y]` lässt z weg, das mit 0 aufgefüllt wird |
| `n` | `int` | `6` | (`RegularPolygon`) Anzahl der Seiten; **akzeptiert** eine ganze Zahl ≥3 |
| `radius` | `float` | `1` | (geerbt) Umkreisradius, gemeinsam genutzt von `RegularPolygon` / `Triangle` |
| `start_angle` | `float \| None` | `None` | (geerbt) Startwinkel; `None` wählt ihn je nach Form automatisch |

> **Rückgabe**: ein geschlossenes Polygon-Objekt. Häufige Methoden: `get_vertices()` liefert das Array aller Eckpunkte (Beispiel 2 nutzt es, um die Eckpunkt-Punkte zu platzieren); zu `round_corners(...)` siehe den zweiten Unterabschnitt. `Triangle` ≡ eine Spezialisierung von `RegularPolygon(n=3)`, die nur das Schreiben von `n` erspart.

#### Beispiel: eine verschränkte Fliege, ein unregelmäßiges Viereck, ein gleichseitiges Dreieck und ein wechselndes n

Die obere Reihe enthält drei Formen: `Polygram` verschränkt seine vier Eckpunkte bewusst als „oben links → unten rechts → oben rechts → unten links“, und seine Kanten **schneiden sich selbst** zu einer Fliege (die Reihenfolge entscheidet über die Form); `Polygon` nimmt vier Eckpunkte in der üblichen Reihenfolge für ein gefülltes Viereck; `Triangle()` ergibt ein gleichseitiges Dreieck. In der unteren Reihe wird bei `RegularPolygon` nur `n` geändert, und es wird ein Satz mit n=4 / 6 / 8 gezeichnet.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Polygram: eine Eckpunktgruppe = ein Positionsargument, eine verdrehte Reihenfolge kann sich selbst schneiden ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # Eckpunkte verschränkt "oben links → unten rechts → oben rechts → unten links"
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # die Fliege zeichnen + Beschriftung

        # —— Polygon: verbindet in Eckpunktreihenfolge, schließt und kann gefüllt werden ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # ein unregelmäßiges Viereck mit vier Eckpunkten
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # das Viereck zeichnen + Beschriftung

        # —— Triangle: ein gleichseitiges Dreieck (die Spezialisierung für n=3) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # gleichseitiges Dreieck
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # das Dreieck zeichnen + Beschriftung

        # —— RegularPolygon: die Form ändert sich, sobald sich n ändert ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # n=4 zeichnen
        win.play(Create(r6), run_time=1.0)   # n=6 zeichnen
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # n=8 zeichnen + Beschriftung
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die obere Reihe zeigt drei Formen nebeneinander.

- Oben links steht eine Fliegen-`Polygram` — „dieselben vier Punkte schneiden sich, sobald man die Reihenfolge ändert, in der sie geschrieben werden“.
- Das grüne `Polygon` in der Mitte verbindet vier Punkte in Reihenfolge, schließt sie und füllt sie.
- `Triangle()` oben rechts ergibt direkt ein gleichseitiges Dreieck.

Die drei regelmäßigen Vielecke in der unteren Reihe unterscheiden sich **nur in `n`** (4 violett / 6 orange / 8 blau) und zeigen direkt, dass „sich die Form ändert, sobald sich die Seitenzahl ändert“.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Eckpunktgruppe von `Polygram` **muss als Ganzes in ein einziges Positionsargument** gesteckt werden (eine Liste von Punktlisten); werden einzelne Punkte direkt übergeben, wird `IndexError` ausgelöst — `Polygon` ist die Klasse, die ein Positionsargument pro Eckpunkt nimmt.
> - Die Reihenfolge der Eckpunkte entscheidet darüber, wie die Kanten verbunden werden; die Punkte sollten also in der Reihenfolge angegeben werden, die die gewünschten Kanten ergibt.
> - `radius` ist standardmäßig 1, was sehr klein ist; beim Zusammensetzen sollte er bei Bedarf hochskaliert werden.

### RegularPolygram (in den Beispielen dieser Seite), Star (natives `_send_polygon`), Polygram.round_corners (in den Beispielen dieser Seite)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | erforderlich / `5` | Gesamtzahl der Eckpunkte (Ecken); **akzeptiert** eine ganze Zahl ≥3 |
| `density` | `int` | `2` | Verbindungsdichte — alle so und so viele Punkte eine Linie ziehen: `1` = regelmäßiges Vieleck, `2` = zweizackiger Stern / Pentagramm-Drahtgitter; bei `Star` gilt sie nur, wenn `inner_radius=None` |
| `radius` | `float` | `1` | (`RegularPolygram`) Umkreisradius |
| `outer_radius` | `float` | `1` | (`Star`) Radius der äußeren Eckpunkte |
| `inner_radius` | `float \| None` | `None` | (`Star`) Radius der inneren Eckpunkte; `None` leitet ihn aus `density` ab (für Standardproportionen `None` lassen) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | Startwinkel / Drehung; `Star` verwendet standardmäßig `TAU/4`, damit eine Spitze nach oben zeigt |
| `radius` | `float` | `0.5` | (`round_corners`) Eckenradius; **akzeptiert** 0 ~ die Hälfte der kürzesten Kante |
| `evenly_distribute_anchors` | `bool` | `False` | die Anker gleichmäßig verteilen; **nicht ändern** |
| `components_per_rounded_corner` | `int` | `2` | Anzahl der Segmente pro abgerundeter Ecke; **nicht ändern** |

> **Rückgabe**: ein Stern- bzw. abgerundetes Polygon-Objekt (`round_corners` gibt **sich selbst** zurück und ist verkettbar — das Beispiel ruft die Methode direkt am Ende der Konstruktionskette auf). `RegularPolygram` ist der gemeinsame Generator hinter `RegularPolygon` und `Star`; `get_vertices()` funktioniert auch bei diesen.

#### Beispiel: drei Sterne, dasselbe Trapez mit zwei Eckenradien und Eckpunkt-Punkte

Die obere Reihe enthält drei Sterne: ein goldenes Pentagramm mit manuell vorgegebenem Innenradius, das Pentagramm-**Drahtgitter** aus `RegularPolygram(density=2)` (mit eingebauten Kreuzungslinien) und einen siebenzackigen Stern, dessen `inner_radius=None` bleibt, damit `density=3` ihn ableitet. Die untere Reihe enthält ein Paar identischer Trapeze, bei denen nur der `round_corners`-Radius geändert wird (0,15 vs. 0,55), und das Sechseck ganz rechts platziert mit `get_vertices()` an jedem Eckpunkt einen gelben Punkt.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Erste Reihe: drei Sterne ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # ein Pentagramm mit manuell vorgegebenem Innenradius
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # das goldene Pentagramm zeichnen + Beschriftung

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # die Pentagramm-Basisklasse: jeden zweiten Punkt verbinden (Kreuzungslinien eingebaut)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # das Pentagramm-Drahtgitter zeichnen + Beschriftung

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # siebenzackiger Stern: inner_radius wird aus density abgeleitet
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # den siebenzackigen Stern zeichnen + Beschriftung

        # —— Zweite Reihe: identische Trapeze, die sich nur im Eckenradius unterscheiden ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # leichte Rundung
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # das leicht abgerundete Trapez zeichnen + Beschriftung

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # starke Rundung
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # das stark abgerundete Trapez zeichnen + Beschriftung

        # —— get_vertices(): jeden Eckpunkt markieren ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # ein leeres Sechseck
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # gelbe Punkte an den Eckpunkten platzieren
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # zuerst das Sechseck zeichnen
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # die gelben Eckpunkt-Punkte + Beschriftung
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die drei Sterne in der oberen Reihe zeigen jeweils eine Möglichkeit, die Größe festzulegen.

- Beim goldenen Stern wird `inner_radius=0.6` manuell vorgegeben (spitzere Zacken).
- Das türkisfarbene `RegularPolygram(5, density=2)` zeigt den Generator selbst (ein Drahtgitter, dessen fünf Kanten einander kreuzen).
- Der blaue Stern hat sieben Zacken und überlässt seinen Innenradius `density=3` zur Ableitung.

Die beiden Trapeze in der unteren Reihe haben **identische Formen** und unterscheiden sich nur im `round_corners`-Radius: 0,15 rundet nur leicht ab, 0,55 deutlich. Das Sechseck ganz rechts zeichnet zuerst die leere Form und platziert dann an jedem der sechs Eckpunkte, die `get_vertices()` liefert, einen gelben Punkt — eine Bestätigung von „Eckpunktzahl = 6“.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> Hinweis:
>
> - Mit `density=1` entartet `RegularPolygram` zu einem regelmäßigen Vieleck (dieselbe Form wie `RegularPolygon`).
> - Die `density` von `Star` wirkt nur, wenn `inner_radius=None` ist — sind beide angegeben, gewinnt `inner_radius`.
> - `round_corners` ist eine **verkettbare Methode** (sie gibt sich selbst zurück); ein Radius größer als die Hälfte der kürzesten Kante frisst die Kante vollständig auf und verformt die Figur, und das Beispiel-Trapez mit 1,8 Höhe und 0,55 ist bereits eine Demonstration nahe der Grenze.
> - Wenn `RegularPolygram` / `Star` mit `Create` gezeichnet werden, folgt die Kontur der Eckpunktreihenfolge, sodass ein sich kreuzender Stern einen „durchfädelnden“ Ablauf zeigt — das ist normal.

---

Siehe auch: [Rechtecke und spezielle Polygone](03b-Polygone-und-Sterne-2-Rechtecke-und-spezielle-Polygone.md) · [Boolesche Operationen](05-Boolesche-Operationen.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
