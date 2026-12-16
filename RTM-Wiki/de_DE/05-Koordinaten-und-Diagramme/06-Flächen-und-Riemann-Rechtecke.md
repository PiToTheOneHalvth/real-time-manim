# Flächen und Riemann-Rechtecke

Dieser Abschnitt behandelt die Fläche unter einer Kurve und die Integralapproximation:

- `get_area` erzeugt die gefüllte Fläche von der Kurve zur x-Achse (oder zu einer anderen Kurve);
- `get_riemann_rectangles` erzeugt die Rechteckgruppe der Riemann-Summe (Abtastung links / rechts / Mitte).

Tangenten und Ableitungen finden sich in [Ableitungen, Stammfunktionen und Tangenten](05c-Ableitungen-Stammfunktionen-und-Tangenten.md).

> Hinweis:
>
> - beide Methoden setzen voraus, dass `graph` der Rückgabewert von `ax.plot` ist; intern lesen sie dessen Abtastfunktion und `t_min` / `t_max`.
> - das Vorzeichen der Fläche wird automatisch berücksichtigt — wenn die Kurve unterhalb der x-Achse liegt, invertiert `get_riemann_rectangles` die Farbe, um negative Fläche anzuzeigen.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

Es gibt ein `Polygon` zurück, das die Fläche unter der Kurve innerhalb von `x_range` (oder die Fläche zwischen zwei Kurven) darstellt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | die Zielkurve |
| `x_range` | `tuple[float, float] \| None` | `None` → der volle Bereich der Kurve | das x-Intervall der Fläche |
| `color` | einzelne Farbe / Farbfolge | `(BLUE, GREEN)` | eine Liste erzeugt einen Verlauf entlang der x-Achse |
| `opacity` | `float` | `0.3` | Deckkraft der Füllung |
| `bounded_graph` | `ParametricFunction \| None` | `None` | obere Begrenzungskurve; sobald angegeben, liegt die Fläche **zwischen** den beiden Kurven |
| `**kwargs` | — | — | wird an `Polygon` weitergegeben |

#### Beispiel: Fläche unter einer Kurve mit `get_area`

Auf der Parabel `0.5x²-0.5` werden nacheinander zwei Arten von Fläche gezeigt:

- zuerst die grüne Verlaufsfläche von `[0,2]` bis zur x-Achse;
- nach deren Entfernen wird die Gerade `y=3` hinzugefügt und die Fläche zwischen zwei Kurven über `bounded_graph` demonstriert.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel aus

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # Koordinatensystem mit Skalenbeschriftung
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # die Parabel
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung zur Parameterübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen gemeinsam
        win.play(Create(quad), run_time=1.3)   # zeichnet die Parabel

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": die Fläche von unter der Kurve bis zur x-Achse
                           color=(GREEN_B, GREEN_D), opacity=1)   # Parameter "color"/"opacity": einzelne Farbe, Verlaufsliste und Deckkraft
        win.play(FadeIn(area), run_time=1.2)   # die grüne Verlaufsfläche blendet ein
        win.play(FadeOut(area), run_time=0.8)   # entfernt sie, um Platz für die Demo zwischen zwei Kurven zu schaffen

        bound = ax.plot(lambda x: 3, color=RED)   # die zweite Kurve y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" plus "bounded_graph": die Fläche zwischen den beiden Kurven
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.9)   # zeichnet die obere Begrenzungsgerade
        win.play(FadeIn(area2), run_time=1.2)   # die Fläche zwischen den beiden Geraden blendet ein
        win.play(Wait(1.6))   # wartet 0,1.6 s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut:

- der erste `get_area` erhält kein `bounded_graph`, sodass die Fläche zwischen der Kurve und der x-Achse liegt; das Übergeben einer Farbliste `color=(GREEN_B, GREEN_D)` erzeugt einen Verlauf entlang der x-Achse, und `opacity=1` macht sie deckend.
- beim zweiten wird zuerst die obere Begrenzung `y=3` gezeichnet, dann schaltet `bounded_graph=bound` den Integrationsbereich auf zwischen die beiden Kurven um (die Kurve unten, die Gerade oben), und `opacity=0.6` bewahrt eine leichte Transparenz.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> Hinweis:
>
> - `bounded_graph` muss **oberhalb** von `graph` liegen, sonst ist die Fläche negativ und die Richtung kehrt sich um.
> - `get_area` gibt ein `Polygon` zurück, das sich in `FadeIn` / `Transform`-Animationen einbinden lässt.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

Es erzeugt die Rechteckgruppe der Riemann-Summe (eine `VGroup`), die durch `dx` in Zellen unterteilt wird und deren Höhen durch Abtastung gemäß `input_sample_type` festgelegt werden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | die approximierte Kurve |
| `x_range` | `Sequence[float] \| None` | `None` → der volle Bereich der Kurve | das Intervall, über das die Rechtecke verteilt werden |
| `dx` | `float` | `0.1` | Rechteckbreite (Dateneinheiten) |
| `input_sample_type` | `str` | `"left"` | Abtastpunkt: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | Konturbreite der Rechtecke |
| `stroke_color` | `ParsableManimColor` | `BLACK` | Konturfarbe |
| `fill_opacity` | `float` | `1` | Deckkraft der Füllung |
| `color` | Farbe / Farbfolge | `(BLUE, GREEN)` | einzelne Farbe oder Verlauf (nach Position interpoliert) |
| `show_signed_area` | `bool` | `True` | invertiert die Farbe, um negative Fläche anzuzeigen, wenn die Kurve unterhalb der x-Achse liegt |
| `bounded_graph` | `ParametricFunction \| None` | `None` | Riemann-Rechtecke zwischen zwei Kurven |
| `blend` | `bool` | `False` | ob benachbarte Rechtecke ihre Farben vermischen |
| `width_scale_factor` | `float` | `1.001` | Feineinstellungsfaktor für die Rechteckbreite (beseitigt Nähte an der Kontur) |

#### Beispiel: Riemann-Summen-Approximation mit `get_riemann_rectangles`

Für dieselbe Parabel werden zwei Varianten von Rechtecken gezeichnet:

- `dx=0.25` mit Abtastung am linken Rand (gelb, negative Fläche automatisch farbinvertiert);
- nach deren Entfernen `dx=0.5` mit Abtastung in der Mitte + einem Verlauf `(BLUE, GREEN)`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel aus

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # Koordinatensystem mit Skalenbeschriftung
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # die approximierte Parabel
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung zur Parameterübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen gemeinsam
        win.play(Create(quad), run_time=1.3)   # zeichnet die Parabel

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": die Rechteckgruppe der Riemann-Summe
                                          dx=0.25,   # Parameter "dx": Rechteckbreite
                                          input_sample_type="left",   # Parameter "input_sample_type": Abtastung am linken Rand
                                          color=YELLOW)   # Parameter "color": einfarbige Füllung (negative Fläche automatisch farbinvertiert)
        win.play(FadeIn(rects), run_time=1.2)   # die Rechtecke mit Abtastung am linken Rand blenden ein
        win.play(FadeOut(rects), run_time=0.8)   # entfernt sie und wechselt zur Abtastung in der Mitte

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # breiter, also weniger Rechtecke
                                           input_sample_type="center",   # Abtastung in der Mitte
                                           color=(BLUE, GREEN))   # mehrfarbige Liste: ein Verlauf wird automatisch erzeugt
        win.play(FadeIn(rects2), run_time=1.2)   # die Rechtecke mit Mittelabtastung + Verlauf blenden ein
        win.play(Wait(1.6))   # wartet 0,1.6 s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut:

- `dx=0.25` schneidet 20 Rechtecke über `[-2.5, 2.5]`; Abtastung am linken Rand bedeutet, dass die Höhe der Funktionswert am **linken Ende** jedes kleinen Intervalls ist — die Höhen sind negativ, wo die Kurve unterhalb der x-Achse liegt, und `show_signed_area=True` invertiert ihre Farbe automatisch (blau-grün).
- die zweite Variante hat `dx=0.5`, also die halbe Anzahl, und `input_sample_type="center"` nimmt den Mittelpunkt (eine bessere Approximation); `color=(BLUE, GREEN)` lässt die Rechteckfarben je nach Position von Blau nach Grün verlaufen.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> Hinweis:
>
> - je kleiner `dx` ist, desto besser die Approximation, aber je mehr Rechtecke es gibt, desto langsamer ist es.
> - `input_sample_type` muss vollständig als `"left"` / `"right"` / `"center"` geschrieben werden; Abkürzungen werden nicht akzeptiert.
> - die invertierte negative Fläche wird über `show_signed_area` gesteuert.

---

Siehe auch: [Funktionsgraphen](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md) · [Plot-Beschriftungen und Hilfslinien](05b-Kurvenbeschriftungen-und-Hilfslinien.md) · [Ableitungen, Stammfunktionen und Tangenten](05c-Ableitungen-Stammfunktionen-und-Tangenten.md)
