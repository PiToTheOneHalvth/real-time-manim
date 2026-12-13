# Probabilidade e espaço amostral SampleSpace

O RTM usa o renderizador genérico de fallback vetorial (verificado por renderização real em 2026-10-11; o fallback desenha corretamente). Na prática, a seção 9 do manual tem apenas uma entrada, `SampleSpace` (outros mobjects de probabilidade como `Tree` e `Bayes` não estão incluídos).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

Um bloco retangular 2D de "espaço amostral" (a caixa usada em vídeos de probabilidade); ele pode ser dividido horizontalmente / verticalmente em sub-blocos por uma lista de probabilidades, com chaves e rótulos de texto. É uma subclasse de `Rectangle`, e `sample_space[i]` indexa o i-ésimo bloco.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | tamanho |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | cor de preenchimento |
| `fill_opacity` | `float` | `1` | opacidade |
| `stroke_width` | `float` | `0.5` | largura do contorno |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | cor do contorno |
| `default_label_scale_val` | `float` | `1` | fator de escala do rótulo |

## Visão geral dos métodos

| Método | Assinatura | Frequência | Finalidade |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | adiciona um título `Tex` acima (se for muito largo, é reduzido automaticamente para a largura da caixa) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | divide horizontalmente; o resultado é armazenado em `horizontal_parts` e `add`-ado a si mesmo |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | divide verticalmente; o resultado é armazenado em `vertical_parts` |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | apenas gera as peças horizontais sem adicioná-las |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | apenas gera as peças verticais sem adicioná-las |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | divisão genérica (`dim`: 0=vertical, 1=horizontal) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | preenche o restante automaticamente quando as probabilidades somam menos de 1 |
| `add_label` | `(label) -> None` | ⚪ | registra uma string de rótulo em `self.label` (não cria um mobject) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | não suportado | adiciona chaves e rótulos a `horizontal_parts`. **O manim 0.21 upstream tem um bug; chamá-lo causa crash** (veja abaixo) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | não suportado | o mesmo que acima (adiciona chaves ao topo de `vertical_parts`) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | não suportado | o mesmo que acima (parte inferior) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | não suportado | a versão genérica das três; é a causa do crash (veja abaixo) |

> **Todos os quatro helpers de "chaves + rótulos" acima são inutilizáveis no manim 0.21** (idêntico em ambos os motores):
> `get_subdivision_braces_and_labels` repassa `min_num_quads` para `Brace(...)`
> (`manim/mobject/graphing/probability.py:159`), mas o `Brace` do 0.21 não tem mais esse parâmetro formal,
> então ele lança `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'`.
> Para obter rótulos de chaves, **faça você mesmo com `Brace(part, direction)` + `brace.get_text(...)`**, que é exatamente o que os exemplos desta página fazem.
| `add_braces_and_labels` | `() -> None` | ⚪ | mescla as chaves e rótulos já gerados a si mesmo |

## Parâmetros (para divisão)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | obrigatório | proporção de cada bloco (preenche automaticamente `1-sum` quando a soma < 1) |
| `colors` | `Sequence[ParsableManimColor]` | veja a tabela de métodos | esquema de cores (aplica-se um `color_gradient`) |
| `vect` | `Vector3D` | veja a tabela de métodos | direção da divisão/rótulos |
| `labels` | `list[str \| VMobject]` | obrigatório | rótulo de cada bloco |
| `buff` | `float` | `0.1` | buff da chave |
| `min_num_quads` | `int` | `1` | número de segmentos de subdivisão da chave |

## Exemplo 1: `divide_vertically` + rótulos de chaves

`divide_vertically(p_list, colors, vect)` divide a caixa verticalmente em vários blocos por uma lista de probabilidades; o resultado é armazenado em `poly.vertical_parts` e `add`-ado a si mesmo; `poly[i]` também indexa diretamente o i-ésimo bloco. O exemplo divide em três blocos 0.37 / 0.13 / 0.50 e então anexa um `Brace` + rótulo de valor ao primeiro e ao último bloco.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=0.5)   #escreve o título

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   #a caixa do espaço amostral
        poly.divide_vertically(   #"divide_vertically": divide verticalmente por uma lista de probabilidades
            p_list=np.array([0.37, 0.13, 0.5]),   #parâmetro "p_list": proporção de cada bloco (preenche automaticamente o restante quando a soma é menor que 1)
            colors=[BLACK, WHITE, GRAY],   #parâmetro "colors": esquema de cores (um gradiente é aplicado automaticamente)
            vect=RIGHT)   #parâmetro "vect": direção da divisão
        poly.add_title("Sample space")   #"add_title": título acima da caixa
        win.play(Create(poly), run_time=0.8)   #desenha a caixa e os blocos divididos
        win.play(Wait(0.5))   #aguarda 0.5s

        b0 = Brace(poly.vertical_parts[0], LEFT)   #anexa uma chave à esquerda do bloco 0
        t0 = b0.get_text("0.37")   #"get_text": o rótulo ao lado da chave
        b2 = Brace(poly.vertical_parts[2], RIGHT)   #anexa uma à direita do bloco mais à direita
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.4)   #os dois rótulos aparecem um após o outro
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.4)
        win.play(Wait(0.6))   #aguarda 0.6s
        win.close()   #fecha a janela RTM
```

O que este código faz:

- `divide_vertically` divide a largura de acordo com as proporções em `p_list`; `colors` tem apenas 3 entradas → uma cor por bloco (com mais de 3 blocos ele interpola com `color_gradient`).
- `add_title` escreve um título acima da caixa com `Tex` (se for muito largo, é reduzido automaticamente para a largura da caixa).
- As chaves são `Brace`s padrão anexados à esquerda / direita de `vertical_parts[i]`, e `get_text` fornece a linha de rótulo ao lado delas.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> Nota:
>
> - `add_title` usa `Tex(title)` internamente, então **não coloque `_` no título** (subscrito em modo matemático, lança `Missing $ inserted`); para obter um sublinhado (underscore), escape-o ou use `Text` no lugar.
> - Desde que a soma de `p_list` seja ≤1, `complete_p_list` preenche a diferença no último bloco automaticamente.

## Exemplo 2: `divide_horizontally` + preenchimento automático da diferença

`divide_horizontally` é a versão horizontal da mesma lógica; o resultado é armazenado em `grid.horizontal_parts`. O exemplo fornece apenas `[0.4, 0.25]`; os 0.35 restantes são preenchidos automaticamente como um terceiro bloco.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=0.5)   #escreve o título

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   #um espaço amostral mais achatado
        grid.divide_horizontally(   #"divide_horizontally": divide horizontalmente por uma lista de probabilidades
            p_list=[0.4, 0.25],   #apenas dois blocos = 0.65; os 0.35 restantes são preenchidos como terceiro bloco por complete_p_list
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   #parâmetro "vect": direção da divisão
        grid.add_title("horizontal division")   #o título indica o método de divisão (não coloque `_` no Tex)
        win.play(Create(grid), run_time=0.8)   #desenha os três blocos
        win.play(Wait(0.5))   #aguarda 0.5s

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   #uma chave à esquerda de cada linha
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.4)   #as três chaves aparecem juntas
        win.play(*[FadeIn(t) for t in texts], run_time=0.4)   #os três rótulos aparecem juntos
        win.play(Wait(0.6))   #aguarda 0.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: após uma divisão horizontal, `horizontal_parts` são organizados de cima para baixo; `colors=[GREEN_E, BLUE_E]` fornece apenas duas cores → os três blocos são coloridos com um gradiente. `complete_p_list` preenche a parte abaixo de 1 no final, então o rótulo do terceiro bloco é o `0.35` calculado automaticamente.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> Nota:
>
> - `horizontal_parts[i]` é um **mobject de sub-bloco**, então você pode aplicar `Brace` / cor / animação nele diretamente.
> - `parts.braces` e `parts.labels` só são gravados quando você passa por aqueles quatro helpers (quebrados no 0.21).

Veja também: [Gráfico de barras BarChart](08-Gráfico-de-barras-BarChart.md) · [Contêineres e agrupamento](../04-Formas-e-Texto/06-Contêineres-VGroup-e-agrupamento.md) · [Operações booleanas](../04-Formas-e-Texto/05-Operações-booleanas.md)
