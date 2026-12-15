# Container: VGroup und Gruppierung

Diese Klassen sind alle in `mobject/types/vectorized_mobject.py` definiert. Jede der fünf Klassen erhält ein Beispiel, und jedes Beispiel ändert einmal alle **ausfüllbaren Parameter** dieser Klasse.

Unter ihnen hatten `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` zuvor „keinen eigenen Clip“, und diesmal werden sie behandelt.

> **`VGroup` nimmt nur Vektorobjekte auf**: `VGroup(Circle, ImageMobject("x.png"))` löst `TypeError: Only values of type VMobject can be added as submobjects of ...` aus. Um Nicht-Vektorobjekte wie Bilder zusammen mit Formen zu halten, verwenden Sie den Allzweckcontainer `Group` (er schränkt den Typ nicht ein; siehe den Beispielvergleich unten).
> **`VDict` wird über den Schlüssel indiziert, nicht über die Position**: `vd["c"]` funktioniert, während `vd[2]` `KeyError: 2` auslöst — es ist ein Dictionary, keine Liste.

## Parameter

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | kann leer sein | die zu packenden Vektorobjekte (kann leer sein, und `add` kann später verwendet werden); ein Nicht-`VMobject` (etwa `ImageMobject`) löst `TypeError` aus, in diesem Fall `Group` verwenden |

Häufig verwendete Methoden: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, Positionsindizierung `vg[i]` (`-1` ist das letzte Element) und Stil der ganzen Gruppe (`set_color_by_gradient` und Ähnliches wirken auf alle Submobjects).

#### Beispiel: Konstruktion / eine Transformation der ganzen Gruppe / `add`+`remove` / Färben nach Index / ein Gradient für die ganze Gruppe

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— Konstruktion: drei Formen zusammenpacken ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # der Parameter "*vmobjects"
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # die Methode "arrange(direction, buff)"
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— eine Transformation der ganzen Gruppe: die gesamte Menge bewegt sich gemeinsam ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # verschiebt die ganze Gruppe nach rechts und skaliert sie hoch

        # —— add / remove: Submobjects jederzeit hinzufügen und entfernen (die Beschriftung wird an Ort und Stelle aktualisiert, kein überlappender Text) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # die Methode "add(*vmobjects)"
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # die Methode "remove(*vmobjects)": das Quadrat herausnehmen
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— Indizierung und schrittweises Färben: vg[i] ist ein Submobject ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # Positionsindizierung
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— Stil der ganzen Gruppe: wirkt auf alle Submobjects gleichzeitig ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Beispiel 2: VDict —— der Container mit Namen ==========================
```

Was dieser Code tut: Zuerst werden Kreis, Quadrat und Dreieck in einer `VGroup` gepackt und mit `arrange(RIGHT)` horizontal ausgerichtet.

- Dann wird die ganze Gruppe gemeinsam `shift`+`scale`d, was zeigt, dass „eine Gruppe als eine Sache wirkt“.
- Dann fügt `add(Dot)` einen Punkt hinzu und `remove(vg[1])` nimmt das Quadrat heraus, sodass sich der Inhalt des Containers jederzeit ändern kann.
- Die zweite Gruppe besteht aus sieben Punkten, die über `vg2[0]`, `vg2[3]` und `vg2[-1]` rot/türkis/gold gefärbt werden, und schließlich erhält die ganze Gruppe `set_color_by_gradient`, um den Gesamteffekt zu zeigen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> Hinweis: `arrange` **legt die gesamte Gruppe neu aus**, nicht nur das hinzugefügte Element, daher ist nach `add` meist ein erneutes `arrange` nötig. Ein Stil für die ganze Gruppe ändert nur den Stil, nicht die relativen Positionen.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | die anfänglichen Schlüssel-Wert-Paare: ein Dictionary oder eine Liste `[("key", mob), ...]` (das Beispiel verwendet beides) |
| `show_keys` | `bool` | `False` | ob jeder Schlüssel als Text neben seinem Submobject angezeigt wird; das Beispiel vergleicht `True`/`False` |

Häufig verwendete Methoden: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; Submobjects mit einem **Schlüssel** abrufen (`vd["c"]`) — die Verwendung einer Positionsindizierung löst `KeyError: 2` aus.

#### Beispiel: Dictionary-Form / Listenform / Abrufen per Schlüssel / die drei Methoden zum Hinzufügen und Entfernen

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— Dictionary-Form + show_keys=True: der Schlüssel wird neben jedem Submobject angezeigt ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # die Parameter "mapping_or_iterable / show_keys"
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— Schlüssel-Wert-Listenform + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # der Parameter "mapping_or_iterable" erhält ein Iterable
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— Abrufen per Schlüssel: vd["c"] liefert dieses Submobject ——
        vd["c"].set_color(YELLOW)   # ein Submobject per Index/Schlüssel abrufen
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: jederzeit hinzufügen und entfernen (beachten Sie: per Schlüssel, nicht per Index) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # die Methode "add(mapping)"
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # die Methode "add_key_value_pair(key, value)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # Abrufen per Schlüssel: vd3["s2"]
        vd3.remove("t")   # die Methode "remove(key)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: die Submobjects auflisten und alle gemeinsam bewegen ——
        subs = vd3.get_all_submobjects()   # die Methode "get_all_submobjects()"
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Beispiel 3: DashedVMobject —— Strichelung =================================
```

Was dieser Code tut: Diese Beispielgruppe zeigt mehrere Möglichkeiten, `VDict` zu verwenden.

- Das erste verwendet das Dictionary `{"c": circle, "s": square}` mit `show_keys=True`, und der Schlüssel jeder Form erscheint daneben auf dem Bildschirm.
- Das zweite verwendet `[("tri", …), ("dot", …)]` mit `show_keys=False`.
- Dann ruft `vd["c"].set_color(YELLOW)` dieses Submobject per Schlüssel ab und färbt es um.
- Schließlich demonstrieren `add({"s2": …})`, `add_key_value_pair("c2", …)` und `remove("t")` das Hinzufügen und Entfernen, und die Anzahl aus `get_all_submobjects()` wird als Anzeige ausgegeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> Hinweis: Der durch `show_keys=True` hinzugefügte Schlüsseltext ist ebenfalls ein Submobject und wird zusammen mit den übrigen mit `arrange`/`shift` angeordnet bzw. verschoben; denken Sie beim Animieren daran, dass er ebenfalls in der Gruppe ist. `get_all_submobjects()` zählt den Schlüsseltext mit, daher kann die Anzahl größer sein als die „Anzahl der Formen“.

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | erforderlich | das zu strichlierende Objekt (nicht auf Geraden beschränkt; Kreise, Rechtecke und Kurven funktionieren ebenfalls) |
| `num_dashes` | `int` | `15` | Anzahl der Strichsegmente; das Beispiel vergleicht 10 / 40 |
| `dashed_ratio` | `float` | `0.5` | Anteil des festen Teils; `0.1` macht daraus eine gepunktete Linie |
| `dash_offset` | `float` | `0` | Startversatz (wo auf dem Pfad die Striche beginnen) |
| `color` | `ManimColor` | `WHITE` | Farbe |
| `equal_lengths` | `bool` | `True` | ob die Segmente gleich lang sind; `False` teilt nach Bogenlängenanteil auf (längere Segmente werden länger) |

#### Beispiel: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / eine andere Form

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— num_dashes: die Anzahl der Strichsegmente (10 gegenüber 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # die Parameter "vmobject / num_dashes"
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: der Anteil des festen Teils (0.5 gegenüber 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # der Parameter "dashed_ratio"
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: der Startversatz (wo auf dem Pfad die Striche beginnen) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # der Parameter "dash_offset", standardmäßig 0
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: die Segmente sind ungleich lang (die langen folgen weiterhin dem Bogenlängenanteil) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # der Parameter "equal_lengths"
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— nicht auf Kreise beschränkt: jedes Vektorobjekt kann gestrichelt werden ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Beispiel 4: VectorizedPoint —— der unsichtbare Anker ====================
```

Was dieser Code tut: Derselbe Bogen wird verwendet, um mehrere Parametervergleiche nacheinander zu demonstrieren.

- `num_dashes` ist 10 und 40, um die Anzahl der Strichsegmente zu zeigen.
- `dashed_ratio` ist 0.5 und 0.1, wobei Letzteres eine gepunktete Linie ergibt.
- `dash_offset` ist 0 und 0.5, wodurch die Striche als Ganzes entlang des Pfads verschoben werden.
- `equal_lengths=False` teilt nach Bogenlängenanteil auf, sodass längere Segmente länger werden.
- Schließlich wird auch ein Rechteck gestrichelt, was zeigt, dass es nicht vom Formtyp abhängt.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> Hinweis: `dashed_ratio` ist „der Anteil eines Segments, der durchgezogen ist“, daher wirkt `num_dashes=20, dashed_ratio=0.5` dichter. `equal_lengths=False` zeigt bei einem Objekt mit gleichen Bogenlängen wie einem Kreis keinen Unterschied und wird erst bei einer Ellipse oder einem gekrümmten Pfad sichtbar.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | die Position des Punkts |
| `color` | `ManimColor` | `BLACK` | Farbe (standardmäßig Schwarz, daher nahezu unsichtbar) |
| `fill_opacity` | `float` | `0` | Füllopazität; das Beispiel setzt `1.0`, um daraus einen kleinen sichtbaren Punkt zu machen |
| `stroke_width` | `float` | `0` | Konturbreite; das Beispiel setzt `0` (nur Füllung) |
| `artificial_width` | `float` | `0.01` | die **gemeldete Breite** (sie beeinflusst `p.width` und die Ausrichtungsmathematik, nicht die tatsächlich gezeichnete Größe); das Beispiel verwendet `0.8` |
| `artificial_height` | `float` | `0.01` | die gemeldete Höhe; das Beispiel verwendet `0.5` |

Methoden: `get_location()`, `set_location(new_loc)`. Es wird häufig als Positionierungsanker oder Ausrichtungsreferenz verwendet.

#### Beispiel: standardmäßig unsichtbar / die gemeldete Größe aufblähen / zu einem sichtbaren Punkt werden / ihn als Anker bewegen

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— Standard: vollständig unsichtbar, aber er belegt eine sehr kleine "gemeldete Größe" ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # der Parameter "location"
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: die "gemeldete Größe" aufblähen ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # die Parameter "artificial_width / artificial_height"
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: er kann auch als kleiner sichtbarer Punkt gezeichnet werden ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # die Parameter "color / fill_opacity / stroke_width"
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: ihn als Anker bewegen ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # die Methode "set_location(new_loc)"
        win.play(FadeIn(target), run_time=0.9)

        # —— den Anker verwenden, um ein anderes Objekt zu positionieren: den Kasten dorthin bewegen, wo er jetzt ist ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # die Methode "get_location()"
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster


# ===== Beispiel 5: CurvesAsSubmobjects —— Aufteilen in Segmente ============
```

Was dieser Code tut:

- Der erste Punkt verwendet die Standardparameter und es erscheint nichts auf dem Bildschirm, aber der graue Kasten, der aus seinen `p.width`/`p.height` gezeichnet wird, markiert seine „gemeldete Größe“ (0.01×0.01).
- Der zweite Punkt bläst `artificial_width`/`artificial_height` auf 0.8×0.5 auf und der graue Kasten ist deutlich größer — was zeigt, dass diese beiden Parameter nur die **gemeldete Größe** ändern, nicht die Darstellung.
- Erst wenn der dritte Punkt `color=RED, fill_opacity=1` aktiviert, wird er als kleiner sichtbarer Punkt gezeichnet.
- Schließlich verschiebt `p.set_location(...)` den ersten Punkt nach unten links, und `box.animate.move_to(p.get_location())` lässt den grauen Kasten folgen, was „Anker + Positionierung über `get_location()`“ demonstriert.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> Hinweis: Standardmäßig ist er sowohl unsichtbar als auch nur 0.01 groß; wenn er einer `VGroup` hinzugefügt und `arrange`d wird, sollte man nicht erwarten, dass er Abstand schafft — um Abstand zu erhalten, erhöhen Sie `artificial_width/height`.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | erforderlich | das zu zerlegende Objekt; die Anzahl der resultierenden Submobjects = seine Anzahl an Teilkurvensegmenten (das Beispiel gibt die Segmentanzahl aus) |

Teilt jedes Teilkurvensegment eines zusammengesetzten Pfadobjekts in ein separates Submobject auf, was für die Behandlung pro Segment praktisch ist (Animation pro Segment, Färbung pro Segment).

#### Beispiel: Aufteilen eines Kreises + Färben pro Segment + Bewegen pro Segment + Farbe pro Segment bei einem `Star`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die Manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # schreibt den Titel

        # —— ein Kreis besteht aus mehreren Bézier-Kurvensegmenten: nach dem Aufteilen lassen sie sich einzeln zählen ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # der Parameter "vmobject"
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— Färben pro Segment: jedes Segment ist ein separates Submobject ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— Animation pro Segment: jedes Segment ein wenig auseinanderschieben, was ihre Unabhängigkeit zeigt ——

        # —— ein komplexeres Objekt aufteilen: die mehrsegmentigen Geraden eines `Star` lassen sich ebenfalls pro Segment färben ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # der Parameter "vmobject"
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— Gradient auf den aufgeteilten Segmenten: Färben pro Segment ist praktischer ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # halten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut:

- Ein Kreis wird an `CurvesAsSubmobjects` übergeben und die Beschriftung gibt die Anzahl der Segmente aus (die 8 Bézier-Kurvensegmente eines Kreises).
- Dann färbt `cs[i].set_color(...)` jedes Segment anders und `cs[i].shift(...)` schiebt jedes ein wenig auseinander, was ihre Unabhängigkeit zeigt.
- Die zweite Gruppe teilt einen `Star` (10 gerade Segmente) auf, die Beschriftung gibt die Segmentanzahl auf dieselbe Weise aus, und schließlich erhalten die aufgeteilten Segmente einen Gradienten für die ganze Gruppe.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> Hinweis: Die aufgeteilten Submobjects **sind weiterhin die ursprünglichen Kurvensegmente** (nur als separate Objekte), daher zerfallen sie, wenn sie als Ganzes `shift`ed werden — was auch ihr häufigster Verwendungszweck ist (für „auseinanderfliegende Segmente / Hervorheben pro Segment“).

---

Siehe auch: [Grundformen](01-Grundformen-1-Bögen-Kreise-und-Punkte.md) · [Polygone und Sterne](03-Polygone-und-Sterne-1-die-Polygram-Familie.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
