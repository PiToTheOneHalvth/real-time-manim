> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · **Português** · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 Caches, desempenho e limites

## Camadas de cache

O desempenho do RTM vem de não refazer o mesmo trabalho a cada quadro. Os caches moram em vários níveis:

| Cache | Onde | Invalidado por |
| --- | --- | --- |
| compilação de texto/matemática | `media/Tex`, `media/texts` do manim | mudança de conteúdo / `clear_tex_cache()` |
| texturas de ImageMobject | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| emissão em lote | `_rtm_quad_run` / `_rtm_poly_run` | mudança de geometria, viewport ou cor |
| projeção de malha | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / mudança de viewport |
| camada estática | `MLWindow._static_layer` | mudança de câmera/fundo/updater |
| sombreamento de faces 3D | `mob._rtm_shade_cache` | mudança de geometria/cor/luz |

### Texto e matemática

- com o extra `[typst]` instalado, o `MathTex` usa o backend Typst em processo e não precisa de LaTeX;
- o resultado compilado cai no cache de media do manim;
- workers paralelos ganham diretórios media privativos, SVGs e temporários não se atropelam;
- `restore_tex_cache` / `save_tex_cache` transportam o cache de compilação entre máquinas.

### Imagens

O `send_image` só faz trabalho de verdade com as texturas que mudaram:

- imagens totalmente transparentes são puladas antes de qualquer trabalho de pixel, pelo alpha;
- imagens estáticas guardam em cache o buffer RGBA opaco, o digest e a cópia ctypes;
- `set_opacity` com alpha uniforme muda só a opacidade do quad, sem reescrever o alpha do pixel;
- máscaras por pixel continuam sendo reenviadas (quadros de câmera dependem dos contadores de revisão).

### Malhas

- o `append_indexed` projeta os vértices únicos uma vez;
- enquanto viewport e geometria não mudam, projeção, gathering e o buffer de índices são reutilizados;
- `mark_geometry_dirty()` é o gancho manual de invalidação.

### Camada estática

Raízes sem updaters podem ser assadas numa textura, e cada quadro passa a desenhar um único image quad. O preço são "pixels congelados" — qualquer updater, inclusive um que escreva em outros objetos, desliga a assadura.

## Modelo de desempenho

O custo de um quadro se reparte mais ou menos assim:

```text
CPU: percorrer unidades de desenho → projetar → preencher comandos/vértices nativos
GPU: upload → malha → painter → imagens → post
IO:  leitura de volta → ffmpeg (durante a gravação)
```

Algumas regras de bolso em 1080p:

- um `FrameServer.render_frame` vazio é de ordem de milissegundos;
- cenas carregadas de texto/curva são dominadas pelos emissores de CPU e pelas contagens de vértices;
- malha grande custa sobretudo projeção em Python + upload de vértice, não draw call;
- bloom/tonemapping é uma cópia de tela cheia mais um passe em meia resolução, uns 0.4 ms de GPU em 1080p;
- `jobs=N` não é linear: leitura de volta, codificação, banda de memória e partida de processo roem o ganho.

## Diagnóstico

`RTM_DIAGNOSTICS=1` imprime uma linha por play:

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

Significado:

- `static=on/off`: se a camada estática participou;
- `mesh=...v`: pico de vértices de malha deste play; de olho perto de 262k/524k;
- `tex_uploads`: uploads de textura de verdade;
- `post=on/off`: se o pós-processamento está ligado.

`RTM_AUTO_DEPTH_DEBUG=1` imprime raízes e contagens de vértices do caminho de profundidade automática.

## Restrições duras

- **Formato de saída**: padrão 1920×1080@60; qualquer lado par de 320–7680 px (área ≤ 33.2 Mpx) e qualquer fps inteiro de 1–240 são aceitos, com um aviso fora da matriz testada e `OutputFormatError` para valores absurdos.
- **Uma janela por processo**: o estado Vulkan nativo é global ao processo; gravação paralela usa múltiplos processos.
- **Sem ordenação de transparência por pixel nas malhas**: geometria translúcida coplanar se mistura na ordem de submissão.
- **Animações com estado**: `Rotate`, `SpeedModifier`, as que têm updaters e um `interpolate_mobject` sob medida que dependa de estado externo não garantem semântica de função pura para seek arbitrário.
- **macOS**: precisa do MoltenVK (`brew install molten-vk`); bloom, lit mesh e profundidade do painter estão verificados no macOS em 2.0.14; acelerações opcionais ausentes do dylib caem automaticamente em caminhos Python.
- **ffmpeg**: obrigatório no `PATH` para gravar.

## Gargalos comuns

| Sintoma | Causa provável | Remédio |
| --- | --- | --- |
| lento com muito texto | recompilar/reenviar glifos a cada quadro | use os caches, evite reconstruir `Text` por quadro |
| superfícies lentas | o painter submete face por face | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| contagem de quadros errada na gravação | estimar com `duration*fps` | use `Timeline.frame_times` |
| emenda visível entre blocos paralelos | quantização do quadro-I do H.264 | intermediário sem perdas, ou compare no mesmo keyframe |
| metade da tela faltando | contagem de vértices acima de `MAX_VERTICES` | parta a cena / reduza a subdivisão bezier |
| não abre no mac | sem MoltenVK | `brew install molten-vk` |

## Arquivos-chave

- `real_time_manim/render/image.py`: cache de textura de imagem
- `real_time_manim/window/core.py`: camada estática, submissão de malhas
- `real_time_manim/window/play.py`: preparo da camada estática, linha de diagnóstico
- `real_time_manim/render/util.py`: cache de sombreamento 3D
- `real_time_manim/util.py`: auxiliares do cache de texto

> As acelerações medidas por tipo de cena estão em [09 Desempenho por tipo de cena](PT-09-Performance).
