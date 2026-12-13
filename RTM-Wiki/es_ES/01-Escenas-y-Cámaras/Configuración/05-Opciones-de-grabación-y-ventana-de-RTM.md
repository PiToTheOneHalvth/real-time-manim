# Opciones de grabación y ventana de RTM

RTM no tiene línea de comandos de `manim` y no lee el `config` de manim: **la grabación** la realizan las dos funciones de `real_time_manim.record` (`fast_record_scene` sin ventana y a velocidad máxima / `record_scene` en vivo y visible), y **la ventana, el fotograma y la tasa de fotogramas** los determina `MLWindow(w, h, fps=...)`: por defecto 1920×1080@60, y se aceptan cualquier lado par de 320–7680 px (área ≤ 33,2 Mpx) y cualquier entero de 1–240 fps. Esta página recoge los parámetros propios y centrales de RTM, con un clip para cada uno.

## Parámetros

### `fast_record_scene(...)` (grabación rápida sin ventana)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `scene` | clase `Scene` / instancia / invocable sin argumentos | —(requerido) | la escena a ejecutar. **Se puede indicar**: una clase de escena (lo más común), una instancia de escena, cualquier función que no reciba argumentos (véase el ejemplo) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | la **ruta del archivo** del `.mp4` de salida (no una plantilla de directorio); los subdirectorios se crean automáticamente; cuando una escena abre varias ventanas, las ventanas posteriores reciben `_partN` añadido |
| `fps` | `int \| None` | `None` → 60 | tasa de fotogramas de salida, cualquier entero de 1–240. Determina a la vez el `-framerate` del codificador y la rejilla de fotogramas de play; un valor fuera de la matriz probada imprime una línea de aviso, y un valor no entero / <1 / >240 lanza `OutputFormatError` (véase el ejemplo) |
| `hidden` | `bool` | `True` | **Se puede indicar** `True` (la ventana nunca aparece, sin ventana y a toda velocidad) / `False` (mostrar una ventana mientras se renderiza) |
| `count_only` | `bool` | `False` | modo de sondeo: solo cuenta fotogramas, sin captura, sin renderizado por GPU y sin escribir archivos |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` exporta un **directorio BMP** por rango de fotogramas (`out_path` pasa a ser un directorio), en lugar de un único MP4 |
| `overwrite` | `bool` | `True` | cuando es `False`, un archivo de destino que ya existe lanza `FileExistsError` |
| `cleanup` | `bool` | `True` | elimina la salida transitoria de esta ejecución después de grabar; las cachés compartidas `media/Tex` / `media/texts` se conservan. `False` también conserva la salida transitoria de esta ejecución |
| `verbose` | `bool` | `True` | si se imprime la línea de progreso de cada ventana |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` cambia el valor por defecto) | procesos worker, ver «Grabaciones en paralelo» |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | véase «Parámetros del codificador» | codificador y calidad/tasa; por defecto x264 `-crf 18 -preset fast` |

**Devuelve**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files` es la salida que existe realmente en disco (vacía cuando `count_only`).

**Grabaciones en paralelo** (`jobs=N`) ejecutan la escena en varios procesos. Cada worker sigue teniendo que reconstruir los mobjects (las escenas de manim no se pueden serializar con pickle), pero los datos puros costosos se pueden preparar una vez: colóquelos en un `@classmethod prepare()` y léalos con `prepared()`. El proceso padre los calcula una vez y cada worker carga el pickle.

Para no pasar `jobs=` en cada llamada, define la variable de entorno: `export RTM_JOBS=auto` (o `RTM_JOBS=4`), y todos los `fast_record_scene` de ese shell la seguirán. Un argumento explícito tiene prioridad, incluido `jobs=1` para forzar una sola pasada aunque la variable esté definida; un valor ilegible se ignora en lugar de hacer fallar el render.

Una sola pasada usa un núcleo de Python más el codificador (~3 núcleos en una máquina de 16), así que **repartir es el único interruptor que usa más núcleos**. Medido en una escena de 1080 fotogramas: 14,0 s / 3,4 núcleos en una pasada, 8,9 s / 8,5 núcleos con `RTM_JOBS=auto`.

**Pero no active `jobs` en clips cortos (medido)**: cada worker tiene que volver a importar y reconstruir la escena (~2–4 s), y `jobs="auto"` ya paga el coste del sondeo aunque acabe decidiendo «no dividir» (construye un `FrameServer` y cronometra unos fotogramas). Por eso un clip de 4 s / 240 fotogramas resulta más lento:

| Configuración | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (por defecto) | 13 ms/fotograma | 18 ms/fotograma | 9 ms/fotograma |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

El clip de 20 s es el que hace cambiar la balanza: heavy pasa de 20,9 s en una pasada a 17,2 s con `jobs=4` (1,21×). Regla práctica: **< 8 s use `jobs=None`; por encima de 8 s use `auto`; para clips largos, o si va a re-renderizar la misma escena varias veces, use `jobs=4` fijo.**

**Los parámetros del codificador casi no afectan a la velocidad**: la diferencia entre `crf` 18 (por defecto) y 23 está dentro del ruido (clip de 4 s: text 3,24 vs 3,07 s, heavy 4,25 vs 4,41 s), y `preset` es `fast` por defecto. Al comparar la velocidad con ManimCE use `RTM_CRF=23` para igualar el 23 que CE fija, y no compare el 18 de RTM con el 23 de CE.

**Comparar la velocidad con ManimCE**: use `scripts/bench/compare.py` (cada caso alterna RTM→CE y toma la mediana de 3 ejecuciones); no ejecute dos tandas separadas, porque el mismo portátil deriva ±15 % de una a otra. El `max_inflight_encoders` de CE (variable de entorno `CE_INFLIGHT`) no es una palanca aquí: medido de 1 a 4 no cambia nada (vector 29→30, heavy 105→107, imágenes 133→145 ms/fotograma), porque CE está limitado por la rasterización en CPU, no por la codificación. Medido a 1080p60, clip de 4 s, RTM `crf=23`: vector 13 vs 29 (2,2×), heavy 18 vs 105 (5,8×), text 13 vs 25 (1,9×), static 9 vs 19 (2,1×), imágenes 10 vs 133 (13×), imágenes+máscara 9 vs 236 (26×).

> Un clip con `jobs=N` renderiza **los mismos fotogramas** que una sola pasada (`jobs=None`) —verificado fotograma a fotograma con 240 y 1080, incluidas escenas con updater—, pero los dos `.mp4` no son idénticos byte a byte: cada worker codifica su segmento y las piezas se unen con `-c copy`, así que cada segmento empieza en un IDR y x264 reconstruye esos fotogramas de forma ligeramente distinta. Para juzgar si coincide el *renderizador*, codifica sin pérdidas (`crf=0`, donde la reconstrucción es la entrada) y compara fotogramas; los comandos están en `tests/README.md`. Las escenas que dependen de los efectos de `finish()` de cada animación deberían seguir usando `jobs=None`.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # solo numpy/dicts/listas

    def construct(self):
        data = prepared()                      # None fuera de una grabación
        world = shared_prepare("world-v3", build_world)   # también una vez
```

`prepared()` devuelve `None` cuando la escena se ejecuta directamente (sin grabador), así que mantenga una alternativa si la escena también debe ejecutarse de forma independiente. `shared_prepare(key, builder, version=...)` es una pequeña caché entre procesos para casos en los que reestructurar en un classmethod resulta incómodo; aumente `version` cuando cambien las entradas del builder.

#### Ejemplo: `scene` (clase / instancia / invocable sin argumentos)

La misma escena grabada tres veces con tres estilos de paso diferentes: pase la clase (RTM construye una instancia por sí mismo y ejecuta `setup()`+`construct()`), pase una instancia, pase una función que no reciba argumentos.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # estilo de paso: clase / instancia / invocable sin argumentos

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # mostrar el estilo de paso actual en pantalla
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # cuadrado azul
        self.add(label)   # añadir la etiqueta a la escena
        win.play(Create(sq), run_time=0.8)   # dibujar el cuadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # escalar el cuadrado
        win.play(Wait(0.5))   # esperar 0.5 s
        win.close()   # cerrar la ventana RTM


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # misma escena, cambiada a la forma de instancia


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # misma escena, cambiada a la forma de invocable sin argumentos


def run_callable():
    SceneFormCallable().construct()   # forma de invocable sin argumentos: una función que no recibe argumentos, ejecuta la escena hasta el final


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # clase: la forma más común
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # instancia: créela usted mismo y pásela
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # invocable sin argumentos: usted escribe todo el flujo
```

Qué hace este código: las tres subclases solo cambian la etiqueta a `scene = class` / `scene = instance` / `scene = callable`, y el contenido de la escena es exactamente el mismo; después, tres llamadas a `fast_record_scene` la graban en las tres formas **clase, instancia, invocable sin argumentos**, y los tres clips producidos corresponden a los tres paneles del video.

Cuando pasa una clase, RTM construye una instancia por usted y ejecuta `setup()`+`construct()`; cuando pasa una instancia, ejecuta la que usted da; cuando pasa una función, simplemente la llama, y lo que ejecute depende por completo de la función (en el ejemplo es `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> Nota: cuando pasa un invocable sin argumentos, RTM **no** llama a `setup()` por usted — si su escena depende de `setup()` (por ejemplo, el cuadro de encuadre de `MovingCameraScene` se construye en `setup()`), pase una clase/instancia o llámelo usted mismo en la función. Para el uso diario, basta con pasar la clase.

#### Ejemplo: `out_path` (ruta de salida)

`out_path` es simplemente «dónde queda el archivo»: indique la ruta del archivo directamente, los subdirectorios inexistentes se crean automáticamente y no pasa por la plantilla de directorios de `media_dir`.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # mostrar la ruta de salida en pantalla
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # cuadrado azul
        self.add(label)   # añadir la etiqueta a la escena
        win.play(Create(sq), run_time=0.8)   # dibujar el cuadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # escalar el cuadrado
        win.play(Wait(0.5))   # esperar 0.5 s
        win.close()   # cerrar la ventana RTM


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path da la ruta del archivo directamente, los subdirectorios se crean automáticamente
```

Qué hace este código: el contenido de la escena es el mismo que el del ejemplo anterior, salvo que la llamada tiene `out_path="clips/demo.mp4"` — la salida queda directamente en `demo.mp4` dentro del subdirectorio `clips/`, y `clips/` se crea automáticamente si no existe.

El video incrustado en la página es este mismo archivo (finalmente publicado, según la convención de nombres, como `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> Nota:
>
> - Cuando no se pasa `out_path`, se escribe por defecto en `~/Downloads/output.mp4`, y es fácil llenar por accidente el directorio de descargas del escritorio — es mejor indicar una ruta explícita cada vez.
> - En una escena con varias ventanas, la segunda ventana escribe `xxx_part2.mp4`; no deje que choque con un nombre de archivo que haya puesto usted.

#### Ejemplo: `fps` (tasa de fotogramas configurable)

La misma escena solicita `fps=30` y `fps=60` y graba un clip con cada una: **las dos salen con la tasa pedida** — 30 fps da 57 fotogramas y 60 fps da 114, y ambas duran 1,90 s. La rejilla de fotogramas (`ce_frame_count`) también se ordena según esa tasa, así que el avance de `scene.time` y el ritmo de la animación siguen a la tasa; no se acelera ni se ralentiza un clip de 60 fps.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # tasa de fotogramas solicitada: con 30 salen de verdad 30 fps (la mitad de fotogramas que 60 fps)

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # mostrar la tasa solicitada en pantalla
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # cuadrado azul
        self.add(label)   # añadir la etiqueta a la escena
        win.play(Create(sq), run_time=0.8)   # dibujar el cuadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # escalar el cuadrado
        win.play(Wait(0.5))   # esperar 0.5 s
        win.close()   # cerrar la ventana RTM


class FpsDemo60(FpsDemo):
    FPS = 60   # misma escena, solicita 60 fps


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30: sale a 30 fps (la rejilla de fotogramas también pasa a 30)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60: la misma escena, 114 fotogramas
```

Qué hace este código: los dos clips solo se diferencian en `fps=30` / `fps=60` dentro de la llamada (la escena únicamente escribe el número en la etiqueta). La diferencia está toda en la línea de tiempo: el de 30 fps tiene 57 fotogramas en 1,90 s y el de 60 fps tiene 114, con la misma velocidad del movimiento en pantalla.

30 fps (1920×1080, 57 fotogramas):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 fotogramas):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> Nota: los enteros fuera de la matriz probada (por ejemplo 75) se renderizan igualmente y solo imprimen una línea `[rtm] 75 fps is outside the tested rates ...`; un valor no entero, <1 o >240 lanza `OutputFormatError` y no se convierte en 60 a escondidas.

#### Ejemplo: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (sin clip)

Estos cinco parámetros cambian «si se graba, dónde se graba, si se sobrescribe, si se conserva el directorio temporal y si se habla»; el contenido de la imagen es exactamente el mismo (puede que ni siquiera produzca un video), así que solo se dan el código y la salida medida, sin video. El sondeo siguiente está en el script de demostración; ejecute `python 05-RTM-Record-and-Window-Options.py probes` para reproducirlo:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: solo contar fotogramas, sin captura ni archivo
    print("count_only return value: ", result)   # out_path se devuelve como de costumbre, pero el archivo no está en disco
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: exporta un directorio BMP por rango de fotogramas, no un MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: conserva la salida transitoria de esta ejecución
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: error si el destino ya existe
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: el destino ya existe
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: no imprimir líneas de progreso
```

Salida medida (en orden):

| Parámetro | Comportamiento medido |
| --- | --- |
| `count_only=True` | imprime `[FastRecord] Count: 114 frames`, no escribe archivos; `files` del valor devuelto es una lista vacía |
| `segment=(0, 30)` | imprime `[FastRecord] BMP mode (0, 30)` y `[FastRecord] BMP: 30 frames in ...`; el directorio contiene `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | la salida transitoria de esta ejecución permanece en el sitio (por defecto solo se elimina eso; las cachés compartidas siempre se conservan) |
| `overwrite=False` | cuando el destino ya existe, lanza `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` |
| `verbose=False` | no imprime líneas de progreso como `[record] window #1 -> ...` / `[FastRecord] ...` |

> Nota:
>
> - `segment` exporta una **secuencia BMP** (sin comprimir, ocupa mucho espacio en disco); úselo para conectar con una cadena de herramientas fotograma a fotograma; si solo quiere saber «cuántos fotogramas tiene esta animación», use `count_only=True`, que es lo más rápido.
> - La protección de `overwrite=False` solo mira si el archivo existe, no compara el contenido — es muy adecuada para evitar sobrescrituras en scripts por lotes.

### `record_scene(...)` (grabación en vivo con ventana visible)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `scene` | clase `Scene` / instancia / invocable sin argumentos | —(requerido) | la escena a ejecutar; las tres formas son las mismas que en `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | la ruta del archivo `.mp4` de salida, igual que antes |
| `fps` | `int \| None` | `None` → la tasa de la propia ventana (60 por defecto) | tasa de fotogramas de captura, cualquier entero de 1–240; una tasa no probada solo avisa una vez |
| `overwrite` | `bool` | `True` | igual que `fast_record_scene` |
| `cleanup` | `bool` | `True` | igual que `fast_record_scene` |
| `verbose` | `bool` | `True` | igual que `fast_record_scene` |
| `encoder` y el resto | — | véase «Parámetros del codificador» | igual que `fast_record_scene` (la tubería en vivo también envía directamente a ffmpeg) |

La única diferencia con `fast_record_scene` es una cosa: **la ventana debe ser visible**; la animación se reproduce en tiempo real y un hilo en segundo plano captura la pantalla mientras se observa (internamente es `win.start_record(...)` ... `win.stop_record()`). Se adapta a situaciones en las que renderiza mientras se lo muestra a alguien; para producir clips por lotes, `fast_record_scene` es mucho más rápido.

#### Ejemplo: `record_scene`

La misma animación pasa por grabación en vivo: aparece una ventana visible, se reproduce hasta el final según el reloj real y un hilo en segundo plano captura la pantalla y compone un mp4.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # grabación en vivo: la ventana es visible
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # cuadrado azul
        self.add(label)   # añadir la etiqueta a la escena
        win.play(Create(sq), run_time=0.8)   # dibujar el cuadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # escalar el cuadrado
        win.play(Wait(0.5))   # esperar 0.5 s
        win.close()   # cerrar la ventana RTM


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # grabación en vivo con ventana visible: aparece una ventana, se ejecuta en tiempo real
```

Qué hace este código: el contenido de la escena es el mismo que antes (la etiqueta cambia a `record_scene = live window`), pero la grabación pasa por `record_scene` — verá que la ventana aparece de verdad y reproduce la animación hasta el final, la consola imprime `[Record] Recording to ... at 60 fps`, y al final informa `Captured N frames in X.Xs (... fps), encoding ...`.

La sincronización del video de salida coincide con la reproducción real.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> Nota: el **número de fotogramas de la grabación en vivo no está garantizado que se alinee con el renderizado sin ventana** — va por reloj real (incluidos los tiempos de arranque y finalización de la ventana), y la velocidad de captura también está limitada por el rendimiento de la máquina (en esta máquina, medido en unas 6,5 capturas por segundo; el clip se reordena a 60 fps según la duración real, así que la imagen se ve un poco entrecortada pero el ritmo es correcto: 130 fotogramas / 2,17 s, frente a los 114 fotogramas / 1,90 s sin ventana).
>
> Para una salida reproducible a nivel de fotograma, use `fast_record_scene`.

### Parámetros del codificador (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

Las dos funciones de grabación aceptan el mismo grupo de parámetros de codificador, y los valores por defecto son el origen de todos los datos y todos los clips de esta documentación: **x264 `-crf 18 -preset fast`**. Si no se pasa ninguno, la orden de ffmpeg es idéntica byte a byte a la anterior.

| Parámetro | Variable de entorno | Por defecto | Descripción |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | cualquier codificador H.264 de ffmpeg: `h264_vaapi` (gráfica integrada/dedicada en Linux), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | calidad 0–51 (menor es mejor): el CRF de x264, el CQ de NVENC, el QP de VAAPI, el global_quality de QSV. Con un codificador por hardware sustituye a la tasa de bits |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | perfil de velocidad de x264 / NVENC (`ultrafast` … `veryslow`); los codificadores que no tienen esa opción lo ignoran |
| `bitrate` | `RTM_VIDEO_BITRATE` | valor por hardware `12M` | usa tasa de bits en lugar de calidad; `-bufsize` toma el doble de la tasa |
| `threads` | — | el codificador decide | limita los hilos de codificación; con `jobs=N` en paralelo se calcula como `(cpu - jobs) / jobs` |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | el primer `/dev/dri/renderD*` | nodo de render para `*_vaapi`; si la máquina no tiene ninguno lanza `ValueError` y sugiere volver a `libx264` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # codificación por hardware en Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # NVIDIA en vivo
```

Medido (gráfica integrada Intel Arc, 1080p60, con la imagen cambiando en cada fotograma): `h264_vaapi` codifica un fotograma en **5,3 ms**, mientras que x264 con la misma calidad necesita **14,2 ms**, con 6 veces menos tiempo de CPU (a `crf=20`, PSNR 47 dB respecto al origen). Pero una escena de RTM suele estar limitada antes por el renderizado, así que la codificación por hardware sobre todo ahorra CPU y deja núcleos libres para `jobs=N`; el valor por defecto sigue siendo x264 y ni los clips existentes ni los datos de referencia cambian.

> VAAPI necesita el driver iHD de Intel instalado en el sistema (`intel-media-driver`); si no está, ffmpeg informa `Failed to initialise VAAPI connection`. Cuando un codificador no está disponible se ve el error propio de ffmpeg (`Unknown encoder ...`) y **nunca se vuelve a x264 en silencio**.

### macOS: VideoToolbox (por defecto)

En macOS la grabación sin ventana **ya no pasa por la tubería de ffmpeg por defecto**: los fotogramas van directamente en la GPU a VideoToolbox (AVAssetWriter), sin lectura de vuelta a 1080p y sin tubería; la grabación oculta también se salta el present de la ventana (`RTM_NO_PRESENT`, activo por defecto en macOS). Medido en un M4 (1080p60, 240 fotogramas, 5 ejecuciones):

| Escena | CE 0.21 | RTM por defecto (VT) | Tubería forzada (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/fotograma | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** vuelve a la tubería x264; los «Parámetros del codificador» de arriba solo afectan a la tubería y no a VT.
- **`RTM_VT_BITRATE`** (por defecto `12000000`) fija la tasa de bits objetivo del motor multimedia.
- Si la compilación no tiene `Vulkan_VTStart` (dylib antigua) o la máquina no tiene codificador por hardware, **se vuelve a la tubería automáticamente**, sin error.
- Comprobación de regresión: `python scripts/bench/mac_vt_verify.py` (hold congelado de 240 fotogramas, framemd5 idéntico con y sin present, tubería idéntica byte a byte).

### Interruptores de ejecución (diagnóstico / capa estática / avisos de compilación)

Estos interruptores no están en la firma de ninguna función: se activan definiendo la variable de entorno con un valor no vacío.

| Variable de entorno | Por defecto | Efecto |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | sin definir | no vacía: imprime una línea de estadísticas al terminar cada `play` (véase abajo) |
| `RTM_NO_STATIC_LAYER` | sin definir (la capa estática está activa) | no vacía: desactiva la capa estática y redibuja todo en cada fotograma |
| `RTM_NO_PRESENT` | se activa sola con grabación oculta + macOS | `1` / `0` la fuerza activada o desactivada (en X11 y Windows no se fuerza por defecto) |
| `RTM_WAIT_POPUP` | `1` | `0`: desactiva la ventana de espera de la compilación de fórmulas |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | cuánto esperar antes de que aparezca la ventana de aviso (segundos) |
| `RTM_WAIT_ICON` | `wait.ico` incluido | icono personalizado de la ventana de aviso |
| `RTM_LANG` | según el sistema | idioma de la ventana de aviso: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: una línea por cada `play`

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| Campo | Significado |
| --- | --- |
| `240f` / `1.79s` | fotogramas y tiempo de reloj real de ese `play` |
| `static=on` / `off` | si la capa estática estuvo activa en ese tramo |
| `mesh=0v` | número de vértices del mayor lote de malla 3D de ese tramo |
| `tex_uploads` | texturas nuevas subidas en ese tramo |
| `post=off` | si el brillo / mapeo tonal (`set_post`) estaba activo |

Es la forma más directa de localizar «qué tramo va lento»: si el renderizado va lento mire `static`, si las texturas cambian mucho mire `tex_uploads`, y en escenas 3D mire `mesh`.

#### Capa estática (activa por defecto, se desactiva con `RTM_NO_STATIC_LAYER`)

En la grabación oculta sin ventana (`fast_record_scene`, con `hidden=True` por defecto), cuando un `play` puede demostrar que una parte **no va a cambiar** (sin updater, sin malla 3D, sin cámara personalizada ni imagen de cámara), RTM la hornea en una sola imagen y a partir de ahí solo redibuja cada fotograma los mobjects que se mueven. En `RTM_DIAGNOSTICS`, `static=on` indica que está funcionando.

**Lo que se hornea es siempre el tramo «anterior al primer objeto que se mueve»**: la capa estática se dibuja de una vez como fondo, así que los objetos estáticos colocados detrás de un objeto que se mueve (por ejemplo, un rótulo que tapa parte de la animación) no entran en el horneado y se siguen dibujando después en el orden original, lo cual coincide con la regla de sufijo `static_mobjects` de ManimCE. Que aparezca `static=off` también puede deberse simplemente a que no existe ese prefijo estático.

Referencia de static en esta máquina (1200 cuadrados + 8 etiquetas + un cuadrado giratorio, 240 fotogramas): **15 ms/fotograma**, y **70 ms/fotograma** al desactivarla con `RTM_NO_STATIC_LAYER=1`.

> Activarla o desactivarla **no da resultados idénticos byte a byte**: comparando fotograma a fotograma con codificación sin pérdidas (`encoder="ffv1"`), en esta máquina y con esta escena difieren alrededor del **0,15 %** de los píxeles (la mayor diferencia ronda 20 niveles), y todas las diferencias caen donde «el borde con antialiasing de un objeto que se mueve se apoya sobre el borde con antialiasing de un objeto estático» — la capa estática resuelve primero el contenido estático en una imagen y luego lo compone, y el orden de esos dos AA no se puede reproducir. El `static_image` de ManimCE hace lo mismo, así que no es una desviación exclusiva de RTM. El md5 del `mp4` será distinto en general porque el codificador propaga ese residuo; no lo use como medida de la diferencia de renderizado. Para reproducir estrictamente un archivo ya existente, regrábelo con `RTM_NO_STATIC_LAYER=1`.

### `MLWindow(w, h, hidden, device)` (ventana y fotograma)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | ancho de salida (píxeles). Se acepta cualquier valor par de 320–7680; un valor impar, <320, >7680 o un área >33,2 Mpx lanza `OutputFormatError` |
| `h` | `int \| None` | `None` → 1080 | alto de salida, igual que antes; `w*h` determina `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | tasa de fotogramas de salida, entero de 1–240 (argumento de palabra clave) |
| `hidden` | `bool \| None` | `None` → sigue el atributo de clase `_hidden_default` | **Se puede indicar** `True` (construir como ventana oculta) / `False` / `None` (seguir el valor por defecto). Normalmente no se pasa directamente: `fast_record_scene(hidden=...)` ya lo ha establecido por usted |
| `device` | `int \| str \| None` | `None` → automático | qué tarjeta gráfica usar, véase «Elegir la tarjeta gráfica» abajo |

#### Elegir la tarjeta gráfica (`device` / `RTM_VULKAN_DEVICE`)

Por defecto **se prefiere la gráfica dedicada**: en máquinas con gráficas híbridas ya no se toma en silencio la primera que se enumera (normalmente la integrada). Al inicializar la ventana se imprime la tarjeta que se usa realmente:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| Forma de indicarlo | Significado |
| --- | --- |
| sin pasar / `None` / `"auto"` | prefiere `discrete`; si no hay, el dispositivo con más memoria |
| `0`, `1` … | índice de `vkEnumeratePhysicalDevices` |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | el dispositivo con más memoria de ese tipo |
| `"5080"`, `"nvidia"`, `"radeon"` | **subcadena del nombre** del dispositivo, sin distinguir mayúsculas |

`MLWindow`, `fast_record_scene`, `record_scene` y `FrameServer` aceptan `device=`, y también se puede definir directamente la variable de entorno `RTM_VULKAN_DEVICE`. **Si no hay coincidencia se listan todos los dispositivos y se lanza un error**, nunca se cambia de tarjeta en silencio:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # por nombre
MLWindow(1920, 1080, device=0)                          # por índice
record_scene(MyScene, "live.mp4", device="discrete")    # por tipo
```

**Especificaciones de salida**: por defecto `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` son solo valores por defecto, no límites). El tamaño y la tasa solicitados se respetan, y la validación está centralizada en `real_time_manim/output_format.py`: lados pares de 320–7680 px, área ≤ 33,2 Mpx y tasa entera de 1–240; una combinación legal fuera de la matriz probada imprime una línea de aviso, y un valor absurdo lanza `OutputFormatError` nombrando la regla. Fuera de 16:9, `config.frame_width` sigue la relación de aspecto en píxeles (`8 * w / h`), así que los puntos de anclaje de `to_edge`/`to_corner` coinciden con ManimCE.

Después de crear la ventana, `win.scene = self` vincula la escena de manim a ella, `win.play(...)` impulsa la reproducción y `win.close()` finaliza (cuando está **envuelto por el helper de grabación**, también termina la codificación por el camino: `record._AutoRecord` ejecuta `_finish_fast_record()` / `stop_record()` antes del `MLWindow.close()` real; véase la sección `enable_fast_record` de esta página).

#### Ejemplo: `w` / `h` / `hidden` (un grupo de parámetros fuertemente relacionados)

Los dos clips solicitan cada uno un tamaño (960×540 / 1080×1080) y la salida tiene exactamente esos tamaños — la ventana deja de participar en la decisión del tamaño de salida, y mostrarla u ocultarla solo afecta a si aparece en el escritorio. El clip 1:1 demuestra además la nueva regla de relación de aspecto: `frame_width` pasa a 8, y el centrado y la posición de `to_edge(UP)` coinciden con ManimCE.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # parámetros de ventana: tamaño + si está oculta
    W, H = 960, 540   # tamaño de ventana: sale exactamente lo que se pide (lado par, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # crear una ventana RTM: "w" / "h" son exactamente estos dos parámetros
        win.scene = self   # enlazar la ventana de manim llamada "self" con la ventana RTM llamada "win"
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # mostrar este conjunto de parámetros de ventana en pantalla
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # cuadrado azul
        self.add(label)   # añadir la etiqueta a la escena
        win.play(Create(sq), run_time=0.8)   # dibujar el cuadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # escalar el cuadrado
        win.play(Wait(0.5))   # esperar 0.5 s
        win.close()   # cerrar la ventana RTM


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # pasar a 1:1: el ancho de la escena pasa a 8 según la relación de aspecto en píxeles (frame_width = 8 * w / h)
    W, H = 1080, 1080   # salida cuadrada: to_edge(UP) / centrado siguen coincidiendo con ManimCE


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True: la ventana nunca aparece (úselo siempre con tamaños que no caben en pantalla)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # salida 1:1: la posición de los elementos centrados la decide frame_width
```

Qué hace este código: `MLWindowDemo` solicita `MLWindow(1920, 1080)` y `MLWindowBig` solicita `MLWindow(1080, 1080)`; las dos grabaciones usan `hidden=True` (a toda velocidad, sin ventana), y la etiqueta escribe en pantalla el tamaño solicitado.

960×540 (16:9):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> Nota:
>
> - El tamaño de una ventana visible (`hidden=False`) lo decide el gestor de ventanas: un tamaño que no cabe en la pantalla se reescribe, y la grabación lo escala de vuelta al tamaño solicitado según el drawable real; para tamaños grandes exactos use `hidden=True`.
> - Con `hidden=False` la ventana roba el foco y se cierra automáticamente después de grabar.

### `MLWindow.set_post(...)` (bloom / tonemap)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

Activa el pase de posprocesado nativo para esta ventana. Todo es opcional; un
parámetro que omita conserva su valor actual.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` omite la copia y todos los pases de posprocesado; la imagen es entonces exactamente la ruta sin posprocesado |
| `bloom` | `float` | `0.6` | cuánto resaltado desenfocado se añade (`0` desactiva el brillo) |
| `threshold` | `float` | `0.82` | luminancia por encima de la cual un píxel alimenta el pase de brillo |
| `knee` | `float` | `0.12` | anchura de rodilla suave alrededor de `threshold` |
| `exposure` | `float` | `1.0` | multiplicador antes de la curva tonal |
| `radius` | `float` | `1.6` | radio de desenfoque en texels de media resolución |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` o `"reinhard"` |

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

Notas:

- El pase se ejecuta después de resolver la escena y antes de la lectura de vuelta/presentación, así que `win.screenshot(...)`, `fast_record_scene` y `record_scene` lo incluyen.
- `set_post(bloom=0, tonemap="none")` es idéntico píxel a píxel a dejar el posprocesado desactivado.
- `tonemap="aces"` es un etalonaje real (el blanco 255 pasa a ~204 y los medios tonos se elevan). Compense con `exposure` cuando lo use en una escena ya brillante; `"none"` mantiene la imagen base intacta y solo añade el resplandor.
- El coste es una copia a resolución completa más pases a un cuarto de resolución; medido a 1080p, queda dentro del ruido del tiempo de fotograma.
- Sin código: `RTM_POST=1` (o `RTM_POST=aces`) lo activa para todas las ventanas; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` y `RTM_POST_TONEMAP` sobrescriben los valores.

### `MLWindow.enable_fast_record(...)` (punto de entrada de grabación de bajo nivel)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `path` | `str` | —(requerido) | la ruta de salida MP4 (modo tubería), o el directorio de fotogramas BMP en modo `segment` |
| `fps` | `int \| None` | `None` → 60 | tasa de fotogramas; entero de 1–240, fuera de la matriz probada imprime una línea de aviso |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → modo directorio BMP |
| `hidden` | `bool` | `True` | oculta la ventana (en win32 `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | solo cuenta fotogramas: sin captura, sin renderizado por GPU |

Dentro de `fast_record_scene` esto es exactamente lo que se llama después de crear un `MLWindow`; **la finalización de la codificación la hace el `close` envuelto por el `record._AutoRecord` instalado por `fast_record_scene` / `record_scene`, que primero llama a `_finish_fast_record()` (o `stop_record()`) y después ejecuta el `MLWindow.close()` real** (`record.py:181-186`, `window/recording.py:217-221`).

Para el uso diario, `fast_record_scene` es suficiente; use esta capa solo cuando necesite controlar la ventana directamente. La contraparte de bajo nivel de la grabación en vivo es `win.start_record(path, fps=60)` ... `win.stop_record()` (este par es el que usa `record_scene`).

Esta sección no tiene clip: cada uno de sus parámetros comparte el nombre y el significado de `fast_record_scene`, y el efecto en pantalla está en los ejemplos correspondientes de arriba.

> Nota: usar esta capa directamente significa que usted es responsable de la finalización — `MLWindow.close()` en sí **no hace ninguna finalización de codificación de grabación**, y **llamar a `enable_fast_record(...)` + `win.close()` a mano no finaliza**; debe llamar al interno `win._finish_fast_record()` (API interna, no necesaria en escenas normales). Si lo olvida (si pasa por `fast_record_scene`, eso significa olvidar `win.close()`), la tubería de ffmpeg no se cierra y el video queda incompleto / no existe.
>
> Además, los nombres de archivo BMP escritos en modo `segment` empiezan en `frame_000000.bmp`; ordénelos según sea necesario.

**Resumen**: tres cosas producen un clip — pase la escena a `fast_record_scene` (o a `record_scene` si quiere una ventana visible), dé el archivo a `out_path`, y el formato (ancho, alto, tasa) lo deciden `MLWindow(w, h, fps=...)` o los `width=`/`height=`/`fps=` de la función de grabación; todo otro hábito de `config`/línea de comandos debe abandonarse.

El color de fondo es la única clave de config conectada; véase [01-Calidad-y-salida](01-Calidad-y-salida.md).

Estado de los clips: `scene_forms` 342 fotogramas / 5,70 s, `out_path` 114 fotogramas / 1,90 s, `fps-30` 57 fotogramas / 1,90 s (30 fps), `fps-60` 114 fotogramas / 1,90 s, `mlwindow-540` y `mlwindow-1080` con 114 fotogramas / 1,90 s cada uno; `record_scene` 130 fotogramas / 2,17 s. Las imágenes de los dos clips de fps coinciden fotograma a fotograma y solo cambia el número de fotogramas, que es justamente la prueba de que la tasa se aplica de verdad.

---

Véase también: [01-Calidad-y-salida](01-Calidad-y-salida.md) | [03-Rutas-y-ventanas](03-Rutas-y-ventanas.md) | [04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM](04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md)
