# Rótulos de gráficos e linhas auxiliares

Esta seção aborda como anotar e auxiliar uma curva desenhada por `ax.plot`:

- `plot_implicit_curve` desenha a curva implícita `f(x,y)=0`;
- `get_graph_label` / `get_T_label` posicionam rótulos e marcadores triangulares na curva;
- `get_vertical_lines_to_graph` puxa linhas tracejadas verticais do eixo x até a curva;
- `get_secant_slope_group` monta um grupo Δx / Δy / linha secante.

Tangentes e derivadas estão em [Derivadas, antiderivadas e tangentes](05c-Derivadas-antiderivadas-e-tangentes.md).

> Nota: todos esses métodos pertencem a `Axes` (e a subclasses como `NumberPlane`), portanto é preciso que exista primeiro um sistema de coordenadas. Além disso, o parâmetro `graph` deve ser o valor de retorno de `ax.plot(...)`, porque os métodos leem internamente a função de amostragem dele.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

Ele encontra a curva de nível de `f(x, y) = 0` e retorna um `ImplicitFunction`. Uma quadtree subdivide recursivamente a região de amostragem; `min_depth` é a profundidade mínima de recursão e `max_quads` o número máximo de blocos de subdivisão.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | obrigatório | ex.: `lambda x, y: x**2 + y**2 - 4`, para encontrar a curva de nível zero |
| `min_depth` | `int` | `5` | profundidade mínima da quadtree; quanto menor, mais rápido e mais grosseiro |
| `max_quads` | `int` | `1500` | número máximo de blocos de subdivisão, para impedir que uma função patológica exploda |
| `**kwargs` | — | — | repassados para a curva (`color`, `stroke_width`…) |

#### Exemplo: desenhando um círculo implícito com `plot_implicit_curve`

O enquadramento do sistema de coordenadas corresponde ao raio 2 (`x_range=[-3,3]`, `y_range=[-2,2]`), e a curva de nível de `x²+y²-4=0` é a circunferência de raio 2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # intervalo corresponde ao raio 2
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": a curva de nível de f(x,y)=0
                                        color=TEAL, min_depth=8, max_quads=6000)   # x²+y²=4, i.e. the circle of radius 2
        lab = VGroup(
            Text("plot_implicit_curve", font_size=24, color=GREY_B),
            MathTex(r"(x^2+y^2-4=0)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # rótulo resumindo os parâmetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(circle), run_time=2.0)   # desenha a circunferência implícita
        win.play(Wait(1.6))   # espera 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `plot_implicit_curve` não precisa de um intervalo em x. Dentro da região de enquadramento ele executa uma subdivisão por quadtree sobre `f(x,y)`, dividindo pela metade os blocos cujo sinal muda até `min_depth`, e então une os pontos de fronteira em uma curva de nível. Note que o enquadramento (`x_range` / `y_range`) deve conseguir envolver toda a curva, caso contrário apenas a parte visível é desenhada.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> Nota:
>
> - `plot_implicit_curve` só avalia dentro da região de enquadramento do sistema de coordenadas; a parte da curva além do enquadramento não é desenhada.
> - ele retorna um `ImplicitFunction`, que **não** pode ser passado a métodos como `get_area` / `plot_derivative_graph` que exigem uma função analítica.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

Ele posiciona um rótulo no `x_val` dado sobre a curva (renderizado como `MathTex` por padrão), opcionalmente adicionando ao mesmo tempo um ponto na curva.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | o valor de retorno de `ax.plot` |
| `label` | `float \| str \| VMobject` | `"f(x)"` | conteúdo do rótulo (uma string é renderizada via `MathTex`) |
| `x_val` | `float \| None` | `None` → o ponto médio da curva | o x em que o rótulo fica |
| `direction` | `Sequence[float]` | `RIGHT` | a direção do rótulo em relação ao ponto, ex.: `DL` (inferior esquerdo) |
| `buff` | `float` | `MED_SMALL_BUFF` | espaçamento entre o rótulo e o ponto |
| `color` | `ParsableManimColor \| None` | `None` → a cor da curva | cor do rótulo |
| `dot` | `bool` | `False` | se também adiciona um ponto na curva |
| `dot_config` | `dict \| None` | `None` | configuração do ponto (`radius`, `color`…) |

#### Exemplo: rótulos de curva com `get_graph_label` + `get_T_label`

Dois tipos de anotação são demonstrados na parábola `y=x²`:

- `get_graph_label(x_val=-2, direction=DL, dot=True)` coloca um rótulo "x²" no canto inferior esquerdo e adiciona um ponto;
- `get_T_label(x_val=2.2, label="x-value")` monta um grupo de marcadores de triângulo + linha vertical + texto em x=4.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-2.8, 2.8, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # enquadramento da parábola
        curve = ax.plot(lambda x: x**2, x_range=[-2.6, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_graph_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=-2", font_size=32, color=GREY_B),
            Text(") + get_T_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=2.2", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # rótulo resumindo os parâmetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(curve), run_time=1.5)   # desenha a parábola

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": coloca um rótulo em x=-2 na curva
                                   direction=DL, dot=True)   # parâmetro "dot": também adiciona um ponto na curva
        win.play(FadeIn(label), run_time=1.0)   # o rótulo e o ponto aparecem em fade

        t_label = ax.get_T_label(x_val=2.2, graph=curve,   # "get_T_label": o grupo de marcadores em x=4
                                 label="x-value")   # triângulo + linha vertical + rótulo de texto
        win.play(FadeIn(t_label), run_time=1.0)   # o grupo de marcadores T aparece em fade
        win.play(Wait(1.6))   # espera 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: ambas as anotações são "construir primeiro, animar depois".

- `get_graph_label` produz o rótulo com `MathTex("x^2")` e então aplica `next_to` ao ponto em x=-2 na curva; `direction=DL` define a direção de posicionamento e `dot=True` fixa também um ponto na curva.
- `get_T_label` retorna um `VGroup` (triângulo + linha vertical puxada do eixo x até a curva + texto), e um único `FadeIn` traz o grupo inteiro para a tela.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> Nota:
>
> - o `label` de `get_graph_label` passa por `MathTex` (LaTeX real por padrão; compilado pelo backend Typst quando o extra `real-time-manim[typst]` está instalado e `RTM_TYPST=0` não está definido), então escreva `x^2` em vez de `x²`.
> - o triângulo de `get_T_label` fica sobre o eixo x e o texto ao lado da linha; os `color` deles são separados e são controlados com `triangle_color` / `label_color`.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

Ele monta o grupo de marcadores completo "triângulo no eixo x + linha vertical + rótulo de texto", comumente usado para apontar o ponto da curva correspondente a um valor de x.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_val` | `float` | obrigatório | o x em que o marcador fica |
| `graph` | `ParametricFunction` | obrigatório | a curva até a qual a linha vertical é puxada |
| `label` | `float \| str \| Mobject \| None` | `None` → sem texto | rótulo de texto (uma string passa por `MathTex`) |
| `label_color` | `ParsableManimColor \| None` | `None` | cor do texto |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | tamanho do triângulo |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | cor do triângulo |
| `line_func` | `type[Line]` | `Line` | tipo da linha vertical; pode ser trocado por `DashedLine` |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | cor da linha vertical |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

Em `(x, f(x))` ele monta um grupo: segmento horizontal Δx + segmento vertical Δy + rótulos de texto opcionais + a linha secante; use-o diretamente ao explicar "inclinação da secante = Δy/Δx".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o x inicial da secante |
| `graph` | `ParametricFunction` | obrigatório | a curva alvo |
| `dx` | `float \| None` | `None` → 10% do comprimento do eixo x | incremento horizontal |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | cor do segmento Δx |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → o mesmo que `dx` | cor do segmento Δy |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | rótulos de texto ao lado dos segmentos |
| `include_secant_line` | `bool` | `True` | se inclui a própria linha secante |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | cor da linha secante |
| `secant_line_length` | `float` | `10` | comprimento da linha secante (unidades de cena) |

#### Exemplo: `get_vertical_lines_to_graph` + grupo da secante

Primeiro `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` puxa 9 linhas tracejadas verticais cinzas uniformemente espaçadas até a curva, para mostrar as posições de amostragem; em seguida `FadeOut` as remove, e por fim um grupo da secante com Δx=1 é construído em x=2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-1, 3.2, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # enquadramento da parábola
        curve = ax.plot(lambda x: x**2, x_range=[-1, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_vertical_lines_to_graph(9) + secant(", font_size=24, color=GREY_B),
            MathTex("dx=1", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # rótulo resumindo os parâmetros
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(curve), run_time=1.5)   # desenha a parábola

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 2.4],   # "get_vertical_lines_to_graph": puxa linhas tracejadas verticais uniformemente até a curva
                                                num_lines=9, color=GREY)   # parâmetro "num_lines": número de linhas tracejadas
        win.play(Create(vlines), run_time=1.2)   # desenha o grupo de linhas tracejadas verticais
        win.play(FadeOut(vlines), run_time=0.8)   # remove as linhas tracejadas para abrir espaço para o grupo da secante

        group = ax.get_secant_slope_group(x=1.6, graph=curve, dx=0.6,   # "get_secant_slope_group": linha horizontal Δx + linha vertical Δy + linha secante como um único grupo
                                          dx_label="dx", dy_label="dy",   # parâmetros "dx_label"/"dy_label": rótulos ao lado das linhas
                                          secant_line_color=GREEN, secant_line_length=4)   # parâmetros "secant_line_color"/"secant_line_length": estilo da linha secante
        win.play(FadeIn(group), run_time=1.5)   # o grupo da secante aparece em fade
        win.play(Wait(1.6))   # espera 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- `get_vertical_lines_to_graph` pega `num_lines=9` linhas com espaçamento igual dentro de `x_range=[0,4]`, cada uma puxada verticalmente do eixo x até a curva (`**kwargs` repassa o estilo, ex.: `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)` monta um `VGroup` — o segmento horizontal [2,3], o segmento vertical [f(2),f(3)], os textos "dx"/"dy" e a linha secante verde — e `FadeIn` traz o grupo inteiro para a tela.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> Nota:
>
> - o `secant_line_length` de `get_secant_slope_group` está em **unidades de cena**, não em unidades de dados; dê a ele um valor pequeno (ex.: 4) para que não saia da tela.
> - `dx_label` / `dy_label` passam por `MathTex`.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

Ele puxa linhas tracejadas verticais uniformemente do eixo x até a curva, para marcar as posições de amostragem.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | a curva alvo |
| `x_range` | `Sequence[float] \| None` | `None` → o intervalo completo da curva | `[x_min, x_max]`, o intervalo em que os segmentos são distribuídos |
| `num_lines` | `int` | `20` | número de linhas |
| `**kwargs` | — | — | repassados para cada `DashedLine` (`color`, `stroke_width`…) |

---

Veja também: [Gráficos de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md) · [Derivadas, antiderivadas e tangentes](05c-Derivadas-antiderivadas-e-tangentes.md) · [Áreas e retângulos de Riemann](06-Áreas-e-retângulos-de-Riemann.md)
