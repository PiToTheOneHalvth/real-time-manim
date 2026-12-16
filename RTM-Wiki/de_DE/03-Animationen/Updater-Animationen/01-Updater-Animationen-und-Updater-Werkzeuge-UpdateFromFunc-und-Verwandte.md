# Updater-Animationen und Updater-Werkzeuge: UpdateFromFunc und Verwandte

Alle drei Animationsklassen steuern den Objektzustand während der Wiedergabe mit einem Callback pro Frame.

Sie stammen aus manims eigenem `animation/updaters/update.py` — sie stehen nicht in der Exportliste von RTMs `vulkan_bind`, aber RTMs Render-Hooks übernehmen wie gewohnt. Gerendert und verifiziert; die beiden Engines stimmen Frame für Frame überein.

Zu den 12.1 Updater-Hilfsfunktionen und den Objekten, die sich automatisch ändern, siehe [01b-Updater-Hilfsfunktionen-und-sich-automatisch-ändernde-Objekte-12.1-changing.py](01b-Updater-Hilfsfunktionen-und-sich-automatisch-ändernde-Objekte-12.1-changing.py.md).

## Parameter

### `UpdateFromFunc` 

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Während der Wiedergabe **ruft es in jedem Frame `update_function(mobject)` auf**, um den Zustand des Objekts zu steuern; geeignet für „der Zustand eines Objekts hängt von einem anderen Objekt ab, das sich bewegt“ (zum Beispiel eine Linie, die stets zwei sich bewegende Punkte verbindet).

Die `rate_func` wird nicht an die Funktion übergeben; was sie bewirkt, hängt von der Funktion selbst ab. **Erbt** `UpdateFromFunc(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Objekt, das gesteuert wird |
| `update_function` | `Callable[[Mobject], Any]` | — | wird in jedem Frame aufgerufen; das Argument ist dieses mobject |
| `suspend_mobject_updating` | `bool` | `False` | ob der eigene Updater ausgesetzt werden soll (**`False` beibehalten**, damit er mit dieser Animation koexistieren kann) |
| `**kwargs` | … | — | allgemeine `Animation`-Parameter (`run_time` muss explizit angegeben werden, andernfalls werden die Aufrufe nach 1 Sekunde eingestellt) |

> **Gibt zurück**: eine `UpdateFromFunc`-Instanz.

Schnellstart:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc` 

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Wie oben, aber der Callback erhält ein zusätzliches **Fortschrittsargument**: `update_function(mobject, rate_func(alpha))`. `alpha` läuft monoton von 0 bis 1, geeignet für „nach Fortschritt zu einem Zustand zu interpolieren“. **Erbt** `UpdateFromAlphaFunc(UpdateFromFunc)` — **es hat kein eigenes `__init__`**; es überschreibt nur, wie die Interpolation erfolgt.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Objekt, das gesteuert wird |
| `update_function` | `Callable[[Mobject, float], Any]` | — | das zweite Argument ist der Fortschritt nach `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | ob der eingebaute Updater ausgesetzt werden soll |
| `**kwargs` | … | — | allgemeine `Animation`-Parameter |

> **Gibt zurück**: eine `UpdateFromAlphaFunc`-Instanz.

Schnellstart:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo` 

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

Während der Wiedergabe hält es die **relative Verschiebung zu Beginn** zwischen `mobject` und `tracked_mobject` unverändert: Wenn sich Letzteres bewegt, folgt Ersteres. Kein Docstring; aus dem Quelltext abgeleitet. **Erbt** `MaintainPositionRelativeTo(Animation)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | der Verfolger |
| `tracked_mobject` | `Mobject` | — | das verfolgte Objekt |
| `**kwargs` | … | — | allgemeine `Animation`-Parameter |

> **Gibt zurück**: eine `MaintainPositionRelativeTo`-Instanz.

Schnellstart:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### Beispiel: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo Punkt für Punkt

Der fertige Clip für diese Seite zeigt je ein Segment in der Reihenfolge UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo, wobei jeder Parameter auf dem Bildschirm beschriftet ist.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  wird von __main__ am Ende der Datei verwendet


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w=1280 / h=720 / hidden=True
        win.scene = self                          # Parameter win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # title verwendet nur ASCII: Der Font-Fallback der beiden Engines ist stabiler
        win.play(Write(title), run_time=1.5)

        # —— Schritt 1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # Parameter mobject=dot + treibt label in jedem Frame an
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # Parameter mobject ✓
                lambda l: l.next_to(dot, UP),        # Parameter update_function ✓ (wird in jedem Frame aufgerufen)
                suspend_mobject_updating=False,      # Parameter suspend_mobject_updating=False ✓
                run_time=3.7,                        # Parameter **kwargs: run_time=2.4 ✓ (muss explizit angegeben werden)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— Schritt 2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # Parameter mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # Parameter update_function ✓ (erhält ein zusätzliches Fortschrittsargument)
                suspend_mobject_updating=False,       # Parameter suspend_mobject_updating=False ✓
                run_time=3.2,                         # Parameter **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— Schritt 3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # Parameter mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # Parameter mobject (der Verfolger) ✓
                a,                                   # Parameter tracked_mobject (das verfolgte Objekt) ✓
                run_time=3.4,                        # Parameter **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Alle drei Abschnitte sind „Pro-Frame-Callbacks“.

- Abschnitt 1: Ein roter Punkt wandert 7 Einheiten von links nach rechts, und `UpdateFromFunc` sorgt dafür, dass das „hi“-Label in jedem Frame `next_to(dot, UP)` erneut ausführt, sodass es am Punkt haftet — der Callback erhält nur das Objekt; was er tut, liegt bei ihm.
- Abschnitt 2: Ein grünes Quadrat verwendet `UpdateFromAlphaFunc`, um seine Füllung mit dem Fortschritt `a` rot zu färben (`opacity=a` blendet von transparent zu deckend ein).
- Abschnitt 3: Ein grüner Punkt bewegt sich, und ein violetter Punkt folgt ihm mit `MaintainPositionRelativeTo` und behält dabei die anfängliche relative Verschiebung bei.

Alle drei Callbacks verwenden `suspend_mobject_updating=False` und koexistieren mit den eingebauten Updatern der Objekte.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> Hinweis:
>
> - Die `run_time` von `UpdateFromFunc` **muss explizit angegeben werden**. Andernfalls beendet der interne Standardwert von 1 Sekunde die Callback-Aufrufe, und das Objekt bleibt auf halbem Weg stehen.
> - `suspend_mobject_updating` bei `False` belassen. Bei `True` wird auch der eigene Updater des Objekts ausgesetzt, was die „Pro-Frame-Steuerung“ unterbricht.
> - Der Callback von `UpdateFromAlphaFunc` erhält ein zusätzliches Fortschrittsargument (bereits durch `rate_func` verarbeitet); eine falsche Signatur löst im ersten Frame einen Fehler aus.

Siehe auch: [Updater-Hilfsfunktionen und sich automatisch ändernde Objekte](01b-Updater-Hilfsfunktionen-und-sich-automatisch-ändernde-Objekte-12.1-changing.py.md) · [Updater (Mobject-Methoden)](../../02-Mobject/08-Updater-Methoden-auf-Mobject.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-animierbare-Zahlen.md)
