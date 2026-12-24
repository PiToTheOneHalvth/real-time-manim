# VectorScene

Eine Lehrszene zur linearen Algebra zum Zeichnen von Vektoren, Schreiben von Koordinaten und Beschriften von Basisvektoren auf einer Zahlenebene; für das Spiel mit Gittertransformationen siehe [LinearTransformationScene](05-LinearTransformationScene.md). Beim Testen mit RTM funktioniert jede Methode mit einer abspielbaren Animation.

Vorab eine allgemeine Voraussetzung: Die von `add_plane()` zurückgegebene Ebene wird **nicht** automatisch an `self.plane` gehängt, während `get_vector` / `add_vector` `self.plane` lesen müssen.

Daher folgt in den Beispielen jedem `add_plane` unmittelbar `self.plane = plane`, um die Ebene von Hand anzuhängen, und im eigenen Code sollte man genauso verfahren.

## Parameter

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | Konturstärke der Basisvektoren (der von `get_basis_vectors` erzeugten `i_hat` / `j_hat`); **akzeptiert** positive Zahlen, die Beispiele stellen `6.0` und `2.0` gegenüber, kleiner ist dünner |
| `**kwargs` | `Any` | — | wird an `Scene.__init__` weitergegeben (`random_seed` und so weiter, siehe [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)) |

> **Rückgabe**: keine (konstruiert eine Instanz).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | bei `True` spielt es den Auftritt des Gitters / der Achsen mit `Create` ab (intern `self.play`, daher unter RTM zuerst `self.play = win.play` setzen) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | nur `add_axes`: Achsenfarbe, **akzeptiert** jede Farbe |
| `**kwargs` | `Any` | — | nur `add_plane`: wird an `NumberPlane` weitergegeben (z. B. `x_range`, `y_range`) |

> **Rückgabe**: `add_plane` liefert eine `NumberPlane` (daran denken, `self.plane = ...` von Hand zu setzen), `add_axes` liefert `Axes`.

#### Beispiel: Ändern der Konstruktorparameter und von `add_plane`

Dieselbe Szene zweimal ausgeführt, wobei nur der Konstruktorparameter `basis_vector_stroke_width` getauscht wird: zuerst das Gitter mit `Create` zeichnen, dann zum Zeichnen der Achsen wechseln und schließlich die Basisvektoren auf den Bildschirm bringen, um den Unterschied der Konturstärke zu sehen.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den oberen Beschriftungstext sofort aus, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # Unterklassen verringern ihn, um die Basisvektoren dünner zu sehen
    TAG = ""       # Unterklassen tragen die Konturstärke-Zahl für den Titel ein

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # übergibt "basis_vector_stroke_width" an VectorScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        self.play = win.play   # add_plane / add_axes rufen intern self.play auf, daher zuerst an das Fenster anbinden
        cap = Text("", font_size=28, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später getauscht)
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(cap)   # zur Szene hinzufügen

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # die Gitterebene mit Create zeichnen
        self.plane = plane   # get_vector / add_vector lesen beide self.plane, daher von Hand anhängen
        win.play(Wait(1.2))   # 0,6 s pausieren

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # das Gitter entfernen
        self.add_axes(animate=True, color=WHITE)   # die Achsen mit Create zeichnen
        win.play(Wait(0.9))   # 0,5.5 s pausieren

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # i_hat / j_hat auf den Bildschirm bringen, in der Konturstärke des Konstruktors
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen




```

Was dieser Code tut: Der erste Clip (Konturstärke 6.0) verwendet `add_plane(animate=True)`, um das Gitter mit `Create` zu zeichnen, und hängt es von Hand an `self.plane`; nachdem das Gitter entfernt wurde, zeichnet er mit `add_axes(animate=True, color=WHITE)` die Achsen und bringt schließlich die Standard-`i_hat`/`j_hat` auf den Bildschirm — die Dicke der Basisvektoren ist der Konstruktorparameter. Der zweite Clip ist bis auf die Konturstärke `2.0` Wort für Wort gleich, und beide Clips werden für den Vergleich zu einem Video zusammengefügt.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> Hinweis: `self.plane = plane` nicht vergessen (`get_vector` / `add_vector` / `label_vector` lesen es alle). Nachdem `add_axes` die Achsen gezeichnet hat, führt das Beispiel bewusst `self.remove(plane)` aus, bevor es sie zeichnet, damit sich die beiden Schritte im Frame nicht überlagern. `basis_vector_stroke_width` wirkt nur auf `get_basis_vectors()` (und auf die Basisvektoren, die beim Start der Szene automatisch auf den Bildschirm gebracht werden), nicht auf die Konturstärke der Achsen.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | der Vektor: eine Koordinatenliste `[2, 1]` oder ein fertiges `Arrow`-Objekt |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | Vektor-Farbe, **akzeptiert** jede Farbe |
| `animate` | `bool` | `True` | ob er mit `GrowArrow` auftritt (intern `self.play`, daher unter RTM zuerst `self.play = win.play` setzen) |
| `numerical_vector` | `Vector3DLike` | — | nur `get_vector`: aus Koordinaten einen `Arrow` bauen |
| `**kwargs` | `Any` | — | wird an `Arrow` / die Animation weitergegeben |

> **Rückgabe**: beide liefern einen `Arrow`; `add_vector` fügt ihn der Szene hinzu und registriert ihn in `moving_vectors`, während `get_vector` ihn **nur baut und nicht hinzufügt** — wann `self.add` folgt, bleibt einem selbst überlassen.

#### Beispiel: Ändern von `add_vector` / `get_vector`

Auf einem Gitter: `add_vector` fügt einen gelben Vektor hinzu, der automatisch eintritt, während `get_vector` einen weiteren baut, den man von Hand mit `self.add` hinzufügt.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den oberen Beschriftungstext sofort aus, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        self.play = win.play   # add_vector ruft intern self.play auf, daher zuerst an das Fenster anbinden
        cap = Text("", font_size=28, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später getauscht)
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(cap)   # zur Szene hinzufügen
        plane = self.add_plane(animate=False)   # das Gitter direkt auf den Bildschirm bringen
        self.plane = plane   # get_vector / add_vector lesen beide self.plane, daher von Hand anhängen

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # den Vektor aus Koordinaten bauen, mit GrowArrow eintreten
        win.play(Wait(1.5))   # 0,8 s pausieren

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # nur den Arrow bauen: nicht zur Szene hinzugefügt, nicht registriert
        self.add(arrow)   # selbst entscheiden, wann er hinzugefügt wird
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Nachdem das Gitter auf den Bildschirm gebracht und an `self.plane` gehängt wurde, ruft er zuerst `add_vector([2, 1], animate=True)` auf — baut einen gelben Pfeil aus den Koordinaten und lässt ihn mit `GrowArrow` herauswachsen; anschließend baut `get_vector([-2, 1])` nur ein weißes Pfeilobjekt, und in der Szene ändert sich nichts, bis `self.add(arrow)` von Hand aufgerufen wird, woraufhin es erscheint. Am Ende liegen zwei Vektoren nebeneinander in einem Frame und zeigen direkt den Unterschied zwischen den beiden Methoden beim „fügt es hinzu, spielt es eine Animation ab“.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> Hinweis: Bei `add_vector` ist `animate` standardmäßig `True` (`get_vector` spielt überhaupt keine Animation ab); für „zuerst bauen, später auf den Bildschirm bringen“ verwendet man `get_vector` + ein eigenes `self.add`. `color` wirkt nur, wenn man Koordinaten übergibt (statt eines fertigen `Arrow`). Beide Methoden lesen `self.plane`, also nicht vergessen, es von Hand anzuhängen.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | der zu beschriftende Vektor / der Vektor, für den Koordinaten geschrieben werden (ein bereits in der Szene befindlicher `Arrow`) |
| `label` | `ManimTextLabel \| str` | — | Beschriftungsinhalt; **ein einzelnes Zeichen wird als Buchstabe mit Pfeil gesetzt** (das `v` im Beispiel), mehrere Zeichen werden wie üblich horizontal gesetzt |
| `animate` | `bool` | `True` | nur `label_vector`: ob er mit `Write` auftritt (intern `self.play`, daher unter RTM zuerst `self.play = win.play` setzen) |
| `at_tip` | `bool` | `False` | nur `get_vector_label`: die Beschriftung an der Pfeilspitze platzieren |
| `direction` | `str` | `"left"` | nur `get_vector_label`: auf welcher Seite des Vektors sie platziert wird, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | nur `get_vector_label`: ob sie entlang der Richtung des Vektors geneigt wird |
| `color` | `ParsableManimColor \| None` | `None` (folgt dem Vektor) | nur `get_vector_label`: Farbe der Beschriftung |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | nur `get_vector_label`: Skalierung der Beschriftung, das Beispiel verwendet `1.0` |
| `**kwargs` | `Any` | — | wird an `Matrix` / die Beschriftungserstellung / die Animation weitergegeben |

> **Rückgabe**: `write_vector_coordinates` liefert eine `Matrix` (eine Spaltenmatrix, die auch zur Vordergrundebene hinzugefügt wird); `label_vector` / `get_vector_label` liefern ein Beschriftungs-mobject — erstere spielt eine Animation ab und registriert es, letztere **baut es nur**, also selbst `self.add` aufrufen.

#### Beispiel: Ändern von `write_vector_coordinates` / `label_vector`

Ein Vektor erledigt nacheinander drei Dinge: die Spaltenmatrix `[2, 1]` schreiben, mit `label_vector` eine Beschriftung anbringen (ein einzelnes Zeichen, als Buchstabe mit Pfeil gesetzt) und mit `get_vector_label` eine weitere Beschriftung an der Spitze bauen und von Hand hinzufügen.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den oberen Beschriftungstext sofort aus, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        self.play = win.play   # mehrere Methoden unten rufen intern self.play auf, daher zuerst an das Fenster anbinden
        cap = Text("", font_size=28, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später getauscht)
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(cap)   # zur Szene hinzufügen
        plane = self.add_plane(animate=False)   # das Gitter direkt auf den Bildschirm bringen
        self.plane = plane   # add_vector liest self.plane, daher von Hand anhängen
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # zuerst braucht man ein Vektorobjekt

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # die Spaltenmatrix [2, 1] schreiben und in der Vordergrundebene registrieren
        win.play(Wait(1.5))   # 0,8 s pausieren

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # neben dem Vektor eine Beschriftung mit Write schreiben; ein einzelnes Zeichen wird als Pfeilbuchstabe v gesetzt
        win.play(Wait(1.5))   # 0,8 s pausieren

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # baut nur die Beschriftung, spielt keine Animation ab; alle Parameter sind hier
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # selbst zur Szene hinzufügen
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst fügt er einen gelben Vektor `[2, 1]` hinzu, dann bringt er nacheinander drei Anmerkungen an.

- (1) `write_vector_coordinates(v)` schreibt die Spaltenmatrix `★[2, 1]` neben den Vektor
- (2) `label_vector(v, "v")` schreibt mit `Write` eine Beschriftung neben den Vektor, wobei das einzelne Zeichen `v` als Buchstabe mit Pfeil gesetzt wird
- (3) `get_vector_label(v, "w", at_tip=True, ...)` baut nur ein grünes `w` an der Pfeilspitze, das erscheint, sobald man es von Hand mit `self.add` hinzufügt

Die drei Anmerkungen teilen sich am Ende den Bildschirm.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> Hinweis: `label_vector` spielt eine Animation ab (`animate=True` ist Standard), daher unter RTM zuerst `self.play = win.play` schreiben; `get_vector_label` spielt keine Animation ab und ist ein „Builder“, also `self.add` nicht vergessen. Das Setzen eines einzelnen Zeichens `label` als Pfeilbuchstabe ist eine Setzregel von Upstream, kein Rendering-Problem.
>
> `at_tip=True` platziert die Beschriftung an der Pfeilspitze — wenn sich in der Nähe auch noch eine Matrix befindet, liegen beide recht nah beieinander; um sie auseinanderzuziehen, verwendet man den Standard `at_tip=False` + `direction="left"`.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (also `GREEN_C`) | die Farbe von `î`; **akzeptiert** jede Farbe, das Beispiel setzt das Standard-`GREEN` ein (nur einen Farbton tiefer, ein subtiler Unterschied im Frame) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (also `RED_C`) | die Farbe von `ĵ`; das Beispiel setzt `RED` ein |
| `**kwargs` | `Any` | — | nur `get_basis_vector_labels`: wird an die Beschriftungserstellung weitergegeben |

> **Rückgabe**: beide liefern eine `VGroup` (sie bauen sie nur und fügen sie nicht zur Szene hinzu, also selbst `self.add` aufrufen); die Konturstärke wird durch den Konstruktorparameter `basis_vector_stroke_width` bestimmt.

#### Beispiel: Ändern von `get_basis_vectors`

Auf einem Bildschirm zuerst die Basisvektoren + Beschriftungen in den Standardfarben (`X_COLOR` / `Y_COLOR`), dann zum Vergleich auf `GREEN` / `RED` getauscht.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den oberen Beschriftungstext sofort aus, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        cap = Text("", font_size=28, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später getauscht)
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(cap)   # zur Szene hinzufügen
        plane = self.add_plane(animate=False)   # das Gitter direkt auf den Bildschirm bringen
        self.plane = plane   # nichts mit den Vektoren zu tun, nur ein Hintergrund

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # Standard: i_hat grün (X_COLOR), j_hat rot (Y_COLOR)
        labels = self.get_basis_vector_labels()   # die MathTex-Beschriftungen für i_hat / j_hat
        self.add(basis, labels)   # beide zusammen zur Szene hinzufügen
        win.play(Wait(1.6))   # 0,9 s pausieren

        self.remove(basis, labels)   # die Basisvektoren in Standardfarbe entfernen
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # manims Standard-GREEN / RED einsetzen (verschieden von den Standardwerten)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # die Beschriftungen wiederverwenden, nur die Farben haben sich geändert
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst ruft er `get_basis_vectors()` für die standardfarbigen `î`/`ĵ` auf (`GREEN_C`/`RED_C`) und bringt sie zusammen mit den `MathTex`-Beschriftungen aus `get_basis_vector_labels()` auf den Bildschirm; 0,9 Sekunden später entfernt er sie und setzt die Version mit explizit übergebenem `GREEN`/`RED` ein (unter Wiederverwendung der Beschriftungen), dann schaut er weitere 0,9 Sekunden zu.

Die beiden Farbschritte unterscheiden sich nur um einen Farbton, daher ist der Vergleich mit dem Auge subtil — für einen deutlich sichtbaren Unterschied einfach eigene Farben übergeben (etwa `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> Hinweis: Die Standardwerte sind `X_COLOR = GREEN_C` und `Y_COLOR = RED_C`, nur einen Farbton von `GREEN`/`RED` entfernt, daher sehen die beiden Clips fast gleich aus — für einen offensichtlichen Unterschied stark kontrastierende Farben einsetzen. Beide Methoden bauen nur und fügen nicht zur Szene hinzu. Die Beschriftungen sind `MathTex` (gerendert über RTMs Typst-Konvertierungspfad), und die Konturstärke wird allein durch `basis_vector_stroke_width` bestimmt.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | die zu zerlegenden Koordinaten, etwa `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | die Beschriftungen auf ganze Zahlen gerundet anzeigen (`-1` statt `-1.0`); **akzeptiert** `False`, um Dezimal-Beschriftungen zu sehen |
| `clean_up` | `bool` | `True` | die Szene anschließend wiederherstellen (die Zerlegungslinien und die Matrix verschwinden automatisch) |

> **Rückgabe**: das Tripel `(matrix, x line, y line)` (die Methode spielt die Animation selbst ab, daher unter RTM zuerst `self.play = win.play` setzen; diese Methode nimmt kein `run_time`, ihr Tempo ist auf etwa 6 Sekunden pro Aufruf festgelegt).

#### Beispiel: Ändern von `vector_to_coords`

Eine Szene zerlegt zweimal hintereinander: den ganzzahligen Vektor `[-1, 2]` (`integer_labels=True`) und den Dezimalvektor `[1.5, -1]` (`integer_labels=False`).

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # tauscht den oberen Beschriftungstext sofort aus, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        self.play = win.play   # vector_to_coords ruft intern self.play auf, daher zuerst an das Fenster anbinden
        cap = Text("", font_size=28, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später getauscht)
        cap.to_edge(UP)   # den Titel an den oberen Rand des Frames verschieben
        self.add(cap)   # zur Szene hinzufügen
        plane = self.add_plane(animate=False)   # das Gitter direkt auf den Bildschirm bringen
        self.plane = plane   # nichts mit den Vektoren zu tun, nur ein Hintergrund
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Beim ersten Mal zerlegt er `[-1, 2]` — ein weißer Vektor wächst heraus, dann werden die grüne x-Komponentenlinie (beschriftet mit `-1`) und die rote y-Komponentenlinie (beschriftet mit `2`) gezeichnet, anschließend wird die Spaltenmatrix `[-1, 2]` geschrieben, und `clean_up=True` lässt alles automatisch verschwinden.

Beim zweiten Mal setzt er den Dezimalvektor `[1.5, -1]` ein und schaltet `integer_labels` ab, sodass die Beschriftungen `1.5` und `-1.0` zeigen (statt der gerundeten `2` und `-1`). Die beiden Läufe zeigen dieselbe Zerlegungsanimation unter zwei Beschriftungsregeln.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> Hinweis: `vector_to_coords` spielt mehrere Animationen nacheinander ab (der Vektor wächst heraus, die Komponentenlinien und -beschriftungen werden gezeichnet, dann wird die Spaltenmatrix geschrieben) und **hat keinen `run_time`-Parameter** (die Signatur ist fest) — jeder Aufruf dauert etwa 5–6 Sekunden, ein Clip mit zwei Aufrufen läuft also etwas über 10 Sekunden plus die abschließende Pause.
>
> `clean_up=True` entfernt am Ende die Zerlegungslinien und die Matrix; bei `False` bleibt der Prozess auf dem Bildschirm.
>
> Die umgekehrte Richtung `coords_to_vector` (Koordinatenmatrix → Vektor) hat in Upstream-`manim` 0.21 einen Bug, siehe den nächsten Abschnitt.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

Die drei Methoden haben in Upstream-`manim` 0.21 eigene Bugs, und **auch das reine Rendern über die Kommandozeile stürzt genauso ab**; das ist kein RTM-Problem, daher gibt es für sie kein Video:

| Methode | Upstream-Problem | Status |
| --- | --- | --- |
| `lock_in_faded_grid` | ruft intern `renderer.update_frame()` ohne das Argument `scene` auf, mit einem TODO-Kommentar direkt daneben im Quelltext | unbrauchbar |
| `coords_to_vector` | `Matrix(vector)` wirft `TypeError: 'numpy.float64' object is not iterable` | unbrauchbar |
| `show_ghost_movement` | das Konstruieren von `VMobject(*Dots)` wirft `ValueError` (in 0.20.1 war es `Dot object has no attribute 'hex'`) | unbrauchbar |

Wenn man nur den „verblassten Gitter“-Look möchte, stattdessen `add_plane(animate=False)` und dann `plane.set_opacity(0.3)` oder Ähnliches verwenden; für den „bewegten Geist“-Look siehe die Pfad-Bogen-Idee der `apply_*`-Animationen (siehe [LinearTransformationScene](05-LinearTransformationScene.md)).

---

Siehe auch: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-3D-Szene.md), [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)
