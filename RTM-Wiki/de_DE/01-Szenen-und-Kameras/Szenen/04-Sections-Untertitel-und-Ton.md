# Sections, Untertitel und Ton

Von den drei Steuerelementen für die Render-Ausgabe unterstützt RTM **Ton** und **Untertitel**: `Scene.add_sound` wird während der Aufnahme erfasst und in die Tonspur der MP4 gemischt; der Untertitel von `win.play(..., subcaption=...)` wird am Ende der Aufnahme in eine `.srt` geschrieben.

Sections (`next_section`) und der direkte Aufruf von `Scene.add_subcaption` hängen weiterhin vom Dateischreiber von manim ab; RTM nimmt diesen Pfad nicht, daher löst der Aufruf keinen Fehler aus, **erzeugt aber nichts**. Am Ende der Seite ist die interaktive Debug-API des OpenGL-Renderers aufgeführt, die unter RTM nicht verfügbar ist.

## Parameter

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | Pfad zur Audiodatei (`.wav` / `.mp3`). Ein relativer Pfad wird gegen das **Arbeitsverzeichnis** aufgelöst; ein absoluter Pfad wird empfohlen |
| `time_offset` | `float` | `0` | wie viele Sekunden nach dem **aktuellen Zeitpunkt** die Wiedergabe beginnt; darf negativ sein |
| `gain` | `float \| None` | `None` | Lautstärke-Verstärkung in **dB** (kein Multiplikator): `6.0` ist etwa doppelt so laut, `-6` halb so laut, `None`/`0` die ursprüngliche Lautstärke |
| `**kwargs` | `Any` | — | weitergeleitet: unterstützte (z. B. `gain_to_background` → pydubs `gain_during_overlay`) werden angewendet; nicht unterstützte Schlüsselwörter **geben eine ausdrückliche Warnung aus**, statt stillschweigend verworfen zu werden |

Fügt an der aktuellen Stelle ein Audiosegment ein (mit optionalem Offset). Während der Aufnahme erfasst RTM jeden `add_sound`-Aufruf über einen `audio_track`-Hook, mischt anschließend nach dem Rendern alle Töne in eine Spur und fügt sie mit ffmpeg in die erzeugte MP4 ein (der Videostream wird nicht neu kodiert).

Das Live-Fenster selbst gibt keinen Ton aus; Ton existiert nur in der Aufnahmeausgabe.

#### Beispiel: `Scene.add_sound`

Zwei „Beeps“: der erste 0,5 Sekunden nach Beginn mit +6 dB Verstärkung; der zweite im Moment, in dem der Kreis fertig ist, mit der ursprünglichen Lautstärke als Kontrolle. Achten Sie darauf, wo die Töne landen, und beobachten Sie dann, wie das `Indicate` auf dem Kreis den Takt hält.

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   # volume gain (dB): change it to 0 for the original volume, or -6 for something quieter

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # a scene method calls self.play internally, so wire it up first
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   # the demo "beep"
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   # beep once 0.5s in (louder)
        dot = Circle(radius=0.9, color=ORANGE)   # a circle
        self.add(dot)   # put the circle on screen
        win.play(Create(dot), run_time=1.0)   # draw this circle over 1.0s
        self.add_sound(beep, time_offset=0, gain=0)   # beep once more right now (at 1.0s), with no gain, as a control
        win.play(Indicate(dot), run_time=0.6)   # Indicate the circle to emphasize it, keeping time with the second sound
        win.play(Wait(0.6))   # wait 0.6s, leaving room for the sound's tail
        win.close()   # close the RTM window
```

Was dieser Code tut: Gleich zu Beginn registriert er den ersten „Beep“ (`time_offset=0.5` bedeutet, er erklingt 0,5 Sekunden ab jetzt, `gain=6.0` ist deutlich lauter) und zeichnet dann über 1 Sekunde einen Kreis. In dem Moment, in dem der Kreis fertig ist, registriert er den zweiten „Beep“ (ohne Verstärkung), unmittelbar gefolgt von `Indicate`, das den Kreis vergrößert und verkleinert, um den Takt mit diesem Ton zu halten, und schließlich wartet er 0,6 Sekunden zum Abschluss.

Die aufgezeichnete MP4 enthält ihre eigene Tonspur, und die beiden „Beeps“ landen bei 0,5 s und 1,0 s.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> Hinweis: `gain` wird in **dB** angegeben; `1.5` ist nur etwas lauter, schreiben Sie etwa `6.0` für einen deutlichen Unterschied.
>
> Der Zeitstempel von RTM ist „die aktuelle Position der aufgezeichneten Timeline“ (wird nach jedem `win.play` weiterbewegt), daher landet der Ton genau dort, wo Sie `add_sound` platzieren; das Live-Vorschaufenster gibt keinen Ton aus — hören Sie nach dem Export mit einem Player.
>
> Die Demo-Audiodatei `beep.wav` liegt unter `../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav`; der relative Pfad von `add_sound` wird gegen das **Arbeitsverzeichnis** aufgelöst, daher laufen beide Versionen aus ihrem eigenen Code-Verzeichnis.

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | Name der Section (nicht eindeutig), ursprünglich für Ausgabedateinamen/-indizes verwendet |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | ein Typ-Tag, damit Dritte (z. B. Präsentationswerkzeuge) ihn erkennen |
| `skip_animations` | `bool` | `False` | alle Animationen in dieser Section beim Rendern überspringen |

**Der Aufruf ist harmlos, erzeugt aber nichts**: Die Section-Ausgabe hängt von der Kommandozeilen-Option `--save_sections` und `sections_dir` ab (der Dateischreiber von manim rendert jede Section in einen eigenen Clip), und RTM hat keine `manim`-Kommandozeile und betreibt keinen Dateischreiber, daher vermerkt `next_section` nur einen Section-Marker im Speicher und am Ende wird nichts geschrieben.

Um ein langes Video aufzuteilen, schreiben Sie eine Szene pro Section, rendern Sie jede mit `fast_record_scene` und fügen bzw. schneiden Sie sie mit ffmpeg zusammen. Kein Video.

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `content` | `str` | — | Text des Untertitels |
| `duration` | `float` | `1` | wie lange der Untertitel angezeigt wird (Sekunden) |
| `offset` | `float` | `0` | Startzeit-Offset (Sekunden) |

Beide Wege landen in derselben Untertitel-Tabelle im Speicher und exportieren automatisch eine `.srt`:

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)`: timing ab „Startzeit dieses play + `subcaption_offset`“; wird `subcaption_duration` weggelassen, wird die tatsächliche Dauer dieses play verwendet.
* `self.add_subcaption(...)` (seit 2026-10-18): Timing ab **der aktuellen Position der aufgezeichneten Timeline** + `offset`; wird `duration` weggelassen, gilt standardmäßig 1 Sekunde — entsprechend der Semantik von manim.

Wenn die Aufnahme endet (angehängt an `audio_track.apply_sounds`), wird automatisch eine gleichnamige `.srt` neben der Ausgabe-MP4 geschrieben (die Datei wird nur geschrieben, wenn tatsächlich Untertitel vorhanden sind; end-to-end verifiziert: die Zeitstempel beider Cue-Wege, direkter Aufruf + play, landen korrekt bei 0,5 s statt beim alten t=0). Kein Video.

### Interaktives Debuggen: `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| Parameter | Typ | Standardwert | Beschreibung |
| --- | --- | --- | --- |
| `char` | `str` | — | das Zeichen der Taste |
| `func` | `Callable[[], Any]` | — | die Funktion, die beim Drücken dieser Taste ausgeführt wird |

Alle geben nichts zurück. Diese Gruppe ist die interaktive Debug-Funktion des OpenGL-Renderers:

- `interactive_embed` öffnet eine IPython-Shell + Live-Vorschau
- `embed` bettet IPython im Vorschaufenster ein
- `set_key_function` bindet eine einzelne Taste

RTM gibt Frames mit seinem eigenen Vulkan-Fenster und seiner Timeline aus, hat keine solche interaktive Verbindung, und keine der drei sind verfügbar. Um beim Zuschauen zu experimentieren, schreiben Sie eine kleine Szene und rendern Sie sie mit `fast_record_scene` in Sekunden. Kein Video.

---

Siehe auch: [Play and wait](03-Abspielen-und-Warten-die-Familie-play-wait.md) · [Grundlagen der Szene](01-Grundlagen-der-Szene.md) · [Aufnahmemethoden](../../00-Erste-Schritte/03-Aufnahmemethoden.md) · [Schnellstart](../../00-Erste-Schritte/02-Schnellstart.md)
