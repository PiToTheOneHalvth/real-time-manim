# Secciones, subcaptiones y sonido

Del conjunto de tres piezas de control de salida de renderizado, RTM admite **sonido** y **subcaptiones**: `Scene.add_sound` se captura durante la grabación y se mezcla en la pista de audio del MP4; el subcaption de `win.play(..., subcaption=...)` se escribe en un `.srt` cuando finaliza la grabación.

Las secciones (`next_section`) y la llamada directa a `Scene.add_subcaption` todavía dependen del escritor de archivos de manim; RTM no toma ese camino, por lo que la llamada no genera ningún error pero **no produce nada**. Al final de la página se enumera la API de depuración interactiva de OpenGL que no está disponible bajo RTM.

## Parámetros

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | ruta del archivo de audio (`.wav` / `.mp3`). Una ruta relativa se resuelve respecto al **directorio de trabajo**; se recomienda una ruta absoluta |
| `time_offset` | `float` | `0` | cuántos segundos después del **momento actual** comienza la reproducción; puede ser negativo |
| `gain` | `float \| None` | `None` | ganancia de volumen en **dB** (no es un multiplicador): `6.0` es aproximadamente el doble de volumen, `-6` la mitad, `None`/`0` el volumen original |
| `**kwargs` | `Any` | — | reenviados: los admitidos (p. ej. `gain_to_background` → `gain_during_overlay` de pydub) se aplican; las palabras clave no admitidas **imprimen una advertencia explícita** en lugar de descartarse silenciosamente |

Inserta un segmento de audio en el momento actual (con un desplazamiento opcional). Durante la grabación, RTM captura cada `add_sound` mediante un hook `audio_track`, luego, tras el renderizado, mezcla todos los sonidos en una sola pista y la incorpora al MP4 producido con ffmpeg (el flujo de vídeo no se recodifica).

La ventana en vivo no emite sonido alguno; el sonido solo existe en la salida de la grabación.

#### Ejemplo: `Scene.add_sound`

Dos "pitidos": el primero a los 0.5 segundos, con una ganancia de +6 dB; el segundo en el instante en que el círculo termina, con el volumen original como control. Escuche dónde caen los sonidos y luego observe cómo el `Indicate` sobre el círculo sigue el compás.

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   #volume gain (dB): change it to 0 for the original volume, or -6 for something quieter

    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   #a scene method calls self.play internally, so wire it up first
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   #the demo "beep"
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   #beep once 1.0s in (louder)
        dot = Circle(radius=0.9, color=ORANGE)   #a circle
        self.add(dot)   #put the circle on screen
        win.play(Create(dot), run_time=1.0)   #draw this circle over 1.7s
        self.add_sound(beep, time_offset=0, gain=0)   #beep once more right now (at 1.7s), with no gain, as a control
        win.play(Indicate(dot), run_time=0.6)   #Indicate the circle to emphasize it, keeping time with the second sound
        win.play(Wait(0.6))   #wait 0.6s, leaving room for the sound's tail
        win.close()   #close the RTM window
```

Qué hace este código: justo al inicio registra el primer "pitido" (`time_offset=0.5` significa que suena 0.5 segundos a partir de ahora, `gain=6.0` es notablemente más fuerte), luego dibuja un círculo durante 1 segundo. En el instante en que el círculo termina, registra el segundo "pitido" (sin ganancia), seguido inmediatamente de `Indicate` agrandando y encogiendo el círculo para seguir el compás de ese sonido, y por último espera 0.6 segundos para cerrar.

El MP4 grabado lleva su propia pista de audio, y los dos "pitidos" caen en 0.5 s y 1.0 s.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> Nota: `gain` está en **dB**; `1.5` es solo un poco más fuerte, escriba alrededor de `6.0` para una diferencia notable.
>
> La marca de tiempo de RTM es "la posición actual de la línea de tiempo grabada" (avanza después de cada `win.play`), así que donde coloque `add_sound` es donde cae el sonido; la ventana de vista previa en vivo no reproduce sonido — escuche con un reproductor después de exportar.
>
> El audio de ejemplo `beep.wav` está en `../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav`; la ruta relativa de `add_sound` se resuelve respecto al **directorio de trabajo**, por lo que ambas versiones se ejecutan desde su propio directorio de código.

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | nombre de la sección (no único), originalmente usado para nombres de archivo/índices de salida |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | una etiqueta de tipo para que terceros (p. ej. herramientas de presentación) la reconozcan |
| `skip_animations` | `bool` | `False` | omite el renderizado de todas las animaciones de esta sección |

**La llamada es inofensiva pero no produce nada**: la salida de secciones depende de la línea de comandos `--save_sections` y de `sections_dir` (el escritor de archivos de manim renderiza cada sección en su propio clip), y RTM no tiene línea de comandos `manim` ni ejecuta un escritor de archivos, por lo que `next_section` solo registra un marcador de sección en memoria y no se escribe nada al final.

Para dividir un vídeo largo, escriba una escena por sección, renderice cada una con `fast_record_scene` y únalas/córtelas con ffmpeg. Sin vídeo.

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `content` | `str` | — | texto del subcaption |
| `duration` | `float` | `1` | cuánto tiempo se muestra el subcaption (segundos) |
| `offset` | `float` | `0` | desplazamiento de la hora de inicio (segundos) |

Ambas rutas acaban en la misma tabla de subcaptiones en memoria y exportan un `.srt` automáticamente:

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)`: se cronometra a partir de "la hora de inicio de este play + `subcaption_offset`"; si se omite `subcaption_duration`, toma la duración real de este play.
* `self.add_subcaption(...)` (desde 2026-10-18): se cronometra a partir de **la posición actual de la línea de tiempo grabada** + `offset`; si se omite `duration`, por defecto es 1 segundo — coincidiendo con la semántica de manim.

Cuando finaliza la grabación (enganchado a `audio_track.apply_sounds`) se escribe automáticamente un `.srt` con el mismo nombre junto al mp4 de salida (el archivo solo se escribe cuando realmente hay subcaptiones; verificado de extremo a extremo: las marcas de tiempo de ambas rutas de cue, la llamada directa y el play, caen correctamente en 0.5 s en lugar del antiguo t=0). Sin vídeo.

### Depuración interactiva: `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `char` | `str` | — | el carácter de la tecla |
| `func` | `Callable[[], Any]` | — | la función que se ejecuta al pulsar esa tecla |

Todas devuelven nada. Este grupo es la función de depuración interactiva del renderizador OpenGL:

- `interactive_embed` abre un shell de IPython + vista previa en vivo
- `embed` incrusta IPython dentro de la ventana de vista previa
- `set_key_function` vincula una sola tecla

RTM emite fotogramas con su propia ventana de Vulkan y Timeline, no tiene tal vínculo interactivo, y ninguna de las tres está disponible. Para experimentar mientras observa, escriba una escena pequeña y use `fast_record_scene` para renderizarla en segundos. Sin vídeo.

---

Véase también: [Play y wait](03-Reproducir-y-esperar-la-familia-play-wait.md) · [Conceptos básicos de Scene](01-Conceptos-básicos-de-Scene.md) · [Métodos de grabación](../../00-Introducción/03-Métodos-de-grabación.md) · [Inicio rápido](../../00-Introducción/02-Inicio-rápido.md)
