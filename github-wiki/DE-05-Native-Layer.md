> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · **Deutsch** · [Русский](RU-05-Native-Layer)

# 05 Die native Vulkan-Schicht

## Initialisierung

`Render_Init` (unter Windows als `Vulkan_InitEx` exportiert; Linux XCB/X11; MoltenVK auf macOS) erzeugt der Reihe nach:

```text
Instance → Surface → Physical Device → Logical Device
  → Swapchain → Image Views → Renderpass
  → Graphics-Pipelines → Framebuffers
  → Command-Pool / -Buffer → Sync-Objekte
  → Vertex- / Mesh- / Textur-Buffer
```

Wichtige Konstanten:

- Swapchain-Format: `B8G8R8A8_UNORM`
- MSAA: 8× unter Windows, 4× unter macOS/MoltenVK (Metal-Limit)
- Tiefe: `D32_SFLOAT`
- Ausgabe: Standard 1920×1080@60fps (konfigurierbar über `MLWindow(w, h, fps=)`)

## Renderpass

Der Szenenpass hat drei Attachments:

| # | Inhalt | Anmerkung |
| --- | --- | --- |
| 0 | MSAA-Farbe | multisample Farbziel |
| 1 | Resolve-Ziel | in die Swapchain-Image aufgelöst (`PRESENT_SRC`) |
| 2 | Tiefe | Tiefentest für Meshes |

Die Painter-Pipeline schreibt die Tiefe nie; die Mesh-Pipeline schon. Deshalb hält die Reihenfolge "Mesh zuerst, Painter danach" sowohl die Painter-Überdeckungs-Semantik als auch die pixelfeine Mesh-Okklusion.

## Fünf Pipelines

| Pipeline | Vertex-Layout | Tiefe | Wofür |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | Test, kein Write | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | Test, kein Write | ImageMobject, Kamerabilder |
| mesh | `x,y,z,r,g,b,a` (7) | Test + Write | unbelichtete `MeshBatch` |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | Test + Write | Meshes mit `lit=True` |
| post | Vollbild-Dreieck | keine | Bloom/Tonemapping |

Das z von solid und textured kommt aus der Python-Maleinheit; das Mesh-z ist normalisierte Kameraraumtiefe; lit mesh trägt außerdem Normalen und Material.

## Ein Frame aufzeichnen

```text
Render_DrawScene(...)         # nachdem Python seine Kommandos eingereicht hat
  ├─ CMD_*-Liste wiedergeben
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ solid / mesh / lit / image-Vertexe hochladen
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ Image holen
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ Mesh / lit Mesh (schreiben Tiefe)
       │    ├─ solid Painter
       │    ├─ Tex_RecordInterleaved (Bilder an ihrer Einreichstelle eingefügt)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (optional)
       │    └─ Rücklese-Kopie (optional)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` baut nur Vertexe und Kommandos; der echte GPU-Draw passiert in `RecordCommandBuffer`. Deshalb kann alle Geometrie erst gesammelt und dann in einem Rutsch eingereicht werden.

## Vertex-Buffer & Synchronisation

- `g_vertices`: solid Painter, 7 Floats/Vertex.
- `g_mesh_vertices` / `g_mesh_lit_vertices`: Meshes, 7/10 Floats/Vertex.
- `g_tex_vertices`: Bilder, 6 Floats/Vertex.
- Diese host-sichtbaren Buffer werden **frameübergreifend geteilt**; vor dem Schreiben wartet `Render_WaitAllInFlight()` auf alle in-flight-Fences, damit nicht überschrieben wird, was die GPU des Vorframes noch liest.

`MAX_VERTICES` ist groß (4M), aber darüber fallen trotzdem Vertexe runter: text-/kurvenreiche Szenen sollten Diagnosen wie `RtmTest_VertexCount` im Blick behalten.

## Warum Bilder "interleaved" sind

Painter und Bilder sind getrennte Pipelines, aber die Einreichreihenfolge muss überleben. `Tex_RecordInterleaved` notiert, wie viele solid-Vertexe vor jedem Bild-Quad liegen:

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

Sonst würde ein zuletzt gezeichnetes Bild den Text und die Formen überdecken, die danach eingereicht wurden.

## Post-Processing (optional)

`Post_Record` läuft nach dem Szenenpass, vor Rücklesen/Präsentieren:

1. Swapchain in eine samplebare Textur kopieren;
2. halbauflösende Soft-Knee-Highlight-Extraktion;
3. horizontaler + vertikaler Gaußscher Unschärfe;
4. `scene + bloom * strength`, mit Belichtung multipliziert, optional ACES/Reinhard;
5. zurück in die Swapchain schreiben.

Ist das Post aus, wird hier nichts aufgezeichnet und das Bild ist deckungsgleich mit einem Build ohne die Funktion.

## Rücklesen

Screenshots und Aufnahme teilen sich einen Rücklesepfad:

- `Vulkan_RequestReadback` markiert den nächsten Frame zum Kopieren vor dem Present;
- `Platform_RecordReadbackCopy` (Windows) bzw. MoltenVKs zweistufiger Pfad kopiert die Swapchain in einen host-sichtbaren Staging-Buffer;
- Windows und Linux teilen `native/readback_common.c` (Request + Readback-Ring/Slots); macOS nutzt MoltenVKs zweistufigen Pfad;
- Python holt die Pixel mit `SaveScreenshotRaw` / `SaveScreenshotRawBGRA`;
- die Zeilen-Stride kann gepolstert sein, Kodierung und PNG-Write müssen `row_bytes` beachten.

Das Rücklesen passiert vor dem Present, weil der Presentation-Engine das Bild danach wiederverwenden kann.

## macOS-Unterschiede

- MoltenVK bildet Vulkan auf Metal ab;
- die Swapchain ist ein Drawable einer `CAMetalLayer`, nach dem Present nicht mehr lesbar — das Rücklesen muss im selben CommandBuffer fertig werden;
- MSAA-Obergrenze 4×;
- `libMoltenVK` wird zur Laufzeit gebraucht (`brew install molten-vk`).

## Wichtige Dateien

- `native/vulkan_init.c`: Instance/Device/Swapchain/Renderpass/Pipelines
- `native/vulkan_draw.c`: Kommando-Wiedergabe, Vertex-Upload, CommandBuffer-Aufzeichnung, Present
- `native/vulkan_texture.c`: Bildtexturen und interleaved Draws
- `native/vulkan_post.c`: Bloom/Tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: Plattform-Einstiege, Rücklesen
- `native/readback_common.c`, `native/draw_state.c`
