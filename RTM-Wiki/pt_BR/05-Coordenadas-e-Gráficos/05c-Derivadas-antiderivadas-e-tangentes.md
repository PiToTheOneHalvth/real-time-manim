# Derivadas, antiderivadas e tangentes

Esta seção aborda a conversão de coordenadas em uma curva e o trio de cálculo:

- `input_to_graph_point` / `input_to_graph_coords` transformam um valor x em um ponto de tela / coordenadas de dados na curva;
- `plot_derivative_graph` diferencia numericamente e desenha `f'`;
- `plot_antiderivative_graph` integra numericamente e desenha `F`;
- `slope_of_tangent` / `angle_of_tangent` fornecem a inclinação e o ângulo da tangente em qualquer ponto.

Curvas implícitas e grupos de secantes estão em [Rótulos de plotagem e linhas auxiliares](05b-Rótulos-de-gráficos-e-linhas-auxiliares.md).

> Nota: estes são todos métodos **numéricos** — a derivada usa diferenças finitas e a antiderivada, a regra do trapézio; não há diferenciação simbólica. O parâmetro `graph` deve ser o valor de retorno de `ax.plot`, pois os métodos leem sua função de amostragem internamente.

## Axes.input_to_graph_point (alias i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

Retorna o **ponto de tela** (coordenadas da cena) em x na curva; comumente usado para posicionar um `Dot` ou calcular distâncias.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o valor de entrada x |
| `graph` | `ParametricFunction \| VMobject` | obrigatório | o valor de retorno de `ax.plot` |

#### Exemplo: obtendo pontos em uma curva com `i2gp` / `i2gc`

Desenhe `y=x²` em um `NumberPlane` com uma grade:

- `input_to_graph_point(x=1.6)` obtém o ponto de tela e posiciona um ponto amarelo e um rótulo;
- `input_to_graph_coords(x=2.0)` obtém as coordenadas de dados, lê-as de volta e exibe `(2.0, 4.0)`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # sistema de coordenadas com uma grade
                         background_line_style={"stroke_opacity": 0.4})   # atenua as linhas da grade para que não roubem a cena
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # a parábola y=x²
        lab = MathTex(r"\mathrm{i2gp}(x)\to\text{screen point}\;\; \mathrm{i2gc}(x)\to\text{data coords}",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # rótulo-resumo dos métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and label arrive together
        win.play(Create(curve), run_time=1.5)   #draw the parabola
        x0 = 1.6   #x=1.6: at PI y≈9.87 is outside y_range, the dot would float off-frame
        pos = ax.input_to_graph_point(x=x0, graph=curve)   #"input_to_graph_point" (alias i2gp): the screen point at x

        dot = Dot(pos, color=YELLOW)   # com o ponto de tela em mãos, posicione um Dot diretamente
        tag = MathTex(r"\mathrm{i2gp}(%.1f)" % x0, font_size=32, color=YELLOW).next_to(dot, UR, buff=0.2)
        slope = 2 * x0   #derivative of f(x)=x², used to draw this tangent
        tan = Line(ax.c2p(x0 - 0.7, x0**2 - 0.7 * slope),
                   ax.c2p(x0 + 0.7, x0**2 + 0.7 * slope),
                   color=TEAL)   #tangent line at that point
        win.play(FadeIn(dot), FadeIn(tag), Create(tan), run_time=0.9)   #dot, label and tangent fade in

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (alias i2gc): as coordenadas de dados em x
        tag2 = MathTex(r"\mathrm{i2gc}(2.0)=(%.1f,\, %.1f)" % tuple(coords),   # mostra as coordenadas de dados lidas de volta
                       font_size=32, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.9)   # as coordenadas de dados lidas de volta aparecem com fade in
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- `i2gp(1.6)` “fixa um ponto” diretamente na curva — internamente, ele pega o valor amostrado da curva em `PI` e o passa por `c2p` para obter as coordenadas de tela; o valor de retorno pode ser passado para `Dot` / `next_to`.
- `i2gc(2.0)` faz o caminho inverso, convertendo o ponto de tela de volta em **coordenadas de dados** `(2, 4)`; o exemplo o formata com `%.1f` e o exibe ao lado do ponto, verificando `2²=4`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> Nota: `i2gp` retorna coordenadas da cena (você pode fazer `Dot(pos)` diretamente) e `i2gc` retorna coordenadas de dados (uma tupla `(x, y)`); não confunda os dois.

## Axes.input_to_graph_coords (alias i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

Retorna as **coordenadas de dados** `(x, y)` em x na curva (não um ponto de tela), para ler de volta os valores reais na curva.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o valor de entrada x |
| `graph` | `ParametricFunction` | obrigatório | o valor de retorno de `ax.plot` |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

Diferencia a curva numericamente e retorna a curva derivada (no mesmo enquadramento da curva original).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | a curva que está sendo diferenciada |
| `color` | `ParsableManimColor` | `GREEN` | cor da curva derivada |
| `**kwargs` | — | — | passado para `ParametricFunction` |

#### Exemplo: curvas de derivada e antiderivada

Três linhas são desenhadas no mesmo sistema de coordenadas:

- a função original `x²` (roxa);
- a derivada numérica `2x` (verde, uma reta passando pela origem);
- a antiderivada numérica `x³/3` (laranja, a regra do trapézio integrando de 0 a x, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # enquadramento que envolve as três curvas
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # a curva original y=x²
        lab = MathTex(r"f=x^2\ \ \ f'=2x\ \ \ F=x^3\text{/}3\ \ \ y_{\mathrm{intercept}}=0",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # rótulo-resumo dos métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(c1), run_time=1.3)   # desenha a curva original

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": diferenciação numérica, desenhando 2x
        win.play(Create(c2), run_time=1.3)   # desenha a derivada (uma reta passando pela origem)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": a regra do trapézio integrando de 0 a x
                                           color=ORANGE)   # parâmetro "y_intercept": a constante de integração (o intercepto no eixo y)
        win.play(Create(c3), run_time=1.6)   # desenha a antiderivada x³/3
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- `plot_derivative_graph(c1)` faz uma diferença central `(f(x+h)-f(x-h))/2h` nos pontos amostrados de `c1`; a derivada de `x²` é exatamente a reta passando pela origem, `2x`.
- `plot_antiderivative_graph(c1, y_intercept=0)` integra de 0 até cada x com a regra do trapézio. `y_intercept` é a constante de integração — mude-o para `0.5` e toda a linha laranja se desloca 0,5 para cima em paralelo.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> Nota:
>
> - a derivada e a antiderivada são ambas resultados **numéricos**, então há erros onde a curva é íngreme ou descontínua.
> - a integração de `plot_antiderivative_graph` sempre começa no x mínimo; `y_intercept` apenas a desloca verticalmente.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

Integra a curva numericamente com a regra do trapézio e retorna a curva antiderivada.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | a curva que está sendo integrada |
| `y_intercept` | `float` | `0` | a constante de integração (o intercepto no eixo y) |
| `samples` | `int` | `50` | número de amostras de integração; quanto maior, maior a precisão e mais lento o cálculo |
| `use_vectorized` | `bool` | `False` | defina como `True` para acelerar quando a função aceita entrada em array |
| `**kwargs` | — | — | passado para `ParametricFunction` |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

Retorna a inclinação da tangente em x na curva (uma diferença numérica), que pode ser passada diretamente para `Line` para desenhar a tangente.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o x do ponto de tangência |
| `graph` | `ParametricFunction` | obrigatório | a curva alvo |
| `**kwargs` | — | — | passado para a diferença subjacente (por exemplo, `dx`) |

#### Exemplo: uma tangente dinâmica com `slope_of_tangent` + `angle_of_tangent`

Três tangentes são desenhadas em x=-2/0/2 na parábola suave `f=0.25x²+1`:

- `slope_of_tangent` fornece a inclinação, os dois pontos extremos são extrapolados com uma meia-extensão de 1.6, e eles são unidos em um segmento de tangente verde;
- a leitura de `angle_of_tangent` (em radianos) é mostrada ao lado do ponto de tangência junto com a inclinação.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # enquadramento da parábola suave
        f = lambda x: 0.25 * x**2 + 1   # uma parábola mais suave, para que as tangentes não fiquem íngremes demais
        curve = ax.plot(f, color=PURPLE_B)   # a curva original
        lab = VGroup(
            Text("slope_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x) +", font_size=32, color=GREY_B),
            Text("angle_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.08).to_edge(DOWN)   # rótulo-resumo dos métodos
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(curve), run_time=1.5)   # desenha a curva

        readouts = VGroup()
        for i, x0 in enumerate((-2, 0, 2)):   # draw a tangent at three positions
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": a inclinação da tangente, numericamente
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": o ângulo entre a tangente e o eixo x (radianos)
            p = ax.c2p(x0, f(x0))   # o ponto de tangência
            half = 1.6   # metade do comprimento da tangente (unidades de dados)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # extrapola os dois pontos extremos a partir da inclinação
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # o segmento de tangente
            tag = MathTex(r"x=%+d,\ \mathrm{slope}=%.1f,\ \mathrm{ang}=%.2f\ \mathrm{rad}" % (x0, s, ang),   # show the slope and the angle together
                          font_size=26, color=GREY_B)
            readouts.add(tag)
            readouts.arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(UR, buff=0.35).shift(DOWN * 0.9)   #readouts in the free right column, clear of the curve
            win.play(Create(tline), FadeIn(tag), run_time=1.0)   # a tangente e a leitura entram
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o segmento de tangente é **construído manualmente**. Depois que `slope_of_tangent` fornece a inclinação `s`, o código extrapola para a esquerda e para a direita a partir do ponto de tangência por `half=1.6` em coordenadas de dados (`y = f(x0) + s·Δx`), então converte para pontos de tela com `c2p` e os une em uma `Line`; `angle_of_tangent` retorna radianos (`atan(s)`) e é incorporado ao texto da leitura junto com a inclinação.

Em x=0 a inclinação é 0 e a tangente é horizontal; em x=±2 as duas são simétricas e opostas.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> Nota:
>
> - `slope_of_tangent` retorna a **inclinação em dados** (dy/dx); não há problema em usá-la diretamente para extrapolar coordenadas de dados, mas não a use como inclinação de tela (ela fica distorcida quando as escalas x/y diferem).
> - `angle_of_tangent` está em radianos.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

Retorna o ângulo (em radianos) entre a tangente à curva em x e o eixo x, `atan(slope_of_tangent(x))`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o x do ponto de tangência |
| `graph` | `ParametricFunction` | obrigatório | a curva alvo |
| `dx` | `float` | `1e-8` | passo da diferença |

---

Veja também: [Gráficos de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md) · [Rótulos de plotagem e linhas auxiliares](05b-Rótulos-de-gráficos-e-linhas-auxiliares.md) · [Áreas e retângulos de Riemann](06-Áreas-e-retângulos-de-Riemann.md)
