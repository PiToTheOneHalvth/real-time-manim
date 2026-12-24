# Transform-Pfade und Sequenz-Hilfsfunktionen: paths, simple_functions, iterables

Drei kleine Hilfsmodule: Transform-Trajektorien, kleine Mathematikfunktionen und Sequenzverarbeitung; alle über `from manim import ...` verfügbar, sofern nicht anders gekennzeichnet. RTM nutzt die manim-Implementierung direkt wieder — der `path_func`-Hook von `Transform` und die numpy-Sequenzoperationen sind bit-identisch. Die beiden Beispiele auf dieser Seite zeigen die drei Trajektorien von `path_along_arc` sowie die geschlossenen Kanten von `adjacent_pairs` plus die Werte dreier kleiner Mathematikfunktionen; alle wurden in RTM gerendert.

## `path_along_arc` — Transformation entlang eines Bogens (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

Für `Transform(m1, m2, path_func=...)`: lässt jeden Punkt auf einem Bogen wandern und dabei um `arc_angle` Radiant (um `axis`) rotieren, bis er das Ende erreicht. `arc_angle=TAU/2` ist eine halbe Umdrehung, `-TAU/2` die umgekehrte Richtung; bei `|arc_angle| < 0.01` degeneriert der Pfad automatisch zu einer Geraden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `arc_angle` | `float` | erforderlich | Winkel, den jeder Punkt überstreicht (Bogenmaß, darf negativ sein) |
| `axis` | `Vector3DLike` | `OUT` | Rotationsachse |

> **Rückgabe**: `PathFuncType` mit der Signatur `(start_points, end_points, alpha) -> points`; direkt an `Transform(..., path_func=...)` übergeben.

#### Beispiel: drei Transform-Trajektorien derselben Sehne

Drei Spuren haben identische Start- und Endpunkte (dieselbe Sehne) und starten gemeinsam: Die obere Spur `path_along_arc(-TAU / 2)` wölbt sich über die Sehne, die mittlere Spur ist standardmäßig gerade, und die untere Spur `path_along_arc(TAU / 2)` wölbt sich darunter — der Halbkreisbogen ist exakt ein Halbkreis mit der Sehne als Durchmesser.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster "self" an das RTM-Fenster "win"
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #Titel ausschreiben

        xs0, xs1 = -1.8, 1.8   #gemeinsames Start- und Ende-x der drei Spuren (gleiche Sehnenlänge)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   #oben: halbe Umdrehung rückwärts (Bogen wölbt nach oben)
            (-0.2, BLUE, "straight (default)", None),   #Mitte: standardmäßiger gerader Pfad
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   #unten: halbe Umdrehung vorwärts (Bogen wölbt nach unten)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   #Sehne (Referenzgerade, halbtransparent)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   #Spurbezeichnung über der Spur
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   #Startring
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   #Endring
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   #startender Punkt
            target = Dot([xs1, y, 0], radius=0.14, color=c)   #Zielpunkt am Ende
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   #zuerst die Spurpositionen
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   #die drei Punkte nehmen ihre Position ein
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   #eine Sehne × drei path_funcs starten gemeinsam
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #Notiz unten
        win.play(FadeIn(note), run_time=0.8)   #Notiz blendet ein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #RTM-Fenster schließen
```

Was dieser Code tut: Die graue halbtransparente Sehne in jeder Spur ist die Referenz für die „geradlinige Distanz“, und drei farbige Punkte führen gleichzeitig einen `Transform` zum selben Endpunkt aus — nur `path_func` unterscheidet sich. Der grüne und der rote Punkt wölben sich als Halbkreise auf gegenüberliegenden Seiten der Sehne (`±TAU/2` sind exakt Halbkreise mit einem Durchmesser gleich der Sehne), während der blaue Punkt standardmäßig geradeaus läuft. Hält man ein beliebiges Frame in der Mitte an, sieht man die drei Punkte auf völlig unterschiedlichen Trajektorien.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> Hinweis:
>
> - Der Bogen von `path_along_arc` ist **ein um den Mittelpunkt von Start und Ende überstrichener Bogen**; bei `±π` ist er ein Halbkreis mit der Sehne als Durchmesser, und die „Wölbungshöhe“ des Bogens entspricht der halben Sehnenlänge — eine zu lange Sehne schickt den Bogen aus dem Bild, daher beim Framing genug Platz lassen.
> - Bei kleinen Winkeln (`< 0.01`) degeneriert er automatisch zu einer Geraden und flackert nicht aufgrund numerischer Probleme.

## Weitere Pfadfunktionen (`utils/paths.py`)

| Signatur | Bedeutung |
| --- | --- |
| `straight_path() -> PathFuncType` | gerader Pfad (Standardverhalten von `Transform`) |
| `clockwise_path() -> PathFuncType` | Halbkreis im Uhrzeigersinn (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | Halbkreis gegen den Uhrzeigersinn (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | jeder Punkt kreist um seinen **eigenen** Mittelpunkt (nicht auf oberster Ebene; benötigt `real_time_manim.manim.utils.paths.path_along_circles`) |
| `spiral_path(angle, axis=OUT)` | spiralförmiger Pfad, der rotiert und dabei zum Endpunkt konvergiert (nicht auf oberster Ebene; benötigt `real_time_manim.manim.utils.paths.spiral_path`) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | Winkel darunter degenerieren automatisch zu einem geraden Pfad (nicht auf oberster Ebene) |

## `iterables` — Sequenz-Hilfsfunktionen

> Mit ⚙ markierte Einträge benötigen `from real_time_manim.manim.utils.iterables import ...` (tiefer Pfad; RTMs Aliase verweisen auf dasselbe gebündelte Modul); der Rest ist über `from real_time_manim import ...` verfügbar.

| Signatur | Häufigkeit | Bedeutung |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | intelligente Umwandlung in eine Liste: ein String wird zu `[str]`, ein Iterable zu `list(...)`, alles andere zu `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | dasselbe, zum Tupel |
| `adjacent_pairs(objects)` | 🟡 | zirkuläre benachbarte Paare: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (üblich zum Zeichnen von Polygonkanten) |
| `adjacent_n_tuples(objects, n)` | ⚪ | zirkuläre Tupel der Länge `n` (Verallgemeinerung von `adjacent_pairs`) |
| `remove_nones(sequence) -> list` | 🟡 | entfernt alle „falsy“ Elemente (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | Deduplizieren und Zusammenführen, **unter Beibehaltung der Reihenfolge von l2** |
| `list_difference_update(l1, l2) -> list` | 🟡 | Elemente von `l1`, die nicht in `l2` enthalten sind |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | mehrere Listen zu einer zusammenfassen |
| `remove_list_redundancies(lst) -> list` | 🟡 | Deduplizieren unter Beibehaltung des **letzten** Vorkommens (nach letzter Position geordnet); ersetzt `list(set(...))` |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | füllt die kürzere Liste durch **Wiederholen früherer Elemente** auf gleiche Länge auf |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | dasselbe, aber aufgefüllt durch **Zyklieren** |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | ob alle Elemente von einem Typ sind |
| `stretch_array_to_length(nparray, length)` | ⚪ | ein Array per Index-Resampling auf eine Ziel-Länge bringen |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | teilt eine Sequenz in zusammenhängende Batches mit gleicher Eigenschaft |
| ⚙ `resize_array(nparray, length)` | ⚪ | zyklisches Auffüllen/Kürzen auf eine Länge |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | Größenänderung durch Duplizieren von Elementen (reihenfolgetreu) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | Größenänderung durch lineare Interpolation |
| ⚙ `uniq_chain(*args)` | ⚪ | Generator: liefert alle deduplizierten Elemente in der angegebenen Reihenfolge |
| ⚙ `hash_obj(obj) -> int` | ⚪ | Hash für veränderbare Container (dict/set/list) |

#### Beispiel: geschlossene Kanten mit `adjacent_pairs` und drei kleine Mathematikfunktionen

Links werden bei vier Punkten die Kanten nacheinander mit `adjacent_pairs` gezeichnet — die vierte Kante führt automatisch vom letzten Punkt **zurück zum ersten** und schließt so das Viereck; rechts geben drei Zeilen die tatsächlichen Werte von `choose(5, 2)` (gesetzt als `\binom{5}{2} = 10`), `clip(3.7, 0, 1)` und `sigmoid(0)` an. Die Kopfzeile, die drei Mathe-Zeilen und der Hinweis unten sind alle mit `MathTex` (Typst-Route) mit `\to`-Pfeilen statt schlichtem ASCII `->` gesetzt.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster "self" an das RTM-Fenster "win"
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #Titel ausschreiben

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   #vier Punkte links (ein unregelmäßiges Viereck)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   #Titel der linken Abbildung
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #vier Eckpunkte
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   #zuerst Titel und Eckpunkte positionieren
        edges = [Line(a, b, color=BLUE, stroke_width=4)   #benachbarte Paare: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   #das letzte Paar (4,1) kommt automatisch hinzu und schließt das Viereck
        for e in edges:
            win.play(Create(e), run_time=0.8)   #die vier Kanten nacheinander zeichnen (die vierte kehrt zum Start zurück)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   #drei Wertzeilen rechts
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   #die drei Wertzeilen blenden ein
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   #Notiz unten blendet ein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #RTM-Fenster schließen
```

Was dieser Code tut: Vier rote Punkte, die der Reihe nach an `adjacent_pairs` übergeben werden, ergeben die vier Paare `(1,2)(2,3)(3,4)(4,1)`. Die vier blauen Kanten werden nacheinander gezeichnet, und die letzte **schließt** die Form auf natürliche Weise — das ist der Sinn von „zirkulären benachbarten Paaren“ (den Rand eines beliebigen Polygons in einem Zug zeichnen).

Die drei Zeilen rechts sind die Live-Werte von drei kleinen Mathematikfunktionen: Binomialkoeffizient `C(5,2)=10`, Begrenzung `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

Die untere Zeile verdeutlicht, dass die Deduplizierungsfunktion „das letzte Vorkommen behält“ — die letzte `2` steht am Ende und kommt daher nach der `3`.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> Hinweis:
>
> - `adjacent_pairs` liefert einen **zip-Iterator**, keine Liste (in `list(...)` wickeln, um erneut zu iterieren oder `len` zu verwenden).
> - `remove_list_redundancies` behält das **letzte** Vorkommen, daher ergibt `[1,2,1,3,2]` die Folge `[1,3,2]` und nicht `[1,2,3]` — für die Reihenfolge des ersten Vorkommens selbst `dict.fromkeys` verwenden.

## `simple_functions` — kleine Mathematikfunktionen (`utils/simple_functions.py`)

| Signatur | Häufigkeit | Bedeutung |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | logistisch `1/(1+e^-x)`; wird von der Standard-`length_func` von `ArrowVectorField` zur Sättigung genutzt; die rechte Seite von Beispiel 2 zeigt bereits `sigmoid(0) = 0.500` |
| `clip(a, min_a, max_a)` | 🟡 | begrenzt `a` auf `[min_a, max_a]`; funktioniert mit beliebigen vergleichbaren Objekten; Beispiel 2 zeigt `clip(3.7, 0, 1) = 1.0` |
| `choose(n, k) -> int` | ⚪ | Binomialkoeffizient `C(n,k)` (mit `lru_cache`); Beispiel 2 zeigt `choose(5, 2) = 10` |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | numerische Bisektion: findet `x` im Intervall mit `function(x) == target` oder `None`, wenn nichts gefunden wird |

Nicht demonstriert: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — die ersten drei Gruppen sind reine Datenfunktionen mit Listen-, Tupel- und Zahlen-Eingaben und -Ausgaben, sodass der Bildschirm ihre Ergebnisse nur als Text wiedergeben kann (Beispiel 2 liefert bereits Vertreter derselben Familien).

`clockwise_path` / `counterclockwise_path` sind in Beispiel 1 bit-identisch zu `path_along_arc(±π)`, und `straight_path` ist in Beispiel 1 das Standardverhalten der mittleren Spur.

---

Siehe auch: [Vektor- und Geometrie-Hilfsfunktionen](04-Vektor-und-Geometrie-Hilfsfunktionen-1-space_ops.md) | [Richtungen und Konstanten](03-Richtungen-und-mathematische-Konstanten.md)
