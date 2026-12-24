# Escalonamento, rotação e alongamento

Escale um objeto uniformemente, rotacione-o, espelhe-o e alongue-o ao longo de uma dimensão. Todos os métodos abaixo retornam `self` e podem ser encadeados.

## Parâmetros

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | fator de escala. **Aceita** `0<\|a\|<1` para encolher, `>1` para crescer, e um **valor negativo espelha** |
| `about_point` | point ou `None` (palavra-chave) | `None` | em relação a qual ponto escalar; `None` usa o próprio centro |
| `about_edge` | vector ou `None` (palavra-chave) | `None` | em relação a qual borda escalar (por exemplo, `DOWN` mantém a borda inferior fixa) |

> **Retorna**: `self`. `about_point` / `about_edge` **devem ser passados por palavra-chave**; quando ambos são informados, `about_point` prevalece.

#### Exemplo: três pivôs para `scale`

O quadrado azul é primeiro ampliado 1,6× em relação ao próprio centro, depois reduzido em relação a um ponto vermelho (o ponto permanece no lugar) e, por fim, ampliado em relação à borda inferior (a borda inferior permanece fixa).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # quadrado azul
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # marcador do pivô de escala
        self.add(sq, anchor)   # adiciona-os à cena
        win.play(sq.animate.scale(1.6), run_time=1.2)   # por padrão, escala em relação ao próprio centro
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=1.2)   # escala em relação ao ponto vermelho: a posição do ponto não muda
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=1.2)   # escala em relação à borda inferior: a borda inferior permanece fixa
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadrado azul é escalonado em três etapas, e o ponto vermelho é um marcador visual do "pivô".

- A primeira etapa não adiciona argumentos e amplia 1,6× em relação ao **próprio centro**.
- A segunda, `about_point=RIGHT * 2.5`, reduz 0,6× em relação ao ponto vermelho — o ponto nunca se move e o quadrado encolhe em direção a ele.
- A terceira, `about_edge=DOWN`, amplia 1,8× em relação à borda inferior, então a borda inferior fica fixa e o quadrado cresce para cima.

A diferença entre os três pivôs é evidente na tela.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> Nota: um `scale_factor` negativo faz "escala + espelhamento", efetivamente escalando na direção negativa; em geral `flip` é mais direto se você quer um espelhamento. `scale` é uma transformação puramente geométrica, então a largura do contorno **não** aumenta com ela (para escalar também a largura da linha, use algo como `scale_stroke` ou ajuste `stroke_width` depois).

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `angle` | `float` | — | radianos. **Aceita** `PI / 2`, `90 * DEGREES` (os dois são equivalentes) |
| `axis` | vector | `OUT` | direção do eixo de rotação; a rotação 2D no plano usa o padrão `OUT`, e você só muda o eixo para uma **rotação 3D** |
| `about_point` | point ou `None` (palavra-chave) | `None` | em relação a qual ponto rotacionar; `None` usa o próprio centro |
| `about_edge` | vector ou `None` (palavra-chave) | `None` | em relação a qual borda rotacionar |
| `**kwargs` | `Any` | — | o `Mobject.rotate` base ignora essas palavras-chave; mas classes reais como `Square`/`Circle` passam por `VMobject.rotate`, que **não tem parâmetro `**kwargs`**, então um kwarg extra gera `TypeError` imediatamente |

> **Retorna**: `self`. `rotate_about_origin(angle, axis)` é equivalente a `rotate(angle, axis, about_point=ORIGIN)` — rotacionando em relação à **origem da cena** em vez do próprio centro.

#### Exemplo: a diferença entre `rotate` e a animação `Rotate`

O retângulo primeiro gira 90° com `animate.rotate` (note que isto é interpolação, não um giro contínuo), depois gira 60° em relação a um ponto dado, em seguida gira 180° continuamente com a animação `Rotate`, e por fim gira 90° em relação à origem com `rotate_about_origin`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # um retângulo: fácil de ver quando gira
        self.add(rect)   # adiciona-o à cena
        win.play(rect.animate.rotate(90 * DEGREES), run_time=1.2)   # gira 90° em relação ao próprio centro (radianos = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=1.2)   # gira em relação a um ponto dado
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=1.5)   # "animate.rotate" apenas interpola; para um giro contínuo use a animação Rotate
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=1.2)   # rotaciona em relação à origem da cena (0, 0, 0)
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o retângulo verde passa por quatro etapas.

- `animate.rotate(90°)` gira em relação ao próprio centro (o que você vê na tela é uma interpolação de "transição suave", com os quadros intermediários achatados, não um giro ao longo do movimento!).
- `about_point=LEFT * 2` faz com que gire 60° em relação ao ponto à esquerda, varrendo um leque.
- `Rotate(rect, angle=180°)` é uma **classe de animação**, e gira continuamente por meia volta na tela.
- Por fim `rotate_about_origin(90°)` faz com que gire 90° em relação à origem no centro do quadro.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> Nota: `.animate.rotate(...)` apenas **interpola até o estado rotacionado** (uma transição linear de ponto a ponto, com os quadros intermediários colapsando), não executa um giro contínuo pelo ângulo; para um giro real use as classes de animação `Rotate` / `Rotating`. `axis` é um parâmetro 3D, e alterá-lo em 2D normalmente não tem efeito visível (uma exceção é 180° em relação ao eixo `RIGHT`, o que equivale a um espelhamento vertical, veja `flip`).

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `axis` | vector | `UP` | eixo de espelhamento (girar 180° em relação a ele). `UP` (eixo vertical) = espelhamento **esquerda-direita**, `RIGHT` (eixo horizontal) = espelhamento **cima-baixo** — contraintuitivo |
| `about_point` | point ou `None` (palavra-chave) | `None` | pivô do espelhamento; `None` usa o próprio centro |
| `about_edge` | vector ou `None` (palavra-chave) | `None` | borda pivô do espelhamento |

> **Retorna**: `self`. A implementação é apenas `rotate(PI, axis, ...)` — girar 180° em relação a `axis`, então `axis` é o **eixo de rotação**, não "a borda a espelhar".

#### Exemplo: a direção dos dois eixos de `flip`

Uma linha alta à direita e baixa à esquerda: `axis=UP` a inverte para alta à esquerda/baixa à direita (um espelhamento esquerda-direita), depois `axis=RIGHT, about_point=RIGHT * 2` a inverte de volta para alta à direita/baixa à esquerda (um espelhamento cima-baixo em relação a um pivô à direita).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # uma linha alta à direita e baixa à esquerda: um espelhamento é fácil de ver
        self.add(s)   # adiciona-a à cena
        win.play(s.animate.flip(axis=UP), run_time=1.2)   # gira 180° em relação ao eixo vertical = um espelhamento esquerda-direita
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=1.2)   # gira 180° em relação ao eixo horizontal = um espelhamento cima-baixo, pivô à direita
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: uma linha amarela alta à direita e baixa à esquerda serve como "seta" — `flip(axis=UP)` a inverte 180° em relação ao eixo vertical e a linha fica alta à esquerda/baixa à direita (**esquerda-direita** trocados); depois `flip(axis=RIGHT, about_point=RIGHT * 2)` a inverte 180° em relação ao eixo horizontal com o pivô à direita, então a linha volta a ficar alta à direita/baixa à esquerda, mas toda a linha é deslocada para a direita porque o pivô está à direita. As duas etapas tornam evidente que "o eixo é o eixo de rotação".

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> Nota: `axis=UP` é um espelhamento **esquerda-direita** e `axis=RIGHT` é um espelhamento **cima-baixo** — não interprete como "a borda para a qual `axis` aponta é a que é espelhada"; é o eixo de rotação (girar meia volta em relação a um eixo vertical naturalmente troca esquerda e direita). Para dar a um texto um reflexo (invertê-lo verticalmente) use `flip(axis=RIGHT)`.

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `factor` | `float` | — | fator de alongamento ao longo dessa direção (não preserva a proporção) |
| `dim` | `int` | — | **apenas** `0`=x, `1`=y, `2`=z |
| `about_point` | point ou `None` (palavra-chave) | `None` | ponto de referência; `None` usa o próprio centro |
| `about_edge` | vector ou `None` (palavra-chave) | `None` | borda de referência |
| `point` | point | — | somente `stretch_about_point`: o ponto que permanece fixo (forma de argumento posicional) |

> **Retorna**: `self`. `stretch_about_point(factor, dim, point)` é a forma de argumento posicional de `stretch(factor, dim, about_point=point)`. É o que sustenta métodos como `stretch_to_fit_width`.

#### Exemplo: alongamento em uma única dimensão com `stretch`

O quadrado roxo é primeiro alongado 2,2× na horizontal, depois achatado à metade na vertical em relação à origem e, por fim, alongado para a direita com `stretch_about_point`, mantendo a extremidade esquerda fixa.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # quadrado roxo
        self.add(sq)   # adiciona-o à cena
        win.play(sq.animate.stretch(2.2, 0), run_time=1.2)   # alonga apenas na horizontal: dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=1.2)   # achatamento em dim=1, em relação à origem
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=1.2)   # alonga para a direita, extremidade esquerda fixa
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadrado roxo é alongado uma dimensão de cada vez — `stretch(2.2, 0)` amplia 2,2× apenas em x (tornando-se uma barra achatada); `stretch(0.5, 1, about_point=ORIGIN)` o achata à metade em y, com a **origem** como pivô (a borda inferior do quadrado sobe); `stretch_about_point(1.8, 0, sq.get_left())` usa a borda esquerda como ponto fixo e alonga para a direita, fixando a extremidade esquerda do quadrado no lugar. Apenas uma dimensão se move o tempo todo e a outra permanece perfeitamente imóvel — essa é a diferença essencial em relação a `scale`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> Nota: `stretch` **não preserva a proporção**, `scale` preserva; para ajustes de tamanho-alvo como "a largura vira 5" use `stretch_to_fit_width` / `scale_to_fit_width` (veja [04b-Escalonamento-Rotação-e-Alongamento-Avançado](04b-Escalonamento-Rotação-e-Alongamento-Avançado.md)). `dim` é um eixo absoluto (`0`/`1`/`2`), então alongar um objeto rotacionado ainda puxa ao longo do eixo do sistema de coordenadas do mundo e o distorce.

---

Veja também: [Escalonamento, rotação e alongamento (avançado)](04b-Escalonamento-Rotação-e-Alongamento-Avançado.md) · [Posicionamento](02-Posicionamento.md)
