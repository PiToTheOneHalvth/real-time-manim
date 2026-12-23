# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <b>Português</b> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a></p>

Um **backend de renderização em tempo real para o [ManimCE](https://www.manim.community/)
acelerado por Vulkan**. O RTM conduz o próprio modelo `Mobject` / `Animation` do ManimCE por um
pipeline Vulkan nativo, então dá para acompanhar a mesma cena **ao vivo**, pular para qualquer
quadro instantaneamente e gravá-la em MP4 várias vezes mais rápido que o renderizador padrão.

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **Comece por aqui:** o [site do projeto](https://team-axioviva.github.io/real-time-manim_website/)
> para visão geral, demos e o grafo wiki interativo, e a
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki) para o passo a passo no
> nível do código.
> O manual completo em português está em [`RTM-Wiki/pt_BR/`](../RTM-Wiki/pt_BR/README.md).
>
> **Agentes de IA:** comece por [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md) — a API
> inteira condensada em uma referência fácil de grep, com [`gotchas.md`](../RTM-Wiki/agent/gotchas.md),
> [`patterns.md`](../RTM-Wiki/agent/patterns.md) e [`llms.txt`](../llms.txt).
> Vai fazer um filme? [`runbook.md`](../RTM-Wiki/agent/runbook.md) é o pipeline testado.
> Numa máquina nova, [`setup.md`](../RTM-Wiki/agent/setup.md) é a ordem de conferir
> (tela, GPU, ffmpeg, fontes) com um render de um segundo que prova os quatro.
> Usando o pacote instalado em vez de um clone? `python -m real_time_manim` imprime esse índice,
> `--full` o wiki inteiro num arquivo, `--path` o diretório que os guarda; no Python,
> `real_time_manim.agent_docs()` e `real_time_manim.llms()` acessam os mesmos arquivos.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## Instalação

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # opcional: backend Typst no próprio processo
```

A wheel inclui o binário da plataforma (`vulkan_core.dll` no Windows, `vulkan_core.dylib` no
Apple Silicon); não é preciso compilar nada.
Você precisa de uma GPU/driver compatíveis com Vulkan e `ffmpeg` no `PATH` para gravar. **macOS** também
requer MoltenVK em tempo de execução (`brew install molten-vk`); em Macs Intel você pode compilar
o dylib com `bash native/build_mac.sh`.

**Linux** conversa com o X11 via XCB, então um desktop XWayland também funciona. Ainda não há
wheel para Linux no PyPI; a distribuição fonte inclui um `vulkan_core.so` x86-64 pré-compilado,
então `pip install` funciona depois de instalar as bibliotecas de execução Cada GitHub Release também traz uma wheel Linux x86-64.

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # runtime (Debian/Ubuntu)
pip install real-time-manim
python -c "import real_time_manim"            # teste rápido

# opcional: recompilar para outra arquitetura ou a partir de um checkout fonte
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

Uma máquina **sem desktop** (servidor, contêiner, sessão SSH pura) não tem display e lança
`RuntimeError: no X11 display ...`. Para exportar quadros sem interface, rode sob Xvfb
(`Xvfb :99 & DISPLAY=:99 python scene.py`).

---

## Início rápido

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # 1920x1080@60 é o padrão; w, h, fps= escolhem outro
        win.scene = self              # obrigatório
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # obrigatório: grava o que ficou pendente e finaliza o codificador

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` também é um gerenciador de contexto: `with MLWindow(...) as win:` fecha a janela ao
sair do bloco.

> **Não é preciso instalar o ManimCE separadamente nem fazer `import manim`.** O RTM inclui o
> ManimCE **0.21.0** e reexporta todo o seu namespace. Importe `real_time_manim`, não `manim`, ou
> a identidade das classes se divide.

---

## Filme de referência

A referência da casa é um curta de 38.8 s em 1920×1080 @ 60 fps: imagem principal do plano
complexo → fatia 3D de quaternions torneada a partir do contorno → corte por hiperplano 4D →
cartão final. Sua estrutura, paleta e regras de ritmo estão nos documentos de agentes
[`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) e
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md). O RTM é uma biblioteca, não um host de
demos — o pacote não traz filmes de demonstração em `real_time_manim/`.

---

## Destaques

- **Janela em tempo real** — 1920×1080 @ 60 fps por padrão, sem etapa de exportação entre o código e a
  imagem.
- **Gravação rápida** — cerca de **1.9–2.8×** mais rápida que o ManimCE Cairo. As raízes
  estáticas são pré-renderizadas em uma textura por play e um `Wait` é codificado sem redesenhar a
  cena.
  Com os dois motores ajustados à sua melhor configuração (CE `max_inflight_encoders`, RTM `jobs`), as mesmas cargas chegam a **1.7–7.3×** num laptop de 16 núcleos — veja a tabela *Best of each* na página de desempenho.
- **Quadros em paralelo** — `jobs="auto"` divide uma cena longa entre workers;
  `prepare()` / `shared_prepare()` evitam repetir a preparação cara em cada worker.
- **Busca exata de quadros** — qualquer quadro de uma cena preparada em O(1), com `FrameServer` /
  `FramePreview`.
- **3D com teste de profundidade** — `MeshMobject` / `MeshBatch` / `MeshGroup` usam um buffer de
  profundidade da GPU, então superfícies que se cruzam ou se auto-ocultam são resolvidas pixel a
  pixel. Sombreado Manim pré-renderizado na CPU ou material iluminado nativo.
- **Pós-processamento** — bloom nativo opcional e tonemapping ACES/Reinhard.
- **ManimCE completo** — cenas existentes funcionam sem mudanças, incluindo código com
  `from manim import ...`.
- **Matemática sem LaTeX** — `MathTex` é roteado para um backend **Typst** no próprio processo
  (`RTM_TYPST=0` para desativar).

**Novidades em 2.0.14:** suporte a Linux — backend nativo X11/XCB, `native/build_linux.sh`, um
carregador para `vulkan_core.so` e um `RuntimeError` claro quando não há display. O tamanho da saída
e a taxa de quadros agora são configuráveis (padrão 1920×1080 @ 60 fps; valores fora da matriz
testada são aceitos com aviso), a renderização de texto/imagem e a rotação de `Surface` densas
ganharam caminhos rápidos de GPU, e o `FramePreview` usa uma barra monocromática de cantos retos
(modo slider ou input, controles quadrados, marca RTM branca transparente e rótulo permanente
`SAVE → <out_dir>`). Windows e macOS mantêm o comportamento anterior.

---

## 3D e pós-processamento

`MeshMobject` é um mobject real do Manim, então `shift`, `rotate` e `.animate` movem a malha:

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # iluminação estilo Manim
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- Malha estática: `win.set_mesh(MeshBatch.from_surface(surf))` depois de
  `surf.set_shade_in_3d(False)`. É um snapshot no espaço do mundo; não faça `add` da superfície.
- Material nativo: `MeshMobject.from_surface(surf, lit=True)` mais
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`.
  `shade=True` e `lit=True` são mutuamente exclusivos.
- Bloom/tonemap: `win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`;
  `set_post(False)` desativa e `RTM_POST=1` ativa em tudo.
- `from_surface()` só pré-renderiza quads opacos; a malha não ordena transparência por pixel.
  `MeshBatch.MAX_QUADS = 131072`, uma malha nativa por quadro.

---

## Três formas de saída

| saída | API | notas |
| --- | --- | --- |
| **Janela ao vivo** | `MLWindow` | renderiza e assiste em tempo real; sem arquivo |
| **MP4** | `fast_record_scene` / `record_scene` | oculto offline (mais rápido) ou visível em tempo real; `jobs=N` divide quadros |
| **Quadros PNG** | `FrameServer` / `FramePreview` | qualquer quadro em qualquer `t` em O(1), ou scrubbing da linha do tempo |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. Janela ao vivo
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4: oculto/offline (mais rápido), paralelo ou visível/tempo real
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. Quadros PNG: um, uma lista de tempos ou scrubbing interativo
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

Os gravadores aceitam uma subclasse / instância de `Scene` ou um callable sem argumentos e
retornam `{out_path, windows, files, with_audio}`. `jobs="auto"` só divide cenas importáveis de
janela única com pelo menos 480 quadros (8 s a 60 fps); coloque a parte custosa de preparação pura em `prepare()`
para que todos os workers a compartilhem.

### Opções do codificador

Ambos os gravadores aceitam os mesmos controles de codec; os padrões são o comando com que cada clipe
publicado foi gravado (x264 `-crf 18 -preset fast`), então uma chamada sem argumentos é idêntica byte
a byte à anterior.

| argumento | ambiente | padrão | |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | qualquer codificador H.264 do ffmpeg: `h264_vaapi`, `h264_nvenc`, `h264_qsv`, `h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | qualidade 0–51 (CRF do x264 / CQ do NVENC / QP do VAAPI); no hardware substitui o bitrate |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | preset de velocidade x264 / NVENC |
| `bitrate` | `RTM_VIDEO_BITRATE` | `12M` no hardware | controle por taxa em vez de um número de qualidade |
| `threads` | — | padrão do codificador | limita o pool de threads do codificador |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | primeiro `/dev/dri/renderD*` | nó de render para `*_vaapi` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # codificação hardware no Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

Numa iGPU Intel Arc a 1080p60 com todo quadro mudando, `h264_vaapi` codifica um quadro em **5.3 ms**
contra os **14.2 ms** do x264 em qualidade comparável, com 6× menos CPU. Uma cena costuma ser limitada
pelo render, então o caminho de hardware compra principalmente folga de CPU (e núcleos para `jobs=N`);
o padrão continua x264. VAAPI precisa do driver iHD da Intel (`intel-media-driver`); um codificador
indisponível mostra o erro do próprio ffmpeg em vez de cair silenciosamente para outro.

No **macOS** o fast record usa VideoToolbox por padrão em vez do pipe do ffmpeg: o quadro é codificado
pelo mecanismo de mídia (sem leitura de 1080p, sem pipe) e gravações ocultas também pulam o present da
janela (`RTM_NO_PRESENT`). Medições no M4: texto 10 / estático 8 ms/quadro contra 10 / 8 do CE, com
saída determinística. `RTM_MAC_VT=0` força o pipe x264 (onde as opções acima valem); `RTM_VT_BITRATE`
(inteiro em bits/s, padrão `12000000`, ou seja 12 Mbit/s) define o alvo do mecanismo de mídia. Um build
sem `Vulkan_VTStart` volta ao pipe automaticamente.

### Seleção de GPU

O RTM prefere uma **GPU discreta** e imprime a placa usada
(`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`), então uma máquina
híbrida não grava mais por acidente na GPU integrada. Escolha outra com `device=` em `MLWindow`,
`fast_record_scene`, `record_scene` ou `FrameServer`, ou com `RTM_VULKAN_DEVICE`: um índice (`0`), um
tipo (`"discrete"` / `"integrated"`) ou parte do nome (`"5080"`). Uma especificação que não casa com
nada lista os dispositivos e falha em vez de usar outra placa em silêncio.

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # pelo nome
MLWindow(1920, 1080, device=0)                          # pelo índice
record_scene(MyScene, "live.mp4", device="discrete")    # pelo tipo
```

---

## Restrições

- A saída é **1920×1080 @ 60 fps por padrão** e é configurável: `MLWindow(w, h, fps=...)`,
  `fast_record_scene(..., width=, height=, fps=)`, `RTM_RESOLUTION=WxH`, `RTM_FPS=N`. Qualquer lado par
  de 320–7680 px (área ≤ 33.2 Mpx) e qualquer inteiro 1–240 fps são aceitos; uma combinação legal fora da
  matriz imprime um aviso, e um valor absurdo lança `OutputFormatError`. Fora de 16:9, `config.frame_width`
  segue a proporção dos pixels (`8 * w / h`).
- **Uma janela por processo**; `win.scene = self` e `win.close()` são obrigatórios (`atexit` é
  apenas um fallback de emergência e não consegue relatar erros do codificador).
- Não há CLI `manim` — o RTM é uma biblioteca: `MLWindow`, os gravadores, `FrameServer`,
  `FramePreview`, `Timeline`.

---

## Contato

Relatos de bugs e pedidos de recursos: [abra um issue](https://github.com/Team-Axioviva/real-time-manim/issues).
E-mail: **axioviva@gmail.com**.

---

## Licença

[MIT](../LICENSE). ManimCE, Vulkan e Typst pertencem aos seus respectivos projetos.

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
