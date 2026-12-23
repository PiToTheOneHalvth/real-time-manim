# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <b>Deutsch</b> · <a href="README.ru.md">Русский</a></p>

Ein **Vulkan-beschleunigtes Echtzeit-Rendering-Backend für
[ManimCE](https://www.manim.community/)**. RTM treibt ManimCEs eigenes `Mobject` /
`Animation`-Modell über eine native Vulkan-Pipeline an, sodass man dieselbe Szene **live**
verfolgen, sofort zu jedem Frame springen und sie um ein Vielfaches schneller als mit dem
Standard-Renderer als MP4 aufzeichnen kann.

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **Hier starten:** die [Projektwebsite](https://team-axioviva.github.io/real-time-manim_website/)
> für Überblick, Demos und den interaktiven Wiki-Graphen, und das
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki) für den Durchgang auf
> Quellcode-Ebene.
> Das vollständige deutsche Handbuch liegt in [`RTM-Wiki/de_DE/`](../RTM-Wiki/de_DE/README.md).
>
> **KI-Agenten:** beginnt mit [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md) — die
> gesamte API in einer grep-freundlichen Referenz, dazu
> [`gotchas.md`](../RTM-Wiki/agent/gotchas.md), [`patterns.md`](../RTM-Wiki/agent/patterns.md) und
> [`llms.txt`](../llms.txt).
> Einen Film machen? [`runbook.md`](../RTM-Wiki/agent/runbook.md) ist die getestete Pipeline.
> Auf einer neuen Maschine ist [`setup.md`](../RTM-Wiki/agent/setup.md) die Reihenfolge zum Prüfen
> (Display, GPU, ffmpeg, Schriften) mit einem Sekunden-Render, der alle vier beweist.
> Mit installiertem Paket statt einem Klon? `python -m real_time_manim` gibt diesen Index aus,
> `--full` das ganze Wiki in einer Datei, `--path` das Verzeichnis; in Python erreichen
> `real_time_manim.agent_docs()` und `real_time_manim.llms()` dieselben Dateien.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## Installation

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # optional: prozessinternes Typst-Backend
```

Das Wheel enthält das Plattform-Binary (`vulkan_core.dll` unter Windows,
`vulkan_core.dylib` auf Apple Silicon); ein nativer Build ist nicht nötig.
Du brauchst eine Vulkan-fähige GPU mit passendem Treiber und `ffmpeg` im `PATH` zum Aufzeichnen.
**macOS** benötigt zur Laufzeit zusätzlich MoltenVK (`brew install molten-vk`); auf Intel-Macs
kannst du die dylib mit `bash native/build_mac.sh` selbst bauen.

**Linux** spricht über XCB mit X11, ein XWayland-Desktop funktioniert also ebenfalls. Ein
Linux-Wheel gibt es noch nicht auf PyPI; die Source-Distribution enthält eine vorgebaute
x86-64-`vulkan_core.so`, daher funktioniert `pip install` nach der Installation der
Laufzeitbibliotheken Jedem GitHub Release liegt außerdem ein Linux-x86-64-Wheel bei.

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # Laufzeit (Debian/Ubuntu)
pip install real-time-manim
python -c "import real_time_manim"            # Smoke-Test

# optional: für andere Architekturen oder aus einem Quellcheckout neu bauen
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

Eine Maschine **ohne Desktop** (Server, Container, reine SSH-Sitzung) hat kein Display und wirft
`RuntimeError: no X11 display ...`. Für kopflosen Frame-Export unter Xvfb starten
(`Xvfb :99 & DISPLAY=:99 python scene.py`).

---

## Schnellstart

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # Standard ist 1920x1080@60; w, h, fps= wählen ein anderes Format
        win.scene = self              # erforderlich
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # erforderlich: Puffer rausschreiben und Encoder fertigstellen

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` ist auch ein Context Manager: `with MLWindow(...) as win:` schließt es beim Verlassen
des Blocks.

> **Keine separate ManimCE-Installation und kein `import manim`.** RTM bündelt ManimCE
> **0.21.0** und re-exportiert den gesamten Namespace. Importiere `real_time_manim`, nicht
> `manim`, sonst spaltet sich die Klassenidentität.

---

## Referenzfilm

Die Hausreferenz ist ein 38,8-s-Kurzfilm in 1920×1080 @ 60 fps: Heldbild der komplexen Ebene →
3D-Quaternionen-Scheibe aus der Kontur gedreht → 4D-Hyperebenen-Schnitt → Endkarte. Struktur,
Palette und Tempo-Regeln stehen in den Agent-Dokumenten
[`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) und
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md). RTM ist eine Bibliothek, kein
Demo-Host — das Paket liefert keine Demofilme in `real_time_manim/` mit.

---

## Highlights

- **Echtzeitfenster** — standardmäßig 1920×1080 @ 60 fps, kein Export-Schritt zwischen Code und Bild.
- **Schnelle Aufzeichnung** — rund **1,9–2,8×** schneller als ManimCE Cairo. Statische Wurzeln
  werden pro Play in eine Textur gebacken und ein `Wait` wird ohne Neuzeichnen der Szene kodiert.
  Mit beiden Engines auf ihre beste Konfiguration abgestimmt (CE `max_inflight_encoders`, RTM `jobs`) landen dieselben Lasten auf einem 16-Kern-Laptop bei **1.7–7.3×** — siehe die Tabelle *Best of each* auf der Performanceseite.
- **Parallele Frames** — `jobs="auto"` teilt eine lange Szene auf Worker auf; `prepare()` /
  `shared_prepare()` verhindern, dass teure Vorbereitung in jedem Worker wiederholt wird.
- **Framegenaues Seek** — jeder Frame einer vorbereiteten Szene in O(1), über `FrameServer` /
  `FramePreview`.
- **Tiefengetestetes 3D** — `MeshMobject` / `MeshBatch` / `MeshGroup` nutzen einen
  GPU-Tiefenpuffer, sodass sich schneidende und selbst verdeckende Flächen pixelgenau aufgelöst
  werden. CPU-gebackenes Manim-Shading oder natives Lit-Material.
- **Post-Processing** — optionales natives Bloom und ACES/Reinhard-Tonemapping.
- **Vollständiges ManimCE** — bestehende Szenen laufen unverändert, auch Code mit
  `from manim import ...`.
- **Mathe ohne LaTeX** — `MathTex` wird an ein prozessinternes **Typst**-Backend geleitet
  (`RTM_TYPST=0` deaktiviert es).

**Neu in 2.0.14:** Linux-Unterstützung — ein natives X11/XCB-Backend, `native/build_linux.sh`,
ein Lader für `vulkan_core.so` und ein klarer `RuntimeError`, wenn kein Display vorhanden ist.
Ausgabegröße und Bildrate sind jetzt konfigurierbar (Standard 1920×1080 @ 60 fps; Werte außerhalb
der getesteten Matrix werden mit Warnung akzeptiert), Text-/Bildrendering und das Drehen dichter
`Surface`-Objekte haben GPU-freundliche Fast-Paths, und `FramePreview` nutzt eine hartkantige
monochrome Leiste (Slider- oder Eingabemodus, eckige Bedienelemente, transparent-weiße RTM-Marke
und einen dauerhaft sichtbaren `SAVE → <out_dir>`-Hinweis). Windows und macOS verhalten sich wie
bisher.

---

## 3D und Post-Processing

`MeshMobject` ist ein echtes Manim-Mobject, also bewegen `shift`, `rotate` und `.animate` das Mesh:

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # Manim-artige Beleuchtung
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- Statisches Mesh: `win.set_mesh(MeshBatch.from_surface(surf))` nach
  `surf.set_shade_in_3d(False)`. Es ist ein Snapshot im Weltkoordinatensystem; füge die Surface
  nicht zusätzlich hinzu.
- Natives Material: `MeshMobject.from_surface(surf, lit=True)` plus
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`.
  `shade=True` und `lit=True` schließen sich gegenseitig aus.
- Bloom/tonemap: `win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`;
  `set_post(False)` deaktiviert, `RTM_POST=1` aktiviert überall.
- `from_surface()` backt nur opake Quads; das Mesh hat keine pixelgenaue Transparenzsortierung.
  `MeshBatch.MAX_QUADS = 131072`, ein natives Mesh pro Frame.

---

## Drei Ausgabeformen

| Ausgabe | API | Hinweise |
| --- | --- | --- |
| **Live-Fenster** | `MLWindow` | in Echtzeit rendern und ansehen; keine Datei |
| **MP4** | `fast_record_scene` / `record_scene` | versteckt offline (am schnellsten) oder sichtbar in Echtzeit; `jobs=N` teilt Frames |
| **PNG-Frames** | `FrameServer` / `FramePreview` | jeder Frame zu jedem `t` in O(1), oder Timeline-Scrubbing |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. Live-Fenster
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4: versteckt/offline (am schnellsten), parallel oder sichtbar/Echtzeit
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG-Frames: einer, eine Zeitliste oder interaktives Scrubben
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

Die Recorder akzeptieren eine `Scene`-Unterklasse / -Instanz oder ein Callable ohne Argumente und
liefern `{out_path, windows, files, with_audio}`. `jobs="auto"` teilt nur importierbare
Einzelfenster-Szenen mit mindestens 480 Frames (8 s bei 60 fps); lege teure reine Vorbereitungsschritte in
`prepare()`, damit alle Worker sie gemeinsam nutzen.

### Encoder-Optionen

Beide Recorder nehmen dieselben Codec-Knöpfe; die Standards sind der Befehl, mit dem jeder
veröffentlichte Clip aufgenommen wurde (x264 `-crf 18 -preset fast`), sodass ein Aufruf ohne Argumente
byte-identisch zu vorher ist.

| Kwarg | Env | Standard | |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | jeder ffmpeg-H.264-Encoder: `h264_vaapi`, `h264_nvenc`, `h264_qsv`, `h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | Qualität 0–51 (x264-CRF / NVENC-CQ / VAAPI-QP); bei Hardware ersetzt es die Bitrate |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | Geschwindigkeits-Preset für x264 / NVENC |
| `bitrate` | `RTM_VIDEO_BITRATE` | `12M` bei Hardware | Ratensteuerung statt einer Qualitätszahl |
| `threads` | — | Encoder-Standard | begrenzt den Thread-Pool des Encoders |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | erstes `/dev/dri/renderD*` | Render-Node für `*_vaapi` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux-Hardware-Encoding
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

Auf einer Intel-Arc-iGPU bei 1080p60 mit sich änderndem Bild codiert `h264_vaapi` einen Frame in
**5,3 ms** gegenüber **14,2 ms** bei x264 in vergleichbarer Qualität, mit 6× weniger CPU. Eine einzelne
Szene ist meist rendergebunden, daher kauft der Hardware-Pfad vor allem CPU-Reserven (und Kerne für
`jobs=N`); der Standard bleibt x264. VAAPI braucht Intels iHD-Treiber (`intel-media-driver`); ein nicht
verfügbarer Encoder zeigt ffmpegs eigenen Fehler, statt still zurückzufallen.

Unter **macOS** nutzt der Fast-Record-Pfad standardmäßig VideoToolbox statt der ffmpeg-Pipe: Der Frame
wird von der Media Engine codiert (kein 1080p-Readback, keine Pipe) und versteckte Aufnahmen
überspringen auch das Fenster-Present (`RTM_NO_PRESENT`). M4-Messungen: Text 10 / statisch 8 ms/Frame
gegen CE 10 / 8, mit deterministischer Ausgabe. `RTM_MAC_VT=0` erzwingt die x264-Pipe (wo die obigen
Optionen gelten); `RTM_VT_BITRATE` (ganzzahlig in Bits/s, Standard `12000000`, also 12 Mbit/s) setzt das
Ziel der Media Engine. Ein Build ohne `Vulkan_VTStart` fällt automatisch auf die Pipe zurück.

### GPU-Auswahl

RTM bevorzugt eine **diskrete GPU** und gibt die genommene Karte aus
(`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`), damit eine hybride
Maschine nicht mehr versehentlich auf der integrierten GPU aufnimmt. Wähle eine andere über `device=`
bei `MLWindow`, `fast_record_scene`, `record_scene` oder `FrameServer` oder über `RTM_VULKAN_DEVICE`:
ein Index (`0`), ein Typ (`"discrete"` / `"integrated"`) oder ein Namensteil (`"5080"`). Eine Angabe
ohne Treffer listet die Geräte und schlägt fehl, statt still eine andere Karte zu nutzen.

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # nach Namen
MLWindow(1920, 1080, device=0)                          # nach Index
record_scene(MyScene, "live.mp4", device="discrete")    # nach Typ
```

---

## Einschränkungen

- Die Ausgabe ist **standardmäßig 1920×1080 @ 60 fps** und konfigurierbar: `MLWindow(w, h, fps=...)`,
  `fast_record_scene(..., width=, height=, fps=)`, `RTM_RESOLUTION=WxH`, `RTM_FPS=N`. Jede gerade Kantenlänge
  320–7680 px (Fläche ≤ 33,2 Mpx) und jede ganze Zahl 1–240 fps wird akzeptiert; eine legale Kombination
  außerhalb der Testmatrix gibt eine Warnung aus, ein absurder Wert wirft `OutputFormatError`. Außerhalb
  von 16:9 folgt `config.frame_width` dem Pixelverhältnis (`8 * w / h`).
- **Ein Fenster pro Prozess**; `win.scene = self` und `win.close()` sind erforderlich (`atexit`
  ist nur ein Best-Effort-Fallback und kann Encoder-Fehler nicht melden).
- Es gibt keine `manim`-CLI — RTM ist eine Bibliothek: `MLWindow`, die Recorder, `FrameServer`,
  `FramePreview`, `Timeline`.

---

## Kontakt

Bug-Reports und Feature-Wünsche: [Issue öffnen](https://github.com/Team-Axioviva/real-time-manim/issues).
E-Mail: **axioviva@gmail.com**.

---

## Lizenz

[MIT](../LICENSE). ManimCE, Vulkan und Typst gehören ihren jeweiligen Projekten.

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
