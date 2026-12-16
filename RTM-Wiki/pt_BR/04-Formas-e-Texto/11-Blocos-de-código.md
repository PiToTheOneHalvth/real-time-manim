# Blocos de código

`Code` renderiza um trecho de código-fonte em um bloco de código com **realce de sintaxe** (baseado em Pygments, 50 esquemas de cores), para exibir código na tela. Um exemplo para cada uma das duas funções.

> **Duas formas de construí-lo**: `code_string=` recebe a string de código-fonte diretamente (todo exemplo a usa), enquanto `code_file=` recebe um caminho de arquivo (e lê o arquivo); escolha uma das duas. Se `language` for omitido, ele é inferido a partir da extensão do arquivo, então, com a construção por string, é melhor escrevê-lo explicitamente.

## Parâmetros

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | lê um arquivo como o código-fonte; uma alternativa a `code_string` |
| `code_string` | `str \| None` | `None` | fornece a string de código-fonte diretamente (o exemplo a usa; `\n` para quebra de linha, `\t` para indentação) |
| `language` | `str \| None` | `None` | o nome da linguagem para o realce de sintaxe (`"python"`, `"javascript"`…); se omitido, é inferido a partir da extensão do arquivo |
| `formatter_style` | `str \| Style` | `"vim"` | o esquema de cores; o exemplo usa `"vim"` / `"monokai"`; veja `Code.get_styles_list()` para as opções |
| `tab_width` | `int` | `4` | largura da tabulação (quantos caracteres de largura tem um `\t`); o exemplo usa `8` |
| `add_line_numbers` | `bool` | `True` | se deve mostrar os números de linha |
| `line_numbers_from` | `int` | `1` | o primeiro número de linha; o exemplo começa em `10` |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | o estilo de fundo: `rectangle` é um bloco de cor plana, `window` parece uma janela com uma barra de título |
| `background_config` | `dict \| None` | `None` | estilo repassado ao retângulo de fundo (por exemplo, `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | configuração repassada ao `Paragraph` interno (por exemplo, a fonte) |

Retorna um `Code` (um `VGroup`: o fundo mais cada linha de texto), que você pode `scale`/`move_to` como um todo, ou buscar sub-objetos por linha para colorir individualmente.

#### Exemplo: linguagem / números de linha / tabulações / estilo de fundo / esquema de cores / ambas as configurações

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— code_string + language: tab_width=4 padrão, números de linha ativos, fundo rectangle ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # os parâmetros "code_string / language"
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=1.5)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # o parâmetro "tab_width"
                  add_line_numbers=True, line_numbers_from=10)   # os parâmetros "add_line_numbers / line_numbers_from"
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        cap2 = Text("tab_width=8, numbering from 10", font_size=18, color=GREY_B).next_to(c2, UP, buff=0.3)
        win.play(Write(c2), FadeIn(cap2), run_time=1.3)
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: um fundo estilo janela e esquema de cores ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # o parâmetro "background"
                  formatter_style="monokai")   # o parâmetro "formatter_style"
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        cap3 = Text('background="window"', font_size=18, color=GREY_B).next_to(c3, DOWN, buff=0.3)
        win.play(Write(c3), FadeIn(cap3), run_time=1.3)

        # —— background_config / paragraph_config: repassando estilos ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # o parâmetro "background_config"
                  paragraph_config={"font": "monospace"})   # o parâmetro "paragraph_config"
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=1.2)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: Code.get_styles_list —— os esquemas de cores disponíveis =====
```

O que este código faz: cada um dos quatro blocos de código demonstra um grupo de parâmetros.

- O primeiro é o mais simples `language="python"` (tabulações de largura 4 por padrão, números de linha ativos, fundo rectangle).
- O inferior esquerdo define `tab_width` como 8 e inicia os números de linha em 10.
- O inferior direito combina `background="window"` com `formatter_style="monokai"`, mostrando claramente a base estilo janela e o esquema escuro.
- O último bloco passa tanto `background_config` (contorno verde-azulado, preenchimento 0,3) quanto `paragraph_config` (fonte monoespaçada).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> Nota: indente as linhas dentro de `code_string` com espaços ou com `\t` — misturar os dois faz parecer que `tab_width` "não está funcionando"; `background="window"` adiciona uma barra de título e ocupa mais altura que `rectangle`, então deixe um pouco mais de espaço ao posicionar.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (sem parâmetros) | — | — | retorna todos os nomes de esquema de cores disponíveis (atualmente 50, como `vim`, `monokai`, `friendly`…) |

Este é um **classmethod**: chame-o diretamente como `Code.get_styles_list()`; ele retorna uma lista de strings, informando o que `formatter_style` aceita.

#### Exemplo: listando os 6 primeiros + o mesmo código em três esquemas de cores

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        styles = Code.get_styles_list()   # o método "get_styles_list()": retorna todos os nomes de esquema de cores disponíveis
        # —— os seis primeiros nomes entram na tela um a um (o que também mostra que há muito mais do que os poucos usuais) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=1.3)

        # —— o mesmo bloco de código em três estilos, para ver a diferença de relance ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # o parâmetro "formatter_style"
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=1.2)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: à esquerda, os 6 primeiros nomes de `get_styles_list()` são dispostos em uma coluna com o total (atualmente 50) abaixo; à direita, o mesmo trecho de Python é renderizado em três `formatter_style`s, `vim`, `monokai` e `friendly`, então a diferença no esquema de cores fica óbvia de relance.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> Nota: a lista retornada por `get_styles_list()` muda com a versão do Pygments, então execute o método uma vez para confirmar que um nome existe antes de codificá-lo fixamente; o exemplo mostra apenas os 6 primeiros para não preencher a tela inteira.

---

Veja também: [Text](08-Texto.md) · [LaTeX](09-LaTeX.md) · [Tabelas](14-Tabelas.md)
