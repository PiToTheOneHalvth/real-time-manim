# Sistema de coordenadas bidimensional Axes

`Axes` é um sistema de coordenadas retangular montado a partir de duas `NumberLine`s: `x_range`/`y_range` definem o intervalo de dados e `x_length`/`y_length` definem o comprimento na tela. `c2p`/`p2c` cuidam da conversão, `plot` desenha curvas e `get_area` calcula áreas (para conversão veja [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md), para curvas veja [05 Gráficos de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md)).

## Parâmetros

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` decidem **o intervalo de dados e o passo das marcações**, enquanto `x_length`/`y_length` decidem **o comprimento físico na tela**; juntos eles fixam a escala (= `x_length / (x_max - x_min)`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; uma tupla de dois elementos recebe `step=1` automaticamente; `step` afeta apenas a densidade de marcações/rótulos, não a escala |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | o mesmo que acima |
| `x_length` | `float \| None` | `None` → inferido da largura do quadro (cerca de 12) | o comprimento na tela do eixo x (unidades Manim) |
| `y_length` | `float \| None` | `None` → inferido da altura do quadro (cerca de 6) | o comprimento na tela do eixo y |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | parâmetros comuns passados para **ambas** as `NumberLine`s (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | aplica-se apenas ao eixo x, mesclado com `axis_config` (este último tem prioridade menor) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | aplica-se apenas ao eixo y (rotacionado 90° por padrão) |
| `tips` | `bool` | `True` | se ambos os eixos têm uma seta |
| `**kwargs` | — | — | repassados para `VGroup`/`CoordinateSystem` (`color`, `stroke_width`…) |

> **Retorna**: uma instância de `Axes`. Semântica principal: quando 0 não está dentro de `[min, max]`, o sistema de coordenadas se desloca automaticamente para que 0 (ou a extremidade mais próxima) fique no centro da tela, e `c2p` continua correto. Atributos comuns: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### Exemplo: construção básica com `x_range`/`length`/`tips`/`axis_config`

Intervalo `[-4,4]×[-3,3]`, tela `8×5`, sem setas nas extremidades dos eixos, uma fonte menor nos eixos, depois os números das marcações, os nomes dos eixos e uma parábola.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # parâmetros "x_range"/"y_range": intervalo de dados e passo das marcações
                  x_length=8, y_length=5,                   # parâmetros "x_length"/"y_length": comprimento físico na tela
                  tips=False, axis_config={"font_size": 24})   # parâmetro "tips": setas nas extremidades dos eixos; "axis_config": parâmetros comuns para ambos os eixos
        ax.add_coordinates()   # adiciona os números das marcações a ambos os eixos
        labels = ax.get_axis_labels("x", "y")   # os dois nomes dos eixos x/y (você mesmo precisa adicioná-los à cena)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # desenha uma parábola de passagem (veja a página 05 para os parâmetros)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de descrição dos parâmetros
        win.play(Create(ax), run_time=1.7)   # desenha o sistema de coordenadas (incluindo os números das marcações)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # os nomes dos eixos e o rótulo de descrição surgem com fade
        win.play(Create(curve), run_time=1.7)   # desenha a parábola
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro ele constrói o sistema de coordenadas a partir de "intervalo de dados [-4,4]×[-3,3], tela 8×5", o que fixa a escala (1 unidade Manim por unidade de dados em x, cerca de 0,83 em y). `tips=False` remove as setas nas extremidades dos eixos e `axis_config={"font_size": 24}` reduz de uma vez os números de ambos os eixos.

`add_coordinates()` anexa os números das marcações (0 é excluído por padrão), `get_axis_labels("x", "y")` gera os dois nomes dos eixos (você mesmo precisa adicionar o valor de retorno à cena) e, por fim, `plot` desenha uma parábola para demonstrar "desenhar uma função diretamente sobre um sistema de coordenadas".

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> Nota:
>
> - O valor de retorno de `get_axis_labels(...)` **não entra na cena automaticamente**; se você esquecer o `self.add`/`FadeIn`, ele simplesmente fica vazio.
> - A exclusão do 0 dos números das marcações é obra do padrão `numbers_to_exclude=[0]` de `axis_config`; para mostrar o 0, passe `axis_config={"numbers_to_exclude": []}` explicitamente.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

Adiciona números de marcação ou rótulos personalizados aos eixos, recebendo os argumentos um a um na ordem dos eixos:

- sem argumentos: todo eixo usa os números padrão
- `None`: aquele eixo mantém o padrão
- `list`: mostra apenas esses valores
- `dict`: mapeia valores para rótulos arbitrários

Recupere os rótulos com `ax.coordinate_labels` (um `VGroup`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | todos `None` | fornecidos um a um na ordem dos eixos (x, y, [z]); `None`=números padrão, `list`=os valores dados, `dict`=valor→rótulo |
| `**kwargs` | — | — | repassados para `NumberLine.add_numbers`/`add_labels` (por exemplo `font_size`) |

> **Retorna**: `Self` (encadeável).

#### Exemplo: as formas list / dict de `add_coordinates`

O eixo x usa um dict para mapear os valores 1/2 para "Mon"/"Tue"; o eixo y usa uma list para mostrar apenas os três números -2/0/2; um eixo sem argumento mantém seus números padrão.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # padrão tips=True (setas nas extremidades dos eixos)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": eixo x dict valor->rótulo, eixo y list mostra apenas os valores dados
        labels = ax.get_axis_labels("x", "y")   # nomes dos eixos
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # rótulo de descrição dos parâmetros
        win.play(Create(ax), run_time=1.6)   # desenha o sistema de coordenadas (incluindo setas e rótulos personalizados)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # os nomes dos eixos e o rótulo de descrição surgem com fade
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `add_coordinates` recebe os argumentos um a um na ordem dos eixos — o eixo x recebe um dict, então os valores 1/2 exibem "Mon"/"Tue" (as demais marcações deixam de ter rótulo); o eixo y recebe a list `[-2, 0, 2]` e só pendura números sob essas três marcações. Para tudo padrão, não passe argumento algum; para deixar um eixo em paz, passe `None`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> Nota:
>
> - Um valor `str` de um dict é renderizado com `MathTex` (itálico matemático); para um estilo reto passe um objeto `Tex`/`Text`.
> - `add_coordinates` **sobrescreve** os números já presentes naquele eixo; antes de chamá-lo de novo, remova `ax.coordinate_labels` primeiro, caso contrário rótulos antigos e novos se acumulam.

### Getters de eixos: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (apenas tabela)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `index` | `int` | obrigatório | `0`=x, `1`=y; `get_origin()` retorna o ponto de cena de `(0,0)`, e `get_*_unit_size()` retorna o comprimento na tela de 1 unidade de dados (a escala) |

### Rótulos dos eixos: get_axis_labels / get_x_axis_label / get_y_axis_label (apenas tabela)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

Gere os rótulos x/y em uma única chamada (armazenados em `ax.axis_labels`), ou use os métodos individuais para controlar a posição com precisão; **os rótulos retornados precisam de `self.add(...)` por sua conta** (veja o `FadeIn(labels)` no exemplo acima).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` são renderizados com `MathTex`; você também pode passar `Tex`/`Text` diretamente |
| `edge` | `Vector3D` | `UR` | a extremidade do eixo à qual o rótulo se encosta |
| `direction` | `Vector3D` | veja a assinatura | direção de posicionamento adicional relativa a `edge` |
| `buff` | `float` | `0.1` | distância até o eixo |
| `**kwargs` | — | — | repassados (a versão de `ThreeDAxes` também suporta `rotation`, `rotation_axis`) |

---

Veja também: [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md) · [Linhas auxiliares e gráficos de linhas](02b-Linhas-guia-e-gráficos-de-linhas.md) · [Traçando curvas de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md) · [Reta numérica NumberLine](01-Linha-numérica-NumberLine.md)
