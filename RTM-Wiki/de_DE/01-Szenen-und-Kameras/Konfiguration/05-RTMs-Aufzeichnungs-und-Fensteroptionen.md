# RTMs Aufzeichnungs- und Fensteroptionen

RTM hat keine `manim`-Kommandozeile und liest manims `config` nicht: **Die Aufzeichnung** erfolgt über die beiden Funktionen in `real_time_manim.record` (`fast_record_scene` offline mit voller Geschwindigkeit / `record_scene` live und sichtbar), **Fenster, Bildformat und Bildrate** werden durch `MLWindow(w, h, fps=...)` bestimmt: Standard 1920×1080@60, jede gerade Kantenlänge von 320–7680 px (Fläche ≤ 33,2 Mpx) und jede ganzzahlige Bildrate von 1–240 fps werden akzeptiert. Diese Seite behandelt RTMs eigene Kernparameter, mit einem Clip für jeden.

## Parameter

### `fast_record_scene(...)` (offline schnelle Aufzeichnung)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `scene` | `Scene`-Klasse / -Instanz / Callable ohne Argumente | —(erforderlich) | die auszuführende Szene. **Kann angegeben werden**: eine Szenenklasse (am häufigsten), eine Szeneninstanz, eine beliebige Funktion ohne Argumente (siehe Beispiel) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | der **Dateipfad** der Ausgabe-`.mp4` (keine Verzeichnisvorlage); Unterverzeichnisse werden automatisch erstellt; wenn eine Szene mehrere Fenster öffnet, erhalten spätere Fenster `_partN` angehängt |
| `fps` | `int \| None` | `None` → 60 | Ausgabe-Bildrate, jede ganze Zahl 1–240. Sie bestimmt zugleich das `-framerate` des Encoders und das Frame-Raster der Wiedergabe; ein Wert außerhalb der getesteten Matrix gibt eine Hinweiszeile aus, ein Nicht-Integer / <1 / >240 löst `OutputFormatError` aus (siehe Beispiel) |
| `hidden` | `bool` | `True` | **Kann angegeben werden**: `True` (das Fenster erscheint nie, offline mit voller Geschwindigkeit) / `False` (während des Renderns ein Fenster anzeigen) |
| `count_only` | `bool` | `False` | Prüfmodus: nur Frames zählen, keine Aufnahme, kein GPU-Rendering, keine Dateien geschrieben |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` exportiert ein **BMP-Verzeichnis** nach Framebereich (`out_path` wird zu einem Verzeichnis), statt einer einzelnen MP4 |
| `overwrite` | `bool` | `True` | bei `False` löst eine bereits vorhandene Zieldatei einen `FileExistsError` aus |
| `cleanup` | `bool` | `True` | entfernt die temporäre Ausgabe dieses Laufs nach der Aufzeichnung; gemeinsame Caches unter `media/Tex` / `media/texts` bleiben erhalten. `False` behält auch die temporäre Ausgabe dieses Laufs |
| `verbose` | `bool` | `True` | ob die Fortschrittszeile für jedes Fenster ausgegeben wird |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` ändert den Standard) | Worker-Prozesse, siehe „Parallele Aufzeichnungen“ |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | siehe „Encoder-Parameter“ | Encoder und Qualität/Bitrate; Standard x264 `-crf 18 -preset fast` |

**Rückgabe**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files` ist die Ausgabe, die tatsächlich auf dem Datenträger existiert (leer bei `count_only`).

**Parallele Aufzeichnungen** (`jobs=N`) führen die Szene in mehreren Prozessen aus. Jeder Worker muss die Mobjects weiterhin neu aufbauen (manim-Szenen sind nicht pickelbar), aber teure reine Daten können einmal vorbereitet werden: in eine `@classmethod prepare()` legen und mit `prepared()` lesen. Der Parent berechnet sie einmal, und jeder Worker lädt das Pickle.

Um `jobs=` nicht bei jedem Aufruf zu setzen, die Umgebungsvariable setzen: `export RTM_JOBS=auto` (oder `RTM_JOBS=4`); dann folgt jeder `fast_record_scene` in dieser Shell. Ein explizites Argument hat Vorrang, auch `jobs=1`, um bei gesetzter Variable einen einzelnen Durchlauf zu erzwingen; ein unlesbarer Wert wird ignoriert statt den Render abzubrechen.

Ein einzelner Durchlauf nutzt einen Python-Kern plus den Encoder (~3 Kerne auf einem 16-Kern-Rechner), also ist **die Aufteilung der einzige Schalter, der mehr Kerne nutzt**. Gemessen an einer Szene mit 1080 Frames: 14,0 s / 3,4 Kerne in einem Durchlauf, 8,9 s / 8,5 Kerne mit `RTM_JOBS=auto`.

**Aber kurze Clips nicht aufteilen (gemessen)**: Jeder Worker importiert neu und baut die Szene neu auf (etwa 2–4 s), und `jobs="auto"` zahlt die Prüfkosten (einmal einen `FrameServer` bauen, ein paar Frames testweise rendern) selbst dann, wenn es danach entscheidet, **nicht** aufzuteilen. Ein 4-s-/240-Frame-Clip wird dadurch also langsamer:

| Einstellung | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (Standard) | 13 ms/Frame | 18 ms/Frame | 9 ms/Frame |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

Erst bei einem 20-s-Clip kippt es: heavy 20,9 s in einem Durchlauf → 17,2 s mit `jobs=4` (1,21×). Erfahrungswert: **unter 8 s `jobs=None`; ab 8 s `auto`; für lange Filme oder wiederholte Renderings derselben Szene ein festes `jobs=4`.**

**Die Encoder-Einstellungen ändern das Tempo praktisch nicht**: `crf` 18 (Standard) und 23 unterscheiden sich im Rauschen (4-s-Clips: text 3,24 vs. 3,07 s, heavy 4,25 vs. 4,41 s), `preset` steht standardmäßig auf `fast`. Wenn Sie gegen ManimCE vergleichen, setzen Sie `RTM_CRF=23`, um dessen fest verdrahtete 23 zu treffen — vergleichen Sie RTM nicht mit 18 gegen CE mit 23.

**Vergleich mit ManimCE**: Nehmen Sie `scripts/bench/compare.py` (wechselt pro Fall RTM→CE ab und nimmt den Median aus 3 Läufen), statt in zwei getrennten Stapeln zu messen — dasselbe Notebook driftet zwischen den Stapeln um ±15 %. CEs `max_inflight_encoders` (Umgebungsvariable `CE_INFLIGHT`) ist hier kein Hebel: 1→4 änderte gemessen nichts (vector 29→30, heavy 105→107, Bild 133→145 ms/Frame), weil CE an der CPU-Rasterisierung hängt, nicht am Encoder. Gemessen 1080p60, 4-s-Clips, RTM `crf=23`: vector 13 vs. 29 (2,2×), heavy 18 vs. 105 (5,8×), text 13 vs. 25 (1,9×), static 9 vs. 19 (2,1×), Bild 10 vs. 133 (13×), Bild+Scrim 9 vs. 236 (26×).

> Ein `jobs=N`-Clip rendert **dieselben Frames** wie ein einzelner Durchlauf (`jobs=None`) — Bild für Bild bei 240 und 1080 geprüft, Updater-Szenen eingeschlossen —, aber die beiden `.mp4` sind nicht byte-identisch: jeder Worker kodiert sein Segment, die Teile werden mit `-c copy` verbunden, also beginnt jedes Segment mit einem IDR und x264 rekonstruiert diese Frames etwas anders. Ob der *Renderer* übereinstimmt, prüft man verlustfrei (`crf=0`, dort ist die Rekonstruktion die Eingabe) und vergleicht Frames; die Befehle stehen in `tests/README.md`. Szenen, die auf `finish()`-Nebenwirkungen einzelner Animationen angewiesen sind, sollten weiterhin `jobs=None` nutzen.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # nur numpy/dict/list usw.

    def construct(self):
        data = prepared()                      # außerhalb des Aufzeichnungsablaufs None
        world = shared_prepare("world-v3", build_world)   # ebenfalls nur einmal berechnet
```

`prepared()` gibt `None` zurück, wenn die Szene direkt ausgeführt wird (kein Recorder), daher sollte ein Fallback beibehalten werden, wenn die Szene auch eigenständig laufen muss. `shared_prepare(key, builder, version=...)` ist ein kleiner prozessübergreifender Cache für Fälle, in denen die Umstrukturierung in eine Classmethod unpraktisch ist; erhöhen Sie `version`, wenn sich die Eingaben des Builders ändern.

#### Beispiel: `scene` (Klasse / Instanz / Callable ohne Argumente)

Dieselbe Szene wird dreimal mit drei verschiedenen Übergabestilen aufgezeichnet: die Klasse übergeben (RTM baut selbst eine Instanz und führt `setup()`+`construct()` aus), eine Instanz übergeben, eine Funktion ohne Argumente übergeben.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # Übergabestil-Label: Klasse / Instanz / Callable ohne Argumente

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # den aktuellen Übergabestil auf dem Bildschirm anzeigen
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # blaues Quadrat
        self.add(label)   # das Label in die Szene einfügen
        win.play(Create(sq), run_time=0.8)   # das Quadrat zeichnen
        win.play(sq.animate.scale(1.2), run_time=0.6)   # das Quadrat vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # gleiche Szene, auf die Instanzform geändert


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # gleiche Szene, auf die Callable-ohne-Argumente-Form geändert


def run_callable():
    SceneFormCallable().construct()   # Callable-ohne-Argumente-Form: eine Funktion ohne Argumente, die die Szene bis zum Ende ausführt


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # Klasse: die häufigste Form
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # Instanz: selbst erstellen und übergeben
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # Callable ohne Argumente: der gesamte Ablauf wird von Ihnen geschrieben
```

Was dieser Code tut: Die drei Unterklassen tauschen nur das Label gegen `scene = class` / `scene = instance` / `scene = callable` aus, und der Szeneninhalt ist exakt derselbe; anschließend zeichnen drei `fast_record_scene`-Aufrufe ihn in den drei Formen **Klasse, Instanz, Callable ohne Argumente** auf, und die drei erzeugten Clips entsprechen den drei Panels im Video.

Wenn Sie eine Klasse übergeben, baut RTM eine Instanz für Sie und führt `setup()`+`construct()` aus; wenn Sie eine Instanz übergeben, führt es die von Ihnen angegebene aus; wenn Sie eine Funktion übergeben, ruft es sie einfach auf, und was sie ausführt, hängt vollständig von der Funktion ab (im Beispiel ist es `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> Hinweis: Wenn Sie ein Callable ohne Argumente übergeben, ruft RTM `setup()` **nicht** für Sie auf — wenn Ihre Szene von `setup()` abhängt (zum Beispiel wird der Framing-Kasten von `MovingCameraScene` in `setup()` aufgebaut), übergeben Sie entweder eine Klasse/Instanz oder rufen es selbst in der Funktion auf. Für den Alltag übergeben Sie einfach die Klasse.

#### Beispiel: `out_path` (Ausgabepfad)

`out_path` ist einfach „wo die Datei landet“: den Dateipfad direkt angeben, nicht existierende Unterverzeichnisse werden automatisch erstellt, und es läuft nicht über das `media_dir`-Verzeichnisvorlagen-Set.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # den Ausgabepfad auf dem Bildschirm anzeigen
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # blaues Quadrat
        self.add(label)   # das Label in die Szene einfügen
        win.play(Create(sq), run_time=0.8)   # das Quadrat zeichnen
        win.play(sq.animate.scale(1.2), run_time=0.6)   # das Quadrat vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path gibt den Dateipfad direkt an, Unterverzeichnisse werden automatisch erstellt
```

Was dieser Code tut: Der Szeneninhalt ist derselbe wie im vorherigen Beispiel, nur enthält der Aufruf `out_path="clips/demo.mp4"` — die Ausgabe landet direkt in `demo.mp4` unter dem Unterverzeichnis `clips/`, und `clips/` wird automatisch erstellt, falls es nicht existiert.

Das in die Seite eingebettete Video ist diese Datei selbst (schließlich gemäß der Namenskonvention als `assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4` veröffentlicht).

<video src="../../../en_US/01-Scenes-and-Kameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> Hinweis:
>
> - Wenn `out_path` nicht übergeben wird, schreibt es standardmäßig nach `~/Downloads/output.mp4`, und es ist leicht, versehentlich Ihr Desktop-Downloads-Verzeichnis zu füllen — besser jedes Mal explizit einen Pfad angeben.
> - In einer Multi-Window-Szene schreibt das zweite Fenster `xxx_part2.mp4`; lassen Sie es nicht mit einem von Ihnen vergebenen Dateinamen kollidieren.

#### Beispiel: `fps` (Bildrate konfigurierbar)

Dieselbe Szene fordert `fps=30` und `fps=60` an und zeichnet jeweils einen Clip auf: **beide werden wie angefordert ausgegeben** — 30 fps sind 57 Frames, 60 fps sind 114 Frames, beide 1,90 s lang. Auch das Frame-Raster (`ce_frame_count`) wird nach dieser Bildrate gelegt, daher laufen `scene.time` und der Rhythmus der Animation mit der Bildrate mit; es wird nicht ein 60-fps-Clip schneller oder langsamer abgespielt.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # angeforderte Bildrate: 30 heißt wirklich 30 fps (die Framezahl ist die Hälfte von 60 fps)

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # die angeforderte Bildrate auf dem Bildschirm anzeigen
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # blaues Quadrat
        self.add(label)   # das Label in die Szene einfügen
        win.play(Create(sq), run_time=0.8)   # das Quadrat zeichnen
        win.play(sq.animate.scale(1.2), run_time=0.6)   # das Quadrat vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


class FpsDemo60(FpsDemo):
    FPS = 60   # gleiche Szene, fordert 60 fps an


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   #fps=30: gibt 30 fps aus (auch das Frame-Raster wird auf 30 umgestellt)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   #fps=60: gleiche Szene, 114 Frames
```

Was dieser Code tut: Die beiden Clips unterscheiden sich nur in `fps=30` / `fps=60` im Aufruf (die Szene schreibt die Zahl nur auf das Label). Der Unterschied liegt ganz auf der Zeitachse: der 30-fps-Clip hat in 1,90 s nur 57 Frames, der 60-fps-Clip 114 Frames, und die Bewegung ist auf dem Bildschirm gleich schnell.

30 fps (1920×1080, 57 Frames):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 Frames):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> Hinweis: Ganze Zahlen außerhalb der Matrix (zum Beispiel 75) werden trotzdem gerendert, es wird nur eine Zeile `[rtm] 75 fps is outside the tested rates ...` ausgegeben; Nicht-Integer, <1 und >240 lösen `OutputFormatError` aus und werden nicht stillschweigend auf 60 geändert.

#### Beispiel: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (kein Clip)

Diese fünf Parameter ändern „ob aufgezeichnet wird, wohin aufgezeichnet wird, ob überschrieben wird, ob das temporäre Verzeichnis behalten wird, ob gesprochen wird“; der Bildinhalt ist exakt derselbe (es wird möglicherweise nicht einmal ein Video erzeugt), daher sind nur der Code und die gemessene Ausgabe angegeben, kein Video. Die folgende Prüfung ist im Demo-Skript enthalten; führen Sie `python 05-RTM-Record-and-Window-Options.py probes` aus, um sie zu reproduzieren:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: nur Frames zählen, keine Aufnahme und keine Datei
    print("count_only return value: ", result)   # out_path wird wie gewohnt zurückgegeben, aber die Datei ist nicht auf dem Datenträger
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: ein BMP-Verzeichnis nach Framebereich exportieren, keine MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: die temporäre Ausgabe dieses Laufs behalten
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: Fehler, wenn das Ziel bereits existiert
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: Ziel existiert bereits
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: keine Fortschrittszeilen ausgeben
```

Gemessene Ausgabe (in Reihenfolge):

| Parameter | Gemessenes Verhalten |
| --- | --- |
| `count_only=True` | gibt `[FastRecord] Count: 114 frames` aus, schreibt keine Dateien; `files` im Rückgabewert ist eine leere Liste |
| `segment=(0, 30)` | gibt `[FastRecord] BMP mode (0, 30)` und `[FastRecord] BMP: 30 frames in ...` aus; das Verzeichnis enthält `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | die temporäre Ausgabe dieses Laufs bleibt an Ort und Stelle (standardmäßig wird nur sie entfernt; gemeinsame Caches bleiben immer erhalten) |
| `overwrite=False` | wenn das Ziel bereits existiert, wird `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` ausgelöst |
| `verbose=False` | gibt keine Fortschrittszeilen wie `[record] window #1 -> ...` / `[FastRecord] ...` aus |

> Hinweis:
>
> - `segment` exportiert eine **BMP-Sequenz** (unkomprimiert, belegt viel Speicherplatz); verwenden Sie es, um an eine Frame-für-Frame-Toolchain anzuknüpfen; wenn Sie nur wissen möchten, „wie viele Frames diese Animation hat“, verwenden Sie `count_only=True`, das am schnellsten ist.
> - Der Schutz von `overwrite=False` prüft nur, ob die Datei existiert, er vergleicht keine Inhalte — er eignet sich gut, um Überschreibungen in Batch-Skripten zu verhindern.

### `record_scene(...)` (Live-Aufzeichnung mit sichtbarem Fenster)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `scene` | `Scene`-Klasse / -Instanz / Callable ohne Argumente | —(erforderlich) | die auszuführende Szene, die drei Formen sind dieselben wie bei `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | der Ausgabepfad der `.mp4`-Datei, wie oben |
| `fps` | `int \| None` | `None` → die Bildrate des Fensters selbst (Standard 60) | Aufnahme-Bildrate, jede ganze Zahl 1–240; ungetestete Bildraten warnen nur einmal |
| `overwrite` | `bool` | `True` | wie bei `fast_record_scene` |
| `cleanup` | `bool` | `True` | wie bei `fast_record_scene` |
| `verbose` | `bool` | `True` | wie bei `fast_record_scene` |
| `encoder` usw. | — | siehe „Encoder-Parameter“ | wie bei `fast_record_scene` (auch die Live-Pipeline geht direkt an ffmpeg) |

Der einzige Unterschied zu `fast_record_scene` ist eine Sache: **Das Fenster muss sichtbar sein**; die Animation läuft in Echtzeit ab, und ein Hintergrund-Thread greift den Bildschirm ab, während er zusieht (unter der Haube ist es `win.start_record(...)` ... `win.stop_record()`). Es eignet sich für Situationen, in denen Sie rendern, während Sie jemandem etwas zeigen; für die Batch-Clip-Produktion ist `fast_record_scene` deutlich schneller.

#### Beispiel: `record_scene`

Dieselbe Animation wird live aufgezeichnet: Ein sichtbares Fenster erscheint, sie läuft nach Wanduhr bis zum Ende ab, und ein Hintergrund-Thread nimmt den Bildschirm auf und setzt eine MP4 zusammen.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erstellen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # Live-Aufzeichnung: das Fenster ist sichtbar
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # blaues Quadrat
        self.add(label)   # das Label in die Szene einfügen
        win.play(Create(sq), run_time=0.8)   # das Quadrat zeichnen
        win.play(sq.animate.scale(1.2), run_time=0.6)   # das Quadrat vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # Live-Aufzeichnung mit sichtbarem Fenster: ein Fenster anzeigen, nach Echtzeit ausführen
```

Was dieser Code tut: Der Szeneninhalt ist derselbe wie zuvor (das Label ist auf `record_scene = live window` geändert), aber die Aufzeichnung erfolgt über `record_scene` — Sie sehen, wie das Fenster wirklich erscheint und die Animation bis zum Ende abspielt, die Konsole gibt `[Record] Recording to ... at 60 fps` aus, und am Ende meldet sie `Captured N frames in X.Xs (... fps), encoding ...`.

Das Timing des Ausgabevideos entspricht der realen Wiedergabe.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> Hinweis: Die **Framezahl der Live-Aufzeichnung ist nicht garantiert mit dem Offline-Rendering ausgerichtet** — sie richtet sich nach der Wanduhr (einschließlich Start-/Abschlusszeit des Fensters), und die Aufnahmegeschwindigkeit ist auch durch die Maschinenleistung begrenzt (auf dieser Maschine gemessen etwa 6,5 Bilder/Sekunde Aufnahme; der Clip wird nach tatsächlicher Dauer auf 60 fps umgelegt, daher ist das Bild etwas ruckelig, aber der Rhythmus stimmt: 130 Frames / 2,17 s, verglichen mit den 114 Frames / 1,90 s offline).
>
> Für Frame-genaue reproduzierbare Ausgabe verwenden Sie `fast_record_scene`.

### Encoder-Parameter (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

Beide Aufnahmefunktionen akzeptieren dieselbe Gruppe von Encoder-Parametern, und ihre Standardwerte sind die Quelle aller Zahlen und aller Clips in dieser Dokumentation: **x264 `-crf 18 -preset fast`**. Wird keiner übergeben, ist die ffmpeg-Befehlszeile byte-identisch zu vorher.

| Parameter | Umgebungsvariable | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | jeder ffmpeg-H.264-Encoder: `h264_vaapi` (Linux, iGPU/dGPU), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | Qualität 0–51 (kleiner ist besser): x264s CRF, NVENCs CQ, VAAPIs QP, QSVs global_quality. Bei Hardware-Encodern ersetzt sie die Bitrate |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | Geschwindigkeitsstufe für x264 / NVENC (`ultrafast` … `veryslow`); Encoder ohne diese Option ignorieren sie |
| `bitrate` | `RTM_VIDEO_BITRATE` | bei Hardware `12M` | Bitrate statt Qualität; `-bufsize` ist das Doppelte der Bitrate |
| `threads` | — | wählt der Encoder | begrenzt die Zahl der Encoder-Threads; bei `jobs=N` automatisch nach `(cpu - jobs) / jobs` berechnet |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | erstes `/dev/dri/renderD*` | Rendering-Knoten für `*_vaapi`; fehlt er auf der Maschine, wird `ValueError` ausgelöst mit dem Hinweis, auf `libx264` zurückzugehen |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   #Linux-Hardware-Encoding
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   #NVIDIA live
```

Gemessen (Intel-Arc-iGPU, 1080p60, das Bild ändert sich in jedem Frame): `h264_vaapi` kodiert einen Frame in **5,3 ms**, x264 braucht bei gleicher Qualität **14,2 ms**, die CPU-Zeit ist also 6-mal geringer (`crf=20` ergibt 47 dB PSNR gegenüber der Quelle). Eine einzelne RTM-Szene ist aber meist zuerst durch das Rendering begrenzt, daher spart Hardware-Encoding vor allem CPU und gibt `jobs=N` Kerne frei; Standard bleibt x264, bestehende Clips und Benchmark-Daten ändern sich nicht.

> VAAPI benötigt den Intel-iHD-Treiber im System (`intel-media-driver`), sonst meldet ffmpeg `Failed to initialise VAAPI connection`. Ist der Encoder nicht verfügbar, erscheint der Fehler von ffmpeg selbst (`Unknown encoder ...`); es wird **nicht stillschweigend auf x264 zurückgefallen**.

### macOS: VideoToolbox (Standard)

Die Offline-Aufzeichnung unter macOS **läuft standardmäßig nicht mehr über die ffmpeg-Pipeline**: Die Frames gehen auf der GPU direkt an VideoToolbox (AVAssetWriter), ohne 1080p-Rücklesen, ohne Pipeline; die versteckte Aufzeichnung überspringt außerdem das Fenster-Present (`RTM_NO_PRESENT`, unter macOS standardmäßig an). Gemessen auf M4 (1080p60, 240 Frames, 5 Läufe):

| Szene | CE 0.21 | RTM Standard (VT) | erzwungene Pipe (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/Frame | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** schaltet zurück auf die x264-Pipeline; die „Encoder-Parameter“ oben gelten nur für die Pipeline, nicht für VT.
- **`RTM_VT_BITRATE`** (Standard `12000000`) setzt die Ziel-Bitrate der Media-Engine.
- Fehlt `Vulkan_VTStart` im Build (alte dylib) oder hat die Maschine keinen Hardware-Encoder, wird **automatisch** auf die Pipeline zurückgefallen, ohne Fehler.
- Regressionsprüfung: `python scripts/bench/mac_vt_verify.py` (240 Frames Frozen Hold, identische framemd5 mit/ohne Present, byte-identische Pipe).

### Laufzeit-Schalter (Diagnose / Statik-Layer / Kompilierhinweis)

Diese Schalter stehen nicht in der Funktionssignatur; sie werden direkt als Umgebungsvariable gesetzt und wirken, sobald sie nicht leer sind:

| Umgebungsvariable | Standard | Wirkung |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | nicht gesetzt | nicht leer: nach jeder `play` eine Statistikzeile (siehe unten) |
| `RTM_NO_STATIC_LAYER` | nicht gesetzt (Statik-Layer aktiv) | nicht leer: Statik-Layer aus, jedes Bild wird vollständig gezeichnet |
| `RTM_NO_PRESENT` | bei versteckter Aufnahme + macOS automatisch an | `1` / `0` erzwingt an oder aus (X11, Windows standardmäßig nicht erzwungen) |
| `RTM_WAIT_POPUP` | `1` | `0`: das Wartefenster beim Formelkompilieren ausschalten |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | wie lange vor dem Erscheinen des Hinweisfensters gewartet wird (Sekunden) |
| `RTM_WAIT_ICON` | eingebautes `wait.ico` | eigenes Symbol für das Hinweisfenster |
| `RTM_LANG` | folgt dem System | Sprache des Hinweisfensters: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: eine Zeile pro `play`

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| Feld | Bedeutung |
| --- | --- |
| `240f` / `1.79s` | Frames und Wanduhrzeit dieser `play` |
| `static=on` / `off` | ob der Statik-Layer in diesem Abschnitt gewirkt hat |
| `mesh=0v` | die größte Vertexzahl eines 3D-Mesh-Batches in diesem Abschnitt |
| `tex_uploads` | wie viele Texturen in diesem Abschnitt neu hochgeladen wurden |
| `post=off` | ob Bloom / Tonemapping (`set_post`) aktiv ist |

Damit findet man am direktesten „welcher Abschnitt ist langsam“: bei langsamem Rendering auf `static` schauen, bei häufig wechselnden Texturen auf `tex_uploads`, bei 3D-Szenen auf `mesh`.

#### Statik-Layer (standardmäßig an, `RTM_NO_STATIC_LAYER` schaltet ihn aus)

Bei der versteckten Offline-Aufzeichnung (`fast_record_scene`, standardmäßig `hidden=True`) bäckt RTM einen Teil in ein Bild, sobald diese `play` beweisen kann, dass er sich **nicht ändert** (kein Updater, kein 3D-Mesh, keine eigene Kamera / kein Kamerabild), und zeichnet in den folgenden Frames nur noch die Mobjects neu, die sich bewegen. `static=on` in `RTM_DIAGNOSTICS` zeigt, dass er arbeitet.

**Gebäckt wird immer der Abschnitt „vor dem ersten beweglichen Wurzelobjekt“**: Der Statik-Layer wird als Hintergrund einmal gezeichnet, deshalb landen statische Objekte, die hinter beweglichen Objekten stehen (etwa eine Titeltafel, die über der Animation liegt), nicht im Backing und werden weiterhin in der ursprünglichen Reihenfolge danach gezeichnet — das entspricht der `static_mobjects`-Suffixregel von ManimCE. `static=off` kann auch einfach bedeuten, dass es keinen solchen statischen Präfix gibt.

Lokaler static-Benchmark (1200 Quadrate + 8 Labels + ein rotierendes Quadrat, 240 Frames): **15 ms/Frame**, mit `RTM_NO_STATIC_LAYER=1` abgeschaltet **70 ms/Frame**.

> An und aus ist **nicht byte-identisch**: Frame für Frame mit verlustfreier Kodierung (`encoder="ffv1"`) verglichen unterscheiden sich in dieser Szene auf dieser Maschine etwa **0,15 %** der Pixel (maximal rund 20 Stufen), und zwar alle an Stellen, „wo die Anti-Aliasing-Kante eines beweglichen Objekts auf der Anti-Aliasing-Kante eines statischen Objekts liegt“ — der Statik-Layer löst den statischen Inhalt zuerst in ein Bild auf und komponiert dann, und die Reihenfolge dieser beiden AA-Schichten lässt sich nicht reproduzieren. ManimCEs `static_image` arbeitet genauso, das ist also keine RTM-Eigenheit. Die md5 einer `mp4` unterscheidet sich insgesamt, weil der Encoder diesen Rest weiterreicht; nehmen Sie sie nicht als Maß für Rendering-Unterschiede. Wenn Sie eine vorhandene Datei streng reproduzieren müssen, zeichnen Sie mit `RTM_NO_STATIC_LAYER=1` neu auf.

### `MLWindow(w, h, hidden, device)` (Fenster und Bildformat)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | Ausgabebreite (Pixel). Jede gerade Zahl von 320–7680 wird akzeptiert; ungerade, <320, >7680, Fläche >33,2 Mpx lösen `OutputFormatError` aus |
| `h` | `int \| None` | `None` → 1080 | Ausgabehöhe, wie oben; `w*h` bestimmt `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | Ausgabe-Bildrate, ganze Zahl 1–240 (Keyword-Argument) |
| `hidden` | `bool \| None` | `None` → folgt dem Klassenattribut `_hidden_default` | **Kann angegeben werden**: `True` (als verborgenes Fenster aufbauen) / `False` / `None` (dem Standard folgen). Wird normalerweise nicht direkt übergeben: `fast_record_scene(hidden=...)` hat es bereits für Sie gesetzt |
| `device` | `int \| str \| None` | `None` → automatisch | welche Grafikkarte, siehe „Grafikkarte wählen“ unten |

#### Grafikkarte wählen (`device` / `RTM_VULKAN_DEVICE`)

Standardmäßig wird **die dedizierte GPU bevorzugt**: Auf Maschinen mit Hybridgrafik wird nicht mehr stillschweigend die erste aufgezählte Karte genommen (meist die iGPU). Beim Initialisieren des Fensters wird die tatsächlich verwendete Karte ausgegeben:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| Schreibweise | Bedeutung |
| --- | --- |
| nicht übergeben / `None` / `"auto"` | bevorzugt `discrete`, sonst das Gerät mit dem größten VRAM |
| `0`, `1` … | Index von `vkEnumeratePhysicalDevices` |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | das Gerät mit dem größten VRAM dieser Klasse |
| `"5080"`, `"nvidia"`, `"radeon"` | **Teilstring des Gerätenamens, ohne Beachtung der Groß-/Kleinschreibung** |

`MLWindow`, `fast_record_scene`, `record_scene` und `FrameServer` akzeptieren alle `device=`; alternativ die Umgebungsvariable `RTM_VULKAN_DEVICE` setzen. **Passt nichts, werden alle Geräte aufgelistet und ein Fehler ausgelöst**, es wird nicht stillschweigend eine andere Karte genommen:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   #nach Namen
MLWindow(1920, 1080, device=0)                          #nach Index
record_scene(MyScene, "live.mp4", device="discrete")    #nach Typ
```

**Ausgabespezifikation**: Standard `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` sind nur Standardwerte, keine Obergrenzen). Angeforderte Größe/Bildrate werden ausgeführt; die Prüfung liegt gesammelt in `real_time_manim/output_format.py`: gerade Kantenlänge 320–7680 px, Fläche ≤ 33,2 Mpx, ganzzahlige Bildrate 1–240; gültige Kombinationen außerhalb der Matrix geben eine Hinweiszeile aus, abwegige Werte lösen `OutputFormatError` aus und nennen die verletzte Regel. Bei nicht 16:9 folgt `config.frame_width` dem Pixel-Seitenverhältnis (`8 * w / h`), daher landen `to_edge`/`to_corner` wie bei ManimCE.

Nachdem das Fenster erstellt wurde, bindet `win.scene = self` die manim-Szene daran, `win.play(...)` treibt die Wiedergabe an, und `win.close()` schließt ab (wenn **vom Aufzeichnungshelfer umschlossen**, beendet es unterwegs auch die Kodierung: `record._AutoRecord` führt `_finish_fast_record()` / `stop_record()` vor dem echten `MLWindow.close()` aus, siehe den Abschnitt `enable_fast_record` auf dieser Seite).

#### Beispiel: `w` / `h` / `hidden` (eine Gruppe stark verwandter Parameter)

Die beiden Clips fordern je eine Größe an (960×540 / 1080×1080), und die Ausgabe hat genau diese Größe — das Fenster entscheidet nicht mehr über die Ausgabegröße, die Sichtbarkeit beeinflusst nur, ob auf dem Desktop ein Fenster erscheint. Der 1:1-Clip zeigt zugleich die neue Seitenverhältnis-Regel: `frame_width` wird zu 8, und Zentrierung sowie `to_edge(UP)` liegen wie bei ManimCE.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # Fensterparameter: Größe + ob verborgen
    W, H = 960, 540   # Fenstergröße: was angefordert wird, wird ausgegeben (gerade Kantenlänge, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # ein RTM-Fenster erstellen: "w" / "h" sind genau diese beiden Parameter
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # diese Gruppe Fensterparameter auf dem Bildschirm anzeigen
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # blaues Quadrat
        self.add(label)   # das Label in die Szene einfügen
        win.play(Create(sq), run_time=0.8)   # das Quadrat zeichnen
        win.play(sq.animate.scale(1.2), run_time=0.6)   # das Quadrat vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # auf 1:1 umstellen: die Bildbreite folgt dem Pixel-Seitenverhältnis zu 8 (frame_width = 8 * w / h)
    W, H = 1080, 1080   # quadratische Ausgabe: to_edge(UP) / Zentrierung bleiben wie bei ManimCE


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   #hidden=True: das Fenster erscheint nie (für Größen, die nicht auf den Bildschirm passen)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   #1:1-Ausgabe: die Position zentrierter Elemente bestimmt frame_width
```

Was dieser Code tut: `MLWindowDemo` fordert `MLWindow(1920, 1080)` an, `MLWindowBig` fordert `MLWindow(1080, 1080)`; beide laufen mit `hidden=True` (offline mit voller Geschwindigkeit, kein Popup), und das Label schreibt die angeforderte Größe auf das Bild.

960×540 (16:9):

<video src="../../../en_US/01-Scenes-and-Kameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Kameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> Hinweis:
>
> - Die Größe eines sichtbaren Fensters (`hidden=False`) bestimmt der Fenstermanager: Was nicht auf den Bildschirm passt, wird von ihm umgeschrieben, und die Aufzeichnung skaliert es auf die angeforderte Größe zurück; für exakte große Formate `hidden=True` verwenden.
> - Bei `hidden=False` stiehlt das Fenster den Fokus und schließt sich nach der Aufzeichnung automatisch.

### `MLWindow.set_post(...)` (Bloom / Tonemap)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

Aktiviert den nativen Post-Pass für dieses Fenster. Alles ist optional; ein ausgelassener Parameter behält seinen aktuellen Wert.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` überspringt die Kopie und jeden Post-Pass; das Bild entspricht dann genau dem Pfad ohne Post |
| `bloom` | `float` | `0.6` | wie viel unscharfes Highlight hinzugefügt wird (`0` deaktiviert das Leuchten) |
| `threshold` | `float` | `0.82` | Luma, ab dem ein Pixel in den Bright-Pass eingeht |
| `knee` | `float` | `0.12` | Soft-Knee-Breite um `threshold` |
| `exposure` | `float` | `1.0` | Multiplikator vor der Tonkurve |
| `radius` | `float` | `1.6` | Unschärferadius in Texeln halber Auflösung |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` oder `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

Hinweise:

- Der Pass läuft, nachdem die Szene aufgelöst wurde und bevor Screenshot/Present erfolgt, daher enthalten `win.screenshot(...)`, `fast_record_scene` und `record_scene` ihn alle.
- `set_post(bloom=0, tonemap="none")` ist pixelidentisch damit, Post ausgeschaltet zu lassen.
- `tonemap="aces"` ist ein echtes Grading (Weiß 255 wird zu ~204, und Mitteltöne werden angehoben). Kompensieren Sie mit `exposure`, wenn Sie es auf eine bereits helle Szene anwenden; `"none"` fügt nur das Leuchten hinzu und lässt das Basisbild unangetastet.
- Die Kosten sind eine Kopie in voller Auflösung plus einige Durchläufe in Viertelauflösung; bei 1080p gemessen bleiben sie innerhalb des Frame-Zeit-Rauschens.
- Ohne Code: `RTM_POST=1` (oder `RTM_POST=aces`) aktiviert es für jedes Fenster; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` und `RTM_POST_TONEMAP` überschreiben die einzelnen Werte.

### `MLWindow.enable_fast_record(...)` (der Low-Level-Einstiegspunkt für die Aufzeichnung)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `path` | `str` | —(erforderlich) | der MP4-Ausgabepfad (Pipe-Modus) oder das BMP-Frame-Verzeichnis im `segment`-Modus |
| `fps` | `int \| None` | `None` → 60 | Bildrate; ganze Zahl 1–240, außerhalb der Matrix wird eine Hinweiszeile ausgegeben |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → BMP-Verzeichnismodus |
| `hidden` | `bool` | `True` | das Fenster ausblenden (unter win32 `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | nur Frames zählen: keine Aufnahme, kein GPU-Rendering |

Innerhalb von `fast_record_scene` ist dies genau das, was nach dem Erstellen eines `MLWindow` aufgerufen wird; **der Abschluss der Kodierung erfolgt durch das `close`, das von `record._AutoRecord` umschlossen wird, das von `fast_record_scene` / `record_scene` installiert wird, welches zuerst `_finish_fast_record()` (oder `stop_record()`) aufruft und dann das echte `MLWindow.close()` ausführt** (`record.py:181-186`, `window/recording.py:217-221`).

Für den Alltag reicht `fast_record_scene`; verwenden Sie diese Ebene nur, wenn Sie das Fenster direkt steuern müssen. Das Low-Level-Gegenstück zur Live-Aufzeichnung ist `win.start_record(path, fps=60)` ... `win.stop_record()` (dieses Paar verwendet `record_scene`).

Dieser Abschnitt hat keinen Clip: Jeder seiner Parameter teilt Name und Bedeutung mit `fast_record_scene`, und der Bildschirmeffekt ist in den entsprechenden Beispielen oben zu sehen.

> Hinweis: Diese Ebene direkt zu verwenden bedeutet, dass Sie für den Abschluss verantwortlich sind — `MLWindow.close()` selbst **führt keinen Abschluss der Aufzeichnungskodierung durch**, und **`enable_fast_record(...)` + `win.close()` von Hand aufzurufen schließt nicht ab**; Sie müssen das interne `win._finish_fast_record()` aufrufen (interne API, in normalen Szenen nicht erforderlich). Wenn Sie es vergessen (bei Verwendung von `fast_record_scene` bedeutet das, `win.close()` zu vergessen), wird die ffmpeg-Pipe nicht geschlossen, und das Video ist unvollständig / existiert nicht.
>
> Außerdem beginnen die im `segment`-Modus geschriebenen BMP-Dateinamen bei `frame_000000.bmp`; sortieren Sie sie nach Bedarf.

**Zusammenfassung**: Drei Dinge erzeugen einen Clip — die Szene an `fast_record_scene` übergeben (oder `record_scene`, wenn ein sichtbares Fenster gewünscht ist), die Datei an `out_path` geben, das Format (Breite, Höhe, Bildrate) über `MLWindow(w, h, fps=...)` oder `width=`/`height=`/`fps=` der Aufnahmefunktion bestimmen; alle übrigen `config`-/Kommandozeilen-Gewohnheiten werden abgelegt.

Die Hintergrundfarbe ist der einzige verdrahtete Config-Schlüssel, siehe [01-Qualität-und-Ausgabe](01-Qualität-und-Ausgabe.md).

Clip-Status: `scene_forms` 342 Frames / 5,70 s, `out_path` 114 Frames / 1,90 s, `fps-30` 57 Frames / 1,90 s (30 fps), `fps-60` 114 Frames / 1,90 s, `mlwindow-540` und `mlwindow-1080` je 114 Frames / 1,90 s; `record_scene` 130 Frames / 2,17 s. Die Bilder der beiden fps-Clips sind Frame für Frame deckungsgleich, nur die Framezahl unterscheidet sich — genau das ist der Beweis, dass die Bildrate wirklich übernommen wird.

---

Siehe auch: [01-Qualität-und-Ausgabe](01-Qualität-und-Ausgabe.md) | [03-Pfade-und-Fenster](03-Pfade-und-Fenster.md) | [04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt](04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md)
