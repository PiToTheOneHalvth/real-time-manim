# Graph-Bearbeitung und Layout-Transformationen

`GenericGraph` bietet Indexzugriff sowie eine Reihe von `.animate`-fähigen Add-/Remove-/Layout-Methoden, die alle mit `win.play(g.animate.xxx(...))` für sanfte Animationen verwendet werden können. RTM hat keinen dedizierten Graph-Renderer; das Rendering läuft über den generischen Vektor-Fallback. Im Test funktionieren das Indizieren von Knoten und Kanten, das Hinzufügen von Knoten/Kanten, das Entfernen von Knoten/Kanten und das wiederholte Ändern des Layouts (siehe die Beispiele unten).

## g[k] — Indizieren eines Knotens/einer Kante

### GenericGraph.__getitem__ (RTM generisches Vektor-Fallback-Rendering)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]` ruft das Knoten-Mobject ab und `g[(u, v)]` ruft das Kanten-Mobject ab; dies ist der gebräuchlichste Weg, auf sie zuzugreifen (in Kombination mit `.animate` für Einzelknoten-/Einzelkanten-Animationen); ein unbekannter Schlüssel löst `ValueError` aus.

| Parameter | Typ | Beschreibung |
| --- | --- | --- |
| `k` | `Hashable` | Knotenname; ruft das Knoten-Mobject ab |
| `k` | `tuple[Hashable, Hashable]` | `(u, v)` Kanten-Tupel; ruft das Kanten-Mobject ab |

#### Beispiel: getitem ruft einen Knoten und eine Kante ab

Vier Knoten auf einem Ring: zuerst verschiebt `g[2].animate.shift(...)` den Knoten 2 (seine Kanten folgen automatisch), dann verdickt `g[(1, 2)].animate.set_stroke(...)` die Kante (1,2) und färbt sie orange.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # das Label von unten einblenden
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4]}
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # vier Knoten auf einem Ring
            layout="circular", layout_scale=1.9,             # kreisförmiges Layout
            labels=labels,                                   # numeric vertex labels
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g[2].animate.shift(UP * 0.6 + LEFT), run_time=1.5)   #param "k": move vertex 2; its edges follow
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=1.0)   #param "k": thicken and recolour edge (1,2)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er zeichnet zunächst den Ringgraphen mit vier Knoten Strich für Strich (kleine schwarze Zahlenlabels, der gesamte Graph um 0.65 nach unten verschoben, um Platz nach oben zu lassen) und verschiebt dann Knoten 2 ein kurzes Stück nach oben-links (`UP * 0.6 + LEFT`) — die vier Kanten, die jeweils einen Updater tragen, folgen automatisch ihren Endpunkten, während Knoten 2 unter der Kopfzeile bleibt.

Anschließend wird die Kante `(1, 2)` auf Breite 8 verdickt und orange gefärbt, was zeigt, dass Kanten präzise indiziert und einzeln animiert werden können.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> Hinweis: Die Indizierung liefert **dasselbe Mobject selbst** (keine Kopie), sodass jedes `.animate`, das Sie darauf anwenden, direkt auf den Graphen wirkt; um es nach einer Änderung wiederherzustellen, müssen Sie es selbst mit `set_stroke` zurücksetzen.

## add_vertices / add_edges — Knoten und Kanten hinzufügen

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` lässt neue Knoten sanft „wachsen“ (`positions=None` platziert sie in der Mitte des Graphen, und **in der Praxis möchten Sie fast immer `positions` angeben**); alle neuen Knoten, die in `add_edges` auftauchen, werden automatisch erzeugt. Beide **geben** eine `Group` der hinzugefügten Knoten und Kanten **zurück**.

### Add/Remove-Parameter

| Methode | Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | erforderlich | Namen der neuen Knoten |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; standardmäßig die Mitte des Graphen |
| add_vertices | labels | `bool \| dict` | `False` | wie der Konstruktor-Parameter |
| add_vertices | label_fill_color | `str` | `BLACK` | Label-Farbe |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | Knoten-Klasse |
| add_vertices | vertex_config | `dict \| None` | `None` | Knoten-Parameter (mit den Standardwerten des Graphen zusammengeführt) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | direkte Mobjects für die Knoten |
| add_edges | *edges | `tuple` | erforderlich | Kanten `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | Kanten-Klasse |
| add_edges | edge_config | `dict \| None` | `None` | gemeinsame Kanten-Parameter oder `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | weitergeleitet an `add_vertices` (`positions`, `labels`, `vertex_config`, …) |

#### Beispiel: add — Knoten und Kanten hinzufügen

Der Ringgraph mit drei Knoten und zwei Kanten lässt zuerst eine Kante wachsen, die mit dem neuen Knoten 4 verbunden ist, fügt dann einen isolierten Knoten 5 hinzu und verbindet schließlich 4 und 5.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # die dynamischen Methoden des Graphen spielen Animationen intern erneut ab: "self.play" zuerst mit win.play verbinden
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # das Label von unten einblenden
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # mit drei Knoten und zwei Kanten beginnen
            layout="circular", layout_scale=2.0,   # kreisförmiges Layout
            labels=True, label_fill_color=BLACK,   # numerische Knoten-Labels
        )
        win.play(Create(g), run_time=1.2)   # den Ausgangsgraphen Strich für Strich zeichnen
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # Parameter "*edges" / "positions"
                                     labels=True), run_time=1.5)   # die neue Kante wächst zusammen mit dem neuen Knoten 4 heraus
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # Parameter "*vertices"
                                         labels=True), run_time=1.2)   # nur einen einzelnen isolierten Knoten 5 hinzufügen
        win.play(g.animate.add_edges((4, 5)), run_time=1.0)   # dann die beiden neuen Knoten 4 und 5 verbinden
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut:

- `add_edges((1, 4), positions=..., labels=True)` enthält Knoten 4, der noch nicht im Graphen ist; upstream erzeugt ihn anhand von `positions`, sodass die Kante und der Knoten sanft miteinander hineinwachsen.
- `add_vertices(5, ...)` fügt nur einen einzelnen beschrifteten isolierten Knoten hinzu.
- Schließlich verbindet `add_edges((4, 5))` die beiden neuen Knoten (ohne `positions` würde ein neuer Knoten in der Mitte des Graphen landen, aber hier existieren beide Knoten bereits, sodass nur die Linie gezeichnet wird).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> Hinweis:
>
> - Alle `**kwargs` von `add_edges` werden an `add_vertices` weitergeleitet — es funktioniert also genauso gut, `positions`, `labels`, `label_fill_color` innerhalb von `add_edges(...)` zu schreiben.
> - **Gemessen am 17.10.2026**: Die dynamischen Methoden des Graphen (add/remove/change_layout) unter `.animate` laufen über `override_animate`, das eine `AnimationGroup`/`Uncreate`/`_MethodAnimation` zurückgibt, **direkt von `win.play` abgespielt** wird und `self.play` **nicht** aufruft — das `self.play = win.play` in der ersten Zeile des Beispiels ist eine zusätzliche Absicherung (was wirklich verdrahtet werden muss, ist eine Szenen-Methode wie `move_camera`).

## remove_vertices / remove_edges — Knoten und Kanten entfernen

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

Das Entfernen eines Knotens entfernt auch jede mit ihm verbundene Kante; das Entfernen einer Kante behält die Knoten. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` erzeugen `Uncreate`-Animationen und **geben** eine `Group` der entfernten Mobjects **zurück**.

| Methode | Parameter | Typ | Beschreibung |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | zu entfernende Knoten; inzidente Kanten werden ebenfalls entfernt |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | zu entfernende Kanten; beide Endpunkt-Knoten bleiben erhalten |

#### Beispiel: remove — Kanten und Knoten entfernen

Vier Knoten auf einem Ring plus eine Sehne `(1, 3)`: zuerst entfernt `remove_edges((1, 3))` nur die Sehne (sie blendet vollständig aus), dann entfernt `remove_vertices(4)` den Knoten 4 (seine beiden Kanten verschwinden mit ihm).

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # die dynamischen Methoden des Graphen spielen Animationen intern erneut ab: "self.play" zuerst mit win.play verbinden
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # das Label von unten einblenden
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # vier Knoten auf einem Ring plus eine Sehne
            layout="circular", layout_scale=2.2,   # kreisförmiges Layout
            labels=True, label_fill_color=BLACK,   # numerische Knoten-Labels
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g.animate.remove_edges((1, 3)), run_time=1.0)   #param "*edges": remove edges, keep vertices
        win.play(g.animate.remove_vertices(4), run_time=1.0)   #param "*vertices": remove vertices and their edges
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Graph mit fünf Kanten verliert zuerst die kreuzende Sehne `(1, 3)`, wodurch alle vier Knoten intakt bleiben; dann entfernt er Knoten 4, und die mit ihm verbundenen Kanten `(3, 4)` und `(4, 1)` blenden ebenfalls aus — was den Unterschied zwischen „das Entfernen eines Knotens wirkt sich kaskadierend auf seine Kanten aus“ und „das Entfernen einer Kante lässt die Knoten unberührt“ zeigt.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> Hinweis: Nach dem Entfernen wird das **Layout nicht automatisch neu berechnet** — die verbleibenden Knoten bleiben, wo sie sind; rufen Sie `change_layout` erneut auf, um sie neu zu verteilen.

## change_layout — Neu-Layout

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

`move_to`t jeden Knoten an seine neue Position unter dem neuen Layout; am häufigsten in Kombination mit `.animate` als „Layout-Transformations“-Übergang verwendet; **gibt** `self` **zurück** (verkettbar).

### Parameter

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| layout | wie der Konstruktor | `"spring"` | neues Layout |
| layout_scale | `float \| tuple` | `2` | neue Skalierung |
| layout_config | `dict \| None` | `None` | Parameter des Layout-Algorithmus |
| partitions | `list[list] \| None` | `None` | zusammengeführt in `layout_config["partitions"]` |
| root_vertex | `Hashable \| None` | `None` | zusammengeführt in `layout_config["root_vertex"]` |

#### Beispiel: change_layout transformiert das Layout wiederholt

Ein Ringgraph mit fünf Knoten durchläuft zwei Layout-Transformationen nacheinander: die kraftgerichtete `"spring"`-Verteilung (Seed 7 festgelegt, zentriert bei `[0, -0.85]`), dann ein handgeschriebenes Koordinaten-Dict `{1: [-3.2, -0.85, 0], ...}`, das sie horizontal ausrichtet. Kleine schwarze Labels und der vertikale Versatz von `-0.85` im Anfangs-, Spring- und manuellen Layout halten alles frei von den beiden Kopfzeilen.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # die dynamischen Methoden des Graphen spielen Animationen intern erneut ab: "self.play" zuerst mit win.play verbinden
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # zweizeiliges Signatur-Label
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # das Label von unten einblenden
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # fünf Knoten auf einem Ring
            layout="circular", layout_scale=2.2,   # anfängliches kreisförmiges Layout
            layout_config={"center": [0, -0.85]},   # move the layout centre down, clear of the two header lines
            labels=labels,                         # numeric vertex labels
        )
        win.play(Create(g), run_time=1.2)   # den gesamten Graphen Strich für Strich zeichnen
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7, "center": [0, -0.85]}),   # parameter "layout"
                 run_time=1.7)   # jeder Knoten bewegt sich zum neuen Layout, Kanten folgen
        win.play(g.animate.change_layout(
            {1: [-3.2, -0.85, 0], 2: [-1.6, -0.85, 0], 3: [0, -0.85, 0],   # a hand-written coordinate dict is a valid layout too
             4: [1.6, -0.85, 0], 5: [3.2, -0.85, 0]}), run_time=1.7)   # this time line up the five vertices horizontally
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Ringgraph mit fünf Knoten verwandelt sich zunächst in das mit einem Seed versehene kraftgerichtete Spring-Layout — die Knoten verschieben sich zu ihren neuen Positionen, und die Kanten-Updater halten jedes Segment an seinen Endpunkten befestigt.

Dann verwandelt er sich in das handgeschriebene Koordinaten-Dict und streckt die fünf Punkte zu einer horizontalen Linie, was zeigt, dass `layout` sowohl Algorithmusnamen als auch vorgefertigte Koordinaten akzeptiert.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> Hinweis:
>
> - `change_layout` akzeptiert genau dieselben `layout`/`layout_config`-Regeln wie der Konstruktor — `"spring"`/`"random"` erfordern einen festgelegten `seed`; deterministische Layouts wie `"circular"` lösen `TypeError` aus, wenn Sie `seed` übergeben; und die Schlüssel eines handgeschriebenen Koordinaten-Dicts müssen **jeden Knoten im Graphen abdecken**.
> - Damit die Koordinaten beider Engines Frame für Frame übereinstimmen, darf kein einziger Random-Layout-Seed ausgelassen werden.

## Weitere Details zur Graphentheorie

| Element | Beschreibung |
| --- | --- |
| `Graph.update_edges(graph)` | der Updater-Rumpf: setzt die Enden jeder Kante auf die aktuellen Positionen ihrer beiden Knoten zurück; automatisch durch `add_updater` angehängt, **nicht manuell aufrufen** |
| `Graph.vertices` / `.edges` / `._layout` | öffentliche Attribute: Knoten-Dict, Kanten-Dict `{(u,v): mobject}`, aktuelle Layout-Koordinaten |
| manuelles Neupositionieren von Knoten | `g[v].move_to(...)` verschiebt ihn direkt und Kanten folgen; aber `_layout` bleibt nicht synchron (nur `change_layout` berechnet es vollständig neu) |
| `LayoutFunction` (Protocol) | eine benutzerdefinierte Layout-Funktion muss rein `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` sein und darf den übergebenen Graphen nicht verändern |
| dynamische Graph-Methoden und RTM | die `.animate`-Versionen von `add_vertices`/`remove_vertices`/`change_layout` werden von `_AnimationBuilder` erstellt und **direkt von `win.play` abgespielt**; gemessen wurde, dass sie **nicht** in `self.play` zurückrufen; das `self.play = win.play` in der ersten Zeile des Beispiels ist eine zusätzliche Absicherung (nur Szenen-Methoden wie `move_camera` benötigen es wirklich — siehe die erste Zeile der add/remove-Beispiele) |

---

Siehe auch: [Graph and DiGraph](01-Graphentheorie-Graph-und-DiGraph.md) · [Vector Fields and Streamlines](02-Vektorfelder-ArrowVectorField-und-VectorField.md) · [StreamLines](02b-StreamLines.md)
