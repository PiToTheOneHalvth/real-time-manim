# Linien und Pfeile (2): die Basisklasse für Spitzen und sieben Pfeilspitzenformen

Anknüpfend an [Linien und Pfeile (1)](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md): `TipableVMobject` ist die Basisklasse jedes Objekts, das „eine Pfeilspitze aufnehmen kann“ (`Line` / `Arrow` / `Arc` / `Circle` erben alle davon). Diese Seite behandelt zuerst seine drei Konstruktorparameter und die beiden Methoden `add_tip` / `get_tip` und stellt dann die sieben austauschbaren Spitzenformen vor (`mobject/geometry/tips.py`).

Spitzen sind benutzerdefinierte Kurven und durchlaufen den generischen Bézier-Fallback – die Spitzen-Basisklasse und die sieben Pfeilspitzenformen wurden rendermäßig verifiziert (2026-10-11), und beide Beispiele auf dieser Seite wurden gerendert und verifiziert.

## Parameter

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | Spitzenlänge (bei der Konstruktion angegeben; `add_tip(tip_length=)` kann sie überschreiben) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | Normalenvektor der Ebene, in der die Spitze liegt; **nicht ändern** |
| `tip_style` | `dict \| None` | `None` | ein Dict mit Überschreibungen des Spitzenstils, normalerweise `None` |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) eine **fertige Spitzeninstanz** direkt übergeben – eines von diesem und `tip_shape` wählen |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) die **Klasse selbst** übergeben (ohne Klammern), z. B. `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) die bei der Konstruktion angegebene Spitzenlänge überschreiben |
| `tip_width` | `float \| None` | `None` | (`add_tip`) die Spitzenbreite überschreiben |
| `at_start` | `bool` | `False` | `True` = die Spitze am **Anfang** installieren (standardmäßig kommt sie ans ferne Ende) |

> **Rückgabe**: `add_tip(...)` gibt das Objekt selbst zurück (verkettbar, funktioniert mit `.animate`); `get_tip()` gibt das Spitzenobjekt zurück – beachten Sie, dass es **keine Argumente** nimmt (es ist nicht `get_tip(0)`), und bei zwei Spitzen gibt es die am fernen Ende zurück; um alle auf einmal zu erhalten, verwenden Sie `get_tips()` (zurückgegeben in der Reihenfolge, in der sie installiert wurden). `TipableVMobject` wird normalerweise nicht direkt instanziiert; stattdessen rufen Sie seine Methoden auf einem fertigen Objekt wie `Line` / `Arc` auf.

#### Beispiel: Spitzen auf Linien und Bögen installieren, abrufen und austauschen

Fünf Zeilen:

- die erste ist eine nackte **spitzenlose** Linie;
- bei der zweiten wird bei der Konstruktion `tip_length=0.6` gesetzt, dann installiert `add_tip()` eine Spitze und `get_tip()` holt sie zurück und färbt sie gelb (was beweist, dass sie abgerufen wurde);
- die dritte installiert die Spitze mit `at_start=True` am linken Ende;
- die vierte übergibt mit `tip=` eine fertige quadratische Spitze;
- rechts bekommt außerdem ein Bogen an seinem Ende eine Spitze.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        # —— Linien haben standardmäßig keine Spitze, add_tip() installiert eine an Ort und Stelle ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line hat standardmäßig keine Spitze
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=1.2)   # die nackte Linie + Beschriftung zeichnen

        # —— tip_length wird bei der Konstruktion angegeben; get_tip() holt das Spitzenobjekt zurück ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # tip_length bei der Konstruktion angeben
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # die Beschriftung befindet sich darunter
        win.play(Create(ln2), run_time=1.0)   # zuerst die nackte Linie zeichnen
        win.play(ln2.animate.add_tip(), run_time=1.0)   # die Spitze mit tip_length=0.6 installieren
        tip = ln2.get_tip()   # die gerade installierte Spitze zurückholen (get_tip nimmt keine Argumente)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.9)   # die Spitze gelb färben, um zu zeigen, dass sie abgerufen wurde

        # —— at_start: die Spitze am Anfang installieren ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # der Anfang liegt links
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.9)   # zuerst die nackte Linie zeichnen
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=1.0)   # die Spitze am linken Ende installieren

        # —— tip=: eine fertige Spitzeninstanz direkt übergeben ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # gleich wird eine quadratische Spitze installiert
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # die Beschriftung befindet sich darunter
        win.play(Create(ln4), run_time=0.9)   # zuerst die nackte Linie zeichnen
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=1.0)   # die fertige quadratische Spitzeninstanz installieren

        # —— jeder Bogen kann ebenfalls eine Spitze aufnehmen (eine Pfeilspitze am Ende des Bogens) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # ein Bogen oben rechts
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=1.0)   # zuerst den Bogen zeichnen
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=1.0)   # eine Spitze am Ende des Bogens installieren + Beschriftung
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die ersten vier Zeilen führen durch die vier Möglichkeiten, `add_tip` zu verwenden.

- Eine nackte Linie hat keine Spitze.
- Eine Spitze mit der bei der Konstruktion festgelegten Länge `0.6` (`get_tip()` holt sie zurück und färbt sie gelb, sodass sichtbar wird, dass sie „abgerufen wurde“).
- `at_start=True` installiert die Spitze am anderen Ende.
- `tip=ArrowSquareTip(...)` installiert eine fertige Instanz.

Die rechte Seite zeigt, dass „Spitzen nicht nur zu Linien gehören“: Ein `Arc` bekommt eine Spitze an seinem Ende, wobei die Beschriftung `tip_length=0.3` ausweist.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> Hinweis:
>
> - `get_tip()` nimmt **keine Argumente** (jede alte Referenz, die `get_tip(0)` zeigt, ist falsch); für alle Spitzen verwenden Sie `get_tips()`.
> - `tip=` nimmt eine **Instanz**, während `tip_shape=` eine **Klasse** nimmt – schreiben Sie `tip_shape=ArrowSquareTip` ohne Klammern und `tip=ArrowSquareTip(length=0.42)` mit Klammern.
> - Wenn eine `tip_length` zur Konstruktionszeit und `add_tip(tip_length=)` beide vorkommen, gewinnt Letzteres.
> - `Line` ist standardmäßig nackt und ohne Spitze; `Arrow` ist das Objekt, das mit einer Spitze ausgeliefert wird – warten Sie nicht darauf, dass bei einer `Line` von selbst eine Spitze erscheint.

### Die sieben Spitzenformen: gültige Werte für tip_shape

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | hohl `0` / gefüllt `1` | ob sie gefüllt ist; beachten Sie, dass `StealthTip` standardmäßig **gefüllt** ist (`1`) |
| `stroke_width` | `float` | hohl `3` / gefüllt `0` | Konturbreite, komplementär zur Füllung |
| `length` | `float` | `0.35` (`0.175` für `StealthTip`) | Spitzenlänge; bei den gefüllten Versionen wird sie über `**kwargs` weitergegeben (verifiziert: `ArrowTriangleFilledTip(length=0.5)` wirkt) |
| `width` | `float` | `0.35` | Spitzenbreite; nur `ArrowTriangleTip` führt sie explizit auf, die anderen Formen haben „Länge gleich Breite“ oder nehmen sie über `**kwargs` an |
| `start_angle` | `float` | `PI` | Ausrichtung der Spitze (Bogenmaß); **nicht ändern** |

> **Rückgabe**: die Spitzenklasse selbst (eine Unterklasse von `ArrowTip`; `ArrowTip` erbt von `VMobject`). Die sieben kommen paarweise – hohle Versionen sind `fill_opacity=0 + stroke_width=3` und gefüllte Versionen sind `fill_opacity=1 + stroke_width=0`; die einzige Ausnahme ist `StealthTip`, das keine zugehörige hohle Version hat, gefüllt ausgeliefert wird und kürzer und kleiner ist.

#### Beispiel: sieben Spitzen Zeile für Zeile verglichen

Sieben blaue Pfeile mit denselben Parametern (`buff=0`, `stroke_width=6`), bei denen jeweils nur `tip_shape=` geändert wird, wobei die Klassennamen rechts aufgeführt sind. Beachten Sie, dass `tip_shape` eine **Klasse** nimmt (keine Klammern); `StealthTip` ist eine kurze gefüllte Spitze, und die drei Gruppen von `Arrow*Tip` kombinieren jeweils eine hohle und eine gefüllte Version.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # die sieben Spitzenklassennamen
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # die sieben Klassen selbst (Klassen übergeben, keine Instanzen)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # y-Koordinaten der sieben Zeilen
        for name, shape, y in zip(names, shapes, ys):   # Zeile für Zeile zeichnen: Pfeil + Klassenname rechts
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape nimmt eine "Klasse", ohne Klammern
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=1.0)   # den Pfeil + die Beschriftung mit dem Klassennamen zeichnen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `zip` richtet drei Listen aus – Klassennamen, Klassen und y-Koordinaten – und läuft über sieben Zeilen; jede Zeile ist ein blauer Pfeil mit denselben Parametern, dessen einzige Variable `tip_shape=` ist, wobei der Klassenname rechts angebracht ist. Sie lassen sich auf einen Blick vergleichen: `StealthTip` ist gefüllt und hat die kürzeste Spitze; die Gruppen Dreieck / Kreis / Quadrat setzen jeweils die hohle Version (dünne Kontur) oben und die gefüllte Version (massiv) unten.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> Hinweis: `tip_shape=` nimmt eine **Klasse, keine Instanz** – wenn Sie `tip_shape=ArrowSquareTip()` (mit Klammern) schreiben, sollten Sie zu `tip=ArrowSquareTip(...)` wechseln. Um die Standardspitze eines `Arrow` auf eine bestimmte Form zu ändern, genügt `Arrow(..., tip_shape=...)` (genau das macht dieses Beispiel); beim massenhaften Wechseln von Stilen ist es am einfachsten, `tip_shape` in einer Variable zu speichern und diese zu übergeben.

---

Siehe auch: [Linien und Pfeile](02-Linien-und-Pfeile-1-Liniensegmente-gestrichelte-Linien-und-Pfeile.md) · [Winkel und Callout-Boxen](04-Winkel-und-Callout-Boxen-1-Winkel-und-Hervorhebungsboxen.md) · [VMobject-Stile](07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md)
