> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · **Español** · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 Visión general y arquitectura

## Qué es RTM

RTM separa el rol de "director" de ManimCE del rol de "rasterizador" de Vulkan:

- **ManimCE** es dueño del modelo de datos: `Mobject`, `Animation`, `Scene`, `Camera`, el layout, los colores, el texto, los gráficos.
- **RTM** es dueño del timeline, del orden de dibujo, de la subida nativa de vértices/texturas, del renderizado Vulkan, de la lectura de vuelta y de la grabación.

Así que `from real_time_manim import *` sigue entregando clases de ManimCE; RTM parchea el espacio de nombres en el import y conecta el renderizador nativo a `MLWindow`.

```text
script del usuario
  └─ Scene / Mobject / Animation   (modelo de datos de ManimCE)
       └─ MLWindow                  (ventana RTM + enlaces nativos)
            ├─ sync / paint          (Python: orden, proyección, comandos)
            └─ vulkan_core.dll/.dylib/.so (nativo: Vulkan)
```

## Componentes

| Capa | Ubicación | Responsabilidad |
| --- | --- | --- |
| Escena y timeline | `real_time_manim/timeline.py`, `frames.py` | programación de animaciones, direccionamiento de fotogramas, `FrameServer` |
| Ventana y dibujo | `real_time_manim/window/` | `MLWindow`, `sync`, cola de dibujo, grabación |
| Emisores | `real_time_manim/render/` | convierten formas/texto/imágenes/mallas en comandos nativos |
| Capa nativa | `native/` | inicialización Vulkan, pipelines, construcción de vértices, lectura de vuelta, post |
| Capa de plataforma | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## Cinco modos de ejecución

| Modo | Punto de entrada | Características |
| --- | --- | --- |
| Ventana en vivo | `MLWindow.play(...)` | avanza con el reloj real, se ve mientras se dibuja |
| Fotograma bajo demanda | `FrameServer.render_frame(t)` | un `construct()`, luego O(1) |
| Grabación offline | `fast_record_scene` | ventana oculta, lectura por fotograma → ffmpeg |
| Grabación en vivo | `record_scene` | ventana visible, un hilo de render muestrea fotogramas |
| Grabación paralela | `jobs=N` | segmentos multiproceso y unión sin pérdida al final |

`FramePreview` envuelve la misma rejilla de fotogramas en una interfaz interactiva de slider/terminal para recorrerlos.

## Decisiones de diseño

1. **Direccionabilidad de fotogramas primero**: la escena se convierte en un timeline, así cualquier `t` se evalúa directo en lugar de reproducirlo desde 0.
2. **Una sola ruta de dibujo**: live, fotos, grabación y workers paralelos pasan todos por `sync → paint → native`, de modo que la vista previa y el video final no pueden divergir.
3. **Una ventana por proceso**: el estado Vulkan nativo es global al proceso (`g_inst` / `g_dev` / `g_swapchain`); multi-ventana aún no está soportado.
4. **Salida explícita**: el tamaño y la tasa los decide la API (`MLWindow(w, h, fps=)` o `width=`/`height=`/`fps=` del grabador), con 1920×1080@60 por defecto; un par legal fuera de la matriz probada imprime un aviso.
5. **Compatibilidad con ManimCE**: `finish()`, `clean_up_from_scene()`, updaters y `z_index` siguen la semántica de CE lo fielmente posible.

## Mapa de código

```text
real_time_manim/
  __init__.py          # reensamblado del espacio de nombres, entradas RTM perezosas
  record.py            # fast_record_scene / record_scene / programación paralela
  frames.py            # FrameServer: construir una vez, renderizar cualquier fotograma
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # vista previa interactiva (slider / terminal)
  window/
    core.py            # enlaces de DLL, publicación de cámara, sync
    paint.py           # por mobject → emisores Add* nativos
    paint_order.py     # orden de dibujo CE y _PaintQueue
    play.py            # bucle de play, render del timeline, capa estática
    fast_surface.py    # lote GPU de Surface densa + Rotate rígido rápido
    recording.py       # capturas, pipe de ffmpeg, ciclo de grabación
  render/              # emisión de formas/texto/imagen, sombreado, cachés
native/
  vulkan_init.c        # instancia/dispositivo/swapchain/render pass/pipelines
  vulkan_draw.c        # reproducción de comandos, subida de vértices, registro del command buffer
  vulkan_texture.c     # pipeline de texturas de imagen y draws intercalados
  vulkan_post.c        # post-proceso bloom / tonemapping
  platform.c/.m/.linux.c        # entradas de plataforma, pool de formas, lectura de vuelta
  readback_common.c    # anillo readback compartido Windows/Linux
  draw_state.c         # colas de primitivas compartidas + envío rápido de runs
```

> El capítulo siguiente empieza por el ciclo de vida de `Scene` y `MLWindow`.
