# Qualidade e Saída

O conjunto de chaves no `config` do manim que governam "qualidade e saída" — resolução, taxa de quadros, formato, nome do arquivo de saída, ... — está **em grande parte não conectado** no RTM: o RTM não passa pelo renderizador do manim, e o formato de saída é dado em Python — quem manda é o `MLWindow(w, h, fps=)` da cena (padrão 1920×1080@60), os `width=`/`height=`/`fps=` do gravador podem sobrescrevê-lo, e `RTM_RESOLUTION`/`RTM_FPS` definem um padrão para o shell; o nome do arquivo de saída vem do `out_path` da função de gravação.

Apenas uma chave em toda esta página está de fato conectada: `background_color` (cor de fundo); mude-a e o efeito é imediato — há um clipe abaixo. Há duas outras exceções: `seed` tem efeito indireto, e `renderer` é, na verdade, algo que você não deve preencher.

## Parâmetros

### chaves de qualidade e saída do `config` (a maioria não está conectada; `seed` / `renderer` veja a tabela)

**O que faz**: no ManimCE este conjunto de chaves controla resolução, taxa de quadros, formato de saída, nome do arquivo etc.; o RTM não lê o caminho de qualidade e saída de forma alguma (escrevê-las em um script não tem efeito na tela). Há apenas duas exceções: `seed` fixa indiretamente os números aleatórios via `Scene.__init__`, e `renderer` é lido pelo ManimCE empacotado (portanto não o preencha).

A tabela abaixo marca, item por item, o status de conexão do RTM e "quem está no comando disto".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | não conectada: a largura de saída é decidida por `MLWindow(w, h)` (qualquer par de 320–7680 px) |
| `pixel_height` | `int` | `1080` | não conectada: a altura de saída, idem acima |
| `quality` | `str \| None` | `high_quality` | não conectada: você **pode preencher** `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality`, mas o RTM não muda parâmetros por faixa, então o que você preencher não altera a imagem (tamanho e taxa vêm de `MLWindow(w, h, fps=)`) |
| `frame_rate` | `float` | `60` | não conectada: a taxa de quadros vem de `fast_record_scene(fps=...)` ou de `MLWindow(..., fps=)` (inteiro de 1 a 240) |
| `format` | `str \| None` | `mp4` | não conectada: você **pode preencher** `png` / `gif` / `mp4` / `webm` / `mov`, mas o RTM só produz `mp4`; para obter uma imagem por quadro use `segment=(...)` para exportar BMP |
| `output_file` | `str` | `""` | não conectada: o nome do arquivo de saída é dado por `fast_record_scene(out_path=...)` |
| `background_color` | `ManimColor` | `BLACK` | **conectada**: a única chave que funciona, veja a seção abaixo |
| `background_opacity` | `float` | `1` | não conectada: você **pode preencher** 0–1, mas a cor de limpeza que o RTM envia tem apenas RGB, então a saída é sempre opaca |
| `transparent` | `bool` | `False` | não conectada: o RTM não produz fundo transparente (preencher a linha acima com 0 também não ajuda) |
| `save_last_frame` | `bool` | `False` | não conectada: se você quer apenas um quadro, use `segment=(n, n+1)` para exportar BMP |
| `write_to_movie` | `bool` | `True` | não conectada: se você não quer gravar um arquivo, use `count_only=True` (apenas conta quadros, não grava nada) |
| `write_all` | `bool` | `False` | não conectada: o RTM não tem o conceito de "renderizar cada cena do arquivo"; para renderizar uma cena dada basta chamá-la uma a uma no seu próprio script |
| `save_sections` | `bool` | `False` | não conectada: se você quer saída em seções, divida em várias cenas e grave-as separadamente |
| `zero_pad` | `int` | `4` | não conectada (número de dígitos de preenchimento com zeros para o índice PNG; o RTM não produz sequência PNG) |
| `movie_file_extension` | `str` | `.mp4` | não conectada: sempre `.mp4` |
| `from_animation_number` | `int` | `0` | não conectada: para começar a renderizar a partir da N-ésima animação, comente as chamadas `win.play(...)` anteriores a ela |
| `upto_animation_number` | `int` | `-1` | não conectada: o mesmo que acima — para renderizar até um ponto, apague as chamadas `win.play(...)` posteriores a ele |
| `preview` | `bool` | `False` | não conectada: para assistir enquanto renderiza, use `fast_record_scene(hidden=False)` ou `record_scene` |
| `show_in_file_browser` | `bool` | `False` | não conectada |
| `verbosity` | `str` | `INFO` | não conectada: você **pode preencher** `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`, mas quanto o RTM registra é governado por `fast_record_scene(verbose=...)` |
| `progress_bar` | `str` | `display` | não conectada: você **pode preencher** `display`/`leave`/`none`, mas o RTM imprime apenas uma linha, `[FastRecord] Saved: ...` |
| `disable_caching` | `bool` | `False` | não conectada: o RTM não tem cache parcial de filme, toda execução é uma renderização completa |
| `flush_cache` | `bool` | `False` | não conectada (não há cache para limpar) |
| `max_files_cached` | `int` | `100` | não conectada (o mesmo que acima) |
| `disable_caching_warning` | `bool` | `False` | não conectada |
| `seed` | `int \| None` | `None` | **tem efeito indireto**: o valor padrão de `random_seed` de `Scene.__init__` é `config.seed` (obtido dele quando não passado explicitamente, depois `random.seed(...)` / `np.random.seed(...)`, `manim/scene/scene.py:180,223-224`) — `config.seed = 42` da mesma forma fixa os números aleatórios. Para fixar os números aleatórios, ainda se recomenda passar `random_seed=...` explicitamente (veja [Cenas Especiais / 01-MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md)) |
| `renderer` | `RendererType` | `cairo` | **não preencher**: o renderizador do RTM é realmente Vulkan e não mudará para OpenGL por causa disso, **mas muito do código empacotado do ManimCE o lê** (`Scene.__init__` escolhendo renderer/`mouse_point`, seleção de classe `VMobject`, etc.); preencher `opengl` altera ou até quebra o comportamento, então de modo algum é "sem efeito algum" |
| `dry_run` | `bool` | `False` | não conectada: executar o pipeline sem gravar arquivos = `count_only=True` |
| `save_pngs` | `bool` | `False` | não conectada (**obsoleta**): para imagens quadro a quadro use `segment=(...)` |
| `save_as_gif` | `bool` | `False` | não conectada (**obsoleta**): o RTM não produz GIF, converta o mp4 você mesmo |

Para mudar qualidade/saída, os pontos de entrada correspondentes no RTM são estes (para os parâmetros detalhados veja [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)):

| O que você quer mudar | Use no RTM | Descrição |
| --- | --- | --- |
| Resolução | `MLWindow(w, h)` | qualquer par de 320–7680 px (área ≤ 33,2 Mpx); um valor fora da matriz imprime uma linha de aviso |
| Taxa de quadros | `fast_record_scene(fps=...)` / `MLWindow(..., fps=)` | qualquer inteiro de 1 a 240, idem acima |
| Nome do arquivo de saída | `fast_record_scene(out_path=...)` | dê o caminho do arquivo diretamente; não passa pelo template de diretório `media_dir` |
| Cor de fundo | `self.camera.background_color` | o exemplo mais abaixo nesta página |
| Quantidade de log | `fast_record_scene(verbose=...)` | `True` imprime uma linha de progresso por janela, `False` é modo silencioso |

Essas chaves não têm nada a mostrar na tela (exceto `background_color`, mudá-las não produz imagem), então esta seção não tem clipe; a única que você pode realmente ver é a cor de fundo, veja a próxima seção.

> Nota: escrever este conjunto de chaves em um script **não gera erro**, e a grande maioria **também não tem efeito** (duas exceções: `seed` fixa indiretamente os números aleatórios via o valor padrão de `random_seed` de `Scene.__init__`; `renderer` é, na verdade, algo que você **não deve preencher**, o ManimCE empacotado o lê).
>
> A armadilha mais fácil é pensar que `config.frame_rate = 30` produzirá um vídeo de 30fps — na verdade o RTM sempre produz a 60fps. Se você quer um vídeo que não seja de 60fps, sua única opção é convertê-lo você mesmo com ffmpeg após renderizar.
>
> Para as flags de linha de comando correspondentes a essas chaves no ManimCE, veja [04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM](04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md).

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # cor de limpeza: o RTM a lê a cada quadro, recorrendo a config.background_color
self.camera.background_opacity: float = 1.0        # apenas registrada na câmera; um MP4 opaco não esmaece (consistente com o ManimCE)
```

| Parâmetro                   | Tipo           | Padrão     | Descrição                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | conectada: você **pode preencher** qualquer cor do manim — `"#12233a"`, `BLUE`, `"#e8e4d8"`, ...; o RTM lê a cor de limpeza de `scene.camera.background_color` a cada quadro (recorrendo a `config.background_color` se não definida) e a envia para a camada nativa |
| `background_opacity` | `float`      | `1`     | não conectada: 0–1 pode ser lido e escrito, mas não muda a imagem — o CE apenas a coloca no canal alfa do quadro, e o alfa é descartado quando o vídeo opaco é gravado, então os clipes finais de ambos os motores são em cores plenas (desde 2026-10-19 o RTM e o CE coincidem quadro a quadro, veja [01-Camera-a-câmera-base-do-Cairo](../Câmeras/01-Camera-a-câmera-base-do-Cairo.md)) |

#### Exemplo: mudando `background_color`

A mesma cena com apenas `background_color` alterado para um valor (mais uma cor de rótulo para que o texto fique legível), e a cor de base da tela inteira troca; os dois clipes são emendados, um azul-escuro e um branco-sujo.

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # cor de fundo: mude para "#e8e4d8" e execute de novo, toda a cor de limpeza acompanha
    TXT = "#e8e4d8"   # cor do rótulo: um fundo claro precisa de uma cor escura para continuar legível

    def construct(self):
        win = MLWindow(960, 540)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.camera.background_color = self.BG   # entrega "background_color" à câmera: essa é a cor de limpeza
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # mostra a cor de fundo atual na tela
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # quadrado branco: contraste com o fundo
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado branco
        win.play(sq.animate.scale(1.25), run_time=0.6)   # aumenta um pouco o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # mesma cena, basta trocar "background_color" para branco-sujo
    TXT = "#12233a"   # troca o rótulo de volta para azul-escuro
```

O que este código faz: ele abre uma janela RTM e vincula a cena a ela, depois define `self.camera.background_color` como azul-escuro — a partir desse quadro a cor de limpeza da tela inteira passa a ser essa.

Em seguida, coloca uma linha de texto mostrando a cor atual na tela, desenha um quadrado branco e o aumenta um pouco, espera 0,5s e para; a subclasse `BackgroundColorLight` apenas troca `BG` para branco-sujo (e a cor do rótulo de volta para azul-escuro), produzindo o segundo clipe do vídeo.

Assim, no vídeo você pode ver a cor de base trocar de azul-escuro para branco-sujo em toda a tela, enquanto o quadrado, o texto e a animação são completamente iguais — a única coisa que muda é o único parâmetro, a cor de limpeza.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> Nota:
>
> - `background_color` é relida a cada quadro, então mudá-la no meio do caminho também tem efeito imediato (o exemplo a define uma vez no início).
> - Para strings de cor, o hexadecimal `"#rrggbb"` é o mais robusto; lembre-se de manter as cores de texto/formas em contraste com o fundo — no exemplo o fundo claro troca o rótulo para azul-escuro.
> - Não conte com `background_opacity` / `transparent` — a saída do RTM é sempre um mp4 opaco.

---

Veja também: [02-Quadro-e-coordenadas](02-Quadro-e-coordenadas.md) | [03-Caminhos-e-Janelas](03-Caminhos-e-Janelas.md) | [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)
