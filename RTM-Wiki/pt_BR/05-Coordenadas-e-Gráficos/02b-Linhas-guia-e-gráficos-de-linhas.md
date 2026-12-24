# Linhas-guia e gráficos de linhas

Métodos em `Axes` para anotação de "leitura de gráfico" e para "gráficos de linhas com dados discretos": adicionar linhas-guia horizontais e verticais a uma curva/ponto (`get_vertical_line` etc.) e desenhar um gráfico de linhas a partir de pontos de dados discretos (`plot_line_graph`).

## Métodos

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

Desenha uma linha-guia do eixo x / eixo y até um ponto da cena (uma `DashedLine` por padrão); a anotação mais comum ao "ler um gráfico"; `get_lines_to_point` fornece tanto a linha horizontal quanto a vertical de uma vez.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | obrigatório | o ponto alvo (geralmente de `ax.c2p(...)`) |
| `**kwargs` | — | — | repassados para `get_line_from_axis_to_point`: `line_func` (por exemplo, `Line`), `line_config` (por exemplo, `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **Retorna**: `Line` / `VGroup` (passe-o para `play` ou adicione-o à cena com `add`).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

A versão geral por trás dos dois métodos acima: desenha uma linha do eixo de número `index` até `point`, com uma classe de linha personalizável.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `index` | `int` | obrigatório | `0`=eixo x, `1`=eixo y |
| `point` | `Point3DLike` | obrigatório | ponto alvo |
| `line_func` | `type[Line]` | `DashedLine` | classe de linha, por exemplo, `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | parâmetros passados para `line_func` |
| `color` | `ParsableManimColor \| None` | a cor padrão do mobject | cor da linha |
| `stroke_width` | `float` | `2` | largura do contorno |

> **Retorna**: `Line`.

#### Exemplo: uma linha tracejada vertical / ambas as linhas / a versão geral com uma classe de linha escolhida

Três tipos de linha-guia desenhados um após o outro no mesmo sistema de coordenadas: uma linha tracejada vertical azul do eixo x até um ponto, um par cinza de linhas horizontal e vertical, e uma linha **sólida** verde do eixo y até um ponto (a versão geral com `line_func=Line`).

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # um sistema de coordenadas com números de marcação
        p = ax.c2p(2, 1.5)   # ponto alvo: coordenadas de dados (2, 1.5)
        dot = Dot(p, color=RED)   # o ponto alvo
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": uma linha tracejada vertical do eixo x até o ponto
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": tanto uma linha-guia horizontal quanto uma vertical
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": a versão geral, com uma classe de linha escolhida
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # puxa uma linha sólida do eixo y (index=1) até o ponto
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de descrição do método
        win.play(Create(ax), run_time=1.5)   # desenha o sistema de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # o rótulo de descrição aparece com fade in
        win.play(FadeIn(dot), run_time=0.8)   # o ponto alvo aparece com fade in
        win.play(Create(vline), run_time=1.2)   # a linha tracejada vertical azul cresce do eixo x até o ponto
        win.play(Create(both), run_time=1.2)   # as linhas-guia horizontais e verticais cinzas
        win.play(Create(solid), run_time=1.2)   # a linha sólida verde conecta o eixo y ao ponto
        win.play(Wait(1.6))   # aguarda 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: um ponto vermelho é fixado na coordenada de dados (2, 1.5), e `get_vertical_line` faz uma linha tracejada subir a partir do **eixo x**; `get_lines_to_point` fornece uma linha horizontal e uma vertical em (-3, -1) de uma só vez; por fim, a versão geral `get_line_from_axis_to_point(1, ...)` puxa uma linha **sólida** (`line_func=Line`) do **eixo y** (`index=1`) até (3, -2). Os produtos dos três métodos são objetos comuns da família `Line` que `Create` pode desenhar diretamente.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> Nota:
>
> - A âncora de uma linha-guia é um **ponto da cena**, não uma coordenada de dados: chame `ax.c2p(...)` primeiro e depois passe-o.
> - `get_vertical_line` sempre começa no eixo x; para começar no eixo y, use a versão geral com `index=1`.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

Desenha um gráfico de linhas a partir de **pontos de dados discretos** (não de amostragem de função): cada ponto é convertido com `c2p` e então unido por segmentos retos, e, por padrão, um `Dot` é colocado em cada vértice. Retorna um `VDict`; a polilinha é `line_graph["line_graph"]` e os pontos são `line_graph["vertex_dots"]`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | obrigatório | dados de x |
| `y_values` | `Iterable[float]` | obrigatório | dados de y (devem ter o mesmo comprimento que x) |
| `z_values` | `Iterable[float] \| None` | `None` (todos 0) | dados 3D |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | cor da polilinha |
| `add_vertex_dots` | `bool` | `True` | se deve desenhar os pontos de vértice |
| `vertex_dot_radius` | `float` | `0.08` | raio do ponto |
| `vertex_dot_style` | `dict \| None` | `None` | estilo passado para `Dot` |
| `**kwargs` | — | — | passados para o `VGroup` da polilinha (por exemplo, `stroke_width=4`) |

> **Retorna**: um `VDict` (chave `"line_graph"` para a polilinha, `"vertex_dots"` para os pontos).

#### Exemplo: um gráfico de linhas discreto com `plot_line_graph`

Quatro pontos de dados discretos unidos em uma polilinha dourada (largura do contorno 4), depois os pontos de vértice aparecem com fade in — o "canto" entre os dois segmentos é o próprio ponto de dados.

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # um sistema de coordenadas do primeiro quadrante
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": une pontos de dados discretos (não amostragem de função)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # parâmetros "line_color"/"stroke_width": cor da polilinha e largura do contorno
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de descrição dos parâmetros
        win.play(Create(ax), run_time=1.3)   # desenha o sistema de coordenadas
        win.play(FadeIn(lab), run_time=0.8)   # o rótulo de descrição aparece com fade in
        win.play(Create(lg["line_graph"]), run_time=1.7)   # a própria polilinha (a chave "line_graph" do VDict retornado)
        win.play(FadeIn(lg["vertex_dots"]), run_time=1.0)   # os pontos de vértice (a chave "vertex_dots")
        win.play(Wait(1.6))   # aguarda 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `plot_line_graph` recebe os quatro pontos de dados `(0,1) (1.5,3) (2.8,4) (4,2.5)`, converte cada um com `c2p` e os une com segmentos retos — ele desenha uma **polilinha discreta** e não faz interpolação entre os pontos, então os "cantos" são os próprios pontos de dados. O valor de retorno é um `VDict`: pegue a polilinha em `lg["line_graph"]` e os pontos de vértice em `lg["vertex_dots"]`, e os dois podem ser animados separadamente (o exemplo desenha a linha primeiro e acende os pontos depois).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> Nota: `x_values`/`y_values` devem ter o mesmo comprimento (internamente `zip(strict=True)`, uma incompatibilidade levanta `ValueError`); para uma curva suave, use [`ax.plot`](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md) em vez disso.

---

Veja também: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md) · [Rótulos de gráfico e linhas auxiliares](05b-Rótulos-de-gráficos-e-linhas-auxiliares.md)
