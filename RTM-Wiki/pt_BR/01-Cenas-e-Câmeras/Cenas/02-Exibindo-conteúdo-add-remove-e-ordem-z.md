# Exibindo conteúdo: add / remove e ordem z

Coloque objetos na tela, remova-os e ajuste sua ordem de oclusão. O RTM desenha cada quadro seguindo a ordem de `scene.mobjects`, então a ordem de adição é a ordem de desenho: adições anteriores ficam embaixo, as posteriores as cobrem. A lista de primeiro plano (`foreground_mobjects`) é sempre desenhada por cima.

## Parâmetros

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | os objetos a colocar na tela; você pode passar vários de uma vez. **aceita** qualquer `Mobject`; desenhado do fundo para o primeiro plano na ordem de adição (os anteriores embaixo), e retorna o próprio `Scene` para encadeamento. Um objeto que já está na cena e é `add`ado novamente é movido para o topo |

#### Exemplo: `Scene.add`

Três formas adicionadas uma a uma, então quem cobre quem fica óbvio à primeira vista; um objeto recém-adicionado por uma animação (o pequeno quadrado verde) vai direto para o topo.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        back = Square(color=BLUE, side_length=2.5)   #o primeiro quadrado adicionado
        mid = Circle(color=RED, radius=1.6)   #o segundo círculo adicionado
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #o terceiro triângulo adicionado
        self.add(back)   #adições anteriores são desenhadas embaixo
        self.add(mid, top)   #adições posteriores as cobrem; você pode passar várias de uma vez
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #o texto adicionado por último fica no topo
        win.play(Wait(1.0))   #segura 1.0s para ver quem cobre quem
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=1.0)   #um objeto recém-adicionado por uma animação vai direto para o topo
        win.play(Wait(1.6))   #espera mais 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: ele adiciona primeiro um quadrado azul, depois um círculo vermelho, depois um triângulo amarelo e por fim uma linha de título. Como o desenho vai de baixo para cima na ordem de adição, o círculo cobre o quadrado, o triângulo cobre o círculo e o título cobre todas as formas.

Em seguida `FadeIn` faz surgir um pequeno quadrado verde; ele conta como "um objeto recém-adicionado por uma animação" e igualmente vai direto para o topo. Todo o processo não tem nenhuma chamada de ordem z — tudo depende da ordem de `add`.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> Nota: adicionar um objeto por meio de uma animação também segue esta regra: se o `x` em `win.play(FadeIn(x))` não estiver na cena, ele é registrado e anexado ao fim da lista (o topo); um objeto que já está na cena (mesmo um filho de algum `Group`) não é reordenado, ele permanece no lugar.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | os objetos a retirar da tela; você pode passar vários de uma vez; retorna o próprio `Scene`. Ele lida com objetos filhos também: remover um filho de um `Group` "dissolve" o grupo e mantém os membros restantes como objetos de nível superior |

#### Exemplo: `Scene.remove`

O círculo cobre o quadrado; `remove` o círculo e o quadrado por baixo aparece.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        back = Square(color=BLUE, side_length=2.5)   #o quadrado coberto
        front = Circle(color=RED, radius=1.6)   #o círculo por cima
        self.add(back, front)   #coloca na tela o círculo cobrindo o quadrado
        win.play(Wait(1.0))   #primeiro veja claramente que "o círculo cobre o quadrado"
        self.remove(front)   #retira o círculo da tela, revelando o quadrado por baixo
        win.play(Wait(1.6))   #espera mais 1.6s para ver o efeito
        win.close()   #fecha a janela RTM
```

O que este código faz: ele primeiro coloca o quadrado e o círculo na cena (o círculo adicionado depois, cobrindo o quadrado) e espera 1.0 segundo para você ver a oclusão; então `remove` retira o círculo da tela — o quadrado azul coberto é imediatamente revelado por completo — e espera mais 1.6 segundos para terminar.

`remove` tem efeito imediato e não precisa de animação.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> Nota: o objeto passado para `remove` deve estar na cena (se não estiver, nada acontece). O RTM passa pela mesma entrada internamente: animações de "desaparecimento" como `Uncreate`, `FadeOut` chamam `scene.remove` no encerramento para retirar o objeto.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (sem parâmetros) | — | — | tela limpa com uma tecla: esvazia tanto a lista `mobjects` quanto a `foreground_mobjects`. Retorna o próprio `Scene`. Frequentemente usado para trocas de cena no estilo "virar a página" |

#### Exemplo: `Scene.clear`

Depois de limpar a tela, um novo título é colocado, como virar uma página.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #coloca um quadrado
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #coloca um círculo
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #adiciona um título
        win.play(Wait(1.0))   #primeiro veja o que está na tela
        self.clear()   #limpeza com uma tecla: tanto mobjects quanto foreground_mobjects saem da tela
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #coloca um novo título
        win.play(Wait(1.6))   #só o novo título permanece na tela
        win.close()   #fecha a janela RTM
```

O que este código faz: ele primeiro coloca um quadrado, um círculo e um título amarelo e espera 1.0 segundo para ver o conteúdo; então `clear()` retira tudo da tela de uma vez (limpando também a lista de primeiro plano), coloca um novo título verde e espera 1.6 segundos — a tela passa de "três objetos" para "um título", o que é uma virada de página.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> Nota: `clear()` apenas retira os objetos da cena, não destrói os próprios objetos; para usá-los novamente, basta `add`á-los mais uma vez. Ele limpa `foreground_mobjects` também, então após limpar você deve registrar novamente o primeiro plano.

### Ajuste de ordem z: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | os objetos cuja ordem z ajustar. `bring_to_front` os re-`add`a ao topo; `bring_to_back` os move para o fundo; ambos retornam o próprio `Scene` |
| `*to_remove` / `mobject` | `Mobject` | — | os objetos a registrar/desregistrar como primeiro plano. Objetos de primeiro plano são sempre desenhados por cima (mesmo quando outros objetos são adicionados depois ou objetos de animação entram e saem); bom para títulos, legendas, bordas de moldura de lupa |

#### Exemplo: ajuste de ordem z

Um quadrado muda de camada e um grande círculo varre o rótulo de demonstração `front` abaixo do título: primeiro veja "quem está por cima" mudar com `bring_to_front` / `bring_to_back`, depois veja como o rótulo, uma vez registrado como primeiro plano, cobre o grande círculo e, uma vez desregistrado, é coberto por ele novamente; o título da página `z-order` permanece no topo e nunca é coberto pelo círculo.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #a regra de cima reordena os objetos dentro de win.play, então conecte-a primeiro
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6 + DOWN * 0.25)   #the blue square added first (moved down to leave room above)
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6 + DOWN * 0.25)   #the red square added later, covering the blue
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #page title stays at the top, never covered by the circle
        self.add(blue, red)   #vermelho acima, azul abaixo
        win.play(Wait(1.0))
        self.bring_to_front(blue)   #move o quadrado azul para o topo
        win.play(Wait(1.0))
        self.bring_to_back(blue)   #empurra o quadrado azul de volta para o fundo
        win.play(Wait(1.0))
        self.add(title)   #the title stays fixed at the top, separate from the demo area below
        tag = Text("front", font_size=28, color=YELLOW).move_to(UP * 1.95)   #demo label swept by the circle (below the title)
        self.add(tag)   #put the tag on screen as an ordinary object first
        sweep = Circle(color=GREEN, radius=0.95, fill_opacity=1).shift(LEFT * 8.5 + UP * 1.95)   #solid green circle: sweeps below the title and never covers it
        self.add(sweep)   #the circle added later, covering the tag
        win.play(sweep.animate.shift(RIGHT * 8.5), run_time=1.5)   #the circle sweeps across and covers the tag
        self.add_foreground_mobject(tag)   #register the tag as foreground: it floats straight to the top
        win.play(Wait(1.0))   #hold 1.0s: the tag covers the circle
        self.remove_foreground_mobject(tag)   #unregister the foreground; but the tag was already moved to the end of the list by add, so it is still on top
        self.bring_to_back(tag)   #to get back down you still have to push it back yourself
        win.play(Wait(1.6))   #hold 1.6s: the tag is covered by the circle again
        win.close()   #fecha a janela RTM
```

O que este código faz: dois quadrados sobrepostos; `bring_to_front(blue)` faz o quadrado azul cobrir o vermelho, e `bring_to_back(blue)` o empurra de volta para baixo do vermelho — a posse da sobreposição se inverte de acordo.

Em seguida, um círculo verde sólido varre da esquerda para a direita abaixo do título (sem tocá-lo) e cobre o pequeno rótulo `front`; nesse ponto `add_foreground_mobject(tag)` registra o rótulo como primeiro plano e ele imediatamente flutua acima do círculo verde. Por fim `remove_foreground_mobject(tag)` desregistra o primeiro plano e `bring_to_back(tag)` o empurra de volta para o fundo, então o rótulo é coberto pelo círculo verde novamente. O título `z-order` no topo permanece visível o tempo todo.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> Nota: duas pegadinhas.
>
> ① `add_foreground_mobject` internamente `add`a o objeto novamente (a regra de primeiro plano de `Scene.add` o move para o fim da lista no caminho), então ele muitas vezes "incidentalmente" vai para o topo; `remove_foreground_mobject` **apenas sai da lista de primeiro plano**, o objeto permanece no fim da lista e ainda é desenhado por cima — para realmente trazê-lo de volta para baixo você precisa de `bring_to_back` você mesmo (a última parte do exemplo demonstra exatamente este passo).
>
> ② Todo `win.play` traz objetos de primeiro plano de volta ao topo de acordo com a lista de primeiro plano, então um objeto de primeiro plano não será coberto por objetos de animação adicionados depois (o exemplo demonstra com o rótulo `front`; o título `z-order` no topo fica fora do alcance do círculo e continua legível).

### `Scene.replace` / utilitários de consulta da cena

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | o objeto sendo substituído; ele deve já estar na cena, caso contrário um `ValueError` é lançado. Se for filho de algum `Group`, ele é substituído no lugar dentro do grupo |
| `new_mobject` | `Mobject` | — | o novo objeto que assume seu lugar; ele não deve já estar na cena. Sem valor de retorno; a ordem de desenho permanece a mesma e apenas este único slot é trocado |

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*keys` | `str` | — | nomes de atributos (apenas `get_attrs`). As três funções de consulta retornam, respectivamente, uma lista de valores de atributos, uma lista de objetos de nível superior e uma lista achatada de todos os objetos e seus filhos |

#### Exemplo: `Scene.replace`

O triângulo é trocado por um quadrado no lugar enquanto o ponto vermelho ao lado permanece parado — mesma ordem de desenho, um slot trocado.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #o triângulo a ser substituído
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #o ponto vermelho ao lado, como controle
        self.add(tri, dot)   #coloca os dois objetos na tela
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #utilitário de consulta get_top_level_mobjects
        win.play(Wait(1.0))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #troca o triângulo por um quadrado no lugar
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #a contagem não muda; é apenas substituído no lugar
        win.play(Wait(1.6))
        win.close()   #fecha a janela RTM
```

O que este código faz: ele coloca um triângulo verde à esquerda e um ponto vermelho à direita como controle, e primeiro conta os objetos de nível superior com `get_top_level_mobjects()` (2). Após esperar 0.5 segundos ele troca o triângulo por um quadrado laranja no lugar com `replace` e conta de novo — ainda 2, mostrando que é apenas uma substituição sem add/remove, e o ponto vermelho ao lado não é afetado de forma alguma.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> Nota: após `replace`, lembre-se de não referenciar o objeto antigo novamente (ele não está mais na cena).
>
> Ao contar, note: esperas que passam pelo `Wait` do manim como `self.wait(...)` deixam um `Mobject` vazio em `scene.mobjects` (comportamento upstream), tornando `len(self.mobjects)` 1 a mais; `win.play(Wait(...))` não faz isso (veja [Play e wait](03-Play-e-wait-a-família-play-wait.md) para detalhes).

---

Veja também: [Noções básicas de Scene](01-Fundamentos-de-cena.md) · [Play e wait](03-Play-e-wait-a-família-play-wait.md) · [Início rápido](../../00-Introdução/02-Guia-de-início-rápido.md) · [sintaxe animate](../../02-Mobject/07-A-sintaxe-do-.animate.md)
