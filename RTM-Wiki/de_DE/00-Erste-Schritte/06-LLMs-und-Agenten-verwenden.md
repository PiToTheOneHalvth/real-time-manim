# LLMs und Agenten verwenden

real-time-manim ist ein junges Projekt: General-Purpose-LLMs (ChatGPT, Claude usw.) haben fast nichts dazu in ihren Trainingsdaten — aber RTM selbst ist **das Datenmodell von ManimCE + ein Vulkan-Fenster**, ein Modell, das ManimCE schreiben kann, kennt also bereits 90 % der Arbeit. Es fehlt nur die RTM-Schale. Diese Seite zeigt, wie Sie dem Modell diese Schale zuführen: Mit dem richtigen Kontext läuft der RTM-Code, den es schreibt, meist beim ersten Versuch.

## 1. Was Ihr Modell weiß und was nicht

| Das weiß es bereits | Das nicht (RTM-spezifisch) |
| --- | --- |
| Alle ManimCE-Klassen, Animationen, Farben (RTM bündelt ManimCE 0.21.0 — der Namespace ist identisch) | Die Fensterschicht: `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Python schreiben, Tracebacks lesen | RTM hat **keine manim-CLI** — gerendert wird über `fast_record_scene` |
| Alles aus generischen Manim-Tutorials | RTM-Regeln: fest 1920×1080@60, Vulkan, Typst-Routing |

Unterm Strich: **Lassen Sie es ManimCE nicht neu lernen — füllen Sie nur die RTM-Schicht auf**. Hier ist sie.

## 2. Diesen Kontextblock einfügen

Für jedes Modell (Web-Chat, Claude Code, Codex — alle funktionieren) fügen Sie diesen Block vor der ersten Anfrage ein. Englisch wird empfohlen — die agentenorientierten Referenzdokumente sind auf Englisch:

```text
You are writing real-time-manim (RTM) code. RTM is a Vulkan real-time rendering
backend for ManimCE: it bundles ManimCE 0.21.0 and re-exports the whole namespace,
so every ManimCE class/animation works — but the driving layer is different.

Hard facts (do not contradict these):
- Import name: real_time_manim (underscores). Never write real-time-manim (the
  pip package name, hyphens) in an import. Always import real_time_manim first.
- There is NO manim CLI. Render from Python:
    fast_record_scene(SceneClass, "out.mp4")   # offline, no window, frame-exact
    record_scene(SceneClass, "out.mp4")        # visible window, wall-clock
- Every scene must create an MLWindow inside construct():
    win = MLWindow(1920, 1080)   # size is force-corrected to 1920x1080
    win.scene = self           # REQUIRED binding
    win.play(...)              # playback goes through the window, not self.play
    win.close()                # REQUIRED, or nothing is flushed
- Output is fixed at 1920x1080 @ 60 fps: no -ql/-qm quality flags, no --fps,
  no transparent output, manim.cfg is mostly not read.
- MathTex compiles via Typst when the typst extra is installed (no LaTeX needed);
  Tex always needs LaTeX.
- Reference (read before coding, in this order): RTM-Wiki/agent/README.md first,
  then the domain file (runtime, scene-camera, mobject, animation-transform,
  animation-motion, geometry, text, coords-charts, three-d, graph-vector, utils),
  then gotchas.md for errors, patterns.md for recipes.
```

### Erläuterung

- Die erste Zeile stellt die Beziehung RTM–ManimCE her: Das Modell behandelt RTM nicht als unbekannte Bibliothek, sondern als „den Stack, den es schon kennt + eine Fensterschicht“;
- Die „Hard facts“ sind alles harte Vorgaben (siehe [Aufnahmemethoden](03-Aufnahmemethoden.md) und die Parametertabellen in jedem Kapitel) — damit erfindet das Modell kein nicht existierendes `manim -qh`;
- Der letzte Absatz ist eine Leseliste: Die Referenz vor dem Programmieren zu lesen ist besser als Trial-and-Error.

## 3. Auf das Agenten-Wiki verweisen

Das Repository enthält eine vollständige **agentenorientierte kompakte Referenz**: `RTM-Wiki/agent/`, 14 Dateien, die alle Kapitel 00–08 sowie einen Fehlerkatalog und Rezepte abdecken:

| Datei | Behandelt |
| --- | --- |
| `README.md` | Überblick: Fakten, harte Vorgaben, Einstiegspunkte, Ausführungsmodi, Lesereihenfolge (**zuerst lesen**) |
| `runtime.md` | Installation, Ausführung, MLWindow, Aufnahme, beliebige Frames, Timeline |
| `scene-camera.md` | Szenen-Lebenszyklus, play/wait, zum Bildschirm hinzufügen, spezielle Szenen, Kameras, config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | Domänenreferenzen (passend zu den Kapiteln 01–08 dieses Handbuchs) |
| `gotchas.md` | Fehlerkatalog: Fehler → Ursache → Lösung (vor dem Debuggen lesen) |
| `patterns.md` | Copy-and-paste-Rezepte: Szenen-Gerüste, updater, Kameras, 3D, Diagramme… |

Zwei Wege, es zuzuführen:

1. **Der Agent läuft im Repository** (Claude Code / Codex / Hermes): nichts tun — die `AGENTS.md` im Repo-Root leitet sie automatisch zu `RTM-Wiki/agent/README.md`;
2. **Web-Chat**: Er kann das Repository nicht lesen; der Block aus Abschnitt 2 genügt. Für mehr fügen Sie danach die ganze `agent/README.md` ein.

## 4. Das minimale Szenen-Gerüst

Lassen Sie den Agenten mit diesem Gerüst beginnen, statt von Grund auf zu schreiben:

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window (size is force-corrected to 1920x1080)
        win.scene = self   # bind the scene to the window (required)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # draw the square over 1 second
        win.play(Wait(0.5))   # wait 0.5 seconds
        win.close()   # close the window (required, otherwise nothing is flushed)

fast_record_scene(MyScene, "out.mp4")# export to out.mp4 in the project directory
```

### Erläuterung

- Das Gerüst besteht aus vier Dingen: **Fenster erzeugen, Szene binden, play, schließen** — ohne `win.scene = self` wirft `play` sofort einen Fehler; ohne `win.close()` ist die Datei möglicherweise leer;
- `fast_record_scene` rendert offline: kein Fenster, frame-genau, wenige Sekunden pro Durchlauf (siehe [Aufnahmemethoden](03-Aufnahmemethoden.md)).

## 5. Fehler, die Agenten häufig machen

| Geschrieben | Was Sie sehen | So antworten Sie |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTM hat keine CLI; verwenden Sie `fast_record_scene(Hello, "out.mp4")` |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (Klassenidentitäten aus der externen Kopie) | Immer zuerst `import real_time_manim` |
| `import real-time-manim` | `SyntaxError` | Der Importname ist `real_time_manim` (Unterstriche) |
| `win.scene = self` vergessen | `RuntimeError: win.play() called before the scene was bound...` | Innerhalb von `construct` binden |
| `win.close()` vergessen | Leere/unvollständige Ausgabedatei | Am Ende `win.close()` aufrufen |
| Nacktes Mobject an `win.play` übergeben | `TypeError: Unexpected argument ... passed to MLWindow.play()` | In `FadeIn`/`Create`/`Write` einwickeln |
| Flags `-ql` / `--fps 30` / `-t` | Sie existieren nicht | Ausgabe ist fest auf 1920×1080@60, nur eine Qualität |
| Eine erfundene RTM-API, die es nicht gibt | `AttributeError` | Die passende Datei in `RTM-Wiki/agent/` lesen lassen oder im Quellcode greppen |

## 6. Workflow: Den Code selbst ausführen lassen

`fast_record_scene` öffnet kein Fenster und rendert in Sekunden, daher ist die Schleife „schreiben → ausführen → Fehler lesen → beheben“ sehr schnell:

1. Fügen Sie den Block aus Abschnitt 2 + Ihre Anfrage ein (ein Agent, der das Repository lesen kann, sollte zuerst `AGENTS.md` lesen);
2. Lassen Sie ihn `python xxx.py` selbst ausführen (Claude Code / Codex können Befehle ausführen);
3. Schlägt es fehl, fügen Sie den Traceback wortwörtlich zurück ein — er kann ihn lesen, und die Einträge in `gotchas.md` werden passen;
4. Ein Web-Chat kann keinen Code ausführen: Sie führen ihn aus und fügen den Traceback zurück ein — gleicher Effekt.

---

Siehe auch: [Installation](01-Installation.md) · [Schnellstart](02-Schnellstart.md) · [Aufnahmemethoden](03-Aufnahmemethoden.md) · [Leitfaden für ManimCE-Nutzer](04-Benutzerhandbuch-für-ManimCE.md)