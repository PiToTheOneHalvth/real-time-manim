# Rate-Funktionen

Eine Rate-Funktion bildet den Animationsfortschritt `t ∈ [0, 1]` auf den tatsächlichen Fortschritt `f(t)` ab; übergeben wird sie über `play(..., rate_func=...)` — dieselbe Verschiebung mit einer anderen Kurve fühlt sich völlig anders an.

Die gängigen Funktionen werden auf der obersten Ebene exportiert (`rate_func=smooth`); die Standard-Easings `ease_*` sind **nicht exportiert**, daher müssen Sie `rate_func=rate_functions.ease_out_bounce` schreiben. Nahe Verwandte wie `smoothstep` / `smootherstep` und die `ease_*`-Familie laufen über den generischen Fallback und werden von RTM mit punktweiser Auswertung gerendert (`use_vectorized=False`; die skalare Implementierung ist ebenso sicher).

Die drei Beispiele zeichnen „vier gängige Kurven“, „vier dekorierte Kurven“ bzw. „eine Bewegung × vier Rate-Funktionen“; alle wurden in RTM gerendert.

> **Update vom 2026-10-17 (einheitliche Zählung)**: In manim 0.21 **definiert** das Modul `manim.utils.rate_functions` **50 Namen** = **47 Rate-Funktionen** (`__all__` listet 17 explizit auf + die vollständige `ease_*`-Familie mit 30, die als Modulattribute erfasst wird) + 2 Dekoratoren (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`) — was Punkt für Punkt den vier Abschnitten dieser Seite 12 + 5 + 30 + 3 = 50 entspricht. `real_time_manim` exportiert **17** davon auf der obersten Ebene (12 gängige + 5 spezielle/Factory); die 30 `ease_*` sowie die Dekoratoren/das `Protocol` liegen nicht auf der obersten Ebene und benötigen das Präfix `rate_functions.`.

## `rate_func` (der Animationsparameter von `play`)

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | Kann sein: eine gängige Funktion der obersten Ebene (`linear`, `smooth`, `rush_into`, …), ein Factory-Produkt (`squish_rate_func(smooth, 0.2, 0.8)`) oder ein Standard-Easing vom Typ `rate_functions.ease_*`; Eingabe `t ∈ [0, 1]`, Ausgabe tatsächlicher Fortschritt (**kann 0-1 überschreiten** — unproblematisch für Bewegungen, aber für Eigenschaften vom Typ `set_opacity` keine überschießenden Funktionen verwenden) |

#### Beispiel: eine Bewegung × vier Rate-Funktionen

Vier Spuren zeichnen exakt dieselbe Bewegungsspur; in einem kleinen Kästchen links neben jeder Spur liegt eine Miniaturansicht der Rate-Kurve dieser Spur, und vier gleichfarbige Punkte starten gemeinsam — nur `rate_func` unterscheidet sich, und ihre Positionen trennen sich sofort; der Punkt von `there_and_back` läuft am Ende sogar zum Start zurück.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erzeugt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster "self" an das RTM-Fenster "win"
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #schreibt den Titel aus

        names = ["linear", "smooth", "rush_into", "there_and_back"]   #eine Rate-Funktion pro Spur
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   #Anfang und Ende der Bewegungsspur (für alle vier identisch)
        mx0, mx1 = -5.0, -3.0   #horizontale Ausdehnung des kleinen Kurven-Kästchens links
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   #y-Koordinate jeder Spur
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   #leeres kleines Kästchen als Plotfläche
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   #Spurname links neben dem Kurven-Kästchen

            def g(u, f=f):   #zeichnet die Rate-Funktion dieser Spur in das Kästchen (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   #begrenzt Werte außerhalb des Bereichs auf den Kästchenrand
                return y + (v - 0.5) * 0.8   #f=0 → unterer Kästchenrand, f=1 → oberer Kästchenrand

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   #Miniaturansicht der Rate-Kurve dieser Spur
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   #Bewegungsspur (halbtransparente graue Linie)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   #Startpunkt, gleiche Farbe wie die Kurve
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   #Hinweis unten
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=1.0)   #die vier Spuren und der Hinweis kommen an ihren Platz
        self.add(*[d for d, _, _ in dots])   #fügt die vier Punkte zur Szene hinzu (alle starten am linken Ende der Spur)
        win.play(*[d.animate(run_time=2.5, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   #der Parameter "rate_func": eine Bewegung × vier Rate-Funktionen, die gemeinsam starten
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Die vier Spuren haben identische Spuren, Startpunkte und Dauern; die einzige Variable ist die an `animate` übergebene `rate_func`:

- `linear` legt die Strecke mit konstanter Geschwindigkeit zurück;
- `smooth` ist an beiden Enden langsam, in der Mitte schnell;
- `rush_into` startet extrem langsam und sprintet am Ende;
- `there_and_back` läuft bis zum Ende und wieder zurück zum Start.

Die gleichfarbige Kurve in jedem kleinen Kästchen ist die Form von `f(t)` dieser Spur; die Live-Position des Punktes entspricht Frame für Frame der Kurvenhöhe.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> Hinweis:
>
> - `rate_func` erwartet eine **Fortschritt→Fortschritt**-Funktion, keinen Easing-Zeitstempel.
> - Funktionen wie `there_and_back` / `wiggle` kehren am Ende der Animation zu null zurück, was sich bei einer Bewegung als „zurück zum Start“ zeigt; verwendet man sie, um strikte 0-1-Eigenschaften wie `set_fill(opacity=...)` anzutreiben, verhalten sie sich fehlerhaft.

## Gängige Rate-Funktionen (direkt auf oberster Ebene verwendbar) (12)

| Funktion | RTM | Häufigkeit | Kurvenform |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | Identitätsgerade `y = t`, konstante Geschwindigkeit |
| `smooth` | — | 🔴 | S-förmige Sigmoide (`inflection=10`), weicher Start und Abschluss — **Manims Standard für die meisten Animationen** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, erste Ableitung an den Endpunkten 0, der klassische SmoothStep |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, erste und zweite Ableitung an den Endpunkten 0, weicher als smoothstep |
| `smoothererstep` | — | ⚪ | S-förmige Variante dritter Ordnung (bis zur dritten Ableitung null), die weichste S-Form |
| `there_and_back` | — | 🔴 | hin und zurück: 0→1→0, am schnellsten in der Mitte, gut für „abprallen und zurücksetzen“ |
| `there_and_back_with_pause` | — | 🟡 | wie oben, hält aber am fernen Ende `pause_ratio=1/3` der Zeit an, bevor sie zurückkehrt |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: eilt am Ende sofort hin, dann konvergiert ein langer Schweif; gut für „einfliegen und zur Ruhe kommen“ |
| `rush_into` | — | 🟡 | beschleunigende Kurve: sehr langsamer Start, harter Anstieg zum Ende (abrupter Halt) |
| `rush_from` | — | 🟡 | abbremsende Kurve: harter Start, sanftes Ausklingen |
| `slow_into` | — | ⚪ | Viertelkreis `sqrt(1−(1−t)²)`: startet mit voller Geschwindigkeit, klingt gegen 0 ab (kein Ease-in) |
| `double_smooth` | — | ⚪ | ein `smooth` über jeder Hälfte; eine kurze „Pause“ nahe der Mitte |

#### Beispiel: Kurven von vier gängigen Rate-Funktionen

In einem Koordinatensystem mit dem Fortschritt `t` auf der x-Achse und dem tatsächlichen Fortschritt `f(t)` auf der y-Achse werden die vier Kurven `linear`, `smooth`, `rush_into`, `rush_from` nacheinander gezeichnet, mit einer gleichfarbigen Legende rechts — liegt `f(t)` über der Diagonale, läuft die Animation voraus, darunter hinkt sie nach.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erzeugt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster "self" an das RTM-Fenster "win"
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #schreibt den Titel aus

        x0, x1, y0, y1 = -4.25, 2.45, -2.95, 0.45   #Plotfläche: t von links nach rechts, f(t) von unten nach oben
        lo, hi = -0.05, 1.05   #vertikaler Anzeigebereich (5 % Rand an jedem Ende)

        def plot(f, color):   #zeichnet eine Rate-Funktion als Kurve: Bildschirm-x zurück auf t abbilden, dann f(t) in die Plotfläche abbilden
            def g(u):
                t = (u - x0) / (x1 - x0)   #Bildschirm-x → Fortschritt t
                y = f(t)   #tatsächlicher Fortschritt gemäß der Rate-Funktion
                if y < lo:
                    y = lo   #begrenzt Werte außerhalb des Bereichs (wiggle in Beispiel 2 überschreitet 0-1)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   #auf eine Szenen-y-Koordinate abbilden
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #x-Achse: Fortschritt t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #y-Achse: tatsächlicher Fortschritt f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #Name der x-Achse
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #Name der y-Achse
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   #Ursprungs-Tick
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #Tick bei t=1
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   #Tick bei f(t)=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.9)   #Achsen zuerst positionieren

        names = ["linear", "smooth", "rush_into", "rush_from"]   #vier gängige Rate-Funktionen
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #die i-te Kurve
            lab = Text(nm, font_size=17, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #zeichnet die Kurven nacheinander
            win.play(FadeIn(lab), run_time=0.7)   #dann den Namen hinzufügen
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Zuerst wird das Koordinatensystem „t waagerecht, f(t) senkrecht“ aufgebaut, dann werden die vier gängigen Rate-Funktionen nacheinander gezeichnet:

- graues `linear` ist die Diagonale (konstante Geschwindigkeit);
- blaues `smooth` ist die S-Form, sanft an den Enden und steil in der Mitte;
- grünes `rush_into` bleibt durchgehend unter der Diagonale (langsamer Start, holt später auf);
- rotes `rush_from` ist das Gegenteil (schneller Start, nachlaufendes Ende).

Die vier Kurven teilen sich einen `plot`-Wrapper: Die Bildschirm-x-Koordinate wird zurück auf `t` abgebildet, und `f(t)` wird dann linear in die Plotfläche abgebildet. Das Koordinatensystem ist auf `(-4.25..2.45) × (-2.95..0.45)` eingeengt, und die rechte Legende ist mit einem Abstand zu den Kurvenenden einheitlich ausgerichtet, sodass die gesamte Komposition zentriert ist und weder die Ränder berührt noch auf den Kurven liegt.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> Hinweis:
>
> - Die 12 gängigen Funktionen wie `linear` / `smooth` werden direkt auf der `manim`-Obersten-Ebene exportiert; `from manim import linear` oder `from manim.utils.rate_functions import linear` funktionieren beide.
> - Die `smoothstep`-Familie läuft, wenn nicht separat aufgeführt, über den generischen Fallback mit punktweiser Auswertung (`use_vectorized=False`); die Kurvenform ist identisch, aber sie nimmt nicht den vektorisierten schnellen Pfad.

## Spezial- und Factory-Funktionen (5)

| Funktion | RTM | Häufigkeit | Kurvenform und Verwendung |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | zieht zunächst ein Stück **nach hinten** und eilt dann zum Ende — ein federndes „Ausholen“ |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, schwingt `wiggles`-mal zwischen 0 und 1 |
| `lingering` | — | ⚪ | linear über `[0, 0.8]`, dann bleibt sie die letzten 20 % stehen (verweilender Abschluss) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **Factory**: erreicht nur `proportion` × das Ergebnis von `func`, stets „nicht ganz da“ |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **Factory**: quetscht `func` in das Zeitintervall `[a, b]`, hält davor 0 und danach 1 |

#### Beispiel: Factory- / Hin-und-zurück- / Standard-Easing-Kurven

Vier „dekorierte“ Rate-Funktionen im selben Koordinatensystem:

- `squish_rate_func(smooth, 0.2, 0.8)` presst die S-Kurve in 0,2-0,8;
- `wiggle(t, 3)` schwingt dreimal;
- `lingering` verweilt am Ende;
- `rate_functions.ease_out_bounce` ist ein Ball, der beim Aufkommen springt.

Diese Gruppe überschreitet 0-1, daher wird der y-Achsenbereich auf −1,1-1,4 erweitert.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import rate_functions
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #erzeugt ein RTM-Fenster
        win.scene = self   #bindet das manim-Fenster "self" an das RTM-Fenster "win"
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   #Seitentitel
        win.play(Write(title), run_time=1.0)   #schreibt den Titel aus

        x0, x1, y0, y1 = -4.85, 1.85, -2.95, 0.45   #Plotfläche
        lo, hi = -1.1, 1.4   #diese Gruppe überschreitet 0-1 (wiggle schwingt, ease zieht zurück), daher den Bereich erweitern

        def ypos(v):   #rechnet einen f-Wert in eine Szenen-y-Koordinate um (für Tick-Beschriftungen)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   #zeichnet ebenso eine Rate-Funktion als Kurve
            def g(u):
                t = (u - x0) / (x1 - x0)   #Bildschirm-x → Fortschritt t
                y = f(t)   #tatsächlicher Fortschritt gemäß der Rate-Funktion
                if y < lo:
                    y = lo   #auf die Anzeigegrenzen begrenzen
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #x-Achse: Fortschritt t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #y-Achse: tatsächlicher Fortschritt f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #Name der x-Achse
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #Name der y-Achse
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   #drei y-Achsen-Ticks: 1 oben, 0 Mitte, -1 unten
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #Tick bei t=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.9)   #Achsen zuerst positionieren

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   #vier „dekorierte“ Rate-Funktionen
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #die i-te Kurve
            lab = Text(nm, font_size=16, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #zeichnet die Kurven nacheinander
            win.play(FadeIn(lab), run_time=0.7)   #dann den Namen hinzufügen
        win.play(Wait(1.6))   #wartet 0,1.6 s
        win.close()   #schließt das RTM-Fenster
```

Was dieser Code tut: Jede der vier Kurven ist eine „Dekoration“.

- Violett ist das Produkt der Factory `squish_rate_func(smooth, 0.2, 0.8)` — die S-Kurve, die zuvor den gesamten Bereich umspannte, ist in 0,2-0,8 hineingequetscht (an beiden Enden waagerecht);
- rotes `wiggle(t, 3)` schwingt dreimal zwischen 0 und 1 hin und her;
- gelbes `lingering` absolviert 80 % und bleibt dann stehen;
- türkises `ease_out_bounce` ist der Aufprall-Bounce unter den Standard-Easings: Es schießt über 1 hinaus und federt zurück.

Zusammen zeigen die vier, dass eine Rate-Funktion kein vordefinierter Name sein muss: Man kann sich mit einer Factory spontan eine zurechtbauen, und sie darf sogar 0-1 überschreiten. Das Layout ist für die längeren rechten Namen entsprechend neu zentriert (`(-4.85..1.85) × (-2.95..0.45)`), die Namen sind linksbündig und mit Abstand zu den Kurvenendpunkten gesetzt, sodass nichts eine Kurve überdeckt oder aus dem Bild läuft.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> Hinweis:
>
> - `squish_rate_func` ist eine **Factory** — sie muss aufgerufen werden (`squish_rate_func(smooth, 0.2, 0.8)` gibt eine neue Funktion zurück); schreibt man `rate_func=squish_rate_func`, übergibt man die Factory selbst, und das fliegt erst zur Laufzeit auf.
> - `ease_out_bounce` wird nicht auf der obersten Ebene exportiert; schreiben Sie das vollständige `rate_functions.ease_out_bounce`.

## Standard-Easings `rate_functions.ease_*` (30, von easings.net)

> 10 Familien × 3 Arten (`_in` Ease-in / `_out` Ease-out / `_in_out` beide Enden), **alle müssen mit `rate_functions.` vorangestellt werden**; Beispiel 2 enthält bereits `ease_out_bounce` (Aufprall-Bounce), und der Rest dieser Familie wird genauso gezeichnet.

| Familie | Ease-in `ease_in_*` | Ease-out `ease_out_*` | Ease-in-out `ease_in_out_*` | Charakter der Familie |
| --- | --- | --- | --- | --- |
| `_sine` | langsam beginnende Sinus-Beschleunigung | langsam ausklingende Sinus-Verzögerung | an beiden Enden langsam, in der Mitte schnell | am weichsten, kein Überschwingen |
| `_quad` | quadratischer Beschleunigungsstart | quadratisches Abbremsen bis zum Ende | quadratisch, an beiden Enden langsam | grundlegendes Beschleunigungsgefühl |
| `_cubic` | kubischer Start (bewegt sich anfangs kaum) | kubischer Abschluss | kubisch, an beiden Enden langsam | je höher die Potenz, desto schärfer die Mitte |
| `_quart` | quartischer Start | quartischer Abschluss | quartisch, an beiden Enden langsam | wie oben, extremer |
| `_quint` | quintischer Start | quintischer Abschluss | quintisch, an beiden Enden langsam | das Polynom mit dem trägsten Start unter den 10 Familien |
| `_expo` | exponentiell: bewegt sich die ersten 90 % kaum | exponentiell: kommt sofort an, feilt dann nach | an beiden Enden nahezu still | stärkster Kontrast |
| `_circ` | Ease-in als Kreisbogen | Ease-out als Kreisbogen | kreisförmig, an beiden Enden langsam | ein deutliches Rechtwinkelgefühl an der Grenze |
| `_back` | zieht zurück, schießt über und kehrt zurück | schießt über das Ziel hinaus und federt einmal zurück | zieht an jedem Ende einmal zurück | **hat Rückzug/Überschwingen** |
| `_elastic` | Federdehnungs-Oszillation am Start (kann negativ sein) | Feder-Rückfeder-Oszillation am Ende | schwingt an beiden Enden | ausgeprägteste Schwingung, kann [0,1] überschreiten |
| `_bounce` | umgekehrter Bounce (wie ein rückwärts abgespielter Aufprall) | ein Ball, der beim Aufkommen mehrmals springt | springt an beiden Enden | stufenweises Springen |

> Hinweis: Die Zwischenwerte von `_back`, `_elastic` und `_bounce` überschreiten `[0, 1]`; für Bewegungsanimationen unproblematisch, aber verwenden Sie sie nicht, um strikte 0-1-Eigenschaften wie `set_opacity` anzutreiben.

## Dekoratoren und Protocol (selten verwendet, 3)

> Diese 3 Namen werden **nicht** auf der `manim`-Obersten-Ebene exportiert und benötigen das Präfix `rate_functions.`; keiner davon ist in RTM eingebaut (generischer Fallback).

| Name | Art | Bedeutung |
| --- | --- | --- |
| `unit_interval(func)` | Dekorator | garantiert `t<0 → 0`, `t>1 → 1` und ruft das Original nur innerhalb des Intervalls auf; wird auf alle Rate-Funktionen für „normalen Fortschritt“ angewendet |
| `zero(func)` | Dekorator | garantiert, dass `t` außerhalb von `[0,1]` 0 zurückgibt; wird von `there_and_back`, `wiggle` für „Rücksetzen am Ende“ verwendet |
| `RateFunction` | Protocol-Klasse | für Typannotationen: `def __call__(self, t: float, *args, **kwargs) -> float` |

Nicht demonstriert: `unit_interval` / `zero` / `RateFunction` — die Dekoratoren umhüllen andere Funktionen, und das Protocol dient nur der Typisierung, sodass ein eigener Clip frame-identisch mit der Originalfunktion wäre (die Kurven in Beispiel 1 sind bereits die endgültige Form nach Anwendung von `unit_interval`).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` und andere S-förmige Varianten sowie die übrigen 29 `ease_*` — werden genau wie in Beispiel 1/2 gezeichnet (mit demselben `plot`); die Formunterschiede stehen in der Tabelle oben.

`running_start` / `not_quite_there` und andere nicht aufgeführte laufen über den generischen Fallback; ihre Formen finden Sie in der Tabelle.

---

Siehe auch: [Farben](01-Farben-1-das-ManimColor-Objekt-und-Farbtransformationen.md) | [Richtungen und Konstanten](03-Richtungen-und-mathematische-Konstanten.md)
