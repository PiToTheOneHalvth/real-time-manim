> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · **Deutsch** · [Русский](RU-02-Runtime-Model)

# 02 Laufzeitmodell

## Scene-Lebenszyklus

RTM treibt ManimCEs `Scene.render()` niemals; die Recorder fahren einen expliziten Lebenszyklus:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

Implementiert ist das in `record.scene_lifecycle()`. Du schreibst nur `construct()`, und darin:

1. ein `MLWindow` erzeugen;
2. die Szene mit `win.scene = self` binden;
3. statischen Inhalt mit `self.add(...)` setzen;
4. mit `win.play(...)` animieren oder warten;
5. mit `win.close()` abschließen (beendet beim Aufnehmen auch die Kodierung).

`MLWindow` hält eine Registry, die pro Prozess genau ein lebendes Fenster erlaubt; das zweite wirft sofort, weil der native Vulkan-Zustand prozessglobal ist.

## Fenster-Initialisierung

`MLWindow.__init__` tut ungefähr Folgendes:

- `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` mit `ctypes.CDLL` finden und laden;
- die exportierten Funktionen binden (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`);
- `Vulkan_InitEx(w, h, hidden)` aufrufen für Instance/Oberfläche/Device/Swapchain;
- beim Fehlschlag vor dem Wurf `Vulkan_Shutdown()` aufrufen, damit kein halb initialisierter Zustand bleibt.

`with MLWindow(...) as win:` ruft beim Blockende `close()` auf; es gibt auch ein `atexit`-Auffangnetz, aber eine manuelle Fast-Record fertigstellen und Encoder-Fehler sichtbar machen kann nur das explizite `close()`.

## Die zwei Modi von play()

`MLWindow` hat ein klassenweites `_schedule_mode`:

### Live-Modus (Standard)

`win.play(*animations, run_time=...)`:

1. Animationsdauern klären und ob `Wait` einfriert;
2. für die Gruppe eine `Timeline` bauen;
3. Frame für Frame: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. am Ende `finish()` / `clean_up_from_scene()` jeder Animation ausführen;
5. `_cursor` weiterschalten.

### Planungsmodus (`FrameServer` / Worker)

`FrameServer` setzt `_schedule_mode = True` kurz hoch und lässt dann `construct()` laufen:

- `win.play(...)` **zeichnet nicht**; es hängt die Animation an `win._sched`;
- `_cursor` akkumuliert, daraus entsteht eine globale Timeline;
- nach `construct()` ruft `window.build_timeline()` einmal `finalize()`;
- danach macht `render_frame(t)` nur noch `evaluate` + Zeichnen.

Daher kommt "einmal construct, jeder Frame".

```text
Live:      play → Timeline → pro Frame evaluate + sync + tick
Planung:   play → _sched (nur aufzeichnen) → build_timeline() → FrameServer.render_frame(t)
```

## sync / tick pro Frame

`MLWindow.sync(scene)` ist der Python-seitige Einstieg pro Frame. Es:

- veröffentlicht die Kamera (`camera_state`: Frame-Mittelpunkt, Höhe, Rotation, Brennweite, Lichtquelle);
- veröffentlicht die Hintergrundfarbe;
- entscheidet, ob die statische Ebene wiederverwendbar ist;
- sammelt die Szenenwurzeln und berechnet die Zeichenreihenfolge;
- reicht explizite Meshes / `MeshMobject`s aus der Szene ein;
- gibt Painter-Primitive an die native Kommandoliste ab.

`tick()` löst das native `Vulkan_Tick` aus: CommandBuffer aufzeichnen, einreichen, presentieren (oder zurücklesen).

## Kamera und 2D/3D

- 2D-Szenen haben keine Rotationsmatrix: Projektion ist affin, die Zeichenreihenfolge fällt auf Dokumentenreihenfolge + `z_index` zurück.
- 3D-Szenen (`ThreeDCamera` / `set_camera_orientation`) veröffentlichen eine Rotationsmatrix: Emitter projizieren in den Kameraraum, die Reihenfolge sortiert nach Kameratiefe.
- `fixed_in_frame_mobjects` ignorieren die Rotation und bleiben im Bildschirmraum (Untertitel, Titel).

## close()-Reihenfolge

`close()` stoppt erst den Aufnahme-Thread / die Fast-Record, dann `Vulkan_Shutdown()`. Die Reihenfolge ist nicht optional: Vulkan abwickeln, während der Aufnahme-Thread noch die Swapchain liest, crasht.

`record._AutoRecord` setzt `_finish_fast_record()` / `stop_record()` vor das eigentliche `close()`; ein gewöhnliches `win.close()` in einer aufgenommenen Szene beendet also auch die Kodierung.

## Wichtige Dateien

- `real_time_manim/window/core.py`: Fensterkonstruktion, DLL-Bindings, `sync`
- `real_time_manim/window/play.py`: play-Schleife, Timeline-Rendering
- `real_time_manim/window/recording.py`: `close`, Aufnahme-Lebenszyklus
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: Planungsmodus und `FrameServer`
