# Caminhos e Janelas

Em `config`, as chaves que governam o **caminho de saída** (o conjunto de templates de diretório em torno de `media_dir`) e a **janela** (posição/tamanho/tela cheia da janela de pré-visualização OpenGL) **não estão conectadas de forma alguma ao caminho do clipe final** no RTM: a saída do RTM é exatamente o caminho de arquivo que você fornece (`out_path`), e a janela é governada por `MLWindow(w, h, hidden)`.

**Exceção**: `tex_dir` / `text_dir` / `assets_dir` ainda têm efeito para **produtos intermediários** (o diretório de compilação LaTeX/Typst, o svg do `Text`, o diretório de busca de imagens/áudio), e `tex_template` / `tex_template_file` realmente têm efeito (medido em 2026-10-17, veja a tabela abaixo).

Tudo o que você quer pode ser feito, só o ponto de entrada mudou — para a correspondência veja o exemplo no final desta página, e para os detalhes dos parâmetros veja [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md).

## Parâmetros

### Chaves de caminho de saída do `config` (folha de referência C; o clipe final não está conectado, produtos intermediários veem `tex_dir` / `text_dir` / `assets_dir`)

**O que faz**: no ManimCE este conjunto de chaves monta templates de diretório como `media/videos/...` e `media/Tex`; o **clipe final** do RTM não passa por esse template — o produto é um único arquivo, `out_path` (mais um diretório `media/` temporário do manim que é limpo automaticamente após a gravação).

Mas o pipeline de LaTeX / Text / imagens do próprio manim continua rodando, e as chaves de diretório que ele lê ainda têm efeito.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | clipe final não conectado: o template do diretório raiz de saída é inútil, o RTM recebe o caminho de arquivo `out_path` diretamente. Mas `tex_dir` / `text_dir` usam seus subdiretórios como padrão, então alterá-lo também move os produtos intermediários de LaTeX / Text; note também que o helper de limpeza `util.clear_media()` apaga apenas `<cwd>/media` (`real_time_manim/util.py:144-166`) e **não segue** `config.media_dir` |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | não conectado: o mesmo que acima |
| `sections_dir` | `str` | `{video_dir}/sections` | não conectado: para saída em seções, divida em cenas e grave-as separadamente |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | não conectado |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | não conectado: o RTM não tem cache parcial e não vai gerar partial movies |
| `tex_dir` | `str` | `{media_dir}/Tex` | **tem efeito para produtos intermediários**: o diretório de compilação LaTeX/Typst é exatamente `config.get_dir("tex_dir")` (`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`); alterá-lo move os arquivos intermediários `.tex`/`.svg` (medido em 2026-10-17: após defini-lo para um diretório temporário, os `.tex`/`.svg` de `Tex('a + b')` realmente foram para lá); **o que não está conectado é apenas o caminho de saída do clipe final** (o RTM usa somente `out_path`). Por padrão fica em `media/`; o `cleanup` do gravador nunca o remove (use `clear_tex_cache()` para apagar o cache LaTeX) |
| `text_dir` | `str` | `{media_dir}/texts` | **tem efeito para produtos intermediários**: o diretório de cache svg do `Text` é exatamente `config.get_dir("text_dir")` (`manim/mobject/text/text_mobject.py:841,1388`; medido em 2026-10-17, `Text('hello rtm')` foi para o diretório alterado), o mesmo que acima |
| `log_dir` | `str` | `{media_dir}/logs` | não conectado: o RTM não grava arquivos de log, a saída vai para o terminal |
| `assets_dir` | `str` | `./` | **tem efeito para o diretório de busca**: `get_full_raster_image_path` / `get_full_svg_image_path` (`manim/utils/images.py:27-38`, áudio em `manim/utils/sounds.py:24` da mesma forma) tratam `config.get_dir("assets_dir")` como um dos diretórios de busca padrão — primeiro ele tenta o caminho relativo que você fornece como está, depois tenta um arquivo de mesmo nome em `assets_dir` (medido em 2026-10-17: após alterá-lo, um png de mesmo nome no novo diretório pôde ser encontrado por `ImageMobject`). **O que não está conectado é apenas o caminho de saída do clipe final** |
| `input_file` | `str \| Path` | — | não conectado: o RTM não tem o conceito de "o script sendo renderizado" |
| `scene_names` | `list[str]` | `[]` | não conectado: qual cena renderizar = qual `fast_record_scene` você chama no seu próprio script |
| `custom_folders` | `str` | `False` | não conectado (a estrutura de diretórios personalizada falha junto com `media_dir`) |
| `tex_template` | `TexTemplate` | template padrão | **realmente tem efeito**: `config.tex_template` é um objeto `TexTemplate` de verdade (medido em 2026-10-17, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), e o RTM passa pelo pipeline LaTeX do próprio manim (`manim/utils/tex_file_writing.py:56-57,98-99` lê `config["tex_template"]` diretamente) — medido: após adicionar uma linha de comentário personalizada ao template, o `.tex` escrito carrega essa linha |
| `tex_template_file` | `Path` | `""` | **realmente tem efeito**: o getter de `tex_template` faz `TexTemplate.from_file(...)` quando esta chave não está vazia (`manim/_config/utils.py:1811-1820`); defini-la equivale a substituir o template inteiro |
| `plugins` | `list[str]` | `[]` | não conectado: plugins são carregados pela linha de comando do manim, e o RTM não passa pela linha de comando |
| `log_to_file` | `bool` | `False` | não conectado |
| `ffmpeg_loglevel` | `str` | `ERROR` | não conectado: o RTM inicia o ffmpeg por conta própria (stderr é descartado diretamente), esta chave não consegue alcançá-lo |
| `notify_outdated_version` | `bool` | `True` | não conectado |
| `no_latex_cleanup` | `bool` | `False` | não conectado: o `cleanup` do RTM remove apenas a saída transitória desta execução, nunca `media/Tex`; use `clear_tex_cache()` para remover os intermediários de LaTeX |
| `preview_command` | `str` | `""` | não conectado: após renderizar, abra seu próprio player para assistir |

> Nota:
>
> - A armadilha mais comum: "organizar" o arquivo de saída no template de `media_dir` e depois procurar em `media/videos/xxx/1080p60/` — o RTM simplesmente não vai gerar esse caminho; o arquivo fica exatamente onde o seu `out_path` diz (subdiretórios inexistentes são criados automaticamente).
> - O `cleanup` do RTM remove apenas a saída transitória desta execução; os caches compartilhados `media/Tex` e `media/texts` permanecem no lugar.

### Chaves de janela do `config` (folha de referência D, todas não conectadas)

**O que faz**: no ManimCE este conjunto de chaves configura a janela de pré-visualização OpenGL (posição, tamanho, tela cheia, chaves de depuração); a janela do RTM é criada por `MLWindow(w, h, hidden, fps=)`, e o tamanho e a taxa de quadros são os que você dá ali (padrão 1920×1080@60, qualquer lado par de 320–7680 px, inteiro de 1 a 240 fps); estas chaves em si não estão conectadas.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | não conectado (o painel de controle DearPyGUI; o RTM não o tem) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | não conectado |
| `fullscreen` | `bool` | `False` | não conectado: a saída gravada é sempre um quadro 1920×1080, independentemente de a janela estar em tela cheia |
| `window_position` | `str` | `UR` | não conectado: o RTM não gerencia a posição da janela (a posição do popup segue o sistema) |
| `window_size` | `str \| tuple` | `default` | não conectado: o tamanho da janela = os dois parâmetros de `MLWindow(w, h)` (padrão 1920×1080, qualquer par de 320–7680) |
| `window_monitor` | `int` | `0` | não conectado (em qual monitor renderizar) |
| `force_window` | `bool` | `False` | não conectado: para abrir uma janela use `fast_record_scene(hidden=False)` ou `record_scene` |
| `enable_wireframe` | `bool` | `False` | não conectado (depuração wireframe) |
| `use_projection_fill_shaders` | `bool` | `False` | não conectado (chave de compatibilidade de shaders OpenGL; o RTM usa seu próprio pipeline de renderização) |
| `use_projection_stroke_shaders` | `bool` | `False` | não conectado (o mesmo que acima) |
| `media_embed` | `bool \| None` | `False` | não conectado (vídeo embutido no Jupyter) |
| `media_width` | `str` | `60%` | não conectado (o mesmo que acima) |

> Nota: `hidden` é a única chave de visibilidade de uma janela RTM (um parâmetro do construtor ou `fast_record_scene(hidden=...)`); ela afeta apenas se uma janela aparece no **seu desktop** — o conteúdo do vídeo gravado é exatamente o mesmo — há uma comparação de clipes sobre isso, veja o exemplo de `MLWindow` em [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md).

### Correspondência do lado do RTM: caminhos vão para `out_path`, janelas vão para `MLWindow`

| O que você quer fazer | Use no RTM | Veja |
| --- | --- | --- |
| Especificar o arquivo de saída | `fast_record_scene(..., out_path="my.mp4")` | o exemplo de `out_path` em [05](05-Opções-de-Gravação-e-Janela-do-RTM.md) |
| Saída para um subdiretório | `out_path="clips/my.mp4"` (diretório criado automaticamente) | o mesmo que acima |
| Tamanho da janela | `MLWindow(w, h)` (padrão 1920×1080, qualquer par de 320–7680) | o exemplo de `MLWindow` em [05](05-Opções-de-Gravação-e-Janela-do-RTM.md) |
| Visibilidade da janela | `fast_record_scene(..., hidden=...)` | o mesmo que acima |
| Assistir enquanto renderiza / gravação ao vivo | `record_scene(...)` | o exemplo de `record_scene` em [05](05-Opções-de-Gravação-e-Janela-do-RTM.md) |
| Manter o diretório temporário do manim | `fast_record_scene(..., cleanup=False)` | [05](05-Opções-de-Gravação-e-Janela-do-RTM.md) |

#### Exemplo: correspondência config -> RTM

Este exemplo não demonstra um único parâmetro; em vez disso, ele anima na tela a relação de "quem manda" das duas tabelas acima: uma linha para a chave de `config`, uma linha para o ponto de entrada real do RTM.

```python
from real_time_manim import Scene, Text, MathTex, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, RIGHT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

def arrow_row(left, right, font_size=30, color=GREY_B):
    # left/right stay in Text's code font; the arrow uses MathTex(r"\to"), auto-routed to Typst (no LaTeX needed)
    return VGroup(
        Text(left, font_size=font_size, color=color),
        MathTex(r"\to", font_size=font_size, color=color),
        Text(right, font_size=font_size, color=color),
    ).arrange(RIGHT, buff=0.35)


class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = arrow_row("config", "RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            arrow_row("media_dir / video_dir", "out_path = my.mp4"),
            arrow_row("window_size / window_position", "MLWindow(w, h)"),
            arrow_row("fullscreen / force_window", "hidden"),
            arrow_row("preview", "hidden=False"),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)   # posiciona as quatro linhas
        self.add(title)   # coloca o título na cena
        win.play(Write(title), run_time=1.3)   # escreve o título
        for row in rows:   # traz as linhas de correspondência para a tela uma a uma
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.9)   # faz o fade in de uma linha
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro escreve o título "config → RTM", depois faz aparecer com fade in as quatro linhas de correspondência, uma a uma (o texto à esquerda/direita mantém a fonte de código de `Text`, e a seta central usa `MathTex(r"\to")`, que o RTM encaminha automaticamente para seu Typst integrado, sem precisar instalar LaTeX):

- templates de diretório se tornam `out_path`;
- tamanho/posição da janela se tornam `MLWindow(w, h)`;
- tela cheia/forçar abertura de janela se tornam `hidden`;
- pré-visualização após renderizar se torna `hidden=False`.

Por fim ele aguarda 0,5 s e para. O vídeo é uma versão condensada desta página: as chaves de `config` à esquerda não estão conectadas, e o lado direito é o ponto de entrada real do RTM.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> Nota: quando você não se lembrar da correspondência, uma frase basta — "caminho = `out_path`, janela = `MLWindow`, trate o resto das chaves de config como inexistentes".
>
> O `cleanup` do RTM remove apenas a saída transitória desta execução; `media/Tex` e `media/texts` sobrevivem, então os caches continuam funcionando entre renderizações.

toda chave de `config` desta página não tem efeito na tela, e a única coisa que produz um clipe é esta animação de correspondência (versão RTM de 6,5 s; as setas usam composição matemática Typst, enquanto o vídeo de referência CE ainda mostra as antigas setas de texto `->`).

---

Veja também: [01-Qualidade-e-Saída](01-Qualidade-e-Saída.md) | [02-Quadro-e-coordenadas](02-Quadro-e-coordenadas.md) | [04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM](04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md) | [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)
