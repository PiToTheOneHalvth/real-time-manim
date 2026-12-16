# .animate-Syntax und generate_target() / MoveToTarget

`Mobject.animate` ist der syntaktische Zucker für „eine Eigenschaft ändern, und sie wird animiert“; `win.play` / `AnimationGroup` / `Succession` von RTM erkennen einen `.animate`-Builder jeweils explizit und wandeln ihn automatisch um, und `MoveToTarget` wird ebenfalls unterstützt.

## Parameter

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # shift
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # chaining: several methods make one animation
win.play(sq.animate(run_time=2).rotate(PI / 2))      # animation parameters go right after .animate(...), passed only once
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` ist eine Property, die `_AnimationBuilder` zurückgibt: Intern ruft sie zuerst `generate_target()` auf, zeichnet jede Methode der Kette in einer Liste auf, und `win.play` setzt sie zu **einer** Animation zusammen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` (direkt nach `.animate(...)`) | `Any` | — | **Was übergeben werden kann**: Attribute, die per `setattr` auf das Animationsobjekt gesetzt werden können: `run_time`, `rate_func`, `reverse_rate_function`, … **Können nur einmal übergeben werden, bevor eine Methode aufgerufen wird**; werden sie nach einer verketteten Methode geschrieben oder zweimal übergeben, wird `ValueError` ausgelöst. `lag_ratio=...` wird nicht verworfen: Es wird beim Erstellen per `setattr` auf das Animationsobjekt gesetzt — bei Submobjects staffelt es nach Familie, und RTM rendert normal; bei einer einzelnen Animation ohne Kinder hat der Parameter keine Wirkung, aber er löst nun explizit eine `UserWarning` aus, statt still zu bleiben |
| verkettete Methodenaufrufe | — | — | z. B. `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: selbst keine Parameter; alle werden in der Liste aufgezeichnet und von `win.play` zu einer Animation zusammengesetzt |

> **Rückgabe**: `_AnimationBuilder`; `win.play(...)` wandelt ihn automatisch in eine Animation um.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` ist syntaktischer Zucker für `generate_target()` + `MoveToTarget`; wenn der **Zielzustand eine komplexe Berechnung erfordert** (`target` zuerst anordnen und ausrichten, dann abspielen), verwenden Sie die explizite Form: `c.generate_target()` kopiert das Objekt nach `c.target`, ändern Sie `c.target` frei, und rufen Sie schließlich `win.play(MoveToTarget(c))` auf.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (erforderlich) | das Objekt, das sich auf sein eigenes `target` zubewegt; Sie müssen zuerst `generate_target()` aufrufen, damit es ein `target` hat. Erfolgt das Abspielen ohne diesen Aufruf: Die ManimCE-Version löst beim Erstellen `ValueError` aus, und die eigene RTM-Version löst in `begin()` `AttributeError: 'NoneType' object has no attribute 'copy'` aus (das eingebaute `.target` von `Mobject` ist `None`) |
| `**kwargs` | `Any` | — | übliche `Animation`-Parameter (`run_time`, `rate_func`, `lag_ratio`, …), keine zusätzlichen Parameter |

> **Rückgabe**: `generate_target()` gibt nichts zurück (es hängt die Kopie an `mobject.target` an); `MoveToTarget(...)` gibt eine Animationsinstanz zurück, die an `win.play(...)` übergeben wird.

#### Beispiel: drei .animate-Formen + generate_target / MoveToTarget

Das Beispiel demonstriert drei `.animate`-Formen sowie die explizite Form `generate_target()` + `MoveToTarget`:

- die verkettete Form `.animate.shift(...)`;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (kwargs direkt nach `.animate(...)`, mehrere Methoden zu einer Animation zusammengesetzt);
- die Form `.animate(rate_func=there_and_back).scale(0.55)`;
- die explizite Form `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Schritt 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.9)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # Parameter .animate + verkettete Methode shift
        win.play(Wait(0.7))

        # —— Schritt 2: kwargs direkt nach .animate(...), mehrere verkettete Methoden ——
        win.play(FadeOut(l1), run_time=0.8)
        l2 = Text("win.play(sq.animate(run_time=2.1)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        win.play(sq.animate(run_time=2.1)                         # Parameter .animate(run_time=…) (kann nur einmal übergeben werden)
                 .set_color(RED)                                  # verkettete Methode 1
                 .rotate(PI / 5))                                 # verkettete Methode 2 (zu einer Animation zusammengesetzt)
        win.play(Wait(0.7))

        # —— Schritt 3: rate_func in .animate(...) geschrieben ——
        win.play(FadeOut(sig2), run_time=0.8)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # Parameter rate_func (geht hinaus und kommt zurück)
        win.play(Wait(0.7))

        # —— Schritt 4: explizites generate_target() + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.8)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=2.0))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        ci.generate_target()                                      # Parameter generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=2.0))                  # Parameter MoveToTarget(mobject, run_time)
        win.play(Wait(0.8))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: vier Schritte —

- ① `sq.animate.shift(RIGHT * 1.6)`, die schlichteste Form von „eine Eigenschaft ändern, und sie wird animiert“;
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, mit den Animationsparametern direkt nach `.animate(...)` und zwei weiteren verketteten Methoden, zu einer 1,3-sekündigen Umfärbungs- und Rotationsanimation zusammengesetzt;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, wobei die rate function in `.animate(...)` geschrieben wird, sodass die Skalierung „hinaus- und zurückgeht“;
- ④ `ci.generate_target()` erzeugt eine Zielkopie für den Kreis; nach Änderung von Farbe/Position/Größe von `ci.target` bewegt `MoveToTarget(ci, run_time=1.2)` ihn in einem Durchgang dorthin.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> Hinweis: dasselbe mobject kann in einem einzelnen `play` nur ein `.animate` haben; für mehrere Schritte verketten Sie diese. `.animate` interpoliert zwischen „der Punktmenge vor der Änderung ↔ der Punktmenge nach der Änderung“, daher verläuft eine Rotation entlang eines komplexen Pfads oder auf dem langen Weg in einer geraden Linie statt in einem Bogen — für solche Anforderungen verwenden Sie `Rotate`, `MoveAlongPath` oder `ValueTracker + updater`. Wenn der Zielzustand vor dem Abspielen berechnet werden muss, ist `generate_target()` + `MoveToTarget` intuitiver.

Nicht demonstriert: .animate(lag_ratio=...) — kein Video: das Ergebnis der Untersuchung — der Parameter wird nicht verworfen (er wird beim Erstellen per `setattr` auf das Animationsobjekt gesetzt), bei Submobjects staffelt er nach Familie und RTM rendert normal; bei einer einzelnen Animation ohne Kinder hat er keine Wirkung, aber er löst nun explizit eine `UserWarning` aus, statt still zu bleiben; `@override_animate` / `@override_animation` — angebunden (`Animation.__new__` konsultiert die Override-Registry + `animation_override_for`-Fallback gleichen Namens über Namespaces hinweg, `use_override=False` behält die ursprüngliche Klasse bei, `.animate` durchläuft die `@override_animate`-Regressionssperre), weiterhin nicht demonstriert: Es benötigt eine benutzerdefinierte Mobject-Unterklasse.

---

Siehe auch: [Lebenszyklus und gemeinsame Parameter](01-Animationslebenszyklus-und-gemeinsame-Konstruktorparameter.md) · [Parameter für play und wait](02-Parameter-von-Scene.play-wait-pause-wait_until.md) · [Create und die Zeichenfamilie](../Erzeugung-und-Entfernung/01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md)
