> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · **Русский**

# 05 Нативный слой Vulkan

## Инициализация

`Render_Init` (в Windows экспортируется как `Vulkan_InitEx`; в Linux — XCB/X11; в macOS — MoltenVK) создаёт по порядку:

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → объекты синхронизации
  → буферы вершин / mesh / текстур
```

Ключевые константы:

- формат swapchain: `B8G8R8A8_UNORM`
- MSAA: 8× в Windows, 4× в macOS/MoltenVK (предел Metal)
- глубина: `D32_SFLOAT`
- вывод: по умолчанию 1920×1080@60fps (настраивается через `MLWindow(w, h, fps=)`)

## Render pass

У прохода сцены три attachment:

| # | Содержимое | Примечание |
| --- | --- | --- |
| 0 | цвет MSAA | мультисемплированная цветовая мишень |
| 1 | resolve-мишень | резолвится в изображение swapchain (`PRESENT_SRC`) |
| 2 | глубина | тест глубины для mesh |

Конвейер painter в глубину не пишет; конвейер mesh — пишет. Поэтому порядок «сначала mesh, потом painter» сохраняет и семантику покрытия painter, и потаксельную окклюзию mesh.

## Пять конвейеров

| Конвейер | Макет вершин | Глубина | Для чего |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | тест, без записи | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | тест, без записи | ImageMobject, кадры камеры |
| mesh | `x,y,z,r,g,b,a` (7) | тест + запись | неосвещённый `MeshBatch` |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | тест + запись | mesh с `lit=True` |
| post | полноэкранный треугольник | нет | bloom/tonemapping |

z у solid и textured берётся из глубины python-единицы отрисовки; z mesh — нормализованная глубина камеры; lit mesh несёт ещё нормали и материал.

## Запись одного кадра

```text
Render_DrawScene(...)         # после того как Python отправил команды
  ├─ воспроизводит список CMD_*
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ загружает вершины solid / mesh / lit / image
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ взять изображение
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh (пишут глубину)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved (изображения вставляются по месту отправки)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (опционально)
       │    └─ копия обратного чтения (опционально)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` только строит вершины и команды; настоящий GPU-draw происходит в `RecordCommandBuffer`. Потому всю геометрию можно сначала собрать, а отправить — одним разом.

## Вершинные буферы и синхронизация

- `g_vertices`: solid painter, 7 float/вершину.
- `g_mesh_vertices` / `g_mesh_lit_vertices`: mesh, 7/10 float/вершину.
- `g_tex_vertices`: изображения, 6 float/вершину.
- Эти host-visible буферы **разделяются между кадрами**; перед записью `Render_WaitAllInFlight()` ждёт все in-flight fence, чтобы не перезаписать то, что GPU предыдущего кадра ещё читает.

`MAX_VERTICES` велик (4M), но при превышении вершины всё равно теряются: в текстово-кривых сценах стоит поглядывать на диагностику вроде `RtmTest_VertexCount`.

## Почему изображения «чередуются»

Painter и изображения — отдельные конвейеры, но порядок отправки должен пережить это. `Tex_RecordInterleaved` запоминает, сколько solid-вершин стоит перед каждым image quad:

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

Иначе изображение, нарисованное последним, накрыло бы текст и формы, отправленные после него.

## Постобработка (опционально)

`Post_Record` идёт после прохода сцены и до обратного чтения/present:

1. копирует swapchain в сэмплируемую текстуру;
2. полуразмерное извлечение ярких областей с мягким коленом;
3. гауссово размытие по горизонтали и вертикали;
4. `scene + bloom * strength`, умножение на экспозицию, опционально ACES/Reinhard;
5. запись обратно в swapchain.

С постобработкой выключенной здесь ничего не пишется, а картинка совпадает со сборкой без этой функции.

## Обратное чтение

Скриншоты и запись идут одним путём обратного чтения:

- `Vulkan_RequestReadback` помечает следующий кадр на копирование до present;
- `Platform_RecordReadbackCopy` (Windows) либо двухтактный путь MoltenVK копируют swapchain в host-visible staging-буфер;
- Windows и Linux используют общий `native/readback_common.c` (request + кольцо/слоты readback); macOS идёт двухтактным путём MoltenVK;
- python-шные `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` забирают пиксели;
- шаг строки может быть с выравниванием — кодирование и запись PNG обязаны учитывать `row_bytes`.

Чтение происходит до present потому, что после presentation engine может распорядиться изображением по-своему.

## Отличия macOS

- MoltenVK отображает Vulkan на Metal;
- swapchain — это drawable слоя `CAMetalLayer`, после present нечитаемый: обратное чтение обязано закончиться в том же command buffer;
- предел MSAA — 4×;
- в рантайме нужен `libMoltenVK` (`brew install molten-vk`).

## Ключевые файлы

- `native/vulkan_init.c`: instance/device/swapchain/render pass/конвейеры
- `native/vulkan_draw.c`: воспроизведение команд, загрузка вершин, запись command buffer, present
- `native/vulkan_texture.c`: текстуры изображений и чередованные draws
- `native/vulkan_post.c`: bloom/tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: точки входа платформы, обратное чтение
- `native/readback_common.c`, `native/draw_state.c`
