# Die .animate-Syntax

„Jede Methode, die man auf einem Objekt aufruft", in eine Übergangsanimation zu verwandeln, ist das häufigste Muster in der Live-Vorschau.

## Parameter

### .animate (Eigenschaft)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | Die Schlüsselwörter direkt nach `.animate(...)` sind **keine Parameter von `Scene.play`**; sie werden per `setattr` auf das Animationsobjekt gesetzt, nachdem es erzeugt wurde (`run_time=`, `rate_func=`, `lag_ratio=`…); sie **müssen direkt nach `.animate` und vor dem Methodenaufruf stehen** |

> **Rückgabe**: ein `_AnimationBuilder`, den `Scene.play` schließlich in eine Animation verwandelt. `mob.set_fill(RED)` ändert sofort, `mob.animate.set_fill(RED)` spielt eine Übergangsanimation ab; mehrere Methoden lassen sich zu **einer** Animation verketten.

**Drei häufige Fallstricke**

1. Dasselbe Objekt darf in einem einzigen `play` nur einmal vorkommen: Schreiben Sie `m.animate.shift(RIGHT).rotate(PI)` statt es in zwei Animationen aufzuteilen.
2. `.animate` ist **lineare Interpolation zwischen Punkten**, keine Pfadanimation; um entlang eines Pfades zu wandern oder kontinuierlich um einen Winkel zu drehen, verwenden Sie `MoveAlongPath` / `Rotate` / `Rotating`.
3. Um kontinuierlichen Änderungen eines `ValueTracker` zu folgen, verwenden Sie einen updater statt `.animate`.

#### Beispiel: Verschieben, Verketten, Play-Parameter und `set`

Ein rotes Quadrat führt eine einfache Verschiebung aus, verkettet „Skalieren + Drehen" zu einer zweistufigen Animation und übergibt anschließend Play-Parameter über `animate(run_time=..., rate_func=there_and_back)`.

Ein oranges Rechteck demonstriert `set` mit `animate`.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #rotes Quadrat
        self.add(s)   #zur Szene hinzufügen
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #das schlichteste ".animate": eine Verschiebung
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #verkettet: eine Animation in zwei Schritten
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #Play-Parameter direkt nach ".animate"
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #oranges Rechteck
        self.add(rect)   #zur Szene hinzufügen
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #set mit animate: Größe auf die Zielmaße
        win.play(Wait(0.4))   #0.4 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Das rote Quadrat macht drei Schritte.

- `animate.shift`: die schlichteste Verwendung, eine Verschiebung.
- `animate.scale(1.5).rotate(PI / 6)`: verkettet Skalieren und Drehen **miteinander**, sodass eine einzige Animation beides fließend erledigt (die Aufteilung in zwei Plays dreht erst und skaliert danach — ein völlig anderes Erscheinungsbild).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: Play-Parameter direkt nach `.animate`, sodass das Quadrat nach unten fährt und wieder zurückkommt.

Das orange Rechteck rechts demonstriert `rect.animate.set(width=5.0)`: eine Übergangsanimation, die auf **Zielmaße** bringt (statt um einen Faktor).

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Parameter in Klammern bei `.animate(...)` **akzeptieren nur** Attribute, die für `setattr` auf dem Animationsobjekt zulässig sind (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…); an der Argumentposition einer Methode werden daraus Methodenargumente — `animate.shift(2)` und `animate(run_time=2)` sind zwei völlig verschiedene Dinge.
> - Verkettete Methoden werden der Reihe nach ausgeführt, und `run_time` ist die Gesamtdauer der **gesamten Kette**.
> - `lag_ratio=0.3` hat bei einem Objekt **ohne Submobjects** keine Wirkung; RTM gibt jetzt explizit eine `UserWarning` aus, statt stillschweigend zu bleiben.

### override_animate (Decorator auf Modulebene)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `method` | ungebundene Methode | — | die zu überschreibende Methode (definiert auf einer `Mobject`-Unterklasse) |

> **Rückgabe**: ein Decorator. Er legt für eine eigene Methode fest, „welche Animation abgespielt wird, wenn sie über `.animate` aufgerufen wird": Die dekorierte Methode gibt eine `Animation` zurück, und `.animate.method(...)` spielt diese ab, statt „direkt auszuführen und dann zu interpolieren". **Einschränkung**: Die überschriebene Methode **kann nicht** zusammen mit anderen Methoden in derselben `.animate`-Kette auftreten.

#### Beispiel: ein direkter Aufruf vs. ein `.animate`-Aufruf

`PulseSquare` definiert eine einfache Methode `pulse` (skaliert direkt, sofort) und kombiniert sie über `@override_animate(pulse)` mit einer `Transform`-Animation.

Der linke Block wird direkt aufgerufen und wächst sofort; der rechte Block wird über `.animate` aufgerufen und wächst fließend.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #eine eigene Unterklasse: eine einfache Methode mit einer eigenen Animation kombinieren
    def pulse(self, scale_factor):   #direkter Aufruf: direkt skalieren (sofort)
        self.scale(scale_factor)

    @override_animate(pulse)   #"pulse" mitteilen, welche Animation bei einem ".animate"-Aufruf abgespielt wird
    def _pulse_animation(self, scale_factor, anim_args=None):   #Parameter wie die Originalmethode, plus anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #Zielform
        return Transform(self, target, **anim_args)   #die Animation zurückgeben: fließendes Überblenden


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #links: direkt aufgerufen
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #rechts: über animate aufgerufen
        self.add(ds, ds2)   #zur Szene hinzufügen
        ds.pulse(1.4)   #ein direkter Aufruf → geht durch die einfache Methode (wächst sofort)
        win.play(Wait(0.5))   #die sofortige Änderung ansehen
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #ein ".animate"-Aufruf → durch die zurückgegebene Animation ersetzt (fließend)
        win.play(Wait(0.4))   #0.4 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: `PulseSquare.pulse(1.4)` ist normalerweise nur „ein direktes `scale`" — der linke Block wird direkt aufgerufen und wächst innerhalb eines Frames.

Auf derselben Klasse definiert die mit `@override_animate(pulse)` dekorierte Methode, „was bei einem `.animate`-Aufruf abgespielt wird": `ds2.animate.pulse(1.4)` im rechten Block löst sie aus, sie gibt eine `Transform` zurück (eine Momentaufnahme nach dem Skalieren), und der rechte Block wächst **fließend**. Eine Methode, zwei Aufrufstile, zwei Verhaltensweisen — das ist der Sinn von override.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Decorator-Methode (das mit einem Unterstrich beginnende `_xxx_animation`) hat eine Signatur aus den Parametern der Originalmethode plus `anim_args` (den Play-Parametern innerhalb von `.animate(...)`); ihr Rückgabewert muss eine `Animation` sein.
> - Die überschriebene Methode **kann nicht** mit anderen Methoden in derselben `.animate`-Kette gemischt werden (das führt zu einem Fehler oder umgeht das Override).
> - Ein direkter Aufruf geht immer durch die ursprüngliche Implementierung; beide Verhaltensweisen bleiben erhalten, indem man sie mit diesem Decorator auseinanderhält.

### add_animation_override / animation_override_for (Klassenmethoden)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | die zu ersetzende Animationsklasse, etwa `FadeIn` |
| `override_func` | Callable | — | eine Funktion, die die neue Animation zurückgibt und die Parameter des Konstruktors entgegennimmt |

> **Rückgabe**: `None` für die erstere; die registrierte Funktion oder `None` für die letztere. Registriert bzw. fragt programmatisch „die Ersatzimplementierung einer Animationsklasse für diese Unterklasse" ab — die Ebene unter `@override_animate`. Sie gilt **nur für die aktuelle Klasse** (nicht für Unterklassen); die zweimalige Registrierung derselben Animationsklasse löst eine `MultiAnimationOverrideException` aus.

#### Beispiel: FadeIn → FadeOut registrieren

Registrieren Sie für `FlashSquare` die Regel „`FadeIn` wird zu `FadeOut`": Lassen Sie die Registry-Abfrage ausgeben, und das Abspielen von `FadeIn(sq)` führt tatsächlich ein Ausblenden aus — das sichtbare Quadrat verschwindet auf der Stelle.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #nur eine Trägerklasse für die Registry
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #registrieren: FadeIn wird zu FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #nachschlagen: die registrierte Funktion holen
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #nie registriert: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #türkises Quadrat
        self.add(sq)   #zur Szene hinzufügen
        win.play(FadeIn(sq), run_time=0.6)   #der Code sagt FadeIn; die Registry tauscht FadeOut ein (das sichtbare Objekt blendet auf der Stelle aus)
        win.play(Wait(0.4))   #0.4 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: insgesamt drei Schritte.

- Zuerst wird auf der Klasse `FlashSquare` eine Regel registriert — „wenn diese Klasse auf `FadeIn` trifft, wird eine Funktion eingesetzt, die `FadeOut` zurückgibt".
- `animation_override_for(FadeIn)` schlägt die gerade registrierte Funktion nach, während `animation_override_for(Transform)` nichts findet und `None` zurückgibt.
- Dann wird ein bereits **auf dem Bildschirm befindliches** türkises Quadrat mit `win.play(FadeIn(sq))` abgespielt — die Registry greift, `FadeOut` läuft tatsächlich, und das Quadrat blendet auf der Stelle aus und verschwindet.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> Hinweis: Die Registrierung erfolgt **auf Klassenebene** und **wird nicht an Unterklassen vererbt**; die zweimalige Registrierung derselben Animationsklasse löst eine `MultiAnimationOverrideException` aus (entfernen Sie die alte, bevor Sie sie ändern).
>
> Diese API ist niedrigschwelliger als `@override_animate` — sie ersetzt **nach Animationsklasse**, während `@override_animate` **nach Methode** ersetzt; für alltägliche eigene Animationen ist Letzteres vorzuziehen.

---

Siehe auch: [Kopieren, Ableiten und Zustand](06-Kopieren-Ableiten-und-Zustand.md) | [Updater-Animationen](09-Updater-Animationsklassen-direkt-von-Scene.play-abgespielt.md)
