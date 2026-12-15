# Gráfico de barras BarChart

O RTM usa o renderizador genérico de fallback vetorial (verificado por renderização real em 2026-10-11; o fallback desenha corretamente). Gráficos de barras herdam de `Axes`, então `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config` estão todos disponíveis.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

A construção dispõe as barras e adiciona números ao eixo y e rótulos `bar_names` ao eixo x automaticamente. Internamente, `x_range=[0, len(values), 1]` e `tips=False` são fixos; o eixo x usa por padrão `font_size=24` e `label_constructor=Tex`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | obrigatório | o valor de cada barra, **pode ser negativo** |
| `bar_names` | `Sequence[str] \| None` | `None` | rótulos do eixo x; menor que `values` não tem problema, **maior que `values` causará índice fora do intervalo**; os rótulos de barras negativas são colocados acima do eixo automaticamente |
| `y_range` | `Sequence[float] \| None` | automático `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | intervalo e passo do eixo y; passar uma 2-tupla preenche o passo automaticamente |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | comprimento do eixo x |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | comprimento do eixo y |
| `bar_colors` | `Iterable[str]` | paleta de 5 cores (ver assinatura) | cor da barra; interpola um gradiente automaticamente quando o comprimento difere de `values`; **deve ser uma lista** (passar um `str` foi removido após a v0.17 e emite aviso) |
| `bar_width` | `float` | `0.6` | largura da barra (0~1, fração da célula) |
| `bar_fill_opacity` | `float` | `0.7` | opacidade do preenchimento |
| `bar_stroke_width` | `float` | `3` | largura do contorno da barra |
| `**kwargs` | — | — | repassado para `Axes`: `x_axis_config`, `y_axis_config`, `y_range`, etc. |

Atributos principais: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

Adiciona um rótulo de valor ao topo de cada barra (acima para barras positivas, abaixo para barras negativas). Ele **apenas retorna; não adiciona automaticamente** — você mesmo deve chamar `self.add(...)`. Também não grava em `chart.bar_labels` (esse atributo é `None` na construção); armazene o valor de retorno em uma variável.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (segue a cor de preenchimento da barra) | cor do rótulo |
| `font_size` | `float` | `24` | tamanho da fonte |
| `buff` | `float` | `0.25` | distância em relação à barra |
| `label_constructor` | `type[MathTex]` | `Tex` | classe de texto (passe `MathTex` para uma fonte matemática) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**Atualiza as alturas das barras no lugar** (sem reconstruir o gráfico); é o método central para animações de "crescimento de valor" (`Transform` / `always_redraw`). Os novos `values` não precisam ter o mesmo comprimento dos antigos (entradas extras são ignoradas); uma barra cuja altura antiga era 0 é reconstruída.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | obrigatório | os novos valores das barras |
| `update_colors` | `bool` | `True` | se deve reaplicar o gradiente de `bar_colors` |

## Exemplo 1: Construção + `get_bar_labels`

A construção dispõe as barras e adiciona números ao eixo y e rótulos `bar_names` ao eixo x automaticamente; `get_bar_labels` adicionalmente **retorna** rótulos de valor no topo das barras. O exemplo usa `values` com números negativos para que as barras negativas apontem para baixo automaticamente, e fornece `y_range` apenas como uma 2-tupla para que o passo seja preenchido automaticamente.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        chart = BarChart(values=[-4, 6, -2, 3],   #parâmetro "values": pode ser negativo; barras negativas apontam para baixo automaticamente
                         bar_names=["one", "two", "three", "four"],   #parâmetro "bar_names": rótulos do eixo x
                         y_range=[-7, 9, 2],   #parâmetro "y_range": uma 2-tupla preenche o passo automaticamente
                         y_length=5.5, x_length=10,   #comprimento na tela dos dois eixos
                         x_axis_config={"font_size": 24})   #repassado para Axes: tamanho da fonte dos ticks do eixo x
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": rótulos de valor no topo das barras (apenas retorna; adicione você mesmo)
        win.play(FadeIn(chart), run_time=1.5)   #todo o sistema de coordenadas e as barras aparecem com fade in
        win.play(FadeIn(labels), run_time=0.9)   #os rótulos de valor aparecem com fade in
        win.play(Wait(1.6))   #espera 0,1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz:

- `BarChart` herda de `Axes`; na construção ele transforma `values` em uma fileira de `Rectangle`s (`chart.bars`), com barras negativas desenhadas para baixo; os números dos ticks do eixo y e os rótulos `bar_names` do eixo x são gerados juntos (`label_constructor` usa `Tex` por padrão).
- `get_bar_labels()` então gera um `VGroup` de rótulos de valor no topo de cada barra (na parte inferior para barras negativas) — ele **apenas retorna e não coloca nada na tela automaticamente**; o exemplo faz explicitamente `FadeIn(labels)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> Nota:
>
> - `bar_names` **maior que** `values` **causará índice fora do intervalo** (menor não tem problema).
> - O valor de retorno de `get_bar_labels` não é gravado em `chart.bar_labels` (esse atributo é `None` na construção); armazene-o você mesmo em uma variável antes de colocá-lo na tela.

## Exemplo 2: `change_bar_values` altera as alturas das barras no lugar

`change_bar_values(values)` **altera as alturas das barras no lugar** sem reconstruir o gráfico; executá-lo via `.animate` produz um crescimento / encolhimento suave. O exemplo vai de `[3, 4, 2]` para `[7, 5, 3]` e depois `[1, 2, 9]`.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        chart = BarChart(values=[3, 4, 2],   #alturas iniciais das barras
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #posiciona a legenda abaixo do título
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #o sistema de coordenadas e a legenda aparecem juntos
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": altera as alturas das barras no lugar
                 run_time=1.7)   #transição suave através de .animate
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #altera novamente
        win.play(Wait(1.6))   #espera 0,1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: `change_bar_values` é em si um método síncrono, então chamá-lo diretamente apenas salta no próximo quadro. O exemplo o envolve como animação com `chart.animate.change_bar_values(...)`, de modo que as alturas e cores das barras interpolam continuamente ao longo de 1 segundo.

Esta é a técnica central para animações de "crescimento de valor"; combinada com `always_redraw` / `ValueTracker`, ela pode acompanhar quadro a quadro.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> Nota:
>
> - O comprimento dos novos `values` **não precisa** corresponder ao dos antigos (entradas extras são ignoradas; uma barra cuja altura antiga era 0 é reconstruída).
> - `update_colors=True` (o padrão) reaplica o gradiente de `bar_colors`.

Veja também: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md) · [Áreas e retângulos de Riemann](06-Áreas-e-retângulos-de-Riemann.md)
