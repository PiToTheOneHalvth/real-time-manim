# Teoria dos grafos: Graph e DiGraph

`Graph` (não direcionado) e `DiGraph` (direcionado) são ambos objetos de grafo de "vértice + aresta": internamente o networkx armazena a topologia, e cada aresta carrega seu próprio updater para seguir seus vértices — o que significa que você pode continuar movendo os vértices após desenhar. O RTM não tem um renderizador de grafo dedicado; ele passa pelo fallback vetorial genérico. Em testes, o desenho por traço do `Create`, os rótulos, as pontas de seta e a animação de layout funcionam (veja os exemplos abaixo).

## Graph — não direcionado

### class Graph (renderização pelo fallback vetorial genérico do RTM)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Os vértices são qualquer objeto hashable e as arestas são tuplas `(u, v)` (a ordem não importa em um grafo não direcionado); cada aresta carrega um updater, então as arestas seguem automaticamente quando os vértices se movem.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | obrigatório | lista de nomes de vértices; **pode conter** qualquer valor hashable (números e strings, ambos funcionam); um nome de vértice duplicado levanta `ValueError` |
| `edges` | `Sequence[tuple]` | obrigatório | lista de arestas, cada item `(u, v)`; ordem irrelevante |
| `labels` | `bool \| dict` | `False` | `True` rotula com `MathTex(vertex name)` (**precisa de LaTeX/Typst**); você também pode passar `{vertex: label_mobject}`, que **precisa cobrir todos os vértices** — se faltar um, `LabeledDot` quebra no rótulo ausente (comportamento upstream) |
| `label_fill_color` | `str` | `BLACK` | cor do rótulo, apenas quando `labels=True`; com os vértices `Dot` brancos padrão, `BLACK` continua sendo o mais legível |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | nome do layout / dicionário de coordenadas escrito à mão / função de layout personalizada; veja o guia rápido abaixo |
| `layout_scale` | `float \| tuple` | `2` | as coordenadas do layout automático caem em `[-scale, scale]`; a forma de tupla `(sx, sy)` escala por eixo |
| `layout_config` | `dict \| None` | `None` | argumentos nomeados repassados ao algoritmo de layout; **as chaves precisam ser aceitas por essa função de layout** (`{"seed": ...}` só é consumido por layouts aleatórios como `spring`/`random`; passá-lo para `circular`/`kamada_kawai` levanta `TypeError`) |
| `vertex_type` | `type[Mobject]` | `Dot` | classe do mobject do vértice; trocada automaticamente para `LabeledDot` quando há rótulos |
| `vertex_config` | `dict \| None` | `None` | uso duplo: um dicionário de **parâmetros comuns** (por exemplo, `{"radius": 0.16, "color": YELLOW}`), ou substituição por vértice `{vertex: kwargs}`; os dois podem ser misturados (chaves que são nomes de vértices funcionam como substituições por vértice) |
| `vertex_mobjects` | `dict \| None` | `None` | especifica diretamente qual mobject existente cada vértice usa (maior prioridade) |
| `edge_type` | `type[Mobject]` | `Line` | classe da aresta; **precisa ser uma subclasse de `Line`** (caso contrário o updater quebra); `DoubleArrow` funciona em testes, `CurvedArrow` não é uma subclasse de `Line` e levanta `TypeError` |
| `partitions` | `Sequence[Sequence] \| None` | `None` | vértices das colunas para `layout="partite"`; vértices não listados em nenhuma coluna ganham sua própria coluna mais à direita |
| `root_vertex` | `Hashable \| None` | `None` | vértice raiz para `layout="tree"` |
| `edge_config` | `dict \| None` | `None` | mesmo uso duplo que `vertex_config`: parâmetros comuns de aresta / substituição por aresta `{(u,v): kwargs}` (ambas as direções da chave são aceitas em um grafo não direcionado) |

**Retorna**: uma instância de `Graph` (um `VMobject`, que pode receber `Create`/`add` diretamente).

#### Exemplo: personalizando vertex_config / edge_config por item

`vertex_config` / `edge_config` são ambos dicionários de uso duplo de "parâmetros comuns + substituições por item": chaves comuns se aplicam a todos os vértices/arestas, enquanto entradas com chave de nome de vértice ou de tupla de aresta `(u, v)` substituem apenas aquela.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # resumo de parâmetros em duas linhas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # rótulo surge de baixo com fade
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # cinco vértices
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # seis arestas
            layout="circular", layout_scale=2.4,               # layout circular, ampliado um pouco
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # estilo comum dos vértices
                           3: {"color": RED, "radius": 0.26}}, # vértice 3 substituído individualmente
            edge_config={"stroke_width": 5, "color": BLUE,     # estilo comum das arestas
                         (1, 3): {"stroke_width": 10,          # esta aresta substituída individualmente
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: constrói um grafo em anel de cinco vértices e seis arestas — cada vértice é um ponto amarelo de raio 0.16 (o vértice 3 é substituído por um ponto vermelho maior), cada aresta é uma linha azul de largura 5 (a aresta `(1, 3)` é substituída por uma linha laranja de largura 10). `labels` recebe `{vertex: MathTex(..., font_size=20)}` para pequenos rótulos numéricos pretos personalizados, de modo que os dígitos fiquem claramente dentro dos vértices em vez de encobrir suas arestas; `g.move_to(DOWN * 0.75)` desloca todo o gráfico para baixo, afastando-o das duas linhas do cabeçalho. `Create` desenha o grafo inteiro traço a traço.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> Nota:
>
> - As entradas de "substituição por item" de `vertex_config`/`edge_config` são **substituições completas, não mesclagens** — escrever `{color: RED}` para um vértice significa que o `radius` comum não se aplica mais a ele.
> - O `labels=True` padrão usa dígitos grandes de `MathTex`, que podem cobrir arestas ou colidir com legendas quando os vértices são pequenos; passe `labels={vertex: MathTex(..., font_size=20)}` como no exemplo para rótulos pequenos, mantenha texto preto sobre pontos claros e não defina a cor do rótulo igual à cor do vértice.

### layout — layouts (guia rápido dos 12 valores)

`layout` decide como os vértices são posicionados; a maioria dos valores é o algoritmo de layout de mesmo nome do networkx, e `layout_config` repassa os argumentos nomeados desse algoritmo.

| valor de layout | forma | `layout_config` típico | testado |
| --- | --- | --- | --- |
| `"spring"` (padrão) | Fruchterman-Reingold direcionado por forças, dispersão equilibrada | `{"k":..., "seed":...}` (aceita `seed`) | testado em um exemplo |
| `"circular"` | vértices posicionados uniformemente em um círculo | - (não aceita `seed`) | testado em um exemplo |
| `"partite"` | dividido em colunas verticais conforme `partitions` (comum para camadas de redes neurais) | requer o `partitions` do construtor | testado em um exemplo |
| `"kamada_kawai"` | preserva ao máximo as distâncias do grafo fornecidas | `{"dist": {u:{v:d}}}` | construção testada OK, sem clipe separado |
| `"planar"` | layout planar, mínimo de cruzamentos de arestas (levanta erro em grafos não planares) | - | o mesmo que acima |
| `"random"` | dispersão aleatória | `{"seed": 0}` (aceita `seed`) | o mesmo que acima |
| `"shell"` | camadas concêntricas | `{"nlist": [[...], [...]]}` | o mesmo que acima |
| `"spectral"` | projeção em autovetores do laplaciano do grafo | - | o mesmo que acima |
| `"spiral"` | espiral | - | o mesmo que acima |
| `"tree"` | árvore em camadas | precisa de `root_vertex`, opcional `{"vertex_spacing", "orientation": "down"}` | o mesmo que acima |
| `{vertex: [x,y,z]}` | dicionário de coordenadas escrito à mão | - | o mesmo que acima |
| `callable` | função de layout personalizada, assinatura `(nx_graph, scale=2, **kwargs) -> dict` | passe parâmetros personalizados via `layout_config` | o mesmo que acima |

#### Exemplo: comparando três layouts

O mesmo grafo com apenas `layout` alterado: `"circular"` um anel, `"spring"` direcionado por forças (com `layout_config={"seed": 7}` fixando o resultado aleatório para que ambos os motores correspondam quadro a quadro), `"partite"` dividido em duas colunas conforme `partitions`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # nome do layout: troque para "spring" para a dispersão direcionada por forças; "partite" é mostrado na variante abaixo
    PARTITIONS = None     # colunas para o layout "partite"; deixe None para outros layouts
    CONFIG = {}           # "layout_config": kwargs do algoritmo de layout (por exemplo, semente aleatória do spring)

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # nome do layout atual
        lab.next_to(title, DOWN, buff=0.35)   # posiciona o rótulo logo abaixo do título
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # rótulo surge de baixo com fade
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # vértices: qualquer valor hashable
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # arestas: tuplas (u, v)
            layout=self.LAYOUT,                                        # parâmetro "layout"
            layout_config=self.CONFIG,                                 # parâmetro "layout_config"
            partitions=self.PARTITIONS,                                # parâmetro "partitions"
            labels=True,                                               # parâmetro "labels"
            label_fill_color=BLACK,                                    # parâmetro "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o mesmo grafo de seis vértices e sete arestas, desenhado três vezes com apenas o parâmetro `layout` alterado:

- `"circular"`: os vértices ficam uniformemente em um círculo (a corda 1→4 cruza o centro).
- `"spring"`: dispersão aleatória direcionada por forças (semente 7 fixada para reprodutibilidade).
- `"partite"`: dispõe `[[1,2,3],[4,5,6]]` como colunas esquerda e direita com arestas entre elas.

Os três clipes são concatenados em um vídeo.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> Nota: layouts aleatórios como `"spring"` / `"random"` **precisam ter `seed` fixada em `layout_config`**, caso contrário as coordenadas diferem a cada execução; layouts determinísticos como `"circular"` / `"kamada_kawai"` não aceitam `seed`, e passá-la levanta `TypeError`.

## DiGraph — direcionado

### class DiGraph (renderização pelo fallback vetorial genérico do RTM, updater da ponta de seta funciona)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Grafo direcionado: `(u, v)` significa uma seta de `u` para `v`, e as arestas recebem `add_tip()` automaticamente na construção. Os parâmetros do construtor são idênticos aos de `Graph`, com apenas duas diferenças: as arestas carregam suas próprias pontas (a ordem dos vértices é significativa) e o updater da aresta reposiciona a ponta a cada quadro para evitar deformação.

**Retorna**: uma instância de `DiGraph`.

A única coisa exclusiva do `DiGraph` é `tip_config` dentro de `edge_config`:

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (ponta padrão) | configuração da ponta; as chaves incluem `tip_shape` (classe da forma da ponta), `tip_length` (comprimento), `tip_width` (largura); configurável no nível comum, ou escrita no dicionário de uma aresta específica para substituir por aresta |

#### Exemplo: tamanho da ponta com tip_config

O mesmo grafo direcionado renderizado duas vezes: a ponta padrão versus uma ponta ampliada um nível com `tip_config={"tip_length": 0.3, "tip_width": 0.26}`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # configuração da ponta: None usa o tamanho padrão, {...} amplia a ponta um nível

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # mostra a configuração atual da ponta
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # rótulo surge de baixo com fade
        d = DiGraph(
            [1, 2, 3, 4],                               # vértices
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # arestas direcionadas: u aponta para v
            layout="circular", layout_scale=2.2,        # layout circular
            labels=True,                                # parâmetro "labels"
            label_fill_color=BLACK,                     # parâmetro "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # estilo comum das arestas
                         "tip_config": self.TIP or {}},        # parâmetro "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: um grafo direcionado em anel de quatro vértices; suas cinco arestas direcionadas (incluindo `3→4→1` e a aresta cruzada `1→3`) são todas linhas azul-escuras de largura 5, com as pontas controladas por `tip_config`. Dois segmentos para comparação: o primeiro usa a ponta padrão, o segundo amplia `tip_length`/`tip_width` para 0,3/0,26 para que as pontas fiquem claramente mais grossas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> Nota:
>
> - O updater de aresta do DiGraph faz `pop_tips()` e depois `add_tip()` a cada quadro para reposicionar as pontas — assim as pontas não ficam deformadas quando você move vértices ou muda o layout, que é também o motivo de custar uma camada a mais que o Graph.
> - Para desenhar um "grafo não direcionado com setas duplas", basta usar `Graph(..., edge_type=DoubleArrow)` (`CurvedArrow` não é uma subclasse de `Line` e levanta `TypeError`).

## from_networkx — construindo a partir de um grafo networkx

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

Transforma um grafo networkx existente diretamente em um `Graph`/`DiGraph` (`Graph.from_networkx` gera um grafo não direcionado, `DiGraph.from_networkx` gera um direcionado); os `**kwargs` (`layout`, `labels`, `vertex_config`, …) são exatamente os mesmos do construtor.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | obrigatório | um objeto de grafo networkx existente |
| `**kwargs` | — | — | repassados ao construtor de `Graph`/`DiGraph`; as chaves aceitas correspondem à tabela de parâmetros do construtor |

**Retorna**: determinado pela classe em que é chamado (`Graph.from_networkx` → `Graph`).

#### Exemplo: importando um grafo de roda com from_networkx

`nx.wheel_graph(7)` é o grafo de roda embutido do networkx (centro 0 conectado ao anel externo 1–6); ele é convertido diretamente em um grafo manim e espalhado com um layout spring com semente.

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # resumo dos parâmetros
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # rótulo surge de baixo com fade
        nxg = nx.wheel_graph(7)   # grafo de roda networkx: centro 0 mais anel externo 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # o grafo networkx existente
            layout="spring", layout_config={"seed": 5},          # nome do layout e semente aleatória
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # estilo comum dos vértices
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro constrói um grafo de roda de 7 vértices e 12 arestas com networkx (um ponto central mais um anel externo de seis pontos), depois o converte em um grafo manim em uma etapa com `Graph.from_networkx(...)`: layout spring (semente 5 fixando o resultado), vértices verdes pequenos, pequenos rótulos numéricos pretos para 0–6; `g.move_to(DOWN * 0.65)` desloca todo o grafo para baixo, de modo que os dígitos não fiquem amontoados nos vértices vizinhos nem toquem o cabeçalho. `Create` o desenha traço a traço.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> Nota: `from_networkx` é apenas açúcar sintático; no fim, ele passa pelo construtor `Graph(...)`/`DiGraph(...)` — cada armadilha da tabela de parâmetros do construtor (semente do layout, o dicionário de labels precisando de cobertura completa etc.) se aplica a ele da mesma forma.

---

Veja também: [Edição e Layout de Grafo](01b-Edição-de-grafos-e-transformações-de-layout.md) · [Campos Vetoriais e Linhas de Corrente](02-Campos-vetoriais-ArrowVectorField-e-VectorField.md) · [StreamLines](02b-StreamLines.md)
