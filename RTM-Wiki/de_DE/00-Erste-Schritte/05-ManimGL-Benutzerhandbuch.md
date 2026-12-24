# ManimGL-Benutzerhandbuch

Wenn Sie zuvor Animationen mit **ManimGL** (3b1bs interaktive `manimgl`-Version) geschrieben haben, ordnet diese Seite dessen Funktionen ihren Gegenstücken in Real-Time-Manim zu. RTM ist eine **Echtzeit-Rendering-Engine** wie manimGL (manimGL verwendet OpenGL; RTM verwendet Vulkan und ist etwa 1,9–2,8× schneller), doch das Interaktionsmodell ist völlig anders: RTM hat **keine `manimgl`-Kommandozeile, kein `embed` mitten in der Animation und kein Live-Code-Reload** — die Interaktion wird durch das „Frame-Vorschaufenster“ ersetzt.

## Funktionszuordnungstabelle

| ManimGL | RTM | Hinweise |
| --- | --- | --- |
| `manimgl scene.py` (öffnet ein Fenster und spielt die Animation ab) | `construct` des Skripts direkt ausführen oder `FramePreview(S).run()` | In RTM wird das Fenster von `MLWindow` innerhalb von `construct` erstellt |
| `manimgl scene.py -w` (Video schreiben) | `fast_record_scene(S, out_path="out.mp4")` | Offline-Schnellrender, frame-genau |
| `manimgl scene.py -w -o` (automatisches Öffnen nach dem Schreiben) | die MP4-Datei selbst öffnen | Kein automatisches Öffnen |
| `-l / -m / -h`-Qualitätsstufen | keine | RTM kennt keine Stufen: Standard 1920×1080@60; eine andere Größe/Bildrate wählen Sie mit `MLWindow(w, h, fps=)` oder `fast_record_scene(..., width=, height=, fps=)` |
| `self.embed()` (springt mitten in der Animation in eine Python-REPL) | keine | Um „an einem Frame anzuhalten“, verwendet man das Scrubben in `FramePreview` |
| Popup-Eingabefeld von `self.wait()` | `p` (Abspielen) / `s` (PNG speichern) / `q` (Beenden) in `FramePreview` | Kein Eingabefeld innerhalb der Szene |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | Beibehalten; wirkt aber nur bei Vorwärtswiedergabe (unsicher beim Scrubben) |
| Live-Code-Reload (Live-Bearbeitung) | keine | Bearbeiten und das Skript anschließend erneut ausführen |
| `%%manim -w`-IPython-Magic | keine | Skripte direkt ausführen, ohne Magic |
| `config.renderer = "opengl"` | keine | RTM verwendet immer Vulkan; keine Wahlmöglichkeit |
| `-s, --skip_animations` (zum Ende springen) | `FrameServer.save_frame(fs.duration, path)` | Jeder Frame in O(1), auch der letzte |
| `gui`-Panel (pyqt-Widgets) | keine | Die einzige Steuerleiste ist die der Frame-Vorschau (Textfeld / Schieberegler) |
| `self.add_sound(...)` | gleicher Name | Funktioniert; `gain` wird in **dB** angegeben |
| `from manimlib import *` | `from real_time_manim import *` | RTMs Namensraum ist **ManimCE 0.21.0**, nicht manimGLs `manimlib` — Klassen- und Animationsnamen sind weitgehend gleich; bei abweichenden Details gilt CE |

## Minimale Szenenstruktur

In manimGL ruft `construct` direkt `self.play(...)` auf; in RTM kommt ein zusätzliches Fensterobjekt hinzu:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster (Standard 1920×1080@60; mit w, h, fps= andere Werte)
        win.scene = self   # bindet die Szene an das Fenster (erforderlich)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # blendet einen Kreis über 1 Sekunde ein
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # verschiebt den Kreis nach rechts
        win.play(Wait(0.5))   # wartet 0,5 Sekunden
        win.close()   # schließt das Fenster (erforderlich, sonst landet das Video nie auf der Festplatte)

fast_record_scene(MyScene, "my_scene.mp4")# exportiert nach my_scene.mp4 im Projektverzeichnis
```

Wie in manimGL sind Animationen reine Funktionen von `alpha` (der Zeit), sodass jeder Frame sofort berechnet werden kann — der Einstiegspunkt hat sich lediglich von „Code-Reload + `embed`“ auf den Scrubber der [Frame-Vorschau](03-Aufnahmemethoden.md) verlagert.

## Fehlerzuordnung

| Was getan wurde | Was angezeigt wird | Behebung |
| --- | --- | --- |
| `import manimlib` oder `import manim` vor `import real_time_manim` | `RuntimeWarning` (die Klassenidentitäten stammen aus der externen Kopie) | `real_time_manim` immer zuerst importieren |
| `self.embed()` / `interactive_embed` verwendet | Attribut existiert nicht | `FramePreview` verwenden, um Frames zu finden |
| `win.scene = self` vergessen | `RuntimeError: win.play() called before the scene was bound...` | Innerhalb von `construct` binden |
| `win.close()` vergessen | Leere/unvollständige Ausgabedatei | Am Ende `win.close()` aufrufen |
| Ein reines Mobject an `play` übergeben | `TypeError: Unexpected argument ... passed to MLWindow.play()` | In `FadeIn`/`Create` einbetten oder zuerst `self.add(...)` aufrufen |
| Nur in manimGLs `manimlib` vorhandene Klassen verwendet | Nicht importierbar oder verhält sich anders | Die Klassennamen von ManimCE 0.21.0 verwenden (das ist RTMs Namensraum) |

---

Siehe auch: [Schnellstart](02-Schnellstart.md) · [Aufnahmemethoden](03-Aufnahmemethoden.md) · [ManimCE-Benutzerhandbuch](04-Benutzerhandbuch-für-ManimCE.md)
