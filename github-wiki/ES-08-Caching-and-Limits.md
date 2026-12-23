> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · **Español** · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 Caché, rendimiento y límites

## Capas de caché

El rendimiento de RTM viene de no rehacer el mismo trabajo cada fotograma. Los cachés viven en varios niveles:

| Caché | Dónde | Se invalida por |
| --- | --- | --- |
| compilación texto/fórmulas | `media/Tex`, `media/texts` de manim | cambio de contenido / `clear_tex_cache()` |
| texturas de ImageMobject | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| emisión por lote | `_rtm_quad_run` / `_rtm_poly_run` | cambios de geometría, viewport o color |
| proyección de mallas | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / cambio de viewport |
| capa estática | `MLWindow._static_layer` | cambios de cámara/fondo/updaters |
| sombreado de caras 3D | `mob._rtm_shade_cache` | cambios de geometría/color/luz |

### Texto y fórmulas

- con el extra `[typst]` instalado, `MathTex` usa el backend Typst en proceso y no necesita LaTeX;
- la salida compilada queda en el caché de media de manim;
- los workers paralelos reciben directorios media privados, así SVGs y temporales no chocan;
- `restore_tex_cache` / `save_tex_cache` mueven el caché de compilación entre máquinas.

### Imágenes

`send_image` solo hace trabajo real con las texturas que de verdad cambiaron:

- las imágenes totalmente transparentes se saltean antes de cualquier trabajo de píxel, según el alpha;
- las imágenes estáticas cachean el buffer RGBA opaco, el digest y la copia ctypes;
- `set_opacity` con alpha uniforme solo cambia la opacidad del quad, sin reescribir el alfa de píxel;
- las máscaras por píxel se siguen reenviando (los fotogramas de cámara dependen de los contadores de revisión).

### Mallas

- `append_indexed` proyecta los vértices únicos una vez;
- mientras viewport y geometría no cambien, se reutilizan proyección, gathering y el índice;
- `mark_geometry_dirty()` es el gancho manual de invalidación.

### Capa estática

Las raíces sin updaters pueden hornearse en una textura, y a partir de ahí cada fotograma dibuja un solo quad de imagen. El precio son "píxeles congelados": cualquier updater —incluido uno que escriba otros objetos— desactiva el horneado.

## Modelo de rendimiento

El costo de un fotograma se reparte más o menos así:

```text
CPU: recorrer unidades de dibujo → proyectar → llenar comandos/vértices nativos
GPU: subida → mallas → painter → imágenes → post
IO:  lectura de vuelta → ffmpeg (durante la grabación)
```

Reglas prácticas a 1080p:

- un `FrameServer.render_frame` vacío es de orden de milisegundos;
- las escenas cargadas de texto/curvas están dominadas por los emisores de CPU y las cuentas de vértices;
- las mallas grandes cuestan sobre todo proyección en Python + subida de vértices, no draw calls;
- bloom/tonemapping es una copia a pantalla completa más un pass a media resolución, unos 0.4 ms de GPU a 1080p;
- `jobs=N` no es lineal: lectura de vuelta, codificación, ancho de memoria y arranque de procesos se comen parte de la ganancia.

## Diagnóstico

`RTM_DIAGNOSTICS=1` imprime una línea por play:

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

Qué significa:

- `static=on/off`: si participó la capa estática;
- `mesh=...v`: pico de vértices de malla de este play; cuidado cerca de 262k/524k;
- `tex_uploads`: subidas de textura reales;
- `post=on/off`: si el post-proceso está activo.

`RTM_AUTO_DEPTH_DEBUG=1` imprime raíces y conteos de vértices de la ruta de profundidad automática.

## Restricciones duras

- **Formato de salida**: por defecto 1920×1080@60; se acepta cualquier lado par de 320–7680 px (área ≤ 33.2 Mpx) y cualquier fps entero de 1–240, con un aviso fuera de la matriz probada y `OutputFormatError` para valores absurdos.
- **Una ventana por proceso**: el estado Vulkan nativo es global al proceso; la grabación paralela usa múltiples procesos.
- **Sin orden de transparencia por píxel para mallas**: la geometría translúcida coplanar se mezcla en orden de sumisión.
- **Animaciones con estado**: `Rotate`, `SpeedModifier`, las que traen updaters y los `interpolate_mobject` a medida que dependen de estado externo no garantizan semántica de función pura para seeks arbitrarios.
- **macOS**: necesita MoltenVK (`brew install molten-vk`); bloom, lit mesh y profundidad del painter están verificados en macOS en 2.0.14; las aceleraciones opcionales ausentes del dylib vuelven automáticamente a rutas Python.
- **ffmpeg**: requerido en `PATH` para grabar.

## Cuellos de botella habituales

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| lento con mucho texto | recompilar/reenviar glifos cada fotograma | use cachés, evite reconstruir `Text` por fotograma |
| superficies lentas | el painter somete cara por cara | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| cuenta de fotogramas grabada torcida | estimar con `duration*fps` | use `Timeline.frame_times` |
| costura visible entre trozos paralelos | cuantización del I-frame H.264 | intermedios sin pérdida, o compare en el mismo keyframe |
| falta media pantalla | conteo de vértices sobre `MAX_VERTICES` | partir la escena / reducir subdivisión bezier |
| no arranca en mac | falta MoltenVK | `brew install molten-vk` |

## Archivos clave

- `real_time_manim/render/image.py`: caché de texturas de imagen
- `real_time_manim/window/core.py`: capa estática, sumisión de mallas
- `real_time_manim/window/play.py`: preparación de la capa estática, línea de diagnóstico
- `real_time_manim/render/util.py`: caché de sombreado 3D
- `real_time_manim/util.py`: helpers de caché de texto

> Las aceleraciones medidas por tipo de escena están en [09 Rendimiento por tipo de escena](ES-09-Performance).
