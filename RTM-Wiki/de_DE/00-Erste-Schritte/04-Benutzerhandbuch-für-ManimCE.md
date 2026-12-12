# Benutzerhandbuch für ManimCE

Wenn du zuvor Animationen mit **ManimCE** (dem `manim`-Kommandozeilenwerkzeug) geschrieben hast, ordnet diese Seite jede Funktion ihrem Gegenstück in Real-Time-Manim zu. **RTM hat kein `manim`-Kommando, keine Kommandozeilen-Flags und liest keine `manim.cfg`.**
## Schnellste Migration (drei Schritte)

1. Ändere den Import von `from manim import ...` zu `from real_time_manim import ...` (RTM liefert ein vollständiges ManimCE 0.21.0 mit — Formen, Farben und Animationen werden **exakt genauso verwendet**);
2. Füge am Anfang jedes `construct` zwei Zeilen hinzu: `win = MLWindow(1920, 1080)` und `win.scene = self`, sowie `win.close()` am Ende;
3. Ersetze das Rendern über die Kommandozeile durch `fast_record_scene(SceneName, out_path="xxx.mp4")`.

## Zuordnungstabelle der Funktionen

| ManimCE | RTM | Hinweise |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | Die Kommandozeile existiert überhaupt nicht; du renderst über Funktionen |
| `from manim import *` | `from real_time_manim import *` | Derselbe Namensraum (RTM liefert ManimCE mit) |
| `self.play(...)` | `win.play(...)` | In RTM läuft die Wiedergabe über das Fenster; `self.play` funktioniert ebenfalls, nachdem das Fenster gebunden wurde, aber Szenenmethoden, die intern `self.play` aufrufen (wie `move_camera`), benötigen zuvor `self.play = win.play` |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` wird aus `real_time_manim.vulkan_bind` importiert (ebenfalls im Top-Level-`from real_time_manim import *` enthalten) |
| `-ql / -qm / -qh / -qp / -qk` | keine | RTM kennt keine Qualitätsstufen: Die Größe legst du mit `MLWindow(w, h)` fest, die Bildrate mit `fps=` |
| `--fps 30` | `fast_record_scene(..., fps=30)` | Ganze Zahl 1–240, einfach so übergeben |
| `-o name` | `out_path="xxx.mp4"` | Übergib direkt einen Dateipfad, der auf `.mp4` endet |
| `--format png` / `-s` (letzten Frame speichern) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | Speichere jeden beliebigen Frame als PNG in O(1); exportiere ein Segment als Verzeichnis von BMPs |
| `--save_sections` / `next_section` | keine (erzeugt keine Dateien) | Teile in mehrere Szenen auf und rendere jede einzeln, oder schneide mit ffmpeg |
| `--renderer cairo/opengl` | keine | RTM verwendet immer Vulkan; keine Wahl |
| `-a, --write_all` | selbst aufrufen | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | Zählt nur Frames; nimmt nichts auf, schreibt keine Dateien |
| `-t, --transparent` | keine | Die Ausgabe ist nie transparent (schwarzer Hintergrund) |
| `manim.cfg` | wird größtenteils nicht gelesen | Nur wenige Schlüssel zählen: `background_color` (die Hintergrundfarbe, änderbar — siehe [Qualität und Ausgabe](../01-Szenen-und-Kameras/Konfiguration/01-Qualität-und-Ausgabe.md)), `seed`, tex-Pfade |
| `Scene.render()` / file_writer | existiert nicht | RTM führt `setup() → construct() → tear_down()` selbst aus |
| `MathTex(...)` | gleicher Name | Mit installiertem typst wird über Typst kompiliert — **kein LaTeX erforderlich**; ohne typst wird auf LaTeX zurückgegriffen |
| `Tex(...)` | gleicher Name | Benötigt immer LaTeX |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | Die interaktive Vorschau wird durch das Frame-Vorschaufenster ersetzt |
| `self.add_sound(...)` | gleicher Name | Funktioniert; `gain` wird in **dB** angegeben, nicht als Multiplikator |
| `%%manim`-Jupyter-Magic | keine | Führe Skripte direkt aus, kein Magic |

Eine zeilenweise Kurzreferenz aller Flags findest du im [ManimCE-CLI-Spickzettel](../01-Szenen-und-Kameras/Konfiguration/04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md).

## Minimale Szenenstruktur

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # erstellt ein RTM-Fenster (die Größe wird zwangsweise auf 1920×1080 korrigiert)
        win.scene = self   # bindet die Szene an das Fenster (erforderlich)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # zeichnet das Quadrat über 1 Sekunde
        win.play(sq.animate.scale(1.5), run_time=1.0)   # vergrößert das Quadrat
        win.play(Wait(0.5))   # wartet 0,5 Sekunden
        win.close()   # schließt das Fenster (erforderlich, sonst landet das Video nie auf der Festplatte)

fast_record_scene(MyScene, "my_scene.mp4")# exportiert nach my_scene.mp4 im Projektverzeichnis
```

Beachte die beiden harten Regeln: Ohne `win.scene = self` schlägt `play` sofort fehl; ohne `win.close()` wird die Videokodierung nie abgeschlossen und die Datei kann leer sein.

## Fehlerzuordnung

| Was du getan hast | Was du siehst | Behebung |
| --- | --- | --- |
| `import manim` vor `import real_time_manim` | `RuntimeWarning` (die Klassenidentitäten stammen vom externen manim) | Importiere immer zuerst `real_time_manim` |
| Ein nacktes Mobject an `play` übergeben | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Packe es in `FadeIn`/`Create`/`Write`, oder verwende zuerst `self.add(...)` |
| `win.scene = self` vergessen | `RuntimeError: win.play() called before the scene was bound...` | Binde es innerhalb von `construct` |
| `win.close()` vergessen | Leere/unvollständige Ausgabedatei | Rufe am Ende `win.close()` auf |
| Einen unbekannten Parameter in `play` gesetzt | Warnung wird ausgegeben: `unsupported keyword(s) ... ignored` | Übergib nur `run_time`/`rate_func`; alles andere gehört in die Animationskonstruktoren |
| `next_section` zum Aufteilen in Abschnitte verwendet | Es kommt nichts heraus | Teile in Szenen auf oder schneide mit ffmpeg |
| `Scene.render()` aufgerufen | Niemand ruft es auf; keine Ausgabe | Verwende `fast_record_scene` / `record_scene` |
| `MathTex` meldet `latex error converting to dvi` | Kein LaTeX und der typst-Weg ist fehlgeschlagen | Installiere `real-time-manim[typst]`, oder prüfe das Escaping der Formel (schreibe sie als Raw-String) |

---

Siehe auch: [Schnellstart](02-Schnellstart.md) · [ManimCE-CLI-Spickzettel](../01-Szenen-und-Kameras/Konfiguration/04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md) · [RTM-Aufnahme- und Fensteroptionen](../01-Szenen-und-Kameras/Konfiguration/05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)
