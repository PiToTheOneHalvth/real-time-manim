# Grades e o plano complexo (NumberPlane / ComplexPlane)

Colocar uma grade de fundo sobre `Axes` fornece o sistema de coordenadas de "tela" mais comum: `NumberPlane` fornece o papel milimetrado, e `ComplexPlane` é sua versão com números complexos (os rótulos do eixo y carregam um `i`). `c2p`/`n2p`/`plot`/`add_coordinates` funcionam em ambos; para os parâmetros, veja [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md).

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

Sem números de marcação e sem pontas de seta por padrão; os rótulos dos eixos apontam para baixo e para a direita; `c2p`/`plot`/`add_coordinates` são todos herdados de `Axes`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, passo 1 | igual a `Axes`; o padrão usa os raios do quadro **não arredondados** |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 unidade de dados = 1 unidade Manim (a grade preenche a tela) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | estilo das linhas principais da grade (`stroke_color`/`stroke_width`/`stroke_opacity` são todos ajustáveis) |
| `faded_line_style` | `dict \| None` | o estilo principal com seus valores numéricos pela metade | estilo das linhas de subdivisão esmaecidas |
| `faded_line_ratio` | `int` | `1` | densidade de subdivisão: `2` → 4 partes por célula, `3` → 9 partes, `0` não desenha linhas esmaecidas |
| `make_smooth_after_applying_functions` | `bool` | `True` | sem efeito no momento, mantenha o padrão |
| `**kwargs` | — | — | repassado para `Axes` (`axis_config`, `y_axis_config`, `tips`…) |

> **Retorna**: uma instância de `NumberPlane`. Após a construção, `background_lines` e `faded_lines` (ambos `VGroup`) podem ser obtidos separadamente.

#### Exemplo: tela de grade com `background_line_style` / `faded_line_ratio`

As linhas principais da grade tornam-se linhas verdes-azuladas espessas e semitransparentes (`stroke_opacity=0.6`, `stroke_width=4`), e `faded_line_ratio=2` subdivide cada célula em 2×2 linhas esmaecidas novamente, de modo que a tela inteira é uma folha de papel milimetrado uniformemente subdividida.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # parâmetro "background_line_style": estilo das linhas principais da grade
            faded_line_ratio=2,   # parâmetro "faded_line_ratio": subdivide cada célula em 2x2 linhas esmaecidas
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de resumo dos parâmetros
        win.play(Create(plane), run_time=2.0)   # desenha a grade principal + as linhas de subdivisão esmaecidas
        win.play(FadeIn(lab), run_time=0.8)   # o rótulo de resumo surge com fade
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `NumberPlane()` sem intervalos passados é "a folha padrão de papel milimetrado preenchendo a tela"; `background_line_style` altera apenas a cor/largura/opacidade da grade principal, e `faded_line_ratio` controla a densidade de subdivisão de cada célula (defina como `0` para desenhar apenas a grade principal). `Create` desenha a grade principal e as linhas esmaecidas juntas, em ordem.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> Nota: `NumberPlane` tem como padrão `x_length=None` (1 unidade de dados = 1 unidade Manim), então alterar `x_range` muda diretamente a densidade da grade; para fixar as proporções na tela, passe `x_length`/`y_length` explicitamente, assim como em `Axes`.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

Um `NumberPlane` personalizado para números complexos: os rótulos do eixo y carregam um `i` automaticamente (`1i, 2i, -1i…`), e todo parâmetro é herdado de `NumberPlane` (`x_range`, `y_range`, `background_line_style`…).

| Método | Assinatura | Descrição |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → ponto da cena; um número complexo localiza o ponto diretamente |
| `point_to_number` / `p2n` | `(point) -> complex` | ponto da cena → número complexo (o inverso de `n2p`) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | por padrão produz rótulos reais no eixo x e `1i, 2i…` no eixo y |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | adiciona rótulos de coordenadas; passe `[2, 1j, -3, -2j]` para personalizar |

#### Exemplo: posicionando um número complexo com `n2p` + um vetor com `get_vector`

Em um plano complexo azul: um ponto amarelo é posicionado diretamente com `n2p(2+1j)` e acompanhado de um rótulo `MathTex`, e uma seta verde vai da origem até `1-2i` com `get_vector([1, -2])`.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # os parâmetros de intervalo/passo são os mesmos de NumberPlane
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # muda as linhas da grade para tons de azul
        ).add_coordinates()   # os rótulos do eixo y carregam um i automaticamente (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": converte o número complexo 2+i diretamente em um ponto da cena
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # rótulo do número complexo
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": uma seta da origem até (1,-2)
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de resumo dos métodos
        win.play(Create(cplane), run_time=1.7)   # desenha o plano complexo (incluindo os rótulos i)
        win.play(FadeIn(lab), run_time=0.8)   # o rótulo de resumo surge com fade
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # o ponto amarelo e o rótulo "2+i" entram
        win.play(GrowArrow(vec), run_time=1.2)   # a seta verde cresce a partir da origem
        win.play(Wait(1.6))   # aguarda 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `ComplexPlane` é apenas um `NumberPlane` com semântica de números complexos. Após `add_coordinates()` os rótulos do eixo y tornam-se `1i/2i`; `n2p(2+1j)` converte o número complexo diretamente em coordenadas da cena para o ponto amarelo; `get_vector([1, -2])` traça uma seta da origem até `1-2i` (as coordenadas são passadas na ordem x/y).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> Nota:
>
> - `get_vector` recebe uma **sequência de números x/y** `[1, -2]`, não um número complexo; para um número complexo, chame `n2p` primeiro e depois desenhe a seta manualmente.
> - os rótulos `i` no eixo y passam pelo `MathTex`; a fonte depende do motor de tipografia RTM/CE e é uma diferença normal.

## NumberPlane.get_vector (apenas tabela)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `coords` | sequence | obrigatório | coordenadas de dados (ordem x, y); retorna uma `Arrow` da **origem** até esse ponto (`buff=0`) |
| `**kwargs` | — | — | repassado para `Arrow` (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **Retorna**: uma `Arrow`; veja a seção ComplexPlane acima para um exemplo (`GrowArrow` a faz crescer).

## NumberPlane.prepare_for_nonlinear_transform (apenas tabela)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | número mínimo de segmentos de Bézier inseridos em cada caminho, para tornar suaves animações não lineares posteriores como `ApplyFunction`; chame uma vez antes da animação de deformação |

---

Veja também: [Sistemas de coordenadas 2D](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md) · [Sistemas de coordenadas polares e 3D](07-Coordenadas-polares-e-3D.md)
