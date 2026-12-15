# Indicate und Flash (Indicate, Flash, Blink)

Drei Animationen, die die Aufmerksamkeit kurz auf ein Objekt lenken: Hervorhebung durch Skalieren und Einfärben (`Indicate`), ein strahlender Funke (`Flash`) und Ein-/Aus-Blinken (`Blink`).

## Parameter

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

Kurzzeitig **skaliert die Animation das Objekt nach oben, färbt es in einer Hervorhebungsfarbe ein und stellt es anschließend wieder auf den Normalzustand zurück** (`rate_func=there_and_back` garantiert die „Hin-und-zurück“-Bewegung); sie ist die am häufigsten verwendete Animation, um „die Aufmerksamkeit hierher zu lenken“. **Erbt von** `Indicate(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das hervorgehobene Objekt |
| `scale_factor` | `float` | `1.2` | der Skalierungsfaktor während der Hervorhebung |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | die Farbe während der Hervorhebung (nach Abschluss wird die ursprüngliche Farbe wiederhergestellt). Die RTM-eigene Version verwendet standardmäßig manims **`YELLOW`** (`#F7D96F`, cremig statt reinem Gelb) – die beiden Versionen haben unterschiedliche Standardfarben; übergeben Sie einen Wert explizit, damit sie übereinstimmen |
| `rate_func` | `RateFunction` | `there_and_back` | die Hin-und-zurück-Fortschrittskurve |
| `run_time` | `float` | `1.0` (fix) | das `kwargs.pop('run_time')` des Konstruktors **wird vollständig verworfen**: `Indicate(sq, run_time=3)` hat keine Wirkung und ist immer `1.0`; um die Dauer zu ändern, können Sie sie nur **auf Play-Ebene** übergeben (`win.play(Indicate(...), run_time=1.4)` überschreibt sie per setattr) |
| `**kwargs` | … | — | gemeinsame Parameter von `Animation` (`reverse_rate_function`, `name`, …). RTMs eigenes `Indicate` **ist keine `Transform`-Unterklasse**, daher hat die Übergabe von beispielsweise `path_arc` keine Wirkung (es wird von `**kwargs` verschluckt) |

> **Rückgabe**: eine `Indicate`-Instanz.

Einzeiler:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**Lässt einen Ring kurzer aufblitzender Linien** von einem Punkt nach außen strahlen (jede Linie ist ein `ShowPassingFlash`, kombiniert durch eine `AnimationGroup`); `point` kann ein Koordinatenpunkt oder ein Mobject sein (sein Mittelpunkt wird automatisch verwendet). **Erbt von** `Flash(AnimationGroup)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (erforderlich) | das Zentrum des Blitzes |
| `line_length` | `float` | `0.2` | die Länge jeder Linie |
| `num_lines` | `int` | `12` | die Anzahl der Linien |
| `flash_radius` | `float` | `0.1` | der Abstand vom Zentrum bis zum Beginn der Linien |
| `line_stroke_width` | `int` | `3` | die Linienbreite |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | die Linienfarbe |
| `time_width` | `float` | `1` | die an `ShowPassingFlash` übergebene Strahlbreite |
| `run_time` | `float` | `1.0` | die Dauer |
| `**kwargs` | … | — | als `animation_config` gespeichert und an das `ShowPassingFlash` jeder Linie weitergegeben (z. B. `rate_func=rush_from`) |

> **Rückgabe**: eine `Flash`-Instanz.

Einzeiler:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

Lässt das Objekt **blinken**: wiederholt für `time_on` Sekunden sichtbar / für `time_off` Sekunden ausgeblendet, insgesamt `blinks` Mal; häufig mit `TypeWithCursor` für einen blinkenden Cursor kombiniert (siehe [01b-Tippen-mit-einem-Cursor-TypeWithCursor-UntypeWithCursor](../Text-und-Zahlen/01b-Tippen-mit-einem-Cursor-TypeWithCursor-UntypeWithCursor.md)). **Erbt von** `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das blinkende Objekt |
| `time_on` | `float` | `0.5` | die sichtbare Dauer pro Durchlauf |
| `time_off` | `float` | `0.5` | die ausgeblendete Dauer pro Durchlauf |
| `blinks` | `int` | `1` | die Anzahl der Blinkvorgänge |
| `hide_at_end` | `bool` | `False` | wenn `True`, bleibt es am Ende ausgeblendet |
| `run_time` | `float` | berechnet aus `time_on`/`time_off`/`blinks` | `kwargs.pop('run_time')` **wird vollständig verworfen**: die tatsächliche Dauer ist immer `blinks × (time_on + time_off)` (`hide_at_end=False` fügt ein weiteres `time_on` hinzu); die Übergabe von `run_time=` im Konstruktor hat keine Wirkung |
| `**kwargs` | … | — | an die interne `Succession` weitergegeben (außer `run_time`, siehe Zeile oben) |

> **Rückgabe**: eine `Blink`-Instanz.

Einzeiler:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### Beispiel: Indicate / Flash / Blink einzeln demonstriert

Der Clip dieser Seite demonstriert Indicate → Flash → Blink in dieser Reihenfolge, jeweils ein Abschnitt, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird von __main__ am Ende der Datei verwendet


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   # Titel verwendet nur ASCII: Font-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # Parameter mobject ✓
                scale_factor=1.6,                        # Parameter scale_factor=1.6 ✓ (Standard 1.2)
                color=RED,                               # Parameter color=RED ✓ (Standard PURE_YELLOW)
                rate_func=there_and_back,                # Parameter rate_func ✓ (explizit: geht hin und kommt zurück)
            ),
            run_time=2.3,                                # Parameter **kwargs(run_time): auf Play-Ebene überschrieben ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— Schritt 2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # Parameter point (Übergabe eines Mobjects → sein Mittelpunkt) ✓
                line_length=0.3,                         # Parameter line_length=0.3 ✓ (Standard 0.2)
                num_lines=30,                            # Parameter num_lines=30 ✓ (Standard 12)
                flash_radius=0.18,                       # Parameter flash_radius=0.18 ✓ (Standard 0.1)
                line_stroke_width=5,                     # Parameter line_stroke_width=5 ✓ (Standard 3)
                color=RED,                               # Parameter color=RED ✓ (Standard PURE_YELLOW)
                time_width=1.5,                          # Parameter time_width=1.5 ✓ (Standard 1)
                run_time=2.0,                            # Parameter run_time=1.2 ✓ (Standard 1.0)
                rate_func=rush_from,                     # Parameter **kwargs → an das ShowPassingFlash jeder Linie weitergegeben ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— Schritt 3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  #Blink führt das Objekt nicht ein: zuerst zur Szene hinzufügen, sonst kann es nicht blinken
        win.play(
            Blink(
                txt,                                     # Parameter mobject ✓
                time_on=0.35,                            # Parameter time_on=0.35 ✓ (Standard 0.5)
                time_off=0.25,                           # Parameter time_off=0.25 ✓ (Standard 0.5)
                blinks=3,                                # Parameter blinks=3 ✓ (Standard 1)
                hide_at_end=True,                        # Parameter hide_at_end=True ✓ (Standard False: bleibt am Ende ausgeblendet)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Er öffnet ein RTM-Fenster, bindet die Szene daran, schreibt zuerst den Titel und demonstriert dann drei Abschnitte.

- Abschnitt 1: Eine Parameterbeschriftung und ein blaues Quadrat werden eingeblendet, dann skaliert `Indicate` das Quadrat auf das 1,6-Fache, färbt es rot ein und stellt es wieder auf den Normalzustand zurück.
- Abschnitt 2: Ein dunkelgrauer Punkt, von dessen Zentrum aus `Flash` 30 kurze Linien abstrahlt (`rate_func=rush_from` lässt die Strahlen nach außen schießen).
- Abschnitt 3: Der grüne Text „Blinking“ wird zuerst per `self.add` zur Szene hinzugefügt und blinkt dann 3-mal mit `time_on=0.35` / `time_off=0.25`; `hide_at_end=True` lässt ihn danach ausgeblendet.

Jeder Abschnitt blendet seine Beschriftung und sein Objekt am Ende aus; zum Schluss wird der Titel entfernt und das Fenster geschlossen.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> Hinweis:
>
> - `Blink` **bringt das Objekt nicht in die Szene** – vergessen Sie zuerst das `self.add(txt)`, erhalten Sie einen schwarzen Bildschirm, auf dem nichts blinkt (das Beispiel wird genau durch diese Zeile gerettet).
> - Denken Sie daran, die `rate_func` von `Indicate` auf einer **Hin-und-zurück**-Kurve wie `there_and_back` zu belassen: Der „Rückkehr“-Teil gehört dazu; bei einer Einwegkurve bleibt das Objekt im skalierten, eingefärbten Zustand stehen.
> - `Flash`s `**kwargs` werden direkt an das `ShowPassingFlash` jeder Linie weitergegeben; um den Rhythmus der Strahlen zu ändern, legen Sie `rate_func` in `Flash(...)`.
> - `Blink` verwendet standardmäßig `hide_at_end=False`, daher ist das Objekt nach dem Blinken noch vorhanden; übergeben Sie `True`, um es „nach Abschluss verschwinden“ zu lassen.

Siehe auch: [Umranden und Fokussieren](02-Circumscribe-und-Focus-Circumscribe-FocusOn-Wiggle.md), [Schwünge und Wellen](01b-Durchläufe-und-Wellen-ShowPassingFlash-ApplyWave.md), [Die Grow-Familie](../Wachstum/01-Grow-Die-Grow-Familie-aus-einem-Punkt-Zentrum-Kante.md)
