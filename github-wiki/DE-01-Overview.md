> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · **Deutsch** · [Русский](RU-01-Overview)

# 01 Überblick & Architektur

## Was RTM ist

RTM trennt ManimCEs "Regie"-Rolle von Vulkins "Rasterizer"-Rolle:

- **ManimCE** besitzt das Datenmodell: `Mobject`, `Animation`, `Scene`, `Camera`, Layout, Farben, Text, Graphen.
- **RTM** besitzt die Timeline, die Zeichenreihenfolge, den nativen Vertex-/Textur-Upload, das Vulkan-Rendering, das Rücklesen und die Aufnahme.

`from real_time_manim import *` liefert dir also weiterhin ManimCE-Klassen; RTM patcht den Namespace beim Import und hängt den nativen Renderer an `MLWindow` an.

```text
Benutzerskript
  └─ Scene / Mobject / Animation   (ManimCE-Datenmodell)
       └─ MLWindow                  (RTM-Fenster + native Bindings)
            ├─ sync / paint          (Python-Seite: Reihenfolge, Projektion, Kommandos)
            └─ vulkan_core.dll/.dylib/.so (native Seite: Vulkan)
```

## Komponenten

| Schicht | Ort | Verantwortung |
| --- | --- | --- |
| Szene & Timeline | `real_time_manim/timeline.py`, `frames.py` | Animationsplanung, Frame-Adressierung, `FrameServer` |
| Fenster & Zeichnen | `real_time_manim/window/` | `MLWindow`, `sync`, Paint-Queue, Aufnahme |
| Emitter | `real_time_manim/render/` | wandeln Formen/Text/Bilder/Meshes in native Kommandos |
| Native Schicht | `native/` | Vulkan-Initialisierung, Pipelines, Vertex-Aufbau, Rücklesen, Post |
| Plattform-Schicht | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## Fünf Ausführungsmodi

| Modus | Einstiegspunkt | Eigenschaften |
| --- | --- | --- |
| Live-Fenster | `MLWindow.play(...)` | folgt der Wanduhr, man sieht beim Zeichnen zu |
| Frame auf Abruf | `FrameServer.render_frame(t)` | ein `construct()`, danach O(1) |
| Offline-Aufnahme | `fast_record_scene` | verstecktes Fenster, Frame-für-Frame-Rücklesen → ffmpeg |
| Live-Aufnahme | `record_scene` | sichtbares Fenster, Render-Thread sampelt Frames |
| Parallele Aufnahme | `jobs=N` | Prozess-segments, am Ende verlustfrei zusammengefügt |

`FramePreview` verpackt dasselbe Frame-Raster in eine interaktive Slider-/Terminal-Scrub-Oberfläche.

## Design-Abwägungen

1. **Frame-Adressierbarkeit zuerst**: eine Szene wird zur Timeline, jedes `t` wird direkt ausgewertet statt ab 0 nachgespielt.
2. **Ein Zeichenpfad**: Live, Standbilder, Aufnahme und parallele Worker gehen alle durch `sync → paint → native`, Vorschau und finales Video können darum nicht auseinanderlaufen.
3. **Ein Fenster pro Prozess**: der native Vulkan-Zustand ist prozessglobal (`g_inst` / `g_dev` / `g_swapchain`); mehrere Fenster sind noch nicht unterstützt.
4. **Explizite Ausgabe**: Größe und Rate gehören der API (`MLWindow(w, h, fps=)` oder `width=`/`height=`/`fps=` des Recorders), Standard 1920×1080@60; ein gültiges Paar außerhalb der getesteten Matrix gibt eine Warnung aus.
5. **ManimCE-Kompatibilität**: `finish()`, `clean_up_from_scene()`, Updater und `z_index` folgen CE-Semantik so genau es geht.

## Codekarte

```text
real_time_manim/
  __init__.py          # Namespace-Neusammensetzung, RTM-Einstiege lazy
  record.py            # fast_record_scene / record_scene / parallele Planung
  frames.py            # FrameServer: einmal konstruieren, jeden Frame rendern
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # interaktive Vorschau (Slider / Terminal)
  window/
    core.py            # DLL-Bindings, Kamera-Veröffentlichung, sync
    paint.py           # pro-mobject → native Add*-Emitter
    paint_order.py     # CE-Zeichenreihenfolge und _PaintQueue
    play.py            # play-Schleife, Timeline-Rendering, statische Ebene
    fast_surface.py    # dichter Surface-GPU-Batch + schnelles starres Rotate
    recording.py       # Screenshots, ffmpeg-Pipe, Aufnahme-Lebenszyklus
  render/              # Form-/Text-/Bild-Emission, Schattierung, Caches
native/
  vulkan_init.c        # Instance/Device/Swapchain/Renderpass/Pipelines
  vulkan_draw.c        # Kommando-Wiedergabe, Vertex-Upload, CommandBuffer-Aufzeichnung
  vulkan_texture.c     # Bildtextur-Pipeline und interlierte Draws
  vulkan_post.c        # Bloom-/Tonemapping-Post
  platform.c/.m/.linux.c        # Plattform-Einstiege, Formen-Pool, Rücklesen
  readback_common.c    # gemeinsamer Windows/Linux-Readback-Ring
  draw_state.c         # gemeinsame Primitiv-Queues + schnelle Run-Sender
```

> Das nächste Kapitel fängt beim `Scene`-Lebenszyklus und `MLWindow` an.
