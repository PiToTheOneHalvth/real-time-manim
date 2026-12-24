# Construção, contêineres e add/remove

`Mobject` é a classe base de todo objeto visível. Esta página cobre seus parâmetros de construtor, o contêiner `Group`, e adicionar, remover e acessar filhos por índice — quatro pontos de entrada que nenhum script de animação consegue evitar.

## Parâmetros

### classe Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | string de cor / `ManimColor` / lista de cores | `WHITE` | cor do objeto. **Aceita**: `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")`; também aceita uma lista de cores (algumas subclasses colorem cada filho a partir da lista). Subclasses consomem isso em `init_colors()` para configurar contorno e preenchimento |
| `name` | `str \| None` | `None` | nome do objeto. **Aceita** qualquer string; o padrão é o nome da classe (por exemplo, `Square`); afeta apenas saídas de depuração como `repr`, então altere à vontade |
| `dim` | `int` | `3` | dimensão das coordenadas de vértice. **Não altere**: na prática só `3` funciona; qualquer outro valor faz a dimensão do array de pontos ficar inconsistente. Um parâmetro puramente interno de subclasses personalizadas |
| `target` | `Mobject \| None` | `None` | o slot de cache `.target`. **Não defina manualmente**: ele é preenchido por `generate_target()` (veja [06-Cópia-Derivação-e-Estado](06-Cópia-Derivação-e-Estado.md)); forçar um valor facilmente conflita com `MoveToTarget` |
| `z_index` | `float` | `0` | ordem de pintura na renderização. **Aceita** qualquer número, quanto maior mais acima; não tem relação com a ordem de `add` (apenas `z_index` iguais recorrem à ordem de add) |

> **Retorna**: nenhum (constrói uma instância). Estes 5 parâmetros são repassados por `**kwargs` sem alteração por toda subclasse (`Square`, `Text`, `Circle`, …), então você pode escrevê-los no construtor de **qualquer** subclasse.

#### Exemplo: alterando `color` / `name` / `z_index`

Dois quadrados de mesmo tamanho deslocados para se sobrepor: o que é adicionado à cena depois é azul, mas o vermelho tem o maior `z_index=2`, então na sobreposição o vermelho sempre fica por cima do azul — é isso que `z_index` faz. `name` não muda o quadro, apenas o nome do objeto na saída do console. `dim` / `target` são parâmetros internos; o exemplo apenas imprime seus valores atuais para conferência.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # nome "hero", camada 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # todo o resto padrão: nome tirado da classe, z_index=0
        back.shift(RIGHT * 1.2)   # desloca um pouco para a direita para que os dois quadrados se sobreponham
        self.add(front, back)   # "front" adicionado antes de "back", mas a camada mais alta ainda aparece por cima
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # cor, nome, dimensão das coordenadas de vértice
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # o cache target fica vazio por padrão
        win.play(FadeIn(front), FadeIn(back), run_time=1.2)   # faz os dois quadrados aparecerem juntos
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele primeiro abre uma janela RTM e vincula a cena a ela, depois cria dois quadrados idênticos — o vermelho se chama `hero` e está na camada 2, o azul não passa nada e usa todos os padrões. O azul é deslocado 1,2 para a direita para que se sobreponham, então ambos são adicionados à cena "vermelho primeiro, azul depois".

O console imprime os valores reais dos parâmetros de construtor `color` / `name` / `dim` / `target` / `z_index`. No quadro, você pode ver que, embora o azul tenha sido adicionado à cena depois, ele **não** cobre o vermelho na sobreposição — porque o maior `z_index` é renderizado por cima.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> Nota:
>
> - `Square` tem apenas contorno e nenhum preenchimento por padrão; o exemplo passa explicitamente `fill_opacity=0.8`, caso contrário ambos os quadrados seriam vazados e você não conseguiria dizer qual cobre qual na sobreposição.
> - `z_index` só recorre à ordem de add quando são iguais, então "o `add` posterior fica por cima" é apenas uma coincidência de todos os `z_index` padrão serem 0.
> - Não atribua `target` à mão; esse é o território de `generate_target()`.

### classe Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | qualquer `Mobject` | — | objetos a colocar no grupo; **aceita qualquer tipo** (inclusive os não puramente geométricos, como `Text`, `ImageMobject`) |
| `**kwargs` | `Any` | — | repassado para `Mobject.__init__`, então os 5 parâmetros de [a seção anterior](#class-mobject) (como `color=`, `z_index=`) também funcionam aqui |

> **Retorna**: um novo `Group`, sem métodos próprios (ainda usa o conjunto de `Mobject`). Diferença em relação a `VGroup`: `VGroup` aceita apenas objetos vetoriais (subclasses de `VMobject`) e lança `TypeError` para qualquer outra coisa, enquanto `Group` aceita tudo. Adicionar o mesmo objeto duas vezes a um grupo é ignorado (para duas cópias, chame `.copy()` primeiro).

#### Exemplo: `Group` misturando tipos diferentes

Um quadrado, um texto e um ponto — três objetos de tipos diferentes — são colocados em um `Group`, depois posicionados e exibidos com fade como um único objeto; o exemplo também mostra que uma adição duplicada é ignorada e que `VGroup` rejeita objetos não vetoriais.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2)   # quadrado
        label = Text("G", font_size=48, color=YELLOW)   # texto: uma classe diferente do quadrado
        dot = Dot(color=GREEN, radius=0.35)   # ponto: ainda outro tipo
        g = Group(sq, label, dot, z_index=1)   # "Group" aceita qualquer tipo; "z_index" é repassado para Mobject
        g.arrange(RIGHT, buff=0.6)   # alinha os três filhos em uma fileira
        self.add(g)   # adiciona o grupo inteiro à cena
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # os três filhos estão lá
        g.add(sq)   # adiciona o mesmo objeto de novo: ignorado, só uma cópia é mantida
        print("len(g) after duplicate add =", len(g))   # ainda 3
        try:
            VGroup(Mobject())   # "VGroup" aceita apenas objetos vetoriais
        except TypeError as exc:   # um "Mobject" puro não tem dados vetoriais
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=1.2)   # faz o grupo inteiro aparecer
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele coloca um quadrado, o texto `G` e um ponto — três objetos de tipos diferentes — em um `Group`, alinha-os em uma fileira com `arrange`, depois adiciona o grupo inteiro à cena e o faz aparecer como um só. O console imprime que o grupo contém 3 filhos e o tipo de cada um. Em seguida, o quadrado é `add`ado mais uma vez — o grupo ainda contém apenas 3, a duplicata é ignorada. Por fim, um `Mobject` puro é usado para construir um `VGroup`, o que lança `TypeError`, provando que `VGroup` aceita apenas objetos vetoriais.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> Nota: métodos de posicionamento como `Group.arrange` usam a caixa delimitadora de cada filho, então misturar texto e objetos geométricos é tranquilo; mas fatiar um `Group` (`g[1:3]`) também retorna um `Group`, nunca um `VGroup`. Para fazer operações de estilo vetorial, como `set_fill`, em um grupo inteiro, um `VGroup` é mais prático.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | objetos a adicionar/remover (`add` / `remove` / `add_to_back`); `add` ignora duplicatas e imprime um aviso, `remove` ignora silenciosamente objetos ausentes |
| `index` | `int` | — | posição de `insert`; negativos seguem as regras de lista do Python |
| `mobject` | `Mobject` | — | objeto que `insert` deve inserir |

> **Retorna**: todos retornam `self` para encadeamento. **Ordem de renderização = ordem da lista `submobjects`**: o início da lista é desenhado primeiro (embaixo), o fim por último (cobre).
>
> - `add` acrescenta ao final (por cima).
> - `add_to_back` insere no início (embaixo).
> - `insert` define a posição exata.
>
> Quando o pai já está na cena, os filhos recém-adicionados aparecem automaticamente.

#### Exemplo: `add` / `remove` / `add_to_back` / `insert`

Um quadrado vermelho e um disco azul ajustam repetidamente seu empilhamento: acrescentado ao final, ele cobre o quadrado; `remove` o retira, deixando só o quadrado; `add_to_back` o insere no início e ele vai para baixo do quadrado; e `insert(1, ...)` o coloca de volta no final.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # quadrado vermelho (com preenchimento)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # disco azul (com preenchimento)
        g = Group(box)   # coloca o quadrado em um "Group" primeiro
        g.add(disc)   # add: o disco é acrescentado ao final, aparecendo acima do quadrado
        self.add(g)   # adiciona o grupo inteiro à cena
        win.play(FadeIn(g), run_time=1.0)   # fade in: o disco cobre o centro do quadrado
        g.remove(disc)   # remove: o disco sai do grupo, só o quadrado permanece na tela
        win.play(Wait(0.9))   # pausa 0.9s para ver o resultado
        g.add_to_back(disc)   # add_to_back: o disco vai para o início, aparecendo abaixo do quadrado
        win.play(Wait(0.9))   # pausa 0.9s para ver o resultado
        g.remove(disc)   # retira primeiro: insert não remove duplicatas, um objeto existente ganha uma segunda referência
        g.insert(1, disc)   # insert: insere por índice no final, o disco cobre o quadrado de novo
        win.play(Wait(1.6))   # pausa 1.6s para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: um quadrado vermelho e um disco azul entram em um `Group`, e algumas mudanças na ordem da lista mostram como o empilhamento muda.

- `add` acrescenta o disco ao final; ele cobre o quadrado.
- `remove` o retira; só o quadrado permanece na tela.
- `add_to_back` o insere no início, então ele vai para baixo do quadrado (seu centro coberto pelo quadrado vermelho).
- Por fim, `remove` primeiro e depois `insert(1, disc)` insere por índice no final, e o disco volta por cima do quadrado.

Os dois primeiros `Wait`s pausam 0,9 segundo cada e o último pausa 1,6 segundo, apenas para você ver o resultado de cada etapa.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> Nota:
>
> - Estes métodos entram em vigor **instantaneamente**, sem animação de transição; para dar um processo ao "adicionar", use uma classe de animação como `FadeIn` / `Write`.
> - `remove` apenas quebra a relação pai-filho; o objeto em si ainda existe e pode ser `add`ado em outro lugar a qualquer momento.
> - Adicionar com `add` o mesmo objeto duas vezes é ignorado, mas `insert` **não** remove duplicatas — um objeto já presente na lista ganha uma segunda referência, então para movê-lo, `remove` primeiro e depois `insert`.

### Indexação, fatiamento e iteração

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | índice ou fatia de filho; índices negativos seguem as regras de lista do Python |

> **Retorna**: um índice `int` retorna um `Mobject` filho, uma `slice` retorna um novo grupo do **mesmo tipo** (fatiar um `VGroup` ainda dá um `VGroup`), `len()` retorna a contagem de filhos, e um laço `for` produz os filhos diretos em ordem. É sustentado por `split()` ("self + filhos diretos") e não expande níveis mais profundos automaticamente.

#### Exemplo: `mob[i]` / `mob[a:b]` / iteração

Cinco quadrados se alinham em uma fileira: um índice retira o 3º e o move para cima, uma fatia pega os dois do meio e os recolore, e por fim o grupo inteiro é iterado para imprimir os tipos.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinco cores
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # coloca cinco quadrados em um "VGroup"
        g.arrange(RIGHT, buff=0.35)   # alinha-os em uma fileira
        self.add(g)   # adiciona o grupo inteiro à cena
        print("len(g) =", len(g))   # contagem de filhos
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # uma fatia retorna um novo grupo do mesmo tipo
        win.play(g[2].animate.shift(UP * 1.2), run_time=1.0)   # um filho retirado por índice pode ser animado diretamente
        part = g[1:3]   # fatia os dois quadrados do meio
        win.play(part.animate.set_color(ORANGE), run_time=1.0)   # recolore apenas estes dois
        print("iteration =", [type(m).__name__ for m in g])   # um laço for produz os filhos em ordem
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: cinco quadrados de cores diferentes se alinham em uma fileira e entram na tela. Primeiro ele imprime `len(g)` para a contagem de filhos e `type(g[1:3])` para ver se uma fatia retorna um novo grupo do mesmo tipo. Depois `g[2]` retira o 3º quadrado por índice e reproduz seu `animate` movendo-o para cima; em seguida `g[1:3]` fatia os dois do meio (são referências aos filhos do grupo original, não cópias) e recolore ambos de laranja. Por fim, um laço `for` itera o grupo inteiro e imprime os tipos.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> Nota: uma fatia fornece **referências aos filhos**, não cópias, então `part.animate.set_color(...)` altera exatamente esses dois quadrados no grupo original; para cópias independentes use `.copy()`. Além disso, fatiamento/iteração só enxergam o nível dos "filhos diretos" — um `VGroup` aninhado dentro de um `VGroup` não é expandido automaticamente, e seu índice ainda é um único todo.

---

Veja também: [Posicionamento](02-Posicionamento.md) · [Copiando, Derivando e Estado](06-Cópia-Derivação-e-Estado.md)
