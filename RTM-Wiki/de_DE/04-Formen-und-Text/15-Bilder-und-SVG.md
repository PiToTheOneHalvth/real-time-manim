# Bilder und SVG

Die Einstiegsklassen, um Bitmap-Fotos und SVG-Vektordateien in eine Szene zu bringen. Ein Beispiel pro Klasse, und jedes Beispiel ändert jeden der **befüllbaren Parameter** dieser Klasse einmal (`ImageMobjectFromCamera` und `VMobjectFromSVGPath` wurden früher „nicht separat gefilmt“ und sind nun hinzugefügt).

> **Drei einfache Stolperfallen (alle in den Beispielen verifiziert, auf beiden Engines identisch)**
> 1. Der Klassenname ist **`ImageMobject`** (kleingeschriebenes `m`), nicht das `ImageMObject` älterer Dokumentationen; `real_time_manim` exportiert `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` und `Camera` auf der obersten Ebene; `AbstractImageMobject` ist **nicht** auf der obersten Ebene und muss aus `manim.mobject.types.image_mobject` importiert werden (normalerweise konstruiert man es nicht direkt).
> 2. `SVGMobject(..., svg_default={...})` ist die **vollständige** Standardstiltabelle: jeder Schlüssel muss vorhanden sein (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), und ein fehlender Schlüssel ergibt `KeyError: 'color'`.
> 3. `VMobjectFromSVGPath(path_obj, ...)` erwartet einen **bereits geparsten `svgelements.Path`** (`se.Path("M 0 0 L 2 0 L 2 2 Z")`); wird direkt ein `d`-String übergeben, wird `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` ausgelöst — das in der alten Tabelle dieser Seite angegebene `str` ist falsch.

## Parameter

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | erforderlich | Bildpfad (png/jpg…) oder ein Pixel-Array; das Beispiel verwendet `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` |
| `scale_to_resolution` | `int` | `1080` | die Zielauflösungshöhe, auf die das Bild skaliert wird; auf `120` mit `NEAREST` gesetzt, pixeliert es deutlich |
| `invert` | `bool` | `False` | Farbinvertierung (üblich bei Scans/Bildern mit dunklem Hintergrund) |
| `image_mode` | `str` | `'RGBA'` | Pixelmodus (`'RGBA'` mit Alphakanal, `'RGB'` ohne) |

Methoden: `set_opacity(alpha)`, `get_pixel_array()` (gibt ein `(H, W, 4)`-`uint8`-Array zurück), `set_resampling_algorithm(algorithm)`.

#### Beispiel: Standard / niedrige Auflösung + NEAREST / `invert` / `set_opacity` + `image_mode` / Auslesen des Pixel-Arrays

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben
        photo = os.path.join(ASSETS, "demo_photo.png")   # der Parameter "filename_or_array": der Bildpfad

        # —— Standard: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution heruntergesetzt + NEAREST-Resampling: Pixelierung ——
        b = ImageMobject(photo, scale_to_resolution=120)   # der Parameter "scale_to_resolution"
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # die Methode "set_resampling_algorithm"
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: die Farben invertieren ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: halbtransparent über ein anderes legen ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # die Methode "set_opacity(alpha)"
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: die Form des Pixel-Arrays als Messwert ausgeben ——
        arr = d.get_pixel_array()   # die Methode "get_pixel_array()"
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 2: ImageMobjectFromCamera —— das Kamerabild als Bild verwenden
```

Was dieser Code tut: dieselbe Datei wird fünfmal gerendert.

- Das erste verwendet den Standard (`scale_to_resolution=1080`).
- Das zweite drückt die Auflösung auf 120 herunter und stellt den Resampling-Algorithmus auf `NEAREST` um, was beim Vergrößern wie Mosaikfliesen aussieht.
- Das dritte ist `invert=True` und kehrt alle Farben um.
- Das vierte ist `image_mode='RGB'` mit `set_opacity(0.5)`, halbtransparent über eine weitere Kopie desselben Bildes gelegt, sodass das darunterliegende durchscheint.
- Schließlich werden Form und dtype von `get_pixel_array()` als Messwerte ausgegeben.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> Hinweis: `scale_to_resolution` entscheidet, „wie stark die Pixel beim Laden reduziert werden“, während die Größe, in der das Bild auf dem Bildschirm erscheint, durch `.scale()`/`.set(height=…)` bestimmt wird; das Mosaik ist nur sichtbar, wenn beide klein sind, daher setzt das Beispiel beide Richtungen bewusst herunter.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `camera` | `Camera` | erforderlich | die Quellkamera; in einer Szene ist es `self.camera`, und Sie müssen zuerst `capture_mobject(...)` aufrufen, um das Bild in `pixel_array` aufzunehmen, bevor Inhalt vorhanden ist |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | der Standardstil des äußeren Rahmens; das Beispiel verwendet einen dicken gelben Rahmen `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

Methoden: `add_display_frame(**kwargs)` (den äußeren Rahmen nachträglich hinzufügen/ändern; die kwargs überschreiben `default_display_frame_config`), `get_pixel_array()`.

#### Beispiel: `capture_mobject` + der Rahmen des Konstruktors + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— zuerst einige Objekte in die Szene legen, dann mit der Kamera „fotografieren“ ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # diese drei Objekte in das Pixel-Array der Kamera zeichnen

        # —— default_display_frame_config: den Rahmenstil bei der Konstruktion festlegen ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # die Parameter "camera / default_display_frame_config"
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # der Rahmen ist ein dicker gelber

        # —— add_display_frame: den Rahmen nachträglich hinzufügen (kann den Stil überschreiben) ——
        img2 = ImageMobjectFromCamera(self.camera)   # der Parameter "camera"
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # die Methode "add_display_frame(**kwargs)"
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 3: AbstractImageMobject —— die drei Methoden des Pixel-Arrays ===
```

Was dieser Code tut: Er platziert zuerst drei Objekte in der Szene (ein Quadrat, ein Dreieck, einen Punkt) und verwendet `self.camera.capture_mobject(...)`, um sie mit der Kamera zu „fotografieren“. Dann wird dasselbe Kamerabild zu zwei Bildobjekten gemacht — das linke erhält bei der Konstruktion einen dicken gelben Rahmen (`default_display_frame_config`), und beim rechten wird der Standardrahmen verwendet und anschließend durch `add_display_frame(stroke_color=TEAL, buff=0.1)` nachträglich in einen türkisfarbenen Rahmen geändert.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> Hinweis: Es wird das `pixel_array` der Kamera zu diesem **Moment** aufgenommen, daher lautet die Reihenfolge „Objekte platzieren → `capture_mobject` → dann das Bildobjekt konstruieren“; eine spätere Änderung der Szene wird nicht in dieses Bild zurückgeschrieben (es ist eine statische Momentaufnahme).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | erforderlich | Zielauflösungshöhe (die konkrete Klasse `ImageMobject` trägt `1080` für Sie ein) |
| `pixel_array_dtype` | `str` | `'uint8'` | Pixel-Array-Typ; das Beispiel schreibt `"uint8"` und gibt ihn als Messwert aus |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | der beim Skalieren verwendete Resampling-Algorithmus; das Beispiel vergleicht `Image.Resampling.BICUBIC` mit `NEAREST` |

**Nicht direkt konstruieren** (es ist eine abstrakte Basisklasse und wird auch nicht auf der obersten Ebene exportiert): Wenn Pixel-Array und Resampling relevant sind, verwenden Sie ihre Methoden — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### Beispiel: `NEAREST` + `set_color` + ein `BICUBIC`-Vergleich

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— eine abstrakte Basisklasse wird nicht direkt konstruiert: eine konkrete Instanz nehmen und ihre Methoden verwenden ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # die Parameter "scale_to_resolution / pixel_array_dtype"
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # die Methode "set_resampling_algorithm"
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # die Methode "get_pixel_array()"
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: das Ganze einfärben ——
        img.set_color(RED)   # die Methode "set_color(color)"
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— dasselbe Bild mit einem anderen Resampling-Algorithmus (BICUBIC): glattere Kanten ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # der Parameter "resampling_algorithm"
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 4: SVGMobject —— Vektordateien ===============================
```

Was dieser Code tut: Er verwendet eine `ImageMobject`-Instanz, um die Schnittstelle der Basisklasse zu demonstrieren.

- Zuerst werden `scale_to_resolution=200` und `pixel_array_dtype="uint8"` angegeben, mit `NEAREST`-Resampling, und dtype/shape von `get_pixel_array()` einmal ausgelesen und darunter ausgegeben.
- Dann färbt `set_color(RED)` das gesamte Bild ein.
- Rechts wird dasselbe Bild platziert, jedoch mit `resampling_algorithm=BICUBIC`, und seine Kanten sind glatter als die des linken.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> Hinweis: `set_color()` legt „eine Farbschicht“ über das gesamte Bild (eine Multiplikation), es ist kein Ersetzen der Farbpalette; für Ein-/Ausblenden ist `set_opacity()` natürlicher.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | SVG-Dateipfad (das Beispiel verwendet `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg`) |
| `should_center` | `bool` | `True` | ob die Form zum Ursprung verschoben und zentriert wird; `False` behält den Koordinatenursprung aus der Datei bei |
| `height` | `float \| None` | `2` | die Höhe nach dem Laden (das Beispiel verwendet `1.1`, `1.5`) |
| `width` | `float \| None` | `None` | nach Breite skalieren (eines von `height` und `width` wählen; das Beispiel verwendet `2.2`) |
| `color` | `ManimColor \| None` | `None` | eine einzige Farbe für alles (sowohl Füllung als auch Kontur ändern sich); das Beispiel verwendet `WHITE` |
| `opacity` | `float \| None` | `None` | Gesamtdeckkraft; das Beispiel verwendet `0.6` |
| `fill_color` | `ManimColor \| None` | `None` | Füllfarbe; das Beispiel verwendet `TEAL` |
| `fill_opacity` | `float \| None` | `None` | Fülldeckkraft; das Beispiel verwendet `0.8` |
| `stroke_color` | `ManimColor \| None` | `None` | Konturfarbe; das Beispiel verwendet `ORANGE` |
| `stroke_opacity` | `float \| None` | `None` | Konturdeckkraft; das Beispiel verwendet `1.0` |
| `stroke_width` | `float \| None` | `None` | Konturbreite; das Beispiel verwendet `8` |
| `svg_default` | `dict \| None` | `None` | die **vollständige** Standardstiltabelle (jeder Schlüssel muss vorhanden sein, sonst `KeyError: 'color'`); üblicherweise sind die obigen `fill_*`/`stroke_*`-Parameter einfacher |
| `path_string_config` | `dict \| None` | `None` | die Konfiguration, die an das Parsen jedes Pfads übergeben wird (z. B. `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | den Parse-Cache für dieselbe Datei wiederverwenden; ausschalten, wenn Zeichnungen verglichen werden |

Gibt ein `SVGMobject` zurück (seine Unterobjekte sind die einzelnen Pfade, von denen jeder neu eingefärbt/animiert werden kann); `Text` selbst ist eine Unterklasse davon.

#### Beispiel: Standard / `height` + `color` / `width` / `should_center` / das Füll- und Kontur-Set / `svg_default` / Pfad für Pfad neu einfärben

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # der Parameter "file_name"

        # —— Standard: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: nur die Höhe ändern und die Farbe vereinheitlichen ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # die Parameter "height / color"
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: nach Breite skalieren (eines von height und width wählen) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # der Parameter "width"
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: nicht mehr zentriert (der Ursprung bleibt beim Ursprung der Datei) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # der Parameter "should_center"
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— das Füll-/Kontur-Set + opacity ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # die Parameter "opacity / fill_* / stroke_* / use_svg_cache"
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: die Standardstile in der Datei überschreiben ——
        # svg_default ist die **vollständige** Standardstiltabelle (jeder Schlüssel muss vorhanden sein; fehlt einer, gibt es einen KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # die Parameter "svg_default / path_string_config"
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— die Unterobjekte sind die einzelnen Pfade: sie können einzeln neu eingefärbt werden ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # der erste Pfad (der Stern)
        i7[1].set_color(GREEN)   # der zweite Pfad (der Kreis)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen


# ===== Beispiel 5: VMobjectFromSVGPath —— Pfaddaten zur Hand =================
```

Was dieser Code tut: sieben Durchläufe desselben Symbols.

- Standard: Höhe 2, zentriert.
- `height=1.1` plus `color=WHITE`.
- `width=2.2`.
- `should_center=False`: Man sieht, dass es nicht zum Ursprung zurückverschoben wird.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` gemeinsam angegeben, mit `use_svg_cache=False`.
- `svg_default` erhält eine vollständige Stiltabelle (rote Füllung, gelbe Kontur), zusammen mit `path_string_config`.
- Schließlich werden `i7[0]` (der Stern) und `i7[1]` (der Kreis) violett und grün eingefärbt, was belegt, dass die Unterobjekte die einzelnen Pfade sind.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> Hinweis: `color` überschreibt sowohl Füllung als auch Kontur; wenn Füllung und Kontur unterschiedliche Farben haben sollen, `color` nicht verwenden, sondern `fill_color` + `stroke_color`; sobald `svg_default` angegeben ist, **ersetzt** es den gesamten Satz an Standardstilen (es wird nicht zusammengeführt), weshalb das Beispiel alle sieben Schlüssel schreibt.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | erforderlich | ein **bereits geparstes** Pfadobjekt: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; wird ein `str` übergeben, wird `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` ausgelöst |
| `long_lines` | `bool` | `False` | wie lange gerade Segmente aufgeteilt werden (das Beispiel vergleicht mit `True`) |
| `should_subdivide_sharp_curves` | `bool` | `False` | an scharfen Ecken unterteilen (das Beispiel verwendet `True`) |
| `should_remove_null_curves` | `bool` | `False` | Segmente mit Länge null entfernen (das Beispiel verwendet `True`; zwei doppelte Punkte werden absichtlich in den Pfad eingefügt) |

Jedes Glyphen-Blatt von `Text` / `MathTex` ist ein Objekt dieser Art (es wird also tatsächlich die ganze Zeit routinemäßig gerendert); Sie müssen nur dann selbst eines konstruieren, wenn Ihnen nur die `d`-Daten vorliegen und keine SVG-Datei.

#### Beispiel: ein Dreieck / `long_lines` / die drei Schalter / ein aus einer SVG-Datei kopiertes `d`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=0.9)   # den Titel schreiben

        # —— path_obj muss ein bereits geparster svgelements.Path sein (direktes Übergeben eines Strings löst einen Fehler aus) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # der Parameter "path_obj"
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: wie lange gerade Segmente aufgeteilt werden ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # der Parameter "long_lines"
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: an scharfen Ecken unterteilen ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # der Parameter "should_subdivide_sharp_curves"
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: Segmente mit Länge null verwerfen ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # der Parameter "should_remove_null_curves"
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— ein aus einer SVG-Datei kopiertes d kann genauso verwendet werden ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # anhalten, um das Ergebnis zu sehen
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Vier `d`-Strings werden an `se.Path(...)` zum Parsen übergeben und dann an `VMobjectFromSVGPath` weitergereicht.

- Dreieck: die grundlegendste Verwendung.
- Ein Pfad mit einer Kurve: zusammen mit `long_lines=True`.
- Quadrat: zusammen mit `should_subdivide_sharp_curves=True`.
- Ein Pfad mit doppelten Punkten: zusammen mit `should_remove_null_curves=True`.

Schließlich wird das `d` des Sterns aus `demo_icon.svg` kopiert und genauso gezeichnet.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> Hinweis: Die Kommentare zu den drei Schaltern `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` sagen „nur unter dem OpenGL-Renderer wirksam“ — auf Nicht-OpenGL-Pfaden löst das Übergeben dieser Schalter **keinen** Fehler aus, die Form ändert sich einfach nicht, und das Beispiel zeichnet sie alle zum einfachen Vergleich.

---

Siehe auch: [Text](08-Text.md) · [Klammern](16-Klammer-Annotationen.md) · [Container und Gruppierung](06-Container-VGroup-und-Gruppierung.md)
