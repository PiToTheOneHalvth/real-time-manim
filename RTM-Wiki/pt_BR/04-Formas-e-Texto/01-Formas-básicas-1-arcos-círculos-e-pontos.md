# Formas básicas (1): arcos, círculos e pontos

Esta seção cobre o lote mais básico de formas em geometria: a família de arcos (`Arc` / `ArcBetweenPoints` / `TangentialArc`), a seta curva entre dois pontos, e círculos e pontos preenchidos.

Essas classes são todas definidas em `mobject/geometry/arc.py`, com a cadeia de herança `Arc → TipableVMobject → VMobject`. Portanto, elas aceitam uma ponta de seta de imediato (veja [Pontas de seta](02b-Linhas-e-setas-2-a-classe-base-de-ponta-e-sete-formatos-de-ponta-de-seta.md)), e também aceitam estilos de preenchimento e contorno (veja [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)).

Os três exemplos desta página foram renderizados e verificados no RTM.

## Parâmetros

### Arc, ArcBetweenPoints (em `01-Basic-Shapes-arc.mp4`), TangentialArc (em `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | raio do arco, qualquer número positivo; em `ArcBetweenPoints` o padrão é `None` (derivado de `angle`) |
| `start_angle` | `float` | `0` | (`Arc`) ângulo inicial (radianos): 0 é para a direita, no sentido anti-horário é positivo |
| `angle` | `float` | `TAU/4` (90°) | ângulo de varredura (radianos): negativo vai no sentido horário; `ArcBetweenPoints` / `TangentialArc` usam-no para controlar a direção e o tamanho da curvatura |
| `num_components` | `int` | `9` | (`Arc`) número de segmentos do arco, quanto maior mais suave; **não altere**, o padrão já é suficiente |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) coordenadas do centro |
| `start` / `end` | `Point3DLike` | obrigatório | (`ArcBetweenPoints`) coordenadas dos dois pontos extremos do arco |
| `line1` / `line2` | `Line` | obrigatório | (`TangentialArc`) os dois **objetos de linha** que participam da interseção (a interseção é calculada internamente para fixar o centro do arco), não vetores de direção |
| `radius` | `float` | obrigatório | (`TangentialArc`) raio do arco do canto, **sem padrão, você precisa passá-lo** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) escolha um dos `(±1, ±1)`, selecionando o canto em um dos quatro quadrantes da interseção |

> **Retorna**: um objeto de arco (uma subclasse de `Arc`). Métodos somente leitura comuns: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (o ângulo de varredura real).

#### Exemplo: três arcos em sequência

Desenha três classes de arco em um único vídeo:

- `Arc` usa `arc_center` para fixar o centro diretamente, varrendo um semicírculo superior, e marca a posição do centro com um ponto.
- `ArcBetweenPoints` usa um par de valores positivo / negativo de `angle` para mostrar "para que lado ele curva".
- `TangentialArc` primeiro desenha duas linhas tracejadas que se intersectam, depois constrói um arco de canto na interseção.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # raio 1.2, varrendo 180° no sentido anti-horário a partir da direita
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # ponto do centro = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # rótulo do arco
        l1.next_to(arc, DOWN, buff=0.3)   # posiciona logo abaixo do arco
        win.play(Create(arc), FadeIn(cdot), run_time=1.5)   # desenha o arco e marca o centro com um ponto
        win.play(FadeIn(l1), run_time=0.8)   # surge o rótulo

        # —— ArcBetweenPoints: angle controla a direção e o tamanho da curvatura ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # ângulo positivo (anti-horário): mergulha formando um vale
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # ângulo negativo (horário): arqueia para cima formando uma colina
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=1.3)   # arco de ângulo positivo + rótulo superior
        win.play(Create(ab2), FadeIn(ld), run_time=1.3)   # arco de ângulo negativo + rótulo inferior

        # —— TangentialArc: arco de canto para duas linhas que se intersectam (corner escolhe o quadrante) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # linha horizontal que participa da interseção
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # linha vertical que participa da interseção
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # arco de canto na interseção
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # posiciona abaixo da linha tracejada horizontal para não sobrepor as linhas auxiliares
        win.play(Create(ln1), Create(ln2), run_time=1.2)   # desenha primeiro as duas linhas auxiliares
        win.play(Create(ta), FadeIn(lt), run_time=1.3)   # depois o arco de canto + rótulo
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: desenha três tipos de arco, um após o outro, no quadro.

- À esquerda, `Arc` recebe o centro `arc_center=[-4.6, -1.0, 0]`, um raio de 1.2 e uma varredura de `PI`, desenhando um semicírculo superior e marcando o centro em amarelo.
- No meio, um par de `ArcBetweenPoints` compartilha seus pontos extremos enquanto `angle` é positivo em um e negativo no outro: o ângulo positivo caminha no sentido anti-horário a partir do início, gerando um "vale" alto nas duas pontas e baixo no meio; o ângulo negativo caminha no sentido horário, gerando uma "colina" alta no meio e baixa nas pontas.
- À direita, duas linhas tracejadas cinzas que se intersectam são desenhadas primeiro, depois `TangentialArc` constrói um arco de canto de raio 0.9 na interseção.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> Nota:
>
> - `TangentialArc` recebe dois **objetos `Line`** (ele calcula a interseção internamente para fixar o centro do arco); não passe vetores de direção. Seu `radius` não tem padrão, e esquecê-lo gera um `TypeError` imediato.
> - Para desenhar `Arc` em outro lugar, `arc_center=` é mais intuitivo do que desenhá-lo e depois aplicar `shift`.
> - A regra de curvatura de `ArcBetweenPoints`: com os dois pontos extremos na mesma altura e vistos da esquerda para a direita, um `angle` positivo caminha no sentido anti-horário e gera um "vale abaixo", enquanto um `angle` negativo caminha no sentido horário e gera uma "colina acima".

### CurvedArrow (em `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (em `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | obrigatório | início / fim da seta curva |
| `angle` | `float` | `TAU/4` | (herdado de `ArcBetweenPoints`) ângulo de curvatura: positivo = arco anti-horário, negativo = curva para o outro lado |
| `radius` | `float \| None` | `None` | (herdado) raio explícito; `None` o deriva de `angle` |
| `**kwargs` | — | — | todo o resto é repassado ao arco e à ponta: `color`, `stroke_width`, …; para alterar o formato da ponta veja [Pontas de seta](02b-Linhas-e-setas-2-a-classe-base-de-ponta-e-sete-formatos-de-ponta-de-seta.md) |

> **Retorna**: um objeto de arco com uma ponta de seta. `CurvedDoubleArrow` tem uma ponta em cada extremidade e, fora isso, é exatamente igual a `CurvedArrow`.

#### Exemplo: setas curvas de uma e de duas pontas

Três setas curvas lado a lado: a curvatura padrão (`angle` positivo, mergulhando num vale), um `angle` negativo curvando para o outro lado (arqueando numa colina), e uma `CurvedDoubleArrow` com ponta em ambas as extremidades.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # angle padrão=TAU/4: mergulha formando um vale
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # coloca o rótulo acima da seta
        win.play(Create(ca1), FadeIn(l1), run_time=1.5)   # desenha a seta curva com curvatura padrão

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # ângulo negativo: a curvatura inverte (arqueia para cima formando uma colina)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # coloca o rótulo abaixo (a curva é alta no meio e baixa nas pontas)
        win.play(Create(ca2), FadeIn(l2), run_time=1.5)   # desenha a seta curva com curvatura invertida

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # uma ponta em cada extremidade
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # coloca o rótulo dentro do vale (o lado côncavo, para permanecer na tela)
        win.play(Create(cda), FadeIn(l3), run_time=1.5)   # desenha a seta curva de duas pontas
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: três setas curvas são dispostas de cima para baixo.

- A primeira usa os padrões (`angle=TAU/4`, caminhando no sentido anti-horário), mergulhando num "vale" entre os dois pontos extremos.
- A segunda passa `angle=-TAU/4`: mesmos pontos extremos, mas a curvatura se inverte e ela arqueia numa "colina".
- A terceira, `CurvedDoubleArrow`, tem a mesma forma da primeira mas com uma ponta de seta extra em cada extremidade para significar uma "relação bidirecional"; seu rótulo fica no lado côncavo do vale.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> Nota: para uma seta reta use `Arrow` (veja [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md)); `CurvedArrow` é a versão "com curvatura", e a curvatura é decidida apenas pelo sinal e pelo tamanho de `angle`. Para tornar a curvatura mais evidente, aumente `angle` (por exemplo `PI`), ou passe `radius` diretamente.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (tratado como `1.0`) | (`Circle`) raio; qualquer número positivo |
| `color` | `ManimColor` | `RED` | (`Circle`) cor do contorno — note que o padrão é **vermelho** e **não há preenchimento** por padrão |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) centro do ponto |
| `radius` | `float` | `0.08` | (`Dot`) raio; `0.12` ~ `0.2` é comum para anotações |
| `stroke_width` | `float` | `0` | (`Dot`) largura do contorno; sem contorno por padrão |
| `fill_opacity` | `float` | `1.0` | (`Dot`) opacidade do preenchimento; `<1` gera um ponto semitransparente |
| `color` | `ManimColor` | `WHITE` | (`Dot`) cor do preenchimento |

> **Retorna**: um objeto círculo / ponto. Métodos comuns de `Circle`: `surround(mobject)` (escala-o até envolver qualquer objeto), `point_at_angle(angle)` (obtém um ponto sobre o círculo), `Circle.from_three_points(p1, p2, p3)` (o círculo que passa por três pontos).

#### Exemplo: `surround` e escolha de ponto no círculo, o círculo vermelho padrão e três pontos

À esquerda, um pequeno círculo faz `animate.surround(sq, buffer_factor=1.4)` envolver o quadrado com folga (o padrão 1.2 o envolve mais justo; 1.4 deixa uma folga clara) e um ponto amarelo é fixado a 45° no círculo; no meio, um `Circle()` puro mostra "raio 1 padrão, contorno vermelho"; à direita, três `Dot`s demonstram o estilo padrão, um escalado e recolorido, e um semitransparente.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Circle.surround(): escala um círculo até ele envolver qualquer objeto ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # o quadrado a ser envolvido
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # o círculo começa sem envolvê-lo
        l1 = VGroup(
            Text("Circle.surround(sq,", font_size=22, color=GREY_B),
            Text("buffer_factor=1.4)", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(sq, DOWN, buff=1.0)   # two label lines below the circle, clear of the ring and left edge
        self.add(sq)   # primeiro adiciona o quadrado à cena de forma estática
        win.play(FadeIn(cir), run_time=1.0)   # primeiro mostra o círculo pequeno que não envolve nada
        win.play(cir.animate.surround(sq, buffer_factor=1.4), run_time=1.5)   # the circle moves and scales until it just encloses the square (1.2x margin)
        win.play(FadeIn(l1), run_time=0.8)   # surge o rótulo
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # pega um ponto a 45° no círculo
        win.play(FadeIn(pdot), run_time=0.8)   # marca esse ponto no círculo

        # —— Padrões de Circle: radius=None significa 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # padrão: raio 1, contorno vermelho
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # coloca o rótulo abaixo do círculo vermelho
        win.play(Create(red_c), FadeIn(l2), run_time=1.3)   # desenha o círculo vermelho padrão

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # padrão: raio 0.08, preenchido de branco
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # um ponto laranja maior
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # um ponto azul-petróleo semitransparente
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # coloca o rótulo abaixo do ponto do meio (longe do rótulo do círculo vermelho)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=1.0)   # surge os três pontos juntos
        win.play(FadeIn(l3), run_time=0.8)   # surge o rótulo
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadro é dividido em três blocos da esquerda para a direita.

- À esquerda, o quadrado entra primeiro, um círculo pequeno que "não envolve nada" aparece vindo de cima, então `surround(sq, buffer_factor=1.4)` move e escala o círculo até envolver o quadrado com folga (o `buffer_factor=1.2` padrão o envolve mais justo, enquanto 1.4 deixa uma folga clara entre os cantos do quadrado e o círculo); em seguida `point_at_angle(45°)` marca a circunferência em amarelo.
- O `Circle()` do meio não passa argumento nenhum, mostrando a aparência padrão de "raio 1, contorno vermelho, sem preenchimento".
- À direita, três pontos vão da esquerda para a direita: o ponto branco padrão, um ponto laranja maior e recolorido, e um ponto azul-petróleo semitransparente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> Nota:
>
> - `Circle.surround` usa `buffer_factor` (padrão `1.2`; maior deixa mais espaço, como `1.4` faz no exemplo), não `buff`; ele envolve o próprio objeto, não seu rótulo de legenda.
> - `Circle` **não tem preenchimento** por padrão, apenas contorno; para um círculo preenchido, chame você mesmo `.set_fill(cor, opacidade)`.
> - A cor padrão de `Circle` é **vermelha**, então não confunda com "branco por padrão".
> - O raio padrão de `Dot` é de apenas 0.08, minúsculo num quadro 1080p; para extremidades e anotações de nós comece com `radius=0.12`.

---

Veja também: [Formas básicas avançadas](01b-Formas-básicas-2-pontos-de-anotação-setores-anulares-e-curvas-livres.md) · [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md) · [Polígonos e estrelas](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
