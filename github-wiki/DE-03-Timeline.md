> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · **Deutsch** · [Русский](RU-03-Timeline)

# 03 Timeline & Frame-Adressierung

## Warum eine Timeline

Klassisches Manim schiebt `Scene.play` frame für frame gegen die Wanduhr voran, während `Mobject`s sich an Ort und Stelle verändern. Zu Frame N springen heißt ab 0 nachspielen — und das macht Aufnehmen, Vorschauen und Parallelarbeit langsam.

RTMs `Timeline` stellt eine Szene als Animations-Einträge auf einer globalen Zeitachse dar:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # der Frame bei 1.5 s, direkt
```

Nötig ist, dass `interpolate(alpha)` eine **reine Funktion von alpha** ist: `begin()` fängt Start-/Endkopien, danach berechnet jedes alpha den Zustand neu.

## Datenstruktur

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: letzter Eintrag start + run_time
  _prepared: True nach finalize()
  _baseline: Snapshot des geschriebenen Szenenzustands (nur bei versetzten Zeitplänen nötig)
  _start_snapshots: Zustand beim begin() jeder Animation
  _frozen_windows: [start, end)-Bereiche aus CEs freeze_current_frame
```

## finalize()

`finalize()` läuft einmal, und die Reihenfolge zählt:

1. **entscheiden, ob ein Baseline nötig ist**: starten die Einträge nicht alle bei 0 (die globale Timeline von `FrameServer` / `jobs=N`), erst den vollständigen `scene.mobjects`-Zustand snapshottern.
2. Einträge **in aufsteigender start-Reihenfolge** `begin()`en; vor jedem die früheren bis zu deren start vorschieben, damit eine verkettete Animation (A endet, B beginnt) in B A's Endzustand sieht, nicht den Szenen-Anfangszustand.
3. den Start-Snapshot jeder Animation vermerken, damit ein Seek auf "noch nicht begonnen" zurückkehren kann.
4. `Wait`s Einfrieren/Schritt-Semantik auflösen und `_frozen_windows` bauen.

Der Baseline- Fix stammt aus #122: `begin()` kann `interpolate(0)` aufrufen und auf fremden mobjects schreiben; ohne Baseline vergiften diese Schreibereien alle früheren Frames.

## evaluate(t)

`evaluate(t)` verändert nur den Szenenzustand; gezeichnet wird nie:

- **erster Aufruf / vorwärts**: die Szene trägt den Vorframe-Zustand schon; nur die begonnenen Einträge in Startreihenfolge weiterschieben.
- **Rückwärts-Seek / erster versetzter Schritt**: Baseline zurückholen, dann die "noch nicht begonnenen" Einträge auf ihre Start-Snapshots setzen (in absteigender Startreihenfolge, damit der älteste zuletzt schreibt).
- **Frozen-Fenster**: Updater nicht antreiben; das Bild hält, aber `_last_t` läuft weiter, und der erste Frame nach dem Fenster bekommt den bisherigen dt.
- **Updater**: `drive_animation_updaters` schiebt zuerst die Kopie der Animation selbst vor, dann interpoliert er die mobjects — wie CE's `Scene.update_to_time`.
- **finish-Hooks**: mit `finish_hooks=True` führt ein Eintrag nach seinem Ende einmal `finish()` aus und hält dann den Endzustand fest, damit things wie `Blink` nicht zurückinterpoliert werden.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # Szenenzustand ändern
  ├─ sync(scene)          # den Zustand als native Kommandos einreihen
  ├─ tick()               # CommandBuffer aufzeichnen, einreichen, präsentieren
  └─ request_readback()   # optional: diesen Frame vor dem Present in den Staging-Kopierer
```

Die Reihenfolge darf nicht umgedreht werden: `sync` muss den Zustand von `t` erst einreihen, bevor `tick` ihn zeichnet. Eine frühe Version hatte es verkehrt, und das Rücklesen nach `render_at(t)` gab den Vorframe zurück.

## frame_times(fps)

`Timeline.frame_times` baut die Zeitliste aus **dem lokalen Frame-Raster jedes play**:

- Einträge mit gleichem `start` bilden eine Gruppe;
- jede Gruppe nutzt CE's Framezählregel (`ce_frame_count`);
- eingefrorene Waits zählen mit `int()`, damit `round(duration*fps)` dem Einzel-Frame-Ablauf nie widerspricht.

So bedeutet eine Frame-Nummer in `FramePreview`, `FrameServer`, `record_mp4` und den parallelen Workern dasselbe.

## FrameServer

```python
fs = FrameServer(MyScene)      # ein construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # rendern + zurücklesen
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` versteckt das Fenster per Default; `show_frame(t)` zeigt es. `save_frame_async` gibt PNG-Kodierung/Festplatten-Write an ein Thread-Pool ab, auf dem Hauptthread bleibt nur das GPU-Rücklesen.

## Zustandsbehaftete Animationen

Folgende sind keine reinen Funktionen von alpha:

- akkumulierende Animationen (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...);
- Animationen mit eigenen Updatern;
- maßgeschneiderte `interpolate_mobject`, die von externem Zustand abhängen (Modul-Zähler, `Story.state(t)`, ...).

`Timeline.add` markiert sie `stateful`; `strict=True` weist sie rundweg ab. `FrameServer` läuft trotzdem, aber die Semantik eines beliebigen Seeks liegt bei der Animation. Eigene Animationen sollen ihren Zustand auf einer mobject-Kopie halten oder `interpolate(alpha)` seiteneffektfrei machen.

## Wichtige Dateien

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: die Live-`play`-Schleife
