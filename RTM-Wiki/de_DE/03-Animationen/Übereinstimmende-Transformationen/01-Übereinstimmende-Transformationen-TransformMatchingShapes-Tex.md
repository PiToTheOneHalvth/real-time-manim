# Übereinstimmende Transformationen: TransformMatchingShapes / Tex

Diese Transformationsfamilie zerlegt sowohl die Quelle als auch das Ziel in „Teile“ und paart sie anschließend anhand eines Schlüssels: Jeder Teil erhält zunächst einen **Schlüssel**, Teile mit demselben Schlüssel werden per `Transform` ineinander überführt, und Teile mit unterschiedlichen Schlüsseln werden aus- bzw. eingeblendet (oder je nach Parametern zwangsweise transformiert).

Szenen wie das Herleiten einer Formel oder das Umsortieren von Buchstaben, in denen „nur die sich ändernden Terme wandern“, sind ihr typisches Einsatzgebiet.

## Parameter

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

Ordnet anhand der **Form** zu. Es nimmt alle punktbehafteten Submobjects auf beiden Seiten, normalisiert sie (verschiebt sie in den Ursprung, setzt die Höhe auf 1, behält Koordinaten mit 3 Nachkommastellen bei) und hasht sie: Gleiche Hashes gelten als „dieselbe Form“ und werden ineinander transformiert; nicht zugeordnete Quellteile werden ausgeblendet und Zielteile eingeblendet.

Ein typischer Anwendungsfall ist das Umsortieren von Buchstaben wie `Text("abcdef")` → `Text("uvwxyz")`.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | die Quelle (wird nach Abschluss entfernt; `target_mobject` übernimmt) |
| `target_mobject` | `Mobject` | — | das Ziel (wird nach Abschluss zur Szene hinzugefügt) |
| `transform_mismatches` | `bool` | `False` | `True`: nicht zugeordnete Teile werden ebenfalls mit `Transform` zwangsweise verformt |
| `fade_transform_mismatches` | `bool` | `False` | `True`: nicht zugeordnete Teile gehen mit `FadeTransformPieces` über |
| `key_map` | `dict \| None` | `None` | manuell „unterschiedliche Schlüssel, die dennoch gepaart werden sollen“ angeben: `{source key: target key}` |
| `**kwargs` | … | — | werden an jede interne Subtransformation durchgereicht (häufig `path_arc=PI/2`) sowie an die gemeinsamen Parameter von `Animation` |

> **Gibt zurück**: eine Instanz von `TransformMatchingShapes`.

#### Beispiel: standardmäßige Zuordnung gleicher Formen (path_arc entlang eines Bogens)

`abcdef` wird zu `uvwxyz` umsortiert. Bei den Standardparametern tauschen Buchstaben gleicher Form entlang eines Bogens ihre Plätze, während anders geformte Teile ausgeblendet und die neuen Buchstaben eingeblendet werden.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeilige Signaturbeschriftung
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # Beschriftung wird von unten eingeblendet
        self.add(src)   # die Quelle zuerst zur Szene hinzufügen (sie wird nach Abschluss entfernt und das Ziel übernimmt)
        win.play(
            TransformMatchingShapes(                # Parameter "mobject" (Quelle, wird nach Abschluss entfernt)
                src,
                tar,                                # Parameter "target_mobject" (übernimmt nach Abschluss die Szene)
                transform_mismatches=False,         # Parameter "transform_mismatches": False, anders geformte Teile werden aus- und eingeblendet
                fade_transform_mismatches=False,    # Parameter "fade_transform_mismatches": False
                key_map=None,                       # Parameter "key_map": None, keine manuelle Paarung
                path_arc=PI / 2,                    # Parameter "path_arc" (**kwargs): Teile gleicher Form wandern entlang eines Bogens
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Der Quellsatz `src` wird zunächst per `self.add` in die Szene eingefügt. `TransformMatchingShapes` normalisiert jeden Buchstaben auf beiden Seiten und paart sie anschließend anhand des Form-Hashes: Die Buchstaben gleicher Form `h`/`e`/`o`… wandern entlang des Bogens `path_arc=PI/2` an ihre Positionen in den neuen Wörtern, und die nicht passenden Buchstaben werden an Ort und Stelle ausgeblendet, während die Zielbuchstaben eingeblendet werden. Nach Abschluss wird der Quellsatz entfernt und `tar` übernimmt die Szene.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### Beispiel: transform_mismatches=True erzwingt eine Verformung

Derselbe Satz wird erneut ausgeführt, mit nur einem Unterschied: `transform_mismatches=True`, sodass nicht passende Teile nicht mehr aus- und eingeblendet werden, sondern mit `Transform` zwangsweise hinüberverformt werden.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # Beschriftung wird von unten eingeblendet
        self.add(src2)   # die Quelle zuerst zur Szene hinzufügen (sie wird nach Abschluss entfernt und das Ziel übernimmt)
        win.play(
            TransformMatchingShapes(                # Parameter "mobject" (Quelle, wird nach Abschluss entfernt)
                src2,
                tar2,                               # Parameter "target_mobject" (übernimmt nach Abschluss die Szene)
                transform_mismatches=True,          # Parameter "transform_mismatches": True, anders geformte Teile werden ebenfalls zwangsweise verformt
                fade_transform_mismatches=False,    # Parameter "fade_transform_mismatches": False
                key_map=None,                       # Parameter "key_map": None, keine manuelle Paarung
                path_arc=PI / 2,                    # Parameter "path_arc" (**kwargs): Teile gleicher Form wandern entlang eines Bogens
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Gleiche Quelle und gleiches Ziel wie zuvor, nur mit `transform_mismatches=True`, sodass auch Teile, deren Hashes nicht übereinstimmen, mit `Transform` zwangsweise hinüberverformt werden (ein harter Morph über Formen hinweg), statt jeweils eigenständig ein- bzw. auszublenden. Stellt man beide nebeneinander, lassen sich die beiden Abschlussvarianten unterscheiden: „Aus- und Einblenden“ gegenüber „harte Verformung“.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### Beispiel: manuelle Schlüsselpaarung mit key_map

`cat` → `hat`: `key_map` paart das anders geformte `"c"` der Quelle manuell mit dem `"h"` des Ziels, sodass nur der erste Buchstabe die Position wechselt und transformiert wird.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # Signaturbeschriftung
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # zweite Signaturzeile
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # Quellwort cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # Zielwort hat (nur der erste Buchstabe ändert sich)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # Beschriftung wird von unten eingeblendet
        self.add(src3)   # die Quelle zuerst zur Szene hinzufügen (sie wird nach Abschluss entfernt und das Ziel übernimmt)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # der Form-Schlüssel des Quellbuchstabens "c"
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # der Form-Schlüssel des Zielbuchstabens "h"
        }
        win.play(
            TransformMatchingShapes(                # Parameter "mobject" (Quelle, wird nach Abschluss entfernt)
                src3,
                tar3,                               # Parameter "target_mobject" (übernimmt nach Abschluss die Szene)
                transform_mismatches=False,         # Parameter "transform_mismatches": False
                fade_transform_mismatches=False,    # Parameter "fade_transform_mismatches": False
                key_map=key_map,                    # Parameter "key_map" ("c" -> "h" erzwungene Paarung)
                path_arc=PI / 2,                    # Parameter "path_arc" (**kwargs): Teile gleicher Form wandern entlang eines Bogens
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` berechnet direkt die Form-Schlüssel des ersten Quellbuchstabens `c` und des ersten Zielbuchstabens `h` (unterschiedliche Formen, daher natürlicherweise unterschiedliche Hashes). Sobald die beiden Schlüssel in `key_map` stehen, wird dieses Buchstabenpaar zwangsweise gepaart: Nur der erste Buchstabe wechselt die Position und wird transformiert, während `a`/`t` an Ort und Stelle bleiben.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

Ordnet anhand des **`tex_string` des LaTeX-Fragments** zu: Solange die TeX-Quellzeichenkette eines Unterteils auf beiden Seiten gleich ist, werden diese ineinander transformiert – ein hervorragendes Werkzeug für „beim Herleiten einer Formel bewegen sich nur die sich ändernden Terme, der Rest bleibt stehen“. Bei `Group`/`VGroup` steigt es rekursiv zu den Teilen hinab, die tatsächlich einen `tex_string` tragen. (Das MathTex-Beispiel wurde in RTM vermessen: MathTex durchläuft den Typst-Konvertierungskanal, und die Formel wird Zeichen für Zeichen korrekt gerendert)

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | Quelle |
| `target_mobject` | `Mobject` | — | Ziel |
| `transform_mismatches` | `bool` | `False` | ob nicht zugeordnete Teile zwangsweise mit `Transform` transformiert werden |
| `fade_transform_mismatches` | `bool` | `False` | ob nicht zugeordnete Teile `FadeTransformPieces` verwenden |
| `key_map` | `dict \| None` | `None` | manuelle Schlüsselpaarung `{source key: target key}` |
| `**kwargs` | … | — | Parameter interner Subtransformationen sowie die gemeinsamen Parameter von `Animation` |

> **Gibt zurück**: eine Instanz von `TransformMatchingTex`.

#### Beispiel: fade_transform_mismatches im Vergleich zum Standard

MathTex ordnet anhand von `tex_string` zu; dieselbe Formel wird zweimal ausgeführt, `x²+y²=z²` → `x²=z²−y²`, zuerst mit `fade_transform_mismatches=True`, dann zum Vergleich wieder mit dem Standardverhalten.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die manim-Szene namens "self" an das RTM-Fenster namens "win" binden
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # Seitentitel
        win.play(Write(title), run_time=1.0)   # den Titel ausschreiben

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # zweizeilige Signaturbeschriftung
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # Quellformel x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # Zielformel x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # Beschriftung wird von unten eingeblendet
        self.add(eq1)   # die Quellformel zuerst zur Szene hinzufügen (sie wird nach Abschluss entfernt und das Ziel übernimmt)
        win.play(
            TransformMatchingTex(                  # Parameter "mobject" (Quelle, wird nach Abschluss entfernt)
                eq1,
                eq2,                                # Parameter "target_mobject" (übernimmt nach Abschluss die Szene)
                transform_mismatches=False,         # Parameter "transform_mismatches": False
                fade_transform_mismatches=True,     # Parameter "fade_transform_mismatches": True, anders geformte Teile verwenden FadeTransformPieces
                key_map=None,                       # Parameter "key_map": None, keine manuelle Paarung
            ),
            run_time=3.7,
        )
        # Vergleich mit dem Standardverhalten derselben Transformation: anders geformte Teile werden direkt aus- bzw. eingeblendet
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # Vergleich: die Quellformel wird zurückgetauscht
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # Vergleich: dieselbe Zielformel
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # die Quellformel des Vergleichs zur Szene hinzufügen
        win.play(
            TransformMatchingTex(                  # Parameter "mobject" (Quelle, wird nach Abschluss entfernt)
                eq3,
                eq4,                                # Parameter "target_mobject" (übernimmt nach Abschluss die Szene)
                transform_mismatches=False,         # Parameter "transform_mismatches": False
                fade_transform_mismatches=False,    # Parameter "fade_transform_mismatches": False, anders geformte Teile werden direkt aus- und eingeblendet
                key_map=None,                       # Parameter "key_map": None, keine manuelle Paarung
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 0,1.6 s pausieren
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: `x²+y²=z²` wird in `x²=z²−y²` transformiert. Die TeX-Quellzeichenketten von `x²`/`=`/`z²` sind auf beiden Seiten gleich, daher bleiben sie an Ort und Stelle; nur `+`/`y²` und `−`/`y²` bewegen sich.

Der erste Durchlauf hat `fade_transform_mismatches=True`, sodass anders geformte Teile mit `FadeTransformPieces` übergehen; nach dem Austausch der Beschriftung verwendet der zweite Durchlauf das Standardverhalten, bei dem anders geformte Teile ausgeblendet und die neuen Teile direkt eingeblendet werden. Stellt man beide nebeneinander, ist der Parameterunterschied zu erkennen.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> Hinweis:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` werden aus `real_time_manim.vulkan_bind` importiert (RTMs eigene Implementierung, siehe den Korrekturvermerk oben).
> - Die Schlüssel in `key_map` müssen direkt mit `Class.get_mobject_key(part)` berechnet werden, z. B. `TransformMatchingShapes.get_mobject_key(src3[0])`; denken Sie daran, den Quellschlüssel mit dem Zielschlüssel zu paaren, und vertauschen Sie die Richtung nicht.
> - Denken Sie daran, das Quellobjekt zuerst per `self.add` zur Szene hinzuzufügen: Die Quelle wird nach Abschluss entfernt und das Ziel übernimmt.

### `TransformMatchingAbstractBase` (abstrakte Basisklasse)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

Die **abstrakte Basisklasse** der beiden obigen Klassen; sie definiert zwei statische Hooks: `get_mobject_parts` (Teile aufteilen) und `get_mobject_key` (Schlüssel berechnen). Beim direkten Instanziieren lösen die Hook-Aufrufe `raise NotImplementedError` aus; Sie müssen sie lediglich ableiten, um „Zuordnung nach Textinhalt / nach einem benutzerdefinierten Attribut“ anzupassen.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | Quelle |
| `target_mobject` | `Mobject` | — | Ziel |
| `transform_mismatches` | `bool` | `False` | ob nicht zugeordnete Teile zwangsweise mit `Transform` transformiert werden |
| `fade_transform_mismatches` | `bool` | `False` | ob nicht zugeordnete Teile `FadeTransformPieces` verwenden |
| `key_map` | `dict \| None` | `None` | manuelle Schlüsselpaarung `{source key: target key}` |
| `**kwargs` | … | — | Parameter interner Subtransformationen sowie die gemeinsamen Parameter von `Animation` |

> **Gibt zurück**: eine Instanz der Basisklasse (**kann nicht direkt abgespielt werden**).
>
> **Regeln zum Umgang mit nicht zugeordneten Teilen** (für alle drei Klassen gemeinsam):
>
> - `transform_mismatches=True` → `Transform` verwenden;
> - `fade_transform_mismatches=True` → `FadeTransformPieces` verwenden;
> - beide `False` (Standard) → Quellteile `FadeOut` in Richtung Ziel und Zielteile `FadeIn` in Richtung Quelle.
>
> Um die Zuordnung anzupassen, leiten Sie eine Unterklasse ab und implementieren die beiden Hooks (das Handbuchbeispiel `MatchByColor` verwendet `submobjects` + `str(get_color())` als Schlüssel).

### `TransformMatchingStrings` (die im Handbuch erwähnte „Zuordnung nach Zeichenkette“)

Die Möglichkeit, anhand des Zeichenketteninhalts zuzuordnen, ist bereits durch `TransformMatchingTex` (anhand von `tex_string`) abgedeckt. Der direkte Import löst nach Messung Folgendes aus:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

Nicht demonstrierbar: `TransformMatchingAbstractBase` ist eine abstrakte Basisklasse (`get_mobject_key` löst direkt `raise NotImplementedError` aus) und kann nicht direkt abgespielt werden; eine benutzerdefinierte Zuordnung (etwa nach Farbe) erfordert das Ableiten einer Unterklasse und die Implementierung der beiden Hooks. `TransformMatchingStrings` existiert in keiner der beiden aktuellen Engines (siehe den obigen Unterabschnitt und den Rohfehler).

---

Siehe auch: [Erstellen und die Zeichenfamilie](../Erzeugung-und-Entfernung/01-Create-und-die-Zeichenfamilie-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Schreiben und Zurückschreiben](../Text-und-Zahlen/01-Buchstabe-für-Buchstabe-Schreiben-und-Löschen-AddTextLetterByLetter-und-Verwandte.md)
