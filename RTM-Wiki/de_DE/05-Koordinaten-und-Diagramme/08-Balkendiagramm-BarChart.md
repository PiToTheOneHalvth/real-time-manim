# Balkendiagramm BarChart

RTM verwendet den generischen Vektor-Fallback-Renderer (verifiziert durch echtes Rendern am 2026-10-11; der Fallback zeichnet korrekt). Balkendiagramme erben von `Axes`, daher sind `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config` alle verfügbar.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

Die Konstruktion legt die Balken an und fügt automatisch Zahlen an der y-Achse sowie `bar_names`-Beschriftungen an der x-Achse hinzu. Intern sind `x_range=[0, len(values), 1]` und `tips=False` fest gesetzt; die x-Achse verwendet standardmäßig `font_size=24` und `label_constructor=Tex`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | erforderlich | der Wert jedes Balkens, **darf negativ sein** |
| `bar_names` | `Sequence[str] \| None` | `None` | x-Achsen-Beschriftungen; kürzer als `values` ist in Ordnung, **länger als `values` führt zu einem Indexfehler außerhalb des Bereichs**; Beschriftungen für negative Balken werden automatisch oberhalb der Achse platziert |
| `y_range` | `Sequence[float] \| None` | automatisch `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | y-Achsen-Bereich und -Schrittweite; beim Übergeben eines 2-Tupels wird die Schrittweite automatisch ergänzt |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | Länge der x-Achse |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | Länge der y-Achse |
| `bar_colors` | `Iterable[str]` | 5-Farben-Palette (siehe Signatur) | Balkenfarbe; interpoliert automatisch einen Farbverlauf, wenn die Länge von `values` abweicht; **muss eine Liste sein** (das Übergeben eines `str` wird nach v0.17 entfernt und warnt) |
| `bar_width` | `float` | `0.6` | Balkenbreite (0~1, Anteil der Zelle) |
| `bar_fill_opacity` | `float` | `0.7` | Deckkraft der Füllung |
| `bar_stroke_width` | `float` | `3` | Konturbreite des Balkens |
| `**kwargs` | — | — | werden an `Axes` weitergegeben: `x_axis_config`, `y_axis_config`, `y_range` usw. |

Wichtige Attribute: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

Fügt jedem Balken eine Wertbeschriftung hinzu (oberhalb bei positiven Balken, unterhalb bei negativen Balken). Sie **gibt nur zurück; sie fügt nicht automatisch hinzu** — Sie müssen `self.add(...)` selbst aufrufen. Sie schreibt auch nicht in `chart.bar_labels` zurück (dieses Attribut ist bei der Konstruktion `None`); speichern Sie den Rückgabewert in einer Variablen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (folgt der Füllfarbe des Balkens) | Farbe der Beschriftung |
| `font_size` | `float` | `24` | Schriftgröße |
| `buff` | `float` | `0.25` | Abstand zum Balken |
| `label_constructor` | `type[MathTex]` | `Tex` | Textklasse (`MathTex` für eine Matheschrift übergeben) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**Aktualisiert die Balkenhöhen an Ort und Stelle** (ohne das Diagramm neu aufzubauen); dies ist die zentrale Methode für „Wertwachstums“-Animationen (`Transform` / `always_redraw`). Die neuen `values` müssen nicht dieselbe Länge wie die alten haben (überzählige Einträge werden ignoriert); ein Balken, dessen alte Höhe 0 war, wird neu aufgebaut.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | erforderlich | die neuen Balkenwerte |
| `update_colors` | `bool` | `True` | ob der `bar_colors`-Farbverlauf erneut angewendet werden soll |

## Beispiel 1: Konstruktion + `get_bar_labels`

Die Konstruktion legt die Balken an und fügt automatisch Zahlen an der y-Achse sowie `bar_names`-Beschriftungen an der x-Achse hinzu; `get_bar_labels` **gibt** zusätzlich Wertbeschriftungen am oberen Balkenrand **zurück**. Das Beispiel verwendet `values` mit negativen Zahlen, sodass negative Balken automatisch nach unten zeigen, und gibt `y_range` nur als 2-Tupel an, sodass die Schrittweite automatisch ergänzt wird.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #den Titel ausschreiben

        chart = BarChart(values=[-4, 6, -2, 3],   #Parameter "values": darf negativ sein; negative Balken zeigen automatisch nach unten
                         bar_names=["one", "two", "three", "four"],   #Parameter "bar_names": x-Achsen-Beschriftungen
                         y_range=[-7, 9, 2],   #Parameter "y_range": ein 2-Tupel ergänzt die Schrittweite automatisch
                         y_length=5.5, x_length=10,   #Bildschirmlänge beider Achsen
                         x_axis_config={"font_size": 24})   #an Axes weitergegeben: Schriftgröße der x-Achsen-Ticks
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": Wertbeschriftungen am oberen Balkenrand (gibt nur zurück; selbst hinzufügen)
        win.play(FadeIn(chart), run_time=1.5)   #das gesamte Koordinatensystem und die Balken blenden ein
        win.play(FadeIn(labels), run_time=0.9)   #die Wertbeschriftungen blenden ein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut:

- `BarChart` erbt von `Axes`; bei der Konstruktion wandelt es `values` in eine Reihe von `Rectangle`s um (`chart.bars`), wobei negative Balken nach unten gezeichnet werden; die y-Achsen-Tickzahlen und die `bar_names`-Beschriftungen der x-Achse werden gemeinsam erzeugt (`label_constructor` ist standardmäßig `Tex`).
- `get_bar_labels()` erzeugt anschließend eine `VGroup` von Wertbeschriftungen am oberen Rand jedes Balkens (bei negativen Balken unten) — sie **gibt nur zurück und bringt nichts automatisch auf den Bildschirm**; das Beispiel ruft explizit `FadeIn(labels)` auf.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> Hinweis:
>
> - `bar_names`, die **länger als** `values` sind, **führen zu einem Indexfehler außerhalb des Bereichs** (kürzer ist in Ordnung).
> - Der Rückgabewert von `get_bar_labels` wird nicht in `chart.bar_labels` zurückgeschrieben (dieses Attribut ist bei der Konstruktion `None`); speichern Sie ihn selbst in einer Variablen, bevor Sie ihn auf den Bildschirm bringen.

## Beispiel 2: `change_bar_values` ändert Balkenhöhen an Ort und Stelle

`change_bar_values(values)` **ändert die Balkenhöhen an Ort und Stelle**, ohne das Diagramm neu aufzubauen; das Abspielen über `.animate` ergibt ein sanftes Wachsen / Schrumpfen. Das Beispiel geht von `[3, 4, 2]` zu `[7, 5, 3]` und dann zu `[1, 2, 9]`.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erzeugen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #den Titel ausschreiben

        chart = BarChart(values=[3, 4, 2],   #anfängliche Balkenhöhen
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #die Bildunterschrift unter dem Titel platzieren
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #das Koordinatensystem und die Bildunterschrift erscheinen gemeinsam
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": Balkenhöhen an Ort und Stelle ändern
                 run_time=1.7)   #sanfter Übergang über .animate
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #erneut ändern
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: `change_bar_values` ist selbst eine synchrone Methode, daher rastet ein direkter Aufruf erst im nächsten Frame ein. Das Beispiel verpackt sie mit `chart.animate.change_bar_values(...)` als Animation, sodass die Balkenhöhen und Farben über 1 Sekunde kontinuierlich interpoliert werden.

Dies ist die zentrale Technik für „Wertwachstums“-Animationen; in Kombination mit `always_redraw` / `ValueTracker` kann sie Frame für Frame folgen.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Länge der neuen `values` **muss nicht** mit der der alten übereinstimmen (überzählige Einträge werden ignoriert; ein Balken, dessen alte Höhe 0 war, wird neu aufgebaut).
> - `update_colors=True` (der Standardwert) wendet den `bar_colors`-Farbverlauf erneut an.

Siehe auch: [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Koordinatentransformation](03-Koordinatenumrechnung-c2p-p2c-add_coordinates.md) · [Flächen und Riemann-Rechtecke](06-Flächen-und-Riemann-Rechtecke.md)
