# Richtungen und mathematische Konstanten

Die Konstanten liegen in `constants.py` und sind alle über `from manim import ...` verfügbar; die folgenden Tabellen decken alle 64 exportierten Namen ab. Richtungskonstanten sind `numpy.ndarray`s, du kannst sie also direkt addieren und mit Skalaren multiplizieren (`2 * UP + 3 * RIGHT`).

RTM verwendet das Konstantenmodul von manim direkt wieder; die Werte sind bit-identisch zum Upstream.

Beide Beispiele — Richtungskonstruktion und Kreisteilung — wurden in RTM gerendert; reine Wertkonstanten wie Größen, Qualität und Schriftstärken haben keine eigenständige visuelle Darstellung und sind in den Tabellen in der zweiten Hälfte der Seite gesammelt.

## Richtungs- und Achsenvektoren (14)

| Konstante | Wert | Bedeutung |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | Ursprung |
| `UP` | `[0, 1, 0]` | +Y eine Einheit |
| `DOWN` | `[0, -1, 0]` | −Y eine Einheit |
| `RIGHT` | `[1, 0, 0]` | +X eine Einheit |
| `LEFT` | `[-1, 0, 0]` | −X eine Einheit |
| `IN` | `[0, 0, -1]` | −Z eine Einheit (**in den Bildschirm hinein**) |
| `OUT` | `[0, 0, 1]` | +Z eine Einheit (**aus dem Bildschirm heraus**, die 3D-Standardachse) |
| `X_AXIS` | `[1, 0, 0]` | X-Basisvektor |
| `Y_AXIS` | `[0, 1, 0]` | Y-Basisvektor |
| `Z_AXIS` | `[0, 0, 1]` | Z-Basisvektor |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | Diagonale oben links |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | Diagonale oben rechts |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | Diagonale unten links |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | Diagonale unten rechts |

#### Beispiel: acht Richtungen und Diagonalkonstruktion

Ein Punkt markiert den Ursprung; die vier Hauptpfeile werden der Reihe nach rechts → oben → links → unten gezeichnet, dann blenden die vier Diagonale alle auf einmal ein; die Notiz am unteren Rand erklärt, wie Diagonalen gebildet werden und die Z-Achsen-Bedeutung von `IN` / `OUT`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #den Titel ausschreiben

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   #Ursprung ORIGIN
        win.play(FadeIn(origin), run_time=0.8)   #zuerst den Ursprung zeigen
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN + LEFT, buff=0.25)   #nudge down-left: all four arrows start here
        win.play(FadeIn(lab0), run_time=0.7)   #Ursprungsbeschriftung

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   #die vier Hauptrichtungen
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   #Pfeile der Reihe nach rechts → oben → links → unten zeichnen
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   #Richtungspfeil der Länge einer Einheit
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   #den Konstantennamen außerhalb des Pfeils schreiben
            win.play(Create(ar), run_time=1.0)   #den Pfeil zeichnen
            win.play(FadeIn(lb), run_time=0.7)   #dann seinen Namen hinzufügen

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   #die vier Diagonalrichtungen
        dgrp = VGroup()
        for nm, d in diags:   #Diagonale = Summe zweier Hauptrichtungen, alle auf einmal
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=1.0)   #die gesamte Gruppe der Diagonalpfeile blendet ein
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   #Notiz zur Bildung der Diagonalen und zur Z-Achse
        win.play(FadeIn(note), run_time=0.8)   #die Notiz blendet ein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Er setzt einen weißen Punkt in den Ursprung mit der Beschriftung "ORIGIN" und zeichnet dann jeweils einen doppelt so langen Pfeil rechts → oben → links → unten, mit dem Konstantennamen in passender Farbe außerhalb des Pfeils; die vier Diagonalen (`UR` / `UL` / `DL` / `DR`) werden gruppiert und blenden alle auf einmal ein, und die Notiz am unteren Rand erklärt "Diagonale = Summe zweier Hauptrichtungen" sowie dass `IN` / `OUT` entlang der Z-Achse verlaufen.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> Hinweis: Richtungskonstanten sind `numpy.ndarray`s **ohne** weitere Aliase außer `IN` / `OUT` — `IN = [0, 0, -1]` zeigt in den Bildschirm hinein, `OUT = [0, 0, 1]` aus ihm heraus; du kannst für eine Diagonale auch einfach `UP + RIGHT` schreiben, denn `UR` ist nur sein vorgefertigter Alias.

## Mathematische Konstanten `PI` / `TAU` / `DEGREES` und `compass_directions`

| Konstante | Wert | Bedeutung |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | Umfang/Radius (Bogenmaß bei einer vollen Umdrehung) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | Grad→Bogenmaß-Faktor: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` rotiert `start_vect` um `TAU / n` ` n ` mal und gibt `n` Richtungsvektoren zurück, die gleichmäßig um einen Kreis verteilt sind (`dot[0]` ist die Startrichtung); verwende es für Kompasse, Unterteilungen und Pfeile mit gleichen Winkeln.

#### Beispiel: Teilung eines Kreises in 8 und drei Bogenlängen

Die linke Hälfte verwendet `compass_directions(8, start_vect=RIGHT)`, um 8 gleichmäßig verteilte Richtungspunkte auf einem Hilfskreis zu platzieren (der 0. ist als Startrichtung markiert); die rechte Hälfte überlagert drei Bögen am selben Mittelpunkt — `TAU` (volle Umdrehung), `PI` (halbe Umdrehung) und `45 * DEGREES` (ein 45°-Bogen) — und listet die drei Werte darunter auf.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #ein RTM-Fenster erstellen
        win.scene = self   #das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #den Titel ausschreiben

        # —— linke Hälfte: compass_directions rotiert start_vect n mal ——
        c = [-3.6, -0.4, 0]   #Mittelpunkt der linken Figur
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   #Hilfskreis
        pts = compass_directions(8, start_vect=RIGHT)   #von rechts starten und jeweils um TAU/8 für 8 Richtungen rotieren
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   #Index 0 ist start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   #Titel der linken Figur
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   #der blaue Punkt ist die Startrichtung
        win.play(Create(ring), FadeIn(lab_l), run_time=1.0)   #Hilfskreis und Titel
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=1.0)   #8 gleichmäßig verteilte Richtungspunkte
        # —— rechte Hälfte: die drei mathematischen Konstanten TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   #Mittelpunkt der rechten Figur
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   #eine volle Umdrehung = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   #halbe Umdrehung = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   #45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   #drei Wertzeilen, gleiche Farben wie die drei Bögen
        vals.move_to([3.0, -2.4, 0])   #unter der rechten Figur platziert
        win.play(Create(full), run_time=1.3)   #zuerst die volle Umdrehung zeichnen
        win.play(Create(half), run_time=1.0)   #dann die halbe Umdrehung überlagern
        win.play(Create(wedge), run_time=0.8)   #schließlich den 45°-Bogen
        win.play(FadeIn(vals), run_time=1.0)   #die drei Wertzeilen blenden ein
        win.play(Wait(1.6))   #0,1.6 s warten
        win.close()   #das RTM-Fenster schließen
```

Was dieser Code tut: Auf der linken Seite wird ein Hilfskreis gezeichnet und `compass_directions(8, start_vect=RIGHT)` platziert 8 gleichmäßig verteilte Richtungspunkte, wobei der 0. bewusst blau gefärbt ist, um zu zeigen "er ist die Startrichtung".

Auf der rechten Seite werden drei Bögen unterschiedlicher Dicke am selben Mittelpunkt in der Reihenfolge "volle Umdrehung → halbe Umdrehung → 45°" gezeichnet, und drei gleichfarbige Wertzeilen darunter geben die tatsächlichen Größen von `TAU`, `PI` und `45 * DEGREES` an — um Grad in Bogenmaß umzurechnen, multiplizierst du einfach mit `DEGREES`.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> Hinweis:
>
> - `compass_directions` gibt **Richtungsvektoren** (Länge 1) zurück; um Punkte zu platzieren, multiplizierst du sie noch selbst mit einem Radius (im Beispiel `1.6 * p + c`); `clockwise=True` rotiert in die andere Richtung.
> - `Arc(angle=...)` erwartet **Bogenmaß** — schreibe `45 * DEGREES`, nicht `45`.

## Standardgrößen, Puffer und Timing (19)

| Konstante | Wert | Bedeutung | Konstante | Wert | Bedeutung |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | anfängliche Leinwandbreite (px, intern) | `START_Y` | `20` | anfängliche Leinwandhöhe (px, intern) |
| `DEFAULT_DOT_RADIUS` | `0.08` | Standardradius von `Dot` / `Dot3D` | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | kleinerer Standard-Punktradius |
| `DEFAULT_DASH_LENGTH` | `0.05` | Standardsegmentlänge von `DashedLine` | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | Standard-Pfeilspitzenlänge |
| `SMALL_BUFF` | `0.1` | kleinste Abstandseinheit | `MED_SMALL_BUFF` | `0.25` | kleine-mittlere Abstandseinheit |
| `MED_LARGE_BUFF` | `0.5` | mittelgroße Abstandseinheit | `LARGE_BUFF` | `1` | große Abstandseinheit |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | Standardabstand mobject→Frame-Rand | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | Standardabstand zwischen zwei mobjects |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | Standarddauer (s) für Animationen vom Typ `apply_points_function` | `DEFAULT_WAIT_TIME` | `1.0` | Standarddauer (s) von `self.wait()` |
| `DEFAULT_POINT_DENSITY_2D` | `25` | Abtastdichte 2D-Kurven | `DEFAULT_POINT_DENSITY_1D` | `10` | Abtastdichte 1D-Kurven |
| `DEFAULT_STROKE_WIDTH` | `4` | Standard-Konturbreite | `DEFAULT_FONT_SIZE` | `48` | Standardschriftgröße |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | Schriftpunkt → Skalierungsfaktor | | | |

## Renderqualität, Renderer und Sonstiges (10)

| Konstante | Wert/Typ | Bedeutung | Konstante | Wert/Typ | Bedeutung |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | Qualitätstabelle: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, no flag)` | `DEFAULT_QUALITY` | `"high_quality"` | Standardqualität (`-ql/-qm/-qh` überschreibt) |
| `EPILOG` | `str` | Text des Abspanns am Renderende | `CONTEXT_SETTINGS` | `cloup.Context.settings` | Anzeigeeinstellungen für CLI-Parametergruppierung/-beschränkungen |
| `SHIFT_VALUE` | `65505` | Tastatur-Shift-Keycode (für Keybinds) | `CTRL_VALUE` | `65507` | Tastatur-Ctrl-Keycode |
| `RESAMPLING_ALGORITHMS` | `dict` | Namenstabelle der Bildskalierungsalgorithmen: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (Standard 2D/Vektor) und `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"` konvertiert dorthin |
| `LineJointType` | `Enum` | Stil der Polylinien-Verbindungen: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (verwendet über `joint_type=`) | `CapStyleType` | `Enum` | Stil der Linienenden: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (verwendet über `cap_style=`) |

## Textstärke/-neigung (Pango-Konstanten; an `Text(weight=, slant=)` übergeben) (14)

| Konstante | Bedeutung | Konstante | Bedeutung |
| --- | --- | --- | --- |
| `NORMAL` | normal | `BOLD` | fett |
| `ITALIC` | kursiv (schrifteigen) | `THIN` | extra dünn (100) |
| `OBLIQUE` | schräg gestellt | `ULTRALIGHT` | ultraleicht (200) |
| `MEDIUM` | mittel (500) | `LIGHT` | leicht (300) |
| `SEMIBOLD` | halbfett (600) | `SEMILIGHT` | halbleicht (250) |
| `ULTRABOLD` | ultrafett (800) | `BOOK` | Buchkörperstärke (400) |
| `HEAVY` | schwer (900) | `ULTRAHEAVY` | ultraschwer (950) |

## CLI-Nachrichtenkonstanten (4)

| Konstante | Bedeutung | Konstante | Bedeutung |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — Hinweis bei fehlgeschlagener Szenensuche | `CHOOSE_NUMBER_MESSAGE` | Hinweis bei interaktiver Auswahl einer Szene/eines Parameters |
| `INVALID_NUMBER_MESSAGE` | Hinweis bei ungültiger Szenennummer | `NO_SCENE_MESSAGE` | Hinweis, wenn das Skript keine Szenen enthält |

Nicht demonstriert: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` und die anderen 47 reinen Wert- oder reinen Textkonstanten — sie sind alle Standardwerte und Hinweise, die auf dem Bildschirm nur "beiläufig verwendet" werden können und allein keinen Unterschied zeigen können; die Werte stammen aus derselben manim-Quelle und RTM verwendet sie bitgenau wieder, daher sind sie in den obigen Tabellen gesammelt. Die sichtbaren Teile der Richtungs- und mathematischen Konstanten werden bereits durch die beiden Beispiele abgedeckt.

---

Siehe auch: [Rate Functions](02-Rate-Funktionen.md) | [Vector and Geometry Utilities](04-Vektor-und-Geometrie-Hilfsfunktionen-1-space_ops.md)
