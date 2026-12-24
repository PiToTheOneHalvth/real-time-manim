# Linhas e setas (2): a classe base de ponta e sete formatos de ponta de seta

Continuando de [Linhas e setas (1)](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md): `TipableVMobject` é a classe base de todo objeto que "pode receber uma ponta de seta" (`Line` / `Arrow` / `Arc` / `Circle` todos herdam dela). Esta página primeiro aborda seus três parâmetros de construtor e os dois métodos `add_tip` / `get_tip`, depois apresenta os sete formatos de ponta intercambiáveis (`mobject/geometry/tips.py`).

Pontas são curvas personalizadas e passam pelo fallback genérico de bezier — a classe base de ponta e os sete formatos de cabeça de seta foram verificados na renderização (2026-10-11), e ambos os exemplos desta página foram renderizados e verificados.

## Parâmetros

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | comprimento da ponta (informado na construção; `add_tip(tip_length=)` pode substituí-lo) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | vetor normal do plano em que a ponta está; **não altere** |
| `tip_style` | `dict \| None` | `None` | um dict de substituições de estilo da ponta, normalmente deixado como `None` |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) informe diretamente uma **instância de ponta pronta** — escolha entre isto e `tip_shape` |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) passe a **classe em si** (sem parênteses), por exemplo `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) substitui o comprimento da ponta informado na construção |
| `tip_width` | `float \| None` | `None` | (`add_tip`) substitui a largura da ponta |
| `at_start` | `bool` | `False` | `True` = instala a ponta na extremidade **inicial** (por padrão, ela vai na extremidade final) |

> **Retorna**: `add_tip(...)` retorna o próprio objeto (encadeável, funciona com `.animate`); `get_tip()` retorna o objeto de ponta — observe que ele **não recebe argumentos** (não é `get_tip(0)`), e com duas pontas retorna a da extremidade final; para obter todas de uma vez use `get_tips()` (retornadas na ordem em que foram instaladas). `TipableVMobject` normalmente não é instanciado diretamente; em vez disso, você chama seus métodos em um objeto pronto, como `Line` / `Arc`.

#### Exemplo: instalando, obtendo e trocando pontas em linhas e arcos

Cinco linhas:

- a primeira é uma linha nua **sem ponta**;
- a segunda recebe `tip_length=0.6` na construção; então `add_tip()` instala uma ponta e `get_tip()` a obtém de volta e a colore de amarelo (comprovando que foi obtida);
- a terceira instala a ponta na extremidade esquerda com `at_start=True`;
- a quarta informa uma ponta quadrada pronta com `tip=`;
- à direita, um arco também tem uma ponta instalada em sua cauda.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— linhas não têm ponta por padrão; add_tip() instala uma na hora ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line não tem ponta por padrão
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=1.2)   # desenha a linha nua + legenda

        # —— tip_length é informado na construção; get_tip() obtém o objeto de ponta de volta ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # informa tip_length na construção
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # a legenda fica abaixo
        win.play(Create(ln2), run_time=1.0)   # desenha a linha nua primeiro
        win.play(ln2.animate.add_tip(), run_time=1.0)   # instala a ponta com tip_length=0.6
        tip = ln2.get_tip()   # obtém de volta a ponta recém-instalada (get_tip não recebe argumentos)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.9)   # colore a ponta de amarelo para provar que foi obtida

        # —— at_start: instala a ponta na extremidade inicial ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # o início fica à esquerda
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.9)   # desenha a linha nua primeiro
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=1.0)   # instala a ponta na extremidade esquerda

        # —— tip=: informa diretamente uma instância de ponta pronta ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # prestes a instalar uma ponta quadrada
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # a legenda fica abaixo
        win.play(Create(ln4), run_time=0.9)   # desenha a linha nua primeiro
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=1.0)   # instala a instância pronta da ponta quadrada

        # —— qualquer arco também pode receber uma ponta (uma cabeça de seta na cauda do arco) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # um arco no canto superior direito
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=1.0)   # desenha o arco primeiro
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=1.0)   # instala uma ponta na cauda do arco + legenda
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: as quatro primeiras linhas percorrem as quatro maneiras de usar `add_tip`.

- Uma linha nua não tem ponta.
- Uma ponta com comprimento `0.6` fixado na construção (`get_tip()` a obtém e a colore de amarelo, para que você veja visivelmente que ela "foi obtida").
- `at_start=True` instala a ponta na outra extremidade.
- `tip=ArrowSquareTip(...)` instala uma instância pronta.

O lado direito mostra que "pontas não pertencem apenas a linhas": um `Arc` recebe uma ponta em sua cauda, com a legenda destacando `tip_length=0.3`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> Nota:
>
> - `get_tip()` **não recebe argumentos** (qualquer referência antiga mostrando `get_tip(0)` está errada); para todas as pontas use `get_tips()`.
> - `tip=` recebe uma **instância**, enquanto `tip_shape=` recebe uma **classe** — escreva `tip_shape=ArrowSquareTip` sem parênteses, e `tip=ArrowSquareTip(length=0.42)` com eles.
> - Quando um `tip_length` de construção e `add_tip(tip_length=)` aparecem juntos, o último prevalece.
> - `Line` é nua, sem ponta por padrão; `Arrow` é a que já vem com ponta — não espere que uma ponta apareça em uma `Line` sozinha.

### Os sete formatos de ponta: valores válidos para tip_shape

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | vazada `0` / preenchida `1` | se é preenchida; observe que `StealthTip` é **preenchida** por padrão (`1`) |
| `stroke_width` | `float` | vazada `3` / preenchida `0` | largura do contorno, complementar ao preenchimento |
| `length` | `float` | `0.35` (`0.175` para `StealthTip`) | comprimento da ponta; nas versões preenchidas, é repassado via `**kwargs` (verificado: `ArrowTriangleFilledTip(length=0.5)` funciona) |
| `width` | `float` | `0.35` | largura da ponta; apenas `ArrowTriangleTip` a lista explicitamente, os outros formatos são "comprimento igual à largura" ou a recebem via `**kwargs` |
| `start_angle` | `float` | `PI` | orientação da ponta (radianos); **não altere** |

> **Retorna**: a própria classe de ponta (uma subclasse de `ArrowTip`; `ArrowTip` herda `VMobject`). As sete vêm em pares — versões vazadas são `fill_opacity=0 + stroke_width=3` e versões preenchidas são `fill_opacity=1 + stroke_width=0`; a única exceção é `StealthTip`, que não tem versão vazada pareada, já vem preenchida e é mais curta e menor.

#### Exemplo: sete pontas comparadas linha a linha

Sete setas azuis com os mesmos parâmetros (`buff=0`, `stroke_width=6`), cada uma alterando apenas `tip_shape=`, com os nomes das classes listados à direita. Observe que `tip_shape` recebe uma **classe** (sem parênteses); `StealthTip` é uma ponta curta preenchida, e os três grupos `Arrow*Tip` trazem cada um um par vazado e preenchido.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # os sete nomes das classes de ponta
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # as sete classes em si (passe classes, não instâncias)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # coordenadas y das sete linhas
        for name, shape, y in zip(names, shapes, ys):   # desenha linha a linha: seta + nome da classe à direita
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape recebe uma "classe", sem parênteses
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=1.0)   # desenha a seta + a legenda com o nome da classe
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `zip` alinha três listas — nomes das classes, classes e coordenadas y — e faz um loop por sete linhas; cada linha é uma seta azul com os mesmos parâmetros cuja única variável é `tip_shape=`, com o nome da classe fixado à direita. A comparação é imediata: `StealthTip` é preenchida e tem a ponta mais curta; os grupos triângulo / círculo / quadrado colocam cada um a versão vazada (contorno fino) acima e a versão preenchida (sólida) abaixo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> Nota: `tip_shape=` recebe uma **classe, não uma instância** — se você escrever `tip_shape=ArrowSquareTip()` (com parênteses), deve trocar para `tip=ArrowSquareTip(...)`. Para mudar a ponta padrão de uma `Arrow` para algum formato, basta `Arrow(..., tip_shape=...)` (que é exatamente o que este exemplo faz); ao trocar estilos em massa, guardar `tip_shape` em uma variável e passá-la é o menos trabalhoso.

---

Veja também: [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md) · [Ângulos e caixas de destaque](04-Ângulos-e-caixas-de-anotação-1-ângulos-e-caixas-de-destaque.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
