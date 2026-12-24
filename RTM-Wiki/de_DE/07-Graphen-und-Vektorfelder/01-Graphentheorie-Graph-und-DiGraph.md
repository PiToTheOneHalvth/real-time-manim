# Graphentheorie: Graph und DiGraph

`Graph` (ungerichtet) und `DiGraph` (gerichtet) sind beides „Knoten + Kanten"-Graphobjekte: Intern speichert networkx die Topologie, und jede Kante trägt ihren eigenen Updater, sodass sie ihren Knoten folgt — das bedeutet, du kannst Knoten auch nach dem Zeichnen weiter bewegen. RTM hat keinen eigenen Graph-Renderer; es läuft über den generischen Vektor-Fallback. Im Test funktionieren `Create`-Zeichnen pro Strich, Labels, Pfeilspitzen und Layout-Animation (siehe die Beispiele unten).

## Graph — ungerichtet

### class Graph (RTM-Rendering über den generischen Vektor-Fallback)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Knoten sind beliebige hashbare Objekte und Kanten sind `(u, v)`-Tupel (die Reihenfolge spielt in einem ungerichteten Graphen keine Rolle); jede Kante trägt einen Updater, sodass Kanten automatisch folgen, wenn sich Knoten bewegen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | erforderlich | Liste der Knotennamen; **kann** jeden hashbaren Wert **enthalten** (Zahlen, Strings beide in Ordnung); ein doppelter Knotenname löst `ValueError` aus |
| `edges` | `Sequence[tuple]` | erforderlich | Kantenliste, jedes Element `(u, v)`; Reihenfolge irrelevant |
| `labels` | `bool \| dict` | `False` | `True` beschriftet mit `MathTex(Knotenname)` (**benötigt LaTeX/Typst**); du kannst auch `{vertex: label_mobject}` übergeben, das **jeden Knoten abdecken muss** — fehlt einer, stürzt `LabeledDot` beim fehlenden Label ab (Upstream-Verhalten) |
| `label_fill_color` | `str` | `BLACK` | Labelfarbe, nur bei `labels=True`; bei den standardmäßig weißen `Dot`-Knoten bleibt `BLACK` am besten lesbar |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | Layoutname / handgeschriebenes Koordinaten-Dict / eigene Layoutfunktion; siehe die Übersicht unten |
| `layout_scale` | `float \| tuple` | `2` | Koordinaten aus dem automatischen Layout landen in `[-scale, scale]`; die Tupel-Form `(sx, sy)` skaliert pro Achse |
| `layout_config` | `dict \| None` | `None` | Keyword-Argumente, die an den Layout-Algorithmus weitergereicht werden; **die Schlüssel müssen von dieser Layoutfunktion akzeptiert werden** (`{"seed": ...}` wird nur von zufälligen Layouts wie `spring`/`random` akzeptiert; übergibst du es an `circular`/`kamada_kawai`, wird `TypeError` ausgelöst) |
| `vertex_type` | `type[Mobject]` | `Dot` | Mobject-Klasse der Knoten; wird bei vorhandenen Labels automatisch auf `LabeledDot` umgestellt |
| `vertex_config` | `dict \| None` | `None` | Doppelnutzung: ein Dict mit **gemeinsamen Parametern** (z. B. `{"radius": 0.16, "color": YELLOW}`) oder `{vertex: kwargs}` als Override pro Knoten; beides lässt sich mischen (Schlüssel, die Knotennamen sind, wirken als Override pro Knoten) |
| `vertex_mobjects` | `dict \| None` | `None` | direkt angeben, welches vorhandene Mobject jeder Knoten verwendet (höchste Priorität) |
| `edge_type` | `type[Mobject]` | `Line` | Kantenklasse; **muss eine `Line`-Unterklasse sein** (sonst bricht der Updater); `DoubleArrow` funktioniert im Test, `CurvedArrow` ist keine `Line`-Unterklasse und löst `TypeError` aus |
| `partitions` | `Sequence[Sequence] \| None` | `None` | Spalten-Knoten für `layout="partite"`; Knoten, die in keiner Spalte aufgeführt sind, erhalten ihre eigene Spalte ganz rechts |
| `root_vertex` | `Hashable \| None` | `None` | Wurzelknoten für `layout="tree"` |
| `edge_config` | `dict \| None` | `None` | dieselbe Doppelnutzung wie bei `vertex_config`: gemeinsame Kantenparameter / `{(u,v): kwargs}` als Override pro Kante (bei einem ungerichteten Graphen werden beide Richtungen des Schlüssels akzeptiert) |

**Rückgabe**: eine `Graph`-Instanz (ein `VMobject`, direkt `Create`/`add`-bar).

#### Beispiel: vertex_config / edge_config pro Element anpassen

`vertex_config` / `edge_config` sind beides Doppelnutzungs-Dicts aus „gemeinsamen Parametern + Overrides pro Element": Gemeinsame Schlüssel gelten für jeden Knoten/jede Kante, während Einträge mit einem Knotennamen oder einem `(u, v)`-Kantentupel als Schlüssel nur dieses eine Element überschreiben.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # zweizeilige Parameter-Zusammenfassung
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # fünf Knoten
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # sechs Kanten
            layout="circular", layout_scale=2.4,               # kreisförmiges Layout, etwas größer skaliert
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # gemeinsamer Knoten-Stil
                           3: {"color": RED, "radius": 0.26}}, # Knoten 3 einzeln überschrieben
            edge_config={"stroke_width": 5, "color": BLUE,     # gemeinsamer Kanten-Stil
                         (1, 3): {"stroke_width": 10,          # diese Kante einzeln überschrieben
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er baut einen Ringgraphen mit fünf Knoten und sechs Kanten — jeder Knoten ist ein gelber Punkt mit Radius 0,16 (Knoten 3 wird zu einem größeren roten Punkt überschrieben), jede Kante ist eine blaue Linie der Breite 5 (die Kante `(1, 3)` wird zu einer orangefarbenen Linie der Breite 10 überschrieben). Für `labels` wird `{vertex: MathTex(..., font_size=20)}` als kleine eigene schwarze Zahlenlabels übergeben, sodass die Ziffern deutlich in den Knoten sitzen, statt deren Ränder zu verschmieren; `g.move_to(DOWN * 0.75)` verschiebt den gesamten Graphen nach unten, frei von den beiden Kopfzeilen. `Create` zeichnet den gesamten Graphen Strich für Strich.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Einträge für „Overrides pro Element" in `vertex_config`/`edge_config` sind **vollständige Ersetzungen, keine Zusammenführungen** — schreibst du für einen Knoten `{color: RED}`, gilt der gemeinsame `radius` nicht mehr für ihn.
> - `labels=True` verwendet standardmäßig große `MathTex`-Ziffern, die bei kleinen Knoten Kanten verdecken oder mit Beschriftungen kollidieren können; übergeben Sie für kleine Labels `labels={vertex: MathTex(..., font_size=20)}` wie im Beispiel, lassen Sie schwarzen Text auf hellen Punkten, und setzen Sie die Label-Farbe nicht gleich der Knotenfarbe.

### layout — Layouts (Übersicht der 12 Werte)

`layout` entscheidet, wie die Knoten platziert werden; die meisten Werte sind der gleichnamige Layout-Algorithmus von networkx, und `layout_config` reicht die Keyword-Argumente dieses Algorithmus weiter.

| layout-Wert | Form | typisches `layout_config` | getestet |
| --- | --- | --- | --- |
| `"spring"` (Standard) | Fruchterman-Reingold, kräftebasiert, ausgewogene Verteilung | `{"k":..., "seed":...}` (akzeptiert `seed`) | in einem Beispiel getestet |
| `"circular"` | Knoten gleichmäßig auf einem Kreis platziert | - (akzeptiert kein `seed`) | in einem Beispiel getestet |
| `"partite"` | Aufteilung in vertikale Spalten pro `partitions` (üblich für Neuronale-Netz-Schichten) | benötigt die `partitions` des Konstruktors | in einem Beispiel getestet |
| `"kamada_kawai"` | bewahrt die vorgegebenen Graph-Distanzen so weit wie möglich | `{"dist": {u:{v:d}}}` | Konstruktion getestet OK, kein eigener Clip |
| `"planar"` | planares Layout, minimale Kantenkreuzungen (löst bei nicht-planaren Graphen eine Ausnahme aus) | - | wie oben |
| `"random"` | zufällige Verteilung | `{"seed": 0}` (akzeptiert `seed`) | wie oben |
| `"shell"` | konzentrische Schichten | `{"nlist": [[...], [...]]}` | wie oben |
| `"spectral"` | Projektion auf Eigenvektoren des Graph-Laplace-Operators | - | wie oben |
| `"spiral"` | Spirale | - | wie oben |
| `"tree"` | geschichteter Baum | benötigt `root_vertex`, optional `{"vertex_spacing", "orientation": "down"}` | wie oben |
| `{vertex: [x,y,z]}` | handgeschriebenes Koordinaten-Dict | - | wie oben |
| `callable` | eigene Layoutfunktion, Signatur `(nx_graph, scale=2, **kwargs) -> dict` | eigene Parameter über `layout_config` übergeben | wie oben |

#### Beispiel: Vergleich dreier Layouts

Derselbe Graph mit nur geändertem `layout`: `"circular"` ein Ring, `"spring"` kräftebasiert (mit `layout_config={"seed": 7}`, das das Zufallsergebnis festnagelt, sodass beide Engines Frame für Frame übereinstimmen), `"partite"` in zwei Spalten pro `partitions` aufgeteilt.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # Layoutname: wechsle zu "spring" für die kräftebasierte Verteilung, "partite" ist in der Variante unten gezeigt
    PARTITIONS = None     # Spalten für das "partite"-Layout; bei anderen Layouts None lassen
    CONFIG = {}           # "layout_config": Keyword-Argumente des Layout-Algorithmus (z. B. der Zufalls-Seed von spring)

    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # aktueller Layoutname
        lab.next_to(title, DOWN, buff=0.35)   # platziert das Label direkt unter dem Titel
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # Knoten: jeder hashbare Wert
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # Kanten: (u, v)-Tupel
            layout=self.LAYOUT,                                        # Parameter "layout"
            layout_config=self.CONFIG,                                 # Parameter "layout_config"
            partitions=self.PARTITIONS,                                # Parameter "partitions"
            labels=True,                                               # Parameter "labels"
            label_fill_color=BLACK,                                    # Parameter "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Derselbe Graph mit sechs Knoten und sieben Kanten, dreimal gezeichnet mit nur geändertem `layout`-Parameter:

- `"circular"`: Knoten sitzen gleichmäßig auf einem Kreis (die Sehne 1→4 kreuzt das Zentrum).
- `"spring"`: kräftebasierte zufällige Verteilung (Seed 7 für Reproduzierbarkeit festgenagelt).
- `"partite"`: legt `[[1,2,3],[4,5,6]]` als linke und rechte Spalte mit Kanten dazwischen aus.

Die drei Clips sind zu einem Video zusammengefügt.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> Hinweis: Bei zufälligen Layouts wie `"spring"` / `"random"` **muss `seed` in `layout_config` festgenagelt werden**, sonst unterscheiden sich die Koordinaten bei jedem Lauf; deterministische Layouts wie `"circular"` / `"kamada_kawai"` akzeptieren kein `seed`, und das Übergeben löst `TypeError` aus.

## DiGraph — gerichtet

### class DiGraph (RTM-Rendering über den generischen Vektor-Fallback, Pfeilspitzen-Updater funktioniert)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Gerichteter Graph: `(u, v)` bedeutet einen Pfeil von `u` nach `v`, und Kanten erhalten bei der Konstruktion automatisch `add_tip()`. Die Konstruktorparameter sind identisch mit denen von `Graph`, mit nur zwei Unterschieden: Kanten tragen ihre eigenen Spitzen (die Knotenreihenfolge ist signifikant) und der Kanten-Updater positioniert die Spitze jeden Frame neu, um Verformung zu verhindern.

**Rückgabe**: eine `DiGraph`-Instanz.

Das Einzige, was `DiGraph` eigen ist, ist `tip_config` innerhalb von `edge_config`:

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (Standardspitze) | Spitzenkonfiguration; Schlüssel umfassen `tip_shape` (Spitzenform-Klasse), `tip_length` (Länge), `tip_width` (Breite); auf gemeinsamer Ebene setzbar oder im Dict einer bestimmten Kante geschrieben, um pro Kante zu überschreiben |

#### Beispiel: tip_config Spitzengröße

Derselbe gerichtete Graph zweimal gerendert: die Standardspitze gegenüber einer um eine Stufe vergrößerten Spitze mit `tip_config={"tip_length": 0.3, "tip_width": 0.26}`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # Spitzenkonfiguration: None verwendet die Standardgröße, {...} vergrößert die Spitze um eine Stufe

    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # zeigt die aktuelle Spitzenkonfiguration
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        d = DiGraph(
            [1, 2, 3, 4],                               # Knoten
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # gerichtete Kanten: u zeigt auf v
            layout="circular", layout_scale=2.2,        # kreisförmiges Layout
            labels=True,                                # Parameter "labels"
            label_fill_color=BLACK,                     # Parameter "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # gemeinsamer Kanten-Stil
                         "tip_config": self.TIP or {}},        # Parameter "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Ein gerichteter Ringgraph mit vier Knoten; seine fünf gerichteten Kanten (darunter `3→4→1` und die kreuzende `1→3`) sind alle dunkelblaue Linien der Breite 5, wobei die Spitzen durch `tip_config` gesteuert werden. Zwei Segmente im Vergleich: Das erste verwendet die Standardspitze, das zweite vergrößert `tip_length`/`tip_width` auf 0,3/0,26, sodass die Spitzen deutlich klobiger sind.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Kanten-Updater von DiGraph macht jeden Frame `pop_tips()` und dann `add_tip()`, um die Spitzen neu zu positionieren — so werden die Spitzen nicht verformt, wenn du Knoten bewegst oder das Layout änderst, und deshalb kostet es auch eine Schicht mehr als Graph.
> - Um einen „ungerichteten Graphen mit Doppelpfeilen" zu zeichnen, verwende einfach `Graph(..., edge_type=DoubleArrow)` (`CurvedArrow` ist keine `Line`-Unterklasse und löst `TypeError` aus).

## from_networkx — aus einem networkx-Graphen bauen

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

Verwandelt einen vorhandenen networkx-Graphen direkt in einen `Graph`/`DiGraph` (`Graph.from_networkx` liefert einen ungerichteten Graphen, `DiGraph.from_networkx` einen gerichteten); die `**kwargs` (`layout`, `labels`, `vertex_config`, …) sind genau dieselben wie die des Konstruktors.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | erforderlich | ein vorhandenes networkx-Graphobjekt |
| `**kwargs` | — | — | werden an den `Graph`/`DiGraph`-Konstruktor weitergereicht; die akzeptierten Schlüssel entsprechen der Parametertabelle des Konstruktors |

**Rückgabe**: bestimmt durch die Klasse, auf der es aufgerufen wird (`Graph.from_networkx` → `Graph`).

#### Beispiel: Import eines Radgraphen mit from_networkx

`nx.wheel_graph(7)` ist networkx' eingebauter Radgraph (Zentrum 0, verbunden mit dem Außenring 1–6); er wird direkt in einen manim-Graphen umgewandelt und mit einem geseedeten Spring-Layout ausgebreitet.

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # Parameter-Zusammenfassung
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # Label blendet von unten ein
        nxg = nx.wheel_graph(7)   # networkx-Radgraph: Zentrum 0 plus Außenring 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # der vorhandene networkx-Graph
            layout="spring", layout_config={"seed": 5},          # Layoutname und Zufalls-Seed
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # gemeinsamer Knoten-Stil
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er baut zunächst mit networkx einen Radgraphen mit 7 Knoten und 12 Kanten (ein Zentrum plus ein Außenring aus sechs Punkten) und wandelt ihn dann mit `Graph.from_networkx(...)` in einem Schritt in einen manim-Graphen um: Spring-Layout (Seed 5 nagelt das Ergebnis fest), kleine grüne Knoten, kleine schwarze Zahlenlabels für 0–6; `g.move_to(DOWN * 0.65)` verschiebt den gesamten Graphen nach unten, sodass die Ziffern weder benachbarte Knoten bedrängen noch die Kopfzeile berühren. `Create` zeichnet ihn Strich für Strich.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> Hinweis: `from_networkx` ist nur syntaktischer Zucker; letztlich läuft es durch den `Graph(...)`/`DiGraph(...)`-Konstruktor — jede Stolperfalle aus der Parametertabelle des Konstruktors (Layout-Seed, das Labels-Dict, das vollständige Abdeckung braucht, usw.) gilt genauso dafür.

---

Siehe auch: [Graph Editing and Layout](01b-Graph-Bearbeitung-und-Layout-Transformationen.md) · [Vector Fields and Streamlines](02-Vektorfelder-ArrowVectorField-und-VectorField.md) · [StreamLines](02b-StreamLines.md)
