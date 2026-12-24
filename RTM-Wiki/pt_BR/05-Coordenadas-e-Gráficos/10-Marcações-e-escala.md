# Marcações e escala

O RTM usa o renderizador vetorial genérico de fallback (verificado por renderização real em 2026-10-11; o fallback desenha corretamente). O parâmetro `scaling=` aceita uma subclasse de `_ScaleBase` e determina o mapeamento não linear das marcações da reta numérica.

## LogBase

`LogBase(base=10, custom_labels=True)`

Um objeto de escala logarítmica; passe-o para `NumberLine(scaling=...)` ou `Axes(y_axis_config={"scaling": LogBase(...)})` para transformar o passo linear em marcações por década `base**k` e gerar rótulos LaTeX no formato `10^2`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `base` | `float` | `10` | base do logaritmo |
| `custom_labels` | `bool` | `True` | se deve usar rótulos personalizados no formato `10^k` (`False` mostra números comuns) |

Três métodos principais (todos chamados automaticamente pelo sistema, e chamáveis manualmente):

| Método | Assinatura | Descrição |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: converte um "expoente" em um valor real |
| `inverse_function` | `(value) -> float` | valor real → expoente; **`value <= 0` levanta `ValueError`** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | gera rótulos `10^k` |

## LinearBase

`LinearBase(scale_factor=1.0)`

A escala linear padrão (`function = scale_factor * value`); é o `scaling` padrão de todos os eixos. Você só precisa passá-la explicitamente quando quiser multiplicar todas as marcações por um fator.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | inclinação; mesmos métodos de `LogBase` (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (ponto de extensão para escalas personalizadas)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # deve ser sobrescrito
    def inverse_function(self, value) -> float    # deve ser sobrescrito
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # sobrescrita opcional
```

Apesar do sublinhado inicial, é um **ponto de extensão público**: qualquer parâmetro `scaling=` aceita suas subclasses (o manual não inclui `SqrtBase`; para escalas de raiz quadrada / quadrática, crie sua própria subclasse).

- `function`: valor → a "posição lógica" no eixo (internamente o `NumberLine` passa todo o `x_range` por ela).
- `inverse_function`: a inversa de `function`; `n2p`/`p2c` a usam para recuperar o valor real.
- `get_custom_labels(val_range)`: retorna rótulos em correspondência um-a-um com `val_range`; usado apenas junto com `custom_labels=True`.

## Exemplo 1: Trocando o eixo y de `Axes` para `LogBase`

Esta é a versão efetivamente renderizada do `Example` da página: `Axes` muda **apenas o eixo y** para escala logarítmica e faz o `plot` de `y=x²`. A mesma curva dispara rapidamente em um eixo y linear, enquanto em um eixo y logarítmico ela é comprimida em uma curva que sobe suavemente.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   #intervalo de dados dos dois eixos
                  axis_config={"include_numbers": True},   #os dois eixos exibem números nas marcações
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   #parâmetro "scaling": muda o eixo y para escala logarítmica
        graph = ax.plot(lambda x: x**2,   #plota y=x^2: em um eixo y logarítmico ela é "comprimida" em uma curva crescente
                        x_range=[0.001, 10, 0.01],   #x_min deve ser > 0 (o inverse_function de LogBase levanta ValueError para ≤0)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #coloca a legenda abaixo do título
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #os eixos e a legenda aparecem juntos
        win.play(Create(graph), run_time=1.5)   #desenha a curva
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz:

- `scaling=` é um parâmetro do objeto de eixo (passável via `axis_config` / `x_axis_config` / `y_axis_config`); `LogBase(custom_labels=True)` transforma o passo linear em marcações por década `base**k` e gera rótulos no formato `10^2`.
- Cada x de `plot` passa primeiro por `function` para obter sua posição no eixo.
- Note que `LogBase.inverse_function(value<=0)` levanta `ValueError: log(0) is undefined`, então o **limite inferior de `plot` / `x_range` deve ser > 0**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **Não use `LogBase` diretamente em `NumberLine`**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` quebra (`x_range` inclui 0, o que equivale a tirar o log de 0).
> - Mesmo com `x_range=[1, 6, 1]`, o manim posiciona as marcações fora da linha (medido em `length=9`, as marcações caem em x≈-6.3…-4.9 e `include_numbers` gera 0 rótulos).
> - Para demonstrar uma escala logarítmica, use `Axes(y_axis_config={"scaling": LogBase(...)})`; esse é o caminho que funciona.

## Exemplo 2: `LinearBase` multiplicando todas as marcações por um fator

`LinearBase(scale_factor)` é apenas `function(v) = scale_factor * v`; sem argumento é `1.0`, ou seja, a escala padrão de todos os eixos. O exemplo empilha dois `NumberLine`s, passa `1.5` para o segundo, e o espaçamento das marcações muda como um todo.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        base = NumberLine(x_range=[0, 6, 1], length=9,   #escala padrão: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   #parâmetro "scale_factor": multiplica todas as marcações por 1.5
                          scaling=LinearBase(scale_factor=1.5)).shift(DOWN * 0.9)
        wide.add_numbers(num_decimal_places=1)   #tick values are 1.5 / 3 / 4.5...; labels need one decimal
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=1.5)   #as duas retas numéricas aparecem juntas
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: a posição da marcação de um `NumberLine` = `scaling.function(value)` mapeada sobre o eixo, então `scale_factor=1.5` empurra cada marcação para fora em 1,5× (o ponto 0 permanece no lugar) enquanto os valores dos rótulos continuam os mesmos — visualmente, as "marcações são esticadas".

`inverse_function` é a sua inversa; `n2p` / `p2c` a usam para recuperar o valor real.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> As duas retas numéricas usam **o mesmo `x_range` com apenas o `scaling` alterado**: quando `scale_factor ≠ 1` as marcações deixam de preencher a linha inteira (o manim não renormaliza automaticamente); esse é o comportamento upstream, idêntico nos dois motores.
>
> Para personalizar a escala (por exemplo, um eixo de raiz quadrada / quadrático), crie uma subclasse de `_ScaleBase` e sobrescreva `function` / `inverse_function` (opcionalmente `get_custom_labels`).

Veja também: [Reta numérica NumberLine](01-Linha-numérica-NumberLine.md) · [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Grades e o plano complexo](04-Grades-e-o-plano-complexo-NumberPlane-ComplexPlane.md)
