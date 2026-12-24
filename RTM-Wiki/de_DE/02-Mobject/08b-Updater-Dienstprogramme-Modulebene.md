# Updater-Dienstprogramme (Modulebene)

Auf Modulebene bereitgestellte Komfortfunktionen von `manim.animation.updaters`: Neuzeichnen in einer Zeile, gleichmäßige Translation/Rotation und das Umwandeln einer Animation in einen Updater.

## Parameter

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | aufrufbare Funktion ohne Parameter | — | eine Factory-Funktion, die ein neues `Mobject` zurückgibt |

> **Gibt zurück**: das `Mobject`, an dem der Updater bereits angebracht ist (also das erste Ergebnis von `func()`); füge es einfach über `self.add(...)` hinzu. Der Standardweg, damit ein `ValueTracker` „eine Form, die vom aktuellen Wert abhängt“ antreibt – bei jedem Frame wird die Factory erneut ausgeführt und ihr Ergebnis per `become` übernommen.

#### Beispiel: ein Punkt auf einer Strecke

Ein `ValueTracker` bewegt sich entlang einer Strecke, und `always_redraw` zeichnet bei jedem Frame einen Punkt anhand des aktuellen Werts neu – die Position des Punkts folgt der Zahl in Echtzeit.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        alpha = ValueTracker(0.0)   # ValueTracker
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   # ein Streckenabschnitt
        self.add(track)   # zur Szene hinzufügen
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   # den Punkt bei jedem Frame anhand des aktuellen Werts neu zeichnen
        self.add(bead)   # zur Szene hinzufügen (der Rückgabewert ist das Objekt mit bereits angebrachtem Updater)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   # den Tracker antreiben: der Punkt wandert gleichmäßig entlang der Strecke
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die graue Strecke verläuft von `x=-3` bis `x=+3`; während der `ValueTracker` von 0 bis 6 animiert, baut `always_redraw(lambda: Dot(...))` **bei jedem Frame** einen brandneuen Punkt – seine Position wird aus `alpha.get_value()` berechnet und per `become` auf den alten Punkt übernommen.

Der Effekt ist ein roter Punkt, der gleichmäßig entlang der Strecke gleitet: Die Zahl ändert sich, und die Form wird stets an Ort und Stelle berechnet und gezeichnet. Dies ist das Standardvorgehen für „eine Form, die von einem sich ändernden Wert abhängt“.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> Hinweis: Die Factory-Funktion muss ein **neues Objekt** zurückgeben und wird bei jedem Frame ausgeführt – lege daher keine aufwendigen Arbeiten hinein (etwa jedes Mal ein `Text`-Objekt konstruieren).
>
> Das Objekt aus `always_redraw` kann auch direkt in eine `play`-Animation übergeben werden (etwa `TransformFromCopy`); intern ist es nur `add_updater` + `become`.

### always / f_always (Funktionen auf Modulebene)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `method` | gebundene Methode | — | muss eine Methode auf einer `Mobject`-Instanz sein, sonst schlägt die Assertion fehl |
| `*args` | beliebig | — | feste Parameter, die beim Anhängen einmal ausgewertet werden (nur `always`) |
| `*arg_generators` | aufrufbare Funktionen ohne Parameter | — | Argumentgeneratoren, die einmal pro Frame aufgerufen und dann an die Zielmethode übergeben werden (nur `f_always`) |

> **Gibt zurück**: das `Mobject`, zu dem die Methode gehört. Hat denselben Namen wie die Eigenschaft `Mobject.always`, ist aber **etwas anderes**; die Parameter von `always` werden beim Anhängen einmal ausgewertet, während die von `f_always` bei jedem Frame ausgewertet werden – der einzige Unterschied zwischen beiden.

#### Beispiel: eine mitlaufende Beschriftung pro Zeile

`always(tag.next_to, sq, UP, ...)` hält die gelbe Beschriftung dauerhaft über dem Quadrat; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` verwendet Argumentgeneratoren, um die grüne Beschriftung darunter zu halten.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   # blaues Quadrat
        self.add(sq)   # zur Szene hinzufügen
        tag = Text("always", font_size=24, color=YELLOW)   # die obere Beschriftung
        always(tag.next_to, sq, UP, buff=0.3)   # always: Parameter werden beim Anhängen einmal ausgewertet (die Referenz funktioniert weiter)
        self.add(tag)   # zur Szene hinzufügen
        tag2 = Text("f_always", font_size=24, color=GREEN)   # die untere Beschriftung
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   # f_always: Die Argumentgeneratoren werden bei jedem Frame neu ausgewertet
        self.add(tag2)   # zur Szene hinzufügen
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   # die beiden Beschriftungen, eine oben und eine unten, folgen die ganze Zeit
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die gelbe Beschriftung über dem blauen Quadrat wird mit `always(tag.next_to, sq, UP, buff=0.3)` angebracht – der Parameter `sq` ist eine Referenz, daher reicht es, ihn beim Anhängen einmal auszuwerten (seine Position wird bei jeder Ausführung neu gelesen).

Die grüne Beschriftung darunter verwendet `f_always`, wobei die Referenz als `lambda: sq` und die Richtung als `lambda: DOWN` geschrieben wird; beide werden einmal pro Frame aufgerufen, bevor sie übergeben werden.

Während der 0,8 s, in denen sich das Quadrat nach rechts bewegt, folgen die beiden Beschriftungen die ganze Zeit oben und unten – für den Alltag funktioniert beides, aber wenn man „bei jedem Frame eine andere Referenz / Richtung“ benötigt, kann das nur `f_always` leisten.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> Hinweis:
>
> - Was `always` entgegennimmt, muss eine **gebundene Methode** sein (`tag.next_to`, nicht `Tag.next_to`); bei falscher Übergabe lässt `assert_is_mobject_method` einen `AssertionError` auslösen.
> - Die Parameter behalten den Wert vom Zeitpunkt des Anhängens – für Werte, die sich ändern, `f_always` verwenden.
> - Diese Funktion und die Eigenschaft `Mobject.always` (siehe [Updater](08-Updater-Methoden-auf-Mobject.md)) sind zwei getrennte Implementierungen mit nahezu identischem Verhalten.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Objekt, das bewegt / rotiert wird |
| `direction` | Vektor | `RIGHT` | die Richtung der Translation (sie wird normalisiert, daher spielt die Länge keine Rolle) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | die pro Sekunde zurückgelegte Strecke / der pro Sekunde gedrehte Winkel |
| `**kwargs` | `Any` | — | nur `always_rotate`: wird an `Mobject.rotate` durchgereicht (etwa `about_point=`) |

> **Gibt zurück**: dieses Objekt. Jede Funktion hängt einen zeitbasierten Updater an – das Objekt bewegt/rotiert sich gleichmäßig, **ohne dass es davon weiß**, wird nicht mit `play` abgespielt und schreitet mit der Szenenzeit fort; mit `clear_updaters()` lässt es sich stoppen. Das Beispiel zeigt außerdem `assert_is_mobject_method` (eine Hilfsfunktion zur Argumentprüfung, die bestätigt, dass das Übergebene eine gebundene `Mobject`-Methode ist; sie gibt `None` zurück).

#### Beispiel: gleichzeitig bewegen und rotieren

Ein grünes Dreieck hängt sowohl `always_shift` (1 pro Sekunde nach rechts bewegen) als auch `always_rotate` (90° pro Sekunde) an, bewegt und rotiert 1,2 s lang gleichzeitig, und `clear_updaters()` stoppt beides gemeinsam.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   # grünes Dreieck
        self.add(tri)   # zur Szene hinzufügen
        assert_is_mobject_method(tri.shift)   # Hilfsfunktion zur Argumentprüfung: bestätigt, dass es eine gebundene Methode auf einem Mobject ist (gibt None zurück)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   # gleichmäßige Translation nach rechts: 1.0 Einheit pro Sekunde
        always_rotate(tri, rate=PI / 2)   # gleichmäßige Eigenrotation: 90° pro Sekunde
        win.play(Wait(2.0))   # gleichzeitig bewegen und rotieren
        tri.clear_updaters()   # beide Updater gemeinsam stoppen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das gefüllte grüne Dreieck hängt `always_shift(direction=RIGHT, rate=1.0)` und `always_rotate(rate=PI / 2)` an – zwei **unabhängige** zeitbasierte Updater, die es gleichzeitig antreiben, sodass es während des 1,2-sekündigen `Wait` 1,2 Einheiten nach rechts gleitet, während es sich um etwa 108° im Uhrzeigersinn dreht.

Kein `play`, keine Animationsklassen – alles wird bei jedem Frame von der Render-Schleife angetrieben; `clear_updaters()` stoppt beides. `assert_is_mobject_method(tri.shift)` demonstriert die Argumentprüfung, die diese Funktionen intern verwenden (sie gibt `None` zurück).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> Hinweis: Mehrere `always_*`-Aufrufe stapeln sich (jeder ist sein eigener Updater); `always_rotate` rotiert standardmäßig um den eigenen Mittelpunkt – mit `about_point=` lässt sich um einen anderen Punkt rotieren.
>
> Für „eine Weile laufen, eine Weile stoppen“ muss man Updater selbst anhängen/entfernen oder zu einer `animate`-Animation wechseln.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | die Animation, die in einen Updater umgewandelt werden soll (**sie läuft nicht über `play`**) |
| `cycle` | `bool` | `False` | ob endlos wiederholt werden soll (`cycle_animation` ist Kurzform für `cycle=True`) |
| `delay` | `float` | `0` | die Sekunden Verzögerung, bevor sie startet |

> **Gibt zurück**: das `Mobject`, zu dem die Animation gehört. Sie läuft nicht über `play` und schreitet automatisch mit der Szenenzeit fort; wenn sie endet, entfernt sie ihren Updater (mit `cycle=True` läuft sie endlos weiter, bis man sie von Hand mit `clear_updaters()` stoppt).

#### Beispiel: eine volle Umdrehung vs. endloses Drehen

Der linke Block mit `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)` stoppt nach einer vollen Umdrehung von selbst; der rechte Block mit `cycle_animation(...)` dreht sich weiter, bis er von Hand gestoppt wird.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   # links: endet nach einer vollen Umdrehung
        self.add(sq)   # zur Szene hinzufügen
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   # die Animation in einen Updater umwandeln: er schreitet mit der Szenenzeit fort
        win.play(Wait(1.6))   # beobachten, wie sie von selbst eine volle Umdrehung abschließt
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   # rechts: wiederholt sich endlos
        self.add(sq2)   # zur Szene hinzufügen
        cycle_animation(Rotate(sq2, angle=TAU))   # Kurzform für cycle=True: sie dreht sich endlos weiter
        win.play(Wait(1.6))   # beobachten, wie sie sich weiterdreht
        sq2.clear_updaters()   # stoppen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die beiden Quadrate erhalten jeweils eine Form von „eine Animation in einen Updater umwandeln“.

Die `Rotate`-Animation des linken Blocks wird **nicht** an `play` übergeben; stattdessen wandelt `turn_animation_into_updater(...)` sie in einen Updater um – sie rotiert von selbst mit der Szenenzeit und endet nach einer vollen Umdrehung (`TAU`) automatisch. Der rechte Block verwendet `cycle_animation(...)` (d. h. `cycle=True`), um endlos zu wiederholen, sodass sie sich in denselben 0,9 s so weit dreht, wie sie kommt, und `clear_updaters()` sie schließlich von Hand stoppt.

Gut geeignet für Effekte wie „im Hintergrund weiterdrehen/-blinken“, die nicht `play` belegen sollen.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> Hinweis: Sobald das Animationsobjekt übergeben wurde, **nicht selbst mit `play` abspielen** (das würde es doppelt antreiben); eine Animation mit `cycle=True` muss von Hand gestoppt werden.
>
> `delay=` staffelt den Start mehrerer Animations-Updater.

---

Siehe auch: [Updater](08-Updater-Methoden-auf-Mobject.md) | [Updater-Animationen](09-Updater-Animationsklassen-direkt-von-Scene.play-abgespielt.md) | [ValueTracker](10-ValueTracker-animierbare-Zahlen.md)
