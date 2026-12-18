# Plotando curvas de funções (plot e curvas paramétricas)

Como desenhar os dois tipos de curva, `y = f(x)` e equações paramétricas: `ax.plot` amostra e plota sobre um sistema de coordenadas (ele suporta `discontinuities` para declarar pontos de descontinuidade), `FunctionGraph` desenha diretamente sem sistema de coordenadas, e `plot_parametric_curve` desenha curvas paramétricas como figuras de Lissajous. Áreas/retângulos de Riemann estão em [Áreas e retângulos de Riemann](06-Áreas-e-retângulos-de-Riemann.md), e rótulos de plot estão em 05b/05c.

> Nota: o código-fonte **não** possui aliases de tutoriais antigos como `ax.get_graph(...)` ou `plot_area`; o único ponto de entrada é `ax.plot(...)`.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

Ele amostra ao longo de `x_range` e converte para pontos de tela através de `coords_to_point`, retornando um `ParametricFunction`. O `**kwargs` vai para `ParametricFunction`; os mais comuns são as últimas 5 linhas da tabela abaixo.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | obrigatório | ex.: `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = todo o eixo x | `[x_min, x_max]` ou `[x_min, x_max, x_step]`; `x_step` é o **passo de amostragem** (não um tick), e quanto menor ele for, mais suave e mais lento |
| `use_vectorized` | `bool` | `False` | defina como `True` quando a função aceita entrada em array, um grande ganho de velocidade |
| `colorscale` | sequência de cores / sequência `(color, pivot)` \| `None` | `None` | coloração em gradiente pelo valor de y; **deve ser passado junto com `x_range`**, caso contrário um `TypeError` é lançado |
| `colorscale_axis` | `int` | `1` | o eixo que o gradiente segue: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | cor da curva (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | valores de x dos pontos de descontinuidade, ex.: `[-2, 2]`; sem eles uma linha vertical se junta através |
| `dt` | `float` | `1e-8` | tolerância em torno de uma descontinuidade, geralmente escrita `0.1` |
| `use_smoothing` | `bool` | `True` | se deve suavizar (desligá-la é mais fiel quando há poucos pontos ou a função é muito íngreme) |
| `stroke_width` | `float` | herdado | largura da linha |

> **Retorna**: um `ParametricFunction`; `graph.underlying_function` (a função original), `graph.t_min`/`graph.t_max` (o intervalo de amostragem, usado por `get_area` e similares).

#### Exemplo: declarando descontinuidades com `discontinuities`/`dt`

A mesma função com uma assíntota vertical é desenhada duas vezes: a versão vermelha sem descontinuidades declaradas é "emendada" por uma linha vertical em `-2` e `2` (o jeito errado), enquanto a versão verde com `discontinuities=[-2, 2], dt=0.1` quebra nas descontinuidades (o jeito certo).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # sistema de coordenadas com grade
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # assíntotas verticais em -2 e 2; limite y a ±60 antes: perto dos polos o ponto flutuante produz valores enormes de 1e14 que não podem ser desenhados
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo com o resumo dos parâmetros
        win.play(Create(ax), run_time=1.3)   # desenha a grade de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # o rótulo de resumo aparece com fade in

        bad = ax.plot(f, color=RED)   # sem pontos de descontinuidade declarados: em -2 e 2 uma linha vertical "os emenda"
        win.play(Create(bad), run_time=1.7)   # veja primeiro o jeito errado
        win.play(FadeOut(bad), run_time=0.9)   # remove o jeito errado

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # parâmetros "discontinuities"/"dt": declare os pontos de descontinuidade e a tolerância
                       color=GREEN, use_smoothing=False)   # parâmetro "use_smoothing": desligar a suavização em trechos íngremes é mais fiel
        win.play(Create(good), run_time=2.0)   # agora veja o jeito certo
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro desenha a versão vermelha "sem pontos de descontinuidade declarados" — as amostras são positivas de um lado da assíntota e negativas do outro, e uma linha reta as une numa linha vertical que cruza o quadro, o que é o clássico jeito errado. Depois que o `FadeOut` a remove, a versão verde é desenhada: `discontinuities=[-2, 2]` declara os dois pontos de descontinuidade e `dt=0.1` dá a tolerância de salto, então a curva realmente quebra nas descontinuidades; além disso, `use_smoothing=False` nos trechos íngremes impede que a suavização de Bézier arredonde o canto acentuado.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> Nota:
>
> - **uma função assintótica deve ter um limite superior em seus valores de y** (o `max(-60, min(60, ...))` do exemplo) — perto de um polo o ponto flutuante produz valores enormes da ordem de `1e14`, e desenhá-los diretamente sempre dá errado.
> - o padrão de `dt` de `1e-8` é pequeno demais; na prática escreva `0.1`.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

Ele desenha `y = f(x)` diretamente sem um sistema de coordenadas (por padrão cobrindo toda a largura da tela), o que serve para cenas que não mostram eixos, como "comparar duas funções".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | obrigatório | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | intervalo de amostragem (o terceiro item é o passo) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | cor da curva |
| `**kwargs` | — | — | repassado para `ParametricFunction` (`discontinuities`, `use_smoothing`…) |

#### Exemplo: comparação entre cosseno e seno

Nenhum sistema de coordenadas é criado; dois `FunctionGraph`s são sobrepostos diretamente: `cos(3t)` em azul e `sin(3t)` em verde, visivelmente defasados em meia célula da grade.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # curva do cosseno
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # curva do seno
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # rótulo com o resumo do método
        win.play(Create(g1), run_time=1.6)   # desenha a curva do cosseno
        win.play(Create(g2), run_time=1.6)   # desenha a curva do seno (defasada em meia célula da grade)
        win.play(FadeIn(lab), run_time=0.9)   # o rótulo de resumo aparece com fade in
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `FunctionGraph` não precisa de sistema de coordenadas — basta dar a ele uma função de `t` para `y` e ele desenha a linha; `x_range=[-4, 4]` limita o intervalo de amostragem (sem ele, toda a largura da tela é usada). As duas linhas são `Create`adas uma após a outra em cores diferentes, e a diferença de fase de meia célula é óbvia à primeira vista.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> Nota: o `x_range` de `FunctionGraph` é um **intervalo de amostragem**, não coordenadas de dados (ele não tem nenhuma noção de sistema de coordenadas); para ticks e uma grade, use `ax.plot` no lugar.

## ParametricFunction (apenas tabela)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

A classe subjacente para curvas paramétricas: `function(t) -> (x, y, z)`. Ela pode desenhar curvas paramétricas como figuras de Lissajous por conta própria, e também é o que `Axes.plot` retorna.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | obrigatório | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` ou `(t_min, t_max, step)`; um step ausente é preenchido como `0.01` |
| `scaling` | `_ScaleBase` | `LinearBase()` | escalonamento do parâmetro (um eixo logarítmico herda o escalonamento do eixo automaticamente) |
| `dt` | `float` | `1e-8` | tolerância de descontinuidade |
| `discontinuities` | `Iterable[float] \| None` | `None` | pontos de descontinuidade no parâmetro t |
| `use_smoothing` | `bool` | `True` | se deve suavizar |
| `use_vectorized` | `bool` | `False` | se deve passar o array t inteiro para a função (formato de saída `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | repassado para `VMobject` (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

Desenha uma curva paramétrica dentro de um sistema de coordenadas: a função retorna **coordenadas de dados** e `c2p` é aplicado internamente; use-o para equações paramétricas como cardioides e figuras de Lissajous.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | obrigatório | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | se a função suporta vetorização |
| `**kwargs` | — | — | repassado para `ParametricFunction`; **`t_range` também é passado por aqui** (ex.: `t_range=[0, 2*PI]`) |

#### Exemplo: desenhando uma curva de Lissajous a partir de uma equação paramétrica com `t_range`

Num sistema de coordenadas enquadrado como um quadrado, `np.array([sin(3t), sin(4t), 0])` desenha uma curva de Lissajous, com `t_range=[0, TAU]` passado através de `**kwargs`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # enquadramento quadrado, para a figura de Lissajous não ser distorcida
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": desenha uma curva a partir de uma equação paramétrica
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # o parâmetro "t_range" é passado via **kwargs
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # rótulo com o resumo dos parâmetros
        win.play(Create(ax), run_time=1.2)   # desenha o sistema de coordenadas
        win.play(Create(curve), run_time=2.3)   # desenha a curva de Lissajous
        win.play(FadeIn(lab), run_time=0.9)   # o rótulo de resumo aparece com fade in
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `x_length=y_length=6` combinado com o intervalo `[-2,2]²` faz as escalas de x e y serem iguais, o que é a chave para não distorcer a figura de Lissajous. A função retorna **coordenadas de dados** `np.array([sin(3t), sin(4t), 0])`, e `plot_parametric_curve` aplica `c2p` internamente; `t_range=[0, TAU]` passa por `**kwargs` e é repassado para `ParametricFunction`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> Nota:
>
> - a função de `plot_parametric_curve` retorna **coordenadas de dados** (um `np.array` de três itens), diferente de `ParametricFunction`, que retorna coordenadas de cena diretamente.
> - não escreva `t_range` nos parâmetros da função; passe-o através de `**kwargs`.

---

Veja também: [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Rótulos de plot e linhas auxiliares](05b-Rótulos-de-gráficos-e-linhas-auxiliares.md) · [Derivadas, antiderivadas e tangentes](05c-Derivadas-antiderivadas-e-tangentes.md) · [Áreas e retângulos de Riemann](06-Áreas-e-retângulos-de-Riemann.md)
