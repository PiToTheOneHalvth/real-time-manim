# Edição de grafos e transformações de layout

`GenericGraph` oferece acesso por índice e um conjunto de métodos de adicionar/remover/layout prontos para `.animate`, todos utilizáveis com `win.play(g.animate.xxx(...))` para uma animação suave. O RTM não tem um renderizador dedicado de grafos; ele passa pelo fallback genérico de vetores. Nos testes, indexar vértices e arestas, adicionar vértices/arestas, remover vértices/arestas e alterar o layout repetidamente funcionam (veja os exemplos abaixo).

## g[k] — indexando um vértice/aresta

### GenericGraph.__getitem__ (renderização pelo fallback genérico de vetores do RTM)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]` obtém o mobject do vértice e `g[(u, v)]` obtém o mobject da aresta; esta é a forma mais comum de acessá-los (em conjunto com `.animate` para animar um único vértice/uma única aresta); uma chave desconhecida levanta `ValueError`.

| Parâmetro | Tipo | Descrição |
| --- | --- | --- |
| `k` | `Hashable` | nome do vértice; obtém o mobject do vértice |
| `k` | `tuple[Hashable, Hashable]` | tupla de aresta `(u, v)`; obtém o mobject da aresta |

#### Exemplo: getitem obtendo um vértice e uma aresta

Quatro vértices em um anel: primeiro `g[2].animate.shift(...)` move o vértice 2 (suas arestas acompanham automaticamente), depois `g[(1, 2)].animate.set_stroke(...)` engrossa a aresta (1,2) e a deixa laranja.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4]}
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # quatro vértices em um anel
            layout="circular", layout_scale=1.9,             # layout circular
            labels=labels,                                   # numeric vertex labels
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g[2].animate.shift(UP * 0.6 + LEFT), run_time=1.5)   #param "k": move vertex 2; its edges follow
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=1.0)   #param "k": thicken and recolour edge (1,2)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro desenha o grafo em anel de quatro vértices traço a traço (pequenos rótulos numéricos pretos, todo o grafo deslocado 0.65 para baixo para deixar espaço), depois move o vértice 2 um pouco para cima e para a esquerda (`UP * 0.6 + LEFT`) — as quatro arestas, cada uma carregando um updater, acompanham automaticamente suas extremidades, enquanto o vértice 2 permanece abaixo do cabeçalho.

Em seguida, engrossa a aresta `(1, 2)` para largura 8 e a deixa laranja, mostrando que as arestas podem ser indexadas com precisão e animadas individualmente.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> Nota: a indexação retorna **o próprio mobject** (não uma cópia), então qualquer `.animate` aplicado a ele age diretamente sobre o grafo; para restaurá-lo após uma alteração, aplique `set_stroke` de volta você mesmo.

## add_vertices / add_edges — adicionando vértices e arestas

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` "faz crescer" suavemente novos vértices (`positions=None` os posiciona no centro do grafo, e **na prática você quase sempre vai querer fornecer `positions`**); quaisquer vértices novos que apareçam em `add_edges` são criados automaticamente. Ambos **retornam** um `Group` dos vértices e arestas adicionados.

### Parâmetros de adição/remoção

| Método | Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | obrigatório | nomes dos novos vértices |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; por padrão, o centro do grafo |
| add_vertices | labels | `bool \| dict` | `False` | igual ao parâmetro do construtor |
| add_vertices | label_fill_color | `str` | `BLACK` | cor do rótulo |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | classe do vértice |
| add_vertices | vertex_config | `dict \| None` | `None` | parâmetros do vértice (mesclados com os padrões do grafo) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | mobjects diretos para os vértices |
| add_edges | *edges | `tuple` | obrigatório | arestas `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | classe da aresta |
| add_edges | edge_config | `dict \| None` | `None` | parâmetros comuns das arestas, ou `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | repassados para `add_vertices` (`positions`, `labels`, `vertex_config`, …) |

#### Exemplo: add — adicionando vértices e arestas

O grafo em anel de três vértices e duas arestas primeiro faz crescer uma aresta conectada ao novo vértice 4, depois adiciona um vértice isolado 5 e, por fim, conecta 4 e 5.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos dinâmicos do grafo reproduzem animações internamente: conecte "self.play" a win.play antes
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # começa com três vértices e duas arestas
            layout="circular", layout_scale=2.0,   # layout circular
            labels=True, label_fill_color=BLACK,   # rótulos numéricos dos vértices
        )
        win.play(Create(g), run_time=1.2)   # desenha o grafo inicial traço a traço
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # parâmetros "*edges" / "positions"
                                     labels=True), run_time=1.5)   # a nova aresta cresce junto com o novo vértice 4
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # parâmetro "*vertices"
                                         labels=True), run_time=1.2)   # adiciona apenas um único vértice isolado 5
        win.play(g.animate.add_edges((4, 5)), run_time=1.0)   # em seguida conecta os dois novos vértices 4 e 5
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz:

- `add_edges((1, 4), positions=..., labels=True)` contém o vértice 4, que ainda não está no grafo; o upstream o cria de acordo com `positions`, então a aresta e o vértice crescem suavemente juntos.
- `add_vertices(5, ...)` adiciona apenas um vértice isolado com rótulo.
- Por fim, `add_edges((4, 5))` conecta os dois novos vértices (sem `positions`, um novo vértice cairia no centro do grafo, mas aqui ambos os vértices já existem, então ele apenas desenha a linha).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> Nota:
>
> - Todos os `**kwargs` de `add_edges` são repassados para `add_vertices` — então escrever `positions`, `labels`, `label_fill_color` dentro de `add_edges(...)` funciona igualmente bem.
> - **Medido em 2026-10-17**: os métodos dinâmicos do grafo (add/remove/change_layout) sob `.animate` passam por `override_animate`, que retorna um `AnimationGroup`/`Uncreate`/`_MethodAnimation`, reproduzido **diretamente por `win.play`**, e **não** chamam `self.play` — o `self.play = win.play` na primeira linha do exemplo é uma ligação de segurança (o que realmente precisa ser ligado é um método de cena como `move_camera`).

## remove_vertices / remove_edges — removendo vértices e arestas

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

Remover um vértice também remove todas as arestas conectadas a ele; remover uma aresta mantém os vértices. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` produzem animações `Uncreate` e **retornam** um `Group` dos mobjects removidos.

| Método | Parâmetro | Tipo | Descrição |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | vértices a remover; as arestas incidentes também são removidas |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | arestas a remover; os dois vértices das extremidades são mantidos |

#### Exemplo: remove — removendo arestas e vértices

Quatro vértices em um anel mais uma corda `(1, 3)`: primeiro `remove_edges((1, 3))` remove apenas a corda (ela desaparece por inteiro), depois `remove_vertices(4)` remove o vértice 4 (suas duas arestas desaparecem junto com ele).

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos dinâmicos do grafo reproduzem animações internamente: conecte "self.play" a win.play antes
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # quatro vértices em um anel mais uma corda
            layout="circular", layout_scale=2.2,   # layout circular
            labels=True, label_fill_color=BLACK,   # rótulos numéricos dos vértices
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g.animate.remove_edges((1, 3)), run_time=1.0)   #param "*edges": remove edges, keep vertices
        win.play(g.animate.remove_vertices(4), run_time=1.0)   #param "*vertices": remove vertices and their edges
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o grafo de cinco arestas primeiro perde a corda cruzada `(1, 3)`, deixando os quatro vértices intactos; depois remove o vértice 4, e as arestas `(3, 4)` e `(4, 1)` conectadas a ele também desaparecem — demonstrando a diferença entre "remover um vértice em cascata para suas arestas" e "remover uma aresta deixa os vértices em paz".

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> Nota: após a remoção, o **layout não é recalculado automaticamente** — os vértices restantes permanecem onde estão; chame `change_layout` novamente para redistribuí-los.

## change_layout — re-layout

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

Aplica `move_to` a cada vértice para sua nova posição sob o novo layout; na maioria das vezes combinado com `.animate` como transição de "transformação de layout"; **retorna** `self` (encadeável).

### Parâmetros

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| layout | igual ao do construtor | `"spring"` | novo layout |
| layout_scale | `float \| tuple` | `2` | nova escala |
| layout_config | `dict \| None` | `None` | parâmetros do algoritmo de layout |
| partitions | `list[list] \| None` | `None` | mesclado em `layout_config["partitions"]` |
| root_vertex | `Hashable \| None` | `None` | mesclado em `layout_config["root_vertex"]` |

#### Exemplo: change_layout transformando o layout repetidamente

Um grafo em anel de cinco vértices passa por duas transformações de layout em sequência: a dispersão force-directed `"spring"` (seed 7 fixada, centralizada em `[0, -0.85]`) e depois um dicionário de coordenadas escrito à mão `{1: [-3.2, -0.85, 0], ...}`, alinhando-os horizontalmente. Os pequenos rótulos pretos e o deslocamento vertical `-0.85` nos layouts inicial, spring e manual mantêm tudo afastado das duas linhas do cabeçalho.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos dinâmicos do grafo reproduzem animações internamente: conecte "self.play" a win.play antes
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura em duas linhas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # cinco vértices em um anel
            layout="circular", layout_scale=2.2,   # layout circular inicial
            layout_config={"center": [0, -0.85]},   # move the layout centre down, clear of the two header lines
            labels=labels,                         # numeric vertex labels
        )
        win.play(Create(g), run_time=1.2)   # desenha o grafo inteiro traço a traço
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7, "center": [0, -0.85]}),   # parameter "layout"
                 run_time=1.7)   # cada vértice se move para o novo layout, as arestas acompanham
        win.play(g.animate.change_layout(
            {1: [-3.2, -0.85, 0], 2: [-1.6, -0.85, 0], 3: [0, -0.85, 0],   # a hand-written coordinate dict is a valid layout too
             4: [1.6, -0.85, 0], 5: [3.2, -0.85, 0]}), run_time=1.7)   # this time line up the five vertices horizontally
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o grafo em anel de cinco vértices primeiro se transforma no layout force-directed spring com seed — os vértices se transladam para suas novas posições e os updaters das arestas mantêm cada segmento preso às suas extremidades.

Depois ele se transforma no dicionário de coordenadas escrito à mão, esticando os cinco pontos em uma linha horizontal, mostrando que `layout` aceita tanto nomes de algoritmos quanto coordenadas prontas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> Nota:
>
> - `change_layout` aceita exatamente as mesmas regras de `layout`/`layout_config` que o construtor — `"spring"`/`"random"` exigem `seed` fixada, layouts determinísticos como `"circular"` levantam `TypeError` se você passar `seed`; e as chaves de um dicionário de coordenadas escrito à mão precisam **cobrir todos os vértices do grafo**.
> - Para que as coordenadas dos dois motores coincidam quadro a quadro, nem uma única seed de layout aleatório pode ser omitida.

## Outros detalhes de teoria dos grafos

| Item | Descrição |
| --- | --- |
| `Graph.update_edges(graph)` | o corpo do updater: redefine as extremidades de cada aresta para as posições atuais dos seus dois vértices; anexado automaticamente por `add_updater`, **não chame manualmente** |
| `Graph.vertices` / `.edges` / `._layout` | atributos públicos: dicionário de vértices, dicionário de arestas `{(u,v): mobject}`, coordenadas atuais do layout |
| reposicionamento manual de vértice | `g[v].move_to(...)` o move diretamente e as arestas acompanham; mas `_layout` não permanece sincronizado (somente `change_layout` o recalcula por completo) |
| `LayoutFunction` (Protocol) | uma função de layout personalizada deve ser pura `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` e não deve modificar o grafo passado |
| métodos dinâmicos do grafo e RTM | as versões `.animate` de `add_vertices`/`remove_vertices`/`change_layout` são construídas por `_AnimationBuilder` e reproduzidas **diretamente por `win.play`**; medido que **não** retornam a `self.play`; o `self.play = win.play` na primeira linha do exemplo é uma ligação de segurança (somente métodos de cena como `move_camera` realmente precisam disso — veja a primeira linha dos exemplos de add/remove) |

---

Veja também: [Graph e DiGraph](01-Teoria-dos-grafos-Graph-e-DiGraph.md) · [Campos Vetoriais e Linhas de Corrente](02-Campos-vetoriais-ArrowVectorField-e-VectorField.md) · [StreamLines](02b-StreamLines.md)
