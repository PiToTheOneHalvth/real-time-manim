# Linhas e setas (1): segmentos de reta, linhas tracejadas e setas

"Linhas" e "setas" são dois tipos de bloco de construção básico: a família `Line` (linhas retas, linhas curvas, linhas tracejadas, tangentes, cotovelos em ângulo reto) e a família `Arrow` (setas de uma / duas pontas, vetores). Essas classes são todas definidas em `mobject/geometry/line.py` e todas aceitam estilos de preenchimento e contorno (veja [estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)); as setas também podem mudar a forma da ponta (veja [Pontas de seta](02b-Linhas-e-setas-2-a-classe-base-de-ponta-e-sete-formatos-de-ponta-de-seta.md)).

No caminho de renderização:

- `Line` / `DashedLine` / `Arrow` usam o caminho nativo (classes principais já verificadas na renderização, 2026-10-11);
- `TangentLine` (`line.py:413`, uma subclasse de `Line`) usa o `_send_line` nativo (`paint.py:996`);
- `Vector` / `DoubleArrow` (`line.py:714/819`, subclasses de `Arrow`) usam o `_send_arrow` nativo (`paint.py:967`; `DoubleArrow` também tem um `tests/test_double_arrow.py` dedicado);
- apenas `Elbow` (`line.py:465`, um descendente direto de `VMobject`) recorre ao fallback genérico.

Todos os quatro foram renderizados e verificados com os dois exemplos.

## Parâmetros

### Line, DashedLine, TangentLine (em `02-Lines-and-Arrows-lines.mp4`), Elbow (em `02-Lines-and-Arrows-lines.mp4`, fallback genérico)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

Segmentos de reta e linhas tracejadas (os argumentos posicionais de `DashedLine` são os mesmos de `Line`):

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | início / fim; **aceita** coordenadas e também um `Mobject` (a linha se anexa ao objeto automaticamente) |
| `buff` | `float` | `0` | recuo em ambas as extremidades |
| `path_arc` | `float` | `0` | ângulo (radianos) que curva o segmento em um arco; `0` é uma linha reta, e o sinal controla a direção da curvatura |
| `dash_length` | `float` | `0.05` | (`DashedLine`) comprimento de cada traço sólido |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) a **fração sólida de um período "traço + espaço"**: `0.5` deixa traços e espaços iguais, e quanto mais perto de 1, mais contínuo ele parece |

> **Retornos de Line / DashedLine**: um objeto de linha (`Line` herda de `VMobject`). Desde a 0.21, `DashedLine` tem apenas os dois parâmetros de tracejado acima — não existe `num_dashes=` (não copie referências antigas; ele ou é engolido por `**kwargs` ou gera um erro).

Tangentes e ângulos retos:

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | obrigatório | (`TangentLine`) a curva cuja tangente é tomada (qualquer `VMobject` funciona) |
| `alpha` | `float` | obrigatório | (`TangentLine`) razão de posição ao longo da curva; `0` é o início, `1` o fim, o ponto médio é `0.5` |
| `length` | `float` | `1` | (`TangentLine`) comprimento total do segmento tangente |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) passo de diferenciação numérica; **não altere** |
| `width` | `float` | `0.2` | (`Elbow`) comprimento dos dois segmentos curtos |
| `angle` | `float` | `0` | (`Elbow`) rotação total (radianos); `PI/2` gira 90° para mudar a orientação |

> **Retornos de TangentLine / Elbow**: um objeto de segmento reto.

#### Exemplo: reta, curva, tracejada, além de uma tangente e um ângulo reto

A coluna da esquerda tem quatro linhas, de cima para baixo: a linha reta padrão, um arco curvado a partir dos mesmos pontos extremos com `path_arc=0.6`, e uma linha tracejada azul-petróleo com `dash_length=0.15`; no canto superior direito, um arco carrega uma tangente vermelha em seu ponto médio, e no canto inferior direito dois `Elbow`s são desenhados com `angle=0` e `angle=PI/2`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Line: start e end + path_arc curva a "linha reta" ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # path_arc=0 padrão: reta
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=1.2)   # desenha a linha reta + legenda

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # mesmos pontos extremos, path_arc≠0 a curva em um arco
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=1.2)   # desenha o arco + legenda

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # traço 0.15, fração sólida 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=1.2)   # desenha a linha tracejada + legenda

        # —— TangentLine: a tangente à curva em alpha ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # coloca um arco no canto superior direito
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # a tangente no ponto médio do arco (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # abaixo da tangente
        win.play(Create(arc), run_time=1.0)   # desenha o arco primeiro
        win.play(Create(tl), FadeIn(c4), run_time=1.2)   # depois a tangente + legenda

        # —— Elbow: um canto em ângulo reto (angle gira a direção) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # orientação original
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # girado 90°
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=1.0)   # os dois cantos aparecem juntos
        win.play(FadeIn(c5), run_time=0.8)   # faz a legenda aparecer
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadro é dividido em três blocos.

- As três linhas na coluna da esquerda compartilham um par de pontos extremos: a primeira usa os padrões (uma linha reta amarela), a segunda apenas adiciona `path_arc=0.6` e se curva em um arco laranja, e a terceira, uma `DashedLine`, desenha uma linha tracejada azul-petróleo com `dash_length=0.15`.
- No canto superior direito, um arco azul é desenhado primeiro; em seguida, uma tangente vermelha de comprimento 2.4 é gerada no ponto médio do arco (`alpha=0.5`).
- No canto inferior direito, dois cotovelos em ângulo reto — um na orientação original e outro girado 90° — contrastam diretamente o efeito de `angle`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> Nota:
>
> - Quando `start` / `end` recebem um `Mobject`, a linha se anexa ao objeto (muito comum para "linhas de conexão").
> - A direção da curvatura de `path_arc` é decidida pelo sinal — positivo e negativo curvam para lados opostos.
> - O `alpha` de `TangentLine` é uma **razão de parâmetro da curva**, não uma coordenada x — quando a curva se afasta muito, o "ponto médio" não é necessariamente o ponto médio geométrico.
> - `Elbow` tem apenas 0.2 de comprimento por padrão; é uma pequena marca de canto, não um eixo de coordenadas.

### Arrow, Vector (em `02-Lines-and-Arrows-arrows.mp4`), DoubleArrow (em `02-Lines-and-Arrows-arrows.mp4`, `tests/test_double_arrow.py` dedicado)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) os dois primeiros argumentos posicionais são `start` e `end`, ou seja, `Arrow(LEFT*2, RIGHT*2)`; um `Mobject` também funciona |
| `stroke_width` | `float` | `6` | largura do contorno (incluindo a haste) |
| `buff` | `float` | `0.25` | recuo nas duas extremidades — observe que o padrão de `Arrow` é **0.25** (o de `Line` é 0), então a ponta para totalmente dentro do ponto extremo |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | limite superior para comprimento da ponta / comprimento da seta; quanto mais curta a seta, mais a ponta encolhe automaticamente, **não ajuste manualmente** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | limite superior para largura do contorno / comprimento da seta, para que uma seta curta não vire um "caroço gordo"; **não ajuste manualmente** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) direção / coordenadas da extremidade apontando desde a origem |
| `buff` | `float` | `0` | (`Vector`) recuo inicial; por padrão, começa exatamente na origem |

> **Retornos**: uma linha com uma ponta de seta. Métodos comuns: `Arrow.scale(factor, scale_tips=True)` (se a ponta é escalada junto), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` retorna um rótulo das coordenadas da extremidade (uma `Matrix`). `DoubleArrow` aceita exatamente os mesmos parâmetros que `Arrow`, apenas tem uma ponta em ambas as extremidades.

#### Exemplo: uma seta comum, uma seta curta e grossa, uma de duas pontas e um rótulo de coordenadas de vetor

Quatro grupos de setas:

- uma `Arrow` azul de comprimento comum;
- uma seta vermelha curta e grossa — os limites `max_*_ratio` encolhem a ponta e restringem a largura do contorno automaticamente, então cabeça e corpo permanecem proporcionais;
- uma `DoubleArrow` roxa mostrando uma linha de cota;
- dois `Vector`s abaixo, o da direita rotulando `(2, 1)` ao lado de sua extremidade com `coordinate_label()`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Arrow: as razões são controladas automaticamente, uma linha curta nunca parece desequilibrada ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # comprimento comum
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=1.3)   # desenha a seta comum + legenda

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # curta e grossa: a razão da ponta é limitada automaticamente
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=1.3)   # desenha a seta curta e grossa + legenda

        # —— DoubleArrow: uma ponta em ambas as extremidades ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # de duas pontas (uma linha de cota, movida para a direita para abrir espaço para o rótulo de coordenadas)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=1.3)   # desenha a seta de duas pontas + legenda

        # —— Vector: começa na origem + coordinate_label rotula as coordenadas ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # vetor de direção (da "origem" em direção ao destino)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=1.3)   # desenha o vetor + legenda

        v2 = Vector([2, 1, 0], color=TEAL)   # coloca na origem: coordinate_label arredonda as coordenadas de mundo da extremidade
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # rótulo (2, 1) ao lado da extremidade
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=1.0)   # desenha o vetor
        win.play(FadeIn(lab), FadeIn(c5), run_time=1.0)   # o rótulo de coordenadas + legenda
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro grupos de setas aparecem um após o outro.

- A primeira linha é uma seta azul comum (`buff=0` faz a ponta se alinhar com o ponto final).
- A seta vermelha da segunda linha tem apenas 3.2 de comprimento, mas recebe `stroke_width=14` — os limites `max_*_ratio` encolhem a ponta e restringem a largura do contorno automaticamente, então ela ainda parece equilibrada.
- A `DoubleArrow` roxa no canto superior direito tem uma ponta em ambas as extremidades e é a forma padrão de anotar uma "distância entre dois pontos".
- Dos dois `Vector`s abaixo, o segundo coloca um rótulo de coordenadas `(2, 1)` ao lado de sua ponta de seta com `coordinate_label()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> Nota:
>
> - O `buff` de `Arrow` tem padrão **0.25** (o de `Line` é 0); para a ponta encostar exatamente no ponto final, escreva `buff=0` explicitamente.
> - Os dois parâmetros `max_*_ratio` são "à prova de erro" — são o único motivo para uma seta curta e grossa não ficar deformada, então **não** os reduza.
> - `Vector` nasce na origem com `buff=0`; para movê-lo, use `.shift(...)`; `coordinate_label()` retorna uma `Matrix` comum, então você mesmo o posiciona com `.next_to(...)` (que é o que o exemplo faz).
> - **Armadilha**: `coordinate_label()` rotula as **coordenadas de mundo atuais da extremidade** e as arredonda porque `integer_labels=True` — o exemplo coloca deliberadamente o vetor na origem para que a extremidade seja exatamente `(2,1)`; se você fizer `.shift(...)` antes de rotular, o que será rotulado é a coordenada deslocada (em testes, esta página uma vez rotulou `(5, -2)` após `shift([2.8,-2.6])`).

---

Veja também: [Pontas de seta](02b-Linhas-e-setas-2-a-classe-base-de-ponta-e-sete-formatos-de-ponta-de-seta.md) · [Ângulos e caixas de destaque](04-Ângulos-e-caixas-de-anotação-1-ângulos-e-caixas-de-destaque.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
