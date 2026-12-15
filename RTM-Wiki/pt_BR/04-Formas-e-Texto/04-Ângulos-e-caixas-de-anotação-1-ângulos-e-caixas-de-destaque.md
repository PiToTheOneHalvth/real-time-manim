# Ângulos e caixas de anotação (1): ângulos e caixas de destaque

`Angle`/`RightAngle` ficam em `line.py`, as classes de caixa de anotação em `shape_matchers.py`. Cada exemplo altera uma vez cada **parâmetro configurável** da função, encadeados em um vídeo para comparação.

## Parâmetros

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `line1` | `Line` | obrigatório | o primeiro lado. **Aceita** qualquer `Line`/`Arrow` (no exemplo, ambos os lados partem do mesmo ponto) |
| `line2` | `Line` | obrigatório | o segundo lado. Um objeto só pode ser usado para marcar um ângulo; para marcar dois ângulos, passe duas cópias |
| `radius` | `float \| None` | `None` | raio do arco de marcação. **Aceita** qualquer número positivo; quando omitido, é derivado dos dois lados (o exemplo usa 0,45 a 1,5 em três casos) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | escolha um de quatro quadrantes: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; o exemplo desenha todos os quatro |
| `other_angle` | `bool` | `False` | desenha o outro lado (o ângulo reflexo). O exemplo fornece o grande arco vermelho para `True` |
| `dot` | `bool` | `False` | adiciona um ponto dentro do arco (para indicar o "tamanho do ângulo") |
| `dot_radius` | `float \| None` | `None` | raio do ponto; quando omitido, é 1/10 do raio do arco |
| `dot_distance` | `float` | `0.55` | posição relativa do ponto: 0 no vértice, 1 no arco |
| `dot_color` | `ManimColor` | `WHITE` | cor do ponto (o exemplo usa um ponto amarelo) |
| `elbow` | `bool` | `False` | usa um canto de ângulo reto em vez de um arco (a maneira mais fácil de desenhar um ângulo reto) |
| `get_value(degrees=False)` | método | — | **não use**: bug upstream no ManimCE 0.21 — `Angle` não tem atributo `angle_value`, então ambos os mecanismos travam. Para ler o ângulo, use a diferença de `get_angle()` dos dois lados (que é exatamente o que o último bloco do exemplo faz) |

#### Exemplo: raio / quatro quadrantes / ângulo reflexo / ponto / canto de ângulo reto

Quatro valores de `quadrant` em uma linha, depois `other_angle=True`, a família `dot` e `elbow=True` por sua vez, cada célula com uma legenda de parâmetro.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— quatro valores de quadrante: o mesmo ângulo, o arco de marcação desenhado em um quadrante diferente ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # o parâmetro "quadrant"
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # o parâmetro "line1"
            l2 = Line(ORIGIN, LEFT * 0.9 + UP * 1.3)   # the "line2" parameter
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # os parâmetros "radius / quadrant"
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.9, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=1.0)   # desenha os ângulos um a um + legendas de quadrante

        # —— other_angle (o ângulo reflexo) + a família dot: adiciona um ponto dentro do arco e altera seu raio/posição/cor ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # o parâmetro "other_angle=True"
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.9, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # ângulo reflexo + legenda

        l1b = Line(ORIGIN, RIGHT * 1.6)   # outra cópia do segundo lado (um objeto só pode marcar um ângulo)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # os parâmetros "dot / dot_radius / dot_distance / dot_color"
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.9, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # com um ponto + legenda

        # —— elbow=True: usa um canto de ângulo reto em vez de um arco; get_value() lê o valor do ângulo ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # o parâmetro "elbow=True"
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() está quebrado upstream no ManimCE 0.21 (Angle não tem atributo angle_value,
        # ambos os mecanismos travam), então aqui lemos o mesmo valor pela diferença dos ângulos de direção dos dois lados
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # a diferença dos dois ângulos de direção = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=1.2)   # canto + leitura do ângulo
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: Angle.from_three_points —— um ângulo a partir de três pontos ======
```

O que este código faz: a primeira linha são quatro grupos com os mesmos dois lados, alterando apenas `quadrant`, então os arcos de marcação dos quatro quadrantes aparecem um após o outro — um olhar mostra que esse parâmetro escolhe "em qual lado o arco é desenhado". Depois disso:

- `other_angle=True` desenha o ângulo reflexo vermelho no outro lado;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` colocam um ponto dentro do arco cuja posição, tamanho e cor são todos ajustáveis;
- por último, `elbow=True` troca o arco por um canto de ângulo reto e lê `90.0` a partir da diferença dos ângulos de direção dos dois lados para a legenda (`get_value()` em si está quebrado upstream, veja a tabela de parâmetros).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> Nota: quando `radius` é omitido, ele é derivado dos dois lados; com lados muito curtos, o arco de marcação fica colado ao vértice, então passe-o explicitamente se quiser um tamanho fixo; `quadrant` e `other_angle` são duas coisas diferentes — o primeiro escolhe o quadrante, o segundo escolhe "o lado do ângulo suplementar", e usá-los juntos cobre todas as maneiras de desenhar as quatro direções.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | obrigatório | ponto final do primeiro lado (não o vértice) |
| `B` | `Point3DLike` | obrigatório | o **vértice**: o ângulo é marcado em B, e os dois lados são B→A e B→C |
| `C` | `Point3DLike` | obrigatório | ponto final do segundo lado |
| `**kwargs` | — | — | os demais parâmetros são os mesmos de `Angle` (o exemplo fornece `radius=0.7, color=GOLD`) |

#### Exemplo: marcar um ângulo a partir de três pontos

Três pontos brancos posicionam A/B/C na tela e o ângulo é marcado no ponto do meio B — você não precisa desenhar uma `Line` primeiro.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # o parâmetro "A": ponto inicial
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # o parâmetro "B": vértice
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # o parâmetro "C": ponto final
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # marca os três vértices com pequenos pontos
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # um ângulo a partir de três pontos (B é o vértice)
        names = VGroup(
            Text("A", font_size=24, color=WHITE).next_to(dots[0], DOWN, buff=0.2),
            Text("B", font_size=24, color=GOLD).next_to(dots[1], DOWN, buff=0.2),
            Text("C", font_size=24, color=WHITE).next_to(dots[2], UP, buff=0.2),
        )   #label A / B / C: B is the vertex
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), FadeIn(names), run_time=0.9)   # show the dots first
        win.play(Create(ang), FadeIn(cap), run_time=1.3)   # depois desenha o ângulo
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: RightAngle —— comprimento e cor da marca de ângulo reto =====
```

O que este código faz: `a`/`b`/`c` são três coordenadas de tela; primeiro `FadeIn(dots)` desenha os três pontos (para você conferir as posições), depois `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — observe que **o ângulo é marcado no ponto do meio B**, com os dois lados sendo B→A e B→C. `**kwargs` é exatamente o mesmo de `Angle`, então raio, cor, `dot` e similares continuam funcionando.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> Nota: a ordem dos três pontos é A (um ponto em um lado) → B (o vértice) → C (um ponto no outro lado), então coloque o vértice no meio; troque a ordem e o ângulo é marcado em um ponto diferente, o que a imagem mostra imediatamente.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `line1` | `Line` | obrigatório | o primeiro lado |
| `line2` | `Line` | obrigatório | o segundo lado |
| `length` | `float \| None` | `None` | comprimento do lado do pequeno canto quadrado. **Aceita** qualquer número positivo; quando omitido, é derivado dos dois lados (o exemplo usa 0,25 / 0,6 / omitido) |
| `**kwargs` | — | — | parâmetros comuns, como cor (o exemplo usa vermelho/verde/azul) |

#### Exemplo: um pequeno canto quadrado de 0,25 / 0,6 / padrão

Três ângulos retos idênticos alterando apenas `length` e a cor: `0.25`, `0.6` e sem passá-lo (automático).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— length informado explicitamente como 0.25 / 0.6, com cores diferentes ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # o parâmetro "length=0.25"
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # marca de ângulo reto pequena + legenda

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # o parâmetro "length=0.6"
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # marca de ângulo reto grande + legenda

        # —— length omitido: derivado dos dois lados ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # não passe length (padrão None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=1.0)   # comprimento automático + legenda
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: SurroundingRectangle —— cor / buff / raio dos cantos ======
```

O que este código faz: três ângulos retos lado a lado; `length` vai de 0.25 a 0.6 e depois omitido, e o pequeno canto quadrado cresce com o parâmetro e por fim assume um tamanho derivado dos dois lados; as cores são vermelho/verde/azul, para confirmar que `**kwargs` também funciona como de costume. É uma forma abreviada de `Angle(..., elbow=True)`, e desenhar um ângulo reto assim dá menos trabalho do que ajustar manualmente o raio do arco.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> Nota: `length` é o **comprimento do lado** das duas arestas curtas do canto quadrado (não um raio); deixe-o grande demais e ele ultrapassa o comprimento dos próprios dois lados, então parece que "envolve" o ângulo; quando os dois lados são especialmente curtos, passe um valor explícito menor.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | obrigatório | os objetos a emoldurar; **aceita** qualquer número; com vários objetos, usa a **caixa delimitadora geral** (o exemplo passa um e dois uma vez cada) |
| `color` | `ManimColor` | `PURE_YELLOW` | cor da moldura (o exemplo usa vermelho/azul-petróleo uma vez cada) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | distância até o objeto; também é possível passar um par `(horizontal, vertical)` |
| `corner_radius` | `float` | `0.0` | raio dos cantos; 0 significa cantos retos |

#### Exemplo: um único objeto / um buff grande com cantos arredondados / dois objetos

Da esquerda para a direita: a moldura padrão, `buff=0.45` com cantos arredondados e "emoldurar dois objetos juntos" (a caixa delimitadora geral).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— um único objeto: amarelo brilhante padrão, buff 0.1, sem cantos arredondados ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # o parâmetro "*mobjects" com apenas um objeto
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)   # desenha primeiro o objeto emoldurado
        win.play(Create(f1), FadeIn(cap), run_time=1.0)   # depois adiciona a moldura padrão + legenda

        # —— um buff maior + cantos arredondados + uma cor diferente ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # os parâmetros "color / buff / corner_radius"
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(f2), FadeIn(cap2), run_time=1.0)   # uma moldura larga e arredondada + legenda

        # —— vários objetos: usa a caixa delimitadora geral ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # o parâmetro "*mobjects" com dois objetos: a caixa delimitadora geral
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.9)
        win.play(Create(f3), FadeIn(cap3), run_time=1.0)   # caixa delimitadora geral + legenda
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: BackgroundRectangle —— fundo / contorno / opacidade / buff ===
```

O que este código faz: três molduras aparecem em sequência.

- A primeira não passa nada e recebe o amarelo brilhante padrão, buff 0.1, cantos retos.
- A segunda aumenta `buff` para 0.45, define `corner_radius` como 0.25 e muda para vermelho, então a moldura fica claramente mais longe do objeto e tem cantos arredondados.
- A terceira passa dois objetos de uma vez (um triângulo + um ponto) e a moldura envolve ambos — não importa quantos objetos `*mobjects` reúna, é a caixa delimitadora geral que ele usa.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> Nota: `buff` também pode ser um par `(horizontal, vertical)` para ajustar as duas direções separadamente; a moldura desenha apenas contorno (sem preenchimento), então sobrepô-la a um objeto não bloqueia o conteúdo — se você realmente quiser bloquear, combine com `z_index` ou mude para `BackgroundRectangle`.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | obrigatório | os objetos a receber o fundo; vários são permitidos (com fundo como uma única caixa delimitadora) |
| `color` | `ManimColor \| None` | `None` (tratado como preto) | cor do fundo; quando omitido, é um fundo preto, bom para melhorar a legibilidade sobre uma imagem escura |
| `stroke_width` | `float` | `0` | largura do contorno do bloco de fundo; 0 significa sem contorno |
| `stroke_opacity` | `float` | `0` | opacidade do contorno |
| `fill_opacity` | `float` | `0.75` | opacidade do preenchimento; 0.75 = 25% do fundo transparece |
| `buff` | `float \| tuple[float, float]` | `0` | quanto maior que o objeto ele é |

#### Exemplo: o fundo preto padrão / um tingido com contorno / um buff maior

Três fundos: o padrão (75% preto), um roxo com contorno semitransparente e um azul-petróleo com `buff` maior, um anel maior que o texto.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— padrão: um fundo preto 75% opaco sob texto branco ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # valores padrão dos parâmetros: color=None (tratado como preto), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.9)   # coloca o fundo primeiro
        win.play(FadeIn(t1), run_time=0.9)   # depois adiciona o texto

        # —— altera a cor + adiciona um contorno + ajusta a opacidade ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # os parâmetros "color / stroke_width / stroke_opacity / fill_opacity"
        win.play(FadeIn(b2), run_time=0.9)
        win.play(FadeIn(t2), run_time=0.9)

        # —— um buff maior: o fundo é um anel maior que o texto ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # o parâmetro "buff=0.35"
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.9)
        win.play(FadeIn(t3), run_time=0.9)   # o fundo é um anel maior que o texto
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 6: Cross / Underline —— duas maneiras de negar ====================
```

O que este código faz: cada bloco é "primeiro `FadeIn` no bloco de fundo, depois `FadeIn` no texto", e essa ordem é a ordem de empilhamento.

- O primeiro não passa nada: um fundo preto 75% opaco (não necessariamente visível sobre uma imagem escura, mas evidente quando você muda para uma cor mais clara ou adiciona um contorno).
- O segundo muda para roxo, adiciona um contorno de 4px e reduz o preenchimento para 0.5.
- O terceiro define `buff` como 0.35, então o bloco de fundo é um anel maior que o texto em todos os lados.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> Nota: o fundo é um **mobject independente**, então para cobrir algo que já está na cena você deve fazê-lo ordenar depois (ordem de `add` ou `z_index`); o `color=None` padrão é tratado como preto e é quase invisível sobre um fundo totalmente preto — que é exatamente seu uso de "melhorar a legibilidade" sobre uma imagem escura.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | o objeto a ser riscado: a posição e o tamanho da cruz o acompanham; quando omitido, você obtém uma cruz de tamanho padrão |
| `Cross.stroke_color` | `ManimColor` | `RED` | cor da cruz |
| `Cross.stroke_width` | `float` | `6.0` | largura do contorno |
| `Cross.scale_factor` | `float` | `1.0` | escala relativa ao objeto riscado |
| `Underline.mobject` | `Mobject` | obrigatório | o objeto a sublinhar: o comprimento da linha é automaticamente igual à sua largura |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | distância vertical até o objeto |

#### Exemplo: cor / largura / escala da cruz + dois buffs de sublinhado

Duas cruzes à esquerda (padrão vs uma amarela espessa escalada em 1,4x), dois sublinhados à direita (colado ao texto vs longe dele).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Cross: posição e tamanho são decididos pelo objeto riscado ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # o parâmetro "mobject=sq": a cruz fica sobre o quadrado e seu tamanho acompanha o quadrado
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)
        win.play(Create(x1), FadeIn(cap1), run_time=1.0)

        # —— uma cor / largura / escala diferentes ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # os parâmetros "stroke_color / stroke_width / scale_factor"
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(x2), FadeIn(cap2), run_time=1.0)

        # —— Underline: forneça apenas a largura e o buff (o comprimento segue a largura do objeto) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # o parâmetro "buff=0.08"
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.9)
        win.play(Create(u1), FadeIn(cap3), run_time=1.0)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # o parâmetro "buff=0.5": mais longe do texto
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.9)
        win.play(Create(u2), FadeIn(cap4), run_time=1.0)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: a cruz de `Cross(sq)` preenche automaticamente o quadrado; a segunda cruz muda para amarelo com largura de contorno 14 e `scale_factor=1.4`, claramente maior e mais espessa que o círculo. `Underline` recebe apenas o objeto e `buff` — o comprimento da linha sempre é igual à largura do objeto, então `buff=0.08` fica colado ao texto e `buff=0.5` fica longe dele; lado a lado, os dois tornam o parâmetro buff óbvio à primeira vista.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> Nota: o `scale_factor` de `Cross` é relativo ao tamanho do **objeto riscado**, não um comprimento absoluto; para mudar a cor/largura de `Underline`, basta usar `**kwargs` (`color=`, `stroke_width=`) e deixar o comprimento em paz.

---

Veja também: [Ângulos e caixas de anotação (2)](04b-Ângulos-e-caixas-de-destaque-2-anotações-rotuladas.md) · [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
