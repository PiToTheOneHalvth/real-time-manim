# Polígonos e estrelas (2): retângulos e polígonos especiais

Continuando de [Polígonos e estrelas (1)](03-Polígonos-e-estrelas-1-a-família-Polygram.md): a família dos retângulos, cantos arredondados, recortes e cascos convexos. Cada exemplo altera uma vez cada um dos **parâmetros preenchíveis** da função, encadeados em um único vídeo para comparação.

## Parâmetros

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | cor. **Aceita** qualquer cor (`BLUE`, `"#33AADD"`, (r,g,b)); o primeiro retângulo do exemplo altera isso |
| `height` | `float` | `2.0` | altura. **Aceita** qualquer número positivo; o segundo retângulo do exemplo usa `height=1.6` |
| `width` | `float` | `4.0` | largura. **Aceita** qualquer número positivo; o segundo retângulo do exemplo usa `width=2.4` |
| `grid_xstep` | `float \| None` | `None` | **não altere**: preenchê-lo anexa um grupo de submobjects de linhas de grade dentro do retângulo (`submobjects` ganha uma camada, e depois `set_color` / `MoveToTarget` / `Create` se comportam de forma diferente de um retângulo puro). Uma forma mais controlável de obter um "retângulo com grade" é `VGroup(rectangle, hand-drawn lines)`; o terceiro retângulo do exemplo o preenche apenas para demonstrar o efeito |
| `grid_ystep` | `float \| None` | `None` | **não altere**: o mesmo que acima |
| `mark_paths_closed` | `bool` | `True` | **não altere**: sinalizador de caminho fechado; alterá-lo afeta o teste de preenchimento |
| `close_new_points` | `bool` | `True` | **não altere**: se novos pontos fecham automaticamente |

#### Exemplo: alterando a cor / a largura e a altura / adicionando uma grade interna

Três retângulos lado a lado: o padrão 4×2, `width` / `height` explícitos e uma grade interna com `grid_xstep` / `grid_ystep`. Os valores dos parâmetros são impressos em cada legenda.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— padrão 4x2 ——
        r1 = Rectangle(color=BLUE)   # o parâmetro color: WHITE por padrão
        r1.move_to([-4.4, 1.4, 0])   # padrão width=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=1.2)   # desenha o retângulo padrão + legenda

        # —— width / height informados explicitamente ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # os parâmetros "width / height"
        r2.move_to([0, 1.4, 0])   # estreito e baixo
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=1.2)   # desenha o tamanho personalizado + legenda

        # —— grid_xstep / grid_ystep: desenha uma grade dentro do retângulo ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # os parâmetros "grid_xstep / grid_ystep"
        r3.move_to([4.4, 1.4, 0])   # o interior é dividido em pequenas células
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=1.2)   # desenha o retângulo com grade + legenda
        win.play(Wait(1.6))   # espera para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: Square —— side_length é legível e gravável ============
```

O que este código faz: os três retângulos são desenhados com `Create`, cada um com uma linha de legenda declarando seus valores de parâmetros. O primeiro usa apenas `color` (o tamanho assume o padrão 4×2); o segundo altera `width` / `height` explicitamente para 2.4/1.6, então você percebe de imediato que "a largura e a altura são exatamente esses dois números"; o terceiro fornece tanto `grid_xstep=0.8` quanto `grid_ystep=0.6`, então o retângulo ganha uma camada extra de submobjects de grade dentro (o que também explica por que a tabela diz para não alterá-los). `mark_paths_closed` / `close_new_points` permanecem com seus padrões.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> Nota: `width` / `height` são apenas o tamanho no momento da construção; para alterar o tamanho depois, use `scale()` / `stretch()`; apenas `grid_*step` anexa submobjects dentro do retângulo, e `get_vertices()`, `Create` e `set_color` também atuam sobre essas linhas de grade.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | comprimento do lado. Qualquer número positivo pode ser passado na construção; **também é um atributo legível e gravável** — escrever `sq.side_length = 2.6` após a construção redimensiona a forma para o novo comprimento do lado na hora (por meio de `scale()`, sem reconstruir o objeto). O exemplo demonstra ambos |

#### Exemplo: passando `side_length` na construção / alterando `side_length` depois

Um usa o padrão 2.0, outro recebe 1.2 na construção, e o terceiro escreve `side_length = 2.6` diretamente após ser desenhado.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # side_length=2.0 padrão
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=1.2)   # desenha o quadrado padrão + legenda

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # o parâmetro "side_length"
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=1.2)   # desenha o quadrado pequeno + legenda

        # —— side_length é um atributo legível e gravável: atribuí-lo altera a forma na hora ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=1.2)   # desenha primeiro no tamanho padrão
        sq3.side_length = 2.6   # padrão 2.0; atribuir altera a forma imediatamente (sem reconstruir)
        win.play(Wait(1.6))   # espera após atribuir para que a mudança fique visível
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: RoundedRectangle —— raio dos cantos (único / quatro diferentes) ==
```

O que este código faz: os dois primeiros quadrados diferem apenas em `side_length` (o padrão 2.0 e 1.2), e lado a lado você vê que o comprimento do lado é exatamente esse único número. O terceiro é desenhado primeiro no tamanho padrão e, após o desenho, escreve-se `sq3.side_length = 2.6` — no vídeo ele cresce na hora, porque o setter internamente faz `scale()` por `value / current side length`. Assim, as duas rotas, "informar na construção" e "alterar depois", podem ser vistas claramente em um único vídeo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> Nota: `side_length` lê a **distância real entre dois pontos vizinhos**, que permanece correta após uma rotação 3D; escrevê-lo é equivalente a `scale(new value / old value)`, então o preenchimento e a largura do contorno também escalam proporcionalmente.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | raio dos cantos. **Aceita** um único número (os quatro cantos com o mesmo raio) ou uma lista de comprimento 4 (na ordem superior esquerdo → superior direito → inferior direito → inferior esquerdo, um por canto); o exemplo demonstra ambos |
| `width` / `height` | `float` | `4.0` / `2.0` | herdados de `Rectangle`; o exemplo fornece 3.4×1.6 explicitamente |

#### Exemplo: um raio / um raio diferente por canto

O de cima é `corner_radius=0.5` (os quatro cantos iguais), o de baixo é `corner_radius=[0.05, 0.35, 0.65, 1.0]` (progressivamente mais arredondado do canto superior esquerdo ao inferior esquerdo).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # o parâmetro "corner_radius=0.5"
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=1.2)   # os quatro cantos com o mesmo raio + legenda

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # o parâmetro "corner_radius=[quatro valores]"
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=1.2)   # um raio diferente em cada canto + legenda
        win.play(Wait(1.6))   # espera para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: Cutout —— abrindo buracos em uma forma principal ==============
```

O que este código faz: dois retângulos arredondados de mesmo tamanho 3.4×1.6, cuja única diferença é como `corner_radius` é escrito. O de cima recebe um único 0.5, então os quatro cantos são arredondados com o mesmo raio; o de baixo recebe uma lista de quatro elementos e os cantos vão de 0.05 a 1.0, progressivamente mais arredondados, mostrando de imediato que a ordem da lista é superior esquerdo → superior direito → inferior direito → inferior esquerdo.

Os cantos arredondados são arcos reais (construídos por tesselação de Bezier, não chanfros); a grafia `Rectangle(..., corner_radius=0.3)` também é convertida nesta classe.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> Nota: quando o raio é maior que metade da largura / metade da altura, os arcos de dois cantos vizinhos se sobrepõem e a forma degenera em uma "cápsula"; para ver claramente a diferença entre os quatro cantos, aumente `width` / `height` e tente novamente.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | required | a forma principal. **Aceita** qualquer `VMobject`; o exemplo passa um retângulo preenchido |
| `*mobjects` | `VMobject...` | required | as formas a recortar; **aceita** qualquer número delas; o exemplo recorta um buraco redondo + um buraco triangular |

#### Exemplo: um buraco redondo + um buraco triangular

O retângulo principal é desenhado primeiro, depois substituído por `Cutout(main, Circle, Triangle)` — cada uma das três formas mantém sua própria cor / contorno (os buracos recebem apenas contorno).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # a forma principal (com preenchimento)
        # os parâmetros "main_shape / *mobjects": toda forma após esta é recortada da forma principal
        hole1 = Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0])   #circle to cut out
        hole2 = Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0])   # cut a round hole
        cut = Cutout(main, hole1.copy(), hole2.copy())   # and cut a triangular hole
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=1.0)   #draw the main shape first
        win.play(FadeIn(hole1), FadeIn(hole2), run_time=1.0)   #then show the two outlines to cut out
        win.play(FadeOut(hole1), FadeOut(hole2), FadeIn(cut),   #the subtraction moment: outlines vanish, holes remain
                 FadeIn(cap), run_time=1.5)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: ConvexHull —— o casco convexo de uma família de pontos =======
```

O que este código faz: o retângulo principal preenchido é desenhado primeiro, então a segunda etapa `Create(cut)` troca por `Cutout(main, circle, triangle)` — `main_shape` é a forma principal, e toda forma que vem depois é mesclada no mesmo preenchimento como um **subcaminho reverso**. No vídeo, após a troca, o interior do retângulo ganha dois conjuntos de contornos, para o círculo e para o triângulo; o número de `*mobjects` é ilimitado, e o exemplo fornece dois.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> Nota: se um buraco é "escavado" é decidido apenas pela regra de preenchimento, não por "onde a forma é colocada" — quando as formas dos buracos recebem apenas contorno (`fill_opacity=0`), o preenchimento da forma principal cobre o interior dos buracos e só parece que "um círculo foi desenhado"; para os buracos realmente mostrarem o fundo, ative também o `fill_opacity` dos buracos, ou troque tudo para `Difference` (veja [Operações booleanas](05-Operações-booleanas.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*points` | `array-like...` | required | o conjunto de pontos de entrada. **Aceita** qualquer número de pontos (listas, arrays e `Dot`s podem ser misturados); a ordem dos pontos não importa, e pontos interiores são descartados |
| `tolerance` | `float` | `1e-05` | **não altere**: a tolerância para o teste de colinearidade; aumentá-la pode tratar pontos quase colineares como uma única aresta |

#### Exemplo: o casco convexo de sete pontos dispersos

Primeiro os sete pontos são desenhados como pontos amarelos, depois o polígono convexo mínimo de `ConvexHull(*pts)` (verde, semitransparente) é sobreposto a eles.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # sete pontos irregulares
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # desenha os pontos primeiro
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # os parâmetros "*points / tolerance"
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=1.0)   # os pontos dispersos
        win.play(FadeIn(hull), FadeIn(cap), run_time=1.5)   # o casco convexo + legenda
        win.play(Wait(1.6))   # espera para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: `pts` são sete pontos dispersos irregulares; `FadeIn(dots)` desenha os pontos primeiro, depois `FadeIn(hull)` sobrepõe `ConvexHull(*pts)` a eles — o polígono verde envolve todos os pontos exatamente: os cinco pontos externos viram vértices e os dois do meio ficam descartados no interior. A ordem do conjunto de pontos não importa, e `tolerance` permanece no padrão.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> Nota: forneça pelo menos 3 pontos; menos que isso degenera em um segmento de reta / ponto; `tolerance` é a tolerância de colinearidade, então não a altere a menos que a contagem de pontos seja enorme e você tenha verificado manualmente.

---

Veja também: [Polígonos e estrelas (1)](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Operações booleanas](05-Operações-booleanas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
