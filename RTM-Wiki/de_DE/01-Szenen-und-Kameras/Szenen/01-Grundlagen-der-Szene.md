# Grundlagen der Szene

Ein RTM-Skript = eine Klasse, die von `Scene` erbt + eine überschriebene `construct()`-Methode. `setup()` wird zuerst ausgeführt, um gemeinsam genutzte Objekte vorzubereiten; danach läuft `construct()`, und alle Ihre Animationen gehören hierhin.

RTM steuert diesen Prozess direkt aus dem Record-Modul — es läuft weder über die `manim`-Kommandozeile noch über `Scene.render`.

## Parameter

### Klasse Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **nicht übergeben**: RTM übernimmt Fenster und Aufzeichnung selbst, daher ist ein benutzerdefinierter Renderer bedeutungslos |
| `camera_class` | `type[Camera]` | `Camera` | die Kamera-Klasse, die diese Szene verwendet. **akzeptiert** jede `Camera`-Unterklasse; spezielle Szenen tauschen sie automatisch ein (z. B. verwendet [MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md) `MovingCamera`); normalerweise übergeben Sie sie nicht von Hand |
| `always_update_mobjects` | `bool` | `False` | **Änderung nicht empfehlenswert**: Es beeinflusst nur RTMs Entscheidung über einen „static Wait“ (Einfrieren oder schrittweises Frame-Zählen); die gemessene Ausgabe zeigt keinen Unterschied |
| `random_seed` | `int \| None` | `None` (verwendet `config.seed`) | Zufalls-Seed; legen Sie eine Zahl fest, um Reproduzierbarkeit zu erreichen. **akzeptiert** jede ganze Zahl; das Bild ändert sich mit dem Seed (siehe das Beispiel) |
| `skip_animations` | `bool` | `False` | **Änderung nicht empfehlenswert**: RTM verwendet nicht manims Skip-Pfad, `animate` läuft wie gewohnt; die gemessene Ausgabe zeigt keinen Unterschied |

> **Rückgabe**: keine (erzeugt eine Instanz). **Überschreiben** Sie `__init__` in Ihrer eigenen Szene nicht unbedacht: Überschreiben Sie es nur, wenn Sie Konstruktorparameter (etwa `random_seed`) übergeben müssen, und reichen Sie `super().__init__(...)` weiter; alle andere Einrichtung gehört in `setup()`.

#### Beispiel: die Konstruktorparameter von `Scene.__init__`

Von den fünf Parametern ist nur `random_seed` direkt sichtbar: Ändern Sie in derselben Szene nur diese eine Zahl, und die Farbanordnung der fünf Quadrate ändert sich. Die aktuellen Werte von `camera_class` / `always_update_mobjects` / `skip_animations` werden ebenfalls auf dem Bildschirm ausgegeben.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #Zufalls-Seed: ändern Sie ihn auf 7 und führen Sie das Skript erneut aus; die Farbreihenfolge der fünf Quadrate ändert sich

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #übergibt "random_seed" an Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #drei Beschriftungszeilen: gibt die aktuellen Konstruktorparameterwerte auf dem Bildschirm aus
        order = [0, 1, 2, 3, 4]   #bereitet eine Indexliste 0..4 vor
        random.shuffle(order)   #mischt; das Ergebnis wird nur durch "random_seed" bestimmt
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #fünf Farben
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #erstellt Quadrate in der gemischten Indexreihenfolge
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #ordnet sie von links nach rechts in einer Reihe an; Farbreihenfolge = Mischreihenfolge
        self.add(info, row)   #fügt die Beschriftungen und diese Quadratreihe zur Szene hinzu
        win.play(FadeIn(row), run_time=1.0)   #blendet die gesamte Reihe ein
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Er überschreibt `__init__`, um `SEED` an `random_seed` von `Scene.__init__` zu übergeben; dann verwendet er in `construct` die durch diesen Seed bestimmte Zufallsfolge, um `[0, 1, 2, 3, 4]` zu mischen, und blendet eine Reihe aus fünf farbigen Quadraten in der gemischten Reihenfolge ein. Am oberen Bildschirmrand werden der aktuelle `random_seed`, `camera_class` und die beiden anderen booleschen Parameter angezeigt.

Die gesamte Szene hat keine andere Zufallsquelle, daher wird die Farbreihenfolge dieser Reihe vollständig von der einzelnen Zahl `random_seed` bestimmt — die erste Hälfte des Videos ist `SEED = 1` (grün, gelb, weiß, blau, rot) und die zweite Hälfte ist `SEED = 7` (weiß, blau, gelb, rot, grün).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> Hinweis: `random.seed` / `np.random.seed` werden bereits in `Scene.__init__` gesetzt, und jeder spätere Zufallsaufruf in Ihrem Code verbraucht diesen Seed; um bei jedem Lauf exakt dasselbe Ergebnis zu erhalten, hinterlegen Sie `SEED` fest im Code.
>
> Der Standardwert ist `camera_class=Camera`, also die auf dem Bildschirm angezeigte `Camera`; für eine spezielle Kamera wie `MovingCamera` siehe [MovingCamera](../Kameras/02-MovingCamera-die-bewegliche-Kamera.md).

### Lebenszyklus der Szene: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| Methode | Wann sie läuft | Ruft RTM sie auf? | Beschreibung |
| --- | --- | --- | --- |
| `setup()` | vor `construct()` | ja | keine Parameter, kein Rückgabewert. Hier erfolgt die Vorbereitung gemeinsamer Objekte (Quadrate, Diagramme, Kamera-Einrichtung); es initialisiert auch Unterklassen wie `MovingCameraScene` und `ZoomedScene` |
| `construct()` | nach `setup()` | ja | keine Parameter, kein Rückgabewert. Ihr gesamter Animationscode gehört hierhin: Objekte mit `add(...)` auf den Bildschirm bringen, Animationen mit `win.play(...)` abspielen, sie mit `remove(...)` wieder entfernen |
| `tear_down()` | beim Abschluss der Szene | ja | keine Parameter, kein Rückgabewert. manim ruft es am Ende von `Scene.render()` auf; RTM ruft es aus dem Record-Lebenszyklus (`scene_lifecycle` in `real_time_manim/record.py`) innerhalb von try/finally auf, wodurch garantiert wird, dass es sowohl auf dem normalen als auch auf dem Ausnahmepfad **einmal** läuft, und es führt nur Ihren Hook aus, ohne die zweite Bereinigung des Dateischreibers auszulösen (durch pytest `tests/test_gap_wait_timeline.py` verifiziert). Sie können die abschließende Bereinigung auch am Ende von `construct()` platzieren (sogar nach `win.close()`) |

#### Beispiel: Skriptgerüst (setup → construct)

Das in `setup` vorbereitete Quadrat wird in `construct` gezeichnet, was beweist, dass `setup` wirklich zuerst läuft; die Ausgabe in `tear_down` erscheint, wenn die Szene abgeschlossen wird.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup läuft vor construct; verwenden Sie es, um gemeinsame Objekte vorzubereiten

    def tear_down(self):
        print("tear_down ran")   #(RTM ruft dies seit dem 16.10.2026 ebenfalls auf: try/finally des Record-Lebenszyklus garantiert einen Lauf)

    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        title = MathTex(r"\text{setup} \to \text{construct}", font_size=40, color=YELLOW).to_edge(UP)   #on-screen title (Typst math typesetting)
        self.add(title)   #fügt den Titel zur Szene hinzu
        win.play(Create(self.square), run_time=1.5)   #zeichnet das in setup() vorbereitete Quadrat
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: `setup()` erstellt ein blaues Quadrat und legt es in `self.square` ab; `construct()` öffnet ein RTM-Fenster, setzt eine Titelzeile oben hin, zeichnet dann dieses Quadrat mit `Create` und wartet schließlich 1,6 Sekunden, um zu enden.

Dass das Quadrat gezeichnet werden kann, beweist, dass `setup()` vor `construct()` läuft. `tear_down()` läuft beim Abschluss der Szene und gibt `tear_down ran` auf der Konsole aus — führen Sie es einmal aus, um dies zu überprüfen.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> Hinweis: `MLWindow(w, h)` verwendet die übergebene Größe; eine gültige, aber ungetestete Kombination gibt eine Hinweiszeile aus, und eine Größe außerhalb der Grenzen löst `OutputFormatError` aus.
>
> Legen Sie jede Vorbereitung, die mehrere Szenen gemeinsam nutzen, in `setup()` — RTM hat dafür einen eigenen Lebenszyklus-Aufruf hinzugefügt, und der Sucher `self.camera.frame` von `MovingCameraScene` wird in `setup()` erstellt.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | wenn `True`, wird nach dem Rendern der Dateibetrachter geöffnet |

Gibt `bool` zurück (`True` bedeutet, dass die Szene erneut ausgeführt werden muss).

**RTM geht nicht über `Scene.render`**: das Record-Modul (`fast_record_scene` / `record_scene`) steuert die Szene direkt als `setup` → `construct` und übernimmt die Aufzeichnung, sodass der Abschluss in `render` (das `finish` des Dateischreibers, „Dateibetrachter öffnen“) nie stattfindet — `tear_down` wird nun stattdessen vom Record-Lebenszyklus beim Abschluss aufgerufen (siehe vorheriger Abschnitt). Es wird kein Video erzeugt; um eine Ausgabe zu erhalten, verwenden Sie `fast_record_scene(...)` aus [Aufzeichnungsmethoden](../../00-Erste-Schritte/03-Aufnahmemethoden.md).

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| Attribut | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | eine Instanz von `camera_class` | ein direkt lesbares Attribut: das Kameraobjekt der aktuellen Szene. Schwenken/Zoomen/Neigen ist einfach das Ändern seines Zustands (z. B. `self.camera.frame`); siehe [Camera](../Kameras/01-Camera-die-Cairo-Basiskamera.md) |
| `self.time` | `float` | akkumuliert mit ausgegebenen Frames | **nutzbar**: Jeder gezeichnete Frame addiert das `dt` dieses Frames (entsprechend manims `add_frame`-Semantik; ein nicht gezeichneter Frame addiert nichts). Um zu wissen, „wie viele Sekunden abgespielt wurden“, lesen Sie es direkt aus oder akkumulieren Sie `run_time` selbst |

#### Beispiel: `Scene.time` Frame für Frame auslesen

Das Quadrat bewegt sich und die Zeit vergeht, während die Beschriftung bei jedem Frame aktualisiert wird — ein direkter Beleg dafür, dass `self.time` mit ausgegebenen Frames akkumuliert.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erstellt ein RTM-Fenster
        win.scene = self   #bindet die manim-Szene namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=GREEN).shift(DOWN)   #ein Quadrat, das sich bewegt und beweist, dass die Zeit wirklich vergeht
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #Beschriftung, die self.time anzeigt

        def show_time(m):   #aktualisiert "self.time" bei jedem Frame in der Beschriftung
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #updater auf mobject-Ebene: RTM treibt ihn bei jedem Frame an
        self.add(sq, label)   #fügt das Quadrat und die Beschriftung zur Szene hinzu
        win.play(sq.animate.shift(RIGHT * 4), run_time=1.5, rate_func=linear)   #das Quadrat bewegt sich mit konstanter Geschwindigkeit nach rechts
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Er hängt einen mobject-level updater an die Beschriftung, der `self.time` bei jedem Frame in Text aktualisiert; währenddessen bewegt sich das Quadrat 0,8 Sekunden lang mit konstanter Geschwindigkeit nach rechts, sodass die Zeit läuft und die Beschriftung mit ansteigt.

`self.time` liest die akkumulierende Uhr des Renderers: Jeder Frame, den die Timeline zeichnet, addiert das `dt` eines Frames zu `renderer.time` (nicht gezeichnete Frames zählen nicht), dieselbe Semantik wie bei manims `add_frame`.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> Hinweis: Wenn Sie wissen möchten, „bei welcher Sekunde wir gerade sind“, lesen Sie `self.time` direkt aus (es akkumuliert einmal pro gezeichnetem Frame und schreitet nicht voran, wenn ein Frame nicht gezeichnet wird); um es auf dem Bildschirm anzuzeigen, aktualisieren Sie einen `Text` mit einem updater wie im Beispiel oder verwenden Sie einen `ValueTracker`, um die Zeit in einen sichtbaren Wert umzuwandeln.
>
> `self.camera` ist vollständig nutzbar: Es ist ein gewöhnliches Kameraobjekt, und Operationen wie das Ändern von `frame` oder `set(width=...)` werden von RTM alle erkannt.
---

Siehe auch: [Inhalte anzeigen](02-Inhalte-anzeigen-Hinzufügen-Entfernen-und-Z-Reihenfolge.md) · [Abspielen und Warten](03-Abspielen-und-Warten-die-Familie-play-wait.md) · [Schnellstart](../../00-Erste-Schritte/02-Schnellstart.md) · [Aufzeichnungsmethoden](../../00-Erste-Schritte/03-Aufnahmemethoden.md)
