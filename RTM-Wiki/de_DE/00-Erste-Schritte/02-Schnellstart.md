# Schnellstart

Diese Seite führt schnell in real-time-manim ein: die erste Szene, Transformationen und eine Animation, die `Hello, world!` in `Hello, real-time-manim!` verwandelt. Es wird dringend empfohlen, die Installationsanleitung abzuschließen und real-time-manim zum Laufen zu bringen, bevor diese Seite gelesen wird, damit beim Lesen mitgearbeitet werden kann.

## Einen Kreis rendern

1. In einem Projekt mit installiertem real-time-manim eine neue Datei anlegen (beispielsweise `main.py`)
2. Den folgenden Code in die Datei kopieren

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Szene an das Fenster binden
        circle = Circle()# einen Kreis erstellen
        circle.set_fill(PINK, opacity=0.5)  # Füllung und Deckkraft des Kreises festlegen
        win.play(FadeIn(circle), run_time=1.0)   # den Kreis über 1 Sekunde einblenden
        win.close()   # das Fenster schließen

fast_record_scene(CreateCircle)# das Video nach ~/Downloads/output.mp4 exportieren
```

3. Ein Terminal öffnen, die virtuelle Umgebung aktivieren (in VS Code wird empfohlen, `source .venv/bin/activate` auszuführen) und dann ausführen:

```bash
python main.py
```

4. `~/Downloads/output.mp4` öffnen; dort ist das gerenderte Video zu sehen.

### Erklärung

Die einzelnen Teile werden im Folgenden erläutert.

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

In diesem Ausschnitt befindet sich der Hauptcode in `construct(self)` – das heißt, die Methode `construct` der Klasse `Scene` wird überschrieben. Innerhalb von `construct` können Objekte, Animationen und visuelle Effekte hinzugefügt werden: Hier wird das eigentliche Animationsprogramm der Bibliothek `real-time-manim` geschrieben.

```python
win = MLWindow(1920, 1080)
win.scene = self
```

Diese beiden Zeilen erstellen das RTM-Fenster und binden die aktuelle Szene daran (diese beiden Zahlen sind die Ausgabegröße — 1920×1080 als Standard, und jede gerade Kante von 320 bis 7680 px wird so übernommen). In `real-time-manim` werden Fenster von dem Vulkan-basierten `MLWindow` gerendert – der Python-`cairo renderer` wurde vollständig durch die Vulkan-Engine ersetzt, was das Rendern beschleunigt.

```python
circle = Circle()# einen Kreis erstellen
circle.set_fill(PINK, opacity=0.5)  # Füllung und Deckkraft des Kreises festlegen
```

Hier wird der Kreis an den Variablennamen `circle` gebunden, sodass die Animation über diesen Namen gesteuert werden kann. Jedem Objekt können außerdem Eigenschaften zugewiesen werden (wie der Aufruf `.set_fill` hier), die sein Aussehen verändern.

```py
win.play(FadeIn(circle), run_time=1.0)   # den Kreis über 1 Sekunde einblenden
```

Dies ist der zentrale Aufruf zum Rendern der Animation: ein `FadeIn`, das den Kreis in den Frame einblendet. Die Animation kann durch eine andere ersetzt werden; ihre Dauer wird durch den nachgestellten Parameter festgelegt (hier `run_time=1.0`).

## Die Animation `Hello, world! → Hello, real-time-manim` rendern

1. Den folgenden Code am Ende der Datei ergänzen

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Szene an das Fenster binden
        text = Text("Hello, world!")# einen Text erstellen
        win.play(FadeIn(text), run_time=1.0)   # den Text über 1 Sekunde einblenden
        text2 = Text("Hello, real-time-manim!")# einen zweiten Text erstellen
        win.play(Transform(text, text2), run_time=2.0)   # über 2 Sekunden in den zweiten Text transformieren
        win.play(Wait(0.5))   # 0,5 Sekunden warten
        win.close()   # das Fenster schließen

fast_record_scene(HelloWorld, "hello.mp4")# das Video als hello.mp4 im Projektverzeichnis exportieren
```

2. Erneut in der virtuellen Umgebung ausführen

```bash
python main.py
```

3. `hello.mp4` im Projektverzeichnis öffnen; dort ist zu sehen, wie der Text von `Hello, world!` in `Hello, real-time-manim!` übergeht.

### Erklärung

```python
text = Text("Hello, world!")# einen Text erstellen
```

Hier wird der Text an den Variablennamen `text` gebunden; `Text` wandelt eine Zeichenkette in ein Textobjekt (ein mobject) um. Wie `circle` im vorherigen Abschnitt kann das Textobjekt über diesen Variablennamen gesteuert und mit Eigenschaften wie `.set_fill` versehen werden.

```python
win.play(Transform(text, text2), run_time=2.0)   # über 2 Sekunden in den zweiten Text transformieren
```

Dies ist das Herzstück dieses Abschnitts: `Transform` wandelt das erste Objekt in das zweite um. Hier geht `text` fließend von `Hello, world!` in `Hello, real-time-manim!` über; die Dauer der Umwandlung wird durch den nachgestellten Parameter `run_time=2.0` festgelegt, genau wie im vorherigen Abschnitt.
