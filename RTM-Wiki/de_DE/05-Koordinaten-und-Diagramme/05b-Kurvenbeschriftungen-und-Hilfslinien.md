# Kurvenbeschriftungen und Hilfslinien

Dieser Abschnitt beschreibt, wie eine mit `ax.plot` gezeichnete Kurve beschriftet und unterstützt werden kann:

- `plot_implicit_curve` zeichnet die implizite Kurve `f(x,y)=0`;
- `get_graph_label` / `get_T_label` platzieren Beschriftungen und Dreiecksmarker auf der Kurve;
- `get_vertical_lines_to_graph` zieht senkrechte gestrichelte Linien von der x-Achse bis zur Kurve;
- `get_secant_slope_group` erzeugt eine Gruppe aus Δx / Δy / Sekantenlinie.

Tangenten und Ableitungen finden sich in [Ableitungen, Stammfunktionen und Tangenten](05c-Ableitungen-Stammfunktionen-und-Tangenten.md).

> Hinweis: Diese Methoden hängen alle an `Axes` (und Unterklassen wie `NumberPlane`), daher muss zuerst ein Koordinatensystem existieren. Außerdem muss der Parameter `graph` der Rückgabewert von `ax.plot(...)` sein, denn die Methoden lesen intern dessen Sampling-Funktion.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

Die Methode findet die Niveaulinie von `f(x, y) = 0` und gibt eine `ImplicitFunction` zurück. Ein Quadtree unterteilt den Sampling-Bereich rekursiv; `min_depth` ist die minimale Rekursionstiefe und `max_quads` die maximale Anzahl unterteilender Blöcke.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | erforderlich | z. B. `lambda x, y: x**2 + y**2 - 4`, um die Nullniveaulinie zu finden |
| `min_depth` | `int` | `5` | minimale Quadtree-Tiefe; je kleiner sie ist, desto schneller und grober |
| `max_quads` | `int` | `1500` | maximale Anzahl unterteilender Blöcke, damit eine pathologische Funktion nicht explodiert |
| `**kwargs` | — | — | wird an die Kurve übergeben (`color`, `stroke_width`…) |

#### Beispiel: Einen impliziten Kreis mit `plot_implicit_curve` zeichnen

Die Rahmung des Koordinatensystems passt zu Radius 2 (`x_range=[-3,3]`, `y_range=[-2,2]`), und die Niveaulinie von `x²+y²-4=0` ist der Kreis mit Radius 2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # Bereich passt zu Radius 2
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": die Niveaulinie von f(x,y)=0
                                        color=TEAL, min_depth=8, max_quads=6000)   # x²+y²=4, i.e. the circle of radius 2
        lab = VGroup(
            Text("plot_implicit_curve", font_size=24, color=GREY_B),
            MathTex(r"(x^2+y^2-4=0)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # Beschriftung mit Parameterübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen gemeinsam
        win.play(Create(circle), run_time=2.0)   # den impliziten Kreis zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `plot_implicit_curve` benötigt keinen x-Bereich. Innerhalb des Rahmungsbereichs führt sie auf `f(x,y)` eine Quadtree-Unterteilung aus, halbiert dabei die Blöcke, deren Vorzeichen wechselt, bis `min_depth` erreicht ist, und verbindet anschließend die Randpunkte zu einer Niveaulinie. Beachten Sie, dass die Rahmung (`x_range` / `y_range`) die gesamte Kurve umschließen muss, sonst wird nur der sichtbare Teil gezeichnet.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> Hinweis:
>
> - `plot_implicit_curve` wertet nur innerhalb des Rahmungsbereichs des Koordinatensystems aus; der Teil der Kurve außerhalb der Rahmung wird nicht gezeichnet.
> - Sie gibt eine `ImplicitFunction` zurück, die **nicht** an Methoden wie `get_area` / `plot_derivative_graph` übergeben werden kann, die eine analytische Funktion benötigen.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

Die Methode platziert eine Beschriftung beim angegebenen `x_val` auf der Kurve (standardmäßig als `MathTex` gerendert) und fügt optional gleichzeitig einen Punkt auf der Kurve hinzu.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | der Rückgabewert von `ax.plot` |
| `label` | `float \| str \| VMobject` | `"f(x)"` | Beschriftungsinhalt (ein String wird über `MathTex` gerendert) |
| `x_val` | `float \| None` | `None` → der Mittelpunkt der Kurve | das x, an dem die Beschriftung sitzt |
| `direction` | `Sequence[float]` | `RIGHT` | Richtung der Beschriftung relativ zum Punkt, z. B. `DL` (unten links) |
| `buff` | `float` | `MED_SMALL_BUFF` | Abstand zwischen Beschriftung und Punkt |
| `color` | `ParsableManimColor \| None` | `None` → die Kurvenfarbe | Beschriftungsfarbe |
| `dot` | `bool` | `False` | ob zusätzlich ein Punkt auf der Kurve gesetzt wird |
| `dot_config` | `dict \| None` | `None` | Konfiguration des Punkts (`radius`, `color`…) |

#### Beispiel: Kurvenbeschriftungen mit `get_graph_label` + `get_T_label`

An der Parabel `y=x²` werden zwei Arten der Beschriftung gezeigt:

- `get_graph_label(x_val=-2, direction=DL, dot=True)` setzt eine „x²“-Beschriftung unten links und fügt einen Punkt hinzu;
- `get_T_label(x_val=2.2, label="x-value")` erzeugt bei x=4 eine Markergruppe aus Dreieck + senkrechter Linie + Text.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-2.8, 2.8, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # Rahmung für die Parabel
        curve = ax.plot(lambda x: x**2, x_range=[-2.6, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_graph_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=-2", font_size=32, color=GREY_B),
            Text(") + get_T_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=2.2", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # Beschriftung mit Parameterübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen gemeinsam
        win.play(Create(curve), run_time=1.5)   # die Parabel zeichnen

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": eine Beschriftung an x=-2 auf der Kurve platzieren
                                   direction=DL, dot=True)   # Parameter "dot": zusätzlich einen Punkt auf der Kurve setzen
        win.play(FadeIn(label), run_time=1.0)   # Beschriftung und Punkt werden eingeblendet

        t_label = ax.get_T_label(x_val=2.2, graph=curve,   # "get_T_label": die Markergruppe bei x=4
                                 label="x-value")   # Dreieck + senkrechte Linie + Textbeschriftung
        win.play(FadeIn(t_label), run_time=1.0)   # die T-Markergruppe wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Beide Beschriftungen folgen dem Muster „zuerst konstruieren, dann abspielen“.

- `get_graph_label` erzeugt die Beschriftung mit `MathTex("x^2")` und platziert sie anschließend per `next_to` am Punkt x=-2 auf der Kurve; `direction=DL` legt die Platzierungsrichtung fest und `dot=True` setzt zusätzlich einen Punkt auf die Kurve.
- `get_T_label` gibt eine `VGroup` zurück (Dreieck + von der x-Achse bis zur Kurve gezogene senkrechte Linie + Text), und ein einziges `FadeIn` bringt die gesamte Gruppe auf den Bildschirm.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> Hinweis:
>
> - `get_graph_label` schickt `label` durch `MathTex` (standardmäßig echtes LaTeX; kompiliert vom Typst-Backend, wenn das Extra `real-time-manim[typst]` installiert und `RTM_TYPST=0` nicht gesetzt ist), schreiben Sie daher `x^2` statt `x²`.
> - Das Dreieck von `get_T_label` sitzt auf der x-Achse und der Text neben der Linie; ihre `color`s sind getrennt und werden über `triangle_color` / `label_color` gesteuert.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

Die Methode erzeugt die gesamte Markergruppe „Dreieck auf der x-Achse + senkrechte Linie + Textbeschriftung“, die üblicherweise verwendet wird, um auf den Kurvenpunkt zu zeigen, der zu einem x-Wert gehört.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x_val` | `float` | erforderlich | das x, an dem der Marker sitzt |
| `graph` | `ParametricFunction` | erforderlich | die Kurve, bis zu der die senkrechte Linie gezogen wird |
| `label` | `float \| str \| Mobject \| None` | `None` → kein Text | Textbeschriftung (ein String durchläuft `MathTex`) |
| `label_color` | `ParsableManimColor \| None` | `None` | Textfarbe |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | Größe des Dreiecks |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | Dreiecksfarbe |
| `line_func` | `type[Line]` | `Line` | Typ der senkrechten Linie; kann auf `DashedLine` umgestellt werden |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | Farbe der senkrechten Linie |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

Bei `(x, f(x))` erzeugt die Methode eine Gruppe: horizontales Δx-Segment + vertikales Δy-Segment + optionale Textbeschriftungen + die Sekantenlinie; verwenden Sie sie direkt, wenn Sie „Sekantensteigung = Δy/Δx“ erklären.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `x` | `float` | erforderlich | Start-x der Sekante |
| `graph` | `ParametricFunction` | erforderlich | die Zielkurve |
| `dx` | `float \| None` | `None` → 10 % der x-Achsenlänge | horizontaler Zuwachs |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | Farbe des Δx-Segments |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → wie bei `dx` | Farbe des Δy-Segments |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | Textbeschriftungen neben den Segmenten |
| `include_secant_line` | `bool` | `True` | ob die Sekantenlinie selbst enthalten sein soll |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | Farbe der Sekantenlinie |
| `secant_line_length` | `float` | `10` | Länge der Sekantenlinie (Szeneneinheiten) |

#### Beispiel: `get_vertical_lines_to_graph` + Sekantengruppe

Zuerst zieht `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` neun gleichmäßig verteilte graue senkrechte gestrichelte Linien bis zur Kurve, um die Sampling-Positionen zu zeigen; dann entfernt `FadeOut` sie wieder, und schließlich wird bei x=2 eine Sekantengruppe mit Δx=1 aufgebaut.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-1, 3.2, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # Rahmung für die Parabel
        curve = ax.plot(lambda x: x**2, x_range=[-1, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_vertical_lines_to_graph(9) + secant(", font_size=24, color=GREY_B),
            MathTex("dx=1", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # Beschriftung mit Parameterübersicht
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # Koordinatensystem und Beschriftung erscheinen gemeinsam
        win.play(Create(curve), run_time=1.5)   # die Parabel zeichnen

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 2.4],   # "get_vertical_lines_to_graph": senkrechte gestrichelte Linien gleichmäßig bis zur Kurve ziehen
                                                num_lines=9, color=GREY)   # Parameter "num_lines": Anzahl der gestrichelten Linien
        win.play(Create(vlines), run_time=1.2)   # die Gruppe senkrechter gestrichelter Linien zeichnen
        win.play(FadeOut(vlines), run_time=0.8)   # die gestrichelten Linien entfernen, um Platz für die Sekantengruppe zu schaffen

        group = ax.get_secant_slope_group(x=1.6, graph=curve, dx=0.6,   # "get_secant_slope_group": Δx-Horizontale + Δy-Vertikale + Sekantenlinie als eine Gruppe
                                          dx_label="dx", dy_label="dy",   # Parameter "dx_label"/"dy_label": Beschriftungen neben den Linien
                                          secant_line_color=GREEN, secant_line_length=4)   # Parameter "secant_line_color"/"secant_line_length": Stil der Sekantenlinie
        win.play(FadeIn(group), run_time=1.5)   # die Sekantengruppe wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `get_vertical_lines_to_graph` nimmt `num_lines=9` Linien in gleichmäßigem Abstand innerhalb von `x_range=[0,4]`, die jeweils senkrecht von der x-Achse bis zur Kurve gezogen werden (`**kwargs` übergibt den Stil, z. B. `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)` erzeugt eine `VGroup` — das horizontale Segment [2,3], das vertikale Segment [f(2),f(3)], die Texte „dx“/„dy“ und die grüne Sekantenlinie — und `FadeIn` bringt die gesamte Gruppe auf den Bildschirm.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> Hinweis:
>
> - `secant_line_length` von `get_secant_slope_group` wird in **Szeneneinheiten** angegeben, nicht in Dateneinheiten; wählen Sie einen kleinen Wert (z. B. 4), damit die Linie nicht aus dem Bildschirm ragt.
> - `dx_label` / `dy_label` durchlaufen `MathTex`.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

Die Methode zieht gleichmäßig verteilte senkrechte gestrichelte Linien von der x-Achse bis zur Kurve, um Sampling-Positionen zu markieren.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | erforderlich | die Zielkurve |
| `x_range` | `Sequence[float] \| None` | `None` → der gesamte Bereich der Kurve | `[x_min, x_max]`, das Intervall, über das die Segmente verteilt werden |
| `num_lines` | `int` | `20` | Anzahl der Linien |
| `**kwargs` | — | — | wird an jede `DashedLine` übergeben (`color`, `stroke_width`…) |

---

Siehe auch: [Funktionsgraphen](05-Funktionskurven-zeichnen-plot-und-parametrische-Kurven.md) · [Ableitungen, Stammfunktionen und Tangenten](05c-Ableitungen-Stammfunktionen-und-Tangenten.md) · [Flächen und Riemann-Rechtecke](06-Flächen-und-Riemann-Rechtecke.md)
