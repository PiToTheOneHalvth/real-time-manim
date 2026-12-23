> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · **Deutsch** · [Русский](RU-06-Recording)

# 06 Aufnahme & Parallelität

## Drei Aufnahmepfade

| Einstieg | Fenster | Framequelle | Wofür |
| --- | --- | --- | --- |
| `fast_record_scene` | versteckt | Frame-für-Frame-GPU-Rücklesen → ffmpeg-Pipe | am schnellsten, Batch-Renders |
| `record_scene` | sichtbar | Render-Thread sampelt das präsentierte Bild | Zuschauen / interaktiv |
| `FrameServer` + `save_frame` | versteckt | `render_at(t)` auf Zuruf + PNG | Standbilder, Thumbnails, Storyboards |

Alle drei teilen `sync → paint → tick`, darum ist die Ausgabe identisch.

## Der fast_record_scene-Ablauf

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() erzeugt das MLWindow
  ├─ _AutoRecord umwickelt close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # pro Frame evaluate + sync + tick
  │    └─ jeden Frame rücklesen → ffmpeg-stdin
  └─ close() → _finish_fast_record() → ffmpeg schließt ab
```

`fast_record_scene` nimmt die Framezahl aus `Timeline.frame_times(fps)`, nicht aus `round(duration*fps)`, damit die play-Grenzen zum Einzelbildablauf passen.

`count_only=True` baut und stoppt die Szene, ohne eine Datei zu schreiben; `segment=(start, end)` exportiert ein BMP-Verzeichnis statt eines MP4.

## Die ffmpeg-Pipe

- die Aufnahme öffnet einen ffmpeg-Subprozess und schreibt die Pixel aus dem Staging-Buffer direkt in dessen stdin;
- fast record liest BGRA-Pixel über den gemeinsamen Zero-Copy-Readback-Ring unter Windows/Linux; macOS nutzt standardmäßig VideoToolbox (`RTM_MAC_VT=0` erzwingt die x264-Pipe), und versteckte Aufnahmen überspringen standardmäßig das Present (`RTM_NO_PRESENT=0` deaktiviert das); der alte BGR24/BMP-Pfad ist nur Fallback;
- die Encoder-Argumente leben in `window/recording.py::fast_pipe_ffmpeg_args`;
- Hardware-Encoder sind opt-in: `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); abstimmen über `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`;
- `ffmpeg` muss im `PATH` sein, sonst gibt es einen expliziten Fehler.

`_finish_fast_record` schließt stdin und wartet auf den Encoder; die `close()`-Reihenfolge garantiert, dass die Kodierung fertig ist, bevor Vulkan abgewickelt wird.

## FrameServer

```python
fs = FrameServer(MyScene)       # ein construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # rendern + rücklesen
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG-Kodierung/Write im Thread-Pool
fs.flush()
fs.close()
```

- das Fenster ist per Default versteckt;
- `render_at` rendert einen einzelnen Frame, ohne vom vorherigen abzuhängen;
- `save_frame_async` nutzt eine begrenzte Queue plus Thread-Pool, auf dem Hauptthread bleibt nur das GPU-Rücklesen.

## jobs=N-Parallelität

### Planung

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # nur importierbare Scene-Klassen
  ├─ FrameServer(scene) ertasten   # ein construct, n_frames ablesen
  ├─ prüfen, dass nur ein Fenster existiert
  └─ {jobs, scene_ref, n_frames} zurückgeben
```

`jobs` gilt nur für versteckte Fenster ohne `count_only` und ohne `segment`; Instanzen, Lambdas und in Funktionen definierte Klassen fallen auf einen Einzelprozess zurück.

### Zerlegung

`_record_worker.frame_block(n_frames, jobs, index)` schneidet den Framebereich in zusammenhängende Blöcke: die ersten `n_frames % jobs` Worker bekommen je einen Frame mehr, das Zusammensetzen ergibt exakt die vollständige Sequenz.

Jeder Worker:

1. importiert die Szene im eigenen Prozess;
2. erzeugt sein eigenes verstecktes `MLWindow`;
3. lässt über `FrameServer(scene)` nochmal `construct()` laufen;
4. rendert nur seinen eigenen Framebereich;
5. schreibt `seg_XXX.mp4`;
6. der Elternprozess fügt die Segmente verlustfrei per ffmpeg-concat zusammen.

### Gemeinsames prepare

Jeder Worker muss die mobjects weiterhin neu aufbauen (sie sind nicht pickbar), aber teure reine Datenrechnung kann einmalig sein:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # pickbar

    def construct(self):
        data = prepared()                   # im Eltern einmal gerechnet, hier geladen
        grid = shared_prepare("grid-v2", build_grid)
```

- der Elternprozess fährt `prepare()` einmal und schreibt das Pickle;
- die Worker laden über `prepared()`;
- `shared_prepare(key, builder, version=...)` ist ein plattenbasierter General-Cache mit prozessübergreifendem Lock;
- `RTM_PREPARE_DIR` kann auf einen dauerhaften Cache zeigen.

## Ton & Untertitel

Worker schreiben `add_sound`-Cues und `play(subcaption=...)`-Einträge in `.sounds.json` / `.subcaptions.json`; der Elternprozess muxt nach dem Zusammenfügen den Ton und erzeugt das SRT.

## Aufnahme-Constraints

- ein `MLWindow` pro Prozess; Parallelität heißt mehrere Prozesse, nicht mehrere Fenster.
- `jobs=N`-Worker führen `finish()` / `clean_up_from_scene()` der Animationen nicht aus; Szenen, die auf diese Nebeneffekte bauen, laufen mit `jobs=None`.
- Fast-Record respektiert das angeforderte `width=`/`height=`/`fps=`; Standard ist 1920×1080 bei 60 fps.
- `cleanup=True` löscht nur den flüchtigen Output dieses Laufs, niemals die geteilten `media/Tex` / `media/texts`-Caches.

## Wichtige Dateien

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: Frame-Blöcke und Kodierung pro Worker
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: ffmpeg-Pipe, `_AutoRecord`
