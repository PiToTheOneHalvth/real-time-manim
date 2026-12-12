# Construção, contêineres e add/remove (avançado)

Travessia da árvore de família, definição de atributos em lote e hooks de construção — APIs que você só usa ao escrever subclasses customizadas ou funções utilitárias; scripts de animação comuns só precisam saber que existem.

## Parâmetros

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | mantido apenas por paridade de assinatura com a versão OpenGL; qualquer valor se comporta da mesma forma |
| (os outros dois não recebem argumentos) | — | — | — |

> **Retorna**: `get_family` dá uma lista plana de **self + todos os descendentes** (depth-first, sem duplicatas); `family_members_with_points` mantém apenas os objetos que **realmente possuem vértices** (os próprios contêineres e grupos vazios são descartados); `split` dá "self (se tiver pontos) + filhos **diretos**", a base da indexação e iteração.

#### Exemplo: três travessias da árvore de família

Um `Group` externo contém um `VGroup` de dois quadrados, um `Group` vazio e um quadrado avulso: o que cada uma das três travessias retorna fica claro, e por fim cada objeto de `family_members_with_points` é colorido — só os três quadrados reais recebem cor.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # inner layer: two squares
        inner.arrange(RIGHT, buff=0.4)   # line up the inner layer
        empty = Group()   # empty container: not a single vertex
        solo = Square(color=GREEN, side_length=1.0)   # standalone square
        outer = Group(inner, empty, solo)   # outer layer: the inner group, the empty group, one square
        inner.shift(LEFT * 2.2)   # put the inner group on the left (don't use arrange: the empty group is zero wide and they would squeeze together)
        solo.shift(RIGHT * 2.2)   # put the standalone square on the right
        outer.shift(UP * 1.0)   # lift the whole tree a little
        self.add(outer)   # add the whole tree to the scene
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + all descendants
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # only those owning vertices
        print("split =", [type(m).__name__ for m in outer.split()])   # self (if it has points) + direct children
        for i, m in enumerate(outer.family_members_with_points()):   # the objects shift/scale actually act on
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # color them one by one: only the three squares get colored
        win.play(Wait(0.6))   # pause 0.6s
        win.close()   # close the RTM window
```

O que este código faz: ele constrói uma árvore de objetos de três níveis (`Group` externo → `VGroup` interno de dois quadrados + `Group` vazio + quadrado avulso) e então imprime o resultado das três travessias quando ela está na tela:

- `get_family` achata a árvore inteira (incluindo cada contêiner em si).
- `family_members_with_points` deixa apenas os três quadrados que possuem vértices.
- `split` vê apenas um nível.

Por fim, os três quadrados são coloridos de laranja, amarelo e roxo na ordem de `family_members_with_points` — os que mudam de cor na tela são exatamente os três que "realmente possuem dados geométricos".

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> Nota: o conjunto de objetos sobre os quais transformações geométricas como `shift` / `scale` / `rotate` realmente atuam é `family_members_with_points()`, então contêineres vazios não são esticados, e o texto se move como um todo enquanto seu conjunto de pontos dos glifos o acompanha. O argumento `recurse` de `get_family` é decorativo (só a versão OpenGL o usa); não espere que passar `False` dê apenas um nível.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (todos não recebem argumentos) | — | — | um contêiner vazio (um `Group` recém-construído) tem 0 pontos; objetos geométricos como `Square` possuem vértices; `Text` em si tem 0 pontos — eles ficam todos em seus filhos glifos |

> **Retorna**: `has_points` / `has_no_points` retornam `bool`, `get_num_points` retorna `int`.

#### Exemplo: contagem de pontos de um contêiner vazio / um quadrado / texto

A contagem de pontos de três objetos é consultada: o `Group` vazio é todo "vazio", o `Square` possui 16 vértices, e o `Text` em si tem 0 pontos com os pontos espalhados entre seus filhos glifos.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        g = Group()   # empty container
        sq = Square(color=BLUE, side_length=1.6)   # a square with vertices
        txt = Text("points", font_size=36, color=YELLOW)   # text: the points live in its glyph children
        sq.shift(LEFT * 3.2)   # put the square on the left
        txt.shift(RIGHT * 2.4)   # put the text on the right
        self.add(sq, txt)   # add both objects to the scene
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # all "empty"
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # the square owns vertices
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # the points are in the glyphs
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # fade in both objects
        win.play(Wait(0.5))   # pause 0.5s
        win.close()   # close the RTM window
```

O que este código faz: ele consulta as contagens de pontos do `Group` vazio, do `Square` e de `Text("points")` e as imprime no console — o grupo vazio é `has_points=False` / `has_no_points=True` / contagem 0; a contagem do quadrado é 16 (pontos de amostragem da forma); o texto **em si** tem 0 pontos, e apenas o filho glifo de cada letra possui vértices. O quadrado e o texto aparecem na tela para que você possa alinhar os números do console com os objetos.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> Nota: para contar o total de vértices de um objeto complexo, use `get_all_points().shape[0]` (veja [03-Medição-lendo-tamanhos-e-posições](03-Medição-lendo-tamanhos-e-posições.md)) em vez de chamar `get_num_points` diretamente em `Text` — este último só informa 0. Esses três métodos são consultas puras e não alteram nenhum estado.

### set

```python
def set(**kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | any | — | pares "nome_do_atributo=valor", equivalentes a escrever `mob.foo = v` um a um; **aceita** atributos que realmente existem no objeto, como `width=`, `color=`, `fill_opacity=` |

> **Retorna**: `self`, encadeável. Usado principalmente com `.animate` (veja [07-A-sintaxe-do-.animate](07-A-sintaxe-do-.animate.md)): `win.play(rect.animate.set(width=7))`. Os métodos legados `mob.get_foo()` / `mob.set_foo(v)` ainda funcionam mas emitem um `DeprecationWarning`; prefira acesso a atributos ou `set`.

#### Exemplo: `set` com `.animate`

`rect.animate.set(width=..., color=...)` altera vários atributos de uma vez e reproduz uma transição; um `set` sem `animate` altera instantaneamente; em seguida o `set_width` legado mostra o `DeprecationWarning`.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # a rectangle
        self.add(rect)   # add it to the scene
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # "set" with animate: change several attributes at once
        rect.set(fill_opacity=1.0)   # without "animate" the change is instant
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # verify by reading the attributes back
        with warnings.catch_warnings(record=True) as w:   # the legacy get_foo / set_foo emits a warning
            warnings.simplefilter("always")
            rect.set_width(4.0)   # legacy style: works but emits a DeprecationWarning
            print("legacy warning =", [str(x.message)[:24] for x in w])   # peek at the warning text
        win.play(Wait(0.5))   # pause 0.5s
        win.close()   # close the RTM window
```

O que este código faz: um retângulo azul translúcido aparece na tela. `rect.animate.set(width=5.0, color=ORANGE)` combina "ficar mais largo" e "ficar laranja" em **uma** animação de transição; depois `rect.set(fill_opacity=1.0)` sem `animate` é uma atribuição direta que tem efeito instantâneo. O console imprime o `width` / `color` lidos de volta para verificar a mudança. Por fim, o `rect.set_width(4.0)` legado altera a largura uma vez, e o texto do `DeprecationWarning` que ele emite é capturado e impresso.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> Nota: os atributos em `.animate.set(...)` devem ser interpoláveis entre o estado inicial e final (números e cores funcionam); um atributo string só pode saltar instantaneamente. `set` não faz verificação de validade, então um nome de atributo escrito errado é apenas uma atribuição dinâmica comum — nenhuma reação na tela e nenhum erro para rastrear. Se você não tem certeza se um atributo existe, rode `dir(mob)` para dar uma olhada.

### set_default (classmethod)

```python
def set_default(**kwargs: Any) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | any | — | argumentos nomeados de `__init__` a sobrescrever, por exemplo `side_length=1.0` |

> **Retorna**: `None`. Altera o padrão para construções subsequentes de **aquela classe**; afeta apenas objetos criados depois, nunca os existentes. Chamar sem argumentos **restaura os padrões originais**.

#### Exemplo: `set_default` alterando o comprimento de lado padrão

Construir um quadrado → alterar o comprimento de lado padrão de `Square` para 1 e a cor para amarelo → construir outro (usando os novos padrões) → chamar sem argumentos para restaurar → construir mais um; os três quadrados se alinham em uma fileira para comparação.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        before = Square()   # default square: side length 2, white
        Square.set_default(side_length=1.0, color=YELLOW)   # change "Square"'s default side length to 1 and default color to yellow
        after = Square()   # the new object uses the new defaults
        Square.set_default()   # called with no arguments: restore the original defaults
        back = Square()   # build one more: back to the defaults
        trio = VGroup(before, after, back)   # the three squares as one group
        trio.arrange(RIGHT, buff=0.8)   # line them up so the size difference is plain
        self.add(trio)   # add them to the scene
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # fade in the whole group
        win.play(Wait(0.5))   # pause 0.5s
        win.close()   # close the RTM window
```

O que este código faz: um quadrado branco é construído a partir dos padrões primeiro (o comprimento de lado padrão de `Square` é **2**), depois `Square.set_default(side_length=1.0, color=YELLOW)` altera os padrões de construção de `Square`, e o quadrado construído logo em seguida é um pequeno amarelo. Chamar `Square.set_default()` sem argumentos restaura os padrões originais de uma vez, e o terceiro quadrado volta a ser um grande branco. Os três quadrados se alinham em uma fileira e aparecem, e o console imprime os comprimentos de lado `2.0 1.0 2.0` — objetos já construídos não são afetados, apenas os construídos depois usam os novos padrões.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> Nota:
>
> - `set_default` é uma **mudança global em nível de classe** e continua afetando todo o código posterior; lembre-se de restaurá-la com `set_default()` ou passar os valores antigos de volta manualmente.
> - Não tem efeito sobre objetos existentes; para alterar objetos existentes em lote use um método de instância como `set` ou `set_color`.
> - O comprimento de lado padrão de `Square` é 2, não 1; não faça layout supondo um tamanho.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | apenas em `init_colors`: se a cor é propagada pela família |

> **Retorna**: todos retornam `self`. Esses são os três hooks chamados em ordem dentro do construtor: limpar `points` → gerar a forma → inicializar o estilo a partir de `color`. **Você só precisa sobrescrevê-los ao escrever uma subclasse customizada de `Mobject`**; scripts comuns nunca os chamam.

#### Exemplo: uma subclasse customizada e os três hooks

Um `WideCircle` customizado sobrescreve `generate_points` para esticar um círculo em uma elipse larga; um círculo comum para comparação é levado manualmente por "limpar → regenerar → recolorir", vendo-o desaparecer e reaparecer na origem.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # custom subclass: change the shape in a construction hook
    def generate_points(self):   # the constructor calls this to generate the shape
        super().generate_points()   # first generate "Circle"'s default shape
        self.stretch(1.6, 0)   # then stretch it horizontally into a "wide ellipse"


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        wc = WideCircle(radius=0.9, color=GREEN)   # custom subclass: stretched after generation
        c = Circle(radius=0.9, color=BLUE)   # a plain circle for comparison
        duo = VGroup(wc, c)   # the two circles as one group
        duo.arrange(DOWN, buff=0.6)   # stack them vertically
        self.add(duo)   # add them to the scene
        win.play(FadeIn(duo), run_time=0.5)   # fade in: the wide ellipse is on top
        c.reset_points()   # clear all vertices: the circle disappears
        win.play(Wait(0.5))   # pause 0.5s to see it disappear
        c.generate_points()   # regenerate the shape: the default circle reappears at the origin
        c.init_colors()   # re-initialize the style from "color"
        win.play(Wait(0.5))   # pause 0.5s to see the result
        win.close()   # close the RTM window
```

O que este código faz: o `WideCircle` customizado sobrescreve `generate_points`, gerando o círculo padrão primeiro e depois esticando-o 1,6× na horizontal, então o de cima na tela é uma elipse larga e o círculo comum de baixo é a comparação. Os três hooks são então chamados no círculo comum em ordem:

- `reset_points()` limpa os vértices (o círculo some na hora).
- `generate_points()` regenera a forma.
- `init_colors()` recolore a partir de `color`.

O círculo reaparece na **origem** (`generate_points` gera uma forma em torno da origem e não lembra a posição antiga).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> Nota: `generate_points` só funciona onde uma subclasse **realmente a sobrescreve**: `Circle` / `Arc` geram sua forma em um hook, então tanto sobrescrever quanto chamar novamente funciona; `Square` / `Triangle` / `Polygon` definem seus pontos diretamente em `__init__`, e o `generate_points` da classe base é um no-op, então chamar `reset_points()` e depois `generate_points()` neles **não** trará a forma de volta (medido na 0.21). Além disso, uma forma regenerada fica na origem e seu layout de vértices pode mudar; para manter posição e estilo, adicione `move_to` / `init_colors` você mesmo.

---

Veja também: [Construction and Containers](01-Construção-contêineres-e-add-remove.md) · [Style and Color](05-Estilo-e-cor-nível-Mobject.md)
