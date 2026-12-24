# Warten, Rate und Geschwindigkeit: Wait / ChangeSpeed / Animation

Die unter „Warten und Rate“ geführten Klassen:

- `Wait`: ein reines Warten.
- `ChangeSpeed`: weist jeder Animation anhand des Zeitprozentsatzes einen Geschwindigkeitsmultiplikator zu.
- `Animation`: die Basisklasse, direkt als Platzhalter instanziiert.

Alle drei wurden hinsichtlich des Renderings vermessen (`Wait` nutzt RTMs eigene Implementierung; `ChangeSpeed` wird durch `window/patches.py` mit `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` überbrückt (nicht in `compat.py`); `Animation` ist die manim-Basisklasse, die über die Zeitleiste gerendert wird). Ein Vergleich von 8 `rate_func`s innerhalb derselben Szene ist ebenfalls enthalten.

## Parameter

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

Sie erbt von `Wait(Animation)`. Sie ist die „Nichts-tun“-Animation: ein reines Warten von `run_time` Sekunden.

`stop_condition` ist eine argumentlose Funktion, die in jedem Frame ausgewertet wird; ein wahrheitswertiger Rückgabewert beendet sie vorzeitig; `frozen_frame` steuert, ob sie als Standbild gerendert wird (`None` lässt die Szene automatisch entscheiden, während `False` Updater weiterhin ausführt). `Wait` muss nur dann explizit konstruiert werden, wenn sie **auf eine `Succession`/`AnimationGroup`-Zeitleiste gesetzt werden soll**.

Verwandte API: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | Wartezeit in Sekunden |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | die in jedem Frame ausgewertete Endbedingung; beendet vorzeitig, wenn ihr Rückgabewert wahr ist; **wird sie zusammen mit `frozen_frame=True` angegeben, wird `ValueError` ausgelöst** (derselbe Fehler wie in manim). RTMs eigene `Wait` unterstützt sie ebenfalls, siehe [Play und Wait (Kapitel Szenen)](../../01-Szenen-und-Kameras/Szenen/03-Abspielen-und-Warten-die-Familie-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | ob der Frame eingefroren wird; `None` entscheidet automatisch (friert ein, wenn die Szene überhaupt keinen Updater hat, andernfalls wird schrittweise fortgefahren); bei `True` werden Updater nie angetrieben und das Bild ist eingefroren |
| `rate_func` | `Callable` | `linear` | die Fortschrittsfunktion während des Wartens (normalerweise keine Änderung nötig – während eines Wartens gibt es auf dem Bildschirm nichts zu interpolieren) |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: eine `Animation` (an `play` übergeben oder auf eine `Succession`/`AnimationGroup`-Zeitleiste setzen).

#### Beispiel: reines Warten von 1,7 Sekunden mit run_time

Ein blaues Quadrat mit `Wait(1.7)` hält einfach 1,7 Sekunden an und betritt bzw. verlässt die Szene mit `FadeIn`/`FadeOut` davor und danach.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # das blaue Quadrat während des Wartens
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # der Hinweistext für das Warten
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # Label und Quadrat werden eingeblendet
        win.play(Wait(1.7))   # Parameter „run_time“: 1 Sekunde warten, ohne etwas zu tun
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # die gesamte Gruppe wird zum Abschluss ausgeblendet
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Nachdem das Label eingeblendet wurde, hält `win.play(Wait(1.7))` 1,7 Sekunden lang an – `run_time` ist die Anzahl der Sekunden, die angehalten wird, das Bild friert ein und es passiert nichts, anschließend wird die gesamte Gruppe zum Abschluss ausgeblendet.

Die 0,9-sekündige Ein- und Ausblendung um das Warten herum lässt das Ergebnis davor und danach zur Ruhe kommen.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

Erbt von `ChangeSpeed(Animation)`, aus `animation/speedmodifier.py`; auf der RTM-Seite wird es durch **`window/patches.py`** verdrahtet (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` überbrückt RTMs eigene Sub-Animationen in manims `ChangeSpeed` – **nicht in `compat.py`**).

**Geschwindigkeitsänderungen zu einer anderen Animation hinzufügen**: Geben Sie an Knotenpunkten, die als Prozentsätze von `run_time` angegeben werden, unterschiedliche Geschwindigkeitsmultiplikatoren an (`1` = normal, `0.1` = Zeitlupe, `0` = angehalten), mit sanften Übergängen zwischen den Knoten. Intern schreibt es die `rate_func` der Sub-Animationen um und berechnet die Gesamtdauer auf der neuen Zeitleiste neu.

Es darf jeweils nur ein `ChangeSpeed` mit `affects_speed_updaters=True` gleichzeitig laufen, andernfalls `AssertionError`.

Statische Methode `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: Nur mit ihr hinzugefügte Updater reagieren auf die Geschwindigkeitsänderung (wenn die Funktionssignatur `dt` entgegennimmt, wird das geschwindigkeitsangepasste `dt` eingespeist).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | die Animation, deren Geschwindigkeit geändert wird (`AnimationGroup` wird pro Sub-Animation verarbeitet und unverändert neu aufgebaut) |
| `speedinfo` | `dict[float, float]` | — | `{Zeitprozentsatz: Geschwindigkeitsmultiplikator}`. **akzeptiert** z. B. `{0.3:1, 0.6:0.1, 1:1}`; ein fehlendes `0` wird mit `1` aufgefüllt, ein fehlendes `1` mit dem letzten Multiplikator |
| `rate_func` | `Callable \| None` | `None` | überschreibt die Rate-Funktion der umschlossenen Animation (`None` verwendet ihre eigene) |
| `affects_speed_updaters` | `bool` | `True` | ob mit `ChangeSpeed.add_updater` hinzugefügte Updater ebenfalls der Geschwindigkeitsänderung folgen |
| `**kwargs` | `Any` | — | gemeinsame Parameter von `Animation` (`run_time` wird intern auf der neuen Zeitleiste berechnet) |

> **Rückgabe**: eine `Animation` (an `play` übergeben).

#### Beispiel: speedinfo nach Prozentwerten, zwei kollidierende Punkte

Zwei kollidierende Punkte führen jeweils eine 1-sekündige Verschiebung aus (`AnimationGroup` startet sie gemeinsam), umschlossen von `ChangeSpeed`, um sie nach Fortschrittsprozentsatz zu takten: normale Geschwindigkeit für die ersten 30 %, 0,25× Zeitlupe in der Mitte, 2× Schnellvorlauf am Ende.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # Label und die beiden kollidierenden Punkte werden eingeblendet
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # Parameter „speedinfo“: normale Geschwindigkeit für die ersten 30 %, in der Mitte 0,25x, am Ende 2x
            rate_func=linear,                      # Parameter „rate_func“
            affects_speed_updaters=True))          # Parameter „affects_speed_updaters“
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die roten und blauen Punkte verschieben sich aufeinander zu, und `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` taktet sie nach Fortschrittsprozentsatz – normale Geschwindigkeit für die ersten 30 %, Abfall auf 0,25× Zeitlupe von 30 % bis 50 % (eine sichtbare Pause), dann 2× Schnellvorlauf ab 50 % bis zum Ende.

`rate_func=linear` hält die Geschwindigkeit innerhalb jedes Segments konstant, ohne Easing.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### Beispiel: Ein mit add_updater angehängter Updater folgt der Geschwindigkeitsänderung

Die Verschiebung des gelben Punkts wird nicht als Animation abgespielt, sondern von einem mit `ChangeSpeed.add_updater` angehängten Updater gemäß `dt` akkumuliert; umschlossen von `ChangeSpeed(Wait(2.5), ...)`, **folgt sogar der Updater der Geschwindigkeitsänderung** – während des mittleren Segments mit 0,15× hält der gelbe Punkt fast an.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeiliges Signatur-Label
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # Label und Spur werden eingeblendet
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # Parameter „ChangeSpeed.add_updater“: einen geschwindigkeitsändernden Updater anhängen
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # Parameter „speedinfo“: 0,15x Zeitlupe in der Mitte
                             affects_speed_updaters=True))
        m.clear_updaters()   # den Updater lösen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Die Verschiebung des gelben Punkts wird von dem mit `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` angehängten Updater gemäß `dt` akkumuliert, umschlossen von `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` – normales Gleiten für die ersten 30 %, fast anhaltend bei 0,15× in der Mitte, dann zurück zur normalen Geschwindigkeit bis zum Ende.

Nach dem Abspielen löst `clear_updaters` ihn.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Schlüssel von `ChangeSpeed.speedinfo` sind **Fortschrittsprozentsätze** (0~1), nicht Sekunden.
> - Es darf jeweils nur ein `affects_speed_updaters=True` gleichzeitig laufen; mehrere gestapelt lösen `AssertionError` aus.
> - Damit ein eigener Updater auf die Geschwindigkeitsänderung reagiert, muss er mit `ChangeSpeed.add_updater` angehängt werden; das `dt` eines gewöhnlichen `add_updater` bleibt von der Geschwindigkeitsänderung unberührt.

### `Animation` (die direkt verwendete Basisklasse)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

Die Basisklasse aller Animationen, aus `animation/animation.py`. Direkt instanziiert „**nimmt sie `run_time` Sekunden in Anspruch, ohne etwas zu ändern**“ (sie interpoliert das mobject in jedem Frame auf sich selbst zurück) und wird häufig als Platzhalter in `Succession`/`LaggedStartMap` verwendet.

Sie ist außerdem der Ausgangspunkt für benutzerdefinierte Animationen: leiten Sie eine Unterklasse davon ab und überschreiben Sie `interpolate_mobject()`, um eine eigene Animation zu schreiben.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Objekt, auf das eingewirkt wird |
| `lag_ratio` | `float` | `0.0` | das Staffelungsverhältnis bei Kombination mit anderen Animationen |
| `run_time` | `float` | `1.0` | Dauer (Sekunden) |
| `rate_func` | `Callable` | `smooth` | Fortschrittsfunktion |
| `reverse_rate_function` | `bool` | `False` | ob die Fortschrittsfunktion umgekehrt werden soll |
| `name` | `str \| None` | `None` | Name der Animation |
| `remover` | `bool` | `False` | ob nach Abschluss aus der Szene entfernt werden soll |
| `suspend_mobject_updating` | `bool` | `True` | ob der eigene Updater des mobjects während der Wiedergabe ausgesetzt werden soll |
| `introducer` | `bool` | `False` | ob vor dem Abspielen zur Szene hinzugefügt werden soll |
| `use_override` | `bool` | `True` | ob die `override_animation`-Überschreibung verwendet werden soll |

> **Rückgabe**: eine `Animation`. Eine nackte `Animation` ändert das Bild nicht; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` haben keine sichtbare Wirkung (siehe „Nicht demonstrierbar“).

#### Beispiel: Platzhalter der Basisklasse für 2,0 Sekunden

Eine nackte `Animation` nimmt 2,0 Sekunden in Anspruch, ohne etwas zu ändern – das grüne Quadrat bewegt sich überhaupt nicht, und genau so wird sie als Platzhalter auf einer Zeitleiste verwendet.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # das grüne Quadrat, das als Platzhalter stehen bleibt
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # Label und Quadrat werden eingeblendet
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # Parameter „mobject“ / „run_time“ / „rate_func“: nimmt 1,2 Sekunden in Anspruch
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `Animation(sq, run_time=2.0, rate_func=linear)` interpoliert das grüne Quadrat in jedem Frame auf sich selbst zurück – auf dem Bildschirm passiert nichts, und die Zeitleiste verstreicht tatsächlich um 2,0 Sekunden.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## Rate-Funktionen auf einen Blick

`rate_func` ist ein gemeinsamer Parameter aller Animationen (Syntax und Standardwerte siehe [Gemeinsame Parameter](../Allgemein/01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md)).

Dieselbe Verschiebungsanimation wird gleichzeitig mit den 8 am häufigsten verwendeten Rate-Funktionen verglichen: Zuerst laufen die 4 aus der Glättungs-/Impuls-Familie, dann werden dieselben Punkte zurückgesetzt und die 4 aus der Hin-und-zurück-/Überschwing-Familie laufen.

#### Beispiel: dieselbe Verschiebungsanimation × 8 Rate-Funktionen

Vier farbige Punkte führen dieselbe `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)` aus und ändern nur `rate_func`: der erste Durchgang `linear` / `smooth` / `rush_into` / `rush_from`, und nach dem Zurücksetzen der zweite Durchgang `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # die manim-Szene „self“ an das RTM-Fenster „win“ binden
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Label wird von unten eingeblendet
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # die vier Spuren werden positioniert
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # Parameter „rate_func“ x4: laufen gemeinsam, um die Positionen auseinanderzuziehen
        win.play(Wait(0.9))   # pausieren, um das Ergebnis zu sehen
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # das Label austauschen
        for d in dots1:   # sie ohne Animation an den Start zurücksetzen: die Attribute direkt ändern
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signatur-Label des zweiten Durchgangs
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # das Label des zweiten Durchgangs wird eingeblendet
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # Parameter „rate_func“ x4: Hin und zurück / Abklingen / Quetschen / Wackeln
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Vier farbige Punkte auf vier Spuren führen **dieselbe** Verschiebungsanimation aus, ändern nur `rate_func` und starten gleichzeitig, sodass die Positionen sofort auseinanderdriften:

- `linear` konstante Geschwindigkeit im Mittelteil;
- `smooth` an beiden Enden langsam;
- `rush_into` langsam hinein, schnell hinaus;
- `rush_from` schnell hinein, langsam hinaus.

Dann werden dieselben Punkte ohne Animation an den Start zurückgesetzt und der zweite Durchgang läuft:

- `there_and_back` kehrt zum Start zurück;
- `exponential_decay` schießt in einem Schritt bis zum Ende;
- `squish_rate_func(linear, .35, .65)` schnell in der Mitte, langsam an beiden Enden;
- `wiggle` wackelt mit einem Überschwingen hin und her.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> Hinweis:
>
> - `squish_rate_func(linear, 0.35, 0.65)` ist das Idiom „Aufruf gibt eine Funktion zurück“ – rufen Sie es zuerst auf, um die umschlossene Funktion zu erhalten, und übergeben Sie dann diese.
> - `rate_func` ist für **Animationen mit Verschiebung** gedacht; bei `Wait` hat es keine sichtbare Wirkung.

---

Siehe auch: [Parameter von play und wait](../Allgemein/02-Parameter-von-Scene.play-wait-pause-wait_until.md) · [Succession](../Komposition/02-Succession-sequentielle-Wiedergabe.md) · [Updater-Animationen](../Updater-Animationen/01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md)
