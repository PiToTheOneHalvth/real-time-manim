# Formas básicas (2): pontos de anotação, setores anulares e curvas livres

Retomando a família do arco e do círculo em [Formas básicas (1)](01-Formas-básicas-1-arcos-círculos-e-pontos.md): esta página cobre três grupos de objetos — pontos de ênfase / de rótulo e elipses, setores anulares e anéis no estilo de gráfico de pizza, e Béziers cúbicas desenhadas à mão, além de polígonos cujas "arestas são arcos entre os vértices".

Os que passam pela via **nativa**:

- `Ellipse` (uma subclasse de `Circle`, classe principal já verificada na renderização, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (subclasses de `Dot`, `arc.py:826/846` → `_send_dot` nativo);
- a família de setores anulares `AnnularSector` / `Sector` / `Annulus` (subclasses de `Arc` / `Circle` → `_send_arc` nativo, com testes dedicados `tests/test_arc_fill.py` e `tests/test_passing_flash_and_fill.py`).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` são descendentes diretos de `VMobject` e passam pelo fallback genérico, mas já renderizam corretamente com os exemplos desta página. Ambos os exemplos desta página foram renderizados e verificados no RTM.

## Parâmetros

### AnnotationDot (em `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), LabeledDot (em `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) raio — 1,3x o padrão de `Dot`; **aceita** qualquer número positivo |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) largura do contorno; `0` remove o anel branco |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) cor do contorno |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) cor de preenchimento; **aceita** qualquer string de cor / `ManimColor` |
| `label` | `str \| MathTex \| Text \| Tex` | obrigatório | (`LabeledDot`) o rótulo no centro do ponto; uma string é renderizada automaticamente como `MathTex` (itálico matemático), então passe um objeto `Text` diretamente se quiser uma fonte normal |
| `radius` | `float \| None` | `None` | (`LabeledDot`) raio; quando é `None`, adapta-se ao tamanho do rótulo |
| `buff` | `float` | `0.1` | (`LabeledDot`) espaço entre o rótulo e a borda do ponto; só se aplica quando `radius=None` e ele se adapta automaticamente |
| `width` | `float` | `2` | (`Ellipse`) comprimento do eixo horizontal |
| `height` | `float` | `1` | (`Ellipse`) comprimento do eixo vertical |

> **Retorna**: um objeto de ponto / elipse (uma subclasse de `Dot` ou `Circle`). `AnnotationDot` difere de `Dot` exatamente por "contorno branco + preenchimento azul + um tamanho acima"; `LabeledDot` coloca `label` no centro do ponto e o escala automaticamente.

#### Exemplo: pontos de ênfase, pontos de rótulo e duas elipses

Da esquerda para a direita, primeiro contrasta `AnnotationDot` com o `Dot` padrão (qual deles é "o ponto de ênfase" fica óbvio à primeira vista); no meio, coloca um `LabeledDot` cujo raio se adapta ao rótulo e um com `radius` manual; à direita, desenha duas elipses, uma achatada e uma alta, usando `width` / `height`.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— AnnotationDot: um ponto de ênfase com contorno branco (em contraste com o Dot padrão) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # padrão: preenchimento azul, contorno branco 5, raio 0.104 (sem argumento posicional; mova depois de criar)
        d = Dot([-2.7, 0.6, 0])   # para comparação: o pequeno ponto branco padrão (raio 0.08, sem contorno)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # centraliza o rótulo abaixo dos dois pontos
        win.play(FadeIn(ad), FadeIn(d), run_time=1.0)   # surge com ambos os pontos juntos
        win.play(FadeIn(l1), run_time=0.8)   # surge com o rótulo

        # —— LabeledDot: um ponto com um rótulo no centro (uma string é renderizada automaticamente como MathTex) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # o raio se adapta ao rótulo
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # raio definido manualmente
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # coloca o rótulo abaixo dos dois pontos de rótulo
        win.play(FadeIn(ld1), run_time=1.0)   # um ponto de rótulo com raio adaptativo
        win.play(FadeIn(ld2), run_time=1.0)   # um ponto de rótulo com raio manual
        win.play(FadeIn(l2), run_time=0.8)   # surge com o rótulo

        # —— Ellipse: width / height, os dois comprimentos dos eixos ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # elipse achatada
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # elipse alta
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # coloca o rótulo abaixo das duas elipses
        win.play(Create(e1), run_time=1.2)   # desenha a elipse achatada
        win.play(Create(e2), run_time=1.2)   # desenha a elipse alta
        win.play(FadeIn(l3), run_time=0.8)   # surge com o rótulo
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadro é dividido em três blocos da esquerda para a direita.

- À esquerda, um ponto azul e um branco ficam lado a lado: `AnnotationDot` tem preenchimento azul e contorno branco e é um tamanho acima do `Dot` padrão ao lado, então fica imediatamente claro qual é o "ponto de ênfase".
- No meio, `LabeledDot("x")` com raio adaptado ao rótulo aparece primeiro, depois `LabeledDot("42")` com `radius=0.55` manual.
- À direita, uma elipse "achatada" e uma "alta" são desenhadas uma após a outra, mostrando diretamente qual eixo `width` / `height` alonga.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> Nota:
>
> - Um rótulo em string em `LabeledDot` passa por `MathTex` (itálico matemático); para usar uma fonte normal (digamos, texto corrido), passe um objeto `Text("label")` diretamente.
> - O construtor de `AnnotationDot` **não tem argumento posicional** — o primeiro argumento posicional é `radius`. Escrever coordenadas como `AnnotationDot([-4.2, 0.6, 0])` as trata como o raio e desenha um círculo enorme e estranho na origem (o exemplo desta página passou por isso nos testes); mova-o com `.move_to(...)` / `.shift(...)` em vez disso.
> - O preenchimento azul padrão de `AnnotationDot` pode conflitar com outras formas azuladas, então lembre-se de alterar `fill_color=` quando a figura já tiver uma cor dominante.

### AnnularSector / Sector / Annulus (`_send_arc` nativo, em `01b-Basic-Shapes-Advanced-sectors.mp4`), CubicBezier / ArcPolygon / ArcPolygonFromArcs (fallback genérico, no mesmo vídeo)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

A família de setores anulares (`Sector` e `Annulus` compartilham os seguintes parâmetros com `AnnularSector`):

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | raio interno; `Sector` não tem esse parâmetro (é o caso especial `inner_radius=0` e aceita apenas `radius`) |
| `outer_radius` | `float` | `2` | raio externo (o mesmo para `Annulus`); **aceita** qualquer número positivo maior que o raio interno |
| `radius` | `float` | `1` | (`Sector`) raio do setor |
| `angle` | `float` | `TAU/4` (90°) | ângulo de varredura (radianos); um valor negativo o inverte |
| `start_angle` | `float` | `0` | ângulo inicial (radianos) |
| `fill_opacity` | `float` | `1` | opacidade do preenchimento; cor sólida plana por padrão |
| `stroke_width` | `float` | `0` | largura do contorno; **sem contorno** por padrão; defina você mesmo se quiser um contorno |
| `color` | `ManimColor` | `WHITE` | cor (branco por padrão; lembre-se de alterá-la em cenas de gráfico) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) sinalizador de caminho fechado, **não altere** |

Curvas desenhadas à mão e polígonos com arcos:

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | obrigatório | (`CubicBezier`) início / fim da curva (as âncoras ficam sobre a curva) |
| `start_handle` / `end_handle` | `Point3DLike` | obrigatório | (`CubicBezier`) alças de controle no início / fim (esses pontos não ficam sobre a curva, eles apenas a "puxam") |
| `*vertices` | `Point3DLike...` | obrigatório | (`ArcPolygon`) coordenadas dos vértices — **um grupo por parâmetro? Não — cada argumento posicional é um vértice** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) o ângulo de curvatura compartilhado por todas as arestas (radianos) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) curvatura com raio fixo; ignorado quando `angle` é fornecido |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) curvatura personalizada por aresta (um dicionário `{"radius":..., "arc_center":...}` por aresta); escolha entre isto e `angle` |
| `*arcs` | `Arc \| ArcBetweenPoints...` | obrigatório | (`ArcPolygonFromArcs`) arcos já desenhados, exigidos como **unidos ponta a ponta** (o `end` anterior == o `start` seguinte) |

> **Retorna**: um objeto de bloco / curva preenchido. `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier` herda `VMobject`, e seus pontos de extremidade podem ser lidos com `get_start()` / `get_end()`.

#### Exemplo: a família de setores anulares em três peças, uma Bézier e um polígono com arestas em arco

A linha superior tem três formas preenchidas da esquerda para a direita: um `AnnularSector` com raio interno e externo ajustáveis, um `Sector` de gráfico de pizza e um `Annulus` de rosquinha; a linha inferior tem três "linhas": uma `CubicBezier` em forma de S puxada a partir de quatro pontos, um `ArcPolygon` cujos três vértices são unidos por arestas curvadas em `PI/6` e um `ArcPolygonFromArcs` feito de dois arcos unidos ponta a ponta.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— Primeira linha: três blocos preenchidos de "setor anular / anel" ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # setor anular
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=1.2)   # desenha o setor anular

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # setor sólido (uma fatia de gráfico de pizza)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=1.2)   # desenha o setor sólido

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # anel (rosquinha)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=1.2)   # desenha o anel

        # —— Segunda linha: uma Bézier desenhada à mão e um polígono com arcos entre seus vértices ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # duas âncoras + duas alças de controle
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=1.2)   # desenha a curva Bézier em forma de S

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # três vértices, arestas unidas por arcos
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=1.2)   # desenha o triângulo com arestas em arco

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # o primeiro arco, arqueando para cima
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # o segundo arco, mergulhando para baixo
        apa = ArcPolygonFromArcs(a1, a2)   # une os dois arcos ponta a ponta em um único objeto
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.9)   # desenha o primeiro arco
        win.play(Create(a2), run_time=0.9)   # depois o segundo
        win.play(FadeIn(cap6), run_time=0.8)   # surge com o rótulo
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: a linha superior desenha três formas preenchidas uma após a outra, cada uma com uma pequena legenda.

- O setor anular laranja: `inner_radius=0.5` esvazia o centro.
- A fatia vermelha do gráfico de pizza: um `Sector`, sólido até o centro.
- O anel verde: uma rosquinha com raio interno de 0.4 e raio externo de 1.0.

A linha inferior desenha três "linhas" uma após a outra: primeiro uma Bézier cúbica roxa em forma de S puxada a partir de quatro pontos, depois um triângulo com arestas em arco "com três vértices cujas arestas se curvam em `angle=PI/6`", e por fim dois `ArcBetweenPoints` (um arqueando para cima, outro mergulhando para baixo) unidos por `ArcPolygonFromArcs` em um único objeto contínuo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> Nota:
>
> - `Sector` é o setor "cortado até o centro"; para esvaziar o centro de um anel você precisa usar `AnnularSector`; a família de setores anulares tem `fill_opacity=1, stroke_width=0` por padrão (cor plana, sem linhas), então adicione `stroke_width=2` você mesmo se quiser um visual de wireframe.
> - `ArcPolygonFromArcs` exige que arcos vizinhos sejam **estritamente unidos ponta a ponta** (o `end` do primeiro arco no mesmo ponto que o `start` do segundo); um pequeno desvio deixa uma lacuna.
> - A ordem dos quatro argumentos posicionais de `CubicBezier` é "âncora inicial → alça inicial → alça final → âncora final"; não troque as âncoras e as alças — trocadas, a curva voa para fora do intervalo esperado.
> - A concavidade de cada aresta de `ArcPolygon` é decidida **pela ordem em que os vértices são escritos junto com o sinal de `angle`**: este exemplo escreve os pontos "topo → esquerda → direita" e obtém arestas de arco côncavas para dentro (como uma estrela de três pontas); mudar a ordem dos vértices ou o sinal de `angle` inverte a concavidade.

---

Veja também: [Formas básicas](01-Formas-básicas-1-arcos-círculos-e-pontos.md) · [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md) · [Polígonos e estrelas](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Retângulos e polígonos especiais](03b-Polígonos-e-estrelas-2-retângulos-e-polígonos-especiais.md)
