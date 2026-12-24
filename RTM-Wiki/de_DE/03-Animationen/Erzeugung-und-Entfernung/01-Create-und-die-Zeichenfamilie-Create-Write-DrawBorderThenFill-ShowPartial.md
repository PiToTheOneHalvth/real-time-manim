# Create und die Zeichenfamilie: Create / Write / DrawBorderThenFill / ShowPartial

Dieser Abschnitt behandelt die Klassen, die unter „Zeichnen Strich für Strich“ eingeordnet sind: Sie alle zeichnen den Vektorpfad nach und lassen ein Objekt aus dem Nichts entstehen.

- `Create`: die standardmäßigste Zeichenanimation.
- `Write`: die am häufigsten verwendete Eingangsanimation.
- `DrawBorderThenFill`: gut geeignet für Formen mit einer Füllung.
- `ShowPartial`: ihre gemeinsame abstrakte Basisklasse.

## Parameter

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

Erbt von `Create(Animation)` (RTMs eigene Implementierung, `real_time_manim/animations/create.py`; **keine** Unterklasse von `ShowPartial`). Es zeichnet schrittweise **vom Anfang bis zum Ende** entlang des Vektorpfads – die standardmäßigste „Zeichen“-Animation. Die RTM-Version führt **keine Typprüfung** durch; der Standardwert `lag_ratio=1.0` bewirkt, dass mehrere Teilstriche **nacheinander** fertiggestellt werden.

> **2026-10-17 Aktualisierung · Import**: Die Signatur auf dieser Seite beschreibt **RTMs eigenes** `Create`, das mit `from real_time_manim.vulkan_bind import Create` (oder `real_time_manim.animations`) importiert werden muss.
>
> Der Beispielcode importiert von der **obersten Ebene** von `real_time_manim`, daher erhält er die **integrierte ManimCE-Version 0.21**:
>
> - `Create(ShowPartial)`
> - `introducer` ist fest auf `True` gesetzt
> - Nicht-Vektor-Objekte lösen `TypeError` aus
>
> Beide Versionen teilen denselben Namen, dieselben Parameter und dieselbe Verwendung; die Beispiele hängen nicht von diesem Unterschied ab.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(erforderlich) | das zu zeichnende Objekt. **akzeptiert** jedes `VMobject`: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; RTMs eigene Version führt keine Typprüfung durch, daher lässt sich auch ein einfaches `Mobject` konstruieren (das Bild schreitet weiterhin Strich für Strich voran) |
| `run_time` | `float` | `1.0` | zum Fertigstellen des Zeichnens benötigte Sekunden; **akzeptiert** jede positive Zahl |
| `lag_ratio` | `float` | `1.0` | Versatzverhältnis der Teilstriche; **akzeptiert** `0`~`1`, `1.0` = nacheinander zeichnen, `0` = alle Striche wachsen gleichzeitig |
| `introducer` | `bool` | `False` | fügt das Objekt vor dem Abspielen zur Szene hinzu. RTMs eigenes `Create` **legt diesen Parameter nicht fest** (er verwendet den Standardwert `False` von `Animation`; die explizite Angabe von `True` wirkt). Das Beispiel übergibt `True` explizit, daher sind beide Versionen äquivalent |
| rest | — | — | erbt `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` von `Animation` (siehe [Lebenszyklus und gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md)) |

> **Rückgabe**: eine `Create`-Instanz.

#### Beispiel: alle gemeinsamen Parameter, Buchstaben durch lag_ratio nacheinander gezeichnet

Ein einzelner Text übernimmt den kompletten Satz gemeinsamer `Animation`-Parameter: `lag_ratio=0.3` sorgt dafür, dass die Buchstaben versetzt und nacheinander erscheinen; die übrigen werden einzeln benannt.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeilige „Create“-Signaturbeschriftung
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # die Strich für Strich gezeichneten Buchstaben
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Beschriftung blendet von unten ein
        win.play(
            Create(obj1,                               # Parameter „mobject“
                   lag_ratio=0.3,                      # Parameter „lag_ratio“: Buchstaben werden nacheinander gezeichnet
                   introducer=True,                    # Parameter „introducer“
                   run_time=2.1,                       # Parameter „run_time“
                   rate_func=smooth,                   # Parameter „rate_func“
                   remover=False,                      # Parameter „remover“: nach dem Zeichnen beibehalten
                   name="Create(Text)",                # Parameter „name“
                   suspend_mobject_updating=True,      # Parameter „suspend_mobject_updating“
                   reverse_rate_function=False,        # Parameter „reverse_rate_function“
                   use_override=True),                 # Parameter „use_override“
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Er übergibt den kompletten Satz gemeinsamer `Animation`-Parameter auf einmal an `Create`; achten Sie besonders auf `lag_ratio=0.3`.

- `lag_ratio=0.3`: Jeder Buchstabe des Textes wird mit 30 % Versatz der Reihe nach gezeichnet (der Standardwert `1.0` bedeutet nacheinander, `0` lässt alle Striche gleichzeitig wachsen).
- `rate_func=smooth`: Der Abschluss ist weich abgefedert.
- `remover=False`: Die Buchstaben bleiben nach dem Zeichnen auf dem Bildschirm.
- `introducer=True`: Das Objekt muss vor dem Abspielen nicht manuell zur Szene hinzugefügt werden.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

Erbt von `Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`. Es simuliert „Handschrift / Handzeichnen“: zuerst wird die Kontur gezeichnet, dann die Füllung, wobei es Strich für Strich erscheint – die am häufigsten verwendete Eingangsanimation; `Text`, `Tex`, `MathTex` und jedes `VMobject` funktionieren.

Die Standard-Rate ist `linear`. `run_time` und `lag_ratio` sind beide standardmäßig `None` und werden automatisch aus der Komplexität des Objekts gewählt (`run_time=1`, wenn `length < 15`, sonst `2`; `lag_ratio = min(4/length, 0.2)`); werden sie explizit angegeben, haben Ihre Werte Vorrang. `reverse=True` macht daraus ein „Rückwärts-Schreiben“ und setzt automatisch `remover=True`, `introducer=False`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(erforderlich) | das auszuschreibende Objekt |
| `rate_func` | `Callable` | `linear` | **nicht empfohlen zu ändern**: Konstante Geschwindigkeit entspricht der Intuition von Handschrift |
| `reverse` | `bool` | `False` | `True` schreibt in umgekehrter Reihenfolge und setzt standardmäßig `remover=True` (wird nach dem Schreiben entfernt) |
| `run_time` | `float \| None` | `None` | **akzeptiert** jede positive Zahl; wenn nicht übergeben, wird sie anhand der Länge als `1` oder `2` gewählt |
| `lag_ratio` | `float \| None` | `None` | **akzeptiert** `0`~`1`; wenn nicht übergeben, ist sie `min(4/max(1,length), 0.2)` |
| rest | — | — | gemeinsame Parameter von `Animation` + `stroke_width=2`/`stroke_color=None` von `DrawBorderThenFill` |

> **Rückgabe**: eine `Write`-Instanz.

#### Beispiel: Handschrift mit konstanter linearer Geschwindigkeit, die automatische run_time / lag_ratio überschreibt

„Hello Manim“ wird mit `Write` geschrieben, wobei `run_time=1.5` / `lag_ratio=0.2` die längenbasierte Voreinstellung überschreiben.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeilige „Write“-Signaturbeschriftung
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # der zu schreibende Text
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # Beschriftung blendet von unten ein
        win.play(
            Write(obj2,                                # Parameter „vmobject“
                  rate_func=linear,                    # Parameter „rate_func“: Handschrift mit konstanter Geschwindigkeit
                  reverse=False,                       # Parameter „reverse“: in Vorwärtsreihenfolge schreiben
                  run_time=2.4,                        # Parameter „run_time“: überschreibt den automatischen Wert
                  lag_ratio=0.2,                       # Parameter „lag_ratio“: überschreibt den automatischen Wert
                  stroke_width=2,                      # Parameter „stroke_width“
                  stroke_color=None),                  # Parameter „stroke_color“
            run_time=2.4,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` zeichnet zuerst die Kontur und dann die Füllung und schreibt „Hello Manim“ Strich für Strich. Nur die konstante Geschwindigkeit von `linear` sieht wie Handschrift aus; die explizite Übergabe von `run_time` / `lag_ratio` überschreibt die längenbasierte Standardlogik (siehe Hinweis).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> Hinweis: Wenn `run_time` / `lag_ratio` nicht übergeben werden, wählt `Write` sie anhand der Buchstabenanzahl (`length<15` → `run_time=1`, sonst `2`; `lag_ratio=min(4/max(1,length), 0.2)`) – übergeben Sie sie explizit, um präzise zu steuern; das Beispiel macht genau das.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

Erbt von `DrawBorderThenFill(Animation)` (RTMs eigene Implementierung). Sie ist eine **zweistufige Animation, die zuerst die Kontur zeichnet und dann die Füllung zeigt**, und zugleich der direkte Elternteil von `Write`; sie hat jedoch keine eigene automatische `lag_ratio`-Logik und unterteilt nicht in einzelne Striche, eignet sich also dafür, eine „Form mit Füllung“ als Ganzes erscheinen zu lassen. RTMs eigene Version führt **keine Typprüfung** durch.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(erforderlich) | das animierte Vektorobjekt; RTMs eigene Version führt keine Typprüfung durch |
| `run_time` | `float` | `2` | Gesamtdauer (von beiden Stufen gemeinsam genutzt). **akzeptiert** jede positive Zahl |
| `rate_func` | `Callable` | `double_smooth` | Jede der beiden Stufen erhält einen Glättungsdurchlauf, was das Gefühl von „Pause, dann Füllung“ erzeugt; **nicht empfohlen zu ändern** |
| `stroke_width` | `float` | `2` | Konturbreite in der ersten Stufe. **akzeptiert** jede positive Zahl |
| `stroke_color` | `str \| None` | `None` | Konturfarbe; bei `None` wird die eigene Konturfarbe des Objekts verwendet (oder seine Füllfarbe, wenn keine Kontur vorhanden ist) |
| `introducer` | `bool` | `True` | fügt das Objekt vor dem Abspielen zur Szene hinzu (RTMs eigene Version macht ihn zu einem expliziten Parameter mit Standardwert `True`; `False` kann übergeben werden) |
| rest | — | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: eine `DrawBorderThenFill`-Instanz.

#### Beispiel: eine blaue Kontur mit stroke_width=6 + stockende double_smooth-Füllung

Ein orangefarbenes Vollquadrat durchläuft beide Stufen: Zuerst wird mit `stroke_width=6`, `stroke_color=BLUE` eine dicke Kontur gezeichnet, dann folgt eine Pause, bevor orange gefüllt wird.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # dreizeilige Signaturbeschriftung
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # das gefüllte orangefarbene Quadrat
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # Beschriftung blendet von unten ein
        win.play(
            DrawBorderThenFill(                        # Parameter „vmobject“
                obj3,
                run_time=2.9,                          # Parameter „run_time“
                rate_func=double_smooth,               # Parameter „rate_func“: ein Glättungsdurchlauf pro Stufe
                stroke_width=6,                        # Parameter „stroke_width“: eine dickere Kontur
                stroke_color=BLUE,                     # Parameter „stroke_color“: eine blaue Kontur
                introducer=True),                      # Parameter „introducer“
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: zwei Stufen – `DrawBorderThenFill` zeichnet zuerst die Kontur des Quadrats mit einer blauen Linie der Breite `stroke_width=6` (`stroke_color=BLUE`), `double_smooth` sorgt für eine Pause zwischen den beiden Stufen, dann kommt die orangefarbene Füllung hinzu. Anders als `Write` unterteilt es nicht in einzelne Striche; die gesamte Kontur erscheint auf einmal.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (abstrakte Basisklasse, nicht zur direkten Verwendung empfohlen)

```python
ShowPartial(mobject, **kwargs)
```

Erbt von `ShowPartial(Animation)` (**dies ist eine ManimCE-Klasse**: `ShowPartial` steht nicht auf RTMs Exportliste ihrer eigenen 39 Animationen, daher stammt sie aus der integrierten ManimCE-Version, die von der obersten Ebene von `real_time_manim` importiert wird).

Sie ist eine **abstrakte Basisklasse** und in CE der Elternteil von Animationen, die „pro Frame nur einen Teil des Strichs zeigen“ (`Create`, `ShowPassingFlash`). Bei der Konstruktion wird geprüft, ob das Objekt eine Methode `pointwise_become_partial` besitzt; falls nicht, wird `TypeError` ausgelöst.

Eine direkte Instanziierung führt beim Abspielen zu `NotImplementedError("Please use Create or ShowPassingFlash")`, daher **sollte sie nicht direkt verwendet werden**; sie wird hier nur aufgeführt, um die Vererbungskette auf der CE-Seite zu erklären.

RTMs **eigene** `Create` / `ShowPassingFlash` sind **keine** Unterklassen davon (jede erbt direkt von `Animation`). Unter RTM kann sie tatsächlich abgespielt werden, indem man sie direkt übergibt: `real_time_manim/compat.py` patcht `_get_bounds` und rendert mit Grenzen im Create-Stil.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(erforderlich) | das animierte Objekt |
| rest | — | — | gemeinsame Parameter von `Animation` (diese Klasse hat keine zusätzlichen Parameter) |

> **Rückgabe**: eine `ShowPartial`-Instanz (**nicht direkt abspielen**, stattdessen `Create` / `ShowPassingFlash` verwenden).

#### Beispiel: die abstrakte Basisklasse direkt abgespielt, ein Kreis entlang seines Pfads gezeichnet

`ShowPartial(obj4, run_time=1.3, introducer=True)` wird konstruiert und einmal abgespielt, um den Effekt „einen Teil zeichnen“ zu sehen, den sie mit `Create` gemeinsam hat (unter RTM dank des Kompatibilitäts-Patches abspielbar).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # Titel schreiben

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # der Frame für Frame gezeichnete Kreis
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # Beschriftung blendet von unten ein
        win.play(
            ShowPartial(obj4,                          # Parameter „mobject“
                        run_time=2.1,                  # Parameter „run_time“
                        introducer=True),              # Parameter „introducer“
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Die abstrakte Basisklasse `ShowPartial(obj4, run_time=1.3)` wird direkt abgespielt – ein grüner Kreis wird entlang seines Pfads vom Startpunkt zum Endpunkt gezeichnet, aus derselben Familie wie `Create`; ihr Wert liegt darin, Elternteil von `Create` / `ShowPassingFlash` zu sein, daher sollte normaler Code sie nicht direkt verwenden.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

Siehe auch: [Lebenszyklus und gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md) · [Umgekehrtes Entfernen](02-Rückwärts-Entfernen-Uncreate-Unwrite-Add.md) · [Teilmengen sichtbar machen](03-Submobjects-nacheinander-enthüllen-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
