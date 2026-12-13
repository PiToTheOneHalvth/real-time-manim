# Áreas e retângulos de Riemann

Esta seção aborda a área sob uma curva e a aproximação de integrais:

- `get_area` produz a área preenchida da curva até o eixo x (ou até outra curva);
- `get_riemann_rectangles` produz o grupo de retângulos da soma de Riemann (amostragem à esquerda / à direita / no ponto médio).

Tangentes e derivadas estão em [Derivadas, antiderivadas e tangentes](05c-Derivadas-antiderivadas-e-tangentes.md).

> Nota:
>
> - ambos os métodos exigem que `graph` seja o valor de retorno de `ax.plot`; internamente eles leem sua função de amostragem e `t_min` / `t_max`.
> - o sinal da área é tratado automaticamente — quando a curva está abaixo do eixo x, `get_riemann_rectangles` inverte a cor para mostrar a área negativa.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

Retorna um `Polygon` representando a área sob a curva dentro de `x_range` (ou a área entre duas curvas).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | a curva alvo |
| `x_range` | `tuple[float, float] \| None` | `None` → o intervalo completo da curva | o intervalo em x da área |
| `color` | cor única / sequência de cores | `(BLUE, GREEN)` | uma lista cria um gradiente ao longo de x |
| `opacity` | `float` | `0.3` | opacidade do preenchimento |
| `bounded_graph` | `ParametricFunction \| None` | `None` | curva de limite superior; uma vez fornecida, a área fica **entre** as duas curvas |
| `**kwargs` | — | — | passados para `Polygon` |

#### Exemplo: área sob uma curva com `get_area`

Dois tipos de área são demonstrados em sequência na parábola `0.5x²-0.5`:

- primeiro a área com gradiente verde de `[0,2]` até o eixo x;
- após removê-la, a reta `y=3` é adicionada e a área entre duas curvas de `bounded_graph` é demonstrada.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # sistema de coordenadas com marcações numéricas
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # a parábola
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo resumindo os parâmetros
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(quad), run_time=0.7)   # desenha a parábola

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": a área sob a curva até o eixo x
                           color=(GREEN_B, GREEN_D), opacity=1)   # parâmetros "color"/"opacity": cor única, lista de gradiente e opacidade
        win.play(FadeIn(area), run_time=0.6)   # a área com gradiente verde entra com fade
        win.play(FadeOut(area), run_time=0.3)   # remove-a para abrir espaço para a demonstração entre duas curvas

        bound = ax.plot(lambda x: 3, color=RED)   # a segunda curva y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" mais "bounded_graph": a área entre as duas curvas
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.4)   # desenha a linha de limite superior
        win.play(FadeIn(area2), run_time=0.6)   # a área entre as duas linhas entra com fade
        win.play(Wait(0.6))   # aguarda 0.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- o primeiro `get_area` não recebe `bounded_graph`, então a área é a que fica entre a curva e o eixo x; passar uma lista de cores `color=(GREEN_B, GREEN_D)` cria um gradiente ao longo de x, e `opacity=1` a deixa sólida.
- o segundo primeiro desenha o limite superior `y=3`, depois `bounded_graph=bound` muda a região de integração para entre as duas curvas (a curva embaixo, a reta em cima), e `opacity=0.6` mantém um pouco de transparência.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> Nota:
>
> - `bounded_graph` deve ficar **acima** de `graph`, caso contrário a área fica negativa e a direção se inverte.
> - `get_area` retorna um `Polygon`, que pode ser envolvido em animações `FadeIn` / `Transform`.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

Produz o grupo de retângulos da soma de Riemann (um `VGroup`), dividido em células por `dx` e com alturas definidas pela amostragem conforme `input_sample_type`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | obrigatório | a curva sendo aproximada |
| `x_range` | `Sequence[float] \| None` | `None` → o intervalo completo da curva | o intervalo sobre o qual os retângulos são distribuídos |
| `dx` | `float` | `0.1` | largura do retângulo (unidades de dados) |
| `input_sample_type` | `str` | `"left"` | ponto de amostragem: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | largura do contorno do retângulo |
| `stroke_color` | `ParsableManimColor` | `BLACK` | cor do contorno |
| `fill_opacity` | `float` | `1` | opacidade do preenchimento |
| `color` | cor / sequência de cores | `(BLUE, GREEN)` | cor única ou gradiente (interpolado pela posição) |
| `show_signed_area` | `bool` | `True` | inverte a cor para mostrar a área negativa quando a curva está abaixo do eixo x |
| `bounded_graph` | `ParametricFunction \| None` | `None` | retângulos de Riemann entre duas curvas |
| `blend` | `bool` | `False` | se retângulos vizinhos misturam suas cores |
| `width_scale_factor` | `float` | `1.001` | fator de ajuste fino da largura do retângulo (removendo emendas no contorno) |

#### Exemplo: aproximação por soma de Riemann com `get_riemann_rectangles`

Duas versões de retângulos são desenhadas para a mesma parábola:

- `dx=0.25` com amostragem pela extremidade esquerda (amarelo, área negativa com cor invertida automaticamente);
- após removê-los, `dx=0.5` com amostragem pelo ponto médio + um gradiente `(BLUE, GREEN)`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # sistema de coordenadas com marcações numéricas
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # a parábola sendo aproximada
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo resumindo os parâmetros
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # o sistema de coordenadas e o rótulo entram juntos
        win.play(Create(quad), run_time=0.7)   # desenha a parábola

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": o grupo de retângulos da soma de Riemann
                                          dx=0.25,   # parâmetro "dx": largura do retângulo
                                          input_sample_type="left",   # parâmetro "input_sample_type": amostragem pela extremidade esquerda
                                          color=YELLOW)   # parâmetro "color": preenchimento com cor única (área negativa com cor invertida automaticamente)
        win.play(FadeIn(rects), run_time=0.6)   # os retângulos de extremidade esquerda entram com fade
        win.play(FadeOut(rects), run_time=0.3)   # remove-os e muda para a amostragem pelo ponto médio

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # mais largos, então há menos retângulos
                                           input_sample_type="center",   # amostragem pelo ponto médio
                                           color=(BLUE, GREEN))   # lista multicolorida: um gradiente é criado automaticamente
        win.play(FadeIn(rects2), run_time=0.6)   # os retângulos de ponto médio + gradiente entram com fade
        win.play(Wait(0.6))   # aguarda 0.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- `dx=0.25` recorta 20 retângulos em `[-2.5, 2.5]`; a amostragem pela extremidade esquerda significa que a altura é o valor da função na **extremidade esquerda** de cada pequeno intervalo — as alturas são negativas onde a curva está abaixo do eixo x, e `show_signed_area=True` inverte a cor delas automaticamente (azul-esverdeado).
- a segunda versão tem `dx=0.5`, metade da quantidade, e `input_sample_type="center"` usa o ponto médio (uma aproximação melhor); `color=(BLUE, GREEN)` faz as cores dos retângulos irem do azul ao verde conforme a posição.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> Nota:
>
> - quanto menor o `dx`, melhor a aproximação, mas quanto mais retângulos houver, mais lento fica.
> - `input_sample_type` deve ser escrito por extenso como `"left"` / `"right"` / `"center"`; abreviações não são aceitas.
> - a área negativa invertida é controlada por `show_signed_area`.

---

Veja também: [Gráficos de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md) · [Rótulos de plotagem e linhas auxiliares](05b-Rótulos-de-gráficos-e-linhas-auxiliares.md) · [Derivadas, antiderivadas e tangentes](05c-Derivadas-antiderivadas-e-tangentes.md)
