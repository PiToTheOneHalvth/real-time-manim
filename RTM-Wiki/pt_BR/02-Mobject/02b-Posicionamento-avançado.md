# Posicionamento (avançado)

Organização, grades, cercamento e ajuste fino de coordenadas — ferramentas de posicionamento que funcionam em lote melhor que `next_to`. Todos os métodos abaixo retornam `self`.

## Parâmetros

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `direction` | vetor | — | direção para a borda/canto, **não precisa ser um vetor unitário**. **Aceita** direções de borda como `UP` / `LEFT` (encaixar em uma borda) ou direções diagonais como `UL` / `DR` (encaixar em um canto) |
| `buff` | `float` | `0.5` | margem. O deslocamento real subtrai `buff * direction`, então uma direção não unitária escala a margem por componente |

> **Retorna**: `self`. Alinha o próprio ponto crítico de `direction` a `sign(direction) × (frame_x_radius, frame_y_radius)` — `to_edge` / `to_corner` (veja [02-Posicionamento](02-Posicionamento.md)) são dois wrappers sobre ele.

#### Exemplo: `align_on_border` encaixando em uma borda e em um canto

O quadrado vermelho encaixa na borda superior e o quadrado azul no canto inferior direito, ambos com margem de 0,4.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        a = Square(color=RED, side_length=0.9)   # o quadrado na borda superior
        b = Square(color=BLUE, side_length=0.9)   # o quadrado no canto inferior direito
        a.align_on_border(UP, buff=0.4)   # o ponto crítico encaixa na borda superior, margem 0.4
        b.align_on_border(DR, buff=0.4)   # o ponto crítico encaixa no canto inferior direito
        self.add(a, b)   # adiciona-os à cena
        win.play(FadeIn(a), FadeIn(b), run_time=1.2)   # faz fade in dos dois quadrados
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: dois quadrados do mesmo tamanho encaixam cada um em seu próprio lugar — `direction=UP` do quadrado vermelho move o ponto médio da borda superior para 0,4 dentro da borda superior do quadro; `direction=DR` do quadrado azul encaixa o canto inferior direito no limite na direção inferior direita. Isso é exatamente o que `to_edge` / `to_corner` fazem por baixo, exceto que aqui a direção é dada de uma vez em vez de ser dividida em dois métodos.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> Nota: o detalhe de implementação `buff * direction` faz com que um vetor não unitário (como `UP * 2`) dobre a margem; se você estiver usando o vetor de direção apenas pelo sinal, lembre-se de normalizar. No uso cotidiano, ir direto para `to_edge` / `to_corner` dá menos trabalho.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | coordenada alvo (valor absoluto, não um delta) |
| `dim` | `int` | — | **apenas** `0`=x, `1`=y, `2`=z (somente `set_coord`) |
| `direction` | vetor | `ORIGIN` | qual ponto crítico aponta para essa coordenada: centro por padrão; `LEFT` significa "definir o x da borda esquerda para este valor" |

> **Retorna**: `self`. `set_x` / `set_y` / `set_z` são `set_coord` com um `dim` fixo. Apenas um eixo muda e o outro permanece; útil com `get_x` ao escrever updaters.

#### Exemplo: definindo coordenadas eixo por eixo com `set_x` / `set_y` / `set_coord`

Em três etapas, o quadrado define x como -3, y como 1,5, depois usa `set_coord` para definir x como 2,5; por fim, `direction=LEFT` respeita apenas a borda esquerda, e a mudança em z é impressa no console.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # quadrado azul
        self.add(sq)   # adiciona-o à cena
        win.play(sq.animate.set_x(-3.0), run_time=1.0)   # set_x: x definido como -3, y inalterado
        win.play(sq.animate.set_y(1.5), run_time=1.0)   # set_y: y definido como 1.5, x inalterado
        win.play(sq.animate.set_coord(2.5, 0), run_time=1.0)   # set_coord: dim=0, ou seja, x definido como 2.5
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: define o x da borda esquerda como 0 (o centro para em 0.6)
        sq.set_z(0.5)   # set_z: altera a coordenada z, invisível em um quadro 2D
        print("get_z =", sq.get_z())   # verifica se z realmente se tornou 0.5
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: um quadrado azul tem suas coordenadas “definidas” em três etapas — `set_x(-3)` move apenas x, `set_y(1.5)` move apenas y, `set_coord(2.5, 0)` é equivalente a `set_x(2.5)`; depois `set_x(0.0, direction=LEFT)` muda para apontar o x da **borda esquerda** para 0, então o centro do quadrado para em 0.6 em vez de 0. Por fim, `set_z(0.5)` altera o eixo z — invisível em um quadro 2D, e o console imprime `get_z` para verificar se realmente teve efeito.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> Nota: estas são **coordenadas absolutas** (`set_x(2)` = x se torna 2); não as confunda com o deslocamento relativo de `shift`. `direction` permite mirar por borda/canto, útil para layout como "colocar a borda esquerda na linha guia"; sem nada passado, usa o centro.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `direction` | vetor | `RIGHT` | direção de organização. **Aceita** `RIGHT` (uma linha), `DOWN` (uma coluna), e assim por diante |
| `buff` | `float` | `0.25` | espaço entre vizinhos |
| `center` | `bool` | `True` | se deve mover o grupo inteiro para a origem depois; passe `False` para manter a posição |
| `**kwargs` | `Any` | — | repassado para cada `next_to` (por exemplo, `aligned_edge=`) |

> **Retorna**: `self`. Cada filho fica `next_to` do anterior, por vez; a primeira escolha para layout em lote.

#### Exemplo: `arrange` em linha e em coluna, e `center`

Três quadrados primeiro se alinham em uma linha centralizada, depois animam para uma coluna (espaçamento 0,6), e por fim `center=False` os organiza de volta em uma linha no lugar.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # três quadrados
        row.arrange(RIGHT, buff=0.35)   # padrão center=True: centraliza o conjunto inteiro
        self.add(row)   # adiciona-o à cena
        win.play(FadeIn(row), run_time=1.0)   # faz fade in da linha
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=1.2)   # muda para uma coluna, espaçamento 0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=1.2)   # center=False: não recentraliza
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: três quadrados primeiro se alinham em uma linha com os parâmetros padrão (`center=True`, a linha se move para o meio do quadro); depois `arrange(DOWN, buff=0.6)` é executado e os três quadrados se aproximam enquanto mudam para uma coluna; por fim, `arrange(RIGHT, buff=1.0, center=False)` os organiza de volta em uma linha — note que com `center=False` a linha **não** se recentraliza, mas se espalha no lugar, permanecendo onde a coluna estava.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> Nota: `arrange` sempre organiza a partir da ordem **atual** dos filhos — para fixar a ordem, use `sort` primeiro ou organize-os no momento da construção (veja [11b-O-restante-da-API-de-baixa-frequência-mas-público](11b-O-restante-da-API-de-baixa-frequência-mas-público.md)). `**kwargs` é repassado para o `next_to` de cada par adjacente, então `aligned_edge=DOWN` e similares podem alinhar a linha inteira pela borda inferior.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` ou `None` | `None` | número de linhas / colunas; informe apenas um e o outro é preenchido automaticamente, não informe nenhum e um valor próximo de um quadrado é inferido; lança `ValueError` quando `rows*cols` não consegue caber tudo |
| `buff` | `float` ou tupla `(row, col)` | `0.25` | espaçamento das células; a forma de tupla especifica o espaçamento de linha e coluna separadamente |
| `cell_alignment` | vetor | `ORIGIN` | alinhamento de um elemento dentro de sua célula |
| `row_alignments` | `str` ou `None` | `None` | alinhamento por linha: `"u"` superior / `"c"` centro / `"d"` inferior |
| `col_alignments` | `str` ou `None` | `None` | alinhamento por coluna: `"l"` esquerda / `"c"` centro / `"r"` direita |
| `row_heights` | iterável ou `None` | `None` | altura por linha; `None` usa o mais alto naquela linha |
| `col_widths` | iterável ou `None` | `None` | largura por coluna; `None` usa o mais largo naquela coluna |
| `flow_order` | `str` | `"rd"` | ordem de preenchimento. **Aceita** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=direita, l=esquerda, d=baixo, u=cima) |

> **Retorna**: `self`. Os filhos são colocados nas células da grade um a um seguindo a "ordem de preenchimento"; a ordem das cores é a ordem de preenchimento.

#### Exemplo: `arrange_in_grid` com grades e `flow_order`

Seis quadrados de cores diferentes primeiro se organizam em 2×3 (espaçamento de linha 0,4, espaçamento de coluna 0,8), depois animam para 3×2 preenchido por coluna — para onde cada cor vai é o efeito de `flow_order`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # seis cores = a ordem de preenchimento
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # seis quadrados
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 linhas 3 colunas, espaçamento de linha 0.4, espaçamento de coluna 0.8
        self.add(cells)   # adiciona-os à cena
        win.play(FadeIn(cells), run_time=1.2)   # faz fade in da grade: vermelho, laranja, amarelo na primeira linha
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=1.3)   # 3 linhas 2 colunas, preenche por coluna
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: seis quadrados coloridos entram no grupo na ordem "vermelho, laranja, amarelo, verde, azul, roxo"; o primeiro `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` preenche primeiro por linha com o `flow_order="rd"` padrão — vermelho, laranja, amarelo na primeira linha; o segundo anima para `rows=3, cols=2, flow_order="dr"`, primeiro por coluna e para baixo, então vermelho e verde formam uma coluna, laranja e azul outra, amarelo e roxo outra. Para conferir a ordem de preenchimento, observar onde cada cor cai é a forma mais clara.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> Nota:
>
> - `rows*cols` deve caber todos os filhos, ou lança `ValueError` imediatamente.
> - Quando os elementos têm tamanhos diferentes, ajuste com `row_heights` / `col_widths` ou `cell_alignment`, caso contrário as células são dimensionadas pelo maior elemento.
> - Quando `buff` é uma tupla, ela é "(espaçamento de linha, espaçamento de coluna)"; não a interprete como `(col, row)`.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o alvo a cercar / a que se referir |
| `dim_to_match` | `int` | `0` | qual dimensão corresponder: `0` largura, `1` altura, `2` profundidade |
| `stretch` | `bool` | `False` | `False` escala uniformemente para corresponder; `True` estica largura e altura independentemente (distorce) |
| `buff` | `float` | `0.25` | margem de cercamento (somente `surround`) |

> **Retorna**: `self`. `surround` faz self cercar o alvo (mesmo centro, dimensionado para o alvo mais a margem ao longo de `dim_to_match`); `replace` faz self ter o mesmo tamanho e centro que o alvo (frequentemente usado como painel de fundo).

#### Exemplo: `surround` em uma moldura e `replace` em um painel de fundo

Um texto é primeiro cercado por uma moldura vermelha com `surround`, depois um quadrado azul é esticado por `replace` para um fundo translúcido do mesmo tamanho.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        txt = Text("target", font_size=36, color=YELLOW)   # o texto sendo cercado
        self.add(txt)   # adiciona-o à cena
        frame = Rectangle(color=RED)   # um retângulo vazio
        frame.surround(txt, buff=0.25)   # surround: cerca o texto pela largura, margem 0.25
        self.add(frame)   # adiciona-o à cena
        win.play(FadeIn(frame), run_time=1.0)   # faz fade in da moldura
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # um quadrado pequeno
        panel.replace(txt, stretch=True)   # replace: mesmo centro, largura e altura esticadas independentemente para corresponder ao texto
        self.add(panel)   # adiciona-o à cena
        win.play(FadeIn(panel), run_time=1.0)   # faz fade in do fundo
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: depois que o texto amarelo `target` entra na tela, um retângulo vermelho vazio `surround(txt, buff=0.25)` se torna uma moldura que cerca o texto (correspondendo pela largura, escala uniforme por padrão); então um quadrado azul pequeno `replace(txt, stretch=True)` tem sua largura e altura esticadas **separadamente** para corresponder à caixa delimitadora do texto, com os centros coincidindo, tornando-se um fundo translúcido atrás do texto. Ambos os métodos "usam outra coisa como régua para medir a si mesmos".

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> Nota:
>
> - Com `stretch=False` (o padrão), a escala é uniforme, então fazer `surround` em um texto largo e achatado gera uma caixa muito mais alta que o texto; para um encaixe justo, use `stretch=True` (a caixa distorce) ou ajuste com `dim_to_match=0` mais `buff`.
> - `replace` não tem `buff`; para um painel de fundo um pouco maior, faça `replace` primeiro e depois `stretch_to_fit_width(width + 2*buff)`.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start` | ponto | — | coordenada inicial alvo |
| `end` | ponto | — | coordenada final alvo |

> **Retorna**: `self`. Internamente, faz um trio de "escalar pelo comprimento + rotacionar pelo ângulo incluído + transladar" para fixar o próprio início e fim **exatamente** sobre os dois pontos. Para um caminho fechado (start=end, como `Circle`), apenas translada para `start` e emite um aviso — não há direção a corresponder.

#### Exemplo: fixando ambas as extremidades com `put_start_and_end_on`

As duas extremidades de uma linha horizontal são fixadas exatamente sobre dois pontos vermelhos (escala + rotação + translação em uma chamada).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # inicialmente: uma linha horizontal de comprimento 4
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # início alvo
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # fim alvo
        self.add(line, p1, p2)   # adiciona-os à cena
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=1.3)   # escala + rotação + translação para fixar ambas as extremidades aos dois pontos
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: uma linha azul horizontal de comprimento 4, com dois pontos vermelhos marcando o início e o fim alvo. `put_start_and_end_on(p1, p2)` faz três coisas em uma chamada: escala uniformemente por "comprimento alvo / comprimento atual", rotaciona em torno do início para a direção alvo e então translada para que o início caia em p1 — quando a animação termina, as duas extremidades da linha ficam exatamente sobre os dois pontos vermelhos.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> Nota: a ordem é "escalar em torno do início → rotacionar em torno do início → transladar", o que é mais eficaz para objetos **do tipo caminho** (`Line`, `Arrow`, `Arc`); um caminho fechado como `Circle` tem `get_start()==get_end()`, então apenas translada e imprime o aviso `put_start_and_end_on has been called on a closed loop`; para redimensionar um círculo, use `scale` / `surround`.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | repassado para o `to_edge` interno (por exemplo, `buff=`); `is_off_screen` não recebe argumentos |

> **Retorna**: `shift_onto_screen` retorna `self`, `is_off_screen` retorna `bool`. O primeiro apenas puxa de volta bordas **fora do quadro** (lados já visíveis não são tocados); o último é `True` somente quando o objeto está **totalmente** fora do quadro — qualquer fração visível conta como `False`.

#### Exemplo: puxando de volta para a tela e a verificação

O quadrado é primeiro movido para bem longe do quadro (`is_off_screen=True`), `shift_onto_screen` o puxa de volta para dentro da borda esquerda, e o resultado da verificação é impresso novamente.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=RED, side_length=1.2)   # quadrado vermelho
        sq.shift(LEFT * 12)   # move-o para bem longe do quadro
        print("is_off_screen =", sq.is_off_screen())   # True: totalmente fora do quadro
        self.add(sq)   # adiciona-o à cena
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=1.3)   # puxa-o de volta para a tela, margem 0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o quadrado vermelho é primeiro arremessado para fora do quadro por `shift(LEFT * 12)` (neste ponto, `is_off_screen = True` é impresso e nada está visível na tela); executar `shift_onto_screen(buff=0.5)` o desliza de volta para a tela — este método move apenas as bordas fora dos limites, então o quadrado para com uma margem de 0,5 da borda esquerda em vez de saltar para o meio; depois que ele é trazido de volta, `is_off_screen = False` é impresso novamente.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> Nota:
>
> - `shift_onto_screen` não é uma garantia de "centralizado" ou "totalmente visível" — ele puxa de volta borda por borda **via pontos médios das bordas**, então um objeto grande demais ainda pode ter todos os quatro lados fora do quadro depois de ser puxado de volta.
> - `is_off_screen` também se baseia nas quatro bordas da caixa delimitadora.
> - Eles também se referem ao quadro (`config`), não ao visor da câmera.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | multiplicador de espaçamento: `>1` espalha, `<1` aperta |
| `**kwargs` | `Any` | — | repassado para o `scale` interno (por exemplo, `about_point=` define o pivô para o espalhamento) |

> **Retorna**: `self`. A implementação é "escalar o grupo inteiro por `factor` + escalar cada filho por `1/factor`": as **posições** dos filhos são ampliadas enquanto seus **tamanhos** se cancelam, então apenas o espaçamento muda, não o tamanho.

#### Exemplo: `space_out_submobjects` espalhando e apertando

Três quadrados quase se tocando são primeiro espalhados 1,8× (tamanho inalterado), depois apertados de volta em 0,5×.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # três quadrados
        g.arrange(RIGHT, buff=0.05)   # quase se tocando
        self.add(g)   # adiciona-o à cena
        win.play(g.animate.space_out_submobjects(1.8), run_time=1.2)   # factor>1: apenas o espaçamento se espalha, os quadrados não crescem
        win.play(g.animate.space_out_submobjects(0.5), run_time=1.2)   # factor<1: aperta
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: três quadrados azuis lado a lado primeiro executam `space_out_submobjects(1.8)` — com o centro do grupo inteiro como pivô, as **posições** dos filhos são ampliadas 1,8× enquanto seus **tamanhos** se cancelam exatamente, então os quadrados se espalham sem crescer; depois `factor=0.5` os aperta de volta. Para usar um canto como pivô do espalhamento, passe `about_point=`, que é repassado para o `scale` interno.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> Nota: a implementação primeiro amplia o grupo inteiro e depois reduz cada filho de volta, então o **layout relativo** entre os filhos é escalado uniformemente por `factor` — espalhar uma linha também amplia a direção da coluna; além disso, a escala do próprio filho só se cancela se ambas as escalas usarem o mesmo pivô, então observe o resultado se você adicionar argumentos de escala diferentes de `about_point`.

---

Veja também: [Posicionamento](02-Posicionamento.md) · [Escala, Rotação e Alongamento](04-Escalonamento-rotação-e-alongamento.md)
