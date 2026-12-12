# Qualität und Ausgabe

Die Menge der Schlüssel in manims `config`, die „Qualität und Ausgabe“ steuern — Auflösung, Bildrate, Format, Ausgabedateiname, ... —, ist in RTM **größtenteils nicht angebunden**: RTM geht nicht durch den manim-Renderer, das Ausgabeformat wird in Python angegeben — das `MLWindow(w, h, fps=)` der Szene (Standard 1920×1080@60) entscheidet, `width=`/`height=`/`fps=` des Recorders können es überschreiben, `RTM_RESOLUTION`/`RTM_FPS` setzen einen Vorgabewert für eine Shell; den Ausgabedateinamen gibt `out_path` der Aufnahmefunktion an.

Nur ein einziger Schlüssel auf dieser ganzen Seite ist tatsächlich angebunden: `background_color` (Hintergrundfarbe); ändere ihn, und die Wirkung ist sofort sichtbar — unten gibt es einen Clip. Es gibt zwei weitere Ausnahmen: `seed` wirkt indirekt, und `renderer` ist etwas, das du stattdessen nicht ausfüllen solltest.

## Parameter

### `config`-Schlüssel für Qualität und Ausgabe (die meisten sind nicht angebunden; `seed` / `renderer` siehe Tabelle)

**Was dies tut**: In ManimCE steuert diese Gruppe von Schlüsseln Auflösung, Bildrate, Ausgabeformat, Dateiname usw.; RTM liest den Pfad für Qualität und Ausgabe überhaupt nicht (sie in einem Skript zu schreiben hat keine sichtbare Wirkung). Es gibt nur zwei Ausnahmen: `seed` legt die Zufallszahlen indirekt über `Scene.__init__` fest, und `renderer` wird vom mitgelieferten ManimCE gelesen (also fülle ihn nicht aus).

Die folgende Tabelle markiert Punkt für Punkt den Anbindungsstatus von RTM und „wer dafür zuständig ist“.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | nicht angebunden: die Ausgabebreite wird durch `MLWindow(w, h)` bestimmt (jede gerade Zahl 320–7680 px) |
| `pixel_height` | `int` | `1080` | nicht angebunden: die Ausgabehöhe, wie oben |
| `quality` | `str \| None` | `high_quality` | nicht angebunden: du **kannst** `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality` **eintragen**, aber RTM ändert die Parameter nicht nach Stufe, das Bild bleibt unabhängig davon gleich (Größe/Bildrate über `MLWindow(w, h, fps=)`) |
| `frame_rate` | `float` | `60` | nicht angebunden: die Bildrate wird durch `fast_record_scene(fps=...)` oder `MLWindow(..., fps=)` vorgegeben (ganze Zahl 1–240) |
| `format` | `str \| None` | `mp4` | nicht angebunden: du **kannst** `png` / `gif` / `mp4` / `webm` / `mov` **eintragen**, aber RTM gibt nur `mp4` aus; um ein Bild pro Frame zu erhalten, nutze `segment=(...)`, um BMP zu exportieren |
| `output_file` | `str` | `""` | nicht angebunden: der Ausgabedateiname wird durch `fast_record_scene(out_path=...)` vorgegeben |
| `background_color` | `ManimColor` | `BLACK` | **angebunden**: der einzige Schlüssel, der funktioniert, siehe den Abschnitt unten |
| `background_opacity` | `float` | `1` | nicht angebunden: du **kannst** 0–1 **eintragen**, aber die Löschfarbe, die RTM nach unten schickt, hat nur RGB, sodass die Ausgabe immer undurchsichtig ist |
| `transparent` | `bool` | `False` | nicht angebunden: RTM gibt keinen transparenten Hintergrund aus (die Zeile darüber mit 0 zu füllen hilft ebenfalls nicht) |
| `save_last_frame` | `bool` | `False` | nicht angebunden: wenn du nur ein einzelnes Frame möchtest, nutze `segment=(n, n+1)`, um BMP zu exportieren |
| `write_to_movie` | `bool` | `True` | nicht angebunden: wenn du keine Datei schreiben möchtest, nutze `count_only=True` (nur Frames zählen, nichts schreiben) |
| `write_all` | `bool` | `False` | nicht angebunden: RTM kennt kein Konzept „jede Szene in der Datei rendern“; um eine bestimmte Szene zu rendern, rufe sie einfach nacheinander in deinem eigenen Skript auf |
| `save_sections` | `bool` | `False` | nicht angebunden: wenn du eine Ausgabe in Abschnitten möchtest, teile sie in mehrere Szenen auf und nimm sie getrennt auf |
| `zero_pad` | `int` | `4` | nicht angebunden (Anzahl der Null-Auffüllstellen für den PNG-Index; RTM gibt keine PNG-Sequenz aus) |
| `movie_file_extension` | `str` | `.mp4` | nicht angebunden: immer `.mp4` |
| `from_animation_number` | `int` | `0` | nicht angebunden: um ab der N-ten Animation zu rendern, kommentiere die `win.play(...)`-Aufrufe davor aus |
| `upto_animation_number` | `int` | `-1` | nicht angebunden: wie oben — um bis zu einem Punkt zu rendern, lösche die `win.play(...)`-Aufrufe danach |
| `preview` | `bool` | `False` | nicht angebunden: um beim Rendern zuzusehen, nutze `fast_record_scene(hidden=False)` oder `record_scene` |
| `show_in_file_browser` | `bool` | `False` | nicht angebunden |
| `verbosity` | `str` | `INFO` | nicht angebunden: du **kannst** `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL` **eintragen**, aber wie viel RTM protokolliert, wird durch `fast_record_scene(verbose=...)` gesteuert |
| `progress_bar` | `str` | `display` | nicht angebunden: du **kannst** `display`/`leave`/`none` **eintragen**, aber RTM gibt nur eine Zeile aus, `[FastRecord] Saved: ...` |
| `disable_caching` | `bool` | `False` | nicht angebunden: RTM hat keinen Teil-Movie-Cache, jeder Lauf ist ein vollständiges Rendern |
| `flush_cache` | `bool` | `False` | nicht angebunden (es gibt keinen Cache zum Leeren) |
| `max_files_cached` | `int` | `100` | nicht angebunden (wie oben) |
| `disable_caching_warning` | `bool` | `False` | nicht angebunden |
| `seed` | `int \| None` | `None` | **wirkt indirekt**: der Standardwert von `Scene.__init__`s `random_seed` ist `config.seed` (wird daraus entnommen, wenn nicht explizit übergeben, dann `random.seed(...)` / `np.random.seed(...)`, `manim/scene/scene.py:180,223-224`) — `config.seed = 42` legt die Zufallszahlen ebenfalls fest. Um die Zufallszahlen festzulegen, ist das explizite Übergeben von `random_seed=...` weiterhin empfohlen (siehe [Spezielle Szenen / 01-MovingCameraScene](../Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md)) |
| `renderer` | `RendererType` | `cairo` | **nicht ausfüllen**: RTMs Renderer ist tatsächlich Vulkan und schaltet wegen dieses Werts nicht auf OpenGL um, **aber sehr viel des mitgelieferten ManimCE-Codes liest ihn** (`Scene.__init__` wählt Renderer/`mouse_point`, `VMobject`-Klassenauswahl usw.); `opengl` einzutragen ändert das Verhalten oder bricht es sogar, es ist also keineswegs „völlig wirkungslos“ |
| `dry_run` | `bool` | `False` | nicht angebunden: die Pipeline ohne Schreiben von Dateien ausführen = `count_only=True` |
| `save_pngs` | `bool` | `False` | nicht angebunden (**veraltet**): für Bild-für-Bild-Bilder nutze `segment=(...)` |
| `save_as_gif` | `bool` | `False` | nicht angebunden (**veraltet**): RTM gibt kein GIF aus, konvertiere das mp4 selbst |

Um Qualität/Ausgabe zu ändern, sind die entsprechenden Einstiegspunkte in RTM diese (die ausführlichen Parameter findest du in [05-RTMs-Aufzeichnungs-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)):

| Was du ändern möchtest | In RTM verwenden | Beschreibung |
| --- | --- | --- |
| Auflösung | `MLWindow(w, h)` | jede gerade Zahl 320–7680 px (Fläche ≤ 33,2 Mpx); außerhalb der Matrix wird eine Hinweiszeile ausgegeben |
| Bildrate | `fast_record_scene(fps=...)` / `MLWindow(..., fps=)` | jede ganze Zahl 1–240, wie oben |
| Ausgabedateiname | `fast_record_scene(out_path=...)` | gib den Dateipfad direkt an; er geht nicht durch die `media_dir`-Verzeichnisvorlage |
| Hintergrundfarbe | `self.camera.background_color` | das Beispiel weiter unten auf dieser Seite |
| Log-Menge | `fast_record_scene(verbose=...)` | `True` gibt eine Fortschrittszeile pro Fenster aus, `False` ist der stille Modus |

Diese Schlüssel haben nichts auf dem Bildschirm zu zeigen (abgesehen von `background_color` erzeugt ihre Änderung kein Bild), daher hat dieser Abschnitt keinen Clip; der einzige, den du tatsächlich sehen kannst, ist die Hintergrundfarbe, siehe den nächsten Abschnitt.

> Hinweis: Diese Gruppe von Schlüsseln in einem Skript zu schreiben **löst keinen Fehler aus**, und die überwiegende Mehrheit **hat auch keine Wirkung** (zwei Ausnahmen: `seed` legt die Zufallszahlen indirekt über den Standardwert von `Scene.__init__`s `random_seed` fest; `renderer` ist stattdessen etwas, das du **nicht ausfüllen solltest**, das mitgelieferte ManimCE liest ihn).
>
> Die einfachste Falle ist zu denken, dass `config.frame_rate = 30` ein 30-fps-Video erzeugt — tatsächlich gibt RTM immer mit 60 fps aus. Wenn du ein Video mit einer anderen Bildrate als 60 fps möchtest, bleibt dir nur, es nach dem Rendern selbst mit ffmpeg zu konvertieren.
>
> Die Kommandozeilen-Flags, die diesen Schlüsseln in ManimCE entsprechen, findest du in [04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt](04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md).

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # Löschfarbe: RTM liest sie in jedem Frame, mit Rückfall auf config.background_color
self.camera.background_opacity: float = 1.0        # nur auf der Kamera erfasst; ein undurchsichtiges MP4 blendet nicht (konsistent mit ManimCE)
```

| Parameter                   | Typ           | Standardwert     | Beschreibung                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | angebunden: du **kannst** jede manim-Farbe **eintragen** — `"#12233a"`, `BLUE`, `"#e8e4d8"`, ...; RTM liest die Löschfarbe in jedem Frame aus `scene.camera.background_color` (mit Rückfall auf `config.background_color`, wenn nicht gesetzt) und schickt sie an die native Schicht |
| `background_opacity` | `float`      | `1`     | nicht angebunden: 0–1 kann gelesen und geschrieben werden, aber es ändert das Bild nicht — CE legt sie nur in den Alpha-Kanal des Frames, und das Alpha wird beim Schreiben des undurchsichtigen Videos verworfen, sodass die finalen Clips beider Engines vollfarbig sind (seit 2026-10-19 stimmen RTM und CE Frame für Frame überein, siehe [01-Camera-die-Cairo-Basiskamera](../Kameras/01-Camera-die-Cairo-Basiskamera.md)) |

#### Beispiel: `background_color` ändern

Dieselbe Szene, nur `background_color` auf einen Wert geändert (plus eine Etikettenfarbe, damit der Text lesbar bleibt), und die Grundfarbe des gesamten Bildschirms wechselt; die beiden Clips sind aneinandergereiht, einer tiefblau und einer cremeweiß.

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # Hintergrundfarbe: ändere sie zu "#e8e4d8" und führe erneut aus, die ganze Löschfarbe folgt
    TXT = "#e8e4d8"   # Etikettenfarbe: ein heller Hintergrund braucht eine dunkle Farbe, um lesbar zu bleiben

    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        self.camera.background_color = self.BG   # "background_color" an die Kamera übergeben: das ist die Löschfarbe
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # die aktuelle Hintergrundfarbe auf dem Bildschirm anzeigen
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # weißes Quadrat: Kontrast zum Hintergrund
        self.add(label)   # das Etikett in die Szene setzen
        win.play(Create(sq), run_time=0.8)   # das weiße Quadrat zeichnen
        win.play(sq.animate.scale(1.25), run_time=0.6)   # das Quadrat etwas vergrößern
        win.play(Wait(0.5))   # 0,5 s warten
        win.close()   # das RTM-Fenster schließen


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # dieselbe Szene, nur "background_color" auf Cremeweiß tauschen
    TXT = "#12233a"   # das Etikett zurück auf Tiefblau tauschen
```

Was dieser Code tut: Er öffnet ein RTM-Fenster und bindet die Szene daran, dann setzt er `self.camera.background_color` auf Tiefblau — ab diesem Frame ist die Löschfarbe des gesamten Bildschirms diese.

Dann setzt er eine Textzeile, die die aktuelle Farbe anzeigt, auf den Bildschirm, zeichnet ein weißes Quadrat und vergrößert es ein wenig, wartet 0,5 s und stoppt; die Unterklasse `BackgroundColorLight` tauscht nur `BG` auf Cremeweiß (und die Etikettenfarbe zurück auf Tiefblau), was den zweiten Clip des Videos erzeugt.

Im Video siehst du also, wie die Grundfarbe über den gesamten Bildschirm von Tiefblau auf Cremeweiß wechselt, während Quadrat, Text und Animation völlig gleich bleiben — das Einzige, was sich ändert, ist der einzelne Parameter, die Löschfarbe.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> Hinweis:
>
> - `background_color` wird in jedem Frame neu gelesen, sodass eine Änderung mittendrin ebenfalls sofort wirkt (das Beispiel setzt sie einmal am Anfang).
> - Bei Farblogik ist das Hex-Format `"#rrggbb"` am robustesten; denke daran, Text-/Formfarben im Kontrast zum Hintergrund zu halten — im Beispiel tauscht der helle Hintergrund das Etikett auf Tiefblau.
> - Verlass dich nicht auf `background_opacity` / `transparent` — RTMs Ausgabe ist immer ein undurchsichtiges mp4.

---

Siehe auch: [02-Frame-und-Koordinaten](02-Frame-und-Koordinaten.md) | [03-Pfade-und-Fenster](03-Pfade-und-Fenster.md) | [05-RTMs-Aufzeichnungs-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)
