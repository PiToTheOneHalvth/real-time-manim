# VectorScene

Uma cena de ensino de álgebra linear para desenhar vetores, escrever coordenadas e rotular vetores de base em um plano de reta numérica; para experimentar transformações de grade, veja [LinearTransformationScene](05-LinearTransformationScene.md). Nos testes com RTM, todo método com uma animação reproduzível funciona.

Primeiro, uma precondição geral: o plano retornado por `add_plane()` **não** é automaticamente atribuído a `self.plane`, enquanto `get_vector` / `add_vector` precisam ler `self.plane`.

Assim, todo `add_plane` nos exemplos é seguido imediatamente por `self.plane = plane` para atribuí-lo manualmente, e seu próprio código deve fazer o mesmo.

## Parâmetros

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | largura do contorno dos vetores de base (os `i_hat` / `j_hat` construídos por `get_basis_vectors`); **aceita** números positivos, os exemplos contrastam `6.0` e `2.0`, quanto menor, mais fino |
| `**kwargs` | `Any` | — | repassado para `Scene.__init__` (`random_seed` e assim por diante, veja [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)) |

> **Retorna**: nenhum (constrói uma instância).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | com `True`, reproduz a entrada de desenho da grade / dos eixos com `Create` (internamente `self.play`, então no RTM defina `self.play = win.play` primeiro) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | somente `add_axes`: cor dos eixos, **aceita** qualquer cor |
| `**kwargs` | `Any` | — | somente `add_plane`: repassado para `NumberPlane` (por exemplo `x_range`, `y_range`) |

> **Retorna**: `add_plane` retorna um `NumberPlane` (lembre-se de fazer `self.plane = ...` manualmente), `add_axes` retorna `Axes`.

#### Exemplo: alterando os parâmetros do construtor e `add_plane`

A mesma cena executada duas vezes apenas trocando o parâmetro de construtor `basis_vector_stroke_width`: primeiro o `Create` da grade, depois muda para o desenho dos eixos e, por fim, coloca os vetores de base na tela para ver a diferença de largura de contorno.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # as subclasses reduzem isso para ver os vetores de base ficarem mais finos
    TAG = ""       # as subclasses preenchem o número da largura de contorno para o título

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # passa "basis_vector_stroke_width" para VectorScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # add_plane / add_axes chamam self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=28, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # desenha o plano de grade com Create
        self.plane = plane   # get_vector / add_vector leem self.plane, então atribua-o manualmente
        win.play(Wait(1.2))   # pausa de 1.2s

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # remove a grade
        self.add_axes(animate=True, color=WHITE)   # desenha os eixos com Create
        win.play(Wait(0.9))   # pausa de 0.9s

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # coloca i_hat / j_hat na tela, com a largura de contorno do construtor
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM




```

O que este código faz: o primeiro clipe (largura de contorno 6.0) usa `add_plane(animate=True)` para fazer o `Create` da grade e a atribui a `self.plane` manualmente, depois de remover a grade desenha os eixos com `add_axes(animate=True, color=WHITE)` e, por fim, coloca os `i_hat`/`j_hat` padrão na tela — a espessura dos vetores de base é o parâmetro do construtor. O segundo clipe é palavra por palavra igual, exceto pela largura de contorno sendo `2.0`, e os dois clipes são unidos em um único vídeo para comparação.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> Nota: não esqueça `self.plane = plane` (`get_vector` / `add_vector` / `label_vector` todos o leem). Depois que `add_axes` desenha os eixos, o exemplo deliberadamente faz `self.remove(plane)` antes de desenhá-los, para que as duas etapas não se sobreponham no quadro. `basis_vector_stroke_width` afeta apenas `get_basis_vectors()` (e os vetores de base colocados automaticamente na tela quando a cena inicia), não a largura de contorno dos eixos.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | o vetor: uma lista de coordenadas `[2, 1]` ou um objeto `Arrow` já pronto |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | cor do vetor, **aceita** qualquer cor |
| `animate` | `bool` | `True` | se ele entra com `GrowArrow` (internamente `self.play`, então no RTM defina `self.play = win.play` primeiro) |
| `numerical_vector` | `Vector3DLike` | — | somente `get_vector`: constrói um `Arrow` a partir das coordenadas |
| `**kwargs` | `Any` | — | repassado para `Arrow` / a animação |

> **Retorna**: ambos retornam um `Arrow`; `add_vector` o adiciona à cena e o registra em `moving_vectors`, enquanto `get_vector` **apenas o constrói e não o adiciona** — quando fazer `self.add` é decisão sua.

#### Exemplo: alterando `add_vector` / `get_vector`

Em uma grade: `add_vector` adiciona um vetor amarelo que entra automaticamente, enquanto `get_vector` constrói outro que você adiciona com `self.add` manualmente.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # add_vector chama self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=28, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena
        plane = self.add_plane(animate=False)   # coloca a grade na tela diretamente
        self.plane = plane   # get_vector / add_vector leem self.plane, então atribua-o manualmente

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # constrói o vetor a partir das coordenadas, entrando com GrowArrow
        win.play(Wait(1.5))   # pausa de 1.5s

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # apenas constrói o Arrow: não é adicionado à cena nem registrado
        self.add(arrow)   # decida você mesmo quando adicioná-lo
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: depois de colocar a grade na tela e atribuí-la a `self.plane`, ele primeiro chama `add_vector([2, 1], animate=True)` — construindo uma seta amarela a partir das coordenadas e fazendo-a crescer com `GrowArrow`; em seguida, `get_vector([-2, 1])` apenas constrói um objeto de seta branca, e nada muda na cena até que `self.add(arrow)` seja chamado manualmente, quando ela aparece. No final, os dois vetores ficam lado a lado em um único quadro, mostrando diretamente a diferença entre os dois métodos em termos de "adiciona ou não, reproduz ou não".

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> Nota: o `animate` de `add_vector` tem padrão `True` (`get_vector` não reproduz animação alguma); para "construir primeiro, colocar na tela depois", use `get_vector` + seu próprio `self.add`. `color` só tem efeito quando você passa coordenadas (em vez de um `Arrow` já pronto). Ambos os métodos leem `self.plane`, então não esqueça de atribuí-lo manualmente.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | o vetor a rotular / para o qual escrever coordenadas (um `Arrow` já presente na cena) |
| `label` | `ManimTextLabel \| str` | — | conteúdo do rótulo; **um único caractere é composto como uma letra com seta** (o `v` no exemplo), vários caracteres são dispostos horizontalmente como de costume |
| `animate` | `bool` | `True` | somente `label_vector`: se ele entra com `Write` (internamente `self.play`, então no RTM defina `self.play = win.play` primeiro) |
| `at_tip` | `bool` | `False` | somente `get_vector_label`: coloca o rótulo na ponta da seta |
| `direction` | `str` | `"left"` | somente `get_vector_label`: de que lado do vetor colocá-lo, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | somente `get_vector_label`: se deve incliná-lo ao longo da direção do vetor |
| `color` | `ParsableManimColor \| None` | `None` (segue o vetor) | somente `get_vector_label`: cor do rótulo |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | somente `get_vector_label`: escala do rótulo, o exemplo usa `1.0` |
| `**kwargs` | `Any` | — | repassado para `Matrix` / criação do rótulo / a animação |

> **Retorna**: `write_vector_coordinates` retorna uma `Matrix` (uma matriz coluna, também adicionada à camada de primeiro plano); `label_vector` / `get_vector_label` retornam um mobject de rótulo — o primeiro reproduz uma animação e o registra, o segundo **apenas o constrói**, então faça `self.add` você mesmo.

#### Exemplo: alterando `write_vector_coordinates` / `label_vector`

Um vetor faz três coisas em sequência: escreve a matriz coluna `[2, 1]`, coloca um rótulo com `label_vector` (um único caractere composto como uma letra com seta) e constrói outro rótulo na ponta com `get_vector_label` e o adiciona manualmente.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # vários métodos abaixo chamam self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=28, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena
        plane = self.add_plane(animate=False)   # coloca a grade na tela diretamente
        self.plane = plane   # add_vector lê self.plane, então atribua-o manualmente
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # você precisa primeiro de um objeto de vetor

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # escreve a matriz coluna [2, 1] e a registra na camada de primeiro plano
        win.play(Wait(1.5))   # pausa de 1.5s

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # faz o Write de um rótulo ao lado do vetor; um único caractere é composto como a letra com seta v
        win.play(Wait(1.5))   # pausa de 1.5s

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # apenas constrói o rótulo, não reproduz animação; todos os parâmetros estão aqui
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # adicione-o à cena você mesmo
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele primeiro adiciona um vetor amarelo `[2, 1]`, depois traz três anotações em sequência.

- (1) `write_vector_coordinates(v)` escreve a matriz coluna `★[2, 1]` ao lado do vetor
- (2) `label_vector(v, "v")` usa `Write` para escrever um rótulo ao lado do vetor, e o único caractere `v` é composto como uma letra com seta
- (3) `get_vector_label(v, "w", at_tip=True, ...)` apenas constrói um `w` verde na ponta da seta, que aparece quando você o adiciona com `self.add` manualmente

As três anotações acabam compartilhando a tela.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> Nota: `label_vector` reproduz uma animação (`animate=True` por padrão), então no RTM escreva `self.play = win.play` primeiro; `get_vector_label` não reproduz animação e é um "construtor", então não esqueça o `self.add`. A composição do `label` de um único caractere como letra com seta é uma regra de composição do upstream, não um problema de renderização.
>
> `at_tip=True` coloca o rótulo na ponta da seta — se houver também uma matriz por perto, os dois acabam bem próximos, então para espaçá-los use o padrão `at_tip=False` + `direction="left"`.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (ou seja, `GREEN_C`) | a cor de `î`; **aceita** qualquer cor, o exemplo troca pelo `GREEN` padrão (apenas um tom mais escuro, uma diferença sutil no quadro) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (ou seja, `RED_C`) | a cor de `ĵ`; o exemplo troca por `RED` |
| `**kwargs` | `Any` | — | somente `get_basis_vector_labels`: repassado para a criação do rótulo |

> **Retorna**: ambos retornam um `VGroup` (apenas o constroem e não o adicionam à cena, então faça `self.add` você mesmo); a largura do contorno é decidida pelo parâmetro do construtor `basis_vector_stroke_width`.

#### Exemplo: alterando `get_basis_vectors`

Em uma tela, primeiro os vetores de base + rótulos nas cores padrão (`X_COLOR` / `Y_COLOR`), depois trocados por `GREEN` / `RED` para comparação.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        cap = Text("", font_size=28, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena
        plane = self.add_plane(animate=False)   # coloca a grade na tela diretamente
        self.plane = plane   # nada a ver com os vetores, apenas um pano de fundo

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # padrão: i_hat verde (X_COLOR), j_hat vermelho (Y_COLOR)
        labels = self.get_basis_vector_labels()   # os rótulos MathTex para i_hat / j_hat
        self.add(basis, labels)   # adiciona-os à cena juntos
        win.play(Wait(1.6))   # pausa de 1.6s

        self.remove(basis, labels)   # remove os vetores de base de cor padrão
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # troca pelos GREEN / RED padrão do manim (diferentes dos padrões)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # reutiliza os rótulos, apenas as cores mudaram
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele primeiro chama `get_basis_vectors()` para os `î`/`ĵ` de cor padrão (`GREEN_C`/`RED_C` respectivamente) e os coloca na tela junto com os rótulos `MathTex` de `get_basis_vector_labels()`; 0.9 segundos depois os remove e troca pela versão com `GREEN`/`RED` passados explicitamente (reutilizando os rótulos), e observa por mais 0.9 segundos.

As duas etapas de cor diferem apenas por um tom, então a comparação é sutil aos olhos — para uma diferença claramente visível, basta passar suas próprias cores (como `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> Nota: os padrões são `X_COLOR = GREEN_C` e `Y_COLOR = RED_C`, apenas um tom de distância de `GREEN`/`RED`, então os dois clipes parecem quase iguais — troque por cores fortemente contrastantes para uma diferença óbvia. Ambos os métodos apenas constroem e não adicionam à cena. Os rótulos são `MathTex` (renderizados pelo caminho de conversão Typst do RTM), e a largura do contorno é governada exclusivamente por `basis_vector_stroke_width`.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | as coordenadas a decompor, como `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | mostra os rótulos arredondados para inteiros (`-1` em vez de `-1.0`); **aceita** `False` para ver rótulos decimais |
| `clean_up` | `bool` | `True` | restaura a cena depois (as linhas de decomposição e a matriz saem automaticamente) |

> **Retorna**: a tripla `(matrix, x line, y line)` (o método reproduz a animação por conta própria, então no RTM defina `self.play = win.play` primeiro; este método não recebe `run_time`, seu ritmo é fixo em cerca de 6 segundos por chamada).

#### Exemplo: alterando `vector_to_coords`

Uma cena decompondo duas vezes seguidas: o vetor inteiro `[-1, 2]` (`integer_labels=True`) e o vetor decimal `[1.5, -1]` (`integer_labels=False`).

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # vector_to_coords chama self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=28, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena
        plane = self.add_plane(animate=False)   # coloca a grade na tela diretamente
        self.plane = plane   # nada a ver com os vetores, apenas um pano de fundo
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.0s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # fecha a janela RTM
```

O que este código faz: na primeira vez ele decompõe `[-1, 2]` — uma seta branca cresce, então a linha verde do componente x (rotulada `-1`) e a linha vermelha do componente y (rotulada `2`) são desenhadas, depois a matriz coluna `[-1, 2]` é escrita, e `clean_up=True` deixa tudo sair automaticamente.

Na segunda vez ele troca pelo vetor decimal `[1.5, -1]` e desliga `integer_labels`, então os rótulos mostram `1.5` e `-1.0` (em vez do arredondado `2` e `-1`). As duas execuções mostram a mesma animação de decomposição sob duas regras de rótulo.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> Nota: `vector_to_coords` reproduz várias animações em sequência (o vetor cresce, as linhas e os rótulos dos componentes são desenhados e, em seguida, a matriz coluna é escrita) e **não tem parâmetro `run_time`** (a assinatura é fixa) — cada chamada leva cerca de 5–6 segundos, então um clipe que a chama duas vezes roda por pouco mais de 10 segundos, mais a pausa final.
>
> `clean_up=True` retira as linhas de decomposição e a matriz ao final; passe `False` para manter o processo na tela.
>
> A direção inversa, `coords_to_vector` (matriz de coordenadas → vetor), tem um bug no `manim` 0.21 upstream, veja a próxima seção.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

Os três métodos têm bugs próprios no `manim` 0.21 upstream, e **a renderização simples pela linha de comando falha da mesma forma**; não é um problema do RTM, então eles não têm vídeo:

| Método | Problema no upstream | Status |
| --- | --- | --- |
| `lock_in_faded_grid` | chama internamente `renderer.update_frame()` sem o argumento `scene`, com um comentário TODO bem ali no código-fonte | inutilizável |
| `coords_to_vector` | `Matrix(vector)` gera `TypeError: 'numpy.float64' object is not iterable` | inutilizável |
| `show_ghost_movement` | construir `VMobject(*Dots)` gera `ValueError` (na 0.20.1 era `Dot object has no attribute 'hex'`) | inutilizável |

Se você só quer o visual de "grade esmaecida", use `add_plane(animate=False)` e depois `plane.set_opacity(0.3)` ou similar; para o visual de "fantasma em movimento", veja a ideia de arco de caminho das animações `apply_*` (veja [LinearTransformationScene](05-LinearTransformationScene.md)).

---

Veja também: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-cena-3D.md), [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)
