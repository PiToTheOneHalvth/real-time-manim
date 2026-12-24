# Métodos de gravação

real-time-manim **não tem linha de comando** — você renderiza a partir de chamadas de funções Python. Os três métodos correspondem a três respostas diferentes para "o que você vai ver":

| Método | O que você vê | Saída | Exato por quadro? | Use para |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | Nada aparece; o progresso é impresso no console | mp4 | Sim | Renderização em lote, o padrão do dia a dia |
| `record_scene` | Uma janela aparece e reproduz a animação de verdade | mp4 | Não (tempo real) | Renderizar enquanto as pessoas assistem |
| `FramePreview` | Uma janela estática + uma barra de controle; navegue quadro a quadro | Nenhuma (pode salvar PNGs) | Sim | Ajustar animações, encontrar um quadro |

Detalhes abaixo.

## 1. `fast_record_scene` — gravação rápida offline (sem janela)

A janela **nunca aparece**; o RTM lê o framebuffer do Vulkan quadro a quadro em segundo plano e o envia diretamente para o ffmpeg. Este é o caminho mais rápido e é exato por quadro. Use-o para renderização em lote e saída por script.

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena à janela
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # faz um círculo aparecer em 1.0 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # move o círculo para a direita
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela

fast_record_scene(Demo, "demo.mp4")# exporta para demo.mp4 no diretório do projeto
```

**O que você vai ver**: nada na tela; o console imprime, em ordem:

```
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

A primeira linha é o pipeline de gravação: 1920×1080 é o tamanho pedido pelo `MLWindow` da cena (e também o padrão). **No macOS este caminho usa VideoToolbox por padrão** (o log é `[FastRecord] VideoToolbox: ...`, sem passar pelo ffmpeg); só com `RTM_MAC_VT=0` ele volta ao pipeline x264 acima (o log volta a ser `[FastRecord] Pipe: ...`).

`150 frames` = uma animação de 2,5 segundos × 60 fps — **cada quadro é gravado no disco exatamente**, correspondendo estritamente às durações das chamadas `win.play`.

Parâmetros comuns: `out_path` (o padrão é `~/Downloads/output.mp4` se omitido), `hidden=False` (**faz a janela aparecer durante a renderização e ainda assim mantém a exatidão por quadro** — use quando quiser assistir e ainda precisar de um vídeo exato), `fps=` (qualquer inteiro de 1 a 240). Todos os parâmetros: [Opções de gravação e janela do RTM](../01-Cenas-e-Câmeras/Configuração/05-Opções-de-Gravação-e-Janela-do-RTM.md).

## 2. `record_scene` — gravação ao vivo e visível (você vê a janela)

A janela **realmente aparece** e a animação é reproduzida em tempo real, enquanto uma thread em segundo plano captura quadros pelo relógio de parede e compõe um mp4. Use quando quiser renderizar e mostrar às pessoas ao mesmo tempo.

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena à janela
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # faz um círculo aparecer em 1.0 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # move o círculo para a direita
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela

record_scene(Demo, "demo_live.mp4")# abre a janela e reproduz ao vivo, gravando em demo_live.mp4
```

**O que você vai ver**: uma janela real aparece e reproduz a animação até o fim (`[Record] Recording to ... at 60 fps` no início, `[Record] Captured N frames in X.Xs ... encoding ...` ao terminar). A duração do mp4 gravado corresponde à reprodução real.

> Nota: `record_scene` captura **quadro a quadro** — a thread de renderização lê o framebuffer uma vez por quadro desenhado e o envia direto ao codificador, então a contagem coincide com a renderização offline (medido nesta máquina: 150 quadros / 2,50 s, o mesmo comprimento do clipe offline acima). Precisa de uma janela visível e reproduz em tempo real; para saída exata por quadro e sem cabeça, use `fast_record_scene`.

## 3. `FramePreview` — pré-visualização de quadros (navegação, sem vídeo)

Abre uma **janela estática + uma barra de controle** que não reproduz nada por padrão. Arraste o slider (ou mude para o modo de entrada, digite um número de quadro/tempo, ou digite no terminal) e aquele quadro **aparece imediatamente** na janela — sem reproduzir do quadro 0, sem pré-renderizar o vídeo inteiro.

Pegue o arquivo da seção 1, substitua a última linha `fast_record_scene(Demo, "demo.mp4")` pelo trecho abaixo (deixe a cena `Demo` como está) e adicione um import no topo do arquivo:

```python
from real_time_manim import FramePreview   # adicione no topo do arquivo

FramePreview(Demo).run()   # abre a janela de pré-visualização de quadros (padrão: slider)
```

**O que você vai ver**: uma janela de vídeo com uma barra de controle monocromática de 64 px com bordas retas encaixada logo abaixo dela (marca RTM branco-transparente, marcador quadrado, SAVE PNG branco, QUIT escuro), e sua linha inferior mostra `Frame 0 / 150  ·  t = 0.000 s` ao vivo, além do destino do PNG `SAVE → <out_dir>` à direita. Arraste o marcador para amostrar qualquer quadro; o modo slider também aceita o teclado (`←/→` passo, `Space` reproduzir, `S` salvar PNG, `Q` sair). No modo de caixa de texto (`controls="input"`, uma caixa de texto + Jump / Save PNG / Quit) dá para digitar:

| Entrada | Significado |
| --- | --- |
| `120` / `120f` | salta para o quadro 120 |
| `1.5` / `1.5s` | salta para 1,5 segundos |
| `+10` / `-1` | avança/retrocede N quadros a partir do quadro atual |
| `s` | salva o quadro atual como PNG (diretório padrão `frames/`) |
| `p` | reproduz a partir do quadro atual (qualquer entrada interrompe) |
| `q` | sai |

Modo de caixa de entrada: `FramePreview(Demo, controls="input").run()`.

A barra de controle é uma janela nativa no Windows / macOS e **também existe no Linux**: uma janela X11 redimensionável (desenhada com o pyglet + Pillow que já vêm no pacote), e um gerenciador de janelas com mosaico consegue encaixá-la no layout em vez de cobrir outras janelas; sem sessão GL/X11, ou com `--no-bar`, ela cai automaticamente na entrada pelo terminal.

Também dá para abrir sem escrever script (`Hello` é a classe de cena em `my_scene.py`):

```bash
python -m real_time_manim.preview my_scene:Hello            #começa no quadro 0
python -m real_time_manim.preview my_scene:Hello --at 300   #para direto no quadro 300
python -m real_time_manim.preview my_scene:Hello --controls input --pos 40,40
```

`--out DIR` é o diretório onde o `s` salva PNGs (padrão `frames/`), `--fps` decide como número de quadro e segundos se convertem, `--quiet` imprime menos.

Para capturar e salvar um quadro específico diretamente de um script (sem barra de controle), conecte o `FrameServer` por trás dele à cena `Demo` da seção 1 (novamente, adicione o import no topo do arquivo):

```python
from real_time_manim import FrameServer   # adicione no topo do arquivo

fs = FrameServer(Demo)            # executa construct() uma vez, sem desenhar nada
fs.save_frame(1.5, "frame_1.5.png")# salva o quadro em 1.5 segundos como PNG (~10 ms, qualquer quadro é igualmente rápido)
fs.close()
```

---

**Resumo**: para saída do dia a dia, use `fast_record_scene`; para mostrar às pessoas a renderização acontecendo, use `record_scene` (ou `fast_record_scene(hidden=False)` — uma janela aparece mas o resultado continua exato por quadro); para ajustar animações e encontrar um quadro, use `FramePreview` / `FrameServer`.

Veja também: [Instalação](01-Instalação.md) · [Opções de gravação e janela do RTM](../01-Cenas-e-Câmeras/Configuração/05-Opções-de-Gravação-e-Janela-do-RTM.md)
