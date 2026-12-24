# Stil und Farbe (Mobject-Ebene)

Die Stil-Einstiegspunkte, die `Mobject` selbst bereitstellt; `set_fill` / `set_stroke` / `set_opacity` sind auf `VMobject` definiert, siehe [04 Formen und Text](../04-Formen-und-Text/07-VMobject-Stile-1-Füllung-Kontur-und-Stil-des-gesamten-Objekts.md). Alle unten aufgeführten Methoden geben `self` zurück.

## Parameter

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | Farbstring / `ManimColor` | `PURE_YELLOW` | **Sie können übergeben** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | beliebig | `None` | existiert nur in der Signatur der `Mobject`-Basisklasse; `VMobject.set_color` **hat keinen solchen Parameter**, daher löst die Übergabe an ein Vektorobjekt direkt `TypeError` aus |
| `family` | `bool` | `True` | `False` ändert nur die eigenen Attribute und rekursiert **nicht** in Submobjects |

> **Rückgabe:** self. Standardmäßig rekursiert es in alle Submobjects; `color=` aktualisiert auch `self.color` (das spätere `to_original_color` nutzt dies zum Zurücksetzen).

#### Beispiel: `family` von `set_color`

Ein kleines gelbes Quadrat (ein Submobject), eingebettet in ein großes blaues Quadrat: `set_color(ORANGE)` ändert standardmäßig die ganze Gruppe inklusive Submobjects; `set_color(GREEN, family=False)` ändert nur die eigenen Attribute der Gruppe — das Submobject bleibt orange (die Gruppe selbst wird nicht gezeichnet, daher ändert sich das Bild nicht).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   # blaues Quadrat
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   # kleines gelbes Quadrat
        g = Group(sq, kid)   # fügt das kleine Quadrat als Submobject in die Gruppe ein
        self.add(g)   # zur Szene hinzufügen
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   # Standard family=True: die ganze Gruppe inklusive Submobjects ändern
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   # family=False: nur die eigenen Attribute der Gruppe ändern
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   # das Submobject bleibt orange: family=False wird nicht nach unten weitergegeben
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Bei „großes Quadrat um kleines Quadrat“ verwendet das erste `set_color(ORANGE)` das Standard-`family=True`, und die ganze Gruppe wird von Blau zu Orange (auch das kleine Quadrat); das zweite `set_color(GREEN, family=False)` setzt nur das eigene Farbattribut der `Group` auf Grün — aber der Container selbst wird nicht gezeichnet, daher bewegt sich auf dem Bildschirm kein Quadrat, und die Konsole gibt `sq = #FF862F | kid = #FF862F` aus. Das belegt, dass das Submobject orange geblieben ist und die Änderung mit `family=False` nicht nach unten durchgereicht wurde.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> **Hinweis:** Der Parameter `alpha` existiert nur in der Signatur der `Mobject`-Basisklasse, `VMobject.set_color` **hat keinen** — `set_color(RED, alpha=0.5)` an ein Quadrat löst direkt `TypeError` aus (getestet mit 0.21). Um die Deckkraft zu ändern, verwenden Sie `set_fill(opacity=...)` / `fade_to`. `family=False` auf einen Container (`Group`) anzuwenden, bewirkt praktisch gar nichts — geändert wird etwas, das nicht Teil der Zeichnung ist.

### set_color_by_gradient / set_submobject_colors_by_gradient / radiale Gradienten

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*colors` | Farben | — | die Endfarben des linearen Gradienten, mindestens 1, meist 2–3 |
| `center` | Punkt oder `None` | `None` | das Zentrum des Gradienten; `None` verwendet das eigene Zentrum (nur radial) |
| `radius` | `float` | `1` | die Entfernung, bei der die äußere Farbe erreicht wird (nur radial) |
| `inner_color` / `outer_color` | Farben | `WHITE` / `BLACK` | die innere / äußere Farbe des radialen Gradienten |

> **Rückgabe:** self. Beide `set_*`-Varianten verteilen Volltonfarben unter den **Nachfahren mit Scheitelpunkten**, nach Reihenfolge oder Entfernung — die Farbe ist **pro Objekt**, kein echter Gradient innerhalb einer einzelnen Form. `set_color_by_gradient` ruft intern `set_submobject_colors_by_gradient` auf; ebenso bei den beiden radialen Methoden.

#### Beispiel: lineare und radiale Gradienten

Vier Reihen kleiner Formen, jeweils eine Methode: linearer Gradient (Blau→Rot, Grün→Violett) und radialer Gradient (innen Weiß / außen Blau, innen Gelb / außen Rot) — jede Reihe bezieht ihre Farben aus der Reihenfolge der Submobjects oder aus deren Entfernung vom Zentrum.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # eine Reihe aus vier Quadraten
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   # zur Szene hinzufügen
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   # Gradient über die Gruppe: die vier Quadrate nehmen der Reihe nach die Zwischenfarben an
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # zweite Reihe
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   # zur Szene hinzufügen
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   # die Submobjects direkt nacheinander einfärben (eine äquivalente Implementierung)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # dritte Reihe: Kreise unterschiedlicher Größe
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   # zur Szene hinzufügen
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   # radial: Farben werden nach der Entfernung vom Zentrum gewählt
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # vierte Reihe
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   # zur Szene hinzufügen
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   # wie oben
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Vier Reihen kleiner Formen demonstrieren das Gradient-Quartett. Die erste Reihe aus vier Quadraten nimmt mit `set_color_by_gradient(BLUE, RED)` von links nach rechts die Zwischenfarben von Blau nach Rot an (gemessen `#58C4DD → #8EA3AF → #C58282 → #FC6255`); die zweite Reihe nutzt `set_submobject_colors_by_gradient` für genau dasselbe Ergebnis — Erstere ruft intern Letztere auf. Die dritte Reihe aus drei unterschiedlich großen Kreisen nutzt `set_colors_by_radial_gradient` und nimmt Farben zwischen innen Weiß und außen Blau nach der **Entfernung jedes Submobjects vom Zentrum** (der mittlere Kreis ist am weißesten); die vierte Reihe ist die passende `set_submobject_colors_by_radial_gradient`-Version, innen Gelb und außen Rot.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> **Hinweis:** Dies verteilt Volltonfarben **pro Submobject**, nicht als echten Gradient innerhalb einer einzelnen Form — bei nur einem Submobject in der Gruppe sieht man eine einzige Volltonfarbe. Um einen Gradienten **innerhalb einer Form** zu erzeugen, nutzen Sie etwas jenseits von `set_fill(color1, opacity).set_style(...)` (die Pro-Scheitelpunkt-Farben eines `VMobject`) oder wechseln zu einer Textur-/Musterfüllung; die `Mobject`-Ebene bietet nichts davon. `radius` / `center` sind nur bei den radialen Versionen relevant.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | Farbe | — | Zielfarbe (nur `fade_to`) |
| `alpha` | `float` | — | Mischverhältnis 0–1 (nur `fade_to`) |
| `darkness` | `float` | `0.5` | wie viel dunkler / schwächer (nur `fade`) |
| `family` | `bool` | `True` | ob in Submobjects rekursiert werden soll |

> **Rückgabe:** self. `fade_to` mischt die Farbe im Verhältnis `alpha` in Richtung Ziel (`alpha=0.7` = sieben Zehntel der neuen Farbe); die eigentliche Logik von `fade` liegt in `VMobject.fade` — **sie ändert die Deckkraft, nicht die Farbe** — und funktioniert bei Vektorobjekten, aber nicht bei einem nackten `Mobject`.

#### Beispiel: Mischen mit `fade_to` und Ausblenden mit `fade`

Zwei blaue Quadrate: Das linke wird durch `fade_to(RED, 0.7)` in Richtung Rot gemischt; das rechte wird durch `fade(darkness=0.6)` ausgeblendet (`get_color` ist weiterhin blau).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   # links: Farben mischen
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   # rechts: ausblenden
        self.add(f1, f2)   # zur Szene hinzufügen
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   # zu 70 % in Richtung Rot mischen
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   # das Vektorobjekt um 60 % ausblenden
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   # durch Auslesen der Farben prüfen
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zwei identische blaue Quadrate, jeweils eine Methode. Das linke wird durch `fade_to(RED, 0.7)` zu 70 % in Richtung Rot gemischt und gibt `#CA7F7D` aus (etwa sieben Teile Rot, drei Teile Blau); das rechte wird durch `fade(darkness=0.6)` sichtbar ausgeblendet, aber `get_color` liest weiterhin **Blau** `#58C4DD` — weil `VMobject.fade` den Deckkraftkanal anpasst und das Farbattribut unverändert lässt.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> **Hinweis:** `fade_to` ändert die Farbe, während `fade` die Deckkraft ändert — sie sind nicht symmetrisch, verwechseln Sie sie also nicht; für eine Ausblendanimation verwenden Sie direkt `FadeOut`. Je größer `darkness`, desto schwächer (`1.0` = vollständig verschwunden); bei einem nackten `Mobject` ohne Begriff von Füll-/Konturfarbe ist `fade` wirkungslos.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | das Referenzobjekt (nur `match_color`) |

> **Rückgabe:** `get_color` gibt eine `ManimColor` zurück, die beiden anderen geben self zurück. `match_color` setzt sowohl `self.color` als auch die Farbe auf die des Referenzobjekts (**das alte `self.color` wird ebenfalls überschrieben**); `to_original_color` schiebt `self.color` wieder über die ganze Familie nach unten — sein eigentlicher Nutzen ist das Löschen der **Pro-Submobject**-Farben von Objekten wie `Text`.

#### Beispiel: Submobject-Farben lesen, kopieren und löschen

Ein rotes Quadrat übernimmt mit `match_color` die Farbe des grünen Quadrats; bei einem weißen Text sind nur die ersten beiden Buchstaben rot eingefärbt, und `to_original_color()` löscht die individuellen Farben der Glyphen auf einen Schlag.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   # rotes Quadrat
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   # grünes Quadrat
        self.add(a, b)   # zur Szene hinzufügen
        print("a =", a.get_color())   # die aktuelle Farbe lesen
        win.play(a.animate.match_color(b), run_time=1.2)   # die Farbe von a auf die von b setzen
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   # weißer Text: die Glyphen können einzeln eingefärbt werden
        w[0:2].set_color(RED)   # nur die ersten beiden Buchstaben rot einfärben
        self.add(w)   # zur Szene hinzufügen
        win.play(FadeIn(w), run_time=0.9)   # den Text einblenden
        win.play(Wait(1.0))   # sehen, dass die ersten beiden Buchstaben rot sind
        w.to_original_color()   # auf self.color zurücksetzen: die individuellen Farben der Glyphen werden gelöscht
        print("after reset w =", w.get_color())   # das Attribut gibt Schwarz aus (die Farbe von Text ist standardmäßig Schwarz)
        win.play(Wait(1.6))   # sehen, dass alle Glyphen wiederhergestellt sind
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: In der oberen Reihe liest das rote Quadrat mit `get_color()` zunächst seine eigene Farbe als Rot (`#FC6255`) und gleicht sich nach `match_color(b)` an das grüne Quadrat an (`#83C167`). Beachten Sie, dass dieser Schritt auch `self.color` von `a` überschreibt, sodass ein späteres `to_original_color()` es nicht wieder rot macht.

Die untere Reihe zeigt den eigentlichen Nutzen von `to_original_color`: Bei einem weißen Text sind nur die ersten beiden Buchstaben rot eingefärbt (die Glyphen sind Submobjects mit eigenen Farben), und `to_original_color()` setzt alle Glyphen auf einen Schlag auf die Gesamtfarbe zurück — das rote „co“ auf dem Bildschirm wird wieder weiß, und das ganze Wort ist wieder konsistent. Das auf der Konsole ausgegebene `self.color` ist `#000000` (das `color`-Attribut des `Text` ist standardmäßig Schwarz, was etwas anderes ist, als dass die Glyphen weiß gezeichnet werden; die tatsächliche Farbe der Glyphen wird durch das eigene `font_color` des `Text` verwaltet).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> **Hinweis:** Verlassen Sie sich nach `match_color` nicht darauf, dass `to_original_color` die alte Farbe wiederherstellt — das Original wurde überschrieben; um es wiederherzustellen, rufen Sie zuerst `save_state()` auf (siehe [Kopieren, Ableiten und Zustand](06-Kopieren-Ableiten-und-Zustand.md)). `to_original_color` ist für Fälle gedacht wie „Ich habe einige Glyphen eines `Text` / `MathTex` eingefärbt und möchte sie mit einem Klick zurücksetzen“.

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | beliebige Zahl; größer bedeutet weiter oben |
| `family` | `bool` | `True` | ob alle Submobjects gleichzeitig gesetzt werden sollen |

> **Rückgabe:** self. **Die Renderreihenfolge wird durch `z_index` bestimmt, unabhängig von der Reihenfolge von `add`** (nur bei gleichen `z_index`-Werten gilt die Einfügereihenfolge); Letzteres setzt `z_index` auf die **z-Koordinate des Zentrums**, für Fern-/Nah-Verdeckung in 3D-Szenen.

#### Beispiel: `set_z_index` kehrt die Stapelung um

Zwei überlappende rote und blaue Quadrate: Standardmäßig liegt das später hinzugefügte blaue oben; nach `zA.set_z_index(2)` überholt das rote; dann setzt `set_z(3.0)` am blauen gefolgt von `set_z_index_by_z_Point3D()` seine Stufe aus seiner z-Koordinate auf 3, und es überdeckt das rote wieder.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   # rotes Quadrat
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   # blaues Quadrat
        self.add(zA, zB)   # das später hinzugefügte blaue liegt oben (bei gleichen Stufen gilt die Einfügereihenfolge)
        win.play(Wait(1.0))   # zuerst die Standardstapelung ansehen
        zA.set_z_index(2)   # die rote Stufe auf 2 setzen: sie überholt sofort in die obere Ebene
        win.play(Wait(1.0))   # pausieren, um zu sehen, wie Rot Blau überdeckt
        zB.set_z(3.0)   # dem blauen Quadrat eine z-Koordinate geben (keine sichtbare Positionsänderung auf einer 2D-Leinwand)
        zB.set_z_index_by_z_Point3D()   # blaue Stufe = z-Koordinate des Zentrums = 3: es überdeckt wieder
        print("z_index:", zA.z_index, zB.z_index)   # 2 3
        win.play(Wait(1.6))   # pausieren, um zu sehen, wie Blau Rot überdeckt
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zwei halbtransparente Quadrate überlappen sich mit Versatz; der erste `Wait` zeigt die Standardregel — beide `z_index` sind 0, und **das später hinzugefügte blaue Quadrat liegt oben**; dann hebt `zA.set_z_index(2)` die Stufe des roten sofort auf 2, und im nächsten Bildabschnitt überholt das rote und überdeckt das blaue; schließlich bekommt das blaue mit `set_z(3.0)` eine z-Koordinate (keine sichtbare Positionsänderung auf einer 2D-Leinwand), und `set_z_index_by_z_Point3D()` setzt seinen `z_index` auf das Zentrum z=3, sodass das blaue wieder überdeckt. Die Konsole gibt `z_index: 2 3.0` aus.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> **Hinweis:**
>
> - `set_z_index` ändert die Stufe **sofort**, ohne Übergang; für eine allmähliche Stufenänderung schreiben Sie einen eigenen Updater.
> - Nur wenn zwei Objekte denselben `z_index` haben, spielt die `add`-Reihenfolge eine Rolle; „das spätere liegt oben“ ist also nur ein Zufall gleicher Standardwerte.
> - `set_z_index_by_z_Point3D` ist nur in einer 3D-Szene sinnvoll (in 2D ist jedes z 0).

### add_background_rectangle (und die beiden rekursiven Varianten)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | Farbe oder `None` | `None` | Hintergrundfarbe |
| `opacity` | `float` | `0.75` | Hintergrunddeckkraft |
| `**kwargs` | `Any` | — | wird an `BackgroundRectangle` durchgereicht (die beiden letztgenannten Varianten übernehmen diese Angaben direkt) |

> **Rückgabe:** self. Das Hintergrundrechteck wird der Submobject-Liste hinzugefügt (darunter gezeichnet), sodass Text/Formen auf einem unruhigen Hintergrund leichter lesbar sind. Die drei Versionen sind: sich selbst mit einem hinterlegen / jedes direkte Submobject mit einem eigenen hinterlegen / jedes Mitglied der Familie, das Scheitelpunkte hat, mit einem eigenen hinterlegen.

#### Beispiel: Hintergründe für Text und Formen

Weißer Text auf gestreiftem Hintergrund: ein Block hinter dem ganzen Wort über `add_background_rectangle`; die Buchstaben `A` `B` bekommen jeweils einen eigenen über Variante zwei; die beiden Kreise bekommen jeweils einen eigenen über Variante drei — alles auf dem unruhigen Hintergrund ist lesbar.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das Manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   # drei farbige vertikale Balken
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   # weißer Text
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   # einen halbtransparenten schwarzen Block dahinter legen
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   # Hintergrund und Text zusammen einblenden
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   # jedem Buchstaben einen eigenen Block geben
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   # jedem Mitglied mit Scheitelpunkten einen eigenen Block geben
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   # die beiden Gruppen einblenden
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   # RTM-Fenster schließen
```

Was dieser Code tut: Zuerst sagt ein Titel oben, dass es in diesem Abschnitt um die drei Varianten von `add_background_rectangle` geht; dann werden drei rote, blaue und grüne vertikale Balken als „unruhiger Hintergrund“ angelegt, darüber der weiße Text `READABLE` — er hat einen schwarzen Block hinter sich (`add_background_rectangle(color=BLACK, opacity=0.95)`), sodass die Teile, die die hellen Streifen kreuzen, klar lesbar bleiben; das `A B` in der Mitte nutzt Variante zwei `add_background_rectangle_to_submobjects`, mit einem Block hinter **jedem Buchstaben**; die beiden Kreise unten nutzen Variante drei `add_background_rectangle_to_family_members_with_points` und hinterlegen jedem Mitglied der Familie, das Scheitelpunkte hat, einen eigenen Block. Drei Beschriftungszeilen unten (`1.` / `2.` / `3.`) ordnen jeden Aufruf seinen Objekten zu, und die Aufgabe des Hintergrundblocks ist, den Vordergrund vor einem unruhigen Hintergrund hervorzuheben.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> **Hinweis:** Das Hintergrundrechteck ist **ein Submobject des Objekts** und bewegt/skaliert sich mit ihm; ein ganzes `Text` zu hinterlegen, lässt das Rechteck **alle Glyphen** umschließen. Um nur einige farbige Buchstaben zu hinterlegen, zerlegen Sie die Glyphen und verwenden Sie Variante zwei. `opacity` ist standardmäßig 0.75, was auf einem einfarbigen Hintergrund zu dunkel wirken kann — senken Sie den Wert nach Bedarf.

---

Siehe auch: [Konstruktion und Container](01-Konstruktion-Container-und-add-remove.md) | [animate-Syntax](07-Die-.animate-Syntax.md)
