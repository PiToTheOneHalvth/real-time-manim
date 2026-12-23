> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · **Português** · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 A camada nativa de Vulkan

## Inicialização

O `Render_Init` (exportado como `Vulkan_InitEx` no Windows; Linux XCB/X11; MoltenVK no macOS) cria, na ordem:

```text
instância → superfície → dispositivo físico → dispositivo lógico
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → objetos de sincronização
  → buffers de vértices / malhas / texturas
```

Constantes-chave:

- formato da swapchain: `B8G8R8A8_UNORM`
- MSAA: 8× no Windows, 4× no macOS/MoltenVK (limite do Metal)
- profundidade: `D32_SFLOAT`
- saída: padrão 1920×1080@60fps (configurável via `MLWindow(w, h, fps=)`)

## Render pass

O pass da cena tem três attachments:

| # | Conteúdo | Observação |
| --- | --- | --- |
| 0 | cor MSAA | alvo de cor multiamostrado |
| 1 | alvo de resolve | resolvido na imagem da swapchain (`PRESENT_SRC`) |
| 2 | profundidade | teste de profundidade das malhas |

O pipeline painter nunca escreve profundidade; o de malha escreve. É isso que permite à ordem "malha primeiro, painter depois" manter ao mesmo tempo a semântica de cobertura do painter e a oclusão por pixel da malha.

## Cinco pipelines

| Pipeline | Layout de vértices | Profundidade | Para quê |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | teste, sem escrita | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | teste, sem escrita | ImageMobject, quadros de câmera |
| mesh | `x,y,z,r,g,b,a` (7) | teste + escrita | `MeshBatch` sem iluminação |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | teste + escrita | malhas com `lit=True` |
| post | triângulo de tela cheia | nenhuma | bloom/tonemapping |

O z do solid e do textured vem da profundidade da unidade de desenho Python; o z da malha é a profundidade de câmera normalizada; a lit mesh ainda leva normais e material.

## Gravar um quadro

```text
Render_DrawScene(...)         # depois que o Python submeteu seus comandos
  ├─ repete a lista CMD_*
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ sobe vértices solid / mesh / lit / image
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ adquire a imagem
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ malha / lit mesh (escrevem profundidade)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved (imagens inseridas no ponto de submissão)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (opcional)
       │    └─ cópia da leitura de volta (opcional)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

O `Render_DrawScene` só constrói vértices e comandos; o draw real de GPU acontece no `RecordCommandBuffer`. Por isso toda a geometria pode ser reunida primeiro e submetida de uma vez.

## Buffers de vértices e sincronização

- `g_vertices`: painter sólido, 7 floats/vértice.
- `g_mesh_vertices` / `g_mesh_lit_vertices`: malha, 7/10 floats/vértice.
- `g_tex_vertices`: imagens, 6 floats/vértice.
- Esses buffers host-visíveis são **compartilhados entre quadros**; antes de escrever, `Render_WaitAllInFlight()` espera todos os fences em voo para não sobrescrever o que a GPU do quadro anterior ainda está lendo.

O `MAX_VERTICES` é grande (4M), mas exceder ainda descarta vértices: cenas carregadas de texto/curva devem vigiar diagnósticos como o `RtmTest_VertexCount`.

## Por que as imagens são "intercaladas"

Painter e imagens são pipelines separados, mas a ordem de submissão precisa sobreviver. O `Tex_RecordInterleaved` registra quantos vértices solid vêm antes de cada quad de imagem:

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

Sem isso, uma imagem desenhada por último cobriria texto e formas submetidos depois dela.

## Pós-processamento (opcional)

O `Post_Record` roda depois do pass da cena e antes da leitura/apresentação:

1. copia a swapchain para uma textura amostrável;
2. extração de realces soft-knee em meia resolução;
3. desfoque gaussiano horizontal + vertical;
4. `scene + bloom * strength`, multiplicado pela exposição, com ACES/Reinhard opcional;
5. escreve de volta na swapchain.

De post desligado, nada é gravado aqui e a imagem fica idêntica à de um build sem a funcionalidade.

## Leitura de volta

Capturas e gravação compartilham um único caminho de leitura:

- `Vulkan_RequestReadback` marca o próximo quadro para cópia antes do present;
- `Platform_RecordReadbackCopy` (Windows) ou o caminho em duas etapas do MoltenVK copia a swapchain para um buffer staging host-visível;
- Windows e Linux compartilham `native/readback_common.c` (request + anel/slots de readback); macOS usa o caminho em duas etapas do MoltenVK;
- o `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` Python busca os pixels;
- o stride da linha pode vir com padding: a codificação e o PNG devem respeitar `row_bytes`.

A leitura acontece antes do present porque, depois, o presentation engine pode reutilizar a imagem.

## Diferenças no macOS

- o MoltenVK mapeia Vulkan sobre Metal;
- a swapchain é um drawable de `CAMetalLayer`, ilegível após o present — a leitura de volta precisa terminar no mesmo command buffer;
- MSAA limitado a 4×;
- `libMoltenVK` é necessário em runtime (`brew install molten-vk`).

## Arquivos-chave

- `native/vulkan_init.c`: instância/dispositivo/swapchain/render pass/pipelines
- `native/vulkan_draw.c`: repetição de comandos, upload de vértices, gravação do command buffer, present
- `native/vulkan_texture.c`: texturas de imagem e draws intercalados
- `native/vulkan_post.c`: bloom/tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: entradas de plataforma, leitura de volta
- `native/readback_common.c`, `native/draw_state.c`
