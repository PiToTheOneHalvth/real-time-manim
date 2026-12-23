> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · **Español** · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 Modelo de ejecución

## Ciclo de vida de la escena

RTM nunca dirige `Scene.render()` de ManimCE; los grabadores ejecutan un ciclo de vida explícito:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

La implementación es `record.scene_lifecycle()`. Usted solo escribe `construct()`, y dentro de ella:

1. crea una `MLWindow`;
2. vincula la escena con `win.scene = self`;
3. coloca el contenido estático con `self.add(...)`;
4. anima o espera con `win.play(...)`;
5. termina con `win.close()` (que además cierra la codificación al grabar).

`MLWindow` mantiene un registro que permite exactamente una ventana viva por proceso; la segunda lanza una excepción de inmediato, porque el estado Vulkan nativo es global al proceso.

## Inicialización de la ventana

`MLWindow.__init__` hace aproximadamente esto:

- localiza y carga `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` con `ctypes.CDLL`;
- enlaza las funciones exportadas (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`);
- llama a `Vulkan_InitEx(w, h, hidden)` para crear instancia/superficie/dispositivo/swapchain;
- si falla, llama a `Vulkan_Shutdown()` antes de lanzar, para no dejar medio inicializado nada.

`with MLWindow(...) as win:` llama a `close()` al salir del bloque; también existe un respaldo `atexit`, pero lo que termina una fast record manual y muestra los errores del codificador es el `close()` explícito.

## Los dos modos de play()

`MLWindow` tiene un `_schedule_mode` de nivel de clase:

### Modo en vivo (por defecto)

`win.play(*animations, run_time=...)`:

1. resuelve las duraciones y si `Wait` congela;
2. construye un `Timeline` para ese grupo de animaciones;
3. recorre los fotogramas: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. al final ejecuta `finish()` / `clean_up_from_scene()` de cada animación;
5. avanza `_cursor`.

### Modo de programación (`FrameServer` / workers)

`FrameServer` pone `_schedule_mode = True` transitoriamente y luego corre `construct()`:

- `win.play(...)` **no dibuja**; solo añade la animación a `win._sched`;
- `_cursor` se acumula formando un timeline global;
- cuando `construct()` regresa, `window.build_timeline()` llama a `finalize()` una vez;
- de ahí en más, `render_frame(t)` solo hace `evaluate` + dibujo.

De ahí viene "construct una vez, cualquier fotograma".

```text
en vivo:        play → Timeline → cada fotograma evaluate + sync + tick
programación:   play → _sched (solo registra) → build_timeline() → FrameServer.render_frame(t)
```

## sync / tick por fotograma

`MLWindow.sync(scene)` es el punto de entrada por fotograma del lado de Python. Hace:

- publica la cámara (`camera_state`: centro del frame, alto, rotación, distancia focal, fuente de luz);
- publica el color de fondo;
- decide si se puede reutilizar la capa estática;
- reúne las raíces de la escena y calcula el orden de dibujo;
- somete las mallas explícitas / `MeshMobject`s encontradas en la escena;
- entrega los primitivos painter a la lista de comandos nativos.

`tick()` dispara el `Vulkan_Tick` nativo: registrar el command buffer, someter, presentar (o leer de vuelta).

## Cámara y 2D/3D

- Las escenas 2D no tienen matriz de rotación: la proyección es afín y el orden de dibujo recae en orden de documento + `z_index`.
- Las escenas 3D (`ThreeDCamera` / `set_camera_orientation`) publican una matriz de rotación: los emisores proyectan al espacio de cámara y el orden se sortea por profundidad de cámara.
- `fixed_in_frame_mobjects` ignoran la rotación y quedan en espacio de pantalla (subtítulos, títulos).

## Orden de close()

`close()` detiene primero el hilo de grabación / fast record y recién entonces llama a `Vulkan_Shutdown()`. El orden no es opcional: apagar Vulkan mientras el hilo de grabación sigue leyendo el swapchain provoca un crash.

`record._AutoRecord` inyecta `_finish_fast_record()` / `stop_record()` antes del `close()` real, así que un simple `win.close()` dentro de una escena grabada termina también la codificación.

## Archivos clave

- `real_time_manim/window/core.py`: construcción de la ventana, enlaces DLL, `sync`
- `real_time_manim/window/play.py`: bucle de play, render del timeline
- `real_time_manim/window/recording.py`: `close`, ciclo de grabación
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: modo de programación y `FrameServer`
