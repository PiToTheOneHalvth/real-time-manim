# Folha de consulta da CLI do ManimCE (não suportada pelo RTM)

O RTM **não tem linha de comando**: ele não instala as flags da CLI do `manim`; o quadro é determinado por `MLWindow(w, h)` e a saída por `out_path` / `fps` de `fast_record_scene` / `record_scene`.

Esta página é o único lugar em toda a wiki que contém conteúdo do ManimCE; ela percorre item a item as flags de `manim [options] file.py [scene names ...]` e apresenta o equivalente no RTM — para o RTM todas as flags são uniformemente (inexistentes).

## Parâmetros

### Parâmetros principais de renderização (o RTM não tem CLI)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `-ql` | tier | — | qualidade baixa 854×480 @ 15 FPS. Equivalente no RTM: `MLWindow(856, 480, fps=15)` — 854 é ímpar, e o lado precisa ser par |
| `-qm` | tier | — | qualidade média 1280×720 @ 30 FPS. Equivalente no RTM: `MLWindow(1280, 720, fps=30)` |
| `-qh` | tier | default | qualidade alta 1920×1080 @ 60 FPS. É exatamente a saída padrão do RTM (com `MLWindow()` sem tamanho, ou `fast_record_scene` sem `width=`/`height=`/`fps=`) |
| `-qp` | tier | — | qualidade de produção 2560×1440 @ 60 FPS. Equivalente no RTM: `MLWindow(2560, 1440)` |
| `-qk` | tier | — | 4K 3840×2160 @ 60 FPS. Equivalente no RTM: `MLWindow(3840, 2160)` (é aceito; só 1080p60 é verificado byte a byte) |
| `-r, --resolution W,H` | `W,H` | de `manim.cfg` | resolução personalizada (`W;H`, `W,H`, `W-H` todos funcionam). Equivalente no RTM: `MLWindow(w, h)` ou `fast_record_scene(width=, height=)` |
| `--fps, --frame_rate F` | `float` | `60` | taxa de quadros personalizada. Equivalente no RTM: `fast_record_scene(fps=...)` (inteiro de 1 a 240) |
| `--format [png\|gif\|mp4\|webm\|mov]` | enum | `mp4` | formato de saída (`png` = apenas imagens). RTM: apenas mp4; para imagens quadro a quadro use `segment=(...)` |
| `-o, --output_file name` | `str` | nome automático | especifica o nome do arquivo de saída. Equivalente no RTM: `out_path="my_video.mp4"` |
| `--media_dir path` | path | `./media` | diretório raiz para todos os produtos como vídeo/LaTeX. Equivalente no RTM: `out_path` fornece o caminho do arquivo diretamente |
| `-s, --save_last_frame` | flag | off | renderiza e salva apenas o último quadro como PNG (sem vídeo). Equivalente no RTM: `segment=(n, n+1)` exporta BMP |
| `-n, --from_animation_number start[;end]` | `int` | `0` | inicia a renderização a partir do `start`-ésimo `play`; os separadores `;` `,` `-` todos funcionam (no shell `;` precisa de aspas, escreva `3;7` ou `3-7`). RTM: comente ou apague você mesmo os `win.play(...)` anteriores |
| `-a, --write_all` | flag | off | renderiza todas as cenas do script. RTM: chame-as uma a uma no script você mesmo |
| `--save_sections` | flag | off | salva cada seção como um vídeo separado via `next_section`. RTM: divida em várias cenas e grave-as separadamente |
| `--renderer [cairo\|opengl]` | enum | `cairo` | escolhe o renderizador. RTM: renderizador Vulkan próprio, sem escolha |
| `--disable_caching` | flag | off | desativa o cache parcial. RTM: não existe cache desde o início |
| `--flush_cache` | flag | off | apaga todos os filmes parciais em cache. RTM: o mesmo que acima |
| `--seed N` | `int` | não definido | semente aleatória. Equivalente no RTM: o parâmetro do construtor `Scene` `random_seed=...` |
| `-t, --transparent` | flag | off | fundo transparente (saída `.mov`/`.webm`). RTM: a saída é sempre opaca |
| `-g, --save_pngs` | flag | off | salva PNG quadro a quadro (**obsoleto**, use `--format png`). RTM: `segment=(...)` exporta BMP |
| `-i, --save_as_gif` | flag | off | salva GIF (**obsoleto**, use `--format gif`). RTM: sem saída GIF |
| `--dry_run` | flag | off | executa o pipeline sem gravar arquivos ou abrir uma janela. Equivalente no RTM: `count_only=True` (apenas conta quadros) |

### Flags globais / de saída / de usabilidade e subcomandos (o RTM não tem CLI)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `-c, --config_file path` | path | nenhum | especifica um arquivo de config (**nota**: não existe flag `-c` para a cor de fundo). RTM: não lê arquivos de config |
| `-v, --verbosity` | enum | `INFO` | nível de log `DEBUG/INFO/WARNING/ERROR/CRITICAL`. Equivalente no RTM: `verbose=...` |
| `--progress_bar` | enum | `display` | barra de progresso `display` / `leave` (mantém após a renderização) / `none` (não mostra). RTM: apenas imprime uma linha, `[FastRecord] Saved: ...` |
| `-p, --preview` | flag | off | abre com um player após a renderização (OpenGL é uma janela de pré-visualização ao vivo). Equivalente no RTM: `hidden=False` ou `record_scene` |
| `-f, --show_in_file_browser` | flag | off | mostra o arquivo de saída no gerenciador de arquivos |
| `--custom_folders` | flag | off | usa a estrutura de diretórios de `[custom_folders]` do arquivo de config |
| `--log_dir path` | path | — | diretório de logs. RTM: não grava arquivos de log |
| `--log_to_file` | flag | off | grava logs em um arquivo. RTM: o mesmo que acima |
| `--tex_template path` | path | modelo padrão | modelo LaTeX personalizado. O ponto de entrada do lado RTM é `config.tex_template` / `config.tex_template_file` (**realmente funciona**, medido em 2026-10-17, veja [03-Caminhos-e-Janelas](03-Caminhos-e-Janelas.md)), só que não há flag de linha de comando |
| `--notify_outdated_version / --silent` | flag | on | se deve notificar sobre uma nova versão |
| `--no_latex_cleanup` | flag | off | mantém os arquivos intermediários do LaTeX. O RTM não apaga `media/Tex` durante a gravação; use `clear_tex_cache()` para limpá-lo |
| `--enable_gui` | flag | off | painel GUI OpenGL |
| `--gui_location x,y` | `x,y` | `0,0` | posição do painel GUI |
| `--fullscreen` | flag | off | janela em tela cheia |
| `--force_window` | flag | off | força a abertura de uma janela. Equivalente no RTM: `hidden=False` |
| `--enable_wireframe` | flag | off | depuração de wireframe do OpenGL |
| `--jupyter` | flag | off | para a magia do Jupyter (não renderiza imediatamente) |
| `--preview_command command` | `str` | nenhum | comando de pré-visualização personalizado |

Outros subcomandos (todos sem suporte): **`manim cfg`** gerencia `manim.cfg` (`write`/`show`/`export -d directory`); **`manim init`** gera o esqueleto do projeto (`project`/`scene`); **`manim plugins -l`** lista plugins; **`manim checkhealth`** verifica a saúde da instalação.

> Nota: no RTM esta tabela não está "preenchida mas ineficaz" — em vez disso, **esses pontos de entrada simplesmente não existem** — o comando `manim` **está disponível apenas em um ambiente onde o ManimCE está instalado separadamente** (o próprio RTM não o fornece: `real_time_manim/manim/` tem `cli/` e `__main__.py` removidos, e `pyproject.toml` também não tem console script).
>
> Com apenas o RTM instalado você não consegue produzir o comando `manim`; após instalar o ManimCE separadamente ele ainda funcionará, exceto que o que é renderizado é a imagem do CE. Para renderizar com o RTM, escreva um script Python que chame `fast_record_scene` / `record_scene`; para comparar os dois lados, adapte uma amostra de `assets/RTM code/` ao ManimCE e renderize-a você mesmo.

### Comando manim <-> chamada RTM

Os dois exemplos abaixo traçam as correspondências mais usadas. As linhas de comando podem ser copiadas e coladas:

```bash
# ManimCE: renderização por linha de comando
manim -qh -o my_video --fps 60 scene.py Hello
```

```python
# RTM: chamada de função (mesmo efeito)
from real_time_manim.record import fast_record_scene
fast_record_scene(Hello, out_path="my_video.mp4", fps=60)
```

#### Exemplo: níveis de qualidade `-q`

Cinco níveis ao lado da saída padrão do RTM: o ManimCE escolhe de 854×480@15 a 4K@60; o RTM não tem níveis — tamanho e taxa vêm direto de `MLWindow(w, h, fps=)` (1920×1080@60 por padrão).

```python
from manim import (
    Scene, Text, VGroup,
    ORANGE, GREY_B, YELLOW, GREEN, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QualityTiersDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        rows = VGroup(
            Text("-ql    854x480 @ 15", font_size=32, color=GREY_B),
            Text("-qm    1280x720 @ 30", font_size=32, color=GREY_B),
            Text("-qh    1920x1080 @ 60", font_size=32, color=YELLOW),
            Text("-qp    2560x1440 @ 60", font_size=32, color=GREY_B),
            Text("-qk    3840x2160 @ 60", font_size=32, color=GREY_B),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   # dispõe os cinco níveis de qualidade de cima para baixo
        note = Text("RTM: no tiers - size and fps are explicit", font_size=34,
                    color=ORANGE).to_edge(DOWN, buff=0.7)   ##RTM não tem níveis: tamanho e fps explícitos
        self.add(rows)   # coloca os cinco níveis de qualidade na cena
        win.play(FadeIn(rows, shift=UP * 0.2), run_time=0.8)   # faz aparecer os cinco níveis de qualidade
        win.play(Write(note), run_time=0.7)   ##escrever a saída padrão do RTM
        win.play(Wait(0.5))   # espera 0.5 s
        win.close()   # fecha a janela do RTM
```

O que este código faz: ele dispõe os cinco níveis de qualidade `-ql` a `-qk` (resolução @ taxa de quadros) em uma coluna e os faz aparecer na tela, com `-qh` destacado em amarelo — esse é o nível padrão do ManimCE; por fim, escreve "RTM: no tiers - size and fps are explicit" na parte inferior da imagem.

Uma coisa basta lembrar deste vídeo: **o RTM não tem faixas** — tamanho e taxa vão direto em `MLWindow(w, h, fps=)` ou `fast_record_scene(width=, height=, fps=)` (para ver na prática, o exemplo `MLWindow` em [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/04-ManimCE-CLI-Cheat-Sheet-quality_tiers.mp4" controls width="560"></video>

> Nota: as faixas `-q` e o `--fps` não têm parâmetro correspondente no RTM — tamanho e taxa são **explícitos**: `MLWindow(w, h, fps=...)` ou `fast_record_scene(width=, height=, fps=)` entregam exatamente o que recebem (qualquer par de 320–7680 px, inteiro de 1 a 240 fps). Para uma pré-visualização rápida em baixa resolução, grave direto com `width=`/`height=` menores.

#### Exemplo: linha de comando <-> chamada RTM

Um comando do ManimCE e sua chamada equivalente no RTM lado a lado, em cima e embaixo: o clipe produzido é o mesmo, só que um ponto de entrada é a linha de comando e o outro é uma função.

```python
from manim import (
    Scene, Text, VGroup,
    ORANGE, GREY_B, YELLOW, GREEN, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CliEquivDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        cli = Text("manim -qh -o my_video --fps 60 scene.py Hello",
                   font_size=30, color=ORANGE).shift(UP * 1.2)   # a linha de comando do ManimCE
        same = Text("same output", font_size=26, color=GREY_B)   # a nota entre as duas linhas
        call = Text("fast_record_scene(Hello, out_path='my_video.mp4', fps=60)",
                    font_size=30, color=GREEN).shift(DOWN * 1.2)   # a chamada de função do RTM
        self.add(cli, same, call)   # coloca as três linhas de texto na cena
        win.play(FadeIn(cli, shift=UP * 0.2), run_time=0.6)   # primeiro a linha de comando
        win.play(FadeIn(same), run_time=0.4)   # depois a nota no meio
        win.play(FadeIn(call, shift=DOWN * 0.2), run_time=0.6)   # por fim a chamada RTM
        win.play(Wait(0.5))   # espera 0.5 s
        win.close()   # fecha a janela do RTM
```

O que este código faz: três linhas de texto aparecem em sequência — no topo está o comando completo do ManimCE `manim -qh -o my_video --fps 60 scene.py Hello`, a linha do meio "same output" diz que os dois produzem o mesmo clipe, e embaixo está a chamada equivalente no RTM `fast_record_scene(Hello, out_path='my_video.mp4', fps=60)`.

Mnemônico: `-o name` na linha de comando corresponde a `out_path`, `--fps` corresponde a `fps`, e os argumentos posicionais de nome de arquivo/nome de cena correspondem ao primeiro argumento da função.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/04-ManimCE-CLI-Cheat-Sheet-cli_equiv.mp4" controls width="560"></video>

> Nota: o segundo argumento de `fast_record_scene` é diretamente um **caminho de arquivo** (com `.mp4`), não o "nome sem extensão" da linha de comando; o argumento de cena pode ser uma classe, uma instância ou um callable sem argumentos (veja o exemplo `scene` em [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)).

**Resumo**: as flags de linha de comando do ManimCE não existem de forma alguma no RTM; o formato é dado pelo `MLWindow(w, h, fps=)` da cena (padrão 1080p60) ou pelos `width=`/`height=`/`fps=` do gravador, o caminho de saída e a taxa de quadros vêm de `out_path`/`fps`, e para ver o efeito use `hidden=False` ou `record_scene`.

Se você realmente quer rodar a linha de comando do ManimCE (digamos, só para obter um rascunho em baixa resolução), instale o ManimCE separadamente primeiro (`pip install "real-time-manim[test]"` ou `pip install manim`); depois disso o comando `manim` funciona normalmente — exceto que essa não é a imagem do RTM.

Os dois exemplos são idênticos pixel a pixel nos dois motores (120 quadros / 2,00 s, 126 quadros / 2,10 s).

---

Veja também: [01-Qualidade-e-Saída](01-Qualidade-e-Saída.md) | [03-Caminhos-e-Janelas](03-Caminhos-e-Janelas.md) | [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)
