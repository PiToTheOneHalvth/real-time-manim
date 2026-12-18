# Circumscribe und Focus (Circumscribe, FocusOn, Wiggle)

Drei Aufmerksamkeits-Animationen: ein temporärer Rahmen, der um ein Objekt gezeichnet wird, ein Leuchten, das sich zu einem Fokus zusammenzieht, und ein kurzes „Schütteln“ eines Objekts.

## Parameter

### `Circumscribe` 

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**Zeichnet einen temporären Rahmen um das Objekt und löscht ihn anschließend wieder**; **beachte, dass `shape` eine Klasse erwartet, keine Instanz**.

Die beiden Versionen validieren `shape` unterschiedlich:

- Die **CE-Version** akzeptiert nur `Rectangle` / `Circle` und wirft für alles andere `ValueError("shape should be either Rectangle or Circle.")`.
- **RTMs eigene Version wirft nicht**: `shape is Rectangle` läuft über `SurroundingRectangle`, und **alles andere wird als `Circle` behandelt** (übergibt man ein `Dot` o. Ä., wird stillschweigend ein Kreis gezeichnet).

**Erbt** von `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (RTMs eigene Kette ist isomorph zu der von CE).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das umkreiste Objekt |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | die Rahmenform als **Klasse** (`Rectangle` oder `Circle`) |
| `fade_in` | `bool` | `False` | der Rahmen blendet ein (und die Zeichenrichtung wird umgekehrt) |
| `fade_out` | `bool` | `False` | der Rahmen blendet aus |
| `time_width` | `float` | `0.3` (Sentinel-Standardwert) | nun verdrahtet (2026-10-16, Test `tests/test_gap_indication_fade.py`): wird der Wert **explizit** übergeben (auch ein explizites `0.3`), wechselt der Nicht-Fade-Zweig auf die `ShowPassingFlash`-Strahl-Semantik (pro Frame leuchtet nur ein kurzes Stück der Breite `time_width`); **wird er nicht übergeben, bleibt das alte progressive Zeichnen per `Create`** (bestehende Renderings sind Frame für Frame unverändert; der Standardwert wird über ein Sentinel-Objekt erkannt und `signature` gibt weiterhin `0.3` aus); der Zweig `fade_in`/`fade_out=True` **ignoriert** diesen Parameter (beide Beispiele auf dieser Seite nehmen den Fade-Zweig) |
| `buff` | `float` | `SMALL_BUFF` | der Abstand zwischen Rahmen und Objekt |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | die Rahmenfarbe. RTMs eigene Version schreibt `None` als Standardwert und fällt intern auf manims **`YELLOW`** zurück (eher cremig) |
| `run_time` | `float` | `1` | die Gesamtdauer (im Fade-Modus wird sie gleichmäßig auf beide Hälften aufgeteilt) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | die Linienbreite des Rahmens |
| `**kwargs` | … | — | werden an die interne `Succession` und ihre Sub-Animationen weitergereicht |

> **Rückgabe**: eine `Circumscribe`-Instanz.

Einzeiler:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn` 

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

Ein „Fokus“-Effekt, bei dem **ein großes Leuchten auf den Zielpunkt zusammenschrumpft** und einen kleinen hellen Punkt hinterlässt (intern wird zuerst ein großer `Dot` mit Radius = Bildschirmradius aufgebaut und dieser dann in einen kleinen, am Ziel haftenden Punkt transformiert); er wird nach dem Ende automatisch entfernt (`remover=True`). **Erbt** von `FocusOn(Transform)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (erforderlich) | der Fokuspunkt; wird ein mobject übergeben, wird dessen Zentrum verwendet |
| `opacity` | `float` | `0.2` | die Deckkraft des Leuchtens nach dem Fokussieren |
| `color` | `ParsableManimColor` | `GREY` | die Farbe des Leuchtens |
| `run_time` | `float` | `2` | die Dauer |
| `**kwargs` | … | — | gemeinsame Parameter von `Transform`/`Animation` |

> **Rückgabe**: eine `FocusOn`-Instanz.

Einzeiler:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle` 

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

Das Objekt **skaliert leicht und schwingt `n_wiggles`-mal nach links und rechts** an Ort und Stelle und kehrt dann in den Normalzustand zurück (mithilfe der Rate Function `wiggle`), als würde es „geschüttelt“; der Unterschied zu `ApplyWave` besteht darin, dass `Wiggle` das gesamte Objekt schwingen lässt, während `ApplyWave` eine Welle durch sein Inneres laufen lässt. **Erbt** von `Wiggle(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das geschüttelte Objekt |
| `scale_value` | `float` | `1.1` | der temporäre Vergrößerungsfaktor |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | der Winkel einer einzelnen Schwingung |
| `n_wiggles` | `int` | `6` | die Anzahl der Schwingungen |
| `scale_about_point` | `Point3DLike \| None` | `None` | das Skalierungszentrum; `None` verwendet das Zentrum des Objekts |
| `rotate_about_point` | `Point3DLike \| None` | `None` | das Rotationszentrum; `None` verwendet das Zentrum des Objekts |
| `run_time` | `float` | `2` | die Dauer |
| `**kwargs` | … | — | gemeinsame Parameter von `Animation` |

> **Rückgabe**: eine `Wiggle`-Instanz.

Einzeiler:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### Beispiel: beide Circumscribe-Rahmen / FocusOn / Wiggle Punkt für Punkt demonstriert

Der Seitenclip zeigt Circumscribe (Rechteck) → Circumscribe (Kreis) → FocusOn → Wiggle in dieser Reihenfolge, je ein Segment, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird am Dateiende von __main__ verwendet


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #Der Titel verwendet nur ASCII: der Font-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— Schritt 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # Parameter mobject ✓
            shape=Rectangle,                         # Parameter shape=Rectangle (eine Klasse, keine Instanz) ✓
            fade_in=False,                           # Parameter fade_in=False ✓
            fade_out=True,                           # Parameter fade_out=True ✓ (Standard False: der Rahmen blendet aus)
            time_width=0.3,                          # Parameter time_width=0.3 (hier fade_out=True: der Fade-Zweig ignoriert diesen Parameter)
            buff=SMALL_BUFF,                         # Parameter buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # Parameter color=PURE_YELLOW ✓
            run_time=2.5,                            # Parameter run_time=1.6 ✓ (im Fade-Modus wird sie gleichmäßig auf beide Hälften aufgeteilt)
            stroke_width=6,                          # Parameter stroke_width=6 ✓ (Standard 4)
        )
        # fügt das Label lbl von Hand zur Szene hinzu (.mobject von Circumscribe ist None und trägt keinen Text);
        # seit 2026-10-16 wird der Rahmen _frame durch die "gruppierte Sub-Animation-Präsentation" der Play-Schicht ebenfalls
        # automatisch in die Szene gebracht, sodass das self.add hier zu einem idempotenten Fallback wird; clean_up_from_scene entfernt _frame am Ende weiterhin.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— Schritt 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # Parameter mobject ✓
            shape=Circle,                            # Parameter shape=Circle ✓ (Standard Rectangle)
            fade_in=True,                            # Parameter fade_in=True ✓ (Standard False: der Rahmen blendet ein)
            buff=0.18,                               # Parameter buff=0.18 ✓ (Standard SMALL_BUFF)
            color=TEAL,                              # Parameter color=TEAL ✓ (Standard PURE_YELLOW)
            stroke_width=6,                          # Parameter stroke_width=6 ✓
            run_time=2.5,                            # Parameter run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— Schritt 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # Parameter focus_point (übergibt man ein mobject → dessen Zentrum) ✓
                opacity=0.4,                           # Parameter opacity=0.4 ✓ (Standard 0.2)
                color=PURPLE,                          # Parameter color=PURPLE ✓ (Standard GREY)
                run_time=2.3,                          # Parameter run_time=1.4 ✓ (Standard 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— Schritt 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # Parameter mobject ✓
                scale_value=1.35,                      # Parameter scale_value=1.35 ✓ (Standard 1.1)
                rotation_angle=0.03 * TAU,             # Parameter rotation_angle=0.03*TAU ✓ (Standard 0.01*TAU)
                n_wiggles=4,                           # Parameter n_wiggles=4 ✓ (Standard 6)
                scale_about_point=None,                # Parameter scale_about_point=None ✓ (verwendet das Zentrum des Objekts)
                rotate_about_point=None,               # Parameter rotate_about_point=None ✓ (verwendet das Zentrum des Objekts)
                run_time=2.5,                          # Parameter run_time=1.6 ✓ (Standard 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Er schreibt den Titel, platziert einen grünen Text „Circumscribe“ und demonstriert dann vier Segmente.

- Segment 1: Ein gelber rechteckiger Rahmen wird gezeichnet und blendet anschließend aus (`fade_out=True`), wobei er den Text umkreist.
- Segment 2: Ein türkisfarbener kreisförmiger Rahmen blendet ein und wird danach wieder gelöscht (`fade_in=True` + `shape=Circle`).
- Segment 3: Ein großes violettes Leuchten zieht sich auf einen kleinen Punkt zusammen (`FocusOn`, `opacity=0.4`).
- Segment 4: Der Text „Wiggle“ wird als Ganzes um den Faktor 1,35 vergrößert und schwingt 4-mal, bevor er in den Normalzustand zurückkehrt.

`self.add(lbl, cs1._frame)` ist das, was das **Label** in die Szene bringt (das `.mobject` von `Circumscribe` ist `None` und trägt keinen Text), während der interne Rahmen automatisch von der Play-Schicht präsentiert wird (der Codekommentar erläutert, warum).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> Hinweis:
>
> - `shape` erwartet eine **Klasse** (`Rectangle` / `Circle`), keine Instanz; übergibt man **eine andere Klasse**, **wirft die CE-Version `ValueError`**, während **RTMs eigene Version nicht wirft** (alles, was nicht `Rectangle` ist, wird als `Circle` gezeichnet, siehe Parametertabelle).
> - Das `.mobject` von `Circumscribe` ist `None` und **enthält nicht den umkreisten Text**, daher fügt das Beispiel das Label von Hand mit `self.add(lbl, ...)` zur Szene hinzu; seit der „gruppierten Sub-Animation-Präsentation“ vom 2026-10-16 (bei der `_ensure_animated_present` eine Ebene der mobjects der `animations` durchläuft) wird auch der interne Rahmen `_frame` automatisch in die Szene gebracht, sodass `self.add(cs1._frame)` zu einem **idempotenten Fallback** geworden ist — es sieht gleich aus, ob man ihn hinzufügt oder nicht, und `clean_up_from_scene` räumt `_frame` am Ende auf.
> - `FocusOn` entfernt sich nach dem Ende selbst (`remover=True`), ein `FadeOut` ist daher nicht nötig.

Siehe auch: [Indicate and Flash](01-Indicate-und-Flash-Indicate-Flash-Blink.md), [Sweeps and Waves](01b-Durchläufe-und-Wellen-ShowPassingFlash-ApplyWave.md), [Die Grow-Familie](../Wachstum/01-Grow-Die-Grow-Familie-aus-einem-Punkt-Zentrum-Kante.md)
