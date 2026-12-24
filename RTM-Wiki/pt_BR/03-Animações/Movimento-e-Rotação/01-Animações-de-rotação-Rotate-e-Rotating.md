# Animações de rotação: Rotate e Rotating

O "7.1 Rotation" do manual tem duas classes: `Rotate` gira um objeto por `angle` **de uma só vez** (a versão nativa do RTM pré-calcula uma rotação real quadro a quadro quando um pivô explícito ou um eixo não-z é fornecido); `Rotating` é um giro contínuo que "na verdade gira quadro a quadro".

Ambas as classes são verificadas como renderizáveis (`Rotate`/`Rotating` passam pela implementação nativa do RTM), e os três exemplos têm cada um seu próprio clipe.

## Parâmetros

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

Herda de `Rotate(Animation)` (implementação nativa do RTM, `real_time_manim/animations/rotate.py`; **não** é uma subclasse de `Transform`). Gira o objeto por `angle` radianos **de uma só vez** (padrão `PI`).

O RTM usa **pré-cálculo quadro a quadro** — quando um `about_point`/`about_edge` explícito (ou um eixo não-z) é fornecido, cada quadro aplica uma rotação real do conjunto de pontos / uma órbita em torno do pivô, e o estado final corresponde ao CE ponto a ponto; quando apenas gira em torno do próprio centro do objeto com o eixo paralelo a z, recai sobre o canal de desenho escalar do renderizador (o mais barato).

Quando `about_point` não é fornecido, usa-se o centro do objeto; `about_edge` permite que uma borda da caixa delimitadora atue como centro de rotação (por exemplo, `about_edge=UP`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto que está sendo girado |
| `angle` | `float` | `PI` | ângulo de rotação (radianos). **aceita** valores em radianos como `PI`, `2*PI/3`, `90 * DEGREES` |
| `axis` | `Vector3DLike` | `OUT` | eixo de rotação (em 2D esse é o eixo z). Já conectado (concluído em 2026-10-16, teste `tests/test_gap_transform_motion.py`): com o eixo paralelo a ±z ele usa o canal de desenho escalar e inverte o ângulo pelo sinal do eixo (`axis=IN` gira no sentido contrário, o que antes não fazia absolutamente nada); outros eixos passam por uma rotação 3D de Rodrigues quadro a quadro (em uma cena 2D isso se manifesta como compressão em perspectiva, em uma cena 3D como uma rotação completa). **Nota de uso**: `axis` é fundamentalmente um parâmetro 3D, então alterá-lo em 2D geralmente não tem efeito visível (paralelo a z é equivalente a um espelhamento/reversão) |
| `about_point` | `Point3DLike \| None` | `None` | centro de rotação; `None` usa `mobject.get_center()`; **aceita** um ponto de coordenada |
| `about_edge` | `Vector3DLike \| None` | `None` | quando `about_point` é `None`, uma borda da caixa delimitadora pode substituir o centro (por exemplo, `UP`). Já conectado (concluído em 2026-10-16): precedência `about_point` > `about_edge` (usa `get_critical_point(about_edge)`) > se nenhum for fornecido, mantém-se o próprio centro padrão |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time`, `rate_func`…). O `Rotate` nativo do RTM não é uma subclasse de `Transform`, então os dois kwargs `path_arc`/`path_func` ainda são engolidos em `Rotate` — um caminho em arco exige passar por `Transform` (veja [Transform Core](../Transformações/01-Núcleo-de-transformação-transformar-A-em-B.md)) |

> **Retorna**: `Animation` (entregue-o a `play` para reproduzi-lo).

#### Exemplo: girar 120° em torno de um ponto fixo laranja

O ponto laranja é o centro de rotação; o quadrado azul orbita em torno dele por 120°; `rate_func=smooth` suaviza a entrada e a saída.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # centro de rotação
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # quadrado azul
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # esmaece o rótulo e as formas
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # parâmetro "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # parâmetro "run_time / rate_func"
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: o `Rotate` nativo do RTM, quando recebe um `about_point` explícito, **pré-calcula uma rotação real por quadro** — cada ponto do quadrado azul orbita o ponto laranja por 120°; somente quando `about_point` não é fornecido ele recai sobre o giro em torno do próprio centro do objeto.

O giro de 120° leva 1,6 segundos, e `rate_func=smooth` suaviza a entrada e a saída.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> Nota:
>
> - `Rotate` gira para um **estado final interpolado**; mas a versão nativa do RTM, quando recebe um `about_point`/`about_edge` explícito (como faz o exemplo), **pré-calcula a rotação/órbita real quadro a quadro**, então o estado final corresponde ao CE ponto a ponto. Somente quando gira em torno do próprio centro com o eixo paralelo a z ele usa o canal escalar do renderizador.
> - `axis`/`about_edge` já estão conectados no lado do RTM (marcados na tabela de parâmetros, teste `tests/test_gap_transform_motion.py`). Em 2D, `axis` só tem efeito visível quando paralelo a ±z (`axis=IN` gira no sentido contrário); para um giro contínuo que "realmente gira a cada quadro", veja os dois exemplos de `Rotating` abaixo.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

Herda de `Rotating(Animation)` (**não** é subclasse de `Rotate`, nem de `Transform`), de `real_time_manim/animations/rotating.py`. É uma animação de **rotação contínua**: a cada quadro ela redefine o objeto ao seu estado inicial e então o gira por `rate_func(alpha)*angle` (com um `about_point`/`about_edge` explícito ou um eixo não-z ela pré-calcula uma rotação 3D real / centrada no pivô por quadro).

Assim ela "realmente gira" e não se distorce pela interpolação. Por padrão, dá uma volta completa em 5 segundos a taxa constante, bom para engrenagens, ponteiros de relógio e objetos 3D.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto que está sendo girado |
| `angle` | `float` | `TAU` | ângulo total de rotação (radianos). **aceita** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | o padrão da assinatura nativa do RTM é **`None`** (semanticamente equivalente a `OUT`: `_is_3d_axis()` trata `None` como um eixo não-3D, e `interpolate` o trata como `OUT`); **o padrão da assinatura do ManimCE está escrito como `OUT`** — os dois se comportam igual, só a grafia do padrão difere. **aceita** `OUT` (para frente) e `IN` (giro reverso em um quadro 2D) |
| `about_point` | `Point3DLike \| None` | `None` | centro de rotação; `None` usa o centro do objeto. Passar um valor explícito pré-calcula uma órbita real por quadro |
| `about_edge` | `Vector3DLike \| None` | `None` | quando `about_point` é `None`, uma borda da caixa delimitadora atua como pivô (por exemplo, `UP` = a borda superior como dobradiça) |
| `run_time` | `float` | `5` | duração total (segundos) |
| `rate_func` | `Callable` | `linear` | função de progresso. **aceita** `linear` (taxa constante), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation`. Não é uma subclasse de `Transform`, então `path_arc`/`path_func` são engolidos e não fazem nada |

> **Retorna**: `Animation` (entregue-o a `play` para reproduzi-lo).

#### Exemplo: axis=IN inverte o giro em um quadro 2D

Uma seta dourada gira continuamente 180° com `Rotating`, e `axis=IN` inverte a direção do giro no quadro 2D.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # seta dourada
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # esmaece o rótulo e a seta
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # parâmetro "angle / axis=IN" (giro reverso no quadro 2D)
                          run_time=2.3, rate_func=linear))       # parâmetro "run_time / rate_func"
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: `Rotating` redefine o objeto ao seu estado inicial a cada quadro e então o gira por `rate_func(alpha)*angle`, então ela "realmente gira" e não se distorce pela interpolação; `linear` é taxa constante. Com o mesmo `angle=180*DEGREES`, trocar `axis` do padrão `OUT` para `IN` inverte a direção do giro no quadro 2D.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### Exemplo: about_edge inverte 90° com a borda superior como dobradiça

Um triângulo verde-azulado (teal) inverte 90° em torno de sua borda superior como uma dobradiça.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # triângulo verde-azulado
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # esmaece o rótulo e o triângulo
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # parâmetro "about_edge=UP" (a borda superior como dobradiça)
                          run_time=2.5, rate_func=rush_into))       # parâmetro "run_time / rate_func"
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: `about_edge=UP`, sem `about_point` fornecido, usa a borda superior da caixa delimitadora como pivô — o triângulo balança como uma dobradiça pendurada na borda superior; `rate_func=rush_into` é lento no começo e rápido depois, terminando de forma nítida.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

Não demonstrado: `axis` / `about_edge` de `Rotate` — já conectados (concluído em 2026-10-16, o teste `tests/test_gap_transform_motion.py` cobre o giro reverso com `axis=IN`, a precedência de pivô de `about_edge` e o caminho 3D de Rodrigues com eixo não-z), mas esta página ainda não tem um clipe dedicado. Os parâmetros de mesmo nome de `Rotating` são demonstrados pelos dois exemplos acima.

---

Veja também: [Caminho ao longo de uma trajetória e Homotopia](02-Movendo-se-ao-longo-de-um-caminho-e-homotopia-MoveAlongPath-Homotopy.md) · [Wait, Rate e Speed](../Espera-e-Taxa/01-Espera-taxa-e-velocidade-Wait-ChangeSpeed-Animation.md) · [Escala, rotação e alongamento (métodos de Mobject)](../../02-Mobject/04-Escalonamento-rotação-e-alongamento.md)
