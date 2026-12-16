# Updater-Hilfsfunktionen und sich automatisch ändernde Objekte: 12.1 + changing.py

Diese Seite behandelt zwei Dinge: die Updater-Hilfsfunktionen aus 12.1 (Funktionen auf Modulebene, keine Animationsklassen) und die Objekte, die sich im Laufe der Zeit automatisch ändern (`changing.py`).

Ersteres gibt ein **Mobject mit angehängtem Updater** zurück; Letzteres ist ein **Mobject, das seinen eigenen Updater mitführt (keine Animation)**. Beide werden gleich verwendet: zuerst aufrufen, dann `self.add(...)`; `play` ist nicht nötig.

Alles gerendert und verifiziert (`override_animation` ist verdrahtet, zeigt aber keinen sichtbaren Parameterunterschied; siehe Ende der Seite). Zu den Animationsklassen siehe [01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte](01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md).

## Parameter

### Updater-Hilfsfunktionen aus 12.1 (Funktionen auf Modulebene, keine Animationsklassen)

**Zweck**: bequeme Möglichkeiten, einen Updater an ein Objekt anzuhängen. **Rückgabe**: das Mobject, das den Updater erhalten hat (einfach mit `self.add(...)` hinzufügen).

| Funktion (Quelle `mobject_update_utils.py`) | Signatur | Zweck |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | **erzeugt** das Objekt in jedem Frame mit `func()` neu (`mob.become(func())`); die Kombination mit `ValueTracker`, um „eine Tangente / einen Hilfskreis zu zeichnen, die/der sich mit einem Parameter ändert“, ist der klassische Einsatz |
| `always` | `always(method, *args, **kwargs) -> Mobject` | ruft `method(*args, **kwargs)` in jedem Frame auf (`method` muss eine gebundene Methode eines Mobjects sein), z. B. `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | wie `always`, aber die Argumente sind **Generatorfunktionen**, die in jedem Frame neu ausgewertet werden, z. B. `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | verschiebt `rate` Einheiten pro Sekunde mit konstanter Geschwindigkeit entlang `direction` |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | rotiert `rate` Radiant pro Sekunde (`**kwargs` gehen an `rotate`, z. B. `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | verwandelt eine beliebige Animation **in einen Updater auf diesem Mobject**: kein `play`; sie schreitet automatisch mit der Szenenzeit voran; `delay` ist die Verzögerung in Sekunden |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, eine Endlosschleife |
| `override_animation` | `override_animation(animation_class) -> decorator` | dekoriert eine Methode einer `Mobject`-Unterklasse, sodass eine gegebene Animationsklasse auf diesem Mobject **überschrieben** wird (Quelle `animation/animation.py`). Inzwischen verdrahtet: `Animation.__new__` von RTM konsultiert die Override-Registry, `animation_override_for` unterstützt Namensgleichheits-Fallback über Namespaces hinweg, `use_override=False` behält die ursprüngliche Klasse, und es funktioniert in beide Richtungen; kein sichtbarer Parameterunterschied, daher nicht demonstriert |

Schnellstart:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # kein play; schreibt automatisch mit der Zeit
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**Zeichnet den von einer Punktfunktion verfolgten Pfad auf und stellt ihn als Linie dar**: In jedem Frame ruft es `traced_point_func()` auf (eine Funktion ohne Argumente, üblicherweise `dot.get_center`) und hängt den neuen Punkt an sich selbst an. Wenn `dissipating_time` angegeben ist, **löst sich die Spur nach dieser Anzahl Sekunden Segment für Segment auf**, wodurch ein Nachzieh-Effekt entsteht. **Erbt von** `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | eine Funktion ohne Argumente, die den verfolgten Punkt zurückgibt (z. B. `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | Linienbreite der Spur |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | Farbe der Spur |
| `dissipating_time` | `float \| None` | `None` | Dauer der Auflösung; `None` = dauerhaft beibehalten |
| `**kwargs` | … | — | weitere `VMobject`-Parameter (`stroke_opacity=[0,1]` ergibt eine durchscheinende Spur, `fill_opacity`, …) |

> **Rückgabe**: eine `TracedPath`-Instanz (es ist ein `VMobject`; einfach mit `self.add(...)` hinzufügen).

Schnellstart:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

Umhüllt ein Objekt mit einem **Rand, der ständig die Farbe wechselt und vor- und zurückgezeichnet wird** und automatisch zyklisch läuft; gut geeignet, um einen Text durchgehend auffällig zu halten. Der Rand besteht aus zwei Kopien der Kontur, eine „zeichnet“ und eine „blendet aus“. **Erbt von** `AnimatedBoundary(VGroup)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | das Objekt, um das der Rand gezeichnet wird |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | zyklisch verwendete Farbfolge |
| `max_stroke_width` | `float` | `3` | maximale Konturbreite |
| `cycle_rate` | `float` | `0.5` | Geschwindigkeitsmultiplikator des Zyklus |
| `back_and_forth` | `bool` | `True` | `True` zeichnet vor und zurück, `False` zyklisch in eine Richtung |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | Rate Function zum Zeichnen / Ausblenden |
| `**kwargs` | … | — | `VGroup`-Parameter |

> **Rückgabe**: eine `AnimatedBoundary`-Instanz (ein `VGroup`; einfach mit `self.add(...)` hinzufügen).

Schnellstart:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### Beispiel: 12.1-Hilfsfunktionen / TracedPath / AnimatedBoundary Punkt für Punkt

Der fertige Clip für diese Seite zeigt jeweils ein Segment in der Reihenfolge always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird am Dateiende von __main__ verwendet


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   # Titel verwendet nur ASCII: Font-Fallback für zwei Engines ist stabiler
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: always_redraw(func) —— das Objekt in jedem Frame aus func() neu erzeugen ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # Parameter func: in jedem Frame neu erzeugt ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Schritt 2: always / f_always —— eine gebundene Methode in jedem Frame aufrufen / Argumente in jedem Frame neu auswerten ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # Parameter method(*args): feste Argumente, in jedem Frame aufgerufen ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # Parameter method(*Generatorfunktionen): in jedem Frame neu ausgewertet ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Schritt 3: always_shift / always_rotate —— kein play, ändert sich automatisch mit der Zeit ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # Parameter direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # Parameter rate=PI ✓ (Standard 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Schritt 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # Parameter animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # Parameter cycle=False / delay=0.3 ✓
        cycle_animation(                                    # Parameter animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # die Animation selbst wird nicht abgespielt; der Updater schreitet mit der Zeit voran
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Schritt 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— den Pfad eines Punkts aufzeichnen und als Linie darstellen ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # Parameter traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # Parameter stroke_width=5 ✓ (Standard 2)
            stroke_color=YELLOW,                            # Parameter stroke_color=YELLOW ✓ (Standard WHITE)
            dissipating_time=0.6,                           # Parameter dissipating_time=0.6 ✓ (Spur löst sich auf)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Schritt 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # Parameter vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # Parameter colors ✓ (Standard [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # Parameter max_stroke_width=4 ✓ (Standard 3)
            cycle_rate=3,                                   # Parameter cycle_rate=3 ✓ (Standard 0.5)
            back_and_forth=True,                            # Parameter back_and_forth=True ✓ (zeichnet vor und zurück)
            draw_rate_func=smooth,                          # Parameter draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # Parameter fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: sechs Segmente von „es bewegt sich ohne play“.

- Segment 1: `always_redraw` erzeugt in jedem Frame aus dem Winkel des `ValueTracker` einen blauen Punkt neu; wenn `alpha` von 0 auf π läuft, sieht man den Punkt auf einem Bogen laufen.
- Segment 2: `always` lässt ein oranges Quadrat in jedem Frame `next_to(der rote Punkt, DOWN)` ausführen; `f_always` lässt das Label am roten Punkt kleben, indem ein **neu ausgewertetes** `dot2.get_center` verwendet wird. Der rote Punkt bewegt sich 5 Einheiten nach rechts.
- Segment 3: `always_shift` + `always_rotate` lassen ein Dreieck gleichzeitig aufsteigen und rotieren; Sie führen nur `Wait(1.5)` aus, und die Zeit läuft von selbst weiter.
- Segment 4: `turn_animation_into_updater(Write(...))` schreibt „Welcome“ nach einer Verzögerung von 0.3 s automatisch, und `cycle_animation(ApplyWave(...))` lässt eine Welle endlos laufen; während `Wait(2.0)` bewegen sich nur die Updater.
- Segment 5: `TracedPath` zeichnet die Flugbahn des Startpunkts des rotierenden Kreises als gelbe Spur (`dissipating_time=0.6`; sie löst sich beim Zeichnen auf).
- Segment 6: `AnimatedBoundary` umhüllt „So shiny!“ mit einem hin- und herlaufenden Rand, der rot/grün/blau zyklisch wechselt.

Jedes Segment endet mit `clear_updaters()`, bevor die Bühne geleert wird, damit ein Updater nicht bis ins nächste Segment überlebt.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> Hinweis:
>
> - Diese „sich automatisch ändernden“ Objekte bewegen sich nur, weil **die Szenenzeit voranschreitet**. In RTM ist `win.play(Wait(...))` (oder ein anderes Play) nötig, damit die Zeit vergeht; bloßes `self.add` und Warten bewirkt nichts.
> - `turn_animation_into_updater` / `cycle_animation` sind inzwischen an RTMs eigene Animationsklassen angebunden (`t = origin + alpha*run_time` normalisierte Steuerung, am Ende entfernt; manim-Animationen durchlaufen weiterhin ihre ursprünglichen Funktionen), und beide Quellen können eingespeist werden; die Beispiele auf dieser Seite bleiben bei manims nativen Klassen (die Demo wurde nicht neu gerendert).
> - `method` von `always`/`f_always` muss eine **gebundene Methode** eines Mobjects sein.
> - Vor dem Wechsel des Segments an `clear_updaters()` denken, sonst wird das Objekt weiterhin vom alten Updater mitgezogen.

Siehe auch: [Updater-Animationen](01-Updater-Animationen-und-Updater-Werkzeuge-UpdateFromFunc-und-Verwandte.md) · [Updater (Mobject-Methoden)](../../02-Mobject/08-Updater-Methoden-auf-Mobject.md) · [Updater-Hilfsfunktionen (Mobject)](../../02-Mobject/08b-Updater-Dienstprogramme-Modulebene.md)
