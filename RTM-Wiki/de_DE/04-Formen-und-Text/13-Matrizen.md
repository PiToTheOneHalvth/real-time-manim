# Matrizen

Rendert eine 2D-Liste als Matrix mit Klammern (`mobject/matrix.py`): Die Klammern werden mit LaTeX gerendert und die Elemente standardmäßig mit `MathTex`. Ein Beispiel pro Funktion, und das `Matrix`-Beispiel durchläuft **alle seine Konstruktorparameter**.

> **`font_size` ist kein Matrix-Parameter**: `Matrix(..., font_size=40)` löst `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` aus (`**kwargs` erreicht letztlich `Mobject.__init__`).
> Um die Schriftgröße der Elemente anzupassen, verwenden Sie `element_to_mobject_config={"font_size": …}`.
> Wenn die Elemente **Zahlen** sind, tauschen Sie `element_to_mobject` nicht gegen `Text`/`MathTex` aus (diese wollen Strings, und `Text(1.2)` löst `AttributeError: 'int' object has no attribute 'find'` aus); verwenden Sie für numerische Elemente `DecimalNumber`/`Integer`.

## Parameter

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | erforderlich | 2D-Daten; die Elemente werden als Strings (standardmäßig mit `MathTex` gerendert) oder als Zahlen angegeben |
| `v_buff` | `float` | `0.8` | Zeilenabstand; die `1.6` im Beispiel zieht sie zum Vergleich auseinander |
| `h_buff` | `float` | `1.3` | Spaltenabstand; das Beispiel verwendet `2.6` |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | **horizontaler** Abstand zwischen den Klammern und dem Inhalt; das Beispiel verwendet `0.8` |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | **vertikaler** Abstand zwischen den Klammern und dem Inhalt; das Beispiel verwendet `0.7` |
| `add_background_rectangles_to_entries` | `bool` | `False` | hinterlegt **jedes Element** mit einem Hintergrundblock |
| `include_background_rectangle` | `bool` | `False` | hinterlegt die **gesamte Matrix** mit einem Hintergrund |
| `element_to_mobject` | `class`/`callable` | `MathTex` | Klasse zum Rendern der Elemente; wenn die Matrixelemente **Zahlen** sind, verwenden Sie eine Klasse, die Zahlen akzeptiert (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | die an die Element-Rendering-Klasse übergebene Konfiguration (z. B. `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | die Ausrichtungsecke eines Elements innerhalb seiner Zelle; das Beispiel vergleicht `UL` mit dem Standardwert `DR` |
| `left_bracket` | `str` | `"["` | Form der linken Klammer; das Beispiel wechselt zu `"("` und `r"\langle"` |
| `right_bracket` | `str` | `"]"` | Form der rechten Klammer; gepaart mit `r"\rangle"` |
| `stretch_brackets` | `bool` | `True` | ob sich die Klammern mit der Matrixhöhe strecken; mit `False` wachsen die Klammern einer hohen, schmalen Matrix nicht mehr |
| `bracket_config` | `dict` | `{}` | Konfiguration des Klammerstils; das Beispiel verwendet `{"color": ORANGE}` |

Methoden: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` geben die entsprechenden Strukturen zurück; `set_row_colors(*colors)` / `set_column_colors(*colors)` färben nach Zeile/Spalte; `add_background_to_entries()` fügt anschließend jeder Zelle einen Hintergrund hinzu.

#### Beispiel: Durchlaufen der zwölf Konstruktorparameter + drei Methoden

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        stage = VGroup()   # Matrix + Beschriftung des vorherigen Schritts: vor dem nächsten Schritt ausblenden, damit sich nichts überlappt
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.25)
            stage = grp

        # —— Standardparameter: eine 2x2-Ganzzahlmatrix ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: Zeilen- und Spaltenabstand ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: Abstand zwischen den Klammern und dem Inhalt ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: die Klammerformen austauschen ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: die Klammern strecken sich nicht mehr mit der Höhe (deutlich bei einer hohen, schmalen Matrix) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: die Klasse zum Rendern der Elemente austauschen ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: die Ausrichtungsecke innerhalb der Zelle austauschen (sichtbar, wenn Elemente unterschiedlich groß sind) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: nur den Klammerstil ändern ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— Methoden: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.25)   # zuerst den Vergleich des vorherigen Schritts entfernen
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=0.5)
        m.set_column_colors(RED, BLUE)   # die Methode "set_column_colors(*colors)"
        win.play(Write(m), run_time=0.3)
        win.play(FadeOut(m), run_time=0.25)
        m2.set_row_colors(GREEN, PURPLE)   # die Methode "set_row_colors(*colors)"
        m2.add_background_to_entries()   # die Methode "add_background_to_entries()"
        win.play(Write(m2), run_time=0.5)   # Zeilenfarben + ein Hintergrundblock pro Zelle
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.3)   # die Methoden "get_entries / get_rows / get_columns / get_brackets"
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: DecimalMatrix —— eine Dezimalmatrix ========================
```

Was dieser Code tut: Es arbeitet dieselbe 2×2-Matrix Abschnitt für Abschnitt auf.

- Zuerst das Standardaussehen, dann einzeln nacheinander: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (runde Klammern, spitze Klammern), `stretch_brackets`, die beiden Arten von Hintergrundblöcken, `element_to_mobject`, `element_alignment_corner` und `bracket_config`; jeder Abschnitt hat darunter eine Zeile mit der Parameterbeschriftung.
- Der letzte Abschnitt demonstriert die Methoden: `set_column_colors` färbt nach Spalte, `set_row_colors` färbt nach Zeile, `add_background_to_entries()` fügt anschließend einen Hintergrund hinzu, und dann werden die Längen von `get_entries/get_rows/get_columns/get_brackets` als eine Zeile mit Messwerten ausgegeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> Hinweis: `**kwargs` fällt bis zu `Mobject.__init__` durch, daher löst ein Schlüssel wie `font_size`, der „scheinbar existieren sollte“, tatsächlich `TypeError` aus. Die Klammern werden von LaTeX gezeichnet — `stretch_brackets=False` stoppt nur das Strecken, die Form geht weiterhin durch LaTeX — daher kann der Klammerstil auch mit `bracket_config` eingefärbt werden.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | erforderlich | numerische Daten (Gleitkommazahlen) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | Klasse zum Rendern der Elemente. Sie **können** `DecimalNumber` (den Standardwert) oder eine andere Klasse angeben, die Zahlen akzeptiert (etwa `Integer`); geben Sie kein `Text`/`MathTex` an — `Text(1.2)` löst `AttributeError` aus |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | Element-Konfiguration; das Beispiel macht jeweils einmal 1 / 3 / 0 Nachkommastellen |

#### Beispiel: 1 Stelle / 3 Stellen / 0 Stellen + Wechsel zur `Integer`-Rendering

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Standard: element_to_mobject=DecimalNumber, num_decimal_places=1 in der Konfiguration ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=0.6)   # standardmäßig 1 Nachkommastelle

        # —— element_to_mobject_config: auf 3 Nachkommastellen ändern ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=0.6)   # 3 Stellen beibehalten

        # —— element_to_mobject_config: 0 Nachkommastellen = gerundete Anzeige ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=0.6)   # 0 Stellen = gerundete Anzeige

        # —— element_to_mobject: die ganze Klasse austauschen (Wechsel zu Integer-Rendering, Elemente werden Ganzzahlen) ——
        # kein Text/MathTex einsetzen: Diese wollen Strings, während die Elemente von DecimalMatrix Gleitkommazahlen sind,
        # daher löst Text(1.2) sofort AttributeError aus (gemessen).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.8)
        win.play(FadeOut(d3), FadeOut(cap3), run_time=0.25)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=0.6)   # Wechsel zu Integer-Rendering (entfernt die Nachkommastellen)
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: IntegerMatrix —— eine Ganzzahlmatrix =======================
```

Was dieser Code tut: Die drei Dezimalmatrizen unterscheiden sich nur in `num_decimal_places` innerhalb von `element_to_mobject_config` — 1 Stelle (der Standard), 3 Stellen (mehr Nachkommastellen beibehalten) und 0 Stellen (gerundete Anzeige). Die Variante mit 0 Stellen wird an derselben Stelle platziert wie die letzte mit `element_to_mobject=Integer`, was zeigt, dass beide identisch gerendert werden.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> Hinweis: `element_to_mobject_config` ist ein **vollständiger Ersatz**, der nicht mit den Standardwerten zusammengeführt wird; wenn Sie die Anzahl der Stellen ändern, schreiben Sie daher am sichersten `font_size` mit hinein (was das Beispiel auch tut).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | erforderlich | numerische Daten |
| `element_to_mobject` | `class`/`callable` | `Integer` | Klasse zum Rendern der Elemente; das Beispiel wechselt zu `DecimalNumber`, damit die Elemente als Dezimalzahlen gesetzt werden (`Text`/`MathTex` lösen bei numerischen Elementen einen Fehler aus) |
| Sonstige | — | — | wie bei `Matrix` (das Beispiel verwendet `v_buff` / `h_buff`) |

#### Beispiel: Standard / Wechsel zu `DecimalNumber` / Zeilen- und Spaltenabstand

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Standard: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=0.6)

        # —— element_to_mobject: Wechsel zu DecimalNumber-Rendering (Elemente werden als Dezimalzahlen gesetzt) ——
        # kein Text/MathTex einsetzen: Diese wollen Strings, während die Matrixelemente Zahlen sind, daher löst Text(1)
        # AttributeError aus (auf beiden Engines identisch gemessen).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=0.6)

        # —— die übrigen Parameter sind dieselben wie bei Matrix: v_buff / h_buff funktionieren ebenfalls ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: MobjectMatrix —— die Elemente sind beliebige Mobjects =====
```

Was dieser Code tut: Links steht der Standard (Ganzzahl-Rendering), rechts wird `element_to_mobject` durch `DecimalNumber` mit `num_decimal_places=1` ersetzt, sodass die Elemente Dezimalpunkte erhalten; die dritte 2×3-Matrix ändert `v_buff`/`h_buff`, was beweist, dass die übrigen Parameter vollständig mit `Matrix` geteilt werden.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> Hinweis: Die Standard-Rendering-Klasse von `IntegerMatrix` ist `Integer` (die natürlichste Wahl für Ganzzahlelemente); um Dezimalzahlen anzuzeigen, verwenden Sie nicht `IntegerMatrix`, sondern direkt `DecimalMatrix`.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | erforderlich | jede Zelle ist ein **fertiges Mobject** (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | die Identitätsfunktion (`lambda m: m`) | Funktion zur Elementumwandlung; das Beispiel gibt `lambda m: m.copy().scale(0.5)` an, um alles um die Hälfte zu verkleinern |
| Sonstige | — | — | wie bei `Matrix` (das Beispiel verwendet `v_buff` / `h_buff`) |

#### Beispiel: fertige Objekte platzieren / mit einer Umwandlungsfunktion verkleinern

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— das Standard-element_to_mobject ist die Identitätsfunktion: fertige Objekte direkt platzieren ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=0.9)

        # —— element_to_mobject: eine Umwandlungsfunktion angeben (hier wird alles um die Hälfte verkleinert) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # der Parameter "element_to_mobject"
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=0.9)
        win.play(Wait(0.5))   # kurz halten, um die beiden Gruppen zu vergleichen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: get_det_text —— ein Determinantentitel ======================
```

Was dieser Code tut: Die obere Gruppe setzt vier fertige Objekte direkt als Matrixelemente ein und übergibt nichts außer dem Abstand. Die Elemente der unteren Gruppe werden zuerst größer gemacht und dann an `element_to_mobject=lambda m: m.copy().scale(0.5)` übergeben; auf dem Bildschirm sind beide Gruppen gleich groß — was zeigt, dass dieser Parameter „die Umwandlungsfunktion für das Objekt jeder Zelle“ ist und zum einheitlichen Skalieren, Umfärben oder Kopieren genutzt werden kann.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> Hinweis: Rufen Sie innerhalb der Umwandlungsfunktion `m.copy()` auf, bevor Sie ändern; das direkte Ändern des übergebenen Objekts verändert auch das, was der Aufrufer noch hält.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | erforderlich | ein bereits konstruiertes Matrixobjekt (wird verwendet, um das Vorzeichen und die Größe zu lesen) |
| `determinant` | `int \| str \| None` | `None` | der Determinantenwert; bei `None` wird nur `det(...)` geschrieben, andernfalls `det(A) = value` |
| `background_rect` | `bool` | `False` | ob dieser Text mit einem Hintergrundrechteck hinterlegt werden soll |
| `initial_scale_factor` | `float` | `2` | Anfangsskalierung (das Beispiel vergleicht 1.0 / 1.4) |

#### Beispiel: nur det / mit Wert / Hintergrund und vergrößert

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=0.5)   # zuerst die Matrix platzieren

        # —— determinant=None: schreibt nur det(...) ——
        d0 = get_det_text(m, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # die Parameter "matrix / initial_scale_factor"
        win.play(FadeIn(d0), run_time=0.4)

        # —— determinant mit Wert: schreibt det(A) = value ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # der Parameter "determinant"
        win.play(FadeOut(d0), FadeIn(d1), run_time=0.4)

        # —— background_rect=True: hinterlegt diesen Text mit einem schwarzen Hintergrund ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4).next_to(m, DOWN, buff=0.5)   # die Parameter "background_rect / initial_scale_factor"
        win.play(FadeOut(d1), FadeIn(d2), run_time=0.5)   # größerer Text mit Hintergrund
        win.play(Wait(0.5))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 6: matrix_to_tex_string —— Umwandlung in einen LaTeX-String =====
```

Was dieser Code tut: Nachdem eine 2×2-Matrix platziert wurde, wird `get_det_text` dreimal aufgerufen — beim ersten Mal ohne `determinant` (nur `det(...)`), beim zweiten Mal mit `-2` (schreibt `det(A) = -2`), und beim dritten Mal sowohl `background_rect=True` als auch ein größerer `initial_scale_factor`, sodass der Text einen Hintergrund und eine größere Schriftgröße erhält.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> Hinweis: Es wird eine `VGroup` zurückgegeben (der Text + ein optionaler Hintergrundblock), sodass sie direkt mit `next_to(matrix, DOWN)` positioniert werden kann und auch als Ganzes `FadeIn`/`Transform` annehmen kann.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | erforderlich | 2D-Daten; gibt einen **klammerfreien** reinen Array-LaTeX-String zurück |

#### Beispiel: zwei Arraygrößen in Strings umwandeln und auf dem Bildschirm ausgeben

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— nur ein Parameter: die 2D-Daten; gibt einen str zurück (ein reines Array, ohne Klammern) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # der Parameter "matrix"
            lbl = Text(s.replace(" ", ""), font_size=20, color=TEAL).move_to([0, 0.9 - i * 1.8, 0])
            cap = Text("matrix_to_tex_string(%d x %d)" % data.shape,
                       font_size=18, color=GREY_B).next_to(lbl, DOWN, buff=0.25)
            win.play(FadeIn(lbl), FadeIn(cap), run_time=0.5)   # den String direkt auf dem Bildschirm ausgeben
        win.play(Wait(0.5))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 7: matrix_to_mobject —— Umwandlung in ein MathTex-Objekt ======
```

Was dieser Code tut: Die 2×2- und die 2×3-Arrays werden jeweils in einen LaTeX-String umgewandelt, und der String selbst wird direkt auf dem Bildschirm ausgegeben (die Beschriftung nennt die Arraygröße) — das ist die Low-Level-Funktion, zu der man greift, wenn man „LaTeX selbst zusammenbauen möchte“, jenseits von `MathTex(..., tex_to_color_map=...)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> Hinweis: Der zurückgegebene String hat **keine Klammern** (es ist kein Matrixobjekt); wenn Sie Klammern möchten, schreiben Sie selbst `\left[` / `\right]` oder verwenden Sie einfach `Matrix`.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | erforderlich | 2D-Daten; gibt ein `MathTex` zurück, das direkt auf den Bildschirm kann (wieder ohne Klammern) |

#### Beispiel: ein Ganzzahlarray und ein Dezimalarray in Objekte umwandeln

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— auch hier ist der einzige Parameter die 2D-Daten; gibt ein MathTex zurück, das direkt auf den Bildschirm kann / Animationen annehmen kann ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # der Parameter "matrix"
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=0.7)   # Setzen als reines Array (ohne Klammern)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=0.7)   # Dezimalzahlen werden ebenfalls gesetzt
        win.play(Wait(0.5))   # kurz halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zwei Arrays werden jeweils zu einem `MathTex`-Objekt und mit `Write` herausgeschrieben — das Ganzzahlarray wird unverändert angezeigt, das Dezimalarray von LaTeX gesetzt; da es gewöhnliche `MathTex`-Objekte sind, können Sie mit `set_color_by_tex`, `Transform` und so weiter weitermachen.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> Hinweis: Der einzige Unterschied zu `matrix_to_tex_string` ist, ob Sie einen String oder ein fertiges Objekt erhalten; keiner von beiden bringt Klammern mit, verwenden Sie also `Matrix`, wenn Sie Klammern möchten.

---

Siehe auch: [LaTeX](09-LaTeX.md) · [Zahlen und Variablen](12-Zahlen-und-Variablen.md) · [Tabellen](14-Tabellen.md)
