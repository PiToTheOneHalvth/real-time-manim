# Cópia, Derivação e Estado

Esta seção cobre a cópia de objetos, a transformação de um objeto em outro, o salvamento e a restauração de estado, e as interfaces de interpolação e alinhamento por trás de `Transform`.

Desses métodos, exceto `copy` (que retorna um novo objeto) e `generate_target` (que retorna `self.target`), todos retornam self e podem ser encadeados.

## Parâmetros

### copy

```python
def copy() -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (sem parâmetros) | — | — | uma cópia profunda (incluindo todos os submobjects e estilos) |

> **Retorna**: um novo objeto independente. A nova cópia **não aparece na cena automaticamente** — faça `self.add(...)` dela manualmente ou entregue-a a uma animação; alterações posteriores no original não afetam a cópia.

#### Exemplo: uma cópia profunda deixa os dois independentes

Um quadrado azul é copiado em um gêmeo vermelho e o original então fica verde — o gêmeo permanece vermelho, provando que os dois são completamente independentes.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #o original
        self.add(sq)   #adiciona à cena
        twin = sq.copy()   #cópia profunda: uma cópia independente que não entra na cena automaticamente
        twin.set_color(RED).shift(RIGHT * 2.0)   #recolore a cópia e a afasta: independente do original
        self.add(twin)   #adiciona a cópia à cena
        win.play(FadeIn(twin), run_time=1.0)   #faz a cópia aparecer com fade
        win.play(sq.animate.set_color(GREEN), run_time=1.0)   #recolore o original: a cópia não se mexe
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado azul à esquerda primeiro faz `copy()` de um gêmeo, que é imediatamente recolorido de vermelho e movido para a direita antes de entrar na cena (`copy` em si não entra na cena).

Em seguida, o **original** executa uma animação de ficar verde — a cópia à direita não se mexe e permanece vermelha. É isso que significa "cópia profunda": vértices, cores e submobjects são todos independentes, então alterar um nunca afeta o outro.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> Nota: `copy` é uma cópia **profunda**, então a cópia também clona quaisquer updaters, portanto lembre-se de `clear_updaters` antes de usá-la.
>
> Para "duas cópias idênticas que mudam em sincronia" use uma referência / `VGroup`; use `copy` apenas quando precisar de mudanças independentes.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | forma alvo |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | mantém a **sua própria** altura/largura/profundidade (escalando o alvo proporcionalmente) |
| `match_center` | `bool` | `False` | mantém a sua própria posição central (caso contrário, assume também a posição do alvo) |
| `stretch` | `bool` | `False` | ignora os três `match_*` e **estica o alvo ao longo de cada uma das três dimensões** até a sua própria altura/largura/profundidade (distorce) |

> **Retorna**: self. `become` muda a forma **instantaneamente** — chamá-lo diretamente não produz transição; apenas com `.animate` você obtém uma animação.

#### Exemplo: a posição e o `stretch` de `become`

Um círculo primeiro faz `become` do retângulo à direita diretamente (forma e posição mudam juntas); depois faz `become` do pequeno círculo à esquerda com `match_center=True, stretch=True` — o pequeno círculo é esticado em uma elipse de 3,0×1,4 enquanto a posição permanece no lugar.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #círculo
        self.add(circ)   #adiciona à cena
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #o retângulo alvo está à direita
        win.play(circ.animate.become(rect), run_time=1.2)   #forma e posição se transformam nas do alvo
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3.0, ele se moveu para a direita
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #o pequeno círculo alvo está à esquerda
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=1.0)   #stretch puxa o alvo para as suas próprias 3,0×1,4 (pequeno círculo → elipse), match_center mantém a posição no lugar
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3.0 1.4, posição inalterada
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o primeiro `become(rect)` do círculo laranja — vértices e cor são todos trocados pelo retângulo roxo à direita, e até a **posição** muda (console `width=3.0`, o centro se moveu para a direita).

A segunda chamada combina `match_center=True, stretch=True`: `stretch` estica o pequeno círculo alvo em uma elipse ao longo das **suas próprias 3,0×1,4 atuais**, enquanto `match_center` fixa a posição no lugar — então o pequeno círculo alvo à esquerda se torna uma elipse turquesa situada no canto superior direito.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> Nota: com `stretch=True` **todas as três dimensões** são puxadas para corresponder às suas próprias, e os três `match_*` deixam de ter efeito (no código-fonte o ramo `stretch` os sobrescreve de imediato); sem `stretch`, `match_*` escala o alvo **proporcionalmente**.
>
> Chamar `become` diretamente é um salto instantâneo; para uma transição escreva `animate.become(...)` ou `Transform`.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (nenhum dos dois recebe parâmetros) | — | — | o primeiro salva posição/tamanho/cor/estrutura em `self.saved_state`; o segundo restaura com `become(saved_state)` |

> **Retorna**: self. Chamar `restore` sem um salvamento prévio gera erro; você pode chamar `save_state` repetidamente para sobrescrever o snapshot.

#### Exemplo: salvando e restaurando

O quadrado no canto superior esquerdo primeiro faz `save_state`, depois é ampliado, fica verde e é movido para a direita, e `animate.restore()` o traz de volta ao estado salvo.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #quadrado azul
        self.add(sq)   #adiciona à cena
        sq.save_state()   #salva posição/tamanho/cor/estrutura em saved_state
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=1.3)   #amplia, fica verde, move para a direita
        win.play(sq.animate.restore(), run_time=1.2)   #restaura o estado no momento do save
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado azul à esquerda primeiro faz `save_state()` de todo o conjunto — "posição, tamanho, cor, estrutura de vértices"; depois, de uma só vez, é escalado 1,8×, fica verde e é movido 3 para a direita (três mudanças empilhadas na mesma cadeia `animate`); por fim `sq.animate.restore()` executa a animação de restauração — tamanho, cor e posição retornam ao instante em que foi salvo. Este é o padrão clássico de "sai para brincar e volta para casa com um clique".

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> Nota: `save_state` é um **snapshot por referência** (semântica de `become`), então mudanças estruturais também são restauradas; `restore()` sem snapshot gera erro imediato, então não aposte nele dentro de um ramo condicional. Chamadas múltiplas de `save_state` sobrescrevem o snapshot antigo; para múltiplos slots, mantenha várias cópias você mesmo.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` usa `deepcopy`; o padrão usa `copy()` |

> **Retorna**: o próprio snapshot `self.target` (não self!). Combine-o com uma animação `MoveToTarget` para "transformar o objeto nele" — o estado alvo pode mudar qualquer coisa: posição, tamanho, cor, submobjects.

#### Exemplo: `generate_target` + `MoveToTarget`

Um quadrado amarelo gera um snapshot alvo; o snapshot é movido para a direita, ampliado e recolorido, e `MoveToTarget` executa a animação do objeto se transformando nele.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #quadrado amarelo
        self.add(sq)   #adiciona à cena
        sq.generate_target(use_deepcopy=False)   #gera o snapshot self.target (o próprio objeto não desaparece)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #organiza a forma alvo no snapshot
        win.play(MoveToTarget(sq), run_time=1.3)   #anima o objeto até a forma alvo
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: após `generate_target()` o quadrado amarelo guarda um snapshot adicional `self.target` (o próprio objeto continua na tela); faça qualquer alteração que quiser diretamente no **snapshot** — mova-o 3 para a direita, escale-o 1,6×, recolore-o de turquesa; por fim `MoveToTarget(sq)` executa a animação do objeto "transitando em direção ao estado alvo". É mais intuitivo que `Transform(object, copy)`: o estado alvo é apenas um snapshot que você edita livremente.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> Nota: `generate_target` retorna `self.target`, não self (atribuí-lo diretamente trocaria o seu objeto), então tome cuidado com escritas encadeadas. `use_deepcopy=True` vai mais longe (incluindo atributos imutáveis); o `copy()` padrão geralmente basta.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | estado inicial / estado final |
| `alpha` | `float` | — | 0 = início, 1 = fim |
| `*args` / `**kwargs` | `Any` | — | repassados ao original interno do manim; `path_func` (`straight_path()`, a família `arc_path`) ainda funciona |

> **Retorna**: self. A camada sob `Transform`: ela transforma o objeto **instantaneamente** no estado interpolado dos dois estados em `alpha`. A RTM renomeia o método original para `original_interpolate` em `compat.py` e o envolve: contagens de pontos incompatíveis agora fazem `align_points` **automaticamente** (o comportamento de arco de `path_func` do original permanece inalterado).

#### Exemplo: obtendo um estado interpolado manualmente

Um quadrado verde mantém uma cópia de cada um dos seus estados inicial e final; `interpolate(s1, s2, 0.5)` obtém o estado intermediário instantaneamente, depois `become(s2)` compara com o final.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=GREEN, side_length=1.2)   #quadrado verde
        self.add(sq)   #adiciona à cena
        win.play(Wait(0.9))   #vê o estado inicial
        s1 = sq.copy()   #estado inicial
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #estado final
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #obtém o estado interpolado em alpha=0,5 diretamente (instantaneamente)
        win.play(Wait(1.0))   #vê o estado intermediário
        win.play(sq.animate.become(s2), run_time=0.9)   #depois anima até o estado final para comparação
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado verde no meio da tela primeiro pausa por 0.9 s (o início), depois dois `copy` definem os estados inicial e final (movido 2.5 para a direita, escalado 1.5×, rotacionado 45°); `interpolate(s1, s2, 0.5, straight_path())` o posiciona **instantaneamente** exatamente no meio do caminho — posição/tamanho/ângulo todos no ponto médio, e então pausa por 1.0 s; por fim `animate.become(s2)` o anima até o final, tornando a diferença de posição entre o "estado intermediário" e o "estado final" fácil de comparar.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> Nota:
>
> - `interpolate` é uma função **instantânea** (ela aparece em um único quadro); para uma transição contínua, entregue-a a `Transform` / `MoveToTarget`, que a chamam uma vez por quadro.
> - Uma incompatibilidade na contagem de pontos entre os três gera um erro — chame `align_points` antes de interpolar entre formas (veja abaixo).
> - `alpha` pode ir além de 0–1 (extrapolação), mas isso geralmente não é recomendado.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto de referência |
| `dim` | `int` | — | apenas `match_dim_size`: `0` largura, `1` altura, `2` profundidade |
| `**kwargs` | `Any` | — | repassados a `rescale_to_fit`, como `stretch=True` |

> **Retorna**: self. Por padrão ele escala **proporcionalmente** até o mesmo tamanho da referência (`match_width` muda largura e altura juntas); `stretch=True` ajusta apenas aquela dimensão.

#### Exemplo: correspondência proporcional vs. esticada

Um retângulo cinza atua como régua: o `match_width` do quadrado azul escala proporcionalmente até a mesma largura (a altura acompanha para 2,6); o `match_dim_size(ref, 1, stretch=True)` do quadrado vermelho achata apenas a altura para corresponder.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #o retângulo de referência
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #a comparação proporcional
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #a comparação esticada
        self.add(ref, m1, m2)   #adiciona à cena
        win.play(m1.animate.match_width(ref), run_time=1.0)   #escala proporcionalmente até a largura da referência
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=1.0)   #match_dim_size: dim=1, achata apenas esta dimensão
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   #match_depth: um no-op seguro para objetos planos (todos os comprimentos de dimensão são 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #inalterado
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: um retângulo cinza (2,6×1,0) atua como régua.

- O `match_width(ref)` do quadrado azul escala **proporcionalmente** até a largura 2,6, então a altura também se torna 2,6 (console `2.6 2.6`).
- O `match_dim_size(ref, 1, stretch=True)` do quadrado vermelho — `dim=1` significa altura e `stretch=True` achata apenas aquela dimensão, transformando o quadrado de 1,8 em uma barra plana de 1,8×1,0.
- Por fim, `match_depth` é um no-op seguro para objetos planos (a largura permanece inalterada).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> Nota: esta família é a versão "use outro como régua" de `rescale_to_fit` — `match_width` é equivalente a `rescale_to_fit(reference.width, 0)`. `match_width` / `match_height` são proporcionais por padrão; para forçar uma única dimensão você deve passar `stretch=True` explicitamente.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto de referência |
| `dim` | `int` | — | apenas `match_coord`: `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | qual ponto-chave próprio usar para alinhar (`DOWN` = alinha pela borda inferior) |
| `copy_submobjects` | `bool` | `True` | um parâmetro mantido por compatibilidade de assinatura |

> **Retorna**: self. `match_coord` define a coordenada do seu próprio ponto-chave ao longo de uma dimensão para a da referência (`match_x` e companhia são açúcar para ele); `match_points` **copia os vértices diretamente** (forma e tamanho assumem os da referência); `align_points` apenas alinha a **contagem de vértices** (um pré-requisito da interpolação de `Transform`) sem mudar a aparência visível.

#### Exemplo: correspondência de coordenadas, cópia de vértices e alinhamento de contagem de pontos

Um círculo cinza atua como referência: o `match_x` do quadrado azul (alinha x), o `match_coord(ref, 1, direction=DOWN)` do quadrado vermelho (alinha pela borda inferior); o `match_points(ref)` do círculo pequeno o transforma no mesmo círculo que a referência, depois `align_points` imprime as contagens de pontos de ambos.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #o círculo de referência
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #a comparação de alinhamento em x
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #a comparação de alinhamento pela borda em y
        self.add(ref, m1, m2)   #adiciona à cena
        win.play(m1.animate.match_x(ref), run_time=1.0)   #match_x: alinha x ao centro da referência
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=1.0)   #match_coord: dim=1, alinha pela borda inferior
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x é o mesmo
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #o círculo a ser remodelado
        win.play(FadeIn(mp), mp.animate.match_points(ref), run_time=1.0)   #fade in first, then copy the points -- don't let it pop in
        print("after match_points width =", round(mp.width, 2))   #1.6, correspondendo à referência
        mp.align_points(ref)   #align_points: alinha as contagens de vértices (um pré-requisito da interpolação)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #ambos iguais
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o círculo cinza no canto superior direito atua como referência.

- O `match_x(ref)` do quadrado azul move apenas o x para corresponder ao centro do círculo (y não se move).
- O `match_coord(ref, 1, direction=DOWN)` do quadrado vermelho alinha y usando o ponto-chave `DOWN` — a sua **borda inferior** se alinha com a borda inferior do círculo (o console imprime x/y de ambos os centros para conferência).
- O círculo pequeno no canto superior esquerdo tem apenas metade do raio da referência, e `match_points(ref)` copia o **array de vértices** da referência por inteiro, então o círculo pequeno se torna instantaneamente o mesmo círculo que a referência (largura 1,6).
- `align_points(ref)` alinha as contagens de vértices dos dois lados, imprimindo 32 pontos em cada — exatamente o que `Transform` faz antes de interpolar entre formas.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> Nota:
>
> - `match_coord` alinha a coordenada de **uma dimensão**, não a posição inteira.
> - `match_points` copia **todos os vértices** (tudo fora da estrutura de cor), então um círculo assume exatamente o círculo do outro.
> - `align_points` garante apenas contagens de pontos correspondentes; a aparência pode piscar com uma incompatibilidade de preenchimento no meio, então geralmente ele é usado apenas como etapa prévia para animações.

---

Veja também: [Sintaxe de animate](07-A-sintaxe-do-.animate.md) | [Updaters](08-Updaters-métodos-em-Mobject.md)
