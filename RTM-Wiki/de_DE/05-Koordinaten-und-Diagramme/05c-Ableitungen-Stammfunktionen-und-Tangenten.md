# Ableitungen, Stammfunktionen und Tangenten

Dieser Abschnitt behandelt die Koordinatenumwandlung auf einer Kurve und das Analysis-Trio:

- `input_to_graph_point` / `input_to_graph_coords` wandeln einen x-Wert in einen Bildschirmpunkt / Datenkoordinaten auf der Kurve um;
- `plot_derivative_graph` differenziert numerisch und zeichnet `f'`;
- `plot_antiderivative_graph` integriert numerisch und zeichnet `F`;
- `slope_of_tangent` / `angle_of_tangent` liefern die Steigung und den Winkel der Tangente an jedem Punkt.

Implizite Kurven und Sekantengruppen finden Sie in [Plot-Beschriftungen und Hilfslinien](05b-Kurvenbeschriftungen-und-Hilfslinien.md).

> Hinweis: Dies sind alles **numerische** Verfahren — die Ableitung verwendet finite Differenzen und die Stammfunktion die Trapezregel; eine symbolische Differentiation gibt es nicht. Der Parameter `graph` muss der Rückgabewert von `ax.plot` sein, da die Methoden intern dessen Abtastfunktion lesen.

## Axes.input_to_graph_point (Alias i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

Es gibt den **Bildschirmpunkt** (Szenenkoordinaten) bei x auf der Kurve zurück; wird häufig verwendet, um einen `Dot` zu platzieren oder Abstände zu berechnen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | der eingegebene x-Wert |
| `graph` | `ParametricFunction \| VMobject` | erforderlich | der Rückgabewert von `ax.plot` |

#### Beispiel: Punkte auf einer Kurve mit `i2gp` / `i2gc` entnehmen

Zeichnen Sie `y=x²` auf einer `NumberPlane` mit einem Gitter:

- `input_to_graph_point(x=1.6)` ruft den Bildschirmpunkt ab und platziert einen gelben Punkt und eine Beschriftung;
- `input_to_graph_coords(x=2.0)` ruft die Datenkoordinaten ab, liest sie zurück und zeigt `(2.0, 4.0)` an.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # Koordinatensystem mit einem Gitter
                         background_line_style={"stroke_opacity": 0.4})   # die Gitterlinien abdunkeln, damit sie nicht die Show stehlen
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # die Parabel y=x²
        lab = MathTex(r"\mathrm{i2gp}(x)\to\text{screen point}\;\; \mathrm{i2gc}(x)\to\text{data coords}",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # Beschriftung mit Methodenübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and label arrive together
        win.play(Create(curve), run_time=1.5)   #draw the parabola
        x0 = 1.6   #x=1.6: at PI y≈9.87 is outside y_range, the dot would float off-frame
        pos = ax.input_to_graph_point(x=x0, graph=curve)   #"input_to_graph_point" (alias i2gp): the screen point at x

        dot = Dot(pos, color=YELLOW)   # sobald der Bildschirmpunkt vorliegt, direkt einen Dot platzieren
        tag = MathTex(r"\mathrm{i2gp}(%.1f)" % x0, font_size=32, color=YELLOW).next_to(dot, UR, buff=0.2)
        slope = 2 * x0   #derivative of f(x)=x², used to draw this tangent
        tan = Line(ax.c2p(x0 - 0.7, x0**2 - 0.7 * slope),
                   ax.c2p(x0 + 0.7, x0**2 + 0.7 * slope),
                   color=TEAL)   #tangent line at that point
        win.play(FadeIn(dot), FadeIn(tag), Create(tan), run_time=0.9)   #dot, label and tangent fade in

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (Alias i2gc): die Datenkoordinaten bei x
        tag2 = MathTex(r"\mathrm{i2gc}(2.0)=(%.1f,\, %.1f)" % tuple(coords),   # die zurückgelesenen Datenkoordinaten anzeigen
                       font_size=32, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.9)   # die zurückgelesenen Datenkoordinaten blenden ein
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `i2gp(1.6)` „pinnt einen Punkt“ direkt auf der Kurve — intern nimmt es den abgetasteten Wert der Kurve bei `PI` und schickt ihn durch `c2p`, um die Bildschirmkoordinaten zu erhalten; der Rückgabewert kann an `Dot` / `next_to` übergeben werden.
- `i2gc(2.0)` geht den umgekehrten Weg und wandelt den Bildschirmpunkt zurück in **Datenkoordinaten** `(2, 4)`; das Beispiel formatiert sie mit `%.1f` und zeigt sie neben dem Punkt an, was `2²=4` bestätigt.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> Hinweis: `i2gp` gibt Szenenkoordinaten zurück (Sie können direkt `Dot(pos)` verwenden) und `i2gc` gibt Datenkoordinaten zurück (ein `(x, y)`-Tupel); verwechseln Sie die beiden nicht.

## Axes.input_to_graph_coords (Alias i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

Es gibt die **Datenkoordinaten** `(x, y)` bei x auf der Kurve zurück (keinen Bildschirmpunkt), um die wahren Werte auf der Kurve zurückzulesen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | der eingegebene x-Wert |
| `graph` | `ParametricFunction` | erforderlich | der Rückgabewert von `ax.plot` |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

Es differenziert die Kurve numerisch und gibt die Ableitungskurve zurück (im selben Framing wie die ursprüngliche Kurve).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | die differenzierte Kurve |
| `color` | `ParsableManimColor` | `GREEN` | Farbe der Ableitungskurve |
| `**kwargs` | — | — | an `ParametricFunction` weitergegeben |

#### Beispiel: Ableitungs- und Stammfunktionskurven

Im selben Koordinatensystem werden drei Linien gezeichnet:

- die ursprüngliche Funktion `x²` (lila);
- die numerische Ableitung `2x` (grün, eine Gerade durch den Ursprung);
- die numerische Stammfunktion `x³/3` (orange, die Trapezregel integriert von 0 bis x, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # ein Framing, das die drei Kurven umschließt
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # die ursprüngliche Kurve y=x²
        lab = MathTex(r"f=x^2\ \ \ f'=2x\ \ \ F=x^3\text{/}3\ \ \ y_{\mathrm{intercept}}=0",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # Beschriftung mit Methodenübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen zusammen
        win.play(Create(c1), run_time=1.3)   # die ursprüngliche Kurve zeichnen

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": numerische Differentiation, zeichnet 2x
        win.play(Create(c2), run_time=1.3)   # die Ableitung zeichnen (eine Gerade durch den Ursprung)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": die Trapezregel integriert von 0 bis x
                                           color=ORANGE)   # Parameter "y_intercept": die Integrationskonstante (der y-Achsenabschnitt)
        win.play(Create(c3), run_time=1.6)   # die Stammfunktion x³/3 zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `plot_derivative_graph(c1)` führt eine zentrale Differenz `(f(x+h)-f(x-h))/2h` auf den Abtastpunkten von `c1` aus; die Ableitung von `x²` ist exakt die Gerade durch den Ursprung, `2x`.
- `plot_antiderivative_graph(c1, y_intercept=0)` integriert von 0 bis zu jedem x mit der Trapezregel. `y_intercept` ist die Integrationskonstante — ändern Sie sie auf `0.5`, und die gesamte orange Linie verschiebt sich parallel um 0,5 nach oben.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> Hinweis:
>
> - Ableitung und Stammfunktion sind beide **numerische** Ergebnisse, daher gibt es Fehler dort, wo die Kurve steil oder unstetig ist.
> - Die Integration von `plot_antiderivative_graph` beginnt immer beim minimalen x; `y_intercept` verschiebt sie nur vertikal.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

Es integriert die Kurve numerisch mit der Trapezregel und gibt die Stammfunktionskurve zurück.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | die integrierte Kurve |
| `y_intercept` | `float` | `0` | die Integrationskonstante (der y-Achsenabschnitt) |
| `samples` | `int` | `50` | Anzahl der Integrations-Abtastpunkte; je größer, desto genauer und desto langsamer |
| `use_vectorized` | `bool` | `False` | auf `True` setzen für eine Beschleunigung, wenn die Funktion Array-Eingaben akzeptiert |
| `**kwargs` | — | — | an `ParametricFunction` weitergegeben |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

Es gibt die Tangentensteigung bei x auf der Kurve zurück (eine numerische Differenz), die direkt an `Line` übergeben werden kann, um die Tangente zu zeichnen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | der x-Wert des Tangentenpunkts |
| `graph` | `ParametricFunction` | erforderlich | die Zielkurve |
| `**kwargs` | — | — | an die zugrunde liegende Differenz weitergegeben (z. B. `dx`) |

#### Beispiel: eine dynamische Tangente mit `slope_of_tangent` + `angle_of_tangent`

An der sanften Parabel `f=0.25x²+1` werden bei x=-2/0/2 drei Tangenten gezeichnet:

- `slope_of_tangent` liefert die Steigung, die beiden Endpunkte werden mit einer halben Länge von 1,6 extrapoliert und zu einem grünen Tangentensegment verbunden;
- der Messwert von `angle_of_tangent` (im Bogenmaß) wird zusammen mit der Steigung neben dem Tangentenpunkt angezeigt.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # Framing für die sanfte Parabel
        f = lambda x: 0.25 * x**2 + 1   # eine sanftere Parabel, damit die Tangenten nicht zu steil sind
        curve = ax.plot(f, color=PURPLE_B)   # die ursprüngliche Kurve
        lab = VGroup(
            Text("slope_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x) +", font_size=32, color=GREY_B),
            Text("angle_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.08).to_edge(DOWN)   # Beschriftung mit Methodenübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen zusammen
        win.play(Create(curve), run_time=1.5)   # die Kurve zeichnen

        readouts = VGroup()
        for i, x0 in enumerate((-2, 0, 2)):   # draw a tangent at three positions
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": die Tangentensteigung, numerisch
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": der Winkel zwischen Tangente und x-Achse (Bogenmaß)
            p = ax.c2p(x0, f(x0))   # der Tangentenpunkt
            half = 1.6   # die halbe Tangentenlänge (Dateneinheiten)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # die beiden Endpunkte aus der Steigung extrapolieren
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # das Tangentensegment
            tag = MathTex(r"x=%+d,\ \mathrm{slope}=%.1f,\ \mathrm{ang}=%.2f\ \mathrm{rad}" % (x0, s, ang),   # show the slope and the angle together
                          font_size=26, color=GREY_B)
            readouts.add(tag)
            readouts.arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(UR, buff=0.35).shift(DOWN * 0.9)   #readouts in the free right column, clear of the curve
            win.play(Create(tline), FadeIn(tag), run_time=1.0)   # Tangente und Messwert erscheinen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das Tangentensegment wird **von Hand konstruiert**. Nachdem `slope_of_tangent` die Steigung `s` geliefert hat, extrapoliert der Code vom Tangentenpunkt aus nach links und rechts um `half=1.6` in Datenkoordinaten (`y = f(x0) + s·Δx`), wandelt dann mit `c2p` in Bildschirmpunkte um und verbindet sie zu einer `Line`; `angle_of_tangent` liefert das Bogenmaß (`atan(s)`) und wird zusammen mit der Steigung in den Messwerttext eingebaut.

Bei x=0 ist die Steigung 0 und die Tangente horizontal; bei x=±2 sind die beiden symmetrisch und entgegengesetzt.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> Hinweis:
>
> - `slope_of_tangent` gibt die **Datensteigung** (dy/dx) zurück; es ist in Ordnung, sie direkt zum Extrapolieren von Datenkoordinaten zu verwenden, aber verwenden Sie sie nicht als Bildschirmsteigung (sie ist verzerrt, wenn die x/y-Skalierungen unterschiedlich sind).
> - `angle_of_tangent` ist im Bogenmaß.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

Es gibt den Winkel (im Bogenmaß) zwischen der Tangente an die Kurve bei x und der x-Achse zurück, `atan(slope_of_tangent(x))`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | der x-Wert des Tangentenpunkts |
| `graph` | `ParametricFunction` | erforderlich | die Zielkurve |
| `dx` | `float` | `1e-8` | Differenzschritt |

---

Siehe auch: [Funktionsgraphen](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md) · [Plot-Beschriftungen und Hilfslinien](05b-Kurvenbeschriftungen-und-Hilfslinien.md) · [Flächen und Riemann-Rechtecke](06-Flächen-und-Riemann-Rechtecke.md)
