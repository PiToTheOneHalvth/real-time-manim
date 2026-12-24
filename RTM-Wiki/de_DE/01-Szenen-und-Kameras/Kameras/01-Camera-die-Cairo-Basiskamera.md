# Camera (die Cairo-Basiskamera)

Die Basiskamera, die im Hintergrund jeder Szene unauffällig die Arbeit erledigt: RTM erzeugt sie aus dem Fenster, und man konstruiert sie praktisch nie von Hand. Im Alltag sind tatsächlich nur drei Dinge nutzbar: die Hintergrundfarbe, der `is_in_frame`-Test und die Zeichenreihenfolge über `use_z_index`.

Die übrigen Konstruktorparameter und die Hälfte der API, die sich mit „Pixel lesen / Frames von Hand aufnehmen“ befasst, gehören zur Cairo-Pixel-Pipeline — RTM rendert mit Vulkan und hat dafür keine Anbindung (unten entsprechend markiert).

## Parameter

### class Camera (Konstruktorparameter)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | Pfad zum Hintergrundbild; **nicht angebunden**: Hintergrundbilder gehören zum Pixel-Compositing von Cairo, das RTMs Vektor-Rendering nicht kennt |
| `frame_center` | `Point3D` | `ORIGIN` | Bildmittelpunkt; **Änderung nicht empfohlen**: CE verschiebt das Bild darum, während RTMs Bild fest in der Mitte bleibt (es ändert nur den Mittelpunkt, den der `is_in_frame`-Test verwendet), daher unterscheiden sich die beiden Engines |
| `image_mode` | `str` | `"RGBA"` | Pixelmodus; **nicht angebunden** (nur Pixel-Array; RTM hat kein `pixel_array`) |
| `n_channels` | `int` | `4` | Anzahl der Pixelkanäle; **nicht angebunden**, wie oben |
| `pixel_array_dtype` | `str` | `"uint8"` | dtype des Pixel-Arrays; **nicht angebunden**, wie oben |
| `cairo_line_width_multiple` | `float` | `0.01` | Cairo-Linienbreiten-Multiplikator; **nicht angebunden**: RTM rastert Konturen selbst und nutzt diesen Faktor nicht |
| `use_z_index` | `bool` | `True` | ob nach `z_index` sortiert gezeichnet wird; **akzeptiert** `True`/`False`, wirkt in beiden Engines (Ändern des Attributs zur Laufzeit funktioniert ebenfalls, siehe Beispiel 3) |
| `background` | `PixelArray \| None` | `None` | anfängliches Hintergrund-Pixel-Array; **nicht angebunden**, nur Pixel-Array |
| `pixel_height` | `int \| None` | `None` → übernimmt `config` | Pixelhöhe, die die Cairo-Kamera aufzeichnet; **entscheidet nicht über RTMs Ausgabe**: Die Ausgabehöhe kommt von `MLWindow(w, h)` / `width=`/`height=` des Recorders (Standard 1080), eine Änderung hier verändert das Bild also nicht |
| `pixel_width` | `int \| None` | `None` → übernimmt `config` | Pixelbreite, die die Cairo-Kamera aufzeichnet; ebenso kommt die Ausgabebreite von `MLWindow(w, h)` (Standard 1920) |
| `frame_height` | `float \| None` | `None` → übernimmt `config` | logische Frame-Höhe (Standard 8.0); **Änderung nicht empfohlen**: die Koordinaten folgen dem `config`-Frame, und Konstruktorparameter erreichen die Kamera ohnehin nicht |
| `frame_width` | `float \| None` | `None` → übernimmt `config` | logische Frame-Breite (Standard 14.222, aktualisiert aus dem Pixel-Seitenverhältnis von `MLWindow`); wie oben |
| `frame_rate` | `float \| None` | `None` → übernimmt `config` | Bildrate, die die Cairo-Kamera aufzeichnet; **entscheidet nicht über RTMs Ausgabe**: Die Bildrate kommt von `MLWindow(..., fps=)` / `fps=` des Recorders (Standard 60) |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | Hintergrundfarbe; jede Farbe wird akzeptiert, aber der Konstruktorparameter kommt nicht durch (siehe unten), daher ist die Property direkter (Beispiel 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | Hintergrunddeckkraft 0–1; les- und schreibbar, aber die Ausgabe ändert sich nicht (Beispiel 1) |
| `**kwargs` | `Any` | — | zusätzliche Keyword-Parameter (in der Signatur aufgeführt) |

**Rückgabe**: keine (erzeugt eine Instanz). Jeder Parameter, der `None` ist, übernimmt automatisch den gleichnamigen Wert aus `config`.

Warum dieser Abschnitt kein Video hat: `Scene` speichert nur die **Klasse** `camera_class`, und der Renderer baut die Kamera mit einem argumentlosen Aufruf `camera_class()` — Konstruktorparameter kommen schlicht nicht durch (um sie zu übergeben, muss man `functools.partial(Camera, ...)` verwenden oder eine Unterklasse, die die Standardwerte überschreibt).

Und keiner dieser Parameter ist den Aufwand wert:

- die Parameter der Pixel-Pipeline, die RTM überhaupt nicht verwendet;
- die beiden hintergrundbezogenen — stattdessen die Property direkt ändern (Beispiel 1);
- `use_z_index` — das Ändern des Attributs zur Laufzeit funktioniert genauso gut (Beispiel 3).

### Camera.background_color / Camera.background_opacity (Properties)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | die Zuweisung baut den Hintergrund sofort neu auf; **akzeptiert** jede Farbzeichenkette oder Konstante (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **les- und schreibbar, aber das Ausgabebild ändert sich nicht** — das Video speichert nur RGB, ohne Alphakanal |

**Rückgabe**: der Getter liefert `ManimColor` / `float`; der Setter liefert nichts, und die Zuweisung wirkt sofort (man muss nicht auf die Animation des nächsten Frames warten).

#### Beispiel: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster "self" an das RTM-Fenster "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   # ein blaues Quadrat als Referenz
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   # Beschriftung oben
        self.add(sq, cap)   # fügt das Quadrat und die Beschriftung zur Szene hinzu
        win.play(FadeIn(sq), run_time=1.0)   # das Quadrat wird eingeblendet: hier noch der standardmäßig schwarze Hintergrund
        win.play(Wait(0.9))   # 0,5.5 s halten
        self.camera.background_color = "#1E3A5F"   # Hintergrundfarbe ändern: die Zuweisung wirkt sofort
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   # tauscht den Beschriftungstext gegen die Hintergrundfarbe aus
        win.play(Wait(1.5))   # 0,8 s halten, um den marineblauen Hintergrund zu sehen
        self.camera.background_opacity = 0.6   # Hintergrunddeckkraft ändern: les- und schreibbar
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   # Deckkraft zurücklesen: die Ausgabe ist eine opake MP4
        self.add(info)   # fügt den Messwert zur Szene hinzu
        win.play(Wait(1.6))   # 0,1.6 s halten: das Bild wird nicht transparent
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Zuerst wird ein blaues Quadrat eingeblendet; der Hintergrund ist dabei noch manims Standardschwarz.

Dann schaltet die einzige Zeile `self.camera.background_color = "#1E3A5F"` den Hintergrund auf Marineblau um — es muss keine Animation abgespielt werden; das Bild ändert sich in dem Moment, in dem die Zuweisung erfolgt, und im Video ist deutlich zu sehen, wie der Hintergrund die Farbe wechselt.

Danach wird `background_opacity = 0.6` geschrieben und der aktuelle Wert auf dem Bildschirm ausgegeben: Der Wert ist les- und schreibbar, aber die Ausgabe ist eine opake MP4 (nur RGB), das Bild in der zweiten Hälfte ändert sich also nicht.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> Hinweis:
>
> - die Hintergrundfarbe kann jederzeit geändert werden und wirkt sofort, ein „Farbwechsel-Übergang“ braucht also keine zusätzliche Animation.
> - `background_opacity` ist nur eine auf der Kamera gespeicherte Zahl und wird beim Videoexport verworfen — für einen durchscheinenden Effekt setzt man `fill_opacity` am mobject selbst und erwartet nicht, dass der Hintergrund transparent wird.
> - `MLWindow(w, h)` gibt genau die angeforderte Größe aus; eine gültige, aber ungetestete Kombination gibt eine Hinweiszeile aus, und eine Größe außerhalb der Grenzen löst `OutputFormatError` aus.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das zu testende Objekt; **akzeptiert** jedes mobject (seine Kinder werden nicht separat gezählt) |

**Rückgabe**: `bool`. Ein rein mathematischer Test gegen die Grenzen des Frames: Liegt das ganze Objekt außerhalb des Bildes, wird `False` zurückgegeben, und **schon ein winziger sichtbarer Rest zählt als `True`** (unter RTM folgt der Sucher dem aktuellen Frame: Standard 1920×1080 entspricht 14.222×8, `config.frame_width` ändert sich mit dem Seitenverhältnis von `MLWindow(w, h)`, Mittelpunkt `ORIGIN`; unter `MovingCamera` wird er aus deren `frame` berechnet).

#### Beispiel: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster "self" an das RTM-Fenster "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   # das Quadrat in der Bildmitte: innerhalb des Frames
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   # der weit entfernte Kreis: außerhalb des Frames
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   # Beschriftung oben
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   # erste Messwerte: Quadrat True, Kreis False
        self.add(near, far, cap, info)   # fügt die vier Objekte zur Szene hinzu
        win.play(FadeIn(near), run_time=1.0)   # das Quadrat wird eingeblendet
        win.play(Wait(1.0))   # 0,7.0 s halten
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   # schiebt das Quadrat aus dem Frame
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   # zweite Messwerte: das Quadrat wird False
        win.play(Wait(1.6))   # 0,1.6 s halten und abschließen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Es wird ein Quadrat in die Bildmitte und ein Kreis weit rechts außerhalb platziert (so weit, dass er völlig unsichtbar ist), und zunächst werden die Ergebnisse von `is_in_frame` als Satz auf den Bildschirm geschrieben — Quadrat `True`, Kreis `False`; dann wird das Quadrat aus dem Bild geschoben und nach der Animation erneut getestet, und der Messwert kippt auf `False`.

Der ganze Test ist eine reine geometrische Berechnung, die das Rendering nicht berührt, ein Aufruf liefert also jederzeit sofort ein Ergebnis; er wird oft für Logik wie „die Einstellung wechseln, wenn ein Objekt den Frame verlässt“ verwendet.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> Hinweis:
>
> - das Kriterium ist „schneidet es den Frame“, und ein halb aus dem Bild ragendes Objekt liefert weiterhin `True`; der bei `RIGHT * 10` platzierte und zur Szene hinzugefügte Kreis ist völlig unsichtbar, was genau dem Effekt von `False` entspricht — man muss nicht raten, ob etwas auf dem Bildschirm ist, man fragt einfach danach.
> - der Sucher einer einfachen `Camera` folgt dem aktuellen Frame (Standard 14.222×8, aktualisiert mit dem Seitenverhältnis von `MLWindow`); `frame_center` verschiebt auch den Testmittelpunkt (das Bild bewegt sich aber nicht, siehe Tabelle oben), daher lässt man `frame_center` im Zweifel besser unangetastet.

### Camera.use_z_index

**Was es tut**: ob nach `z_index` sortiert gezeichnet wird. Das Attribut ist les- und schreibbar (`True`/`False`), und eine Änderung wirkt im nächsten Frame.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **akzeptiert** `True` (sortiert nach `z_index`, größerer `z_index` wird oben gezeichnet) / `False` (gezeichnet in Hinzufüge-Reihenfolge, später Hinzugefügtes oben) |

**Rückgabe**: keine (eine gewöhnliche Attributzuweisung).

#### Beispiel: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster "self" an das RTM-Fenster "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   # das blaue Quadrat: zuerst zur Szene hinzugefügt
        a.z_index = 1   # hohe z-Ordnung: wird bei use_z_index=True oben gezeichnet
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   # das rote Quadrat: später zur Szene hinzugefügt
        b.z_index = 0   # niedrige z-Ordnung: nur bei reinem Zeichnen in Hinzufüge-Reihenfolge oben
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   # Beschriftung oben
        self.add(a, b, cap)   # fügt zuerst a, dann b zur Szene hinzu
        win.play(Wait(1.7))   # 1,0.0 s halten: Blau oben (sortiert nach z_index gezeichnet)
        self.camera.use_z_index = False   # z-Ordnung ausschalten: Wechsel auf Zeichnen in Hinzufüge-Reihenfolge
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   # tauscht den Beschriftungstext entsprechend aus
        win.play(Wait(1.7))   # 1,1.7 s halten: Rot oben (später Hinzugefügtes wird oben gezeichnet)
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Zwei halbtransparente Quadrate liegen versetzt übereinander; Blau wird zuerst hinzugefügt, hat aber `z_index=1`, Rot wird später hinzugefügt, hat aber `z_index=0`.

In der ersten Hälfte wird mit `use_z_index=True` (dem Standard) nach `z_index` sortiert gezeichnet, und in der Überlappung liegt Blau über Rot; mittendrin schaltet die einzige Zeile `self.camera.use_z_index = False` die z-Ordnung aus und wechselt sofort auf Zeichnen in Hinzufüge-Reihenfolge, wodurch die Überlappung zu Rot über Blau kippt.

Dasselbe Objektpaar an derselben Position; allein das Ändern dieses einen Booleans kehrt die gesamte Stapelreihenfolge um.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> Hinweis: Dies ist ein Laufzeitattribut, und die Kamera muss nicht neu gebaut werden — Konstruktorparameter kommen nicht in `Camera` hinein (siehe Anfang dieser Seite), man schreibt also einfach `self.camera.use_z_index = False`.
>
> Außerdem sehen beide Modi bei zwei Objekten mit demselben `z_index` exakt gleich aus (beide folgen der Hinzufüge-Reihenfolge); um einen Unterschied zu sehen, muss man den Objekten wie im Beispiel unterschiedliche `z_index`-Werte geben.

### Pixel-Lesen und manuelle Aufnahme (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: die aufzunehmenden Objekte |
| `mobject` | `Mobject` | — | `capture_mobject`: das aufzunehmende Objekt |
| `**kwargs` | `Any` | — | wird an `get_mobjects_to_display` weitergereicht, z. B. `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: bei `None` wird der aktuelle Frame genommen |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: nimmt ein (x,y)-Koordinatenpaar und liefert ein 4-elementiges RGBA-Float-Array |

**Rückgabe**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` liefern nichts; `get_image` liefert ein `PIL.Image.Image`.

**Kein Video**: Diese vier gehören zur API der Cairo-Pixel-Array-Pipeline — sie zeichnen das Bild in `camera.pixel_array` und lesen es zurück. RTM verwendet Vektor-Rendering mit Vulkan und geht nach dem Zeichnen direkt zum Fenster/Encoder, es gibt also überhaupt kein lesbares Pixel-Array, und diese Aufrufe können das Bild des aktuellen Frames nicht liefern.

Um „einen Frame zu greifen“, erzeugt man mit `fast_record_scene` einen Clip und extrahiert daraus mit ffmpeg einen Frame.

**Eine weitere Unterscheidung**: Das `background_image` der **Kamera** (ein Konstruktorparameter) ist unter RTM nicht angebunden (siehe Parametertabelle am Anfang dieser Seite); gemeint ist hier `Mobject.color_using_background_image`, also für **ein mobject** — RTM nimmt nur die Durchschnittsfarbe dieses Bildes als Konturfarbe des Objekts (`real_time_manim/background_color.py:1-40`), was nichts mit „einen Frame als Hintergrund greifen“ zu tun hat und auch keine Methode zum Frame-Greifen ist.

---

Siehe auch: [MovingCamera](02-MovingCamera-die-bewegliche-Kamera.md), [ThreeDCamera](03-ThreeDCamera-die-3D-Kamera.md), [MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md), [Scene basics](../Szenen/01-Grundlagen-der-Szene.md)
