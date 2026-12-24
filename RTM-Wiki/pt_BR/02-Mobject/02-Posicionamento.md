# Posicionamento

Coloque um objeto onde você quiser no quadro: translade, alinhe, encoste em uma borda, encoste em um canto. Todos os métodos abaixo retornam `self` e podem ser encadeados.

## Parâmetros

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / tupla de coordenadas | — | vetor(es) de deslocamento. **Aceita** combinações de constantes vetoriais como `RIGHT * 2`, `UP + LEFT`; **recebe vários**, somados internamente em um único movimento |

> **Retorna**: `self`. Age sobre si mesmo e sobre todos os filhos (o que realmente se move é o conjunto de vértices em `family_members_with_points()`). Este é o método de posicionamento mais básico; `next_to` / `to_edge` e os demais acabam por recorrer a ele.

#### Exemplo: `shift` com um vetor e com vários

O quadrado primeiro se move para a direita ao longo de um vetor, depois recebe dois vetores de uma vez (somados internamente para mover 4 à esquerda e 1.2 para cima) e por fim é transladado um passo instantaneamente sem `animate`.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # quadrado azul
        self.add(sq)   # adiciona-o à cena
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   # translada ao longo de um vetor: 2 à direita
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=1.2)   # vários vetores: somados internamente, movendo 4 à esquerda e 1.2 para cima
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # sem "animate" o movimento é instantâneo: 2.4 para baixo + 1.2 à direita
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: um quadrado azul primeiro desliza suavemente para a direita ao longo de `RIGHT * 2`; em seguida `shift(UP * 1.2, LEFT * 4.0)` passa dois vetores de uma vez e os soma internamente (equivalente a `LEFT * 4 + UP * 1.2`) antes de mover; o último passo não tem `.animate`, é uma translação direta e instantânea. Cada passo começa onde o anterior terminou — `shift` é movimento relativo, então chamadas repetidas se acumulam.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> Nota: `shift` é uma quantidade **relativa**: `shift(RIGHT * 2)` significa "mais 2 à direita", não "para x=2"; para coordenadas absolutas use `move_to` ou `set_x` / `set_y`. Vários argumentos vetoriais são equivalentes a um único vetor `a + b`; escolha o que for mais legível.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point_or_mobject` | coordenadas de ponto / `Mobject` | — | ponto de destino. **Aceita** coordenadas como `[2, 1, 0]`, `RIGHT * 2`, ou outro objeto (usa seu ponto crítico) |
| `aligned_edge` | vetor | `ORIGIN` | qual **próprio** ponto crítico alinhar: `ORIGIN`=centro, `UR`=canto superior direito, `UP`=ponto médio da borda superior, … |
| `coor_mask` | vetor | `[1, 1, 1]` | somente os eixos cuja máscara for 1 têm efeito. **Aceita** coisas como `np.array([1, 0, 0])` (alinha apenas x) |

> **Retorna**: `self`. A entrada geral para "alinhar a algo": move o ponto crítico em `aligned_edge` de self até o ponto de destino e depois filtra os eixos que você não quer mover com `coor_mask`.

#### Exemplo: três formas de alinhar com `move_to`

O quadrado mira em um ponto de destino no canto superior esquerdo: primeiro o padrão centro a centro, depois alinhando seu canto superior direito a um ponto de destino superior direito e, por fim, `coor_mask` alinhando somente x enquanto y fica parado.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        dot = Dot(color=YELLOW, radius=0.12)   # ponto de destino
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # coloca o ponto de destino no canto superior esquerdo
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # o quadrado a mover
        self.add(dot, sq)   # adiciona ambos à cena
        win.play(sq.animate.move_to(dot), run_time=1.2)   # padrão centro a centro
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=1.2)   # alinha seu próprio canto superior direito ao ponto de destino
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=1.2)   # alinha apenas x, y fica parado
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: um pequeno ponto amarelo é colocado no canto superior esquerdo do quadro como destino, e o quadrado vermelho se move em três passos. O primeiro, `move_to(dot)`, não acrescenta nada, então o **centro** do quadrado vai para o ponto de destino; o segundo, `aligned_edge=UR`, alinha o **canto superior direito** do quadrado a um ponto de destino superior direito, de modo que o quadrado fica abaixo e à esquerda do ponto de destino; o terceiro, `coor_mask=np.array([1, 0, 0])`, mascara o eixo y, então embora o ponto de destino esteja abaixo, o quadrado só se move em x e mantém sua altura.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> Nota: `aligned_edge` usa o **próprio** ponto crítico (`UR` = colocar seu próprio canto superior direito sobre o destino), e é só quando um `Mobject` é passado que o ponto crítico do outro objeto é usado. `coor_mask` é uma máscara multiplicadora por eixo; `[1, 0, 0]` significa "apenas x", prático para efeitos como "x acompanha, y fica parado".

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / coordenadas de ponto | — | a referência. **Aceita** outro objeto ou um ponto |
| `direction` | vetor | `RIGHT` | de que lado da referência ficar. **Aceita** `UP` / `DOWN` / `LEFT` / `RIGHT` e direções diagonais |
| `buff` | `float` | `0.25` | a distância entre os dois |
| `aligned_edge` | vetor | `ORIGIN` | com qual ponto crítico próprio se encostar. Os pontos casados são "o ponto crítico `aligned_edge+direction` da referência" contra "o ponto crítico `aligned_edge-direction` próprio" — por exemplo, `aligned_edge=DOWN` + `direction=RIGHT` encosta o próprio canto inferior esquerdo no canto inferior direito da referência (bordas inferiores alinhadas) |
| `submobject_to_align` | `Mobject` ou `None` | `None` | nomeia um dos **próprios** filhos para alinhar; o pai se translada como um todo |
| `index_of_submobject_to_align` | `int` ou `None` | `None` | alinha com "o próprio i-ésimo filho" por índice; quando a referência é um `Mobject`, seu i-ésimo filho **também** é tomado como alvo |
| `coor_mask` | vetor | `[1, 1, 1]` | somente os eixos cuja máscara for 1 têm efeito |

> **Retorna**: `self`. O método mais comum para rótulos e layout: internamente calcula o deslocamento como "ponto crítico da referência - ponto crítico próprio + buff×direction" e o entrega a `shift`.

#### Exemplo: direção, distância e alinhamento com `next_to`

Um quadrado azul fica no meio, e cada lado demonstra um tipo de alinhamento: o vizinho da direita recebe `buff=0.3` (centralizado verticalmente), o vizinho de cima `direction=UP` (centralizado horizontalmente), e outro vizinho da direita usa `aligned_edge=DOWN` para mostrar alinhamento de bordas inferiores. O grupo da esquerda usa `submobject_to_align` para encostar pelo seu segundo filho; o de baixo demonstra `index_of_submobject_to_align`, pegando um filho de cada lado no mesmo índice.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # a referência
        self.add(box)   # adiciona-a à cena
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff: centralizado verticalmente à direita
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: centralizado horizontalmente acima
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: bordas inferiores alinhadas, não centralizado verticalmente
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # dois quadradinhos como um grupo
        duo.arrange(DOWN, buff=0.2)   # empilha-os verticalmente
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # encosta pelo seu próprio segundo filho
        self.add(right, up, low, duo)   # adiciona os quatro vizinhos à cena
        win.play(FadeIn(right), FadeIn(up), run_time=1.0)   # faz aparecer os vizinhos da direita e de cima
        win.play(FadeIn(low), FadeIn(duo), run_time=1.0)   # faz aparecer o alinhado por baixo e o grupo da esquerda
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # grupo de referência: dois filhos
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # coloca-o na parte de baixo
        self.add(ref)   # adiciona-o à cena
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # marcador de duas partes
        tag.arrange(RIGHT, buff=0.1)   # alinha-os em uma fileira
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # tanto self quanto a referência alinham pelo seu 2º filho
        self.add(tag)   # adiciona-o à cena
        win.play(FadeIn(ref), FadeIn(tag), run_time=1.0)   # faz aparecer o grupo de referência e o marcador
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: um quadrado azul vai para o meio como referência, e os parâmetros de `next_to` são demonstrados ao seu redor.

- O quadrado vermelho à direita recebe apenas `direction` e `buff`, ficando centralizado verticalmente com a referência.
- O quadrado verde acima tem `direction=UP` e fica centralizado horizontalmente.
- O quadrado laranja também se encosta à direita, mas recebe `aligned_edge=DOWN`, então sua **borda inferior** fica alinhada com a referência em vez de centralizado verticalmente.
- O grupo esquerdo de dois quadradinhos usa `submobject_to_align=duo[1]`, encostando pelo seu **segundo filho**, e o grupo inteiro se desloca junto para a esquerda.

O grupo de referência na parte de baixo tem dois filhos, e `index_of_submobject_to_align=1` faz tanto o grupo marcador quanto a referência pegarem seu 2º filho para o casamento, então o marcador amarelo-branco fica logo acima da metade direita do grupo de referência.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> Nota:
>
> - `aligned_edge` não é tão simples quanto "qual canto de self se encosta" — os pontos realmente casados são o `aligned_edge+direction` da referência e o `aligned_edge-direction` de self, então a direção participa; elabore essa fórmula antes de escrever ou o resultado sai errado.
> - `submobject_to_align` tem prioridade sobre `index_of_submobject_to_align`.
> - `index_of_submobject_to_align` usa o **mesmo índice** tanto em self quanto na referência, então contagens de filhos desencontradas facilmente escolhem a posição errada.
> - `buff` é a distância ao longo de `direction`; quando a direção é diagonal, a distância também é medida ao longo da diagonal.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `edge` | vetor | `LEFT` | **somente** `UP` / `DOWN` / `LEFT` / `RIGHT` são aceitos |
| `corner` | vetor | `DL` | **somente** `UL` / `UR` / `DL` / `DR` são aceitos |
| `buff` | `float` | `0.5` | margem em relação à borda/canto |

> **Retorna**: `self`. `to_edge` altera somente a coordenada do eixo da borda, deixando o outro eixo intacto (internamente é `align_on_border`, veja [02b-Posicionamento-avançado](02b-Posicionamento-avançado.md)).

#### Exemplo: encostar em bordas e cantos com `to_edge` / `to_corner`

Quatro quadradinhos se encostam nas bordas superior, inferior e esquerda e no canto superior direito; o que se encosta à esquerda é erguido 1.2 antes, para verificar que sua coordenada y não é alterada.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("to_edge / to_corner", font_size=26, color=YELLOW)
        title.to_corner(UL, buff=0.15)   # top-left title, clear of the top square and frame
        win.play(Write(title), run_time=1.0)
        frame = ScreenRectangle(height=6.8, color=GREY)   # uma dica da borda do quadro
        self.add(frame)   # adiciona-o à cena
        top = Square(color=RED, side_length=0.9)   # o quadrado na borda superior
        bottom = Square(color=BLUE, side_length=0.9)   # o quadrado na borda inferior
        side = Square(color=GREEN, side_length=0.9)   # o quadrado na borda esquerda
        corner = Square(color=YELLOW, side_length=0.9)   # o quadrado no canto superior direito
        top.to_edge(UP, buff=0.3)   # encosta na borda superior, margem 0.3
        bottom.to_edge(DOWN, buff=0.3)   # encosta na borda inferior
        side.shift(UP * 1.2)   # ergue-o um pouco antes
        side.to_edge(LEFT, buff=0.3)   # encosta na borda esquerda: a coordenada y não é afetada
        corner.to_corner(UR, buff=0.5)   # encosta no canto superior direito, margem 0.5
        l_top = Text("top: to_edge(UP, buff=0.3)", font_size=20, color=RED).next_to(top, DOWN, buff=0.2)
        l_bottom = Text("bottom: to_edge(DOWN, buff=0.3)", font_size=20, color=BLUE).next_to(bottom, UP, buff=0.2)
        l_side = Text("left: to_edge(LEFT, buff=0.3)", font_size=20, color=GREEN).next_to(side, RIGHT, buff=0.25)
        l_corner = Text("top-right: to_corner(UR, buff=0.5)", font_size=20, color=YELLOW).next_to(corner, LEFT, buff=0.25)
        self.add(top, bottom, side, corner)   # adiciona todos à cena
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner),
                 FadeIn(l_top), FadeIn(l_bottom), FadeIn(l_side), FadeIn(l_corner), run_time=1.2)   # fade in the four squares with their labels
        win.play(Wait(2.2))
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro é escrito um título no canto superior esquerdo `to_edge / to_corner` (tamanho de fonte 26, acima do quadro para nunca cruzar a borda); depois um `ScreenRectangle` cinza sugere a borda do quadro (o que os quadrados realmente usam é a borda do quadro inteiro, não esta caixa), e os quatro quadradinhos tomam seus lugares — vermelho na borda superior, azul na inferior, verde na borda esquerda e amarelo no canto superior direito, cada um com sua chamada escrita ao lado (`to_edge(UP/DOWN/LEFT, buff=0.3)`, `to_corner(UR, buff=0.5)`) para que você não precise adivinhar o que os quatro blocos coloridos demonstram; o verde é **erguido 1.2 antes** e então `to_edge(LEFT)`, e você pode ver que ele mantém a altura elevada após encostar à esquerda, provando que `to_edge` move apenas o eixo da borda.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> Nota: o encaixe em bordas refere-se ao **quadro** (largura/altura do frame em `config`), não a um visor como `self.camera.frame` — quando uma MovingCamera empurra a tomada, objetos encaixados em bordas ficam presos à tela em coordenadas de mundo e podem sair do quadro conforme a câmera se move. Para um efeito "preso à tela" você tem de anexá-los ao quadro da câmera (veja [01-MovingCameraScene-pan-e-zoom-da-câmera](../01-Cenas-e-Câmeras/Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md)).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (`center` não recebe argumentos) | — | — | move o centro para a origem `(0, 0, 0)` |
| `mobject_or_point` | `Mobject` / coordenadas de ponto | — | alvo do alinhamento |
| `direction` | vetor | `ORIGIN` | somente os eixos das **componentes não nulas** desta direção são ajustados: `UP`/`DOWN` alinham y, `LEFT`/`RIGHT` alinham x, `ORIGIN` coincide totalmente |

> **Retorna**: `self`. `align_to` é "encostar ao longo da direção dada": `mob1.align_to(mob2, UP)` deixa suas bordas superiores rentes, movendo apenas o eixo y.

#### Exemplo: recentralizar com `center` e deixar rente com `align_to`

O quadrado azul volta do canto superior esquerdo para a origem; o quadrado amarelo fica rente à borda superior do quadrado vermelho grande via `align_to(big, UP)`, mantendo sua coordenada x inalterada.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # quadrado azul
        sq.shift(LEFT * 3.2 + UP * 1.4)   # move-o primeiro para o canto superior esquerdo
        self.add(sq)   # adiciona-o à cena
        win.play(sq.animate.center(), run_time=1.2)   # center: de volta à origem (0, 0, 0)
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # o quadrado grande de referência
        big.shift(RIGHT * 3.2)   # coloca-o à direita
        small = Square(color=YELLOW, side_length=1.0)   # o quadradinho a alinhar
        small.shift(RIGHT * 3.2 + UP * 1.8)   # posiciona-o um pouco mais alto antes
        self.add(big, small)   # adiciona-os à cena
        win.play(small.animate.align_to(big, UP), run_time=1.2)   # align_to: bordas superiores rentes, x não movido
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro move o quadrado azul para o canto superior esquerdo, depois executa `center()` para levá-lo de volta ao meio do quadro — onde quer que estivesse, `center` o zera em um passo. O quadrado vermelho grande e o quadradinho amarelo à direita começam em alturas diferentes, e `align_to(big, UP)` ajusta apenas o y do quadradinho para ficar rente à borda superior do quadrado grande, deixando x completamente intocado; essa é a diferença entre `align_to` e `move_to`: ele move somente os eixos não nulos em `direction`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> Nota: `center()` significa **o meio do quadro**, não "o próprio centro" — o próprio centro de um objeto é sempre o seu próprio centro e não precisa ser movido. Para alinhar vários eixos com `align_to`, passe uma direção diagonal, por exemplo `align_to(other, UR)` deixa tanto x quanto y rentes no canto superior direito.

---

Veja também: [Posicionamento (avançado)](02b-Posicionamento-avançado.md) · [Medição](03-Medição-lendo-tamanhos-e-posições.md)
