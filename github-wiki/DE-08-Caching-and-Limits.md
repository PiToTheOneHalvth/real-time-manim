> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · **Deutsch** · [Русский](RU-08-Caching-and-Limits)

# 08 Caches, Performance & Grenzen

## Cache-Schichten

RTM Performance kommt daher, dieselbe Arbeit nicht jeden Frame nochmal zu tun. Die Caches sitzen auf mehreren Ebenen:

| Cache | Ort | Entwertet durch |
| --- | --- | --- |
| Text-/Mathe-Kompilierung | manims `media/Tex`, `media/texts` | Inhaltsänderung / `clear_tex_cache()` |
| ImageMobject-Texturen | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| Batch-Emission | `_rtm_quad_run` / `_rtm_poly_run` | Geometrie-, Viewport- oder Farbänderung |
| Mesh-Projektion | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / Viewportwechsel |
| statische Ebene | `MLWindow._static_layer` | Kamera-/Hintergrund-/Updaterwechsel |
| 3D-Flächenschattierung | `mob._rtm_shade_cache` | Geometrie-/Farb-/Lichtwechsel |

### Text & Mathe

- mit installiertem `[typst]`-Extra nutzt `MathTex` den prozessinternen Typst-Backend und braucht kein LaTeX;
- Kompiliertes landet in manims Media-Cache;
- parallele Worker bekommen private Media-Verzeichnisse, SVGs und temporäre Dateien können sich nicht gegenseitig anspringen;
- `restore_tex_cache` / `save_tex_cache` tragen den Kompiliercache zwischen Rechnern um.

### Bilder

`send_image` macht echte Arbeit nur für tatsächlich geänderte Texturen:

- völlig transparente Bilder werden nach dem alpha vor jeder Pixelarbeit übersprungen;
- statische Bilder cachen den opaken RGBA-Buffer, den Digest und den ctypes-Kopierer;
- `set_opacity` mit einheitlichem alpha ändert nur die Quad-Opacity, statt Pixel-alpha umzuschreiben;
- Pixelmasken werden weiter neu hochgeladen (Kamerabilder hängen an Revisionszählern).

### Meshes

- `append_indexed` projiziert die eindeutigen Vertexe genau einmal;
- solange Viewport und Geometrie gleich bleiben, werden Projektion, Gathering und Index-Buffer wiederverwendet;
- `mark_geometry_dirty()` ist der manuelle Entwertungs-Hook.

### Statische Ebene

Wurzeln ohne Updater lassen sich in eine Textur backen, danach zeichnet jeder Frame ein einziges Image-Quad. Der Preis sind "eingefrorene Pixel" — irgendein Updater, auch einer, der andere Objekte beschreibt, deaktiviert das Backen.

## Performanzmodell

Die Kosten eines Frames grob aufgeteilt:

```text
CPU: Maleinheiten durchgehen → projizieren → native Kommandos/Vertexe füllen
GPU: Upload → Meshes → Painter → Bilder → Post
IO:  Rücklesen → ffmpeg (während der Aufnahme)
```

Ein paar Faustregeln bei 1080p:

- ein leerer `FrameServer.render_frame` ist millisekundengrößenordnung;
- text-/kurvenreiche Szenen werden von CPU-Emittern und Vertexzahlen dominiert;
- große Meshes kosten fast nur Python-Projektion + Vertex-Upload, nicht Draw-Calls;
- Bloom/Tonemapping ist ein Bildschirm-Kopierer plus ein halbauflösender Durchgang, bei 1080p so ~0.4 ms GPU;
- `jobs=N` skaliert nicht linear: Rücklesen, Kodierung, Speicherbandbreite und Prozessstart nagen am Gewinn.

## Diagnose

`RTM_DIAGNOSTICS=1` schreibt eine Zeile pro play:

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

Bedeutung:

- `static=on/off`: ob die statische Ebene mitmachte;
- `mesh=...v`: Spitzenwert der Mesh-Vertexzahl dieses plays; Nähe 262k/524k im Auge behalten;
- `tex_uploads`: echte Textur-Uploads;
- `post=on/off`: Post-Processing an oder aus.

`RTM_AUTO_DEPTH_DEBUG=1` druckt Wurzeln- und Vertexzahlen des automatischen Tiefenpfads.

## Harte Constraints

- **Ausgabeformat**: Standard 1920×1080@60; jede gerade Kantenlänge 320–7680 px (Fläche ≤ 33.2 Mpx) und jede ganzzahlige Rate 1–240 fps werden akzeptiert, mit einer Warnung außerhalb der getesteten Matrix und `OutputFormatError` bei absurden Werten.
- **Ein Fenster pro Prozess**: der native Vulkan-Zustand ist prozessglobal; parallele Aufnahme nutzt mehrere Prozesse.
- **Kein pixelfeiner Transparenzsort bei Meshes**: koplanare durchscheinende Geometrie mischt in Einreichreihenfolge.
- **Zustandsbehaftete Animationen**: `Rotate`, `SpeedModifier`, Animationen mit Updatern und von externem Zustand abhängige, eigene `interpolate_mobject` garantieren für beliebige Seeks keine reine-Funktions-Semantik.
- **macOS**: benötigt MoltenVK (`brew install molten-vk`); Bloom, lit Mesh und Painter-Tiefe sind in 2.0.14 unter macOS verifiziert; optionale Batching-Helfer, die in der dylib fehlen, fallen automatisch auf Python-Pfade zurück.
- **ffmpeg**: zum Aufnehmen im `PATH` Pflicht.

## Übliche Engpässe

| Symptom | Wahrscheinliche Ursache | Kur |
| --- | --- | --- |
| langsam bei viel Text | Glyphen jeden Frame neu kompilieren/senden | Caches nutzen, `Text`-Neubau pro Frame vermeiden |
| langsame Oberflächen | Painter reicht Flächen einzeln ein | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| falsche Framezahl der Aufnahme | mit `duration*fps` geschätzt | `Timeline.frame_times` nehmen |
| sichtbare Naht zwischen parallelen Stücken | H.264-I-Frame-Quantisierung | verlustfreie Zwischenstufe, oder auf demselben Keyframe vergleichen |
| halbes Bild fehlt | Vertexzahl über `MAX_VERTICES` | Szene teilen /Bezier-Unterteilung runter |
| startet nicht auf dem Mac | MoltenVK fehlt | `brew install molten-vk` |

## Wichtige Dateien

- `real_time_manim/render/image.py`: Bildtextur-Cache
- `real_time_manim/window/core.py`: statische Ebene, Mesh-Einreichung
- `real_time_manim/window/play.py`: statische-Ebenen-Vorbereitung, Diagnosezeile
- `real_time_manim/render/util.py`: 3D-Schattierungs-Cache
- `real_time_manim/util.py`: Text-Cache-Helfer

> Messbare Beschleunigungen pro Szenentyp stehen in [09 Performance nach Szenentyp](DE-09-Performance).
