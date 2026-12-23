> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · **Español** · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 Grabación y paralelismo

## Tres rutas de grabación

| Entrada | Ventana | Fuente de fotogramas | Para qué |
| --- | --- | --- | --- |
| `fast_record_scene` | oculta | lectura GPU por fotograma → pipe a ffmpeg | lo más rápido, renders por lotes |
| `record_scene` | visible | un hilo de render muestrea el fotograma presentado | mirar / interactivo |
| `FrameServer` + `save_frame` | oculta | `render_at(t)` a demanda + PNG | fotos, miniaturas, storyboards |

Las tres comparten `sync → paint → tick`, así la salida es idéntica.

## El flujo de fast_record_scene

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() crea la MLWindow
  ├─ _AutoRecord envuelve close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # evaluate + sync + tick por fotograma
  │    └─ lectura de cada fotograma → stdin de ffmpeg
  └─ close() → _finish_fast_record() → ffmpeg cierra
```

`fast_record_scene` toma el número de fotogramas de `Timeline.frame_times(fps)`, no de `round(duration*fps)`, así los bordes de play coinciden con el playback de un solo fotograma.

`count_only=True` construye y mide la escena sin escribir archivo; `segment=(start, end)` exporta un directorio BMP en lugar de MP4.

## El pipe de ffmpeg

- la grabación abre un subproceso ffmpeg y escribe los píxeles del buffer staging directo a stdin;
- fast record lee píxeles BGRA por el anillo readback zero-copy compartido en Windows/Linux; macOS usa VideoToolbox por defecto (`RTM_MAC_VT=0` fuerza el pipe x264) y las grabaciones ocultas omiten present por defecto (`RTM_NO_PRESENT=0` lo desactiva); el viejo camino BGR24/BMP es solo respaldo;
- los argumentos del codificador viven en `window/recording.py::fast_pipe_ffmpeg_args`;
- los codificadores hardware son opt-in: `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); ajuste con `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`;
- `ffmpeg` debe estar en `PATH`, si no hay un error explícito.

`_finish_fast_record` cierra stdin y espera a que el codificador termine; el orden de `close()` garantiza que la codificación finaliza antes de desmontar Vulkan.

## FrameServer

```python
fs = FrameServer(MyScene)       # un construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # render + lectura de vuelta
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG encode/write en pool de hilos
fs.flush()
fs.close()
```

- la ventana va oculta por defecto;
- `render_at` dibuja un fotograma único sin depender del anterior;
- `save_frame_async` usa cola limitada más pool de hilos, dejando en el hilo principal solo la lectura GPU.

## Paralelismo jobs=N

### Planificación

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # solo clases Scene importables
  ├─ sondea con FrameServer(scene) # un construct, lee n_frames
  ├─ verifica que haya una sola ventana
  └─ devuelve {jobs, scene_ref, n_frames}
```

`jobs` solo aplica a ventanas ocultas sin `count_only` ni `segment`; instancias, lambdas y clases definidas dentro de funciones recaen a un solo proceso.

### Troceo

`_record_worker.frame_block(n_frames, jobs, index)` corta el rango de fotogramas en bloques contiguos: los primeros `n_frames % jobs` workers reciben un fotograma extra, de modo que la concatenación da exactamente la secuencia completa.

Cada worker:

1. importa la escena en su propio proceso;
2. crea su propia `MLWindow` oculta;
3. corre `FrameServer(scene)` para volver a `construct()`;
4. renderiza solo su rango de fotogramas;
5. escribe `seg_XXX.mp4`;
6. el padre une los segmentos sin pérdida con concat de ffmpeg.

### prepare compartido

Cada worker todavía tiene que reconstruir los mobjects (no son picklable), pero los datos puros costosos pueden calcularse una vez:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # calculado una vez en el padre, acá se carga
        grid = shared_prepare("grid-v2", build_grid)
```

- el padre corre `prepare()` una vez y escribe el pickle;
- los workers lo cargan con `prepared()`;
- `shared_prepare(key, builder, version=...)` es un caché en disco genérico con lock entre procesos;
- `RTM_PREPARE_DIR` puede apuntar a un caché persistente.

## Audio y subtítulos

Los workers escriben los cues de `add_sound` y las entradas de `play(subcaption=...)` a `.sounds.json` / `.subcaptions.json`; el padre multiplexa el audio y genera el SRT después de concatenar.

## Restricciones de grabación

- una `MLWindow` por proceso; el paralelismo significa múltiples procesos, no múltiples ventanas.
- los workers de `jobs=N` no corren el `finish()` / `clean_up_from_scene()` de cada animación; si su escena depende de esos efectos, use `jobs=None`.
- fast record respeta el `width=`/`height=`/`fps=` pedido; por defecto 1920×1080 a 60 fps.
- `cleanup=True` elimina solo la salida transitoria de esta corrida y nunca toca los cachés `media/Tex` / `media/texts`.

## Archivos clave

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: bloques de fotogramas y codificación por worker
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: pipe de ffmpeg, `_AutoRecord`
