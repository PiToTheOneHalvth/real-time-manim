# Métodos de grabación

real-time-manim **no tiene línea de comandos**: se renderiza mediante llamadas a funciones de Python. Los tres métodos corresponden a tres respuestas distintas a "qué va a ver":

| Método | Qué se ve | Salida | ¿Exacto por fotograma? | Uso recomendado |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | No aparece nada; el progreso se imprime en la consola | mp4 | Sí | Renderizado por lotes, la opción predeterminada del día a día |
| `record_scene` | Aparece una ventana y reproduce la animación en tiempo real | mp4 | No (reloj de pared) | Renderizar mientras hay gente mirando |
| `FramePreview` | Una ventana estática + una barra de control; se recorre fotograma a fotograma | None (puede guardar PNG) | Sí | Ajustar animaciones, localizar un fotograma |

A continuación, los detalles.

## 1. `fast_record_scene` — grabación rápida sin conexión (sin ventana)

La ventana **nunca aparece**; RTM lee el framebuffer de Vulkan fotograma a fotograma en segundo plano y lo envía directamente a ffmpeg. Esta es la ruta más rápida y es exacta por fotograma. Úsela para renderizado por lotes y salidas automatizadas por script.

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena a la ventana
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # hacer aparecer un círculo con fundido durante 1.7 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # desplazar el círculo hacia la derecha
        win.play(Wait(0.5))   # esperar 0.5 segundos
        win.close()   # cerrar la ventana

fast_record_scene(Demo, "demo.mp4")# exportar a demo.mp4 en el directorio del proyecto
```

**Qué verá**: nada en pantalla; la consola imprime, en orden:

```
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

La primera línea es la tubería de grabación: 1920×1080 es el tamaño que `MLWindow` solicita en la escena (y también el valor predeterminado). **En macOS esta ruta usa VideoToolbox por defecto** (el registro es `[FastRecord] VideoToolbox: ...`, sin pasar por ffmpeg); solo con `RTM_MAC_VT=0` vuelve a la tubería x264 anterior (el registro vuelve a `[FastRecord] Pipe: ...`).

`150 frames` = una animación de 2.5 segundos × 60 fps: **cada fotograma se escribe en disco exactamente**, en correspondencia estricta con las duraciones de las llamadas a `win.play`.

Parámetros comunes: `out_path` (si se omite, por defecto `~/Downloads/output.mp4`), `hidden=False` (**hace aparecer la ventana mientras renderiza y aun así sigue siendo exacto por fotograma**: úselo cuando quiera verlo y seguir necesitando un vídeo exacto), `fps=` (cualquier entero de 1 a 240). Todos los parámetros: [Opciones de grabación y ventana de RTM](../01-Escenas-y-Cámaras/Configuración/05-Opciones-de-grabación-y-ventana-de-RTM.md).

## 2. `record_scene` — grabación en vivo y visible (se ve la ventana)

La ventana **aparece realmente** y la animación se reproduce en tiempo real, mientras un hilo en segundo plano captura fotogramas según el reloj de pared y compone un mp4. Úselo cuando quiera renderizar y mostrar a la gente al mismo tiempo.

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena a la ventana
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # hacer aparecer un círculo con fundido durante 1.7 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # desplazar el círculo hacia la derecha
        win.play(Wait(0.5))   # esperar 0.5 segundos
        win.close()   # cerrar la ventana

record_scene(Demo, "demo_live.mp4")# abrir la ventana y reproducir en vivo, grabando en demo_live.mp4
```

**Qué verá**: aparece una ventana real y reproduce la animación hasta el final (`[Record] Recording to ... at 60 fps` al empezar, `[Record] Captured N frames in X.Xs ... encoding ...` al terminar). La duración del mp4 grabado coincide con la reproducción real.

> Nota: `record_scene` captura **fotograma a fotograma** — el hilo de render lee el framebuffer una vez por fotograma dibujado y lo envía directo al codificador; así el número de fotogramas coincide con el renderizado sin ventana (medido en esta máquina: 150 fotogramas / 2,50 s, la misma duración que el clip offline de arriba). Necesita una ventana visible y se reproduce en tiempo real; para una salida exacta y sin ventana, usa `fast_record_scene`.

## 3. `FramePreview` — vista previa por fotograma (recorrer, sin vídeo)

Abre una **ventana estática + una barra de control** que por defecto no reproduce nada. Arrastre el deslizador (o cambie al modo de entrada, escriba un número de fotograma/tiempo, o escriba en la terminal) y ese fotograma **aparece inmediatamente** en la ventana: sin reproducir desde el fotograma 0 ni pre-renderizar todo el vídeo.

Tome el archivo de la sección 1, reemplace la última línea `fast_record_scene(Demo, "demo.mp4")` por el fragmento siguiente (deje la escena `Demo` tal cual) y añada un import al principio del archivo:

```python
from real_time_manim import FramePreview   # añadir al principio del archivo

FramePreview(Demo).run()   # abrir la ventana de vista previa por fotograma (deslizador por defecto)
```

**Qué verá**: una ventana de vídeo con una barra de control monocroma de bordes duros de 64 px pegada justo debajo (marca RTM blanca transparente, deslizador cuadrado, SAVE PNG blanco, QUIT oscuro), y su fila inferior muestra en vivo `Frame 0 / 150  ·  t = 0.000 s` y el destino del PNG `SAVE → <out_dir>` a la derecha. Arrastre el deslizador para muestrear cualquier fotograma; el modo deslizador también admite teclado (`←/→` paso, `Space` reproducir, `S` guardar PNG, `Q` salir). Si cambia al modo caja de texto (`controls="input"`: caja de texto + Jump / Save PNG / Quit), puede escribir:

| Entrada | Significado |
| --- | --- |
| `120` / `120f` | saltar al fotograma 120 |
| `1.5` / `1.5s` | saltar a 1.5 segundos |
| `+10` / `-1` | avanzar/retroceder N fotogramas desde el fotograma actual |
| `s` | guardar el fotograma actual como PNG (directorio `frames/` por defecto) |
| `p` | reproducir desde el fotograma actual (cualquier entrada lo interrumpe) |
| `q` | salir |

Modo caja de texto: `FramePreview(Demo, controls="input").run()`.

La barra de control es una ventana nativa en Windows / macOS y **en Linux también existe**: una ventana X11 redimensionable (dibujada con el pyglet + Pillow que ya trae el paquete), y un gestor de ventanas de mosaico puede integrarla en la disposición en lugar de tapar otras ventanas; sin sesión GL/X11, o con `--no-bar`, vuelve automáticamente a la entrada por terminal.

También puede abrirla sin escribir un script (`Hello` es una clase de escena en `my_scene.py`):

```bash
python -m real_time_manim.preview my_scene:Hello            # empezar en el fotograma 0
python -m real_time_manim.preview my_scene:Hello --at 300   # detenerse directamente en el fotograma 300
python -m real_time_manim.preview my_scene:Hello --controls input --pos 40,40
```

`--out DIR` es el directorio donde `s` guarda los PNG (por defecto `frames/`); `--fps` decide cómo se convierten los números de fotograma y los segundos; `--quiet` imprime menos.

Para capturar y guardar un fotograma concreto directamente desde un script (sin barra de control), enganche el `FrameServer` que hay detrás a la escena `Demo` de la sección 1 (de nuevo, añada el import al principio del archivo):

```python
from real_time_manim import FrameServer   # añadir al principio del archivo

fs = FrameServer(Demo)            # ejecutar construct() una vez, sin dibujar nada
fs.save_frame(1.5, "frame_1.5.png")# guardar el fotograma en 2.4 segundos como PNG (~10 ms, cualquier fotograma es igual de rápido)
fs.close()
```

---

**Resumen**: para la salida diaria, `fast_record_scene`; para mostrar a la gente el renderizado mientras ocurre, `record_scene` (o `fast_record_scene(hidden=False)`: aparece una ventana pero el resultado sigue siendo exacto por fotograma); para ajustar animaciones y localizar un fotograma, `FramePreview` / `FrameServer`.

Véase también: [Instalación](01-Instalación.md) · [RTM record and window options](../01-Escenas-y-Cámaras/Configuración/05-Opciones-de-grabación-y-ventana-de-RTM.md)
