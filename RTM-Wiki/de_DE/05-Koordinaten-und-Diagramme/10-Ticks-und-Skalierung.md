# Ticks und Skalierung

RTM verwendet den generischen Vektor-Fallback-Renderer (verifiziert durch einen echten Render am 2026-10-11; der Fallback zeichnet korrekt). Der Parameter `scaling=` akzeptiert eine Unterklasse von `_ScaleBase` und bestimmt die nichtlineare Abbildung der Ticks der Zahlenachse.

## LogBase

`LogBase(base=10, custom_labels=True)`

Ein Objekt für logarithmische Skalierung; übergeben Sie es an `NumberLine(scaling=...)` oder `Axes(y_axis_config={"scaling": LogBase(...)})`, um aus dem linearen Schritt Dekaden-Ticks `base**k` zu machen und LaTeX-Beschriftungen der Form `10^2` zu erzeugen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `base` | `float` | `10` | Logarithmusbasis |
| `custom_labels` | `bool` | `True` | ob benutzerdefinierte Beschriftungen der Form `10^k` verwendet werden (`False` zeigt gewöhnliche Zahlen) |

Drei Kernmethoden (alle werden automatisch vom System aufgerufen und sind auch manuell aufrufbar):

| Methode | Signatur | Beschreibung |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: wandelt einen „Exponenten“ in einen reellen Wert um |
| `inverse_function` | `(value) -> float` | reeller Wert → Exponent; **`value <= 0` löst `ValueError` aus** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | erzeugt `10^k`-Beschriftungen |

## LinearBase

`LinearBase(scale_factor=1.0)`

Die standardmäßige lineare Skalierung (`function = scale_factor * value`); sie ist der Standardwert für `scaling` bei jeder Achse. Sie müssen sie nur dann explizit übergeben, wenn Sie alle Ticks mit einem Faktor multiplizieren wollen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | Steigung; gleiche Methoden wie `LogBase` (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (Erweiterungspunkt für eigene Skalen)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # muss überschrieben werden
    def inverse_function(self, value) -> float    # muss überschrieben werden
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # optional überschreiben
```

Trotz des führenden Unterstrichs ist es ein **öffentlicher Erweiterungspunkt**: Jeder `scaling=`-Parameter akzeptiert seine Unterklassen (das Handbuch enthält kein `SqrtBase`; für Quadratwurzel-/Quadrat-Skalen leiten Sie selbst eine Unterklasse ab).

- `function`: Wert → die „logische Position“ auf der Achse (`NumberLine` schickt intern den gesamten `x_range` hindurch).
- `inverse_function`: die Umkehrfunktion von `function`; `n2p`/`p2c` nutzen sie, um den realen Wert zurückzugewinnen.
- `get_custom_labels(val_range)`: liefert Beschriftungen in Eins-zu-eins-Entsprechung zu `val_range`; wird nur zusammen mit `custom_labels=True` verwendet.

## Beispiel 1: Die y-Achse von `Axes` auf `LogBase` umstellen

Dies ist die tatsächlich gerenderte Version des `Example` dieser Seite: `Axes` stellt **nur die y-Achse** auf eine logarithmische Skala um und `plot`tet ein `y=x²`. Dieselbe Kurve schießt auf einer linearen y-Achse schnell nach oben, während sie auf einer logarithmischen y-Achse zu einer sanft ansteigenden Kurve gestaucht wird.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # das manim-Fenster "self" an das RTM-Fenster "win" binden
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   # Datenbereich beider Achsen
                  axis_config={"include_numbers": True},   # beide Achsen tragen Tick-Zahlen
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   # Parameter "scaling": die y-Achse auf eine logarithmische Skala umstellen
        graph = ax.plot(lambda x: x**2,   # y=x^2 plotten: auf einer logarithmischen y-Achse wird sie zu einer ansteigenden Kurve "gestaucht"
                        x_range=[0.001, 10, 0.01],   # x_min muss > 0 sein (LogBase' inverse_function löst bei ≤0 ValueError aus)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   # die Beschriftung unter dem Titel platzieren
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   # die Achsen und die Beschriftung erscheinen zusammen
        win.play(Create(graph), run_time=1.5)   # die Kurve zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `scaling=` ist ein Parameter des Achsenobjekts (übergebbar via `axis_config` / `x_axis_config` / `y_axis_config`); `LogBase(custom_labels=True)` macht aus dem linearen Schritt Dekaden-Ticks `base**k` und erzeugt Beschriftungen der Form `10^2`.
- Jedes x von `plot` durchläuft zuerst `function`, um seine Position auf der Achse zu erhalten.
- Beachten Sie, dass `LogBase.inverse_function(value<=0)` `ValueError: log(0) is undefined` auslöst, daher muss die **Untergrenze von `plot` / `x_range` > 0 sein**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **Verwenden Sie `LogBase` nicht direkt auf `NumberLine`**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` stürzt ab (`x_range` enthält 0, was dem Logarithmieren von 0 entspricht).
> - Selbst mit `x_range=[1, 6, 1]` platziert manim die Ticks außerhalb der Linie (gemessen bei `length=9` fallen die Ticks auf x≈-6.3…-4.9 und `include_numbers` erzeugt 0 Beschriftungen).
> - Um eine logarithmische Skala zu demonstrieren, verwenden Sie `Axes(y_axis_config={"scaling": LogBase(...)})`; das ist der Weg, der funktioniert.

## Beispiel 2: Alle Ticks mit `LinearBase` um einen Faktor multiplizieren

`LinearBase(scale_factor)` ist einfach `function(v) = scale_factor * v`; ohne Argument ist es `1.0`, also die Standardskala für alle Achsen. Das Beispiel stapelt zwei `NumberLine`s, übergibt `1.5` an die zweite, und der Tick-Abstand ändert sich als Ganzes.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # das manim-Fenster "self" an das RTM-Fenster "win" binden
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        base = NumberLine(x_range=[0, 6, 1], length=9,   # Standardskala: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   # Parameter "scale_factor": alle Ticks mit 1.5 multiplizieren
                          scaling=LinearBase(scale_factor=1.5)).shift(DOWN * 0.9)
        wide.add_numbers(num_decimal_places=1)   #tick values are 1.5 / 3 / 4.5...; labels need one decimal
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=1.5)   # die beiden Zahlenachsen erscheinen zusammen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die Tick-Position einer `NumberLine` = `scaling.function(value)`, auf die Achse abgebildet, daher schiebt `scale_factor=1.5` jeden Tick um das 1,5-Fache nach außen (der Punkt 0 bleibt an Ort und Stelle), während die Beschriftungswerte gleich bleiben — optisch werden die „Ticks gestreckt“.

`inverse_function` ist ihre Umkehrung; `n2p` / `p2c` nutzen sie, um den realen Wert zurückzugewinnen.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> Die beiden Zahlenachsen verwenden **denselben `x_range` mit nur geändertem `scaling`**: Bei `scale_factor ≠ 1` füllen die Ticks die Linie nicht mehr vollständig aus (manim normalisiert nicht automatisch neu); das ist Upstream-Verhalten, in beiden Engines identisch.
>
> Um die Skala anzupassen (z. B. eine Quadratwurzel-/Quadrat-Achse), leiten Sie eine Unterklasse von `_ScaleBase` ab und überschreiben `function` / `inverse_function` (optional `get_custom_labels`).

Siehe auch: [Zahlenachse NumberLine](01-Zahlenstrahl-NumberLine.md) · [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Gitter und die komplexe Ebene](04-Gitter-und-die-komplexe-Ebene-NumberPlane-ComplexPlane.md)
