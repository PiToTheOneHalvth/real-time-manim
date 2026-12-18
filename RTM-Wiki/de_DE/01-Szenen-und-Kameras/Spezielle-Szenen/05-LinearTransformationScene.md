# LinearTransformationScene

Eine Lehrszene mit eigenen Gittern (einem grauen Hintergrundgitter plus einem türkisfarbenen Vordergrundgitter, das transformiert wird), Basisvektoren `î`/`ĵ` und einem Beschriftungssystem, das die Methodenfamilie `apply_*` verwendet, um Matrix-/Funktionstransformationsanimationen abzuspielen; wenn Sie nur Vektoren zeichnen wollen, ohne das Gitter zu transformieren, verwenden Sie [VectorScene](04-VectorScene.md).

Unter RTM ist nachweislich alles funktionsfähig (die Konstruktor-Schalter, die vier Arten von `apply_*` und die automatisch umgeschriebenen Transformationsbeschriftungen).

## Parameter

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | ob das graue Hintergrundgitter hinzugefügt wird; wenn nur dieser Schalter ausgeschaltet wird, bleibt **trotzdem ein Gitter im Frame** (die Vordergrundebene hat ihr eigenes), und um es zu entfernen, müssen Sie auch die nächste Zeile ausschalten (Beispiel 1, dritter Clip) |
| `include_foreground_plane` | `bool` | `True` | ob das türkisfarbene Vordergrundgitter hinzugefügt wird, das transformiert wird; schalten Sie es aus, ist `self.plane` gleich `None`, sodass `apply_*` nur die Basisvektoren transformiert |
| `background_plane_kwargs` | `dict \| None` | `None` (eingebauter grauer Dünnlinien-Stil) | überschreibt die Parameter der Hintergrund-`NumberPlane`; normalerweise leer lassen |
| `foreground_plane_kwargs` | `dict \| None` | `None` (eingebautes `x/y_range=±frame_width`, `faded_line_ratio=1`) | überschreibt die Parameter der Vordergrund-`NumberPlane`; normalerweise leer lassen |
| `show_coordinates` | `bool` | `False` | das Hintergrundgitter zeigt Skalenbeschriftungen; **akzeptiert** `True` (Beispiel 1, zweiter Clip) |
| `show_basis_vectors` | `bool` | `True` | ob `î`/`ĵ` angezeigt werden; **akzeptiert** `False`, um die Basisvektoren auszublenden |
| `basis_vector_stroke_width` | `float` | `6` | Konturbreite der Basisvektoren, derselbe Parameter wie in [VectorScene](04-VectorScene.md) |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | die Farbe von `î`; **akzeptiert** jede Farbe |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | die Farbe von `ĵ`; **akzeptiert** jede Farbe |
| `leave_ghost_vectors` | `bool` | `False` | behält nach der Transformation den „Geist“ der alten Position der Basisvektoren bei; **akzeptiert** `True` (Beispiel 1, vierter Clip) |
| `**kwargs` | `Any` | — | wird an `VectorScene.__init__` → `Scene.__init__` weitergegeben (siehe [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)) |

> **Rückgabe**: keine (erzeugt eine Instanz). Die Gitter und Basisvektoren werden beim Start der Szene automatisch durch `setup()` hinzugefügt und sind in `construct` sofort einsatzbereit.

#### Beispiel: Ändern der Konstruktorparameter

Vier Clips, jeder ändert einen Schritt der Konstruktorparameter: die Standardinszenierung, `show_coordinates=True`, beide Ebenen aus (nur die Basisvektoren bleiben übrig) und `leave_ghost_vectors=True` (mit einer Scherung, um den Geist zu sehen).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # Unterklassen füllen hier die Konstruktorparameter ein, die an LinearTransformationScene.__init__ übergeben werden
    LABEL = ""         # Unterklassen füllen hier den Titeltext dieses Clips ein
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # Unterklassen mit True spielen am Ende eine Scherung ab

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # die Schlüssel in "KW" an LinearTransformationScene.__init__ übergeben

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # apply_*-Aufrufe verwenden intern self.play, also zuerst an das Fenster anbinden
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # die obere Überschrift zeigt die aktuellen Konstruktorparameter
        cap.to_edge(UP)   # die Überschrift an den oberen Rand des Frames verschieben
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # sie zur Szene hinzufügen (setup fügt Gitter und Basisvektoren automatisch hinzu)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # eine horizontale Scherung: erst dann ist der Geist-Schalter sichtbar
            win.play(Wait(1.6))   # 0,1.6 s pausieren, um den Geist zu sehen
        win.close()   # das RTM-Fenster schließen








```

Was dieser Code tut: Die Basisklasse sammelt die Konstruktorparameter in einem `KW`-dict und übergibt sie an `LinearTransformationScene.__init__`, und die vier Unterklassen ändern jeweils einen Schritt.

- Die erste übergibt nichts und zeigt die Standardinszenierung (graues Hintergrundgitter + türkisfarbenes Vordergrundgitter + grünes `î`/rotes `ĵ`)
- Die zweite ist `show_coordinates=True`, und das Hintergrundgitter erhält Skalenbeschriftungen
- Die dritte schaltet beide Ebenen aus, sodass nur die beiden Basisvektoren im Frame bleiben (der deutlichste Kontrast)
- Die vierte ist `leave_ghost_vectors=True`: Nach einer horizontalen Scherung am Ende hinterlassen die Basisvektoren einen Geist an ihrer alten Position

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> Hinweis: **Wird nur die Hintergrundebene ausgeschaltet, bleibt trotzdem ein Gitter im Frame** (die türkisfarbene Vordergrundebene hat eigene Gitterlinien), und um es vollständig zu entfernen, müssen Sie beide Parameter ausschalten — deshalb gibt es den dritten Clip. Der Geist betrifft nur die **Basisvektoren** (das Gitter hinterlässt keinen Geist), und er erscheint nur, wenn „eine Transformation stattfindet“, sodass ein statisches Setup nichts zeigt. Die `show_coordinates`-Zahlen werden auf der Hintergrundebene gezeichnet, sodass das Ausschalten dieser Ebene sie automatisch mit entfernt.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

Die vier Einstiegspunkte für lineare Transformationen, die alle auf das Vordergrundgitter, die Basisvektoren und `moving_vectors` (einschließlich des Einheitsquadrats) wirken:

- `apply_matrix` wendet die Matrix M an
- `apply_inverse` wendet die Umkehrung von M an (macht sie rückgängig)
- `apply_transposed_matrix` nimmt M und wendet tatsächlich ihre Transponierte an
- `apply_inverse_transpose` wendet die Umkehrung der Transponierten an

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | eine 2×2-Matrix (eine Liste ist auch in Ordnung); **akzeptiert** jede invertierbare Matrix; `apply_inverse` erfordert, dass die Matrix invertierbar ist (eine singuläre Matrix löst einen Fehler aus) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | wie oben; übergeben wird die „noch nicht transponierte“ Originalmatrix — tatsächlich angewendet wird ihre Transponierte (im Beispiel ist die Übergabe von `[[1,1],[0,1]]` tatsächlich eine vertikale Scherung) |
| `**kwargs` | `Any` | — | wird an `self.play` weitergegeben: `run_time` (im Beispiel `1.2`), `path_arc` und so weiter. `path_arc` wird über eine **play-seitige** Weitergabe übertragen (so ist manims `apply_transposed_matrix` geschrieben); vor dem 17.10.2026 leitete RTMs `win.play()` nur `run_time`/`rate_func` weiter und verschluckte es, was nun behoben ist (der Setter von `Transform.path_arc` baut `path_func` neu auf) |

> **Rückgabe**: keine (die Animation wird intern über `self.play` abgespielt, daher müssen Sie unter RTM zuerst `self.play = win.play` setzen).

#### Beispiel: Ändern der Apply-Familie

Eine Scherungsmatrix durchläuft vier Schritte: anwenden (horizontale Scherung) → invertieren zum Rückgängigmachen → transponieren (wird zur vertikalen Scherung) → inverse Transponierte zum Rückgängigmachen. Vier Plays hintereinander, und die Richtung, in die sich das Gitter ändert, ist mit dem Auge sichtbar.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # den oberen Beschriftungstext sofort austauschen, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # jeder apply_*-Aufruf verwendet intern self.play, also zuerst an das Fenster anbinden
        cap = Text("", font_size=26, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später ausgetauscht)
        cap.to_edge(UP)   # die Überschrift an den oberen Rand des Frames verschieben
        self.add(cap)   # sie zur Szene hinzufügen

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # horizontale Scherung: das ganze Gitter neigt sich nach oben rechts
        win.play(Wait(1.0))   # 0,7.0 s pausieren

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # M invertieren und anwenden, wodurch der vorherige Schritt rückgängig gemacht wird
        win.play(Wait(1.0))   # 0,7.0 s pausieren

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # M übergeben, die Transponierte anwenden (eine vertikale Scherung)
        win.play(Wait(1.0))   # 0,7.0 s pausieren

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # die inverse Transponierte anwenden, zurück zum ursprünglichen Gitter
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er durchläuft die ganze Schleife mit einer Matrix, `[[1, 1], [0, 1]]`.

- (1) `apply_matrix` schert das Gitter horizontal (neigt die x-Richtung)
- (2) `apply_inverse` invertiert es zurück zu einem orthogonalen Gitter
- (3) `apply_transposed_matrix` wendet die Transponierte an und verwandelt das Gitter in eine vertikale Scherung (sichtbar anders als in (1))
- (4) `apply_inverse_transpose` wendet die inverse Transponierte an und kehrt noch einmal zum ursprünglichen Gitter zurück

Die „Wirkungsrichtung“ der vier Methoden lässt sich nacheinander auf einem Bildschirm vergleichen.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> Hinweis: Die Parameter von `apply_transposed_matrix` / `apply_inverse_transpose` sind die **Originalmatrix** (die Methode transponiert sie intern), übergeben Sie also keine bereits transponierte Matrix. `apply_inverse` löst bei einer singulären Matrix (Determinante 0) direkt eine `LinAlgError` aus. `run_time` wird an `self.play` weitergegeben und kann an alle vier Methoden übergeben werden.

### apply_nonlinear_transformation / apply_function

Zwei nichtlineare Einstiegspunkte: Der erstere unterteilt das Vordergrundgitter zuerst (`prepare_for_nonlinear_transform`) und wendet dann die Funktion an (glatte Linien dort, wo sie sich krümmt), der letztere wendet die Funktion Punkt für Punkt an (gut für eine einfache Streckung).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | die Punkt-Transformationsfunktion: Sie nimmt `[x, y, z]` entgegen und **muss drei Komponenten zurückgeben** `np.array([x', y', z'])` (`p[2]` nicht weglassen); **akzeptiert** jede punktweise Funktion |
| `added_anims` | `list[Animation]` | `[]` | nur `apply_function`: weitere Animationen, die gleichzeitig mit der Transformation abgespielt werden |
| `**kwargs` | `Any` | — | wird an `self.play` weitergegeben: `run_time` (im Beispiel `1.6`) und so weiter |

> **Rückgabe**: keine (die Animation wird intern über `self.play` abgespielt).

#### Beispiel: Ändern der nichtlinearen Transformationen

Zwei punktweise Funktionen hintereinander abgespielt: `swirl` (je weiter vom Ursprung entfernt, desto stärker dreht es) und `squash` (vertikales Abflachen mit `tanh`, das beschränkt bleibt).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # den oberen Beschriftungstext sofort austauschen, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # jeder apply_*-Aufruf verwendet intern self.play, also zuerst an das Fenster anbinden
        cap = Text("", font_size=26, color=YELLOW)   # oberer Beschriftungstext (Inhalt wird später ausgetauscht)
        cap.to_edge(UP)   # die Überschrift an den oberen Rand des Frames verschieben
        self.add(cap)   # sie zur Szene hinzufügen
        self.add_unit_square(animate=False)   # ein Einheitsquadrat hinzufügen, um die Verbiegung deutlicher zu machen

        def swirl(p):   # um den Abstand vom Ursprung drehen: je weiter außen, desto stärker die Drehung
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # pro Radiuseinheit 0,5 Radiant zusätzlich drehen
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # vertikal abflachen: je weiter von der x-Achse entfernt, desto stärker die Quetschung
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh hält es beschränkt

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # zuerst die Ebene unterteilen, dann die Funktion anwenden
        win.play(Wait(1.2))   # 0,6 s pausieren

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # die Funktion direkt auf jeden Punkt anwenden
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Er setzt zunächst ein Einheitsquadrat als Referenz auf den Bildschirm und dann (1) `apply_nonlinear_transformation(swirl)` — jeder Punkt dreht sich um `0,5 × Radius` Radiant um den Ursprung, sodass das ganze Gitter zu einem Strudel wird und das Quadrat zu gekrümmten Kanten verdreht wird; (2) `apply_function(squash)` — die y-Koordinate durchläuft `3·tanh(y/3)`, sodass je weiter von der x-Achse entfernt desto stärker gequetscht wird (entfernte Gitterlinien drängen sich zu dichten Streifen zusammen, während die Mitte so bleibt wie sie war), und das Quadrat wird seitlich abgeflacht.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> Hinweis: Die Funktionssignatur ist `p -> np.array([x', y', z'])`, und der Rückgabewert **muss drei Komponenten haben** (`p[2]` ist die z-Komponente; einfach übernehmen), bei zwei Komponenten wird ein Shape-Fehler ausgelöst.
>
> `apply_nonlinear_transformation` unterteilt das Gitter zuerst (glattere Linien, schwerere Frames), während `apply_function` Punkt für Punkt vorgeht (gut für sanfte Transformationen wie `squash`). Beide wirken gleichzeitig auf das Vordergrundgitter, die Basisvektoren, das Einheitsquadrat und `moving_vectors`.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | Titelinhalt; ein `str` wird durch `Tex` gesetzt und erhält automatisch einen Hintergrundbalken und tritt der Vordergrundebene bei |
| `scale_factor` | `float` | `1.5` | Skalierung nur für einen `str`-Titel (ignoriert, wenn es bereits ein `Mobject` ist); der Titel wird mit `to_edge(UP)` am **oberen Rand des Frames** fixiert und drückt auf den oberen Inhalt (deshalb kommt der Beschriftungstext in Beispiel 4 nach unten) |
| `animate` | `bool` | `False` | mit `True` wird intern `Write` abgespielt (unter RTM zuerst `self.play = win.play` setzen) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | nur `get_unit_square`: die Farbe des Quadrats |
| `opacity` | `float` | `0.3` | nur `get_unit_square`: Füllungsopazität |
| `stroke_width` | `float` | `3` | nur `get_unit_square`: Konturbreite |
| `**kwargs` | `Any` | — | nur `add_unit_square`: wird an die Animation weitergegeben (`run_time` und so weiter) |

> **Rückgabe**: `add_title` / `add_unit_square` geben `Self` zurück (bereits in der Szene und als transformierbar registriert); `get_unit_square` baut nur ein `Rectangle`.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | eine Koordinatenliste (etwa `[2, 1]`) oder ein fertiger `Arrow`; wird in `moving_vectors` registriert, sodass `apply_*` ihn mit transformiert |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | nur `add_vector`: Vektorarbe |
| `animate` | `bool` | `False` | nur `add_vector`: anders als bei `VectorScene` wird **standardmäßig keine Animation abgespielt**; für einen `GrowArrow`-Auftritt `True` übergeben (Beispiel 4) |
| `label` | `MathTex \| str` | — | nur `add_transformable_label`: die Beschriftung, die bei einer Transformation automatisch umgeschrieben wird (das `w` im Beispiel) |
| `transformation_name` | `str \| MathTex` | `"L"` | nur `add_transformable_label`: das Präfix nach dem Umschreiben, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (baut automatisch `L(...)`) | nur `add_transformable_label`: vollständig benutzerdefinierte umgeschriebene Beschriftung |
| `label_scale_factor` | `float` | `0.8` | nur `add_transformable_label`: Skalierung der Beschriftung |
| `**kwargs` | `Any` | — | wird an `Arrow` / die Animation / die Beschriftungserstellung weitergegeben |

> **Rückgabe**: `add_vector` gibt einen `Arrow` zurück; `write_vector_coordinates` gibt eine `Matrix` zurück (eine Spaltenmatrix, ebenfalls zur Vordergrundebene hinzugefügt); `add_transformable_label` gibt ein `MathTex` zurück.

#### Beispiel: Ändern der Komposition

Die obigen Methoden werden zu einer vollständigen „Lineare-Algebra-Stunde“ verkettet: Titel → Einheitsquadrat → Vektor → Koordinatenmatrix → umschreibbare Beschriftung → 90°-Drehung, alles miteinander verknüpft.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # den oberen Beschriftungstext sofort austauschen, ohne Animationszeit zu verbrauchen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # nur für ComposeDemo: die Beschriftung nach unten legen, um Platz für add_title oben zu schaffen
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   # add_title / add_unit_square / add_vector verwenden intern self.play, also zuerst an das Fenster anbinden
        cap = Text("", font_size=26, color=YELLOW)   # die Beschriftung nach unten legen, um Platz für den Titel oben zu schaffen
        cap.to_edge(DOWN)   # die Überschrift an den unteren Rand des Frames verschieben
        self.add(cap)   # sie zur Szene hinzufügen

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # der große obere Titel (erhält automatisch einen Hintergrundbalken und tritt der Vordergrundebene bei)
                       scale_factor=0.9, animate=True)   # mit animate=True wird intern Write abgespielt
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # 0,7 s pausieren

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # das Einheitsquadrat zeichnen (DrawBorderThenFill)
        win.play(Wait(1.0))   # 0,7.0 s pausieren

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # einen Vektor hinzufügen und in moving_vectors registrieren
        win.play(Wait(1.2))   # 0,6 s pausieren

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # die Spaltenmatrix-Koordinaten schreiben
        win.play(Wait(1.2))   # 0,6 s pausieren

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # eine bei einer Transformation automatisch umgeschriebene Beschriftung
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # 0,6 s pausieren

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # um 90° drehen: das Quadrat wird vertikal, die Beschriftung wird mit der Matrix umgeschrieben
        win.play(Wait(1.6))   # 0,1.6 s pausieren und beenden
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der gesamte Clip zeigt, „wie eine Reihe von Lehrelementen miteinander verknüpft wird“.

- (1) `add_title(..., animate=True)` `Write`t den großen Titel oben (mit automatischem Hintergrundbalken)
- (2) `add_unit_square(animate=True)` zeichnet das Einheitsquadrat
- (3) `add_vector([2, 1], animate=True)` lässt den gelben Vektor mit `GrowArrow` herauswachsen und registriert ihn in `moving_vectors`
- (4) `write_vector_coordinates(v)` schreibt die Spaltenmatrix `★[2, 1]` daneben
- (5) `add_transformable_label(v, "w", ...)` fügt eine Beschriftung hinzu, die mit der Transformation umgeschrieben wird
- (6) `apply_matrix` dreht um 90° — das Quadrat wird vertikal, der Vektor zeigt nach oben links, die `w`-Beschriftung wird zu `L(w)` umgeschrieben, und die Koordinatenmatrix bleibt stehen (die Vordergrundebene nimmt nicht an der Transformation teil)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> Hinweis: `add_title` ist am **oberen** Rand des Frames fixiert, deshalb legt dieses Beispiel seinen Beschriftungstext nach unten (`say_low`) — schaffen Sie in Ihren eigenen Szenen auf dieselbe Weise Platz für den Titel.
>
> In `LinearTransformationScene` ist `add_vector` **standardmäßig `animate=False`** (das Gegenteil von `VectorScene`s `True`), übergeben Sie es also explizit für eine Auftrittsanimation.
>
> Das Umschreiben der Beschriftung erfolgt während der Wiedergabe von `apply_*` (am Ende des Videos `w` → `L(w)`); die Spaltenmatrix liegt auf der Vordergrundebene und **bewegt sich nicht mit der Transformation**, was beabsichtigt ist (die Koordinatenwerte sind die vor der Transformation).

---

Siehe auch: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-3D-Szene.md), [Scene Basics](../Szenen/01-Grundlagen-der-Szene.md)
