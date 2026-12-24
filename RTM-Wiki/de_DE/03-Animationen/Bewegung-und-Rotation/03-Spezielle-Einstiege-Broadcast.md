# Spezielle Einstiege: Broadcast

Der Abschnitt „7.4 Spezielle Einstiege“ des Handbuchs behandelt hier nur eine Klasse, `Broadcast`: Sie sendet Kopien aus, die sich Ring für Ring von einem Fokuspunkt ausbreiten, und erzeugt so einen Radar-/Sonar-Welligkeitseffekt.

Verifiziert renderbar — `Broadcast` steht nicht in RTMs eigener Exportliste für Animationen; die Beispiele verwenden manims eigenes `Broadcast`, gerendert über die RTM-Zeitleiste, wobei RTMs `_spec.Broadcast`-Patch es funktionsfähig macht. Die beiden Parametersätze haben jeweils ihren eigenen Clip.

## Parameter

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

Erbt von `Broadcast(LaggedStart) ← AnimationGroup` aus `animation/specialized.py`. Von `focal_point` aus **sendet sie `n_mobs` Kopien der Form aus, die sich Ring für Ring ausbreiten**: Jede Kopie führt ein `Restore` von der `initial_width` auf ihre ursprüngliche Größe aus, während ihre Deckkraft von `initial_opacity` auf `final_opacity` geht.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | die Form, die per Broadcast gesendet wird (intern `n_mobs`-mal kopiert, das Original bleibt unberührt). **akzeptiert** jedes Vektorobjekt wie `Circle`, `Dot` |
| `focal_point` | `Sequence[float]` | `ORIGIN` | das Emissionszentrum. **akzeptiert** einen Koordinatenpunkt — sowohl Schlüsselwort- als auch Positionsargumente werden strikt berücksichtigt (korrigiert am 2026-10-16: ein explizites `focal_point=ORIGIN` liefert die Semantik des Handbuchs, und die Positionsform `Broadcast(mob, ORIGIN, 3)` löst keinen `TypeError` mehr aus). Wenn es nicht übergeben wird, nimmt der RTM-Patch weiterhin die Mitte des Mobjects (eine bereits bestehende Abweichung; der Standardwert bleibt unangetastet, damit bestehende Renderings unverändert bleiben; beide Beispiele übergeben ihn explizit) |
| `n_mobs` | `int` | `5` | Anzahl der Kopien |
| `initial_opacity` | `float` | `1` | Startdeckkraft (0–1) |
| `final_opacity` | `float` | `0` | Enddeckkraft (0–1) |
| `initial_width` | `float` | `0.0` | Startbreite (`0` startet von einem Punkt, `0.2` startet von einem kleinen Kreis) |
| `remover` | `bool` | `True` | entfernt die Kopien nach Abschluss |
| `lag_ratio` | `float` | `0.2` | Staffelungsverhältnis zwischen den Ringen (je größer, desto stärker das „Nacheinander“) |
| `run_time` | `float` | `3` | Gesamtdauer |
| `**kwargs` | `Any` | — | an `LaggedStart`/`AnimationGroup` weitergegeben (z. B. `rate_func`) |

> **Rückgabe**: `Animation` (an `play` übergeben, um sie abzuspielen). Sie stützt sich auf `LaggedStart` — RTM rendert sie ebenfalls mit manims eigener Klasse (siehe die Messungen in [Komposition](../Komposition/01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap.md)).

#### Beispiel: eine 6-Ring-Radarwelle, die sich vom Fokuspunkt in die Transparenz ausbreitet

Ein türkisfarbener Ring wird 6-mal kopiert; die Kopien vergrößern sich gestaffelt von einem kleinen Kreis und blenden aus, sodass sich Welle um Welle nach außen ausbreitet.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signatur-Etikett
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # Emissionszentrum
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # der Ring, der per Broadcast gesendet wird
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # blendet die Beschriftung und den Fokuspunkt ein
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # Parameter "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # Parameter "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # Parameter "lag_ratio / run_time"
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Er setzt einen großen Ring auf einen türkisfarbenen Fokuspunkt am unteren Rand des Frames, und `Broadcast` kopiert ihn 6-mal; jede Kopie vergrößert sich vom kleinen Kreis mit `initial_width=0.2` zurück auf ihre volle Größe, gestaffelt durch `lag_ratio=0.3`, während ihre Deckkraft von 1 auf 0 abnimmt — Ring um Ring einer Radarwelle, die sich nach außen ausbreitet.

`remover=True` entfernt die Kopien nach Abschluss, sodass nur der Fokuspunkt übrig bleibt.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> Hinweis: Wenn `focal_point` nicht übergeben wird, ist der Standardwert weiterhin die Mitte des Mobjects (eine bereits bestehende RTM-Abweichung, die unangetastet bleibt, damit bestehende Renderings unverändert bleiben); nur ein **expliziter** Wert entspricht der Semantik des Handbuchs — und jetzt werden sowohl Schlüsselwort- als auch Positionsargumente strikt berücksichtigt (beide Beispiele übergeben ihn explizit per Schlüsselwort).

#### Beispiel: ein Vergleichssatz mit einem anderen Fokuspunkt, weniger Ringen und einem halbtransparenten Abschluss

Der zweite Parametersatz: 4 Ringe, ein breiterer Start, ein Abschluss bei 40 % Deckkraft, eine breitere Staffelung und `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster
        win.scene = self   # bindet das manim-Fenster namens "self" an das RTM-Fenster namens "win"
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # schreibt den Titel

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # Signatur-Etikett
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # das neue Emissionszentrum
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # ein kleinerer Ring
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # blendet die Beschriftung und den Fokuspunkt ein
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # Parameter "n_mobs=4" (weniger Ringe)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # Parameter "opacity / initial_width" (halbtransparentes Ende)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # Parameter "lag_ratio / rate_func"
        win.play(Wait(1.6))   # kurz warten, um das Ergebnis zu sehen
        win.close()   # schließt das RTM-Fenster
```

Was dieser Code tut: Der Fokuspunkt wandert zum grauen Punkt links im Frame, der Ringradius wird 1.5, und der gesamte Parametersatz wird ausgetauscht:

- nur 4 Ringe;
- der Start ist bereits einen halben Ring breit (`initial_width=0.5`);
- er endet bei 40 % Deckkraft;
- die Staffelung wird auf `lag_ratio=0.5` verbreitert;
- `rate_func=smooth`.

Die Wellen sind weniger, langsamer und „schwächer“. Seite an Seite betrachtet zeigen die beiden Beispiele, was jeder Parameter in der obigen Tabelle für sich bewirkt.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

Nicht demonstriert: `remover` von `Broadcast` — kein Video: Entfernt werden am Ende die internen Kopien, die auf dem Bildschirm nicht mehr unterscheidbar sind, sobald `final_opacity=0` gilt. Der Abschnitt des Handbuchs enthält keine weiteren Einträge.

> **Update vom 2026-10-16**: Der Standardwert von `focal_point` ist weiterhin die Mitte des Mobjects (eine bereits bestehende RTM-Abweichung; der Standardwert bleibt unverändert, damit bestehende Renderings gleich bleiben), aber ein expliziter Wert wird jetzt strikt berücksichtigt — das Schlüsselwort `focal_point=ORIGIN` liefert die Semantik des Handbuchs, und die Positionsform `Broadcast(mob, ORIGIN, 3)` löst keinen `TypeError` mehr direkt aus (früher stürzte sie ab).

---

Siehe auch: [AnimationGroup und Lag-Ratios](../Komposition/01-AnimationGroup-und-Lag-Ratios-LaggedStart-LaggedStartMap.md) · [Rotationsanimationen](01-Rotationsanimationen-Rotate-und-Rotating.md)
