# Abspielen und Warten: die Familie play / wait

Der Kern der Animationssteuerung. In RTM schreiben Sie die Wiedergabe immer als `win.play(...)`, und Wartezeiten schreiben Sie am besten als `win.play(Wait(...))`. Die manim-Formen `self.wait` / `self.pause` / `self.wait_until` funktionieren ebenfalls, aber Sie müssen zuerst `self.play` mit `win.play` verbinden.

## Parameter

### `Scene.play` (RTM-Form: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | die abzuspielenden Animationen; mehrere sind erlaubt (**werden parallel abgespielt**, die Gesamtdauer ist der größte `run_time`); `.animate...`-Builder werden automatisch aufgelöst |
| `subcaption` | `str \| None` | `None` | Untertiteltext: Der Untertitel dieses Play-Aufrufs wird ab „Startzeitpunkt der Wiedergabe + `subcaption_offset`“ aufgezeichnet; wenn die Aufzeichnung endet, wird automatisch eine gleichnamige `.srt` neben der Ausgabe-mp4 geschrieben (siehe [Untertitel und Ton](04-Sections-Untertitel-und-Ton.md)) |
| `subcaption_duration` | `float \| None` | `None` | wie lange der Untertitel angezeigt wird (Sekunden); weggelassen = tatsächliche Dauer dieses Play-Aufrufs |
| `subcaption_offset` | `float` | `0` | Startversatz (Sekunden): Untertitel-Uhr = Startzeitpunkt der Wiedergabe + dieser Versatz |
| `**kwargs` | `Any` | — | nur zwei werden erkannt: `run_time=seconds` (überschreibt die Dauer jeder Animation in diesem Play-Aufruf), `rate_func=function` (überschreibt die Ratekurve); andere Schlüsselwörter geben eine Warnung aus, statt stillschweigend verschluckt zu werden |

> **Rückgabe**: keine. In RTM ist die Fenstermethode `win.play(...)`; wenn Ihre Szenenmethode intern `self.play` aufruft (z. B. `move_camera`, die interne Wiedergabe von `Write`), schreiben Sie zuerst `self.play = win.play`, um sie zu verbinden.

#### Beispiel: Parallelität von `win.play` / run_time / rate_func / `.animate`

Zwei Animationen in einem `play` werden parallel abgespielt; `rate_func=linear` bedeutet konstante Geschwindigkeit, und wenn es weggelassen wird, ist der Standard weich (langsam an beiden Enden, schnell in der Mitte).

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #Animationsdauer: Ändern Sie sie auf 1.2, um eine Version mit halber Geschwindigkeit zu sehen

    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        a = Circle(color=RED).shift(LEFT * 2.5)   #der Kreis links
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #das Quadrat rechts
        self.add(a, b)   #beide Objekte auf dem Bildschirm anzeigen
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #mehrere Animationen in einem play = parallel abgespielt
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #".animate"-Builder + lineare Rate
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #standardmäßig weiche Rate: langsam an beiden Enden, schnell in der Mitte
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #Write-Schreibanimation
        win.play(Wait(0.4))   #0,0.4 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst blendet er den Kreis und das Quadrat gleichzeitig mit `FadeIn` ein (zwei Animationen in einem `play` = parallel, die Gesamtdauer ist `RUN_TIME`); dann bewegt er den Kreis mit `.animate` mit konstanter Geschwindigkeit nach rechts und mit der standardmäßigen weichen Rate zurück – gleiche Verschiebung, unterschiedliche Ratekurven; schließlich schreibt `Write` eine Textzeile, und es wird 0,4 Sekunden gewartet, bis der Vorgang abgeschlossen ist.

Wenn Sie `RUN_TIME` erhöhen, werden alle vier Animationssegmente gemeinsam langsamer.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> Hinweis: `run_time` / `rate_func` sind gemeinsame Parameter dieses Play-Aufrufs und überschreiben die eigene Einstellung **jeder** Animation; wenn Sie zwei Animationen unterschiedliche Dauern geben möchten, teilen Sie sie in zwei `win.play`-Aufrufe auf. Die verfügbaren Kurven der rate function finden Sie unter [Rate-Funktionen](../../08-Hilfsprogramme/02-Rate-Funktionen.md).

### Warten: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# RTMs Wait (importiert aus real_time_manim.vulkan_bind), gleiche Parameter wie bei manims Wait
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# die manim-Warteformen (intern werden alle zu einer Wiedergabe, daher zuerst self.play = win.play verbinden)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | Wartedauer (Sekunden); muss > 0 sein, die Angabe von 0 oder einem negativen Wert löst direkt `ValueError` aus wie bei manim (siehe `validate_run_time`). Bevorzugen Sie `win.play(Wait(0.5))` (RTMs `Wait`); `self.wait(0.5)` ist gleichwertig |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | wird in jedem Frame ausgewertet: Die Bedingungsfunktion wird einmal nach dem Zeichnen jedes Frames aufgerufen, und wenn sie wahr ist, endet die Wartezeit vorzeitig (gleicher Prüfzeitpunkt wie bei manim). Hinweis: Sie wirkt nur bei der Vorwärtswiedergabe (`play` / `wait`); die Frame-Extraktion mit wahlfreiem Zugriff (`FrameServer`) rendert weiterhin die volle Dauer. Wenn die Bedingungsfunktion eine Ausnahme auslöst, endet die Wartezeit sauber, statt die gesamte Wiedergabe zum Absturz zu bringen. Sie ist gegenseitig ausschließend mit `frozen_frame=True`; werden beide angegeben, wird `ValueError` ausgelöst (derselbe Fehler wie bei manim) |
| `frozen_frame` | `bool \| None` | `None` | steuert, ob das Bild während der Wartezeit „eingefroren“ oder „schrittweise fortgeschrieben“ wird: `True` = während der gesamten Wartezeit werden keine Updater angesteuert und das Bild ist eingefroren (`self.pause` ist genau das); `False` = Updater in der Szene werden weiterhin Frame für Frame angesteuert; `None` (Standard) entscheidet automatisch – eingefroren, wenn es keinen Updater, keine szenenweite Update-Funktion und keine `stop_condition` gibt, andernfalls schrittweise. Dieselben Regeln wie bei manim |
| `max_time` | `float` | `60` | nur `wait_until`: Obergrenze für die Wartedauer; wenn `stop_condition` vorzeitig wahr wird, endet die Wartezeit vor dieser Grenze |

#### Beispiel: vier Arten zu warten

`win.play(Wait(...))`, `self.wait` und `self.pause` verhalten sich identisch (eingefrorenes Bild, tatsächliche Dauer). Die Bedingung von `self.wait_until` wird in jedem Frame ausgewertet und endet vorzeitig, sobald sie wahr ist – `lambda: True` ist nach dem ersten Frame wahr, daher rendert die Wartezeit nur einen zusätzlichen Frame.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #Warteform: vier Varianten, siehe die Unterklassen unten

    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #self.wait / self.pause / self.wait_until rufen intern alle self.play auf, daher zuerst verbinden
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #die aktuelle Form oben auf dem Bildschirm anzeigen
        sq = Square(color=BLUE).shift(DOWN)   #ein statisches Quadrat, um deutlich zu machen, dass sich das Bild während der Wartezeit wirklich nicht bewegt
        self.add(tag, sq)   #die Beschriftung und das Quadrat zur Szene hinzufügen
        win.play(FadeIn(sq), run_time=0.3)   #zuerst 0,4.6 s einblenden
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #RTM-Form: win.play(Wait(seconds))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #manim-Form: über self.play weitergeleitet, wartet 0,7.0 s
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #eine Pause, die das Bild einfriert, wartet 0,4.6 s
        else:
            self.wait_until(lambda: True, max_time=0.3)   #bedingte Wartezeit; die Bedingung ist nach dem ersten Frame wahr, daher endet die Wartezeit sofort
        win.close()   #das RTM-Fenster schließen






```

Was dieser Code tut: Oben auf dem Bildschirm wird angezeigt, welche Warteform verwendet wird, das Quadrat wird 0,3 Sekunden lang eingeblendet, dann wird über `FLAVOR` eine der vier Warteformen ausgewählt, während der das Bild vollständig eingefroren ist.

Die vier Videosegmente sind in dieser Reihenfolge:

- `win.play(Wait(0.5))` (48 Frames = 18 Frames Einblenden + 30 Frames Warten)
- `self.wait(0.5)` (48 Frames)
- `self.pause(0.3)` (36 Frames)
- `self.wait_until(lambda: True, max_time=0.3)` (19 Frames = 18 Frames Einblenden + 1 Frame Warten)

Die Bedingung des letzten Segments wird in jedem Frame ausgewertet und ist nach dem ersten Frame wahr, daher endet die Wartezeit, während ein großer Teil von `max_time` noch übrig ist – genau das ist die Verwendung von „warten, bis eine Bedingung erfüllt ist“.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> Hinweis: drei Stolperfallen.
>
> - ① `self.wait` / `self.pause` / `self.wait_until` rufen intern alle `self.play` auf; wer `self.play = win.play` vergisst, landet auf manims eigenem Renderpfad, und das Bild erscheint nicht im RTM-Fenster.
> - ② In der wait-Familie verwendet nur `win.play(Wait(...))` RTMs `Wait`; `self.wait` und Verwandte verwenden manims `Wait`, das ein leeres `Mobject` mitführt und bei jeder Wartezeit ein leeres Objekt in `scene.mobjects` einfügt (keine Auswirkung auf das Bild, aber `len(self.mobjects)` zählt mehr).
> - ③ `stop_condition` wird nur bei der Vorwärtswiedergabe Frame für Frame ausgewertet: Die Frame-Extraktion mit wahlfreiem Zugriff (`FrameServer` / `render_at`) rendert weiterhin die volle Dauer; verwenden Sie es daher nicht als für wahlfreien Zugriff sichere Ereignissynchronisierung.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | eine szenenweite Update-Funktion, die in jedem Frame mit dem Frame-Intervall `dt` aufgerufen wird; sie läuft, nachdem alle Updater auf mobject-Ebene gelaufen sind (gleiche Reihenfolge wie bei manim). `remove_updater` entfernt sie von der Liste, und sie wird unmittelbar danach nicht mehr ausgeführt |

Updater auf mobject-Ebene (`mobject.add_updater`) werden ebenfalls in jedem Frame angesteuert, siehe [Updater](../../02-Mobject/08-Updater-Methoden-auf-Mobject.md); die beiden Formen können gemischt werden.

#### Beispiel: szenenweiter vs. mobject-weiter Updater

Im selben `wait` bewegen sich das blaue Quadrat (Updater auf mobject-Ebene) und das rote Quadrat (szenenweiter Updater) samt ihren Beschriftungen gemeinsam nach oben; nachdem die Updater entfernt wurden, bleiben im zweiten `wait` beide Quadrate und beide Beschriftungen stehen.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        self.play = win.play   #eine Szenenmethode ruft intern self.play auf, daher zuerst verbinden
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #ein Quadrat, das von einem Updater auf mobject-Ebene angesteuert wird
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #ein Quadrat, das von einem szenenweiten Updater angesteuert wird
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #Szenen-Ebene: RTM steuert sie in jedem Frame an
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #die Funktion bei der Szene registrieren
        win.play(Wait(0.5))   #0,5 s warten: Das blaue Quadrat und seine Beschriftung bewegen sich nach oben, das rote Quadrat und seine Beschriftung ebenfalls
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Er platziert links und rechts je ein Quadrat; das linke hat einen Updater auf mobject-Ebene (`shift(UP * 1.8 * dt)`, 1,8 Einheiten pro Sekunde), und für das rechte wird dieselbe Logik mit `self.add_updater` bei der Szene registriert.

Während der ersten Wartezeit von 0,5 Sekunden bewegen sich beide Quadrate und ihre Beschriftungen synchron um 0,9 Einheiten nach oben – die Geschwindigkeit ist mit `dt` multipliziert und damit bildratenunabhängig; beide Updater-Arten werden von RTM in jedem Frame angesteuert, und der szenenweite Updater läuft nach dem Updater auf mobject-Ebene (wie bei manim). Nach dem Entfernen des Szenen-Updaters, des Quadrat-Updaters und des Updaters der linken Beschriftung bleiben beide Quadrate und beide Beschriftungen während der zweiten Wartezeit still – die linke Beschriftung wandert nicht mehr weiter, nachdem ihr Quadrat stehen bleibt.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> Hinweis: Die Funktionssignatur eines Updaters auf mobject-Ebene ist Ihnen überlassen: `func()`, `func(m)`, `func(m, dt)` funktionieren alle (die Zuordnung erfolgt über die Parameteranzahl); auch in einer `VGroup` verschachtelte Kinder werden einzeln angesteuert.
>
> Ein szenenweiter Updater nimmt immer einen `dt`-Parameter, und das Ändern anderer Objekte innerhalb des Updaters funktioniert ebenfalls problemlos.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `run_time` | `float` | — | die zu validierende Dauer (Sekunden); muss positiv sein, andernfalls wird ein `ValueError` ausgelöst |
| `method` | `Callable` | — | die in der Fehlermeldung angezeigte Methode (z. B. `self.play`) |
| `parameter_name` | `str` | `"run_time"` | der in der Fehlermeldung angezeigte Parametername |

Gibt den validierten `float` zurück (bei einer Dauer unter einem Frame wird eine Warnung ausgegeben und auf einen Frame begrenzt).

`win.play` **ruft** sie inzwischen für Sie auf: Wenn `run_time` als 0 oder negativ angegeben wird, wird direkt `ValueError` ausgelöst (manims benutzerfreundlicher Fehler), bei einer Dauer unter einem Frame wird eine Warnung ausgegeben und auf einen Frame begrenzt; `wait` / `wait_until` laufen ebenfalls über `play` und sind auf dieselbe Weise geschützt. Sie können sie auch manuell aufrufen, wenn Sie eine eigene Animationsklasse schreiben, die die Dauer validieren muss; kein Video.

---

Siehe auch: [Szenengrundlagen](01-Grundlagen-der-Szene.md) · [Untertitel und Ton](04-Sections-Untertitel-und-Ton.md) · [play- und wait-Parameter](../../03-Animationen/Allgemein/02-Parameter-von-Scene.play-wait-pause-wait_until.md) · [Updater](../../02-Mobject/08-Updater-Methoden-auf-Mobject.md) · [Aufzeichnungsmethoden](../../00-Erste-Schritte/03-Aufnahmemethoden.md)
