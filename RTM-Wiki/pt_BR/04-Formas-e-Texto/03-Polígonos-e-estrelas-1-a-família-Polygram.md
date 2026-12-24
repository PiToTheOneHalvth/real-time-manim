# Polígonos e estrelas (1): a família Polygram

As classes desta seção são definidas em `mobject/geometry/polygram.py` e todas herdam `Polygram` → `VMobject`: polígonos desenhados à mão, polígonos regulares, estrelas e o método universal de arredondamento de cantos.

`Polygram` / `Polygon` / `Triangle` usam o caminho nativo. `Star(Polygon)` (`polygram.py:465`) também é um polígono e usa o `_send_polygon` **nativo** (`paint.py:1036`), com uma asserção dedicada em `tests/test_polygram_groups.py:195` ("a `Star` is one group of 10 vertices"), não mais um "fallback genérico de bezier"; `RegularPolygram` / `RegularPolygon` / `round_corners` são renderizados com os exemplos desta página.

Os dois exemplos desta página (`polygons` / `stars_round`) foram renderizados em 2026-10-17 e (`frames>4.0` todos 0).

## Parâmetros

### Polygram, Polygon, RegularPolygon (nos exemplos desta página), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | obrigatório | (`Polygram`) **cada argumento posicional = um grupo de vértices**, e cada grupo é ele próprio uma lista de pontos: escreva `Polygram([p1, p2, p3, p4])`; passar pontos avulsos diretamente (`Polygram(p1, p2, ...)`) levanta `IndexError` (verificado) |
| `color` | `ManimColor` | `BLUE` | cor (azul por padrão; todos os exemplos a alteram explicitamente) |
| `*vertices` | `array-like...` | obrigatório | (`Polygon`) coordenadas dos vértices; após uni-las em ordem, ele **se fecha automaticamente**; `[x, y]` omite z, que é preenchido como 0 |
| `n` | `int` | `6` | (`RegularPolygon`) número de lados; **aceita** um inteiro ≥3 |
| `radius` | `float` | `1` | (herdado) circunraio, compartilhado por `RegularPolygon` / `Triangle` |
| `start_angle` | `float \| None` | `None` | (herdado) ângulo inicial; `None` o escolhe automaticamente por forma |

> **Retorna**: um objeto polígono fechado. Métodos comuns: `get_vertices()` retorna o array de todos os vértices (o exemplo 2 o usa para posicionar os pontos dos vértices); para `round_corners(...)` veja a segunda subseção. `Triangle` ≡ uma especialização de `RegularPolygon(n=3)` que só economiza escrever `n`.

#### Exemplo: uma gravata-borboleta embaralhada, um quadrilátero irregular, um triângulo equilátero e a mudança de n

A linha superior tem três formas: `Polygram` intercala deliberadamente seus quatro vértices como "superior-esquerdo → inferior-direito → superior-direito → inferior-esquerdo" e suas arestas **se auto-intersectam** formando uma gravata-borboleta (a ordem decide a forma); `Polygon` recebe quatro vértices na ordem usual para um quadrilátero preenchido; `Triangle()` gera um triângulo equilátero. A linha inferior altera apenas `n` em `RegularPolygon`, desenhando um conjunto com n=4 / 6 / 8.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Polygram: um grupo de vértices = um argumento posicional, uma ordem embaralhada pode se auto-intersectar ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # vértices intercalados "superior-esquerdo → inferior-direito → superior-direito → inferior-esquerdo"
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # desenha a gravata-borboleta + legenda

        # —— Polygon: une na ordem dos vértices, fecha e pode ser preenchido ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # um quadrilátero irregular com quatro vértices
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # desenha o quadrilátero + legenda

        # —— Triangle: um triângulo equilátero (a especialização n=3) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # triângulo equilátero
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # desenha o triângulo + legenda

        # —— RegularPolygon: a forma muda assim que n muda ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # desenha n=4
        win.play(Create(r6), run_time=1.0)   # desenha n=6
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # desenha n=8 + legenda
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: a linha superior tem três formas lado a lado.

- A superior esquerda é um `Polygram` em gravata-borboleta — "os mesmos quatro pontos se auto-intersectam quando você muda a ordem em que são escritos".
- O `Polygon` verde no meio une quatro pontos em ordem, fecha e preenche.
- `Triangle()` na superior direita gera um triângulo equilátero de imediato.

Os três polígonos regulares da linha inferior **diferem apenas em `n`** (4 roxo / 6 laranja / 8 azul), mostrando diretamente que "a forma muda assim que o número de lados muda".

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> Nota:
>
> - O grupo de vértices de `Polygram` **precisa ser colocado inteiro em um único argumento posicional** (uma lista de listas de pontos); passar pontos avulsos diretamente levanta `IndexError` — `Polygon` é que recebe um argumento posicional por vértice.
> - A ordem dos vértices decide como as arestas se unem, então forneça os pontos na ordem que produzir as arestas desejadas.
> - `radius` tem padrão 1, o que é muito pequeno; lembre-se de aumentá-lo conforme necessário ao compor.

### RegularPolygram (nos exemplos desta página), Star (`_send_polygon` nativo), Polygram.round_corners (nos exemplos desta página)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | obrigatório / `5` | número total de vértices (cantos); **aceita** um inteiro ≥3 |
| `density` | `int` | `2` | densidade de conexão — una uma linha a cada tantos pontos: `1` = polígono regular, `2` = uma estrela de duas pontas / wireframe de pentagrama; em `Star` só se aplica quando `inner_radius=None` |
| `radius` | `float` | `1` | (`RegularPolygram`) circunraio |
| `outer_radius` | `float` | `1` | (`Star`) raio dos vértices externos |
| `inner_radius` | `float \| None` | `None` | (`Star`) raio dos vértices internos; `None` o deriva de `density` (deixe `None` para proporções padrão) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | ângulo inicial / rotação; `Star` usa `TAU/4` por padrão para que uma ponta fique para cima |
| `radius` | `float` | `0.5` | (`round_corners`) raio do canto; **aceita** 0 ~ metade da aresta mais curta |
| `evenly_distribute_anchors` | `bool` | `False` | distribui as âncoras uniformemente; **não altere** |
| `components_per_rounded_corner` | `int` | `2` | número de segmentos por canto arredondado; **não altere** |

> **Retorna**: um objeto estrela / polígono arredondado (`round_corners` retorna **a si mesmo** e é encadeável — o exemplo o chama logo no final da cadeia de construção). `RegularPolygram` é o gerador compartilhado por trás de `RegularPolygon` e `Star`; `get_vertices()` também funciona neles.

#### Exemplo: três estrelas, o mesmo trapézio com dois raios de canto e pontos nos vértices

A linha superior tem três estrelas: um pentagrama dourado com raio interno dado à mão, o **wireframe** do pentagrama vindo de `RegularPolygram(density=2)` (com suas próprias linhas cruzadas já embutidas) e uma estrela de sete pontas com `inner_radius=None` deixado para `density=3` derivar. A linha inferior tem um par de trapézios idênticos que alteram apenas o raio de `round_corners` (0,15 vs 0,55), e o hexágono na extremidade direita posiciona um ponto amarelo em cada vértice usando `get_vertices()`.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Primeira linha: três estrelas ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # um pentagrama com raio interno dado à mão
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # desenha o pentagrama dourado + legenda

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # a classe base do pentagrama: une um ponto sim, outro não (linhas cruzadas já embutidas)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # desenha o wireframe do pentagrama + legenda

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # estrela de sete pontas: inner_radius deixado para density derivar
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # desenha a estrela de sete pontas + legenda

        # —— Segunda linha: trapézios idênticos, diferindo apenas no raio do canto ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # arredondamento leve
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # desenha o trapézio levemente arredondado + legenda

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # arredondamento acentuado
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # desenha o trapézio fortemente arredondado + legenda

        # —— get_vertices(): marca cada vértice ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # um hexágono em branco
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # coloca pontos amarelos nos vértices
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # desenha o hexágono primeiro
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # os pontos amarelos dos vértices + legenda
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: as três estrelas da linha superior demonstram cada uma um jeito de fixar o tamanho.

- A estrela dourada recebe `inner_radius=0.6` à mão (pontas mais afiadas).
- O `RegularPolygram(5, density=2)` azul-petróleo mostra o próprio gerador (um wireframe cujas cinco arestas se cruzam).
- A estrela azul tem sete pontas e deixa seu raio interno para `density=3` derivar.

Os dois trapézios da linha inferior têm **formas idênticas** e diferem apenas no raio de `round_corners`, 0,15 arredondando só levemente e 0,55 arredondando de forma perceptível. O hexágono na extremidade direita desenha primeiro o vazio e depois posiciona um ponto amarelo em cada um dos seis vértices que `get_vertices()` retorna, verificando "contagem de vértices = 6".

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> Nota:
>
> - Com `density=1`, o `RegularPolygram` degenera em um polígono regular (a mesma forma que `RegularPolygon`).
> - O `density` de `Star` só tem efeito quando `inner_radius=None` — quando ambos são dados, `inner_radius` prevalece.
> - `round_corners` é um **método encadeável** (retorna a si mesmo); um raio maior que metade da aresta mais curta consome a aresta por completo e deforma a forma, e o trapézio do exemplo, com 1,8 de altura, dando 0,55, já é uma demonstração próxima do limite.
> - Quando `RegularPolygram` / `Star` são desenhados com `Create`, o contorno segue a ordem dos vértices, então uma estrela cruzada mostra um processo de "enfileiramento" — isso é normal.

---

Veja também: [Retângulos e polígonos especiais](03b-Polígonos-e-estrelas-2-retângulos-e-polígonos-especiais.md) · [Operações booleanas](05-Operações-booleanas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
