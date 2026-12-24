# Updater-Animationsklassen (direkt von `Scene.play` abgespielt)

Drei Updater-Animationen, die sich direkt an `Scene.play` übergeben lassen: Callback-Animationen mit einem Anfang und einem Ende.

## Parameter

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das getriebene Objekt (es erscheint während der Animation in der Szene) |
| `update_function` | `Callable[[Mobject], Any]` | — | die Funktion `f(mob)`, die `mobject` in jedem Frame erhält |
| `suspend_mobject_updating` | `bool` | `False` | ob der **bereits vorhandene** Updater des Objekts während der Animation pausiert wird |
| `**kwargs` | `Any` | — | wird an `Animation` weitergegeben (`run_time=`, `rate_func=`, …) |

> **Rückgabe**: `Animation`. Ruft `update_function(mobject)` über die **gesamte Dauer** des `play` wiederholt auf. Der Unterschied zu `add_updater`: Es handelt sich um eine **endliche Animation** (sie endet, wenn `run_time` abläuft), während ein Updater dauerhaft montiert bleibt.

#### Beispiel: eine Anzeige, die dem Punkt folgt

Ein gelber Punkt durchquert den Bildschirm. Im zweiten Play bewegt sich der Punkt zurück und `UpdateFromFunc(lab, follow)` hält das Label **direkt über dem Punkt** und zeigt dessen x-Koordinate in Echtzeit an — der Callback endet, sobald die Animation endet.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # gelber Punkt
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # Anzeige-Label
        lab.to_edge(UP, buff=0.5)   # zunächst oben platzieren
        self.add(dot, lab)   # zur Szene hinzufügen

        def follow(m):   # wird während der Animation in jedem Frame aufgerufen: Label über dem Punkt fixieren und die x-Koordinate des Punkts anzeigen
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der gelbe Punkt durchquert zunächst allein den Bildschirm (das Label ist noch oben fixiert und bewegt sich nicht).

Das zweite `play` führt zwei Animationen gleichzeitig aus — der Punkt bewegt sich zurück, während `UpdateFromFunc(lab, follow)` in jedem Frame über die **gesamten 1,2 Sekunden** hinweg `follow` aufruft, das Label über den Punkt setzt und dessen x-Koordinate ausschreibt (die Zahl läuft in Echtzeit mit).

Sobald `run_time` abgelaufen ist, stoppt der Callback automatisch und das Label bleibt dort, wo der letzte Frame es hinterlassen hat.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> Hinweis: Wählen Sie von den beiden mit `add_updater` das passende — für „für immer folgen“ einen Updater, für „nur während einer Animation folgen“ `UpdateFromFunc`.
>
> Das getriebene Objekt wird automatisch zur Szene hinzugefügt (ein vorheriges `add` ist nicht nötig); `suspend_mobject_updating=True` unterdrückt den eigenen Updater des Objekts während des Callbacks, damit sich beide nicht in die Quere kommen.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das getriebene Objekt |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | Signatur ist `func(mobject, alpha)`, wobei `alpha` der Fortschritt 0→1 nach `rate_func` ist |
| `suspend_mobject_updating` | `bool` | `False` | ob der bereits vorhandene Updater des Objekts während der Animation pausiert wird |
| `**kwargs` | `Any` | — | wird an `Animation` weitergegeben |

> **Rückgabe**: `Animation`. Eine Unterklasse von `UpdateFromFunc` für eigene Animationen, die **exakt nach Fortschritt interpolieren** — der Callback erhält zusätzlich ein `alpha` und kann damit **deterministische** Transformationen wie Farbverläufe und Positionsabbildungen ausführen.

#### Beispiel: Interpolation nach Fortschritt

Ein blaues Quadrat bewegt sich in 1 Sekunde vom Zentrum nach rechts, während seine Farbe über `alpha` von Blau nach Rot interpoliert — der Fortschritt selbst stammt aus dem `alpha`-Argument und ist in jedem Frame ein eindeutiger Wert.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # blaues Quadrat
        self.add(sq)   # zur Szene hinzufügen
        start = sq.get_center().copy()   # den Startpunkt merken

        def morph(m, alpha):   # nach Fortschritt interpolieren: Farbe Blau→Rot, nach rechts bewegen
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha läuft nach rate_func von 0→1
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Das `alpha`, das `morph(m, alpha)` des Quadrats erhält, ist der **Fortschritt nach `rate_func`** (standardmäßig ease-in-out, 0→1) — die Farbe interpoliert linear über `interpolate_color(BLUE, RED, alpha)` und die Position bildet linear über `start + alpha * RIGHT * 3.0` ab.

Während der 1-sekündigen Animation bleiben beide strikt im Gleichschritt: Zur Hälfte ist die Farbe genau auf halbem Weg zu Lila. Dies ist der kürzeste Weg, „mehrere Attribute aus einem einzigen Callback zu steuern“.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> Hinweis:
>
> - `alpha` hat `rate_func` bereits durchlaufen — für konstante Geschwindigkeit `rate_func=linear` übergeben.
> - Was der Callback tut, **muss eine reine Funktion von alpha sein** (gleiches alpha ergibt denselben Zustand), sonst springt die Wiedergabe bei wiederholten Frames.
> - Inkrementelle Transformationen (etwa 5° pro Frame drehen) sollten `UpdateFromFunc` + `dt` oder einen Updater verwenden.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Objekt, dessen relative Position gehalten wird |
| `tracked_mobject` | `Mobject` | — | das verfolgte Referenzobjekt |
| `**kwargs` | `Any` | — | wird an `Animation` weitergegeben |

> **Rückgabe**: `Animation`. Hält die Position von `mobject` relativ zu `tracked_mobject` während der Animation (der anfängliche Versatz wird aufgezeichnet und in jedem Frame mitgeführt).

#### Beispiel: ein Satellit und seine Referenz

Ein kleiner violetter Kreis sitzt zunächst über einem grünen Quadrat; spielt man `MaintainPositionRelativeTo(sat, ref)` zusammen mit einer Verschiebung des Quadrats nach rechts ab, bleibt der Versatz erhalten, sodass der Kreis wie ein Satellit mitwandert.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # Referenzquadrat
        sat = Circle(color=PURPLE, radius=0.35)   # Satellit
        sat.next_to(ref, UP, buff=0.25)   # zunächst über der Referenz einrasten: das ist die zu haltende relative Position
        self.add(ref, sat)   # zur Szene hinzufügen
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # die relative Position bleibt erhalten: beide bewegen sich gemeinsam
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der violette Kreis setzt sich mit `next_to` direkt über das grüne Quadrat — dieser anfängliche Versatz ist die „relative Position“, die gemerkt wird.

Im selben `play` bewegt sich das Quadrat 7 Einheiten nach rechts und `MaintainPositionRelativeTo(sat, ref)` hält den violetten Kreis in jedem Frame synchron zu diesem Versatz, sodass es aussieht, als flöge ein Satellit mit dem Quadrat mit. Wenn `run_time` endet, wird die Bindung gelöst und der Kreis bleibt, wo er ist.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> Hinweis: Die relative Position wird **beim Start der Animation** aufgezeichnet — richten Sie die Positionen vor dem Abspielen ein.
>
> Nach dem Ende der Animation wird die Bindung automatisch gelöst (es ist kein dauerhaftes Folgen); für ein dauerhaftes Folgen verwenden Sie `add_updater(lambda m: m.move_to(ref.get_center() + offset))` oder `always`.

---

Siehe auch: [Updaters](08-Updater-Methoden-auf-Mobject.md) | [Updater Utilities](08b-Updater-Dienstprogramme-Modulebene.md) | [ValueTracker](10-ValueTracker-animierbare-Zahlen.md)
