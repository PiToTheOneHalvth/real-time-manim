# Estilos de VMobject (1): preenchimento, contorno e estilo do objeto inteiro

Os métodos a seguir são definidos em `VMobject` em `mobject/types/vectorized_mobject.py`, e são **comuns a todas as formas / textos / matrizes / tabelas** (`scale`/`rotate`/`shift` na camada `Mobject` estão fora do escopo desta página). Esses canais de estilo são verificados por renderização real: as classes centrais `set_fill` / `set_stroke` / `set_color` funcionam, o gradiente multi-stop e o sheen de `set_style` entram em vigor, e apenas o preenchimento por textura `background_image` não funciona.

## Parâmetros de estilo do construtor de VMobject (os itens de preenchimento/contorno)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: os parâmetros de estilo que você pode passar diretamente ao construir qualquer classe vetorial; eles passam por todo o caminho via `**kwargs` até a forma concreta.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | cor de preenchimento |
| `fill_opacity` | `float` | `0.0` | opacidade do preenchimento (sem preenchimento por padrão) |
| `stroke_color` | `ManimColor` | `None` | cor do contorno |
| `stroke_opacity` | `float` | `1.0` | opacidade do contorno |
| `stroke_width` | `float` | `4` | largura do contorno (o padrão global é `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | cor do contorno de fundo (o contorno externo sobreposto em um fundo escuro) |
| `background_stroke_opacity` | `float` | `1.0` | opacidade do contorno de fundo |
| `background_stroke_width` | `float` | `0` | largura do contorno de fundo |
| `sheen_factor` | `float` | `0.0` | intensidade do sheen / gradiente |
| `sheen_direction` | `array-like` | `UL` | direção do sheen |
| `joint_type` | `str \| None` | `None` | estilo de junção dos cantos (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | se os novos pontos fecham |
| `cap_style` | `int \| str` | `AUTO` | estilo da extremidade (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: define a cor e a opacidade do preenchimento; `opacity=None` significa não alterar a opacidade.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | cor de preenchimento (uma lista de cores gera um preenchimento multicor) |
| `opacity` | `float \| None` | `None` | opacidade do preenchimento (0 a 1) |
| `family` | `bool` | `True` | se deve ser aplicado aos submobjects |

Leituras correspondentes: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: define a cor, a largura e a opacidade do contorno; com `background=True` ele altera o "contorno de fundo". Se você não quer que a largura do contorno escale junto ao escalar, use `mob.scale(2, scale_stroke=True)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | cor do contorno |
| `width` | `float \| None` | `None` | largura do contorno |
| `opacity` | `float \| None` | `None` | opacidade do contorno |
| `background` | `bool` | `False` | se deve alterar o contorno de fundo |
| `family` | `bool` | `True` | se deve ser aplicado aos submobjects |

Leituras correspondentes: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (apenas `background_image` não entra em vigor)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: define todo o estilo vetorial de uma só vez (uma versão mesclada de `set_fill` + `set_stroke` + sheen); os itens cujo parâmetro é `None` mantêm seus valores originais.

> Nota: o sheen (`sheen_factor`/`sheen_direction`) e o **preenchimento com gradiente multicor / multi-stop** estão em vigor no caminho Vulkan do RTM — um gradiente multi-stop não é mais reduzido à média de uma única cor, mas toma o primeiro e o último stops e executa um gradiente linear nativo (veja `render/util.py:220-351`, teste dedicado `tests/test_gradient_fill_stops.py`). Apenas `background_image` (preenchimento por textura) não entra em vigor sob o RTM.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | cor de preenchimento |
| `fill_opacity` | `float \| None` | `None` | opacidade do preenchimento |
| `stroke_color` | `ManimColor \| None` | `None` | cor do contorno |
| `stroke_width` | `float \| None` | `None` | largura do contorno |
| `stroke_opacity` | `float \| None` | `None` | opacidade do contorno |
| `background_stroke_color` | `ManimColor \| None` | `None` | cor do contorno de fundo |
| `background_stroke_width` | `float \| None` | `None` | largura do contorno de fundo |
| `background_stroke_opacity` | `float \| None` | `None` | opacidade do contorno de fundo |
| `sheen_factor` | `float \| None` | `None` | intensidade do sheen |
| `sheen_direction` | `array-like \| None` | `None` | direção do sheen |
| `background_image` | `str \| None` | `None` | caminho da imagem de textura de fundo — **o caminho Vulkan do RTM não está conectado para ele, então preenchê-lo não tem efeito visual** |
| `family` | `bool` | `True` | se deve ser aplicado aos submobjects |

Leituras correspondentes: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: altera a cor uniformemente (um ponto de entrada conveniente que afeta preenchimento e contorno ao mesmo tempo, mais evidente em `Text`/`Dot` e similares).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ManimColor` | obrigatório | a nova cor |
| `family` | `bool` | `True` | se deve ser aplicado aos submobjects |

Leituras correspondentes: `get_color()`.

## Exemplo

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # Equivalente no ManimCE: sq.set_stroke(...)
sq.set_color(GREEN)
```

Veja também: [Estilos de VMobject (2)](07b-Estilos-de-VMobject-2-opacidade-sheen-e-manipulação-de-caminhos.md) · [Formas básicas](01-Formas-básicas-1-arcos-círculos-e-pontos.md) · [Contêineres e agrupamento](06-Contêineres-VGroup-e-agrupamento.md)
