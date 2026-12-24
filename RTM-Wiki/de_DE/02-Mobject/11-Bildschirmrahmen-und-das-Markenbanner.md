# Bildschirmrahmen

Layout-Mock-up-Rechtecke — die niederfrequenten visuellen Objekte in `frame.py`.

## Parameter

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | Seitenverhältnis |
| `height` | `float` | `4` | Höhe |
| `**kwargs` | `Any` | — | wird an `Rectangle` durchgereicht (`color=`, `fill_opacity=`, …) |

> **Rückgabe**: ein neues `ScreenRectangle` (erbt alle Methoden von `Rectangle`). Ein Rechteck, das auf ein „Bildschirmverhältnis“ gebaut ist, üblicherweise für „einen Bildschirm / einen Layout-Bereich“ steht und mit `arrange`, `to_edge` angeordnet wird. **Zusätzliche Lese-/Schreib-Eigenschaft `aspect_ratio`**: Eine Zuweisung ruft automatisch `stretch_to_fit_width` auf und ändert das Verhältnis, ohne die Höhe zu ändern.

#### Beispiel: ein 16:9-Mock-up-Bildschirm und `aspect_ratio`

Zwei 16:9-Bildschirm-Rechtecke nebeneinander; wenn man bei dem rechten `aspect_ratio` auf 1.0 setzt, bleibt die Höhe erhalten und die Breite schrumpft auf die Höhe.

```python
from real_time_manim import (
    Scene, Square, Text, ScreenRectangle, FullScreenRectangle,
    BLUE, GREEN, WHITE, BLACK, UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # ein im 16:9-Format erzeugter Mock-up-Bildschirm
        s1.shift(LEFT * 3.4)   # nach links setzen
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # ein Vergleichsobjekt rechts
        self.add(s1, s2)   # zur Szene hinzufügen
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=1.0)   # einblenden
        s2.aspect_ratio = 1.0   # zusätzliche Lese-/Schreib-Eigenschaft: wird zum Quadrat, Höhe unverändert (wirkt sofort)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(1.6))   # pausieren, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zwei Bildschirm-Rechtecke mit Höhe 2,6 blenden nebeneinander ein — das Breiten-Höhen-Verhältnis von `s1` ist 4,62 : 2,6 = 16 : 9 (in der Konsole nachprüfbar).

Dann sorgt die direkte Zuweisung `s2.aspect_ratio = 1.0` dafür, dass der Setter `stretch_to_fit_width` die Breite auf 2,6 verkleinert, während die **Höhe gleich bleibt**, sodass der grüne Bildschirm zum Quadrat wird. Dies ist der Grundbaustein für „Layout nach Bildschirmverhältnis“.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> Hinweis: Die Zuweisung von `aspect_ratio` erfolgt **sofort** (für einen Übergang schreiben Sie `animate.set(aspect_ratio=...)`); sie ändert nur die Breite und berührt `height` nie.
>
> Das Mock-up-Rechteck ist eine Fläche in **Weltkoordinaten**; erwarten Sie nicht, dass es der Kameraskalierung automatisch folgt (siehe den Hinweis zum Einrasten an den Rändern in [02 Positionierung](02-Positionierung.md)).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | wird an `ScreenRectangle` durchgereicht (z. B. `fill_opacity=`, `color=`) |

> **Rückgabe**: ein neues `FullScreenRectangle`. Ein Rechteck, das den gesamten Bildschirm abdeckt (seine Höhe stammt aus `config.frame_height`), häufig als Maske oder abgedunkelter Hintergrund verwendet: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### Beispiel: eine bildschirmfüllende Abdunkelungsmaske

Eine halbtransparente schwarze Maske wird über eine Szene aus weißem Text und einem Quadrat gelegt und dunkelt alles ab; `remove` entfernt die Maske und stellt den ursprünglichen Zustand wieder her.

```python
from real_time_manim import (
    Scene, Square, Text, ScreenRectangle, FullScreenRectangle,
    BLUE, GREEN, WHITE, BLACK, UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene "self" an das RTM-Fenster "win" binden
        txt = Text("SCENE", font_size=48, color=WHITE)   # weißer Text
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # blaues Quadrat
        self.add(txt, sq)   # zur Szene hinzufügen
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.9)   # den Inhalt einblenden
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # eine den gesamten Bildschirm abdeckende Abdunkelungsmaske
        self.add(mask)   # zur Szene hinzufügen
        win.play(FadeIn(mask), run_time=1.0)   # die Maske blendet ein: der gesamte Bildschirm wird abgedunkelt
        win.play(Wait(0.9))   # pausieren, um den Maskeneffekt zu sehen
        self.remove(mask)   # die Maske entfernen
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst blenden der weiße Text und das blaue Quadrat ein, dann blendet ein `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` ein — es deckt automatisch den gesamten Bildschirm ab (keine Größenberechnung nötig) und dunkelt alles auf 30 % Helligkeit ab.

Nach einer Pause von 0,9 Sekunden, um den Effekt zu sehen, entfernt `self.remove(mask)` die Maske und stellt das Original wieder her (dann wird 1,6 Sekunden gewartet, um das wiederhergestellte Bild zu zeigen). Dies ist der Standardweg für ein „Abdunkeln für einen Übergang“.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Hinweis: Die Maske wird auf die **Frame-Größe** (`frame_height`/`frame_width`) gebaut, anders als bei `ScreenRectangle`; `remove` entfernt sie sofort, daher sollten Sie zum Ausblenden ihre `fill_opacity` animieren.
>
> Wenn Sie mehrere Masken übereinander `add`en, wird die zuletzt hinzugefügte obenauf gezeichnet.

---

Siehe auch: [Sonstige APIs](11b-Der-Rest-der-API-selten-genutzt-aber-öffentlich.md) | [animate-Syntax](07-Die-.animate-Syntax.md)
