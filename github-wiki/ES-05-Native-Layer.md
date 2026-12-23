> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · **Español** · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 La capa nativa de Vulkan

## Inicialización

`Render_Init` (expuesto como `Vulkan_InitEx` en Windows; Linux XCB/X11; MoltenVK en macOS) crea, en orden:

```text
instancia → superficie → dispositivo físico → dispositivo lógico
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → objetos de sincronización
  → buffers de vértices / mallas / texturas
```

Constantes clave:

- formato del swapchain: `B8G8R8A8_UNORM`
- MSAA: 8× en Windows, 4× en macOS/MoltenVK (tope de Metal)
- profundidad: `D32_SFLOAT`
- salida: por defecto 1920×1080@60fps (configurable con `MLWindow(w, h, fps=)`)

## Render pass

El pass de escena tiene tres attachments:

| # | Contenido | Notas |
| --- | --- | --- |
| 0 | color MSAA | destino de color multisampleado |
| 1 | destino de resolve | se resuelve contra la imagen del swapchain (`PRESENT_SRC`) |
| 2 | profundidad | test de profundidad para las mallas |

El pipeline painter nunca escribe profundidad; el de mallas sí. Eso es lo que permite que "mallas primero, painter después" conserve a la vez la semántica de cobertura del painter y la oclusión por píxel de las mallas.

## Cinco pipelines

| Pipeline | Layout de vértices | Profundidad | Para qué |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | test, sin escritura | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | test, sin escritura | ImageMobject, fotogramas de cámara |
| mesh | `x,y,z,r,g,b,a` (7) | test + escritura | `MeshBatch` sin iluminación |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | test + escritura | mallas con `lit=True` |
| post | triángulo a pantalla completa | ninguna | bloom/tonemapping |

La z de solid y textured viene de la profundidad de la unidad de dibujo de Python; la z de las mallas es la profundidad normalizada en espacio de cámara; la lit mesh además lleva normales y material.

## Registrar un fotograma

```text
Render_DrawScene(...)         # después de que Python sometió sus comandos
  ├─ reproduce la lista CMD_*
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ sube vértices solid / mesh / lit / image
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ acquire image
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ malla / lit mesh (escriben profundidad)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved (imágenes insertadas en su punto de sumisión)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (opcional)
       │    └─ copia de lectura de vuelta (opcional)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` solo construye vértices y comandos; el draw real ocurre en `RecordCommandBuffer`. Por eso toda la geometría puede reunirse primero y someterse de una.

## Buffers de vértices y sincronización

- `g_vertices`: painter sólido, 7 floats/vértice.
- `g_mesh_vertices` / `g_mesh_lit_vertices`: mallas, 7/10 floats/vértice.
- `g_tex_vertices`: imágenes, 6 floats/vértice.
- Estos buffers host-visibles se **comparten entre fotogramas**; antes de escribir, `Render_WaitAllInFlight()` espera todos los fences en vuelo para no pisar buffers que la GPU del fotograma anterior todavía está leyendo.

`MAX_VERTICES` es grande (4M), pero excederlo igual descarta vértices: las escenas cargadas de texto/curvas deberían vigilar diagnósticos como `RtmTest_VertexCount`.

## Por qué las imágenes van "intercaladas"

Painter e imágenes son pipelines separados, pero el orden de sumisión debe sobrevivir. `Tex_RecordInterleaved` registra cuántos vértices solid van antes de cada quad de imagen:

```text
draw solid[0..n1) → bind texture → draw imagen 1
draw solid[n1..n2) → bind texture → draw imagen 2
...
```

De otro modo una imagen dibujada al final taparía texto y formas sometidos después de ella.

## Post-proceso (opcional)

`Post_Record` corre después del pass de escena y antes de la lectura/presentación:

1. copia el swapchain a una textura muestreable;
2. extracción de brillantes con soft-knee a media resolución;
3. desenfoque gaussiano horizontal + vertical;
4. `scene + bloom * strength`, multiplicado por la exposición, con ACES/Reinhard opcional;
5. se escribe de vuelta en el swapchain.

Con el post apagado acá no se registra nada y la imagen queda idéntica a un build sin la funcionalidad.

## Lectura de vuelta

Capturas y grabación comparten una sola ruta de lectura:

- `Vulkan_RequestReadback` marca el próximo fotograma para copiarse antes de presentar;
- `Platform_RecordReadbackCopy` (Windows) o el camino de dos etapas de MoltenVK copian el swapchain a un buffer staging host-visible;
- Windows y Linux comparten `native/readback_common.c` (request + anillo/slots de readback); macOS usa el camino de dos etapas de MoltenVK;
- `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` en Python traen los píxeles;
- el stride de fila puede venir con padding: la codificación y el PNG deben respetar `row_bytes`.

La lectura ocurre antes de presentar porque, después, el presentador puede reutilizar la imagen.

## Diferencias en macOS

- MoltenVK mapea Vulkan sobre Metal;
- el swapchain es un drawable de `CAMetalLayer`, ilegible después de presentar: la lectura debe completar en el mismo command buffer;
- MSAA tope 4×;
- hace falta `libMoltenVK` en runtime (`brew install molten-vk`).

## Archivos clave

- `native/vulkan_init.c`: instancia/dispositivo/swapchain/render pass/pipelines
- `native/vulkan_draw.c`: reproducción de comandos, subida de vértices, registro del command buffer, presentación
- `native/vulkan_texture.c`: texturas de imagen y draws intercalados
- `native/vulkan_post.c`: bloom/tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: entradas de plataforma, lectura de vuelta
- `native/readback_common.c`, `native/draw_state.c`
