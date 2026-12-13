# VMobject-Stile (1): Füllung, Kontur und Stil des gesamten Objekts

Die folgenden Methoden sind auf `VMobject` in `mobject/types/vectorized_mobject.py` definiert und gelten **gemeinsam für alle Formen / Texte / Matrizen / Tabellen** (`scale`/`rotate`/`shift` auf der `Mobject`-Ebene sind nicht Gegenstand dieser Seite). Diese Stilkanäle sind durch echtes Rendering verifiziert: Die Kernklassen `set_fill` / `set_stroke` / `set_color` funktionieren, der Mehrstufen-Gradient und der Sheen von `set_style` wirken, und nur die Texturfüllung über `background_image` nicht.

## Stilparameter des VMobject-Konstruktors (die Füll- und Kontur-Parameter)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: die Stilparameter, die beim Konstruieren jeder Vektor-Klasse direkt übergeben werden können; sie werden vollständig über `**kwargs` an die konkrete Form durchgereicht.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | Füllfarbe |
| `fill_opacity` | `float` | `0.0` | Deckkraft der Füllung (standardmäßig keine Füllung) |
| `stroke_color` | `ManimColor` | `None` | Konturfarbe |
| `stroke_opacity` | `float` | `1.0` | Deckkraft der Kontur |
| `stroke_width` | `float` | `4` | Konturbreite (der globale Standardwert ist `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | Farbe der Hintergrundkontur (die äußere Kontur, die über einen dunklen Hintergrund gelegt wird) |
| `background_stroke_opacity` | `float` | `1.0` | Deckkraft der Hintergrundkontur |
| `background_stroke_width` | `float` | `0` | Breite der Hintergrundkontur |
| `sheen_factor` | `float` | `0.0` | Stärke des Sheen / Gradienten |
| `sheen_direction` | `array-like` | `UL` | Richtung des Sheen |
| `joint_type` | `str \| None` | `None` | Stil der Eckenverbindung (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | ob neue Punkte geschlossen werden |
| `cap_style` | `int \| str` | `AUTO` | Stil der Endkappen (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: setzt Füllfarbe und Deckkraft; `opacity=None` bedeutet, die Deckkraft nicht zu ändern.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | Füllfarbe (eine Liste von Farben ergibt eine mehrfarbige Füllung) |
| `opacity` | `float \| None` | `None` | Deckkraft der Füllung (0 bis 1) |
| `family` | `bool` | `True` | ob die Einstellung auf Unterobjekte angewendet wird |

Passende Lesezugriffe: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: setzt Farbe, Breite und Deckkraft der Kontur; mit `background=True` wird die „Hintergrundkontur“ geändert. Wenn die Konturbreite beim Skalieren nicht mitwachsen soll, hilft `mob.scale(2, scale_stroke=True)`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | Konturfarbe |
| `width` | `float \| None` | `None` | Konturbreite |
| `opacity` | `float \| None` | `None` | Deckkraft der Kontur |
| `background` | `bool` | `False` | ob die Hintergrundkontur geändert wird |
| `family` | `bool` | `True` | ob die Einstellung auf Unterobjekte angewendet wird |

Passende Lesezugriffe: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (nur `background_image` hat keine Wirkung)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: setzt den gesamten Vektor-Stil auf einmal (eine zusammengeführte Version von `set_fill` + `set_stroke` + Sheen); Parameter mit dem Wert `None` behalten ihre ursprünglichen Werte bei.

> Hinweis: Sheen (`sheen_factor`/`sheen_direction`) und die **mehrfarbige / mehrstufige Gradientenfüllung** wirken auf RTMs Vulkan-Pfad — ein Mehrstufen-Gradient wird nicht mehr zu einer einzigen Farbe gemittelt, sondern nimmt den ersten und letzten Stopp und führt einen nativen linearen Gradienten aus (siehe `render/util.py:220-351`, eigener Test `tests/test_gradient_fill_stops.py`). Nur `background_image` (Texturfüllung) hat unter RTM keine Wirkung.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | Füllfarbe |
| `fill_opacity` | `float \| None` | `None` | Deckkraft der Füllung |
| `stroke_color` | `ManimColor \| None` | `None` | Konturfarbe |
| `stroke_width` | `float \| None` | `None` | Konturbreite |
| `stroke_opacity` | `float \| None` | `None` | Deckkraft der Kontur |
| `background_stroke_color` | `ManimColor \| None` | `None` | Farbe der Hintergrundkontur |
| `background_stroke_width` | `float \| None` | `None` | Breite der Hintergrundkontur |
| `background_stroke_opacity` | `float \| None` | `None` | Deckkraft der Hintergrundkontur |
| `sheen_factor` | `float \| None` | `None` | Stärke des Sheen |
| `sheen_direction` | `array-like \| None` | `None` | Richtung des Sheen |
| `background_image` | `str \| None` | `None` | Pfad zum Hintergrund-Texturbild — **RTMs Vulkan-Pfad ist dafür nicht angebunden, daher hat das Eintragen keine visuelle Wirkung** |
| `family` | `bool` | `True` | ob die Einstellung auf Unterobjekte angewendet wird |

Passende Lesezugriffe: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: ändert die Farbe einheitlich (ein bequemer Einstiegspunkt, der Füllung und Kontur gleichzeitig betrifft, am deutlichsten sichtbar bei `Text`/`Dot` und Ähnlichem).

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `color` | `ManimColor` | erforderlich | die neue Farbe |
| `family` | `bool` | `True` | ob die Einstellung auf Unterobjekte angewendet wird |

Passende Lesezugriffe: `get_color()`.

## Beispiel

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # ManimCE-Äquivalent: sq.set_stroke(...)
sq.set_color(GREEN)
```

Siehe auch: [VMobject-Stile (2)](07b-VMobject-Stile-2-Deckkraft-Sheen-und-Pfadbehandlung.md) · [Grundformen](01-Grundformen-1-Bögen-Kreise-und-Punkte.md) · [Container und Gruppierung](06-Container-VGroup-und-Gruppierung.md)
