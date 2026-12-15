# Koordinatenumrechnung (c2p / p2c / @ / add_coordinates)

Das **fehleranfälligste** Thema bei Koordinatensystemen: Datenkoordinaten ⇄ Bildschirmkoordinaten. Das Platzieren jedes Elements (`Dot`, `Text`, `next_to`, `move_to`) beruht auf diesen Umrechnungen, und die Skalierung von Hand zu berechnen ist eine Fehlerquelle.

## Die Semantik von x_range und x_length

| Form | Bedeutung |
| --- | --- |
| `x_range=[a, b, s]` | **Datenbereich** `[x_min, x_max]` und **Tick-Schritt** `s`; der Schritt entscheidet nur, wie viele Ticks/Beschriftungen gezeichnet werden, er ändert nicht die Skalierung |
| `x_length=L` | die **physische Länge** der Achse auf dem Bildschirm (Manim-Einheiten) |
| Skalierung | `x_length / (b - a)`, die Anzahl der Manim-Einheiten pro 1 Dateneinheit |
| Standardwerte | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1 Dateneinheit = 1 Manim-Einheit) |
| Tupel mit zwei Elementen | `x_range=[0, 5]` ist äquivalent zu `[0, 5, 1]` |
| Bereich ohne 0 | verschiebt 0 (oder den nächstgelegenen Endpunkt) automatisch in die Mitte, und `c2p` rechnet weiterhin aus Datenkoordinaten |

## coords_to_point / c2p (Daten → Bildschirm)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

Alias `c2p(*coords)`, und es kann auch als `ax @ (x, y)` geschrieben werden. Der einzig korrekte Weg, ein beliebiges Element zu platzieren.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | erforderlich | einzelner Punkt `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; Stapel `ax.c2p([x0,x1,...], [y0,y1,...])`; für 3D ein drittes Argument hinzufügen |

> **Rückgabe**: ein `np.ndarray`, dessen Form der Eingabe entspricht (ein einzelner Punkt ist eine Szenenkoordinate `(3,)`).

## point_to_coords / p2c (Bildschirm → Daten)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

Die Umkehrung von `c2p`, oft verwendet, um herauszufinden, „welcher Punkt auf dem Graphen ist das“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | erforderlich | ein Szenenpunkt; es kann auch eine Punktliste `[RIGHT, [0,1,0]]` übergeben werden |

> **Rückgabe**: ein `np.ndarray` (z. B. `[4.0, 7.0]`); die Übergabe einer Punktliste liefert ein 2D-Array.

## Kurze Syntaxreferenz (der @-Operator, nur Tabelle)

```python
ax.c2p(2, 1.5)          # empfohlen
ax @ (2, 1.5)           # dasselbe (__matmul__)
ax.p2c(point)           # Umkehrung, empfohlen
[1.0, 0.5, 0.0] @ ax    # Umkehrung; nur eine einfache list/tuple ist erlaubt,
                        # np.ndarray wird zuerst von numpy erfasst und löst einen Fehler aus -- verwende p2c
NumberLine() @ 3        # Version für den Zahlenstrahl: Wert -> Punkt (d. h. n2p)
```

Polarversion: `CoordinateSystem.polar_to_point(radius, azimuth)` (Alias `pr2pt`), `point_to_polar(point)` (Alias `pt2pr`); intern sind sie die trigonometrische Transformation von `c2p`/`p2c`, siehe [Polare und 3D-Koordinaten](07-Polar-und-3D-Koordinaten.md) für Details.

#### Beispiel: `c2p`/`p2c`/`@`/Batch-Konvertierung

Dieses Beispiel demonstriert drei Anwendungsarten:

- der grüne Punkt wird über `c2p` platziert, und das `p2c`-Rückleseergebnis wird daneben angezeigt.
- der gelbe Punkt demonstriert die `@`-Form und verwendet ein `assert` für eine Selbstprüfung des Hin- und Rückwegs.
- drei blaue Punkte demonstrieren „zwei Arrays übergeben, um einen Stapel auf einmal umzurechnen“.

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel schreiben

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # Koordinatensystem ohne Pfeile
        ax.add_coordinates()   # Tick-Zahlen
        labels = ax.get_axis_labels("x", "y")   # Achsennamen
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # Label für die Methodenbeschreibung
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # das Koordinatensystem und die Beschriftungen erscheinen zusammen

        p = ax.c2p(2, 1.5)   # "c2p": Datenkoordinaten -> Bildschirmkoordinaten, der einzig korrekte Weg, Elemente zu platzieren
        dot = Dot(p, color=GREEN)   # ein grüner Punkt am c2p-Ergebnis
        coords = ax.p2c(p)   # "p2c": Bildschirmkoordinaten -> Datenkoordinaten (die Umkehrung von c2p)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # das Rückleseergebnis auf dem Bildschirm anzeigen
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # der grüne Punkt und der Rücklesetext werden eingeblendet
        win.play(Wait(1.2))   # 0,6 s pausieren, um das Rückleseergebnis zu sehen

        q = ax @ (1, -2)   # die "@"-Form: äquivalent zu ax.c2p(1, -2)
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # Selbstprüfung des Hin- und Rückwegs: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # ein gelber Punkt am @-Ergebnis
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # der gelbe Punkt und die Beschriftung werden eingeblendet

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # Batch-Konvertierung: zwei gleich lange Arrays übergeben, um 3 Punkte auf einmal zu berechnen
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # drei blaue Punkte auf der Diagonale platziert
        win.play(FadeIn(dots3), run_time=0.9)   # die drei blauen Punkte werden eingeblendet
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: der grüne Punkt wird durch `ax.c2p(2, 1.5)` positioniert — unabhängig von der Skalierung des Koordinatensystems liefert `c2p` die korrekte Bildschirmkoordinate. `ax.p2c(p)` wandelt die Bildschirmkoordinate dann wieder in `(2.0, 1.5)` zurück und zeigt sie an, was beweist, dass beide Umkehrungen sind. Der gelbe Punkt wird mit `ax @ (1, -2)` platziert, und `assert np.allclose(ax.p2c(q), [1, -2])` führt eine Selbstprüfung des Hin- und Rückwegs durch. Schließlich übergibt `ax.c2p([-3, 0, 3], [-2, 0, 2])` zwei gleich lange Arrays und konvertiert die drei Punkte auf der Diagonale auf einmal — beim Platzieren einer Punktmenge ist das weit schneller als eine Schleife.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> Hinweis:
>
> - Das umgekehrte `@` (`point @ ax`) akzeptiert nur eine einfache `list`/`tuple` — ein `np.ndarray` wird von numpy erfasst und als Matrixmultiplikation interpretiert, was einen Fehler auslöst; für die Rückrichtung ist immer `p2c` zu verwenden.
> - Der Rückgabewert von `c2p` ist ein `np.ndarray`; er ist kein `Point`-mobject.

## add_coordinates im Detail (nur Tabelle)

Kurze Syntaxreferenz für `CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` (vollständige Parameterdetails und Beispiele finden Sie unter [02-Achsen](02-Zweidimensionales-Koordinatensystem-Axes.md)):

| Form | Wirkung |
| --- | --- |
| `ax.add_coordinates()` | jede Achse verwendet die Standard-Tick-Zahlen |
| `ax.add_coordinates(None, [0, 0.5, 1])` | die x-Achse behält ihren Standardwert, die y-Achse zeigt nur die angegebenen Werte |
| `ax.add_coordinates(range(0, 9, 2), None)` | ändert nur die x-Achse, die y-Achse bleibt unberührt |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | Dict-Zuordnung: Wert → beliebige Beschriftung (ein `str` wird automatisch zu `MathTex`) |
| `ax.add_coordinates(..., font_size=24)` | `**kwargs` werden an `add_numbers`/`add_labels` weitergegeben |

Form mit drei Achsen (`ThreeDAxes`): `ax.add_coordinates(x_labels, None, z_labels)`; die Beschriftungen sind mit `ax.coordinate_labels` abrufbar.

---

Siehe auch: [Zweidimensionales Koordinatensystem](02-Zweidimensionales-Koordinatensystem-Axes.md) · [Methoden für den Zahlenstrahl](01b-Methoden-der-Zahlenachse-Umrechnung-Beschriftungen-und-Teilstriche.md) · [Polare und 3D-Koordinaten](07-Polar-und-3D-Koordinaten.md)
