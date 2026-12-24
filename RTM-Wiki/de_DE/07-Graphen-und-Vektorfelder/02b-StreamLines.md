# StreamLines

Verteilt „Testpartikel“ auf einem Raster, integriert ihre Trajektorien entlang des Feldes mit dem Euler-Verfahren und zeichnet sie als glatte Kurven, die die Flussrichtung auf einen Blick zeigen; die Farben werden standardmäßig entsprechend der Feldstärke aus dem Farbverlauf entnommen. **Die Konstruktion simuliert jede vollständige Spur**, daher macht ein größeres `virtual_time` die Konstruktion langsamer. RTM hat keinen eigenen Stromlinien-Renderer; es läuft über den generischen Vektor-Fallback. Im Test funktionieren das Erzeugen Linie für Linie, der kontinuierliche Fluss und das sanfte Herunterfahren (siehe die Beispiele unten).

## class StreamLines (generisches Vektor-Fallback-Rendering von RTM)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### Parameter

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable` | erforderlich | Feld-Funktion |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | wie bei `ArrowVectorField` | wie oben | färbungsbezogen |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | der **Startbereich** für die Partikel (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | 3D-Stromlinien |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | Zufalls-Jitter-Amplitude pro Startpunkt (um ein perfekt regelmäßiges Aussehen zu vermeiden) |
| `n_repeats` | `int` | `1` | wie viele Partikel pro Startpunkt erzeugt werden |
| `dt` | `float` | `0.05` | Integrationsschritt; kleiner = genauere Trajektorien |
| `virtual_time` | `float` | `3` | die simulierte „Dauer“ jeder Stromlinie; größer = längere Linien und langsamere Konstruktion |
| `max_anchors_per_line` | `int` | `100` | max. Anker pro Linie; Überschuss wird dezimiert (senkt die Komplexität, nicht die Länge) |
| `padding` | `float` | `3` | wie weit ein Partikel die Startbox verlassen darf, bevor es beendet wird |
| `stroke_width` | `float` | `1` | Linienbreite |
| `opacity` | `float` | `1` | Deckkraft |
| `**kwargs` | - | - | an `VectorField` weitergegeben |

**Rückgabe:** ein `StreamLines`; jede Stromlinie wird im Attribut `stream_lines` gespeichert.

### Animationsmethoden

| Signatur | Häufigkeit | Effekt |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | zeichnet die Stromlinien eine nach der anderen in **zufälliger Reihenfolge**; `run_time` ist standardmäßig `virtual_time`, `lag_ratio` ist standardmäßig `run_time/2/line count` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | startet die Animation des **kontinuierlichen Flusses** (hängt einen Updater an, kein Rückgabewert); `warm_up=True` lässt die Linien zuerst eine nach der anderen aufleuchten, und `time_width` ist der Anteil jeder Linie, der gleichzeitig sichtbar ist |
| `end_animation() -> AnimationGroup` | 🔴 | fährt die kontinuierliche Animation sanft herunter (löst `ValueError` aus, wenn `start_animation` nicht aufgerufen wurde); gibt eine abspielbare Animation zurück |

#### Beispiel: create zeichnet die Linien eine nach der anderen in zufälliger Reihenfolge

Ein `sx*sin + sy*cos`-Feld mit einem Startraster `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, Schritt 0.9, als Ganzes nach unten verschoben, damit es frei von der Kopfzeile bleibt. Einheitliches Türkis, Linienbreite 4, `padding=0.45`, Anker-Obergrenze 50 und `virtual_time=3.0` ergeben längere, glattere durchgehende Stromlinien; `sl.create(run_time=2.3)` zeichnet die Linien eine nach der anderen in zufälliger Reihenfolge.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Beschriftung
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Beschriftung blendet von unten ein
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # Feld-Funktion
        sl = StreamLines(
            func,                                   # Parameter "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # die Linien eine nach der anderen in zufälliger Reihenfolge zeichnen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zum Zeitpunkt der Konstruktion ist die vollständige Trajektorie jeder Stromlinie bereits integriert. `virtual_time=3.0` simuliert 3 virtuelle Sekunden für längere Trajektorien, und `max_anchors_per_line=50` hält die Bögen glatt (mehr Anker machen die Konstruktion langsamer); `padding=0.45` lässt Linien ein wenig außerhalb des Startrahmens auslaufen, statt am Rand abgeschnitten zu werden.

Anschließend zeichnet `sl.create(run_time=2.3)` diese Kurven eine nach der anderen in **zufälliger Reihenfolge** — das standardmäßige `lag_ratio` verteilt sie automatisch als `run_time/2/line count`, wodurch das gesamte Segment einen gestaffelten Wachstumsrhythmus erhält.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> Hinweis:
>
> - Das `run_time` von `create()` **ist standardmäßig `virtual_time`** — lässt man es weg, wirkt das Zeichnen wie eine 3 Sekunden lange Wartezeit.
> - Ein größeres `virtual_time` macht die Konstruktion langsamer (die gesamte Spur wird beim Erzeugen integriert); bei großen Feldern sollte man es zuerst herunterdrehen oder `max_anchors_per_line` verringern.

#### Beispiel: start_animation / end_animation – kontinuierlicher Fluss

Dieselben Stromlinien werden zuerst mit `create` gezeichnet, dann hängt `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` den kontinuierlichen Fluss an, und nach 3.2 Sekunden fährt `win.play(sl.end_animation(), ...)` ihn sanft herunter.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Beschriftung
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Beschriftung blendet von unten ein
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # Feld-Funktion
        sl = StreamLines(
            func,                                   # Parameter "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # zuerst die Stromlinien zeichnen
        self.add(sl)   # "sl" selbst in die Szene legen: Der Updater lebt darauf, und ohne add ist das gesamte Feld schwarz
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # Parameter "flow_speed" / "time_width"
        win.play(Wait(3.2))   # der Lichtpunkt fließt 2 Sekunden lang weiter entlang der Linien
        win.play(sl.end_animation(), run_time=1.2)   # die kontinuierliche Animation sanft herunterfahren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `start_animation` **hängt direkt einen Updater an** (es hat keinen Rückgabewert und kann nicht eigenständig mit `play` abgespielt werden), rufen Sie es also einfach vor `win.play(Wait(3.2))` auf.

Jeder der drei Parameter übernimmt eine Aufgabe:

- `flow_speed=1.5` bestimmt, wie schnell der Lichtpunkt wandert;
- `time_width=0.5` bestimmt, welcher Anteil jeder Linie gleichzeitig beleuchtet ist;
- `warm_up=False` überspringt das „Aufwärmen Linie für Linie“ und fließt sofort.

Schließlich gibt `end_animation()` eine abspielbare Animation zurück, die den kontinuierlichen Effekt sanft ausklingen lässt.

Die Zeile `self.add(sl)` in der Mitte darf nicht weggelassen werden: `create` legt nur **jede einzelne Linie** in die Szene; die Gruppe `sl` selbst ist nicht in der Szene, der Updater lebt jedoch auf `sl`. Ohne das Hinzufügen hat `begin()` die Linien bereits auf leer beschnitten und der Updater läuft nie, sodass der Frame komplett schwarz ist (auf beiden Engines gleich gemessen).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> Hinweis:
>
> - `end_animation()` löst `ValueError` aus, wenn `start_animation` **nie aufgerufen wurde**; umgekehrt rendert `start_animation` allein ohne Herunterfahren ebenfalls sauber (der Frame bleibt dann einfach im fließenden Zustand), aber das Paar sollte gemeinsam erscheinen, um dieses API-Paar richtig zu erklären.
> - Während der kontinuierlichen Animation bewegen sich die Lichtpunkte durch `Wait` weiter, daher unterscheidet sich der Frame-Inhalt von Frame zu Frame; die Phase der Lichtpunkte kann zwischen den beiden Engines leicht abweichen — das ist normal.
> - **Der gefährlichste Fallstrick ist das Vergessen von `self.add(sl)`** — das Symptom ist, dass das gesamte Stromlinienfeld verschwindet, sobald der Fluss beginnt, ohne Fehlermeldung.

---

Siehe auch: [Vektorfelder und Stromlinien](02-Vektorfelder-ArrowVectorField-und-VectorField.md) · [Graph und DiGraph](01-Graphentheorie-Graph-und-DiGraph.md) · [Graph-Bearbeitung und Layout](01b-Graph-Bearbeitung-und-Layout-Transformationen.md)
