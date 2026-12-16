# Animationslebenszyklus und gemeinsame Konstruktorparameter

Jede Animationsklasse (`Create`/`FadeIn`/…) erbt den vierteiligen Lebenszyklus von `Animation` und teilt sich einen Satz gemeinsamer Konstruktorparameter; `win.play(...)` von RTM akzeptiert diese Schlüsselwortargumente. Wenn du diese beiden verstanden hast, beantworten sich viele „Warum“-Fragen von selbst.

## Parameter

### `Animation` (Basisklasse der Animationen: Lebenszyklus + gemeinsame Konstruktorparameter)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

Jedes Animationsobjekt durchläuft in einem `win.play(...)` vier Phasen; **du musst sie nicht überschreiben**, aber ihr Verständnis erklärt viele „Warum“-Fragen:

| Phase | Wann | Was sie tut |
| --- | --- | --- |
| `begin()` | einmalige Initialisierung vor der Wiedergabe | speichert `starting_mobject = mobject.copy()`, baut das Ziel auf und setzt bei Bedarf den Updater aus (wenn `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | einmal pro Frame aufgerufen, `alpha` 0 → 1 | die eigentliche Interpolation; `rate_func` und `lag_ratio` kommen hier beide zum Tragen (`get_sub_alpha()` berechnet den eigenen Fortschritt jedes Submobjects) |
| `finish()` | wenn die Wiedergabe endet | erzwingt `interpolate(1)` und stellt den Updater wieder her |
| `_setup_scene()` / `clean_up_from_scene(scene)` | vor dem Start / nach dem Ende | fügt das Mobject des **Introducers** vor dem Start zur Szene hinzu; entfernt das Mobject des **Removers** nach dem Ende aus der Szene |

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | das animierte Objekt; **was übergeben werden kann**: jedes `Mobject`. Bei `None` wird ein leeres `Mobject` verwendet (normalerweise übergibt man eines für alles außer `Wait`/`Add`) |
| `run_time` | `float` | `1.0` | Gesamtdauer der Animation (Sekunden). **Was übergeben werden kann**: jede positive Zahl. **RTMs eigene Klassen validieren zum Konstruktionszeitpunkt nicht** (der Wert wird direkt gespeichert; negativ/0 löst keinen Fehler aus); die **ManimCE-Version** wirft zum Konstruktionszeitpunkt `ValueError("The run_time of Animation cannot be negative...")` (`0` löst keinen Fehler aus). RTMs Rückfallprüfung liegt in `win.play`: Sie wirft `ValueError` für **ein gesamtes play, dessen gesamt `run_time <= 0`** (`window/play.py:_validate_play_run_time`, entsprechend CEs `Scene.validate_run_time`), und ein positiver Wert kleiner als ein Frame wird mit einer Warnung auf ein Frame angehoben |
| `lag_ratio` | `float` | `0.0` | Verzögerungsverhältnis der Submobjects: Fortschritt von Submobject `i` = `rate_func` angewendet auf `alpha*full_length - i*lag_ratio`, wobei `full_length = (n-1)*lag_ratio + 1`; es ändert nicht die Gesamtdauer, sondern verteilt sie nur unter den `n` Submobjects neu |
| `rate_func` | `Callable` | `smooth` | Rate Function, die die Zuordnung „Fortschritt ↔ Zeit“ festlegt. **Was übergeben werden kann**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (siehe [Rate Functions](../../08-Hilfsprogramme/02-Rate-Funktionen.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` kehrt die Rate Function um (ein „Rückspul“-Gefühl). **Nicht empfohlen** als `remover`/`introducer`: Es ändert diese beiden Flags nicht |
| `name` | `str \| None` | `None` | der im Render-Log angezeigte Name, standardmäßig `<Klassenname>(<Mobject-Name>)`. **Nicht empfohlen zu ändern**: Er beeinflusst nur das Log, das Bild bleibt unverändert |
| `remover` | `bool` | `False` | `True` entfernt das Mobject aus der Szene, wenn die Wiedergabe endet |
| `introducer` | `bool` | `False` | `True` fügt das Mobject vor der Wiedergabe zur Szene hinzu |
| `suspend_mobject_updating` | `bool` | `True` | setzt den eigenen Updater des Mobjects während der Animation aus (damit der Updater die Interpolation nicht überschreibt). **Nicht empfohlen zu ändern**: Bei einem Mobject ohne Updater ergeben beide Werte ein identisches Bild |
| `use_override` | `bool` | `True` | ob die überschriebene Version verwendet werden soll, wenn der Typ des Mobjects diese Animationsklasse mit `override_animation` überschrieben hat. Der Override-Mechanismus ist verdrahtet (`Animation.__new__` konsultiert das Override-Register, `animation_override_for` unterstützt einen Namensgleichheits-Fallback über Namespaces hinweg, und `False` behält die ursprüngliche Animationsklasse bei). **Nicht empfohlen zu ändern**: Du wirst ihn im Alltag nicht brauchen |

> **Rückgabe**: eine `Animation`-Instanz; übergib sie direkt an `win.play(...)`.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | die in Massen zu überschreibenden Standardwerte (z. B. `run_time=2, rate_func=linear`); **was übergeben werden kann**: jeder Konstruktorparameter aus der obigen Tabelle. Es gilt global und wird **nicht empfohlen** in Bibliothekscode zu ändern; ein Aufruf ohne Argumente `set_default()` stellt die ursprünglichen Standardwerte wieder her |

> **Rückgabe**: keine (es ändert die Konstruktor-Standardwerte dieser Animationsklasse an Ort und Stelle).

### `set_rate_func` (verkettbare Methode)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | die neue Rate Function (z. B. `linear`). Sie gibt `self` zurück, sodass die Verkettung fortgesetzt werden kann |

> **Rückgabe**: `self` (es ändert `rate_func` an Ort und Stelle und gibt sich selbst zurück). Verkettbare Methoden wie `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` sind alle auf RTMs eigener `Animation` implementiert (Test `tests/test_gap_wait_timeline.py`).

#### Beispiel: Gemeinsame Konstruktorparameter von Animation Schritt für Schritt

Es übergibt die Konstruktorparameter explizit einen nach dem anderen: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, sowie die Massen-Standardwerte über `set_default` und die verkettbare Methode `set_rate_func`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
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
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # Parameter w / h / hidden
        win.scene = self                          # Parameter win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— Unterschrift auf dem Bildschirm: die Konstruktorparameter, die alle Animationen teilen ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.7, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=1.0)

        # —— Schritt 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.9)
        win.play(Create(sq, run_time=2.3, rate_func=linear))    # Parameter run_time / rate_func

        # —— Schritt 2: lag_ratio: Write gestaffelt pro Glyphe ——
        win.play(FadeOut(l1), run_time=0.8)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=2.5)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(Write(txt, lag_ratio=0.5, run_time=2.5))       # Parameter lag_ratio (Glyphen einzeln geschrieben)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.8)

        # —— Schritt 3: introducer / remover: die beiden Lebenszyklus-Hooks für das Betreten/Verlassen der Szene ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=1.6))   # Parameter introducer
        win.play(Wait(0.8))
        win.play(FadeOut(sq2, remover=True, run_time=1.6))               # Parameter remover

        # —— Schritt 4: reverse_rate_function: Rückspulen ——
        win.play(FadeOut(l3), run_time=0.8)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=2.0, rate_func=linear))        # Parameter reverse_rate_function (spult von PI/2 zurück auf 0)
        win.play(FadeOut(l4), run_time=0.8)

        # —— Schritt 5: Massen-Standardwerte über set_default + verkettbare Methode set_rate_func ——
        l5 = Text("Rotate.set_default(run_time=2.0, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 2.0s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        Rotate.set_default(run_time=2.0, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # Parameter run_time=1.2 / rate_func=linear (aus den Standardwerten)
        Rotate.set_default()                                    # ohne Argumente aufgerufen, um die Standardwerte wiederherzustellen
        rot = Rotate(ci, -PI / 2, run_time=1.5)
        rot.set_rate_func(linear)                               # Methode set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Was dieser Code tut: Er beginnt mit dem Schreiben des Titels und der gesamten `Animation(...)`-Signatur und demonstriert dann in fünf Schritten —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — eine nicht standardmäßige Dauer plus konstante Geschwindigkeit;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — pro Glyphe gestaffelt, Zeichen für Zeichen geschrieben;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — führt durch die beiden Hooks für das Betreten und Verlassen der Szene;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — dreht vom Endpunkt aus zurück;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` lässt das spätere `Rotate(ci, PI/2)` ohne Argumente linear für 1,2 Sekunden laufen; am Ende stellt `set_default()` die Standardwerte wieder her und `set_rate_func(linear)` ändert die Rate Function zum Vergleich von Hand.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> Hinweis:
>
> - `FadeOut` setzt intern fest `remover=True` (ob man es übergibt oder nicht, macht keinen Unterschied).
> - `FadeIn`s `introducer` ist in RTM **nicht fest** gesetzt: Er ist standardmäßig `False`, und ein explizites `introducer=True` wird akzeptiert. Um „introducer/remover bei jeder Animation“ zu demonstrieren, ist die Übergabe an `Create` / eine benutzerdefinierte Animation zuverlässiger.
> - `set_default` ist ein globaler Schalter auf Klassenebene; denke daran, ihn nach der Verwendung wiederherzustellen.

Nicht demonstriert:

- `name` — beeinflusst nur repr/das Render-Log, das Bild bleibt unverändert;
- `suspend_mobject_updating` — kein Video: Bei einem Mobject ohne Updater ergeben True/False ein identisches Bild;
- `use_override` — der Override-Mechanismus ist verdrahtet (`override_animation`-Register + `animation_override_for`-Fallback bei Namensgleichheit über Namespaces hinweg, `use_override=False` behält die ursprüngliche Klasse), dennoch nicht demonstriert: Er benötigt eine benutzerdefinierte Mobject-Unterklasse, und es gibt keinen sichtbaren Parameterunterschied;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — implementiert (Test `tests/test_gap_wait_timeline.py`), dennoch nicht demonstriert: reiner Attributzugriff, kein Bildunterschied.

---

Siehe auch: [Parameter von play und wait](02-Parameter-von-Scene.play-wait-pause-wait_until.md) · [.animate-Syntax](03-animate-Syntax-und-generate_target-MoveToTarget.md) · [Die Fade-Familie](../Überblendungen/01-Die-Fade-Familie-FadeIn-FadeOut.md)
