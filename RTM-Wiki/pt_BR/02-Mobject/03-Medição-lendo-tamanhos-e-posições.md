# Medição: lendo tamanhos e posições

Ler os tamanhos da caixa delimitadora e as coordenadas dos diversos pontos críticos — a base do posicionamento, do alinhamento e da escrita de updaters. Todas são consultas somente leitura (exceto as três propriedades como `width`), e não alteram o estado do objeto.

## Parâmetros

### width / height / depth (propriedades, leitura/escrita)

```python
mob.width / mob.height / mob.depth -> float
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (leitura) | `float` | — | retorna a largura / altura / profundidade da caixa delimitadora; `depth` é `0` para um objeto plano |
| (atribuição) | `float` | — | a atribuição equivale a `scale_to_fit_width(...)` etc. — uma escala **uniforme** para o tamanho alvo; a instrução não retorna nada |

> **Retorna**: a leitura retorna um `float`. Para "a largura se torna x sem distorção", use `stretch_to_fit_width` (veja [04b-Escalonamento-Rotação-e-Estiramento-Avançado](04b-Escalonamento-Rotação-e-Alongamento-Avançado.md)).

#### Exemplo: leitura e atribuição

Um retângulo 4×2: primeiro os três tamanhos são impressos, depois `width` recebe 2.0 (a altura escala uniformemente para 1.0), e então `height` recebe 3.0 (a largura escala uniformemente para 6.0).

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # um retângulo 4×2
        self.add(rect)   # adiciona-o à cena
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=1.2)   # atribuir "width" = uma escala uniforme
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: a altura também escala uniformemente
        win.play(rect.animate.set(height=3.0), run_time=1.2)   # atribuir "height": escala uniforme para cima
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: um retângulo 4×2 entra na tela, imprimindo primeiro `width=4.0 height=2.0 depth=0.0`; executar `set(width=2.0)` faz a largura virar 2 — note que a altura escala **uniformemente** para 1.0, então a proporção não muda; depois, executar `set(height=3.0)` faz a largura crescer para 6.0 junto. As duas linhas do console são a evidência de que "atribuição é uma escala uniforme".

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> Nota: atribuir uma propriedade é uma escala **uniforme** (por baixo, passa por `scale_to_fit_*`); para alargar apenas, sem mudar a altura, use `stretch_to_fit_width` ou `stretch`. As leituras sempre dão o tamanho da caixa delimitadora — `Text` também mede o espaço do espaçamento entre linhas, então tome cuidado ao fazer um layout justo.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right same shape
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (todos não recebem argumentos) | — | — | — |

> **Retorna**: `np.ndarray`, shape `(3,)`. As coordenadas do centro da caixa delimitadora e dos quatro pontos médios das bordas, respectivamente; combine com `next_to(..., UP, buff=0)` para um encaixe rente.

#### Exemplo: marcando o centro e os quatro pontos médios das bordas

Um quadrado de 2,4 por 2,4; cinco pontos vermelhos marcam `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`, e as coordenadas também são impressas.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # um quadrado de 2,4 por 2,4
        self.add(sq)   # adiciona-o à cena
        marks = VGroup()   # marcadores de pontos críticos
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # o centro e os quatro pontos médios das bordas
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # coloca um ponto vermelho no ponto crítico
            print(name, "=", p.round(2))   # imprime a coordenada para verificar
        self.add(marks)   # adiciona os marcadores à cena
        win.play(FadeIn(marks), run_time=1.0)   # aparece com fade os cinco pontos vermelhos
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: um ponto vermelho é colocado em cada um dos cinco pontos críticos do quadrado de 2,4 por 2,4 — o meio, o ponto médio da borda superior, o da borda inferior, o da borda esquerda e o da borda direita —, então fica evidente à primeira vista qual posição cada método retorna; o console também imprime as coordenadas (por exemplo, `top = [0. 1.2 0.]`), confirmando o quadro.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> Nota: estes são os pontos médios das bordas da **caixa delimitadora**, não pontos do contorno da forma — para um círculo, `get_top()` é o ponto de tangência no topo absoluto, o que é adequado, mas para uma linha inclinada `get_left()` é o ponto médio esquerdo da caixa, e não o endpoint esquerdo da linha (use `get_start` / `get_end` para endpoints, veja [11b-APIs-Diversas](11b-O-restante-da-API-de-baixa-frequência-mas-público.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z same shape
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `direction` | vector | `ORIGIN` (obrigatório para `get_corner` etc.) | os **sinais** dos componentes selecionam o ponto crítico (um componente zero assume o valor do meio), por exemplo `UR` = canto superior direito, `DOWN` = ponto médio da borda inferior |
| `dim` | `int` | — | **somente** `0`=x, `1`=y, `2`=z (apenas `get_coord`) |

> **Retorna**: `get_x` / `get_y` / `get_z` / `get_coord` retornam `float`; os três últimos retornam `np.ndarray`. `get_corner` / `get_edge_center` são aliases semânticos de `get_critical_point` (mesma implementação); `get_coord` é a versão geral de `get_x` / `get_y` / `get_z`. As leituras de componente único, como `get_x()`, são as mais comuns ao escrever updaters.

#### Exemplo: lendo coordenadas individuais e pontos de canto

Um quadrado movido 1.5 para a direita: ele imprime `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord`, depois coloca pontos vermelhos em `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)`.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # um quadrado movido 1.5 para a direita
        self.add(sq)   # adiciona-o à cena
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # o x do canto UR
        marks = VGroup()   # marcadores de pontos críticos
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # canto / ponto médio da borda / ponto crítico geral
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # coloca um ponto vermelho no ponto crítico
            print(name, "=", p.round(2))   # imprime a coordenada para verificar
        self.add(marks)   # adiciona os marcadores à cena
        win.play(FadeIn(marks), run_time=1.0)   # aparece com fade os pontos vermelhos
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: um quadrado de lado 2 é movido 1.5 para a direita, então seu centro fica em x=1.5 e sua borda esquerda em x=0.5 — `get_x()` sem argumento lê o centro, `get_x(direction=LEFT)` lê a borda esquerda, exatamente a versão de leitura de `set_x(..., direction=...)`. Depois, três pontos vermelhos caem sobre o canto superior direito, o ponto médio da borda inferior e o ponto médio da borda esquerda, com `get_corner` / `get_edge_center` / `get_critical_point` cada um em seu lugar; `get_coord(0, UR)` equivale a `get_x(UR)`, impresso para verificar.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> Nota: `direction` considera apenas o sinal, não a magnitude; `UR` e `UP + RIGHT` são a mesma coisa; `get_critical_point` é a versão geral subjacente, e `get_corner` / `get_edge_center` são apenas aliases fáceis de lembrar, sem diferença de desempenho. `get_z` é sempre 0 para objetos planos e só é útil em uma cena 3D.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `dim` | `int` | — | **somente** `0` largura, `1` altura, `2` profundidade |

> **Retorna**: `length_over_dim` retorna o comprimento ao longo dessa dimensão (a implementação subjacente de `width` / `height`), e `0` para um objeto vazio; `get_all_points` retorna um array de shape `(N, 3)` — os vértices de self e de **todos os descendentes** concatenados em profundidade, possivelmente com duplicatas.

#### Exemplo: comprimentos por dimensão e a nuvem de pontos

Um círculo de raio 1.2: ele imprime os três comprimentos por dimensão (2.4 / 2.4 / 0.0), depois coloca um ponto vermelho de raio `0.07` em cada um dos 32 vértices de `get_all_points()` (cerca de 19 px de diâmetro em 1080p, grande o bastante para ser visto) — a distribuição dos pontos de controle de Bézier fica evidente.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        circ = Circle(radius=1.2, color=YELLOW)   # um círculo de raio 1.2
        self.add(circ)   # adiciona-o à cena
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # todos os vértices de self e de cada descendente
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.07).move_to(p) for p in pts])   # um pequeno ponto vermelho em cada vértice
        self.add(cloud)   # adiciona a nuvem de pontos à cena
        cap = VGroup(
            Text("length_over_dim = 2.40 / 2.40 / 0 (width / height / depth)", font_size=24, color=GREY_B),
            Text("red dots = get_all_points() Bézier control points; handles lie off the circle", font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).to_edge(DOWN)   #spell out the measured values and why the red dots miss the circle
        self.add(cap)
        win.play(FadeIn(cloud), FadeIn(cap), run_time=1.2)   #fade in the point cloud: Bézier control points
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: para um círculo de raio 1.2, `length_over_dim` nas três dimensões é largura 2.4, altura 2.4, profundidade 0.0 (um objeto plano); `get_all_points()` extrai todos os 32 pontos de controle de Bézier do círculo (shape `(32, 3)`), e um ponto vermelho de raio 0.07 é colocado em cada um — na tela, dá para ver as âncoras caírem sobre o círculo enquanto os handles ficam um pouco fora dele, que é o que "vértices" realmente significa.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> Nota: `get_all_points` concatena os vértices de **toda a árvore da família** (incluindo os filhos), então N cresce bastante quando os objetos estão profundamente aninhados; se você só quer medir tamanho, use `width` / `length_over_dim` em vez de calcular uma caixa delimitadora a partir do array. Pontos de controle ≠ pontos no contorno; para obter uma posição em uma curva, use `point_from_proportion` (veja [11b-APIs-Diversas](11b-O-restante-da-API-de-baixa-frequência-mas-público.md)).

### Centro de massa, a família de pontos de fronteira e estatísticas de baixo nível

```python
def get_center_of_mass() -> Point3D   # vertex mean
def get_midpoint() -> Point3D          # point at path 50%
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # OUT / IN face center in 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `direction` | vector | — | apenas `get_boundary_point`: o vértice mais distante ao longo da direção |
| `array_attr` | `str` | — | string de nome de atributo, por exemplo `"points"`, concatenando esse array por toda a árvore da família |
| `points` | point array ou `None` | `None` | o conjunto de pontos a usar; `None` usa os próprios pontos |
| `dim` | `int` | `0` | dimensão |
| `key` | `int` | `0` | `1` máx., `-1` mín., `0` mediana |
| `reduce_func` | callable | — | função de redução, por exemplo `max` |

> **Retorna**: os primeiros retornam `np.ndarray` (`get_midpoint` equivale a `point_from_proportion(0.5)`); `get_points_defining_boundary` usa por padrão o mesmo que `get_all_points` na classe base, enquanto a família `VMobject` considera apenas pontos de amostragem do contorno (um círculo mede 16 contra 32 no total); `get_extremum_along_dim` / `reduce_across_dimension` retornam `float` (`None` para um objeto vazio). **A maioria dos usuários nunca precisa chamar estes diretamente** (`get_top` / `length_over_dim` já os envolvem).

#### Exemplo: centro de massa, pontos de fronteira e estatísticas

Um círculo de raio 1.4: cinco pontos vermelhos marcam a média dos vértices, o ponto médio do caminho, o ponto mais distante na direção UR, o zênite e o ponto de referência de ordenação; depois os valores de `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary` são impressos no console.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        c = Circle(radius=1.4, color=BLUE)   # um círculo de raio 1.4
        self.add(c)   # adiciona-o à cena
        marks = VGroup()   # marcadores de pontos críticos
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # centro de massa e a família de pontos de fronteira (o zênite de um objeto plano cai no centro)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # coloca um ponto vermelho no ponto crítico
            print(name, "=", p.round(2))   # imprime a coordenada para verificar
        self.add(marks)   # adiciona os marcadores à cena
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # x mais à direita / mais à esquerda
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # reduz max sobre x
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # concatenação dos vértices da família
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # pontos de amostragem do contorno
        win.play(FadeIn(marks), run_time=1.0)   # aparece com fade os pontos vermelhos
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: cinco pontos vermelhos são colocados em um círculo de raio 1.4 — `get_center_of_mass` (a média dos vértices, caindo no centro do círculo), `get_midpoint` (o ponto em 50% do caminho, caindo na **circunferência**, diferente do anterior!), `get_boundary_point(UR)` (o vértice mais distante na direção UR), `get_zenith` (um objeto plano não tem espessura em z, então cai no centro) e `get_z_index_reference_point` (o ponto de referência de ordenação, também o centro). O console então imprime quatro estatísticas de baixo nível: o x mais à direita/mais à esquerda, o máximo reduzido sobre x, o shape da concatenação da família do array `points` (32, 3) e o shape dos pontos de amostragem do contorno (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> Nota:
>
> - `get_center_of_mass` é a **média dos vértices** e `get_midpoint` é o **ponto médio do caminho**; para um círculo, um fica no centro e o outro na circunferência, então não os confunda.
> - `get_zenith` / `get_nadir` só fazem sentido para objetos 3D.
> - `get_extremum_along_dim` / `reduce_across_dimension` são o que sustenta métodos como `get_top`; eles retornam `None` em vez de 0 para um objeto vazio, então proteja-se contra vazios antes de usá-los em aritmética.

---

Veja também: [Posicionamento](02-Posicionamento.md) · [Updaters](08-Updaters-métodos-em-Mobject.md)
