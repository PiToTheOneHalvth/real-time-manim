# Estilos de VMobject (2): opacidade, sheen e manipulação de caminhos

Continuando de [Estilos de VMobject (1)](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md): os métodos de estilo restantes de `VMobject` — opacidade, gradientes de sheen, suavização/recorte de caminhos, estilos de extremidade e assim por diante. Cada método recebe um exemplo, e cada exemplo altera uma vez todos os **parâmetros preenchíveis** desse método.

## Parâmetros

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `opacity` | `float` | obrigatório | 0 a 1. **Aceita** qualquer número de 0 a 1; altera preenchimento e contorno ao mesmo tempo (o exemplo compara 0.25 / 0.6 / 1.0) |
| `family` | `bool` | `True` | se deve alterar também os submobjects. Com `True`, o contêiner e seus submobjects diminuem juntos; com `False`, apenas o contêiner em si muda e os submobjects mantêm sua própria opacidade (o exemplo compara os dois lado a lado) |

#### Exemplo: três níveis de opacidade + os dois valores de `family`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— três níveis de opacidade: 0.25 / 0.6 / 1.0 (1.0 se você não chamar) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # o parâmetro "opacity": preenchimento e contorno mudam juntos
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # desenha um por um + legenda

        # —— family: no mesmo VGroup, True altera também os submobjects, False altera apenas o contêiner ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # o parâmetro "family=True": contêiner e submobjects diminuem juntos
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # ambos os submobjects surgem

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # o parâmetro "family=False": apenas o contêiner muda
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # os submobjects mantêm seu próprio 0.9
        win.play(Wait(1.6))   # pausa para comparar os dois grupos
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: set_sheen / set_sheen_direction —— o gradiente de sheen =======
```

O que este código faz: os três quadrados na primeira linha recebem `opacity` 0.25 / 0.6 / 1.0, então quanto mais à direita, mais sólido.

Os dois `VGroup`s abaixo (um quadrado + um círculo) usam ambos 0.3, e a única diferença é `family`: à esquerda, `True` também esmaece os submobjects; à direita, `False` altera apenas o contêiner em si, e os dois submobjects mantêm seu próprio 0.9, então ainda parecem sólidos.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> Nota: `set_opacity` altera preenchimento e contorno **ao mesmo tempo**, o que o distingue de `set_fill(BLUE, 0.3)`. Em um objeto folha, `family` não faz diferença visível; apenas em um contêiner (`VGroup`/`Text`) os dois valores podem ser diferenciados.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `factor` | `float` | obrigatório | intensidade do sheen. 0 o desliga (volta a uma cor plana); 0.2 a 1.5 é o intervalo comum; o exemplo usa 0.0 / 0.6 / 1.5 |
| `direction` | `array-like \| None` | `None` | direção do gradiente; quando omitida, reutiliza o `sheen_direction` existente do objeto; o exemplo usa `UP` / `RIGHT` uma vez cada |
| `family` | `bool` | `True` | se deve aplicá-lo aos submobjects |
| `set_sheen_direction(direction, family=True)` | método | — | altera apenas a direção, reutilizando o último `factor` para a intensidade (o exemplo chama `set_sheen(1.0, UP)` primeiro e depois muda a direção para `DOWN`) |

#### Exemplo: três níveis de intensidade + duas direções + alteração da direção isoladamente

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— três níveis de factor ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # os parâmetros "factor / direction=UP"
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 desliga / 0.6 / 1.5

        # —— direção trocada para RIGHT, então o sheen vai da esquerda para a direita ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # o parâmetro "direction=RIGHT"
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: altera apenas a direção, reutilizando o último factor para a intensidade ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # usa UP primeiro
        sq3.set_sheen_direction(DOWN)   # depois altera apenas a direção (family tem padrão True)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # pausa para ver a direção do gradiente
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: make_smooth —— transformando uma polilinha em uma curva suave ======
```

O que este código faz: os três quadrados azuis acima diferem apenas em `factor` — 0 é uma cor plana, 0.6 tem um realce tênue e 1.5 quase se transforma em um gradiente de branco para azul.

Os dois abaixo demonstram a direção isoladamente: o quadrado verde-azulado com `direction=RIGHT` torna-se um gradiente da esquerda para a direita; o quadrado roxo chama `set_sheen(1.0, UP)` primeiro e depois inverte a direção com `set_sheen_direction(DOWN)`, sem passar a intensidade novamente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> Nota: o sheen é um gradiente do **preenchimento**; o contorno não participa. `direction` dá a orientação do gradiente (o realce fica na extremidade **oposta**), então `UP` parece "claro no topo, escuro em direção à base". Cores de gradiente personalizadas com várias paradas também podem ser desenhadas (o mecanismo pega a primeira e a última paradas e executa um gradiente linear nativo).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

Sem parâmetros; chame-o diretamente em um objeto. Ele transforma os pontos de canto do caminho atual em âncoras suaves (equivalente a `change_anchor_mode("smooth")`), para "transformar uma polilinha em uma curva".

#### Exemplo: a mesma polilinha, intocada e suavizada, lado a lado

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # os vértices da polilinha
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # intocada (com cantos)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # a cópia a ser suavizada
        smoothed.make_smooth()   # transforma os pontos de canto em âncoras suaves: a polilinha vira uma curva
        raw.shift(DOWN * 1.4)   # acima: intocada
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # observe a polilinha primeiro
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # depois o mesmo caminho após a suavização
        win.play(Wait(1.6))   # pausa para comparar
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: make_jagged —— transformando uma curva suave de volta em uma polilinha ===
```

O que este código faz: o mesmo conjunto de vértices é desenhado duas vezes — o cinza mantém seus cantos e o verde chama `make_smooth()`. Os dois caminhos são desenhados um após o outro, e o verde se curva em arcos em cada canto original: isso é "transformar uma polilinha em uma curva"; o número e a posição dos vértices não mudam, e apenas o modo de âncora difere.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> Nota: `make_smooth()` altera o objeto **no lugar** (retorna `self`, então é encadeável); para manter a polilinha original, faça `poly.copy().make_smooth()`.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

Sem parâmetros. O inverso de `make_smooth()`: transforma âncoras suaves de volta em cantos (equivalente a `change_anchor_mode("jagged")`).

#### Exemplo: o mesmo círculo, intocado e em sua "versão polilinha"

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # um círculo já é suave por natureza
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # transforma as âncoras suaves de volta em cantos: o círculo vira um polígono
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # observe o círculo primeiro
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # depois o "círculo polilinha" de mesmo raio
        win.play(Wait(1.6))   # pausa para comparar
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: pointwise_become_partial —— recortando um trecho ao longo de um caminho ===
```

O que este código faz: dois círculos de mesmo raio; após o da direita chamar `make_jagged()`, seu contorno vira um polígono (a contagem de pontos não muda e os segmentos não fazem mais transições suaves), o que mostra imediatamente que ele troca o modo de âncora no mesmo conjunto de pontos, em vez de realmente reconstruir um polígono.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> Nota: após `make_jagged`, o objeto ainda é um VMobject e ainda pode ser preenchido; apenas seu contorno não é mais uma curva; para restaurar a curva, chame `make_smooth()` novamente.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obrigatório | o objeto de origem (seu caminho é lido) |
| `a` | `float` | obrigatório | proporção inicial de 0 a 1 (ao longo do caminho) |
| `b` | `float` | obrigatório | proporção final de 0 a 1; `[0, 1]` é o caminho inteiro |

#### Exemplo: quatro segmentos de um quarto + o caminho inteiro

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— o mesmo círculo, recortando um trecho [a, b] por vez, quatro vezes ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # os parâmetros "a / b"
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # o objeto de origem
            part = Circle(radius=0.9)   # o objeto que recebe o resultado recortado
            part.pointwise_become_partial(src, a, b)   # os parâmetros "vmobject / a / b"
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # quatro arcos de um quarto

        # —— [0, 1] é o caminho inteiro (o mesmo comprimento que o objeto de origem) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: o caminho inteiro
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # pausa para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 6: get_stroke_width —— lendo a largura de contorno atual =======
```

O que este código faz: um círculo de mesmo raio é a origem, e quatro "objetos receptores" chamam cada um `pointwise_become_partial(src, a, b)`, então cada um recebe apenas um arco de um quarto, com seu próprio `[a, b]` na legenda. O último, `[0, 1]`, recebe o caminho inteiro, com comprimento de arco idêntico ao do objeto de origem — este é o método subjacente a efeitos de "revelar apenas um trecho", como `ShowPassingFlash`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> Nota: `a > b` não gera erro, mas o que você obtém é um caminho invertido (vazio / para trás); `a == b` degenera em um ponto. Ao fazer de fato um efeito de varredura, normalmente se mantém `b - a` fixo e desliza essa janela ao longo do caminho.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` lê a largura de contorno atual; `True` lê a largura de contorno de fundo (0 se nunca tiver sido definida) |

Retorna um `float`.

#### Exemplo: lê a largura de contorno → altera → lê novamente

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # a largura de contorno inicial é 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # a leitura é 4.0

        ln.set_stroke(width=14)   # altera a largura de contorno
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # a linha fica mais espessa
        win.play(FadeIn(info), run_time=0.8)   # a leitura passa a ser 14.0

        # —— background=True: lê a "largura de contorno de fundo" (0 por padrão, e 0 se nunca tiver sido definida) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # o parâmetro "background=True"
        win.play(Wait(1.6))   # pausa para ver as leituras
        win.close()   # fecha a janela RTM


# ===== Exemplo 7: set_cap_style —— os três estilos de extremidade de linha ============
```

O que este código faz: primeiro uma linha é desenhada com `stroke_width=4` e a leitura de `get_stroke_width()` é colocada na legenda (4.0); depois `set_stroke(width=14)` engrossa a linha e a mesma leitura passa a 14.0; a última linha mostra a leitura de `background=True` — esse é o canal de "contorno de fundo", que este objeto nunca definiu, então é 0.0.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> Nota: a leitura é exatamente o valor que você forneceu na construção / em `set_stroke` (ela não muda com `scale()`), então, ao usá-la para compensar a largura de contorno, você mesmo deve multiplicar pelo fator de escala.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | obrigatório | o estilo de extremidade da linha. Os valores aceitos são `CapStyleType.ROUND` (arredondado) / `BUTT` (plano, terminando exatamente no ponto final) / `SQUARE` (quadrado, estendendo-se metade da largura do contorno além de cada extremidade) / `AUTO` (segue o padrão do contorno) |

#### Exemplo: três estilos de extremidade, visíveis apenas em uma linha espessa

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        from manim import CapStyleType   # o enum dos três estilos de extremidade
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # o parâmetro "cap_style"
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # apenas uma linha espessa torna as extremidades visíveis
            ln.set_cap_style(style)   # o parâmetro "cap_style=CapStyleType.%s" % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # as três extremidades aparecem em sequência
        win.play(Wait(1.6))   # pausa para comparar
        win.close()   # fecha a janela RTM


# ===== Exemplo 8: change_anchor_mode —— os dois modos, smooth / jagged ======
```

O que este código faz: três linhas de mesmo comprimento e espessura (`stroke_width=40`) recebem `ROUND` / `BUTT` / `SQUARE` de cima para baixo: a extremidade arredondada se projeta como um semicírculo em ambas as pontas, a plana termina exatamente no ponto final, e a quadrada se estende metade da largura do contorno além de cada lado (por isso parece a mais longa). Com uma linha fina, essas três são quase indistinguíveis, então é preciso uma linha espessa para demonstrá-las.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> Nota: é uma propriedade de **contorno** e afeta apenas as duas extremidades de um caminho aberto; um caminho fechado (um círculo, um retângulo) não tem extremidades, então defini-la não faz diferença visível.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mode` | `str` | obrigatório | aceita apenas os dois valores `"smooth"` (suave) e `"jagged"` (canto), que são exatamente a chave subjacente por trás de `make_smooth`/`make_jagged` |

#### Exemplo: o mesmo conjunto de vértices no modo suave e no modo canto

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # o parâmetro "mode="smooth""
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # o parâmetro "mode="jagged""
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # o modo suave
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # o modo canto
        win.play(Wait(1.6))   # pausa para comparar
        win.close()   # fecha a janela RTM


# ===== Exemplo 9: apply_function —— deformação personalizada e o ponto about ===
```

O que este código faz: o mesmo conjunto de vértices é desenhado duas vezes, um com `change_anchor_mode("smooth")` e outro com `"jagged"`, os dois modos um acima do outro — o verde é curvo nos cantos e o laranja tem cantos rígidos; `make_smooth()` / `make_jagged()` são apenas wrappers em torno desses dois valores.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> Nota: `mode` aceita apenas as duas strings `"smooth"`/`"jagged"` (o `"corners"` escrito em documentação antiga está errado e gera `ValueError`).

### `VMobject.apply_function` (`about_point` / `about_edge` não têm efeito na implementação de origem)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `callable` | obrigatório | uma função que recebe um ponto e retorna um novo ponto; **aceita** qualquer mapeamento por ponto (o exemplo fornece quatro: uma onda, uma escala, uma escala + translação, e compressão apenas em y) |
| `about_point` | `array-like \| None` | `None` | **não conte com isso**: o `apply_function` do ManimCE 0.21 não lê este parâmetro — passá-lo ou não dá exatamente o mesmo resultado (nos testes, as quatro variantes terminam centradas no mesmo lugar), enquanto o RTM transforma em torno do ponto de referência, então **as duas engines desenham de forma diferente**, e é por isso que o exemplo não o demonstra |
| `about_edge` | `array-like \| None` | `None` | o mesmo que acima (também ignorado na implementação de origem) |

#### Exemplo: quatro mapeamentos por ponto

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— distorção por ponto: uma onda senoidal alterando x ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # o parâmetro "function": altera x ponto a ponto
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # o parâmetro "function"
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # o quadrado é torcido em uma borda ondulada

        # —— escala tudo: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # o parâmetro "function": uma escala uniforme
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # o quadrado inteiro fica maior

        # —— escala + translação: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # o parâmetro "function": escala e depois desloca tudo para cima
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # encolhido e movido para cima

        # —— altera apenas uma coordenada: comprime y ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # o parâmetro "function": comprime apenas y
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # o quadrado é comprimido
        win.play(Wait(1.6))   # pausa para comparar
        win.close()   # fecha a janela RTM
```

O que este código faz: cada um dos quatro quadrados recebe uma `function`.

- A onda senoidal torce as bordas verticais em uma onda;
- `p * 1.5` escala tudo;
- `p * 0.8 + UP * 0.4` o encolhe e o move para cima;
- `p * [1, 0.5, 1]` comprime apenas y pela metade.

Todos os quatro escrevem as novas coordenadas ponto a ponto, então o quadrado realmente se deforma (não é uma translação do objeto inteiro), e `function` deve retornar três números `[x, y, z]`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> Nota: `function` recebe **coordenadas absolutas** (não coordenadas relativas ao centro do objeto), então `p * 1.5` afasta o objeto da origem — para escalá-lo no lugar, você mesmo deve escrever `center + (p - center) * 1.5` (calcule `center` primeiro e armazene-o em uma variável).

---

Veja também: [Estilos de VMobject (1)](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md) · [Formas básicas](01-Formas-básicas-1-arcos-círculos-e-pontos.md) · [Linhas e setas](02-Linhas-e-setas-1-segmentos-de-reta-linhas-tracejadas-e-setas.md)
