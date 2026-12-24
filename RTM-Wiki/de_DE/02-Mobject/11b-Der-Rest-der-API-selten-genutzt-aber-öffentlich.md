# Der Rest der API: selten genutzt, aber öffentlich

Abschließende Kleinigkeiten: Bitmap-Export, Umsortieren von Submobjects, familienweite Operationen und das Abgreifen von Punkten entlang eines Pfads. Die drei renderbaren Gruppen haben jeweils ein Beispielvideo; bei den beiden, die **nicht gerendert werden können**, steht der Grund im Abschnitt ausgeschrieben, ohne leeren Video-Platz.

## Parameter

### get_image / show / save_image — kann nicht gerendert werden

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `camera` | `Camera` oder `None` | `None` | eigene Kamera |
| `name` | `str` oder `None` | `None` | Dateiname (ohne Endung); standardmäßig der Name des Objekts |

> **Rückgabe**: `get_image` liefert ein PIL-`Image`; `show` öffnet einen Bildbetrachter; `save_image(name)` speichert unter `name.png` im aktuellen `video_dir`. Wie in den Docs vorgesehen, eignen sie sich zum Debuggen von „wie sieht dieses Ding eigentlich aus".

**Warum es kein Video gibt**: in der Implementierung von manim 0.21 referenzieren diese drei Methoden intern `Camera`, **ohne es zu importieren** (ein Upstream-Bug), daher wirft ein direkter Aufruf `NameError: name 'Camera' is not defined` — RTM und die Stock-Engine **stürzen im Test identisch ab**, es gibt kein Bild zu rendern, deshalb hat dieser Abschnitt kein Video.

Workaround: für ein Bitmap nutzt man direkt die Ausgabe der Render-Pipeline (ein von RTM aufgezeichneter Frame / ein von `manim` mit `-s` gespeicherter Frame) oder zeichnet selbst aus dem Punkt-Array.

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (auf beiden Engines identisch)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | berechnet den Sortierschlüssel aus einem Punkt (`sort`) |
| `submob_func` | callable oder `None` | `None` | berechnet den Sortierschlüssel direkt aus einem Submobject, **hat Vorrang** |
| `recursive` | `bool` | `False` | ob in Submobjects rekursiv abgestiegen wird |

> **Rückgabe**: das Objekt selbst. Es ordnet die Liste `submobjects` um, was direkt die Zeichenreihenfolge und die von `arrange` verwendete Reihenfolge beeinflusst: `sort` sortiert standardmäßig nach Mittelpunkt-x, `shuffle` randomisiert, `invert` kehrt um.

#### Beispiel: vier Umsortierungen in Folge

Fünf verstreute farbige Quadrate: `sort` (nach Position) → `invert` (umkehren) → geseedetes `shuffle` (zufällig) → `sort(submob_func=...)` (nach Farbname), wobei `arrange` nach jedem Schritt die neue Reihenfolge zeigt.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene „self" an das RTM-Fenster „win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # fünf Farben
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # fünf verschiedene verstreute Positionen
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # zuerst verstreuen
        self.add(v)   # zur Szene hinzufügen
        win.play(Wait(0.9))   # pausieren, um die anfänglichen verstreuten Positionen zu sehen
        v.sort()   #sort: ordnet die Liste von links nach rechts nach der aktuellen Mittelpunkt-x um
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # in Listenreihenfolge ausrichten: Farben nach Position geordnet
        v.invert(recursive=False)   #invert: kehrt die Listenreihenfolge um
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # die Reihenfolge ist vollständig umgedreht
        random.seed(7)   # Zufallsseed fixieren für Reproduzierbarkeit
        v.shuffle(recursive=False)   #shuffle: randomisieren
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # zufällige Reihenfolge
        v.sort(submob_func=lambda m: str(m.color))   #submob_func hat Vorrang: nach Farbnamen sortieren
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # Farbnamen von A bis Z
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: fünf farbige Quadrate werden zunächst über das Raster verstreut, dann ändert sich die Listenreihenfolge viermal in Folge.

- `sort()` ordnet die Liste nach der aktuellen **Mittelpunkt-x** um, daher stimmen nach `arrange` die Farben von links nach rechts mit den Positionen von links nach rechts überein.
- `invert()` dreht die gesamte Liste um; nach dem erneuten Ausrichten ist die Reihenfolge gespiegelt.
- `shuffle()` randomisiert (das Beispiel fixiert die Zufallsfolge vorher mit `random.seed(7)`, damit zwei Engines / zwei Läufe übereinstimmen).
- Schließlich nutzt `sort(submob_func=lambda m: str(m.color))` den **vorrangigen** Submobject-Schlüssel — sortiert nach Farbnamen alphabetisch zu BLUE→GREEN→PURPLE→RED→YELLOW.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> Hinweis: die drei Methoden ändern die **Listenreihenfolge** (was sowohl die Zeichenreihenfolge als auch `arrange` beeinflusst) und berühren nie Koordinaten; `shuffle` ohne Seed liefert jedes Mal ein anderes Ergebnis.
>
> `recursive=True` ordnet auch die Listen innerhalb der Submobjects um.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | wird einmal für jeden Nachfahren **mit Punkten** aufgerufen |

> **Rückgabe**: das Objekt selbst. Ruft `func` auf sich selbst und auf jedem Nachfahren mit Punkten auf, was praktischer ist, als eine Schleife zu schreiben.

#### Beispiel: Umstylen in großem Stil

Drei Quadrate und zwei Kreise stylen jeweils ihre Konturen in großem Stil mit einer einzigen `apply_to_family`-Zeile um — drei Zeilen weniger als eine `for m in ...`-Schleife.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene „self" an das RTM-Fenster „win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # drei Quadrate
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # zur Szene hinzufügen
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # wird einmal für jedes Mitglied mit Punkten aufgerufen
        win.play(FadeIn(v), run_time=0.9)   # Quadrate mit dicken Konturen blenden ein
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # zwei Kreise
        self.add(g)   # zur Szene hinzufügen
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # funktioniert auch für die Kreise
        win.play(FadeIn(g), run_time=0.9)   # Kreise mit roten dicken Konturen blenden ein
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: eine Reihe aus drei Quadraten bekommt auf einmal dickere Konturen durch `apply_to_family(lambda m: m.set_stroke(width=6))`; die beiden Kreise darunter bekommen ebenfalls mit einer einzigen Zeile rote dicke Konturen. Der Callback wird **nur an Mitglieder mit Punkten** geschickt (Container selbst erhalten ihn nicht), äquivalent zur handgeschriebenen Schleife `for m in v.family_members_with_points(): f(m)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> Hinweis: der Callback erhält **jedes Mitglied der Familie, das Punkte hat** — auch sich selbst (wenn es Punkte hat). Er gibt kein neues Objekt zurück; er ändert den Zustand an Ort und Stelle.
>
> Für „Massenänderungen in jedem Frame" nutzt man stattdessen einen updater.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | Anzahl der Segmente, in die geschnitten wird (nur `get_pieces`) |
| `alpha` | `float` | — | Pfad-Proportion 0~1 (nur `point_from_proportion`) |
| `point` | point | — | der Zielpunkt, der zurück in eine Proportion invertiert wird (nur `proportion_from_point`) |

> **Rückgabe**: `get_start` / `get_end` liefern den **ersten / letzten Vertex**; `point_from_proportion` / `proportion_from_point` sind die allgemeinen Einstiegspunkte für „einen Punkt entlang einer Kurve abgreifen", und die **Basisklasse wirft `NotImplementedError`**, während `Line` / `Arc` / `VMobject` und Verwandte sie implementieren; `get_pieces(n)` schneidet das Objekt in eine Gruppe aus n Segmenten. Die ersten argumentlosen Methoden liefern `np.ndarray` / `tuple`.

#### Beispiel: Punkte entlang einer Linie abgreifen und Segmente schneiden

Der erste und der letzte Vertex der Linie, ein roter Punkt bei 25 %, `get_pieces(4)` in vier gradientenfarbige Segmente geschnitten; auf dem Kreis den 25-%-Punkt abgreifen und mit `proportion_from_point` zurück in eine Proportion (`0.25`) invertieren.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet die manim-Szene „self" an das RTM-Fenster „win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # ein Liniensegment
        self.add(line)   # zur Szene hinzufügen
        print("get_start =", line.get_start().round(2))   # erster Vertex
        print("get_end =", line.get_end().round(2))   # letzter Vertex
        p = line.point_from_proportion(0.25)   # 25 % entlang des Pfads
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # mit einem Punkt markieren
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # in 4 Segmente schneiden
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # zur Szene hinzufügen
        win.play(FadeIn(pieces), run_time=1.0)   # die vier Gradientensegmente erscheinen
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # Kreis: einen Punkt auf einer Kurve abzugreifen ist intuitiver
        self.add(c)   # zur Szene hinzufügen
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # zurück in eine Proportion invertieren
        win.play(FadeIn(c), run_time=0.9)   # der Kreis blendet ein
        win.play(Wait(1.6))   # 1.6s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: die `get_start` / `get_end` der gelben Linie geben die Koordinaten des ersten und letzten Vertex aus; `point_from_proportion(0.25)` greift den Punkt 25 % entlang des Pfads ab und markiert ihn mit einem roten Punkt (ein Viertel des Weges von links auf der Linie); `get_pieces(4)` schneidet die Linie in vier Segmente, färbt sie mit einem Gradienten und blendet sie ein — die vier Segmente haben alle unterschiedliche Farben.

Der Kreis unten rechts demonstriert das Abgreifen eines Punkts auf einer Kurve und dessen **Invertierung**: `point_from_proportion(0.25)` greift einen Punkt ab, und `proportion_from_point(q)` berechnet die Proportion exakt zu `0.25` zurück.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> Hinweis: `get_start` / `get_end` werfen bei Objekten ohne Punkte (eine leere `Group`); prüfe zuerst `has_points()`.
>
> `point_from_proportion` greift den Punkt über die **kumulative Bogenlänge** ab, was bei gleichförmigen Pfaden wie `Line` / `Arc` / `Circle` der Intuition entspricht; `proportion_from_point` verlangt, dass der Punkt **tatsächlich auf dem Pfad liegt** (auf einem `Circle` liefert es gemessen 0.25, aber schon leicht daneben wirft es `ValueError: does not lie on this curve`).

### mobject/utils.py Renderer-Basisklassen-Factories — keine Visualisierung

```python
def get_mobject_class() -> type           # die Mobject-Basisklasse des aktuellen Renderers
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| (keine Parameter) | — | — | liefert die entsprechende Basisklasse für den aktuellen Renderer |

**Warum es kein Video gibt**: diese drei Funktionen liefern **Klassenobjekte** (`Mobject` / `VMobject` / `PMobject`) und erzeugen selbst kein Bild; sie taugen nur zum Ausgeben. Sie existieren für Manims eigenen Code und für Plugin-Autoren, und **normale Animationsskripte brauchen und sollten sie weder aufrufen**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

Siehe auch: [Messung](03-Messung-Größen-und-Positionen-lesen.md) | [Bildschirm-Frame und Banner](11-Bildschirmrahmen-und-das-Markenbanner.md)
