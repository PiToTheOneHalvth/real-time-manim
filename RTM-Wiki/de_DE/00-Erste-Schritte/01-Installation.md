# Installation

Diese Seite führt Sie durch die Installation aller Abhängigkeiten von real-time-manim. real-time-manim läuft unter **Windows 10/11**, **macOS** und **Linux** (X11, oder ein Wayland-Desktop über XWayland). Das Paket ist plattformspezifisch: Die Wheels für Windows und macOS (Apple Silicon) bringen die native Bibliothek mit; unter Linux installiert PyPI aus dem sdist, das bereits eine vorgebaute x86-64-`vulkan_core.so` enthält (ein Linux-x86-64-Wheel liegt außerdem jedem GitHub-Release bei); auf anderen Plattformen oder Architekturen bauen Sie sie einmal, wie unten beschrieben. Python 3.11 oder neuer ist erforderlich.

Sobald alles hier installiert ist, lesen Sie [Schnellstart](02-Schnellstart.md), um Ihre erste Animation zu rendern.

## Die Installationsliste

| Abhängigkeit | Wofür es benötigt wird | Erforderlich? |
| --- | --- | --- |
| Python 3.11+ | Der Interpreter, der real-time-manim ausführt | Erforderlich |
| real-time-manim | RTM selbst (bringt sein eigenes ManimCE 0.21.0 mit — **manim nicht separat installieren**) | Erforderlich |
| Vulkan (MoltenVK unter macOS) | Die Rendering-Engine von RTM | Erforderlich |
| ffmpeg | Fügt die Frames beim Aufnehmen zu einer mp4 zusammen | Für Videoaufnahmen erforderlich |
| typst | Kompilierungs-Backend für `MathTex`-Formeln (damit benötigen Sie für Formeln kein LaTeX) | Optional |
| LaTeX (TeX Live / MacTeX / MiKTeX) | Immer für `Tex`-Textformeln erforderlich; außerdem für `MathTex` ohne typst erforderlich | Optional |

## 1. Python installieren

Laden Sie **Python 3.11 oder höher** von [python.org](https://www.python.org/downloads/) herunter und installieren Sie es; aktivieren Sie während der Installation (Windows) das Kontrollkästchen „Add Python to PATH“.

Überprüfen Sie dies in einem Terminal:

```bash
python3 --version
```

Wenn eine Version (3.11 oder höher) ausgegeben wird, können Sie fortfahren.

## 2. Virtuelle Umgebung erstellen (empfohlen)

Wir empfehlen, jedem real-time-manim-Projekt eine eigene virtuelle Umgebung zu geben, damit seine Pakete nicht mit anderen Projekten kollidieren:

```bash
python3 -m venv .venv   # virtuelle Umgebung im Projektverzeichnis erstellen
```

Aktivieren Sie sie vor jeder Verwendung (das Terminal von VS Code bietet an, sie für Sie zu aktivieren):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. real-time-manim installieren

```bash
pip install real-time-manim            # nur das Paket
pip install "real-time-manim[typst]"   # Paket + typst (empfohlen: MathTex-Formeln ohne LaTeX)
```

Das Extra `[typst]` installiert außerdem `typst>=0.14`, danach funktioniert `MathTex` ohne Weiteres. LaTeX benötigen Sie nur, wenn Sie `Tex` (ganzzeilige Textformeln) verwenden.

### Vulkan unter Windows

Das Windows-Wheel enthält `vulkan_core.dll` — **Sie benötigen kein separates Vulkan SDK**. Vulkan-Treiber stammen von Ihrem GPU-Treiber: Aktualisieren Sie einfach den Grafiktreiber von NVIDIA / AMD / Intel auf die neueste Version. Das Vulkan SDK benötigen Sie nur, wenn Sie die nativen Teile von RTM selbst kompilieren möchten (`native/build.ps1`).

### Vulkan unter macOS (MoltenVK)

macOS hat kein natives Vulkan; RTM läuft über **MoltenVK** (eine Übersetzungsschicht von Vulkan → Metal):

```bash
brew install molten-vk   # MoltenVK mit Homebrew installieren
```

PyPI veröffentlicht ein vorgebautes macOS-arm64-Wheel (Apple Silicon), das `pip install` direkt verwendet. Auf einem Intel-Mac oder bei einem nicht passenden Plattform-Tag fällt pip möglicherweise auf das sdist zurück: Das sdist enthält die nativen Quellen plus eine vorgebaute arm64-`vulkan_core.dylib`, sodass Apple Silicon das Wheel lokal bauen kann; auf einem Intel-Mac bauen Sie die x86_64-`vulkan_core.dylib` vor der Installation mit `bash native/build_mac.sh` neu. Wenn dieser Build auf Apple Silicon fehlschlägt, versuchen Sie es erneut mit dieser Umgebungsvariable:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

Das Bauen der nativen Bibliothek aus dem Quellcode erfolgt mit `bash native/build_mac.sh` (nur für die Repository-Entwicklung erforderlich).

### Vulkan unter Linux (X11/XCB)

Der Linux-Renderer öffnet sein X11-Fenster über XCB, daher funktioniert jede Desktop-Umgebung — ein Wayland-Desktop ebenso, über XWayland.
Installieren Sie zuerst den Vulkan-Loader und die X-Client-Bibliothek:

```bash
# Debian / Ubuntu
sudo apt install libvulkan1 libxcb1

# Fedora
sudo dnf install vulkan-loader libxcb

# Arch
sudo pacman -S vulkan-icd-loader libxcb
```

Auf PyPI gibt es noch kein Linux-Wheel: `pip install` verwendet das sdist, das bereits eine vorgebaute x86-64-`vulkan_core.so` enthält; mit den oben installierten Laufzeitbibliotheken ist die Installation also vollständig — kein Build-Schritt nötig. Jedes GitHub-Release hängt außerdem ein Linux-x86-64-Wheel an. Die Shared Library nur auf einer anderen Architektur oder dann bauen, wenn Sie am Renderer selbst arbeiten:

```bash
sudo apt install build-essential libvulkan-dev libxcb1-dev   # Compiler + Header
bash native/build_linux.sh --install                          # -> real_time_manim/vulkan_core.so
```

`native/build_linux.sh` ist zu `build.ps1` / `build_mac.sh` gleichwertig: Es kompiliert dieselben Quelldateien
mit `cc -fPIC -shared`, linkt gegen `-lvulkan -lxcb`, das Ergebnis liegt in `dist/release/vulkan_core.so`
(mit `--install` wird es in das Paketverzeichnis kopiert). Die SPIR-V-Shader liegen bereits im Repository bei,
ein Shader-Compiler ist nicht nötig.

**Eine Desktop-Sitzung ist Voraussetzung.** Auf einem Rechner ohne Bildschirm — Server, Container, reine SSH-Sitzung — hat das Fenster keinen Platz und RTM bricht direkt ab:

```
RuntimeError: no X11 display: DISPLAY is unset, so the renderer cannot open a window.
real-time-manim needs a desktop session; on a headless machine run it under Xvfb ...
```

Für den kopflosen Export von Frames verwenden Sie Xvfb:

```bash
Xvfb :99 -screen 0 1920x1080x24 &
DISPLAY=:99 python scene.py
```

Hinweis zur Grafikkarte: Der Vulkan-Treiber kommt von Ihrem Grafiktreiber (Mesa oder Hersteller); ein Software-Treiber (Mesa `lavapipe`) funktioniert ebenfalls,
die CI des Projekts rendert ihre Frames genau so auf einem Rechner ohne GPU.

## 4. ffmpeg installieren (für Videoaufnahmen erforderlich)

Beim Aufnehmen ist RTM auf ffmpeg angewiesen, um die Frames zu einer mp4 zusammenzusetzen, daher muss ffmpeg in Ihrem `PATH` liegen:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget oder von der offiziellen Website herunterladen und zu PATH hinzufügen
winget install ffmpeg
```

```bash
# Linux
sudo apt install ffmpeg
```

Überprüfen Sie:

```bash
ffmpeg -version
```

## 5. (Optional) LaTeX installieren

Wenn typst installiert ist, benötigt `MathTex` (Inline-Formeln) kein LaTeX; aber `Tex` (ganzzeiliger Formeltext) benötigt **immer** LaTeX:

| Plattform | Installation | Größe |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (oder das schlanke BasicTeX) | Groß (mehrere GB) |
| Windows | [TeX Live](https://tug.org/texlive/) oder MiKTeX installieren | Groß |

Wenn Sie kein `Tex` schreiben und nur `MathTex` + typst verwenden, überspringen Sie diesen Abschnitt.

## 6. Installation überprüfen

Speichern Sie den folgenden Code als `main.py` und führen Sie ihn aus; wenn dabei eine mp4 entsteht, funktioniert die gesamte Kette:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # die Szene an das Fenster binden
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # den Text über 1 Sekunde einblenden
        win.close()   # das Fenster schließen

fast_record_scene(Hello, "hello.mp4")# nach hello.mp4 im Projektverzeichnis exportieren
```

```bash
python main.py
```

Wenn es funktioniert, erscheint `hello.mp4` im Projektverzeichnis und die Konsole gibt `[FastRecord] Saved: ...` aus.

## Häufige Fehler

| Fehler | Ursache | Behebung |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll / .so / .dylib not found...` | Fehlende native Bibliothek | Windows / Linux: das Paket neu installieren (unter Linux können Sie auch `bash native/build_linux.sh --install` ausführen); macOS: `bash native/build_mac.sh` ausführen und anschließend neu installieren |
| `RuntimeError: Vulkan_Init failed` | Initialisierung des Vulkan-Geräts/-Treibers fehlgeschlagen | GPU-Treiber aktualisieren (macOS: bestätigen, dass `brew install molten-vk` erfolgreich war) |
| `[Record] ffmpeg not found` | ffmpeg liegt nicht im PATH | ffmpeg wie in Abschnitt 4 installieren |
| `latex error converting to dvi` | `Tex`/`MathTex` ohne LaTeX verwendet | LaTeX installieren oder typst für `MathTex` installieren (Abschnitt 3) |

> Hinweis: real-time-manim **liefert** ManimCE 0.21.0 mit — installieren Sie `manim` nicht separat und führen Sie `import manim` nicht vor `import real_time_manim` aus (dadurch würde RTM die externe manim-Kopie verwenden). Importieren Sie immer aus `real_time_manim`.

---

Siehe auch: [Schnellstart](02-Schnellstart.md) · [Aufnahmemethoden](03-Aufnahmemethoden.md)
