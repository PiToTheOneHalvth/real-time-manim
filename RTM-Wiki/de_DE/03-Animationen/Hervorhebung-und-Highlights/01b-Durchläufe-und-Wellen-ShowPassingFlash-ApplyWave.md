# Durchläufe und Wellen (ShowPassingFlash, ApplyWave)

Drei Animationen im Stil von „Lauflicht / Störung“: ein Strahl, der entlang einer Kontur fegt, und eine Welle, die über ein Objekt läuft.

## Parameter

### `ShowPassingFlash` 

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

In jedem Frame wird nur ein kleiner „wandernder Strahl“ gezeigt, der entlang der Kontur fegt (statt sie schrittweise zu zeichnen); nach dem Ende wird das Objekt gemäß `remover` behandelt. Gut geeignet, um einer Umrisslinie oder Kurve einen „Energie fließt hindurch“-Effekt zu geben. **Erbt von** `ShowPassingFlash(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (erforderlich) | das Vektorobjekt, das überstrichen wird |
| `time_width` | `float` | `0.1` | die Strahllänge als Anteil der gesamten Kontur (`1` = eine ganze Kontur, `2` = doppelt so lang) |
| `run_time` | `float` | `1.0` | die Dauer |
| `remover` | `bool` | `True` | ob das Objekt nach dem Ende aus der Szene entfernt wird. Seit 2026-10-16 **kann `False` explizit übergeben werden** (zuvor immer `True`): mit `False` bleibt das Objekt in der Szene und seine vollständige Kontur wird wiederhergestellt |
| `**kwargs` | … | — | gemeinsame Parameter von `Animation` (`rate_func`, `lag_ratio`, …) |

> **Rückgabe**: eine `ShowPassingFlash`-Instanz.

Einzeiler:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth` 

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

Spielt `n_segments` `ShowPassingFlash`-Animationen mit abnehmender Konturbreite und abnehmender Strahlbreite übereinander gestapelt ab, was einen Durchlauf ergibt, dessen „Kometenschweif allmählich dünner wird“ (diese Klasse hat **keinen Docstring**; dies ist aus dem Quellcode zusammengesetzt). **Erbt von** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (erforderlich) | das Vektorobjekt, das überstrichen wird |
| `n_segments` | `int` | `10` | die Anzahl der Segmente |
| `time_width` | `float` | `0.1` | die anfängliche Strahlbreite |
| `remover` | `bool` | `True` | ob es nach dem Ende entfernt wird |
| `**kwargs` | … | — | wird an das `ShowPassingFlash` jedes Segments weitergegeben (dessen `time_width` wird vorher entfernt) |

> **Rückgabe**: eine `ShowPassingFlashWithThinningStrokeWidth`-Instanz.

Einzeiler:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave` 

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

Schickt eine **Welle über das Objekt**, die dessen Punktmenge periodisch entlang einer Richtung verschiebt und anschließend wieder zurücksetzt (am Ende ist die Form vollständig wiederhergestellt); `ripples` steuert die Anzahl der Wellenberge und `time_width` die Länge der Welle relativ zur Breite des Objekts. **Erbt von** `ApplyWave(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das gestört wird |
| `direction` | `Vector3DLike` | `UP` | die Richtung, in die die Welle die Punkte drückt (sie wird normalisiert) |
| `amplitude` | `float` | `0.2` | die maximale Auslenkung |
| `wave_func` | `RateFunction` | `smooth` | die Formfunktion eines einzelnen Wellenbergs |
| `time_width` | `float` | `1` | die Wellenlänge als Anteil der Breite des Objekts |
| `ripples` | `int` | `1` | die Anzahl der Wellen |
| `run_time` | `float` | `2` | die Dauer |
| `**kwargs` | … | — | gemeinsame Parameter von `Animation`. RTMs eigenes `ApplyWave` **hat kein `apply_function_kwargs`** (es ist keine `Homotopy`-Unterklasse, daher wird dieses kwarg von `**kwargs` verschluckt und hat keine Wirkung) |

> **Rückgabe**: eine `ApplyWave`-Instanz.

Einzeiler:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### Beispiel: ShowPassingFlash / dünner werdender Kometenschweif / ApplyWave Punkt für Punkt demonstriert

Der Seitenclip demonstriert ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave in dieser Reihenfolge, jeweils ein Segment, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird von __main__ am Ende der Datei verwendet


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #der Titel verwendet nur ASCII: der Font-Fallback bleibt in beiden Engines zuverlässig
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # Parameter mobject ✓
                time_width=0.5,                          # Parameter time_width=0.5 ✓ (Standardwert 0.1: der Strahl bedeckt 50 % der gesamten Kontur)
                run_time=2.5,                            # Parameter **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # RTMs Version hat remover standardmäßig auf True, wodurch das mobject am Ende aus der Szene entfernt wird, daher wird das Fünfeck nicht erneut FadeOut-ed
        #(seit 2026-10-16 kann remover explizit auf False gesetzt werden, wodurch das Objekt in der Szene bleibt).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— Schritt 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # Parameter vmobject ✓
                n_segments=12,                           # Parameter n_segments=12 ✓ (Standardwert 10)
                time_width=0.15,                         # Parameter time_width=0.15 ✓ (Standardwert 0.1)
                remover=True,                            # Parameter remover=True ✓ (der Standardwert, explizit übergeben)
                run_time=2.9,                            # Parameter **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— Schritt 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # Parameter mobject ✓
                direction=UP,                            # Parameter direction=UP ✓ (explizit: die Richtung, in die die Welle drückt)
                amplitude=0.35,                          # Parameter amplitude=0.35 ✓ (Standardwert 0.2)
                wave_func=smooth,                        # Parameter wave_func=smooth ✓ (die Form eines einzelnen Wellenbergs)
                time_width=1,                            # Parameter time_width=1 ✓ (der Anteil der Wellenlänge)
                ripples=3,                               # Parameter ripples=3 ✓ (Standardwert 1)
                run_time=3.2,                              # Parameter run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Zuerst wird der Titel geschrieben, dann werden drei Segmente demonstriert.

- Segment 1: ein dunkelgraues Fünfeck; `ShowPassingFlash` lässt einen Strahl, der 50 % der gesamten Kontur bedeckt, einmal um dessen Kanten laufen (1,6 s).
- Segment 2: ein blauer Ring; `ShowPassingFlashWithThinningStrokeWidth` stapelt 12 Durchläufe mit abnehmender Konturbreite zu einem „dünner werdenden Kometenschweif“.
- Segment 3: der gelbe Text „WaveWaveWave“; `ApplyWave` schickt 3 Wellenberge von unten nach oben darüber, und die Form ist nach dem Ende vollständig wiederhergestellt.

Jedes Segment räumt die Bühne nach seinem Ende; am Schluss wird das Fenster geschlossen.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> Hinweis:
>
> - `ShowPassingFlash`s `remover` ist standardmäßig `True` (aus Gründen der Abwärtskompatibilität): nach dem Ende **wird das Objekt aus der Szene entfernt** (das Beispiel verwendet den Standardwert, daher wird das Fünfeck nicht erneut `FadeOut`-ed); mit explizitem `remover=False` bleibt das Objekt in der Szene und seine vollständige Kontur wird wiederhergestellt (`_restore_full_stroke`).
> - `ApplyWave`s `time_width`/`ripples` beziehen sich beide auf die **Breite** des Objekts; verwendet man dieselben Parameter auf einem breiteren Objekt, ist die Welle flacher.

Nicht demonstriert: das Verhalten von `ShowPassingFlash` „vollständige Kontur wiederherstellen“ (`remover=False`) nach dem Ende — es ist verdrahtet (der Parameter `remover` wurde am 2026-10-16 vervollständigt, Test `tests/test_gap_indication_fade.py`): mit `remover=True` (dem Standardwert) entfernt `clean_up_from_scene` das Fünfeck aus der Szene; das Beispiel demonstriert nur den Durchlauf selbst, daher hat diese Seite noch kein Video zu `remover=False`.
Siehe auch: [Indicate und Flash](01-Indicate-und-Flash-Indicate-Flash-Blink.md), [Circumscribe und Focus](02-Circumscribe-und-Focus-Circumscribe-FocusOn-Wiggle.md), [Transform-Kern](../Transformationen/01-Transform-Kern-A-in-B-umwandeln.md)
