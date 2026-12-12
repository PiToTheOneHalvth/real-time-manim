# Klammer-Annotationen

Die Annotation-Familie für „eine Klammer neben einem Objekt zeichnen + eine Beschriftung“: definiert in `mobject/svg/brace.py`; der Handbucheintrag ist `BraceText` (es gibt kein `BraceWithText`). Ein Beispiel pro Klasse, und jedes Beispiel ändert jeden der **befüllbaren Parameter** dieser Klasse genau einmal.

> **Die kwargs von `get_text` / `get_tex` gehen nur an `put_at_tip`**: Innerhalb von `Brace.get_text(*text, **kwargs)` werden die `**kwargs` alle an `put_at_tip(mob, **kwargs)` übergeben (was schließlich zu `mob.next_to(..., **kwargs)` wird), daher lösen `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` einen `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'` aus.
> Schriftgröße/Farbe müssen **nach dem Zurückholen des Objekts** gesetzt werden: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; nur `next_to`-Parameter wie `buff` und `aligned_edge` können direkt übergeben werden.

## Parameter

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | required | das annotierte Objekt (die Klammer übernimmt automatisch dessen Position und Länge) |
| `direction` | `array-like` | `DOWN` | die Ausrichtung der Klammer; das Beispiel zeichnet alle vier Richtungen `DOWN`/`UP`/`LEFT`/`RIGHT` |
| `buff` | `float` | `0.2` | Abstand zum Objekt; das Beispiel vergleicht `0.9` mit dem Standardwert |
| `sharpness` | `float` | `2` | wie scharf die Ecke ist; das Beispiel verwendet `6` (spitzere Spitze, steilerer Übergang) |
| `stroke_width` | `float` | `0` | Konturbreite; das Beispiel verwendet `2` |
| `fill_opacity` | `float` | `1.0` | Deckkraft der Füllung; das Beispiel verwendet `0.5` |
| `background_stroke_width` | `float` | `0` | Hintergrund-Konturbreite; das Beispiel verwendet `10` (ein dickerer äußerer Ring) |
| `background_stroke_color` | `ManimColor` | `BLACK` | Hintergrund-Konturfarbe; das Beispiel verwendet `RED` |

Methoden: `get_text(*text, **kwargs)` (setzt ein `Tex` an die Spitze und gibt es zurück), `get_tex(*tex, **kwargs)` (dasselbe, aber mit `MathTex`), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (die Koordinaten der Spitze), `get_direction()` (der Ausrichtungsvektor).

#### Beispiel: die vier Richtungen / `buff` + `sharpness` / Kontur und Füllung / fünf Methoden

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Richtung: auf welcher Seite des Objekts die Klammer liegt ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # der Parameter „direction“
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # die Parameter „mobject / direction“
            lbl = br.get_text(name, buff=0.06)   # die Methode „get_text“: Die kwargs gehen nur an put_at_tip (d. h. an next_to's buff)
            lbl.scale(0.55).set_color(GREY_B)   # Schriftgröße/Farbe eines Tex müssen danach gesetzt werden (get_text nimmt diese kwargs nicht an)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # die vier Richtungen erscheinen nacheinander
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: Abstand zum Objekt, Schärfe der Ecke ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # die Parameter „buff / sharpness“
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # die Methode „get_text“
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # die Parameter „stroke_width / fill_opacity / background_*“
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # die Methode „get_text“ (Tex ist im Mathe-Modus: keine Unterstriche in den String setzen)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— Methoden: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # die Methode „get_tex“: auf ein MathTex-Label umschalten
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # die Methode „get_tip()“: die Koordinaten der Spitze abrufen
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # die Methode „get_direction()“: den Ausrichtungsvektor abrufen
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # Das Spitzen-Label und das get_tex-Label teilen sich eine Position; zuerst das alte entfernen
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # die Methode „put_at_tip(mob)“: das Objekt an die Spitze setzen
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: BraceText —— Klammer + normaler Text in einem Schritt ==========
```

Was dieser Code tut: vier Abschnitte.

- Der erste Abschnitt zeichnet für jede der vier `direction`s eine Klammer am selben Quadrat und schreibt den Richtungsnamen mit `get_text` auf jede Klammer.
- Der zweite erhöht `buff` auf 0.9 und `sharpness` auf 6; die Klammer ist deutlich weiter entfernt und die Spitze ist schärfer.
- Der dritte fügt einer horizontalen Linie eine Klammer hinzu und ändert gleichzeitig `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) und `background_stroke_color` (RED).
- Der letzte Abschnitt demonstriert die Methoden: `get_tex` für ein Formel-Label, `get_tip()` zum Abrufen der Spitzenkoordinaten und Zeichnen eines gelben Punkts, `get_direction()` zum Ausgeben des Ausrichtungsvektors als Anzeige und `put_at_tip()` zum Platzieren eines weiteren Objekts an der Spitze.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> Hinweis: Wenn `sharpness` zu klein ist (z. B. 1), wird die Spitze stumpf und sieht wie ein Bogen aus; `background_stroke_*` zeichnet einen dicken Rand auf dem **äußeren** Ring der Klammer (`stroke_width` ist der innere Ring), sodass die beiden Schichten unterschiedliche Farben haben können.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `obj` | `Mobject` | required | das annotierte Objekt |
| `text` | `str \| Mobject` | required | der Annotationstext |
| `label_constructor` | `class` | `Text` | die Textrender-Klasse; das Beispiel stellt sie zum Vergleich auf `MathTex` um (`MathTex` läuft über LaTeX, daher sehen Formeln ordentlicher aus) |
| `brace_direction` | `array-like` | `DOWN` | die Ausrichtung der Klammer; das Beispiel verwendet `RIGHT` / `UP` |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | Schriftgröße des Labels; das Beispiel verwendet `24` / `60` |
| `buff` | `float` | `0.2` | Abstand zwischen Klammer und Objekt; das Beispiel verwendet `0.7` |
| `brace_config` | `dict \| None` | `None` | der Stil, der an die interne `Brace` übergeben wird; das Beispiel verwendet `{"color": ORANGE}` |

Es ist die `Text`-Version von `BraceLabel`: Es konstruiert „Klammer + normaler Text“ in einem Durchgang, wobei der Text automatisch direkt außerhalb der Spitze platziert wird.

#### Beispiel: Standard / Wechsel zu `MathTex` / Richtung + Abstand + Stil / eine große Schrift

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Standard: label_constructor=Text, die Klammer darunter ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # die Parameter „obj / text“
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # der Text wird automatisch direkt außerhalb der Spitze platziert

        # —— label_constructor: das Label auf MathTex umstellen ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # der Parameter „label_constructor“
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: Richtung, Abstand, Klammerstil ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # die Parameter „brace_direction / buff / brace_config“
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— die Klammer darüber, mit größerer Schrift ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # der Parameter „font_size“
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: BraceLabel —— Standard-MathTex-Label + vier Methoden =======
```

Was dieser Code tut: vier Quadrate, jeweils mit einem `BraceText`.

- Das erste ist der Standard: ein `Text`-Label, Klammer darunter.
- Das zweite stellt `label_constructor` auf `MathTex` um und gibt ihm `a^2`.
- Das dritte wechselt zu `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`.
- Das vierte erhöht `font_size` auf 60 und richtet die Klammer nach oben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> Hinweis: Die `**kwargs` von `BraceText` werden an `BraceLabel` weitergegeben, daher sind hier alle Parameter von `BraceLabel` (`brace_direction`, `font_size`, `buff`, `brace_config`) verfügbar.

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `obj` | `Mobject` | required | das annotierte Objekt |
| `text` | `str \| Mobject` | required | der Labelinhalt (der String läuft durch LaTeX, daher können Formeln standardmäßig direkt geschrieben werden) |
| `brace_direction` | `array-like` | `DOWN` | die Ausrichtung der Klammer; das Beispiel verwendet `LEFT` |
| `label_constructor` | `class` | `MathTex` | die Labelrender-Klasse (`BraceText` ist nur diese, umgestellt auf `Text`) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | Schriftgröße des Labels; das Beispiel verwendet `30` |
| `buff` | `float` | `0.2` | Abstand |
| `brace_config` | `dict \| None` | `None` | Klammerstil; das Beispiel verwendet `{"color": TEAL}` |

Methoden: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (eine Animationsgruppe, die Klammer und Label gemeinsam hereinkommen lässt), `change_label(*text)` (nur das Label ändern), `change_brace_label(obj, *text)` (das Objekt + das Label ändern), `shift_brace(obj)` (die Klammer wieder am Objekt befestigen).

#### Beispiel: Standard / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— Standard: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # die Parameter „obj / text“
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # die Methode „creation_anim“

        # —— change_label: den Labeltext austauschen ——
        old_label = bl.label   # Die Eingangsanimation fügt das alte Label separat zur Szene hinzu: Beim Ändern des Labels ebenfalls entfernen
        bl.change_label(r"\sqrt{2}")   # die Methode „change_label(*text)“
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: die Klammer auf die andere Seite verschieben (der Text folgt) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # die Parameter „brace_direction / font_size / brace_config“
        bl.shift_brace(sq)   # die Methode „shift_brace(obj)“: wieder am Objekt befestigen
        win.play(GrowFromCenter(bl2), run_time=0.6)   # noch eine links zum Vergleich

        # —— change_brace_label: das Objekt + das Label ändern ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # die Methode „change_brace_label(obj, *text)“
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: BraceBetweenPoints —— den Abstand zwischen zwei Punkten markieren
```

Was dieser Code tut: Er gibt einem Quadrat ein Standard-`BraceLabel` (ein `MathTex`-Label `2 \times 2`) und bringt es direkt mit `creation_anim()` herein, dann demonstriert er nacheinander drei Methoden.

- `change_label(r"\sqrt{2}")` tauscht den Text aus.
- Eine weitere Instanz, die nach links zeigt und eine türkisfarbene Klammer hat, wird zum Vergleich erstellt, und dazwischen wird einmal `shift_brace(sq)` aufgerufen, um „wieder am Objekt befestigen“ zu demonstrieren.
- Schließlich wird die Labelinstanz mit `change_brace_label(sq2, "moved")` auf ein weiteres grünes Quadrat verschoben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> Hinweis: `change_label` / `change_brace_label` / `shift_brace` **ändern das Objekt sofort** (sie sind keine Animationen); um den Vorgang zu sehen, folgt danach `win.play(bl.creation_anim())` oder man führt `Write`/`Transform` separat auf `bl.label` aus.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point_1` | `array-like` | required | Endpunkt 1 |
| `point_2` | `array-like` | required | Endpunkt 2 |
| `direction` | `array-like` | `ORIGIN` | Ausrichtung (mit `ORIGIN` wird automatisch die Richtung senkrecht zur Verbindungslinie gewählt); das Beispiel verwendet `DOWN` / `UP` / `LEFT` |

Es hängt nicht von einem Mobject ab und zeichnet eine Klammer direkt zwischen zwei Punkten, gut geeignet zum Annotieren von „dem Abstand zwischen zwei Punkten / einem Intervall“; es kann ebenso mit `get_text` / `get_tex` beschriftet werden.

#### Beispiel: horizontal `DOWN`/`UP` + ein Formel-Label + vertikal `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— direction=DOWN: unterhalb zweier horizontaler Punkte ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # die Parameter „point_1 / point_2 / direction“
        lbl = bb.get_text("distance")   # die Methode „get_text“
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: oberhalb desselben Punktepaars ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # der Parameter auf UP umgestellt
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: eine Formel als Label verwenden; dasselbe Objekt kann einfach ein Label erhalten ——
        lbl2 = bb2.get_tex(r"\Delta x")   # die Methode „get_tex“
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— zwei vertikale Punkte + eine LEFT-Richtung ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: ArcBrace —— eine geschwungene Klammer ===============================
```

Was dieser Code tut: Er zeichnet Klammern zwischen zwei blauen Punkten links und rechts, einmal für jede von drei Richtungen.

- Zuerst darunter (`direction=DOWN`), beschriftet mit `get_text("distance")`.
- Dann eine über demselben Punktepaar (`direction=UP`), umgestellt auf `get_tex(r"\Delta x")`.
- Schließlich eine links von zwei vertikal angeordneten Punkten mit `direction=LEFT`, beschriftet mit `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> Hinweis: Wenn `direction` `ORIGIN` ist (der Standardwert), findet die Klammer die Richtung „senkrecht zur Verbindungslinie“ selbst; wenn die Linie selbst schräg ist, kann das Ergebnis jedoch weniger intuitiv sein als die Angabe der Richtung, daher ist es bei schrägen Linien besser, `UP`/`DOWN` explizit anzugeben.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | der annotierte Bogen; bei `None` wird der **Einheitskreis** verwendet (der letzte Abschnitt des Beispiels demonstriert dies) |
| `direction` | `array-like` | `RIGHT` | die Ausrichtung der Klammer (die Außen-/Innenseite des Bogens); das Beispiel verwendet `RIGHT` / `LEFT` |

Eine geschwungene Klammer, die entlang eines Bogens gezeichnet wird, verwendet zum Annotieren eines Winkels/Bogensegments; sie kann ebenso mit `get_text` beschriftet werden.

#### Beispiel: die beiden Richtungen `RIGHT`/`LEFT` + ein eigener Bogen + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens „self“ an das RTM-Fenster namens „win“ binden
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.5)   # den Titel schreiben

        # —— eine Klammer an einen Bogen anfügen: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # die Parameter „arc / direction“
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: schwingt auf die andere Seite des Bogens ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # der Parameter auf LEFT umgestellt
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— mit eigenem Bogen: ein größerer Bogen + ein Label ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # die Methode „get_text“
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: standardmäßig der Einheitskreis ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # der Parameter „arc=None“
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # halten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: drei Blöcke.

- An einen 90°-Bogen links wird eine Klammer angefügt (`direction=RIGHT`), dann wird zum Vergleich eine weitere mit `direction=LEFT` am selben Bogen hinzugefügt.
- Rechts wird ein weiterer 90°-Bogen mit einer Klammer gezeichnet, und der Winkel wird mit `get_text("90 deg")` beschriftet.
- Schließlich wird nichts an `arc` übergeben, was eine am Einheitskreis anliegende Klammer ergibt, beschriftet mit `arc=None (unit circle)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> Hinweis: Der Klammerradius von `ArcBrace` folgt dem Bogen, je kürzer der Bogen, desto flacher die Klammer; beim Annotieren eines Winkels setzt man `direction` üblicherweise auf die Außenseite des Bogens (der Standardwert `RIGHT` ist die nach außen gerichtete).

---

Siehe auch: [Winkel und Callout-Boxen](04-Winkel-und-Callout-Boxen-1-Winkel-und-Hervorhebungsboxen.md) · [Beschriftete Annotationen](04b-Winkel-und-Callout-Boxen-2-beschriftete-Annotationen.md) · [Bilder und SVG](15-Bilder-und-SVG.md)
