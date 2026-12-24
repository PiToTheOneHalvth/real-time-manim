# Linha numérica NumberLine

`NumberLine` é uma linha reta com marcações, e é a implementação subjacente de cada eixo de `Axes` / `NumberPlane` / `BarChart`. Você também pode usá-la sozinha como linha do tempo ou para animar um ponto se movendo ao longo de uma linha numérica. Esta página cobre os parâmetros do construtor; os métodos (`n2p`, `add_numbers`, `add_labels`, …) estão em [Métodos da linha numérica](01b-Métodos-da-reta-numérica-conversão-rótulos-e-marcações.md).

## Parâmetros

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; uma tupla de dois elementos recebe `step=1` automaticamente; `step` define o quão densas são as marcações / rótulos numéricos |
| `length` | `float \| None` | `None` | comprimento total da linha numérica (unidades Manim); uma vez fornecido, ele substitui `unit_size` e o resolve inversamente |
| `unit_size` | `float` | `1` | espaçamento entre marcações inteiras adjacentes; tem efeito quando `length` não é fornecido |
| `include_ticks` | `bool` | `True` | se deve desenhar as marcações |
| `tick_size` | `float` | `0.1` | comprimento das marcações |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | valores cujas marcações devem ser alongadas, por exemplo `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | quantas vezes uma marcação alongada é mais longa que uma comum |
| `exclude_origin_tick` | `bool` | `False` | se deve descartar a marcação em 0 (os eixos lineares de `Axes` definem isto como `True` por padrão) |
| `rotation` | `float` | `0` | ângulo de rotação da linha numérica inteira (radianos) |
| `stroke_width` | `float` | `2.0` | largura do contorno |
| `include_tip` | `bool` | `False` | se deve adicionar uma seta no final |
| `tip_width` | `float` | `0.35` | largura da seta |
| `tip_height` | `float` | `0.35` | altura da seta |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | classe da ponta da seta (por exemplo `StealthTip`); `None` usa a ponta padrão |
| `include_numbers` | `bool` | `False` | se deve mostrar rótulos numéricos em `label_direction` |
| `font_size` | `float` | `36` | tamanho da fonte dos números / rótulos |
| `label_direction` | `Point3DLike` | `DOWN` | direção dos rótulos em relação à linha numérica |
| `label_constructor` | `type` | `MathTex` | classe do texto do rótulo (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | modo de escala das marcações; passe `LogBase()` para uma linha logarítmica (veja [Marcações e escala](10-Marcações-e-escala.md)) |
| `line_to_number_buff` | `float` | `0.25` | distância entre os rótulos e a linha numérica |
| `decimal_number_config` | `dict \| None` | automático | repassado para `DecimalNumber`; por padrão o número de casas decimais é inferido a partir de `step` |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | não rotular estes valores |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | rotular apenas estes valores (fornecê-lo dispara a adição de números, não é necessário `include_numbers=True`) |
| `**kwargs` | — | — | repassado para `Line` (`color`, `stroke_opacity`, …) |

> **Retorna**: uma instância de `NumberLine` (`VMobject`). Atributos comumente usados após a construção: `numbers` (o grupo de números), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> Quando `x_range` contém valores positivos e negativos, as marcações contam a partir de 0, e **não necessariamente** há uma marcação em `min`/`max` (depende de `step`).

#### Exemplo: construção básica com `x_range`/`length`/`include_tip`/`include_numbers`

Os quatro parâmetros mais usados de uma só vez: intervalo de dados `[-4,4]`, comprimento total `8`, com seta e com números; o ponto vermelho se move ao longo do eixo com `n2p`.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # parâmetro "x_range": intervalo de dados e passo; "length": comprimento total 8
                         include_numbers=True, include_tip=True)   # parâmetros "include_numbers"/"include_tip": rótulos numéricos + seta na extremidade
        dot = Dot(line.n2p(2), color=RED)   # usa "n2p" para converter o valor 2 em um ponto da cena (veja 01b)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # rótulo com a descrição dos parâmetros
        win.play(Create(line), run_time=1.5)   # desenha a linha numérica inteira (marcações, números, seta)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # o ponto vermelho e o rótulo aparecem com fade in
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # move o ponto vermelho ao longo do eixo até o valor -3
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # depois até o valor 3.5 (pode parar entre marcações)
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro desenha uma linha numérica que vai de -4 a 4, com 8 unidades Manim de comprimento. `x_range` define o intervalo de dados e o passo das marcações, `length` define o comprimento na tela, e juntos eles fixam a escala; `include_numbers=True` pendura automaticamente os números abaixo do eixo e `include_tip=True` adiciona uma seta na extremidade direita.

Em seguida, o ponto vermelho pousa no valor 2 via `n2p(2)` e se move para -3 e 3.5, em sequência — `n2p` é o conversor de "valor → ponto da cena".

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> Nota:
>
> - Depois de fornecer `length`, não se preocupe mais com `unit_size`; ele é resolvido inversamente e substituído.
> - A seta é desenhada além de `x_max`, então não coloque o ponto vermelho / o rótulo exatamente em `x_max`, ou ele vai sobrepor a seta.
> - Os números da linha numérica usam `MathTex` por padrão: **com o extra `real-time-manim[typst]` instalado (e `RTM_TYPST=0` não definido) eles são compilados pelo backend Typst, caso contrário são LaTeX real**; para uma aparência de texto simples, passe `label_constructor=Text`.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

Uma linha numérica especializada para o intervalo `[0, 1]`; é uma subclasse de `NumberLine` e tem todos os seus métodos. O passo padrão é 0.1 com uma casa decimal, e as marcações em 0 e 1 são alongadas — o bloco de construção para intervalos de probabilidade e diagramas bayesianos.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | comprimento da unidade (mais longo que uma linha numérica comum, preenchendo o quadro) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | posições das marcações alongadas |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | formato dos números |
| `**kwargs` | — | — | repassado para `NumberLine` (`x_range` etc. também é repassado e substituído) |

> **Retorna**: uma instância de `UnitInterval`.

#### Exemplo: a aparência padrão de `UnitInterval`

Os padrões funcionam de imediato: 0~1 preenchendo 10 unidades, passo de marcação 0.1, rótulos com uma casa decimal e marcações alongadas nas duas extremidades.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        line = UnitInterval(unit_size=10)   # parâmetro "unit_size": 0~1 preenche 10 unidades Manim
        line.add_numbers()   # um passo de 0.1 dá automaticamente rótulos com uma casa decimal, e as marcações 0/1.7 são alongadas
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # rótulo com a descrição dos parâmetros
        win.play(Create(line), run_time=1.5)   # desenha a linha numérica para [0,1]
        win.play(FadeIn(lab), run_time=0.9)   # o rótulo aparece com fade in
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `UnitInterval(unit_size=10)` desenha uma linha numérica dedicada a [0,1], e `add_numbers()` pendura um número com uma casa decimal sob cada marcação 0.1, com as marcações em 0 e 1 alongadas ao dobro do comprimento por padrão. Comparado a escrever `NumberLine(x_range=[0,1,0.1], ...)` à mão, ele já traz o par "marcações alongadas nas extremidades + rótulos decimais" configurado por padrão.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> Nota:
>
> - O `x_range` de `UnitInterval` ainda pode ser substituído via `**kwargs`, mas uma vez substituído deixa de ser um "intervalo unitário" e você pode simplesmente usar `NumberLine` diretamente.
> - Os números no eixo usam `MathTex` (**com o extra `real-time-manim[typst]` instalado e `RTM_TYPST=0` não definido eles são compilados pelo backend Typst, caso contrário são LaTeX real**); uma leve diferença em relação às formas das letras LaTeX do CE é normal.

---

Veja também: [Métodos da linha numérica](01b-Métodos-da-reta-numérica-conversão-rótulos-e-marcações.md) · [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Marcações e escala](10-Marcações-e-escala.md)
