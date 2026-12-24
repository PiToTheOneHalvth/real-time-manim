# Utilitários de vetores e geometria (1): space_ops

`utils/space_ops.py` fornece utilitários de geometria para rotação de vetores, ângulos, normalização, centroides, interconversão com números complexos e muito mais; tudo disponível via `from manim import ...`. O RTM reutiliza diretamente a implementação do manim, com computação numpy idêntica bit a bit.

Os três exemplos desta página demonstram a rotação de um vetor em torno de um eixo, ângulo e centroide, e a área por shoelace com vértices de polígono regular; todos foram renderizados no RTM. As demais funções estão na tabela rápida na segunda metade da página.

## Armadilhas de nomenclatura (leia isto primeiro)

O código-fonte **não** possui os nomes a seguir, comuns em outros forks/tutoriais do Manim — não os chame diretamente:

| Pode aparecer em tutoriais | Forma correta nesta versão (0.21.0) |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | combine você mesmo: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` é um método de `Line` 2D |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — rotacionar um vetor em torno de um eixo

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

Rotaciona um vetor por `angle` radianos em torno de `axis`, retornando um novo vetor (o original permanece inalterado); é a ferramenta mais comum para "calcular uma nova posição por ângulo", por exemplo `rotate_vector(RIGHT, TAU/8)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | obrigatório | vetor a rotacionar (2D preenche automaticamente z=0; >3 dimensões gera `ValueError`) |
| `angle` | `float` | obrigatório | ângulo de rotação (radianos, sentido anti-horário positivo) |
| `axis` | `Vector3DLike` | `OUT` | eixo de rotação |

> **Retorna**: `Vector3D` (`np.ndarray`).

#### Exemplo: o mesmo vetor rotacionado em 45° e 90°

Partindo de `RIGHT`, uma seta cinza é desenhada; `rotate_vector(RIGHT, PI / 4)` produz uma seta amarela de 45° e `rotate_vector(RIGHT, PI / 2)` uma seta verde de 90° (terminando exatamente em `UP`), com dois arcos marcando os ângulos rotacionados.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #origem do sistema de coordenadas
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #vetor base: o próprio RIGHT
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #desenha a seta base primeiro

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #rotaciona 45° no sentido anti-horário em torno do eixo padrão OUT
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #arco de 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #o resultado da rotação de 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #rotaciona 90°: RIGHT se torna exatamente UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #arco de 0 → 90° (uma varredura maior)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #o resultado da rotação de 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #nota inferior: o vetor original permanece inalterado
        win.play(FadeIn(note), run_time=0.8)   #a nota aparece com fade
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: a seta cinza de `RIGHT` é o vetor não rotacionado, a amarela é o resultado de 45° e a verde o resultado de 90° (`RIGHT` rotacionado em 90° se torna exatamente `UP`, apontando para cima). Os dois arcos têm raios diferentes e não se sobrepõem, deixando claro que `angle` é medido no sentido anti-horário em torno do eixo `OUT` normal à tela; após a rotação, o `RIGHT` original permanece intocado — a função retorna um **novo** vetor.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> Nota:
>
> - `angle` é em **radianos**, não graus (`45°` é `PI / 4` ou `45 * DEGREES`).
> - Para rotacionar "em torno de qualquer eixo", passe o terceiro argumento `axis`; em 3D você usará com mais frequência `X_AXIS` / `Y_AXIS`.
> - Para a forma matricial, use `rotation_matrix(angle, axis)`.

## Ângulo, ângulo polar e centro: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| Assinatura | Significado |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | ângulo entre dois vetores, **sempre em `[0, π]`** (fórmula de meio ângulo com arctan2, numericamente estável) |
| `angle_of_vector(vector) -> float` | ângulo polar do vetor projetado no plano xy (`atan2`, `(-π, π]`); também aceita um conjunto de pontos `(2, n)` e retorna um array de ângulos por ponto |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | média aritmética dos pontos (centroide com pesos iguais) |
| `midpoint(point1, point2)` | ponto médio de dois pontos (açúcar sintático para `center_of_mass([p1, p2])`) |

#### Exemplo: ângulo entre dois vetores e o centroide de um quadrilátero irregular

À direita, dois vetores vermelho e azul são desenhados e `angle_between_vectors` mede o ângulo entre eles, marcado com um arco (o valor é mostrado ao lado); no canto inferior esquerdo, quatro pontos são unidos em ordem formando um quadrilátero irregular, `center_of_mass` posiciona um ponto de centroide dourado, e o `midpoint` da aresta inferior posiciona um ponto médio verde.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        a = Vector([2.6, 0.9, 0], color=RED)   #vetor 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #vetor 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #ângulo entre os dois vetores, sempre em [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #seus ângulos polares, usados para posicionar o arco
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #arco entre as duas setas
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #valor do ângulo
        win.play(Create(a), FadeIn(la), run_time=1.0)   #desenha v1 primeiro
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #depois desenha v2
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #mede o ângulo

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #quatro pontos inferiores esquerdos (um quadrilátero irregular)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #une os pontos em ordem formando um quadrilátero
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #quatro vértices
        com = center_of_mass(pts)   #centroide = média aritmética dos pontos
        star = Dot(com, radius=0.12, color=GOLD)   #ponto do centroide
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #ponto médio da aresta inferior
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #o quadrilátero irregular
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #marcador do centroide
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #marcador do ponto médio
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #nota inferior aparece com fade
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: depois que os dois vetores à direita são desenhados, `angle_between_vectors` fornece um valor em radianos (`0.808 rad` na tela, com o rótulo movido para o espaço entre os vetores, de modo que não cobre mais o arco, o vetor `v1` nem os rótulos), e os ângulos inicial e final do arco são posicionados usando `angle_of_vector` para medir o ângulo polar de cada vetor — o ângulo pode ser no máximo `[0, π]`, então a ordem não importa. Os quatro pontos vermelhos no canto inferior esquerdo se unem em um quadrilátero irregular; o `center_of_mass` dourado cai no "centro de gravidade" (a média aritmética dos quatro pontos, com o rótulo no espaço à esquerda do quadrilátero) e o `midpoint` verde fica exatamente no meio da aresta inferior (rótulo movido para fora, abaixo da forma) — o centroide funciona também para formas irregulares.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> Nota:
>
> - Essas funções recebem todas **arrays numpy** — para um mobject como `Vector`, chame `.get_end()` primeiro para obter as coordenadas.
> - `angle_of_vector` considera apenas o plano xy (a componente z é ignorada); para um ângulo 3D use sempre `angle_between_vectors`.

## Polígonos: `regular_vertices` / `shoelace` / `shoelace_direction`

| Assinatura | Significado |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | gera `n` vértices uniformemente espaçados em um círculo de raio `radius`, retornando `(array de vértices, ângulo inicial)`; quando `start_angle=None`, `n` par começa em 0 e `n` ímpar em 90° |
| `shoelace(x_y) -> float` | fórmula shoelace para a área **com sinal**; deve receber `np.array`, e a implementação é `np.trapezoid(y, x)` — ela **não adiciona automaticamente a aresta de fechamento**, então, para um polígono fechado, acrescente o primeiro ponto novamente você mesmo |
| `shoelace_direction(x_y) -> str` | se o sentido de enrolamento é `"CW"` ou `"CCW"` (convenção upstream: área positiva → `"CW"`) |

#### Exemplo: a área de um pentágono regular e de um quadrado em sentido horário

À esquerda, `regular_vertices(5, radius=1.4, start_angle=PI / 2)` obtém os vértices do pentágono e os une; após fechar o laço manualmente, `shoelace` fornece a área com sinal (`-4.660` mostrado) e `shoelace_direction` fornece `CCW`. À direita, um quadrado ordenado no sentido horário "inferior esquerdo → superior esquerdo → superior direito → inferior direito" produz `4.0` e `CW` da mesma forma — inverta a ordem dos vértices e o sinal da área inverte junto.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #vértices de um pentágono regular de raio 1,4 + ângulo inicial
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #metade esquerda: pentágono regular
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #pontos nos cinco vértices
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #título da figura esquerda
        area = shoelace(np.array(list(verts) + [verts[0]]))   #fórmula shoelace: área com sinal (passe np.array, acrescente o primeiro ponto para fechar)
        dire = shoelace_direction(np.array(verts))   #direção de enrolamento: "CW" ou "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #valor da área
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #direção
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #o pentágono inteiro aparece
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #as linhas de área e direção

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #metade direita: um quadrado ordenado no sentido horário
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(inferior esquerdo → superior esquerdo → superior direito → inferior direito)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #título da figura direita
        sarea = shoelace(np.array(sq + [sq[0]]))   #ordem horária + primeiro ponto fechado → área com sinal positiva
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #o quadrado em sentido horário
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #sua área e direção
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #nota inferior: deve ser fechado, deve ser np.array
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: à esquerda, `regular_vertices` gera os cinco vértices do pentágono; após uni-los, acrescentar o primeiro ponto novamente permite que `shoelace` calcule a área completa (`-4.660`, exatamente o negativo de `½·n·r²·sin(2π/n)`). À direita, o quadrado recebe deliberadamente seus vértices em ordem horária, então a área se torna o valor positivo `4.0` e `shoelace_direction` é marcado como `CW`. Juntos, os dois exemplos dão a conclusão: o **valor absoluto** da área é o tamanho do polígono e o **sinal** é decidido pelo sentido de enrolamento. As linhas de área/direção das duas colunas estão alinhadas a uma base comum mais abaixo, e a nota inferior fica dentro de uma margem segura, de modo que as duas linhas de `shoelace_direction` e a nota não se sobrepõem mais.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> Nota: as duas armadilhas são mostradas no exemplo.
>
> - Passar uma `list` comum do Python para `shoelace` gera `TypeError` (deve ser `np.array`), e ela **não fecha automaticamente** (o primeiro ponto deve ser acrescentado ao final manualmente, caso contrário a contribuição da última aresta fica faltando).
> - `shoelace_direction` considera apenas o sinal, então não importa se o ponto de fechamento é passado.

## Outras funções de `space_ops` (tabela rápida)

Incluindo matrizes de rotação, alinhamento ao eixo Z, interconversão com números complexos e ferramentas de baixa frequência (parâmetros e padrões estão incorporados nas assinaturas e descrições):

| Assinatura | Significado |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | matriz de rotação 3×3 em torno de qualquer eixo (usa `Rotation.from_rotvec` do scipy); `homogeneous=True` retorna uma forma homogênea 4×4, `axis` é normalizado primeiro |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | retorna uma matriz SO(3) `M` com `M @ [0,0,1] = normalize(vector)`; orienta faces/círculos/cones "padrão Z" para qualquer lugar, usado dentro de `Cube.generate_points` para posicionar suas 6 faces |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | normaliza para um vetor unitário; para um vetor zero retorna `fall_back` (padrão todo zero) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | rotaciona `start_vect` por `TAU/n` a cada vez para `n` direções uniformemente espaçadas (padrão 4 = cima, direita, baixo, esquerda) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | número complexo → ponto 3D: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | ponto 3D → complexo (apenas as duas primeiras componentes) |
| `complex_func_to_R3_func(complex_func) -> Callable` | envolve uma função complexa em uma função 3D diretamente alimentável para `ParametricFunction`/`Surface` (útil para plotar `e^z`, `z²`) |
| `norm_squared(v) -> float` | comprimento do vetor ao quadrado (sem raiz quadrada) |
| `cross(v1, v2) -> Vector3D` | produto vetorial 3D (`np.cross` escrito à mão) |
| `rotation_about_z(angle) -> np.ndarray` | matriz de rotação 3×3 em torno de Z |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | transposta (rotação inversa) de uma matriz de rotação |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | quaternion → matriz de rotação |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | quaternion → matriz de rotação transposta |
| `normalize_along_axis(array, axis) -> np.ndarray` | normalização no lugar ao longo de um eixo dado |
| `quaternion_mult(*quats)` | produto de Hamilton de quaternions; sem argumentos retorna a identidade `[1,0,0,0]` |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | ângulo + eixo → quaternion |
| `angle_axis_from_quaternion(quaternion)` | quaternion → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | conjugado do quaternion (nega a parte imaginária) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | normal unitária do plano de dois vetores; `DOWN` quando degenerado |
| `line_intersection(line1, line2) -> np.ndarray` | interseção de duas retas do **plano xy** (cada uma definida por dois pontos); retas paralelas ou uma componente z geram erro |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | pontos mais próximos de duas retas (ou raios) no espaço; suporta arrays em lote |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | os dois pontos extremos da mediatriz de uma reta definida por dois pontos (a normal pode ser especificada) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` azimute, `phi` polar) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | número de enrolamento de um polígono em torno da origem (1 = contém a origem) |
| `cross2d(a, b)` | produto vetorial/determinante 2D; suporta lotes `(n,2)` |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | gera uma matriz 0/1 em faixa (1 perto da diagonal) |
| `earclip_triangulation(verts, ring_ends) -> list` | índices de triangulação por corte de orelhas para polígonos com furos (algoritmo interno, para preenchimentos/malhas) |

Não demonstradas: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / a família de quaternions / `normalize` / `norm_squared` / `cross` / `cross2d` e outras funções puramente numpy de matrizes — sua saída são números ou arrays, correspondendo bit a bit ao exemplo de rotação e à tabela trigonométrica, sem visual independente.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — visualmente idêntico a "duas retas, um ponto de interseção", com valores lidos diretamente das coordenadas.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — trocas de sistema de coordenadas; visualmente equivalente a "o ponto permanece no lugar".

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — algoritmos internos ou ferramentas de baixa frequência sem semântica visual independente.

---

Veja também: [Utilitários de Caminhos e Sequências](04b-Caminhos-de-transformação-e-utilitários-de-sequência-paths-simple_functions-iterables.md) | [Direções e Constantes](03-Direções-e-constantes-matemáticas.md)
