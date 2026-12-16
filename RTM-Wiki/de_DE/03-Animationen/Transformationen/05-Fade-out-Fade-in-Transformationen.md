# Fade-out- / Fade-in-Transformationen

Die „Dinge austauschen“-Transformation, bei der die Quelle ausblendet und das Ziel einblendet – gut geeignet, wenn sich die Formen stark unterscheiden und ein `Transform` zu einem unschönen Brei verschmieren würde. Diese Seite behandelt auch `TransformAnimations`, das **zwei Animationen selbst** ineinander interpoliert.

## Parameter

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**Die Quelle blendet aus, während das Ziel einblendet**, und das Ziel wird auf die Größe der Quelle gestreckt/skaliert und dann zurückversetzt; wenn es fertig ist, kehrt die Quelle zu ihrer ursprünglichen Form zurück und wird entfernt, und das Ziel tritt in die Szene ein.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | die Quelle (wird nach Abschluss wiederhergestellt und aus der Szene entfernt) |
| `target_mobject` | `Mobject` | — (erforderlich) | das Ziel (wird nach Abschluss zur Szene hinzugefügt) |
| `stretch` | `bool` | `True` | ob das Ziel auf die Größe der Quelle gestreckt werden soll |
| `dim_to_match` | `int` | `1` | wird bei `stretch=False` verwendet: `0/1/2` gleichen die Länge jeweils entlang x/y/z an |
| `**kwargs` | … | — | allgemeine `Transform`/`Animation`-Parameter |

> **Rückgabewert**: eine `FadeTransform`-Instanz (Unterklasse von `FadeTransform(Transform)`).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

Wie `FadeTransform`, aber es **überblendet Submobject für Submobject** (Submobjects auf beiden Seiten werden eins zu eins gepaart), anstatt das Ganze zu ersetzen – für Fälle, in denen „die Gesamtstruktur erhalten bleibt, nur jedes Stück ausgetauscht wird“. Beim Erstellen wird zuerst `align_submobjects` aufgerufen, um die Anzahlen auf beiden Seiten anzugleichen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | die Quelle (wird nach Abschluss wiederhergestellt und aus der Szene entfernt) |
| `target_mobject` | `Mobject` | — (erforderlich) | das Ziel (wird nach Abschluss zur Szene hinzugefügt) |
| `stretch` | `bool` | `True` | ob das Ziel auf die Größe der Quelle gestreckt werden soll |
| `dim_to_match` | `int` | `1` | wird bei `stretch=False` verwendet: `0/1/2` gleichen die Länge jeweils entlang x/y/z an |
| `**kwargs` | … | — | allgemeine `Transform`/`Animation`-Parameter |

> **Rückgabewert**: eine `FadeTransformPieces`-Instanz. **Seit dem 2026-10-16 unterstützt der Konstruktor `run_time=`** (`AnimationGroup` hat Parameter `run_time=` / `group=` erhalten), sodass `run_time` / `rate_func` im **Konstruktor** oder auf **play-Ebene** angegeben werden können. Das Beispiel dieser Seite behält die play-Ebene-Form bei (die gerenderten Clips entsprechen dieser Version), und die Kommentare im Code dokumentieren diese Historie.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

Interpoliert **zwei Animationen selbst** ineinander (es führt `start_anim` und `end_anim` gleichzeitig aus und transformiert die Punktmengen ihrer beiden mobjects ineinander). Die Quelle ist mit `TODO, this may be deprecated` markiert; wenn Sie einen „Übergang zwischen Animationen“ benötigen, wechseln Sie normalerweise zu `AnimationGroup` + `lag_ratio` oder `Succession`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (erforderlich) | die Startanimation |
| `end_anim` | `Animation` | — (erforderlich) | die Endanimation |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | eine Geschwindigkeitskurve, die den Fortschritt in die Mitte drückt |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | wird es weggelassen, wird die größere der beiden Animationsdauern verwendet |
| `**kwargs` | … | — | allgemeine `Transform`/`Animation`-Parameter |

> **Rückgabewert**: eine `TransformAnimations`-Instanz (Unterklasse von `TransformAnimations(Transform)`).

## Beispiele

#### Beispiel: FadeTransform / FadeTransformPieces / TransformAnimations

Seitenspezifisches Beispiel (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- zwei `FadeTransform`-Kombinationen: der Standard `stretch=True`; und `stretch=False + dim_to_match=0`, um die Länge nur entlang x abzugleichen.
- `FadeTransformPieces` paart Submobjects Stück für Stück (das Beispiel übergibt `run_time` / `rate_func` auf play-Ebene – nach dem 2026-10-16 wird auch der Konstruktor-Parameter `run_time=` unterstützt, sodass die beiden Formen äquivalent sind).
- `TransformAnimations` interpoliert die beiden nativen Subanimationen `MCreate` / `MFadeOut` ineinander (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
    Create as MCreate, FadeOut as MFadeOut, TransformAnimations,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations ist eine native ManimCE-Animation (RTM hat sie nicht neu geschrieben; sie wird zusammen mit RTM exportiert);
# und sie benötigt native Subanimationen (sie ruft set_run_time / starting_mobject auf), daher werden die Subanimationen ebenfalls unter nativen Aliasen importiert
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. FadeTransform: Die Quelle blendet aus, während das Ziel einblendet (und auf die Größe der Quelle gestreckt wird) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # das Quellobjekt zuerst in die Szene einfügen
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # Parameter stretch / dim_to_match ✓
                          run_time=2.0),                               # Parameter run_time ✓
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=1.0)

        # --- 2. FadeTransform: dim_to_match wirkt nur bei stretch=False (0 = entlang x angleichen) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # Parameter stretch=False / dim_to_match=0 ✓
                          run_time=2.0),
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=1.0)

        # --- 3. FadeTransformPieces: Submobjects werden einzeln gepaart und überblendet ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        # Hinweis: Das Beispiel behält die ältere Form bei – RTMs FadeTransformPieces ist eine AnimationGroup,
        #     daher gehen run_time / rate_func auf play-Ebene (seit dem 2026-10-16 nimmt der Konstruktor auch run_time; beide funktionieren).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # Parameter stretch / dim_to_match ✓
                 run_time=2.4,                                                    # Parameter run_time ✓ (play-Ebene)
                 rate_func=smooth)                                               # Parameter rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=1.0)

        # --- 4. TransformAnimations: die beiden Animationen selbst interpolieren ineinander ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=2.4,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.2)
        win.play(                                   # die beiden Animationen selbst interpolieren ineinander
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # Parameter start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # Parameter rate_func ✓ (nicht Standard)
                                run_time=2.4),                      # Parameter run_time ✓ (nicht Standard)
            run_time=2.4,
        )

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab4)), run_time=1.2)
        win.close()                                 # Parameter win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_05_Fade_Through_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "05-Fade-Through-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Was dieser Code tut: vier Abschnitte.

- (1) Ein blaues Rechteck blendet zu einem grünen Kreis über – Ausblenden der Quelle und Einblenden des Ziels erfolgen gleichzeitig, und das Ziel wird zuerst auf die Größe der Quelle gestreckt und dann zurückversetzt (`stretch=True`).
- (2) Mit `stretch=False + dim_to_match=0` gleicht das Ziel-Dreieck die Länge nur entlang x an und behält seine eigenen Höhenproportionen bei.
- (3) `FadeTransformPieces` tauscht „Quadrat + Kreis“ Stück für Stück gegen „Kreis + Dreieck“ aus – jedes Submobject wird einzeln gepaart und überblendet, anstatt die gesamte Gruppe zu ersetzen (`run_time` / `rate_func` gehen auf `play`-Ebene, siehe die Kommentare im Beispiel).
- (4) `TransformAnimations` interpoliert die `Create`- und `FadeOut`-Animationen selbst ineinander: Das Quadrat wird gezeichnet, während es ausblendet, wobei der Fortschritt durch `squish_rate_func` in die Mitte gedrückt wird.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> Hinweis: `FadeTransform` / `FadeTransformPieces` werden aus `real_time_manim.vulkan_bind` importiert (RTMs eigene Implementierung; das Überblenden funktioniert im Test einwandfrei).
>
> `TransformAnimations` ist eine native ManimCE-Animation (RTM hat sie nicht neu geschrieben; sie wird zusammen mit `real_time_manim` exportiert), und ihre Subanimationen müssen die native Version verwenden (sie benötigen `set_run_time` / `starting_mobject`), daher importiert das Beispiel `MCreate` / `MFadeOut` unter Aliasen.

Siehe auch: [Kern-Transformation](01-Transform-Kern-A-in-B-umwandeln.md) · [Austausch- / Kopier-Transformationen](04-Tauschen-Kopieren-von-Transformationen.md) · [In-Place-Stil: ShrinkToCenter / FadeToColor](03b-In-Place-Stil-ShrinkToCenter-FadeToColor.md)
