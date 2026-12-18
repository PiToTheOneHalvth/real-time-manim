# Funktionskurven zeichnen (plot und parametrische Kurven)

Wie man die beiden Kurvenarten `y = f(x)` und parametrische Gleichungen zeichnet: `ax.plot` tastet ab und zeichnet auf einem Koordinatensystem (es unterstützt `discontinuities` zum Angeben von Unstetigkeitsstellen), `FunctionGraph` zeichnet direkt ohne Koordinatensystem, und `plot_parametric_curve` zeichnet parametrische Kurven wie Lissajous-Figuren. Flächen/Riemann-Rechtecke stehen in [Flächen und Riemann-Rechtecke](06-Flächen-und-Riemann-Rechtecke.md), und Plot-Beschriftungen stehen in 05b/05c.

> Hinweis: Die Quelle hat **keine** Aliase aus älteren Tutorials wie `ax.get_graph(...)` oder `plot_area`; der einzige Einstiegspunkt ist `ax.plot(...)`.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

Es tastet entlang `x_range` ab und wandelt die Punkte über `coords_to_point` in Bildschirmpunkte um; zurückgegeben wird ein `ParametricFunction`. `**kwargs` gehen an `ParametricFunction`; die häufigsten sind die letzten 5 Zeilen der folgenden Tabelle.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | erforderlich | z. B. `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = die gesamte x-Achse | `[x_min, x_max]` oder `[x_min, x_max, x_step]`; `x_step` ist der **Abtastschritt** (keine Achsenmarkierung), und je kleiner er ist, desto glatter und langsamer |
| `use_vectorized` | `bool` | `False` | auf `True` setzen, wenn die Funktion Array-Eingaben akzeptiert; eine große Geschwindigkeitsverbesserung |
| `colorscale` | Farbsequenz / `(color, pivot)`-Sequenz \| `None` | `None` | Farbverlauf nach y-Wert; **muss zusammen mit `x_range` übergeben werden**, andernfalls wird ein `TypeError` ausgelöst |
| `colorscale_axis` | `int` | `1` | die Achse, der der Farbverlauf folgt: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | Kurvenfarbe (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | x-Werte der Unstetigkeitsstellen, z. B. `[-2, 2]`; ohne sie verbindet eine vertikale Linie darüber hinweg |
| `dt` | `float` | `1e-8` | Toleranz um eine Unstetigkeitsstelle, üblicherweise `0.1` |
| `use_smoothing` | `bool` | `True` | ob geglättet wird (auszuschalten ist wahrheitsgetreuer, wenn es wenige Punkte gibt oder die Funktion sehr steil ist) |
| `stroke_width` | `float` | geerbt | Linienbreite |

> **Rückgabe**: ein `ParametricFunction`; `graph.underlying_function` (die ursprüngliche Funktion), `graph.t_min`/`graph.t_max` (das Abtastintervall, verwendet von `get_area` und ähnlichen).

#### Beispiel: Unstetigkeitsstellen mit `discontinuities`/`dt` deklarieren

Dieselbe Funktion mit einer vertikalen Asymptote wird zweimal gezeichnet: Die rote Version ohne deklarierte Unstetigkeitsstellen wird bei `-2` und `2` durch eine vertikale Linie „verbunden“ (die falsche Art), während die grüne Version mit `discontinuities=[-2, 2], dt=0.1` an den Unstetigkeitsstellen abbricht (die richtige Art).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # Koordinatensystem mit Gitter
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # vertikale Asymptoten bei -2 und 2; y zuerst auf ±60 begrenzen: nahe den Polen erzeugt Gleitkomma riesige Werte von 1e14, die nicht gezeichnet werden können
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # Beschriftung mit Parameterübersicht
        win.play(Create(ax), run_time=1.3)   # das Koordinatengitter zeichnen
        win.play(FadeIn(lab), run_time=0.8)   # die Übersichtsbeschriftung wird eingeblendet

        bad = ax.plot(f, color=RED)   # keine Unstetigkeitsstellen deklariert: bei -2 und 2 „verbindet“ eine vertikale Linie die Punkte
        win.play(Create(bad), run_time=1.7)   # zuerst die falsche Darstellung ansehen
        win.play(FadeOut(bad), run_time=0.9)   # die falsche Darstellung entfernen

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # Parameter „discontinuities“/„dt“: Unstetigkeitsstellen und Toleranz angeben
                       color=GREEN, use_smoothing=False)   # Parameter „use_smoothing“: Glättung an steilen Abschnitten auszuschalten ist wahrheitsgetreuer
        win.play(Create(good), run_time=2.0)   # jetzt die richtige Darstellung ansehen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird die rote Version „ohne deklarierte Unstetigkeitsstellen“ gezeichnet – die Abtastpunkte sind auf einer Seite der Asymptote positiv und auf der anderen negativ, und eine gerade Linie verbindet sie zu einer vertikalen Linie, die den Frame durchquert; das ist die klassische falsche Art. Nachdem `FadeOut` sie entfernt hat, wird die grüne Version gezeichnet: `discontinuities=[-2, 2]` deklariert die beiden Unstetigkeitsstellen, und `dt=0.1` gibt die Toleranz zum Überspringen an, sodass die Kurve an den Unstetigkeitsstellen tatsächlich abbricht; zusätzlich verhindert `use_smoothing=False` an den steilen Abschnitten, dass die Bézier-Glättung die scharfe Ecke abrundet.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> Hinweis:
>
> - **eine asymptotische Funktion muss eine Obergrenze für ihre y-Werte haben** (das `max(-60, min(60, ...))` im Beispiel) – nahe einem Pol erzeugt Gleitkomma riesige Werte in der Größenordnung von `1e14`, und sie direkt zu zeichnen geht immer schief.
> - der Standardwert `1e-8` für `dt` ist zu klein; in der Praxis `0.1` verwenden.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

Es zeichnet `y = f(x)` direkt ohne Koordinatensystem (standardmäßig über die gesamte Bildschirmbreite), was zu Szenen ohne Achsen passt, etwa „zwei Funktionen vergleichen“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | erforderlich | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | Abtastintervall (das dritte Element ist der Schritt) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | Kurvenfarbe |
| `**kwargs` | — | — | an `ParametricFunction` weitergegeben (`discontinuities`, `use_smoothing`…) |

#### Beispiel: Kosinus-vs-Sinus-Vergleich

Es wird kein Koordinatensystem erstellt; zwei `FunctionGraph`s werden direkt überlagert: blau `cos(3t)` und grün `sin(3t)`, sichtbar um eine halbe Gitterzelle phasenverschoben.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # Kosinuskurve
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # Sinuskurve
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # Beschriftung mit Methodenübersicht
        win.play(Create(g1), run_time=1.6)   # die Kosinuskurve zeichnen
        win.play(Create(g2), run_time=1.6)   # die Sinuskurve zeichnen (um eine halbe Gitterzelle phasenverschoben)
        win.play(FadeIn(lab), run_time=0.9)   # die Übersichtsbeschriftung wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `FunctionGraph` benötigt kein Koordinatensystem – man gibt ihm eine Funktion von `t` nach `y`, und es zeichnet die Linie; `x_range=[-4, 4]` begrenzt das Abtastintervall (ohne Angabe wird die gesamte Bildschirmbreite verwendet). Die beiden Linien werden nacheinander in unterschiedlichen Farben per `Create` gezeichnet, und der Phasenunterschied von einer halben Zelle ist auf einen Blick erkennbar.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> Hinweis: `x_range` von `FunctionGraph` ist ein **Abtastintervall**, keine Datenkoordinaten (es hat überhaupt keine Kenntnis von einem Koordinatensystem); für Achsenmarkierungen und ein Gitter stattdessen `ax.plot` verwenden.

## ParametricFunction (nur Tabelle)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

Die zugrunde liegende Klasse für parametrische Kurven: `function(t) -> (x, y, z)`. Sie kann parametrische Kurven wie Lissajous-Figuren eigenständig zeichnen und ist außerdem das, was `Axes.plot` zurückgibt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | erforderlich | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` oder `(t_min, t_max, step)`; ein fehlender Schritt wird als `0.01` ergänzt |
| `scaling` | `_ScaleBase` | `LinearBase()` | Parameterskalierung (eine logarithmische Achse erbt automatisch die Achsenskalierung) |
| `dt` | `float` | `1e-8` | Toleranz für Unstetigkeitsstellen |
| `discontinuities` | `Iterable[float] \| None` | `None` | Unstetigkeitsstellen auf dem Parameter t |
| `use_smoothing` | `bool` | `True` | ob geglättet wird |
| `use_vectorized` | `bool` | `False` | ob das gesamte t-Array an die Funktion übergeben wird (Ausgabeform `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | an `VMobject` weitergegeben (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

Zeichnet eine parametrische Kurve innerhalb eines Koordinatensystems: Die Funktion gibt **Datenkoordinaten** zurück, und intern wird `c2p` angewendet; für parametrische Gleichungen wie Kardioiden und Lissajous-Figuren einsetzen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | erforderlich | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | ob die Funktion Vektorisierung unterstützt |
| `**kwargs` | — | — | an `ParametricFunction` weitergegeben; **`t_range` wird ebenfalls hierüber übergeben** (z. B. `t_range=[0, 2*PI]`) |

#### Beispiel: eine Lissajous-Kurve aus einer parametrischen Gleichung mit `t_range` zeichnen

In einem quadratisch gerahmten Koordinatensystem zeichnet `np.array([sin(3t), sin(4t), 0])` eine Lissajous-Kurve, wobei `t_range=[0, TAU]` über `**kwargs` übergeben wird.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # quadratische Rahmung, damit die Lissajous-Figur nicht verzerrt wird
        curve = ax.plot_parametric_curve(   # „plot_parametric_curve“: eine Kurve aus einer parametrischen Gleichung zeichnen
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # der Parameter „t_range“ wird über **kwargs übergeben
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # Beschriftung mit Parameterübersicht
        win.play(Create(ax), run_time=1.2)   # das Koordinatensystem zeichnen
        win.play(Create(curve), run_time=2.3)   # die Lissajous-Kurve zeichnen
        win.play(FadeIn(lab), run_time=0.9)   # die Übersichtsbeschriftung wird eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `x_length=y_length=6` in Kombination mit dem Bereich `[-2,2]²` sorgt dafür, dass die x- und y-Skalen gleich sind, was der Schlüssel dazu ist, die Lissajous-Figur nicht zu verzerren. Die Funktion gibt **Datenkoordinaten** `np.array([sin(3t), sin(4t), 0])` zurück, und `plot_parametric_curve` wendet intern `c2p` an; `t_range=[0, TAU]` läuft über `**kwargs` und wird an `ParametricFunction` weitergegeben.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Funktion von `plot_parametric_curve` gibt **Datenkoordinaten** zurück (ein `np.array` mit drei Elementen), anders als `ParametricFunction`, die direkt Szenenkoordinaten zurückgibt.
> - `t_range` nicht in die Parameter der Funktion schreiben; über `**kwargs` übergeben.

---

Siehe auch: [2D-Koordinatensysteme](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Plot-Beschriftungen und Hilfslinien](05b-Kurvenbeschriftungen-und-Hilfslinien.md) · [Ableitungen, Stammfunktionen und Tangenten](05c-Ableitungen-Stammfunktionen-und-Tangenten.md) · [Flächen und Riemann-Rechtecke](06-Flächen-und-Riemann-Rechtecke.md)
