# Poliedros: a família Polyhedron e envoltórias convexas

Todos os poliedros são subclasses de `Polyhedron` (`VGroup`): internamente, `.faces` são os polígonos das faces, além de um `.graph` cujos vértices são `Dot3D`; os dois são ligados por um updater — arraste `polyhedron.graph[v]` e o sólido inteiro se deforma com ele.

Esta página aborda o poliedro personalizado `Polyhedron`, os quatro sólidos platônicos `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron` e a envoltória convexa automática `ConvexHull3D`.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

Um poliedro convexo definido por uma "tabela de coordenadas de vértices + tabela de índices de faces" (a ideia por trás dos arquivos OFF): os vértices de cada face são fechados automaticamente do primeiro ao último, na ordem da lista.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | obrigatório | lista de coordenadas dos vértices; o índice é o número do vértice |
| `faces_list` | `list[list[int]]` | obrigatório | quais índices de vértices compõem cada face |
| `faces_config` | `dict` | `{}` | parâmetros de construção para os `Polygon` das faces; `{"fill_opacity": 0.5, "shade_in_3d": True}` é injetado por padrão |
| `graph_config` | `dict` | `{}` | parâmetros de construção para o `Graph` de vértices; `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` é injetado por padrão |

> **Retorna**: nada (constrói uma instância). Você pode acessar `.faces` (um `VGroup` de faces) e `.graph` (um `Graph`) diretamente, além de `.layout` e `.edges`.

#### Exemplo: variações de `Polyhedron`

Uma pirâmide de base quadrada com 5 vértices escrita manualmente (4 faces laterais + 1 base); a 3ª face lateral é colorida de amarelo e o ápice de vermelho; em seguida, `graph[4].animate` arrasta o ápice — o updater carrega a deformação do sólido inteiro.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # ligação de segurança: animate é reproduzido diretamente por win.play (somente métodos de cena como move_camera realmente chamam self.play)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 vértices da base + 1 ápice
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 faces laterais + 1 base
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # config da face: azul translúcido
        )
        pyramid.shift(LEFT * 2)   # desloca tudo para a esquerda para abrir espaço para a deformação
        pyramid.faces[2].set_color(YELLOW)   # recolore a 3ª face (uma face lateral)
        pyramid.graph[4].set_color(RED)   # colore o vértice do ápice
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # confirma a estrutura no console
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver a face e o vértice coloridos
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # arrasta o ápice: o updater deforma o sólido inteiro
        win.play(Wait(1.6))   # pausa de 1.6 s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro constrói uma pirâmide de base quadrada azul translúcida a partir das tabelas de vértices e faces e a desloca para a esquerda para abrir espaço para a deformação; colore `faces[2]` de amarelo e `graph[4]` (o ápice) de vermelho e imprime as contagens de faces/vértices para confirmar a estrutura. Depois que a vista oblíqua pausa por 1.5 s, `graph[4].animate.shift(...)` arrasta o ápice para baixo e para a direita por 1.7 s — como as faces seguem os vértices por meio do updater, a pirâmide inteira desaba em tempo real, virando um cone oblíquo.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> Nota:
>
> - **Testado em 2026-10-17**: uma animação `.animate` como `graph[4].animate.shift(...)` é construída por `_AnimationBuilder` e reproduzida diretamente com `win.play(builder)`; ela **não** chama de volta `self.play` — o `self.play = win.play` na primeira linha é uma ligação de segurança (o que realmente chama `self.play` é um método de cena como `move_camera`, que este exemplo não usa).
> - Os índices em `faces_list` se referem à ordem de `vertex_coords`; se errar, você obtém faces quebradas autointersectantes.
> - `fill_color` passa por `faces_config` (um parâmetro de `Polygon`), não pela armadilha de `set_color` de uma Surface.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

Os quatro sólidos platônicos (4 / 8 / 20 / 12 faces), todos presets de `Polyhedron`; eles também suportam acesso a `.graph` / `.faces` e deformação por vértices.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | comprimento da aresta |
| `**kwargs` | `Any` | — | repassados para `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Exemplo: os quatro sólidos platônicos

Tetrahedron / Octahedron / Icosahedron / Dodecahedron em fila, com um vértice do octaedro colorido de vermelho e uma face de amarelo, orbitando 90° para mostrar as quatro formas.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        solids = VGroup(
            Tetrahedron(edge_length=1),      # tetraedro de 4 faces
            Octahedron(edge_length=1),       # octaedro de 8 faces
            Icosahedron(edge_length=0.9),    # icosaedro de 20 faces
            Dodecahedron(edge_length=0.7),   # dodecaedro de 12 faces
        ).arrange(RIGHT, buff=1.2)   # organiza da esquerda para a direita em uma linha
        solids.to_edge(DOWN, buff=1.4)   # abaixa um pouco para abrir espaço para o título
        octa = solids[1]   # pega o octaedro para demonstrar o acesso a atributos
        octa.graph[0].set_color(RED)   # colore um vértice (graph é o Graph de vértices)
        octa.faces[2].set_color(YELLOW)   # colore uma face (faces é o VGroup de faces)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver os quatro sólidos
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: ele dispõe os quatro sólidos platônicos em fila ao longo da parte inferior do quadro, com comprimento de aresta decrescente, e adiciona um rótulo na base; em seguida, pega o segundo (o octaedro) para demonstrar o acesso à estrutura — `graph[0]` é colorido de vermelho e `faces[2]` de amarelo. Depois que a vista oblíqua pausa por 1.5 s, ele orbita 90°, mostrando a forma quase esférica do icosaedro e a mudança de sombreamento das grandes faces pentagonais do dodecaedro conforme ele gira.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> Nota: com o mesmo `edge_length`, os quatro sólidos diferem muito em tamanho visual (contagens de vértices diferentes), então o exemplo o diminui para mantê-los equilibrados. `graph` é um `Graph` e `faces` é um `VGroup`, acessados por índice inteiro; os vértices usam `Dot3D` por padrão e as arestas não têm contorno por padrão (`stroke_opacity: 0`), então a coloração só aparece nos pontos e nas faces.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

Dado um conjunto de pontos 3D, calcula automaticamente a envoltória convexa como um `Polyhedron` (vértices + faces + arestas todos calculados), para visualizar a "forma delimitada por pontos dispersos".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*points` | `Point3D` | obrigatório | os pontos que participam da envoltória (argumentos posicionais, não uma lista) |
| `tolerance` | `float` | `1e-5` | tolerância numérica do quickhull |
| `**kwargs` | `Any` | — | repassados para `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Exemplo: `ConvexHull3D` calcula uma envoltória convexa

6 pontos dispersos (marcados com pequenas esferas vermelhas), automaticamente envolvidos por uma envoltória convexa verde translúcida, orbitando 90° para mostrar a envoltória.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 pontos 3D
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # calcula automaticamente a envoltória convexa como um poliedro
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # marca os pontos originais com pequenas esferas vermelhas
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver a envoltória
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: ele espalha 6 pontos no espaço e os marca com pequenas esferas vermelhas; `ConvexHull3D(*pts)` calcula em uma etapa a envoltória que contém todos eles (verde translúcida, com os pontos vermelhos internos visíveis), além de um rótulo na base. Depois que a vista oblíqua pausa por 1.5 s, ele orbita 90°, e pela lateral você pode ver a envoltória "abraçar" os pontos mais externos e se projetar para fora, enquanto os pontos internos ficam envolvidos atrás das faces translúcidas.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> Nota:
>
> - `ConvexHull3D` aceita argumentos posicionais (`ConvexHull3D(*pts)`); não passe uma única lista.
> - Com menos de 4 pontos, ou com todos os pontos coplanares, não é possível calcular uma envoltória sólida e ela degenera; mantenha `tolerance` no valor padrão, a menos que o conjunto de pontos seja numericamente mal condicionado.

---

Veja também: [Superfícies](02-Superfícies-3D-Surface-Sphere-Torus.md) · [Utilitários 3D](04-Funções-utilitárias-3D-three_d_utils.md)
