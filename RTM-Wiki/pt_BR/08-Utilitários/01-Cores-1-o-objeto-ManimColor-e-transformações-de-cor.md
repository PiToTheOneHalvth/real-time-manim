# Cores (1): o objeto ManimColor e transformações de cor

`ManimColor` é o objeto de cor unificado do Manim; quase todo parâmetro `color=` / `fill_color=` o aceita diretamente. Ele é bastante tolerante quanto à forma de escrever uma cor: strings com nomes de cores, hex, inteiros e tuplas funcionam.

Ele fica em `utils/color/core.py` e tudo está disponível via `from manim import ...`. Para cores escritas à mão, prefira as constantes predefinidas (`RED`, `BLUE_C`, …) e trabalhe com ele diretamente apenas quando precisar de computação, gradientes ou geração programática.

Todos os três exemplos desta página foram renderizados em RTM (o RTM não tem um módulo dedicado a cores; as cores acompanham a geometria vetorial por meio da renderização genérica).

## Parâmetros

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

Internamente, são quatro floats de 0 a 1: `[r, g, b, a]`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | obrigatório (`None` = preto puro) | O que pode ser passado está na tabela abaixo: um `ManimColor` em si, uma string com nome de cor predefinido, uma string hex, um int, uma tupla int/float… |
| `alpha` | `float` | `1.0` | Opacidade de 0 a 1; quando `value` já traz um hex de 8 dígitos ou uma tupla de 4 elementos, o alpha está incluído — **passar `alpha` novamente o substitui** |

> **Retorna**: uma instância de `ManimColor`.

**Formas de `value` suportadas (`ParsableManimColor`)**:

| Forma | Exemplo | Descrição |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | reutiliza o valor interno diretamente |
| string com nome de cor predefinido | `"RED"`, `"blue_e"` | não diferencia maiúsculas de minúsculas; um nome desconhecido gera `ValueError` |
| string hex | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | formas de 3/4 dígitos são expandidas automaticamente; os dois últimos dos 8 dígitos são alpha |
| int | `0xFF8800`, `16744448` | interpretado como `0xRRGGBB` |
| tupla/array de int | `(255, 0, 0)`, `np.array([255,0,0])` | interpretado como 0-255 |
| tupla/array de float | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | interpretado como 0-1; uma tupla de 4 elementos inclui alpha |
| objeto com `get_hex()` | — | chama o método e depois interpreta como hex |

**Métodos estáticos / de classe para construção**:

| Assinatura | Significado |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | uma cor → um `ManimColor`; uma sequência → `list` (**uma tupla é tratada como sequência** e interpretada elemento por elemento) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | constrói a partir de um RGB de 3 elementos (int ou float detectado automaticamente) |
| `ManimColor.from_rgba(rgba)` | constrói a partir de um RGBA de 4 elementos |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | constrói a partir de `"#XXXXXX"` |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | constrói a partir de `[h, s, v]` (cada um de 0 a 1); testado no RTM: **passe uma tupla** — uma `list` é interpretada incorretamente como um array RGB de int e produz uma cor errada |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | constrói a partir de `[h, l, s]` (cada um de 0 a 1) |

#### Exemplo: cinco formas de `value` e `to_hex`

Cinco blocos em uma linha, cada um construído com uma forma diferente de `value`; acima de cada bloco está a forma de origem e, abaixo, a saída de `to_hex()`. O último bloco também demonstra o efeito translúcido do parâmetro `alpha`.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   #string hex / tupla de int 0-255 / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   #nome de cor predefinido / nome de cor + parâmetro "alpha"
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   #como cada cor é escrita no código-fonte
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   #cinco blocos de cor, preenchidos com opacidade 0.9
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   #organiza da esquerda para a direita em uma linha
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   #acima de cada bloco: como o valor é escrito
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   #abaixo de cada bloco: o resultado de to_hex()
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   #observa que a linha de baixo vem de to_hex
        self.add(sw, src, hx, hint)   #adiciona os blocos, as duas linhas de rótulos e a dica à cena
        win.play(FadeIn(sw), run_time=1.2)   #a linha inteira de blocos aparece com fade
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   #as linhas de forma de origem e de resultado hex aparecem com fade
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #fecha a janela RTM
```

O que este código faz: cinco blocos são construídos a partir de uma string hex, uma tupla de int `0-255`, um int, uma string com nome de cor e um nome de cor + `alpha=0.4`, dispostos em uma linha.

A linha superior é como cada bloco é escrito no código-fonte; a linha inferior é o `#RRGGBB` impresso de volta por `to_hex()` — as duas representações da mesma cor se alinham.

O último bloco fica visivelmente mais escuro no fundo preto por causa de `alpha=0.4` — prova de que a opacidade teve efeito.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> Nota:
>
> - O parâmetro `alpha` entra em conflito com qualquer alpha dentro de `value`: em `ManimColor("#FF880080")`, o `80` já é alpha, então escrever `alpha=0.9` o sobrescreve.
> - Nomes de cores não diferenciam maiúsculas de minúsculas (`"RED"`, `"blue_e"` funcionam); um nome errado gera `ValueError` diretamente.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

Gera `"#RRGGBB"` em maiúsculas; é a conversão mais comum ao imprimir / escrever configs / registrar logs. **Retorna** `str`. Seu efeito visual está incorporado ao exemplo anterior — a linha abaixo de cada bloco é a sua saída.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` gera o `#RRGGBB` de 6 dígitos; `True` gera o `#RRGGBBAA` de 8 dígitos |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` interpola em direção a `BLACK` para obter uma cor mais profunda; `lighter` interpola em direção a `WHITE` para obter uma cor mais clara (uso totalmente simétrico). **Retorna um novo objeto, deixa o original inalterado**, com a opacidade preservada. A maneira mais fácil de criar tons dentro de um mesmo matiz (cabeçalhos / células / sombras).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = inalterado, 1 = preto puro; `lighter`: 0 = inalterado, 1 = branco puro. Qualquer float de 0 a 1 funciona |

> **Retorna**: um novo `ManimColor` (o original não é alterado).

#### Exemplo: tons dentro de um mesmo matiz

Partindo de `RED`, dois passos em direção ao claro e dois em direção ao escuro, com o original mantido no meio — o gradiente em direção ao branco / ao preto é evidente à primeira vista.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        base = ManimColor("RED")   #cor base: nome predefinido "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   #dois passos em direção ao branco + original
                base.darker(0.3), base.darker(0.6)]   #dois passos em direção ao preto
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   #de onde cada bloco vem
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   #cinco blocos de cor
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   #organiza da esquerda para a direita em uma linha
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   #rotula a chamada de blend acima de cada bloco
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   #enfatiza "retorna um novo objeto"
        self.add(sw, src, note)   #adiciona os blocos, os rótulos e a nota à cena
        win.play(FadeIn(sw), run_time=1.2)   #a linha inteira de blocos aparece com fade
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   #os rótulos e a nota aparecem com fade
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #fecha a janela RTM
```

O que este código faz: com `ManimColor("RED")` como base, os dois blocos da esquerda são `lighter(0.6)` / `lighter(0.3)` (mais à esquerda fica mais próximo de rosa claro), o do meio é o próprio original, e os dois blocos da direita são `darker(0.3)` / `darker(0.6)` (mais à direita fica mais próximo de vermelho escuro). O bloco do meio permanece vermelho puro, mostrando que esses métodos **retornam um novo objeto** e nunca modificam o próprio `base`.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> Nota:
>
> - Um `blend` acima de 1 ou abaixo de 0 não gera erro, mas é limitado aos efeitos dos extremos 0/1.
> - `darker` / `lighter` só afetam a cor, não a opacidade: uma cor com alpha ainda muda de tom, com sua opacidade mantida como está.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

Expande uniformemente uma lista de cores de referência em `length_of_output` cores (interpolação linear entre paradas adjacentes); use para barras de calor, escalas de cor e para colorir um `VGroup` elemento por elemento. **Retorna** `list[ManimColor]`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | obrigatório | cores de referência (≥1; uma única cor é replicada para preencher a saída); qualquer cor interpretável funciona |
| `length_of_output` | `int` | obrigatório | número de cores de saída (`0` retorna uma lista vazia); qualquer int não negativo funciona |

#### Exemplo: mesmas cores de referência, dois `length_of_output`

Três cores de referência `RED → YELLOW → BLUE` se expandem em duas rampas de 6 e 14 cores; apenas a quantidade difere.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   #expande três cores de referência em 6
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   #6 blocos de cor grandes
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   #organiza em uma rampa espessa
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   #rotula a chamada acima da rampa espessa

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   #mesmas cores de referência expandidas em 14
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   #14 blocos de cor pequenos
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   #organiza em uma rampa fina
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   #rotula a chamada acima da rampa fina
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   #as duas linhas diferem apenas na quantidade
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: as mesmas cores de referência `[RED, YELLOW, BLUE]` passam por `color_gradient` duas vezes — uma linha de 6 células em cima e uma linha de 14 células abaixo, ambas indo do vermelho ao amarelo e ao azul. As cores de referência não mudam e apenas `length_of_output` varia, então a única coisa que muda é a densidade de amostragem: mais células significam passos de cor mais finos; assim, para uma barra de calor, escolha um número tão grande quanto a suavidade desejada.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> Nota: `color_gradient` é uma **função de nível de módulo** (`from manim import color_gradient`); o método de mesmo nome `ManimColor.gradient(...)` gera `NotImplementedError` diretamente — não os confunda.

Não demonstrado: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — todos os seis são atalhos de construção cujas cores são bit a bit idênticas a chamar `ManimColor(...)` diretamente (o exemplo 1 já cobre o resultado final), então um clipe separado não traz informação extra.

`to_hex(with_alpha=True)` apenas imprime mais dois dígitos de alpha e, da mesma forma, não tem visual independente; qual entre `alpha` e um hex de 8 dígitos prevalece só é visível nos números, e o bloco translúcido do exemplo 1 já dá a conclusão visual.

---

Veja também: [Cores Avançadas](01b-Cores-2-interpolação-e-ferramentas-de-nível-de-módulo.md) | [Rate Functions](02-Rate-functions.md)
