> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · **Português** · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 Visão geral e arquitetura

## O que é o RTM

O RTM separa o papel de "diretor" do ManimCE do papel de "rasterizador" do Vulkan:

- **ManimCE** é dono do modelo de dados: `Mobject`, `Animation`, `Scene`, `Camera`, layout, cores, texto, gráficos.
- **RTM** é dono da timeline, da ordem de desenho, do upload nativo de vértices/texturas, da renderização Vulkan, da leitura de volta e da gravação.

Portanto `from real_time_manim import *` ainda entrega classes do ManimCE; o RTM aplica patches no namespace durante o import e conecta o renderizador nativo ao `MLWindow`.

```text
script do usuário
  └─ Scene / Mobject / Animation   (modelo de dados do ManimCE)
       └─ MLWindow                  (janela RTM + ligações nativas)
            ├─ sync / paint          (lado Python: ordem, projeção, comandos)
            └─ vulkan_core.dll/.dylib/.so (lado nativo: Vulkan)
```

## Componentes

| Camada | Onde | Responsabilidade |
| --- | --- | --- |
| Cena e timeline | `real_time_manim/timeline.py`, `frames.py` | agendamento de animações, endereçamento de quadros, `FrameServer` |
| Janela e desenho | `real_time_manim/window/` | `MLWindow`, `sync`, fila de desenho, gravação |
| Emissores | `real_time_manim/render/` | convertem formas/texto/imagens/malhas em comandos nativos |
| Camada nativa | `native/` | inicialização Vulkan, pipelines, construção de vértices, leitura de volta, post |
| Camada de plataforma | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## Cinco modos de execução

| Modo | Ponto de entrada | Características |
| --- | --- | --- |
| Janela ao vivo | `MLWindow.play(...)` | acompanha o relógio real, você vê o desenho acontecer |
| Quadro sob demanda | `FrameServer.render_frame(t)` | um `construct()`, depois O(1) |
| Gravação offline | `fast_record_scene` | janela oculta, leitura de volta por quadro → ffmpeg |
| Gravação ao vivo | `record_scene` | janela visível, a thread de render amostra os quadros |
| Gravação paralela | `jobs=N` | segmentos multiprocesso, união sem perdas no fim |

O `FramePreview` envolve a mesma grade de quadros numa interface interativa de slider/terminal para navegar.

## Escolhas de projeto

1. **Endereçamento de quadros primeiro**: a cena vira uma timeline, então qualquer `t` é avaliado direto, sem repassar do zero.
2. **Um único caminho de desenho**: ao vivo, stills, gravação e workers paralelos passam todos por `sync → paint → native`; preview e vídeo final não podem divergir.
3. **Uma janela por processo**: o estado Vulkan nativo é global ao processo (`g_inst` / `g_dev` / `g_swapchain`); multi-janela ainda não é suportado.
4. **Saída explícita**: o tamanho e a taxa são da API (`MLWindow(w, h, fps=)` ou `width=`/`height=`/`fps=` do gravador), com padrão 1920×1080@60; um par legal fora da matriz testada imprime um aviso.
5. **Compatibilidade com ManimCE**: `finish()`, `clean_up_from_scene()`, updaters e `z_index` seguem a semântica do CE o mais fielmente possível.

## Mapa do código

```text
real_time_manim/
  __init__.py          # remontagem do namespace, entradas RTM carregadas sob demanda
  record.py            # fast_record_scene / record_scene / agendamento paralelo
  frames.py            # FrameServer: constrói uma vez, renderiza qualquer quadro
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # preview interativo (slider / terminal)
  window/
    core.py            # ligações de DLL, publicação da câmera, sync
    paint.py           # por mobject → emissores Add* nativos
    paint_order.py     # ordem de desenho do CE e _PaintQueue
    play.py            # laço de play, renderização da timeline, camada estática
    fast_surface.py    # lote GPU de Surface densa + Rotate rígido rápido
    recording.py       # capturas, pipe do ffmpeg, ciclo de gravação
  render/              # emissão de forma/texto/imagem, sombreamento, caches
native/
  vulkan_init.c        # instância/dispositivo/swapchain/render pass/pipelines
  vulkan_draw.c        # repetição de comandos, upload de vértices, gravação do command buffer
  vulkan_texture.c     # pipeline de texturas de imagem e draws intercalados
  vulkan_post.c        # pós-processamento bloom/tonemapping
  platform.c/.m/.linux.c        # entradas de plataforma, pool de formas, leitura de volta
  readback_common.c    # anel readback compartilhado Windows/Linux
  draw_state.c         # filas de primitivas compartilhadas + envio rápido de runs
```

> O próximo capítulo começa pelo ciclo de vida da `Scene` e o `MLWindow`.
