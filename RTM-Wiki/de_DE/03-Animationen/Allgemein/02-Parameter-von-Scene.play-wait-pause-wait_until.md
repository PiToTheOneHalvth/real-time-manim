# Parameter von Scene.play / wait / pause / wait_until

Der Einstiegspunkt, der jede Animation antreibt. Die Szene von RTM verwendet nicht den Renderer von manim; die Wiedergabe wird einheitlich als `win.play(...)` geschrieben, und für das Warten ist die empfohlene Form `win.play(Wait(...))`.

## Parameter

### `Scene.play` (RTM-Form: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*anims` | `Animation` / `.animate`-Builder | — | kann **mehrere Animationsobjekte** enthalten (parallel abgespielt, Gesamtdauer = das größte `run_time`) oder einen `.animate`-Builder. **Akzeptiert nicht** eine nackte Methode (`win.play(sq.shift, RIGHT)` löst `TypeError` aus) und auch kein nacktes Mobject |
| `subcaption` | `str \| None` | `None` | Untertitel auf Play-Ebene: RTMs `win.play` sammelt Untertiteltexte im Speicher, gekoppelt mit `subcaption_duration`; wenn die Aufnahme endet, schreibt `export_srt()` automatisch eine `.srt` neben das mp4 (Demonstration in [Untertitel und Ton](../../01-Szenen-und-Kameras/Szenen/04-Sections-Untertitel-und-Ton.md)). Ein direkter Aufruf von `Scene.add_subcaption` schreibt in denselben Speicher und landet ebenfalls in der `.srt` (geprüft am 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | wie viele Sekunden jeder Untertitel stehen bleibt (verwendet mit `subcaption`; kein Video auf dieser Seite) |
| `subcaption_offset` | `float` | `0` | Untertitel-Offset in Sekunden relativ zum Animationsstart (wie oben) |
| `**kwargs` | `Any` | — | die Keywords, die wirksam werden: `run_time=` überschreibt die Dauer **jeder** Animation in diesem Play, `rate_func=` überschreibt die Ratenkurve (setattr auf jede Animationsinstanz), und `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (seit 2026-10-17; manims `apply_*` gibt den Bogenwinkel über `play(...)` weiter). Andere Keywords (z. B. `lag_ratio=` auf Play-Ebene) werden **nicht unterstützt**: Sie geben jetzt eine ausdrückliche Warnung aus (mit Auflistung des nicht erkannten Elements + „RTM does not support this parameter“), statt still verschluckt zu werden; die Staffelung schreibst du am Animationskonstruktor oder mit `AnimationGroup` |

> **Rückgabe**: keine. Kernpunkt: Die Gesamtdauer eines `play` = `max(anim.run_time)`; du kannst eine Liste/einen Generator auf einmal abspielen: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# RTMs Wait-Animation (importiert aus real_time_manim.vulkan_bind); dieselben Parameter wie manims Wait
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | Wartedauer in Sekunden. **Was übergeben werden kann**: jede positive Zahl; die empfohlene Form ist `win.play(Wait(1.2))`, und `Scene.wait(1.2)` ist äquivalent (intern wird ein `Wait` abgespielt) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | wird jeden Frame ausgewertet: einmal nach dem Zeichnen jedes Frames aufgerufen; wenn wahr, endet das Warten vorzeitig. Schließt sich gegenseitig mit `frozen_frame=True` aus; beide zusammen lösen `ValueError` aus. Siehe [Play und Wait (Szenen-Kapitel)](../../01-Szenen-und-Kameras/Szenen/03-Abspielen-und-Warten-die-Familie-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = Updater werden während des Wartens überhaupt nicht angetrieben und das Bild wird eingefroren; `False` = es wird wie üblich Frame für Frame fortgeschritten; `None` (Standard) entscheidet automatisch — friert ein, wenn es keine Updater gibt, andernfalls schreitet es fort |

> **Rückgabe**: keine.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: eine erzwungene Standbild-Pause, während der Updater nicht angetrieben werden und das Bild eingefroren ist |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | wird jeden Frame ausgewertet; wenn die Bedingung wahr ist, endet das Warten sofort (ohne `max_time` zu erreichen). Es wirkt nur während der Vorwärtswiedergabe; eine Frame-Extraktion mit wahlfreiem Zugriff rendert weiterhin die volle Dauer |
| `max_time` | `float` | `60` | die Obergrenze für das Warten; wenn `stop_condition` früh wahr wird, erreicht es diese Dauer nicht |

> **Rückgabe**: keine.

#### Beispiel: Parallele/überschreibende Parameter von win.play und Wait

Ein `play` spielt mehrere Animationen ab; die Play-Ebene `run_time=1.6` / `rate_func=linear` wird der Reihe nach per setattr auf jede Animation gesetzt; dann wird eine Liste mit `win.play(*[FadeIn(m) for m in dots])` entpackt. Schließlich hält `win.play(Wait(1.2))` 1,2 Sekunden still.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: ein Play mit mehreren Animationen + run_time / rate_func auf Play-Ebene ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        win.play(
            Create(sq),                          # Parameter *anims: Create
            FadeIn(ci, scale=0.5),               # Parameter *anims: FadeIn(scale)
            run_time=2.5,                        # Parameter **kwargs: run_time (beide Animationen auf 1,6 s gestreckt)
            rate_func=linear,                    # Parameter **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.9)

        # —— Schritt 2: Entpacken einer Liste: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # Parameter *anims (Liste/Generator entpackt)
        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.9)

        # —— Schritt 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(2.0))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.9)
        win.play(Wait(2.0))                                        # Parameter duration=1.2
        win.play(Wait(0.9))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: drei Schritte —

- ① ein `win.play` führt `Create(sq)` und `FadeIn(ci, scale=0.5)` gleichzeitig aus, und die Play-Ebene `run_time=1.6, rate_func=linear` streckt beide Animationen auf 1,6 Sekunden bei konstanter Geschwindigkeit (die Wirkung des setattr auf jede);
- ② ein Listen-Entpacken blendet sechs farbige Punkte auf einmal ein (`*anims` akzeptiert einen Generator/eine Liste);
- ③ ein Dreieck und eine Beschriftung „still for 1.2 seconds“ werden platziert, und `win.play(Wait(1.2))` wartet die vollen 1,2 Sekunden, ohne dass sich das Bild überhaupt bewegt.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> Hinweis: Unter den Keywords von `win.play(...)` werden `run_time` / `rate_func` wirksam, ebenso `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` (seit 2026-10-17; manims `apply_*` verwendet diese, um den Bogenwinkel weiterzugeben). Andere Keywords geben eine ausdrückliche Warnung „RTM does not support this parameter“ aus (nicht mehr still verschluckt) — wenn du die Warnung siehst, prüfe, ob du sie versehentlich auf Play-Ebene geschrieben hast.
>
> Verwende das `Wait` aus `real_time_manim.vulkan_bind`, nicht manims `Wait`.

> **Update vom 2026-10-16**:
>
> - die drei `subcaption`-Parameter auf Play-Ebene sind verdrahtet (Sammlung im Speicher + `export_srt()`, das bei Aufnahmeende eine `.srt` neben das mp4 schreibt; ein direkter Aufruf von `Scene.add_subcaption` schreibt in denselben Speicher, geprüft am 2026-10-19);
> - nicht erkannte Keywords auf Play-Ebene geben jetzt eine ausdrückliche Warnung aus, statt still ignoriert zu werden;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, ein echtes Standbild) und `Scene.wait_until` (die Bedingung wird jeden Frame ausgewertet und schneidet ab, wenn sie wahr ist) sind beide implementiert.

Nicht demonstriert:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — die drei Parameter auf Play-Ebene werden unterstützt (Sammlung im Speicher + `export_srt`, das bei Aufnahmeende eine `.srt` neben das mp4 schreibt), hier nicht demonstriert; siehe [Untertitel und Ton](../../01-Szenen-und-Kameras/Szenen/04-Sections-Untertitel-und-Ton.md); ein direkter Aufruf von `Scene.add_subcaption` schreibt in denselben Speicher (geprüft am 2026-10-19);
- `Scene.pause` / `Scene.wait_until` und `stop_condition` / `frozen_frame` von `Wait` — unterstützt, hier nicht demonstriert; siehe [Play und Wait (Szenen-Kapitel)](../../01-Szenen-und-Kameras/Szenen/03-Abspielen-und-Warten-die-Familie-play-wait.md);
- `lag_ratio` auf Play-Ebene — kein Video: RTMs `win.play` überschreibt die Keywords `run_time` / `rate_func` (und seit 2026-10-17 `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`); eine versehentliche Übergabe gibt die Warnung „RTM does not support this parameter“ aus (nicht mehr still), und die Staffelung muss am Animationskonstruktor oder mit `AnimationGroup` geschrieben werden.

---

Siehe auch: [Lebenszyklus und gemeinsame Parameter](01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md) · [.animate-Syntax](03-animate-Syntax-und-generate_target-MoveToTarget.md) · [Play und Wait (Szenen-Kapitel)](../../01-Szenen-und-Kameras/Szenen/03-Abspielen-und-Warten-die-Familie-play-wait.md)
