# Pfade und Fenster

In `config` sind die Schlüssel, die den **Ausgabepfad** steuern (die Gruppe der Verzeichnisvorlagen rund um `media_dir`) und das **Fenster** (Position/Größe/Vollbild des OpenGL-Vorschaufensters), für den finalen Clip-Pfad in RTM überhaupt nicht angebunden: Die Ausgabe von RTM ist genau der eine Dateipfad, den Sie angeben (`out_path`), und das Fenster wird durch `MLWindow(w, h, hidden)` gesteuert.

**Ausnahme**: `tex_dir` / `text_dir` / `assets_dir` wirken weiterhin für **Zwischenprodukte** (das LaTeX-/Typst-Kompilierungsverzeichnis, das SVG von `Text`, das Bild-/Audio-Suchverzeichnis), und `tex_template` / `tex_template_file` wirken tatsächlich (gemessen am 17.10.2026, siehe die Tabelle unten).

Alles, was Sie möchten, lässt sich umsetzen; nur der Einstiegspunkt hat sich geändert – die Zuordnung zeigt das Beispiel am Ende dieser Seite, die Parameterdetails finden Sie unter [05-RTM-Aufnahme-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md).

## Parameter

### `config`-Ausgabepfad-Schlüssel (Spickzettel C; der finale Clip ist nicht angebunden, Zwischenprodukte siehe `tex_dir` / `text_dir` / `assets_dir`)

**Was dieser Code tut**: In ManimCE setzt diese Schlüsselgruppe Verzeichnisvorlagen wie `media/videos/...` und `media/Tex` zusammen; der **finale Clip** von RTM läuft nicht durch diese Vorlage – das Produkt ist eine einzelne Datei, `out_path` (plus ein temporäres manim-`media/`-Verzeichnis, das nach der Aufnahme automatisch bereinigt wird).

Aber manims eigene LaTeX-/Text-/Bild-Pipeline läuft weiterhin, und die Verzeichnisschlüssel, die sie liest, wirken weiterhin.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | finaler Clip nicht angebunden: Die Vorlage für das Ausgabestammverzeichnis ist nutzlos, RTM erhält den Dateipfad `out_path` direkt. Aber `tex_dir` / `text_dir` verwenden standardmäßig dessen Unterverzeichnisse, daher verschiebt eine Änderung auch die LaTeX-/Text-Zwischenprodukte; beachten Sie außerdem, dass der Aufräumhelfer `util.clear_media()` nur `<cwd>/media` löscht (`real_time_manim/util.py:144-166`) und **nicht** `config.media_dir` folgt |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | nicht angebunden: wie oben |
| `sections_dir` | `str` | `{video_dir}/sections` | nicht angebunden: für abschnittsweise Ausgabe in Szenen aufteilen und separat aufnehmen |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | nicht angebunden |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | nicht angebunden: RTM besitzt keinen Teilcache und erzeugt keine Teilfilme |
| `tex_dir` | `str` | `{media_dir}/Tex` | **wirkt für Zwischenprodukte**: Das LaTeX-/Typst-Kompilierungsverzeichnis ist genau `config.get_dir("tex_dir")` (`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`); eine Änderung verschiebt die `.tex`/`.svg`-Zwischendateien (gemessen am 17.10.2026: nachdem es auf ein temporäres Verzeichnis gesetzt wurde, landeten die `.tex`/`.svg` von `Tex('a + b')` tatsächlich dort); **nicht angebunden ist nur der Ausgabepfad des finalen Clips** (RTM verwendet ausschließlich `out_path`). Standardmäßig liegt es unter `media/`; das `cleanup` des Recorders entfernt es nie (verwenden Sie `clear_tex_cache()`, um den LaTeX-Cache zu leeren) |
| `text_dir` | `str` | `{media_dir}/texts` | **wirkt für Zwischenprodukte**: Das SVG-Cache-Verzeichnis von `Text` ist genau `config.get_dir("text_dir")` (`manim/mobject/text/text_mobject.py:841,1388`; gemessen am 17.10.2026, `Text('hello rtm')` landete im geänderten Verzeichnis), wie oben |
| `log_dir` | `str` | `{media_dir}/logs` | nicht angebunden: RTM schreibt keine Protokolldateien, die Ausgabe erfolgt im Terminal |
| `assets_dir` | `str` | `./` | **wirkt für das Suchverzeichnis**: `get_full_raster_image_path` / `get_full_svg_image_path` (`manim/utils/images.py:27-38`, Audio `manim/utils/sounds.py:24` ebenso) behandeln `config.get_dir("assets_dir")` als eines der standardmäßigen Suchverzeichnisse – zuerst wird der von Ihnen angegebene relative Pfad unverändert versucht, dann eine gleichnamige Datei unter `assets_dir` (gemessen am 17.10.2026: nach einer Änderung konnte eine gleichnamige PNG-Datei im neuen Verzeichnis von `ImageMobject` gefunden werden). **Nicht angebunden ist nur der Ausgabepfad des finalen Clips** |
| `input_file` | `str \| Path` | — | nicht angebunden: RTM hat kein Konzept von „dem gerenderten Skript“ |
| `scene_names` | `list[str]` | `[]` | nicht angebunden: welche Szene gerendert wird = welches `fast_record_scene` Sie in Ihrem eigenen Skript aufrufen |
| `custom_folders` | `str` | `False` | nicht angebunden (die benutzerdefinierte Verzeichnisstruktur schlägt zusammen mit `media_dir` fehl) |
| `tex_template` | `TexTemplate` | Standardvorlage | **wirkt tatsächlich**: `config.tex_template` ist ein echtes `TexTemplate`-Objekt (gemessen am 17.10.2026, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), und RTM durchläuft manims eigene LaTeX-Pipeline (`manim/utils/tex_file_writing.py:56-57,98-99` liest `config["tex_template"]` direkt) – gemessen: Nach dem Hinzufügen einer benutzerdefinierten Kommentarzeile zur Vorlage enthält die geschriebene `.tex`-Datei diese Zeile |
| `tex_template_file` | `Path` | `""` | **wirkt tatsächlich**: Der Getter von `tex_template` führt `TexTemplate.from_file(...)` aus, wenn dieser Schlüssel nicht leer ist (`manim/_config/utils.py:1811-1820`); ihn zu setzen entspricht dem Ersetzen der gesamten Vorlage |
| `plugins` | `list[str]` | `[]` | nicht angebunden: Plugins werden von der manim-Kommandozeile geladen, und RTM verwendet die Kommandozeile nicht |
| `log_to_file` | `bool` | `False` | nicht angebunden |
| `ffmpeg_loglevel` | `str` | `ERROR` | nicht angebunden: RTM startet ffmpeg selbst (stderr wird direkt verworfen), dieser Schlüssel erreicht es nicht |
| `notify_outdated_version` | `bool` | `True` | nicht angebunden |
| `no_latex_cleanup` | `bool` | `False` | nicht angebunden: Das `cleanup` von RTM entfernt nur die temporären Ausgaben dieses Laufs, niemals `media/Tex`; verwenden Sie `clear_tex_cache()`, um LaTeX-Zwischenprodukte zu entfernen |
| `preview_command` | `str` | `""` | nicht angebunden: nach dem Rendern selbst einen Player zum Ansehen öffnen |

> Hinweis:
>
> - Die häufigste Falle: die Ausgabedatei in der `media_dir`-Vorlage „anzuordnen“ und dann nach `media/videos/xxx/1080p60/` zu suchen – RTM erzeugt diesen Pfad schlicht nicht; die Datei liegt genau dort, wo Ihr `out_path` sie angibt (nicht vorhandene Unterverzeichnisse werden automatisch erstellt).
> - Das `cleanup` von RTM entfernt nur die temporären Ausgaben dieses Laufs; die gemeinsam genutzten Caches `media/Tex` und `media/texts` bleiben an Ort und Stelle.

### `config`-Fensterschlüssel (Spickzettel D, alle nicht angebunden)

**Was dieser Code tut**: In ManimCE konfiguriert diese Schlüsselgruppe das OpenGL-Vorschaufenster (Position, Größe, Vollbild, Debug-Schalter); das Fenster von RTM wird durch `MLWindow(w, h, hidden, fps=)` erstellt, Größe/Bildrate werden genau hier angegeben (Standard 1920×1080@60, jede gerade Kantenlänge 320–7680 px, ganze Zahl 1–240 fps), diese Schlüssel selbst sind nicht angebunden.

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | nicht angebunden (das DearPyGUI-Bedienfeld; RTM besitzt es nicht) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | nicht angebunden |
| `fullscreen` | `bool` | `False` | nicht angebunden: Die aufgezeichnete Ausgabe ist immer ein 1920×1080-Frame, unabhängig davon, ob das Fenster im Vollbild ist |
| `window_position` | `str` | `UR` | nicht angebunden: RTM verwaltet die Fensterposition nicht (die Popup-Position folgt dem System) |
| `window_size` | `str \| tuple` | `default` | nicht angebunden: Die Fenstergröße = die beiden Parameter von `MLWindow(w, h)` (Standard 1920×1080, jede gerade Kantenlänge 320–7680) |
| `window_monitor` | `int` | `0` | nicht angebunden (auf welchem Monitor gerendert wird) |
| `force_window` | `bool` | `False` | nicht angebunden: Um ein Fenster zu öffnen, verwenden Sie `fast_record_scene(hidden=False)` oder `record_scene` |
| `enable_wireframe` | `bool` | `False` | nicht angebunden (Wireframe-Debug) |
| `use_projection_fill_shaders` | `bool` | `False` | nicht angebunden (OpenGL-Shader-Kompatibilitätsschalter; RTM verwendet seine eigene Render-Pipeline) |
| `use_projection_stroke_shaders` | `bool` | `False` | nicht angebunden (wie oben) |
| `media_embed` | `bool \| None` | `False` | nicht angebunden (eingebettetes Jupyter-Video) |
| `media_width` | `str` | `60%` | nicht angebunden (wie oben) |

> Hinweis: `hidden` ist der einzige Sichtbarkeitsschalter für ein RTM-Fenster (ein Konstruktorparameter oder `fast_record_scene(hidden=...)`); er wirkt sich nur darauf aus, ob ein Fenster auf **Ihrem Desktop** erscheint – der Inhalt des aufgezeichneten Videos ist exakt derselbe – hierzu gibt es einen Clip-Vergleich, siehe das `MLWindow`-Beispiel in [05](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md).

### Zuordnung auf RTM-Seite: Pfade gehen an `out_path`, Fenster an `MLWindow`

| Was Sie tun möchten | In RTM verwenden | Siehe |
| --- | --- | --- |
| Ausgabedatei angeben | `fast_record_scene(..., out_path="my.mp4")` | das `out_path`-Beispiel in [05](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md) |
| Ausgabe in ein Unterverzeichnis | `out_path="clips/my.mp4"` (Verzeichnis wird automatisch erstellt) | wie oben |
| Fenstergröße | `MLWindow(w, h)` (Standard 1920×1080, jede gerade Kantenlänge 320–7680) | das `MLWindow`-Beispiel in [05](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md) |
| Fenstersichtbarkeit | `fast_record_scene(..., hidden=...)` | wie oben |
| Während des Renderns ansehen / Live-Aufzeichnung | `record_scene(...)` | das `record_scene`-Beispiel in [05](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md) |
| Das temporäre manim-Verzeichnis behalten | `fast_record_scene(..., cleanup=False)` | [05](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md) |

#### Beispiel: config -> RTM-Zuordnung

Dieses Beispiel demonstriert keinen einzelnen Parameter; stattdessen animiert es die Beziehung „wer ist zuständig“ der beiden obigen Tabellen auf dem Bildschirm: eine Zeile für den `config`-Schlüssel, eine Zeile für den tatsächlichen Einstiegspunkt von RTM.

```python
from real_time_manim import Scene, Text, MathTex, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, RIGHT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

def arrow_row(left, right, font_size=30, color=GREY_B):
    # left/right stay in Text's code font; the arrow uses MathTex(r"\to"), auto-routed to Typst (no LaTeX needed)
    return VGroup(
        Text(left, font_size=font_size, color=color),
        MathTex(r"\to", font_size=font_size, color=color),
        Text(right, font_size=font_size, color=color),
    ).arrange(RIGHT, buff=0.35)


class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ein RTM-Fenster erzeugen
        win.scene = self   # das manim-Fenster namens "self" an das RTM-Fenster namens "win" binden
        title = arrow_row("config", "RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            arrow_row("media_dir / video_dir", "out_path = my.mp4"),
            arrow_row("window_size / window_position", "MLWindow(w, h)"),
            arrow_row("fullscreen / force_window", "hidden"),
            arrow_row("preview", "hidden=False"),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)   # die vier Zeilen anordnen
        self.add(title)   # den Titel in die Szene einfügen
        win.play(Write(title), run_time=1.3)   # den Titel schreiben
        for row in rows:   # die Zuordnungszeilen nacheinander auf den Bildschirm bringen
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.9)   # eine Zeile einblenden
        win.play(Wait(1.6))   # 0,1.6 s warten
        win.close()   # das RTM-Fenster schließen
```

Was dieser Code tut: Zuerst wird der Titel „config → RTM“ geschrieben, dann werden die vier Zuordnungszeilen nacheinander eingeblendet (links/rechts bleibt die Code-Schrift von `Text`, der Pfeil in der Mitte nutzt `MathTex(r"\to")`, das RTM automatisch an sein eingebautes Typst leitet – ohne LaTeX-Installation):

- Verzeichnisvorlagen werden zu `out_path`;
- Fenstergröße und -position werden zu `MLWindow(w, h)`;
- Vollbild und erzwungenes Fensteröffnen werden zu `hidden`;
- die Vorschau nach dem Rendern wird zu `hidden=False`.

Abschließend wartet es 0,5 s und stoppt. Das Video ist eine komprimierte Fassung dieser Seite: Die `config`-Schlüssel links sind alle nicht angebunden, und die rechte Seite ist der echte Einstiegspunkt von RTM.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> Hinweis: Wenn Sie sich die Zuordnung nicht merken können, genügt ein Satz – „Pfad = `out_path`, Fenster = `MLWindow`, die übrigen config-Schlüssel als nicht vorhanden behandeln“.
>
> Das `cleanup` von RTM entfernt nur die temporären Ausgaben dieses Laufs; `media/Tex` und `media/texts` bleiben erhalten, sodass die Caches über mehrere Renderläufe hinweg funktionieren.

Jeder `config`-Schlüssel auf dieser Seite hat keine Auswirkung auf dem Bildschirm, und das Einzige, was einen Clip erzeugt, ist diese Zuordnungsanimation (RTM-Version 6,5 s; die Pfeile nutzen Typst-Mathematik, während das CE-Referenzvideo noch die alten `->`-Textpfeile zeigt).

---

Siehe auch: [01-Qualität-und-Ausgabe](01-Qualität-und-Ausgabe.md) | [02-Frame-und-Koordinaten](02-Frame-und-Koordinaten.md) | [04-ManimCE-CLI-Spickzettel](04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md) | [05-RTM-Aufnahme-und-Fensteroptionen](05-RTMs-Aufzeichnungs-und-Fensteroptionen.md)
