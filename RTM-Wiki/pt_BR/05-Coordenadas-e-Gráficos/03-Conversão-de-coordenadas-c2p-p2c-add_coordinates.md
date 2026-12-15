# Conversão de coordenadas (c2p / p2c / @ / add_coordinates)

O tópico **mais propenso a erros** em sistemas de coordenadas: coordenadas de dados ⇄ coordenadas de tela. Posicionar qualquer elemento (`Dot`, `Text`, `next_to`, `move_to`) depende deste conjunto de conversões, e calcular a escala manualmente é uma fonte de erros.

## A semântica de x_range e x_length

| Forma | Significado |
| --- | --- |
| `x_range=[a, b, s]` | **intervalo de dados** `[x_min, x_max]` e **passo de marcação** `s`; o passo só decide quantas marcações/rótulos são desenhados, não altera a escala |
| `x_length=L` | o **comprimento físico** do eixo na tela (unidades de Manim) |
| escala | `x_length / (b - a)`, o número de unidades de Manim por 1 unidade de dados |
| padrões | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1 unidade de dados = 1 unidade de Manim) |
| tupla de dois elementos | `x_range=[0, 5]` é equivalente a `[0, 5, 1]` |
| intervalo sem 0 | move 0 (ou o ponto final mais próximo) para o centro automaticamente, e `c2p` ainda calcula a partir das coordenadas de dados |

## coords_to_point / c2p (dados → tela)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

Alias `c2p(*coords)`, e também pode ser escrito `ax @ (x, y)`. A única forma correta de posicionar qualquer elemento.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | obrigatório | ponto único `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; em lote `ax.c2p([x0,x1,...], [y0,y1,...])`; adicione um terceiro argumento para 3D |

> **Retorna**: um `np.ndarray` cuja forma corresponde à entrada (um ponto único é uma coordenada de cena `(3,)`).

## point_to_coords / p2c (tela → dados)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

O inverso de `c2p`, frequentemente usado para descobrir "qual é este ponto no gráfico".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | obrigatório | um ponto de cena; você também pode passar uma lista de pontos `[RIGHT, [0,1,0]]` |

> **Retorna**: um `np.ndarray` (por exemplo, `[4.0, 7.0]`); passar uma lista de pontos retorna um array 2D.

## Referência rápida de sintaxe (o operador @, apenas tabela)

```python
ax.c2p(2, 1.5)          # recomendado
ax @ (2, 1.5)           # a mesma coisa (__matmul__)
ax.p2c(point)           # inverso, recomendado
[1.0, 0.5, 0.0] @ ax    # inverso; apenas uma lista/tupla simples é permitida,
                        # np.ndarray é capturado pelo numpy primeiro e gera erro -- use p2c
NumberLine() @ 3        # versão da reta numérica: valor -> ponto (ou seja, n2p)
```

Versão polar: `CoordinateSystem.polar_to_point(radius, azimuth)` (alias `pr2pt`), `point_to_polar(point)` (alias `pt2pr`); internamente são a transformação trigonométrica de `c2p`/`p2c`, veja [Coordenadas polares e 3D](07-Coordenadas-polares-e-3D.md) para detalhes.

#### Exemplo: conversão `c2p`/`p2c`/`@`/em lote

Este exemplo demonstra três conjuntos de uso:

- o ponto verde é posicionado via `c2p`, e o resultado da leitura de volta com `p2c` é exibido ao lado dele.
- o ponto amarelo demonstra a forma `@` e usa um `assert` para uma autoverificação de ida e volta.
- três pontos azuis demonstram "passar dois arrays para converter um lote de uma vez".

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # sistema de coordenadas sem setas
        ax.add_coordinates()   # números das marcações
        labels = ax.get_axis_labels("x", "y")   # nomes dos eixos
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # rótulo de descrição do método
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # o sistema de coordenadas e os rótulos aparecem juntos

        p = ax.c2p(2, 1.5)   # "c2p": coordenadas de dados -> coordenadas de tela, a única forma correta de posicionar elementos
        dot = Dot(p, color=GREEN)   # um ponto verde no resultado de c2p
        coords = ax.p2c(p)   # "p2c": coordenadas de tela -> coordenadas de dados (o inverso de c2p)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # mostra o resultado da leitura de volta na tela
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # o ponto verde e o texto de leitura aparecem com fade in
        win.play(Wait(1.2))   # pausa de 2.0s para ver o resultado da leitura de volta

        q = ax @ (1, -2)   # a forma "@": equivalente a ax.c2p(1, -2)
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # autoverificação de ida e volta: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # um ponto amarelo no resultado de @
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # o ponto amarelo e o rótulo aparecem com fade in

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # conversão em lote: passe dois arrays de mesmo comprimento para calcular 3 pontos de uma vez
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # três pontos azuis posicionados na diagonal
        win.play(FadeIn(dots3), run_time=0.9)   # os três pontos azuis aparecem com fade in
        win.play(Wait(1.6))   # aguarda 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o ponto verde é posicionado por `ax.c2p(2, 1.5)` — qualquer que seja a escala do sistema de coordenadas, `c2p` fornece a coordenada de tela correta. Em seguida, `ax.p2c(p)` reverte a coordenada de tela de volta para `(2.0, 1.5)` e a exibe, provando que as duas são inversas. O ponto amarelo é posicionado com `ax @ (1, -2)`, e `assert np.allclose(ax.p2c(q), [1, -2])` realiza uma autoverificação de ida e volta. Por fim, `ax.c2p([-3, 0, 3], [-2, 0, 2])` passa dois arrays de mesmo comprimento e converte os três pontos na diagonal de uma só vez — muito mais rápido do que um laço ao posicionar um lote de pontos.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> Nota:
>
> - O `@` reverso (`point @ ax`) aceita apenas um `list`/`tuple` simples — um `np.ndarray` é capturado pelo numpy e interpretado como multiplicação de matrizes, gerando um erro; sempre use `p2c` para a direção reversa.
> - O valor de retorno de `c2p` é um `np.ndarray`; não espere que ele seja um mobject `Point`.

## add_coordinates em detalhes (apenas tabela)

Referência rápida de sintaxe para `CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` (para detalhes completos de parâmetros e exemplos, veja [02-Sistema-de-coordenadas-bidimensional-Axes](02-Sistema-de-coordenadas-bidimensional-Axes.md)):

| Forma | Efeito |
| --- | --- |
| `ax.add_coordinates()` | todos os eixos usam os números de marcação padrão |
| `ax.add_coordinates(None, [0, 0.5, 1])` | o eixo x mantém seu padrão, o eixo y mostra apenas os valores dados |
| `ax.add_coordinates(range(0, 9, 2), None)` | altera apenas o eixo x, o eixo y não é afetado |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | mapeamento por dict: valor → rótulo arbitrário (um `str` se torna automaticamente `MathTex`) |
| `ax.add_coordinates(..., font_size=24)` | `**kwargs` são repassados para `add_numbers`/`add_labels` |

Forma com três eixos (`ThreeDAxes`): `ax.add_coordinates(x_labels, None, z_labels)`; recupere os rótulos com `ax.coordinate_labels`.

---

Veja também: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Métodos da reta numérica](01b-Métodos-da-reta-numérica-conversão-rótulos-e-marcações.md) · [Coordenadas polares e 3D](07-Coordenadas-polares-e-3D.md)
