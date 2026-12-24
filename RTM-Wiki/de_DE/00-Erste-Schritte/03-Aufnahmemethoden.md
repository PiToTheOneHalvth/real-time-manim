# Aufnahmemethoden

real-time-manim hat **keine Kommandozeile** — Sie rendern über Python-Funktionsaufrufe. Die drei Methoden entsprechen drei verschiedenen Antworten auf „Was werden Sie sehen“:

| Methode | Was Sie sehen | Ausgabe | Frame-genau? | Verwenden für |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | Nichts erscheint; der Fortschritt wird in der Konsole ausgegeben | mp4 | Ja | Batch-Rendering, der tägliche Standard |
| `record_scene` | Ein Fenster erscheint und spielt die Animation tatsächlich ab | mp4 | Nein (Echtzeit/Wall-Clock) | Rendern, während Zuschauer zusehen |
| `FramePreview` | Ein statisches Fenster + eine Steuerleiste; Frame für Frame durchblättern | None (PNGs können gespeichert werden) | Ja | Animationen abstimmen, einen Frame finden |

Details finden Sie unten.

## 1. `fast_record_scene` — schnelle Offline-Aufnahme (kein Fenster)

Das Fenster **erscheint niemals**; RTM liest den Vulkan-Framebuffer Frame für Frame im Hintergrund aus und speist ihn direkt an ffmpeg. Dies ist der schnellste Weg und er ist frame-genau. Verwenden Sie ihn für Batch-Rendering und skriptgesteuerte Ausgabe.

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Szene an das Fenster binden
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # einen Kreis über 1 Sekunde einblenden
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # den Kreis nach rechts bewegen
        win.play(Wait(0.5))   # 0,5 Sekunden warten
        win.close()   # das Fenster schließen

fast_record_scene(Demo, "demo.mp4")# nach demo.mp4 im Projektverzeichnis exportieren
```

**Was Sie sehen werden**: nichts auf dem Bildschirm; die Konsole gibt der Reihe nach aus:

```
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

Die erste Zeile ist die Aufnahme-Pipeline: 1920×1080 ist die Größe, die das `MLWindow` in der Szene anfordert (und zugleich der Standardwert). **Unter macOS läuft dieser Weg standardmäßig über VideoToolbox** (die Logzeile lautet `[FastRecord] VideoToolbox: ...`, ffmpeg wird nicht durchlaufen); erst mit `RTM_MAC_VT=0` geht es zurück auf die obige x264-Pipeline (die Logzeile lautet dann wieder `[FastRecord] Pipe: ...`).

`150 frames` = eine 2,5-Sekunden-Animation × 60 fps — **jeder Frame landet exakt auf der Festplatte**, passend zu den Dauern in den `win.play`-Aufrufen.

Häufige Parameter: `out_path` (standardmäßig `~/Downloads/output.mp4`, wenn weggelassen), `hidden=False` (**lässt das Fenster während des Renderns erscheinen und bleibt trotzdem frame-genau** — verwenden Sie dies, wenn Sie zusehen und trotzdem ein exaktes Video benötigen), `fps=` (jede ganze Zahl von 1–240). Alle Parameter: [RTM record and window options](../01-Szenen-und-Kameras/Konfiguration/05-RTMs-Aufzeichnungs-und-Fensteroptionen.md).

## 2. `record_scene` — Live-Aufnahme mit sichtbarem Fenster (Sie sehen das Fenster)

Das Fenster **erscheint tatsächlich** und die Animation wird in Echtzeit abgespielt, während ein Hintergrund-Thread Frames nach der Echtzeituhr abgreift und daraus ein mp4 zusammensetzt. Verwenden Sie dies, wenn Sie gleichzeitig rendern und anderen etwas zeigen möchten.

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Szene an das Fenster binden
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # einen Kreis über 1 Sekunde einblenden
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # den Kreis nach rechts bewegen
        win.play(Wait(0.5))   # 0,5 Sekunden warten
        win.close()   # das Fenster schließen

record_scene(Demo, "demo_live.mp4")# das Fenster erscheinen und live abspielen lassen, Aufnahme nach demo_live.mp4
```

**Was Sie sehen werden**: ein echtes Fenster erscheint und spielt die Animation bis zum Ende ab (zu Beginn `[Record] Recording to ... at 60 fps`, am Ende `[Record] Captured N frames in X.Xs ... encoding ...`). Die Dauer des aufgezeichneten mp4 entspricht der tatsächlichen Wiedergabe.

> Hinweis: `record_scene` erfasst **Bild für Bild** — der Render-Thread liest pro gezeichnetem Frame einmal den Framebuffer und speist ihn direkt in den Encoder; die Frame-Anzahl entspricht daher dem Offline-Rendering (auf dieser Maschine gemessen: 150 Frames / 2,50 s, so lang wie der Offline-Clip oben). Dafür braucht es ein sichtbares Fenster und die Wiedergabe läuft in Echtzeit; für exakte, reproduzierbare Ausgabe ohne Fenster `fast_record_scene` verwenden.

## 3. `FramePreview` — Frame-Vorschau (durchblättern, kein Video)

Es erscheint ein **statisches Fenster + eine Steuerleiste**, die standardmäßig nichts abspielt. Ziehen Sie den Schieberegler (oder wechseln Sie in den Eingabemodus, geben Sie eine Frame-Nummer oder Zeit ein bzw. tippen Sie im Terminal), und dieser Frame **erscheint sofort** im Fenster — kein erneutes Abspielen ab Frame 0, kein Vorab-Rendern des gesamten Videos.

Nehmen Sie die Datei aus Abschnitt 1, ersetzen Sie die letzte Zeile `fast_record_scene(Demo, "demo.mp4")` durch den folgenden Ausschnitt (lassen Sie die `Demo`-Szene unverändert) und fügen Sie oben in der Datei einen Import hinzu:

```python
from real_time_manim import FramePreview   # oben in der Datei hinzufügen

FramePreview(Demo).run()   # das Frame-Vorschaufenster öffnen (Standard: Schieberegler)
```

**Was Sie sehen werden**: ein Videofenster mit einer direkt darunterliegenden 64 px hohen, hart begrenzten monochromen Steuerleiste (transparent-weißes RTM-Logo, quadratischer Schieberegler, weißes SAVE PNG, dunkles QUIT); die untere Zeile zeigt live `Frame 0 / 150  ·  t = 0.000 s` und rechts das PNG-Ziel `SAVE → <out_dir>`. Ziehen Sie den Schieberegler, um einen beliebigen Frame abzutasten; der Schieberegler-Modus unterstützt außerdem die Tastatur (`←/→` schrittweise, `Leertaste` abspielen, `S` PNG speichern, `Q` beenden). Im Eingabefeld-Modus (`controls="input"`, Textfeld + Jump / Save PNG / Quit) können Sie eingeben:

| Eingabe | Bedeutung |
| --- | --- |
| `120` / `120f` | zu Frame 120 springen |
| `1.5` / `1.5s` | zu 1,5 Sekunden springen |
| `+10` / `-1` | N Frames vor-/zurückspulen ab dem aktuellen Frame |
| `s` | den aktuellen Frame als PNG speichern (Standardverzeichnis `frames/`) |
| `p` | ab dem aktuellen Frame abspielen (jede Eingabe unterbricht) |
| `q` | beenden |

Eingabefeld-Modus: `FramePreview(Demo, controls="input").run()`.

Die Steuerleiste ist unter Windows / macOS ein natives Fenster und **unter Linux ebenfalls vorhanden**: ein in der Größe veränderbares X11-Fenster (gezeichnet mit dem bereits im Paket enthaltenen pyglet + Pillow), das ein Kachel-Fenstermanager in das Layout einordnen kann, statt andere Fenster zu verdecken; ohne GL/X11-Sitzung oder mit `--no-bar` fällt sie automatisch auf Terminal-Eingabe zurück.

Sie lässt sich auch ohne Skript öffnen (`Hello` ist eine Szenenklasse in `my_scene.py`):

```bash
python -m real_time_manim.preview my_scene:Hello            # ab Frame 0
python -m real_time_manim.preview my_scene:Hello --at 300   # direkt bei Frame 300 stehen bleiben
python -m real_time_manim.preview my_scene:Hello --controls input --pos 40,40
```

`--out DIR` ist das Verzeichnis, in das `s` / `Save PNG` die PNGs schreibt (Standard `frames/` relativ zum aktuellen Verzeichnis; die Leiste zeigt den aufgelösten Pfad), `--fps` legt fest, wie Frame-Nummern und Sekunden umgerechnet werden, `--quiet` druckt weniger.

Um einen bestimmten Frame direkt aus einem Skript abzugreifen und zu speichern (ohne Steuerleiste), hängen Sie den dahinterliegenden `FrameServer` an die `Demo`-Szene aus Abschnitt 1 an (fügen Sie ebenfalls den Import oben in der Datei hinzu):

```python
from real_time_manim import FrameServer   # oben in der Datei hinzufügen

fs = FrameServer(Demo)            # construct() einmal ausführen, ohne etwas zu zeichnen
fs.save_frame(1.5, "frame_1.5.png")# den Frame bei 1,5 Sekunden als PNG speichern (~10 ms, jeder Frame ist genauso schnell)
fs.close()
```

---

**Zusammenfassung**: für die tägliche Ausgabe `fast_record_scene`; um anderen das Rendern live zu zeigen, `record_scene` (oder `fast_record_scene(hidden=False)` — ein Fenster erscheint, aber das Ergebnis bleibt frame-genau); zum Abstimmen von Animationen und Auffinden eines Frames `FramePreview` / `FrameServer`.

Siehe auch: [Installation](01-Installation.md) · [RTM record and window options](../01-Szenen-und-Kameras/Konfiguration/05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)
