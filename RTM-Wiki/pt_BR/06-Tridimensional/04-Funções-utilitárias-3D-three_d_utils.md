# Funções utilitárias 3D (three_d_utils)

`mobject/three_d/three_d_utils.py` é um conjunto de funções utilitárias em nível de módulo que extraem as coordenadas do canto inicial/final de um `VMobject`, seus pontos inicial/final de gradiente e a normal unitária em qualquer âncora; todas são importáveis diretamente via `from manim import ...`.

Essas funções só fazem sentido para uma **única face 3D** (um único `VMobject`): passar uma casca `VGroup` como `Cube` ou `Sphere` degenera (os cantos caem para `ORIGIN`, as normais para `UP`), então pegue primeiro uma sub-face como `cube[i]` e depois consulte-a.

## Cantos inicial/final e pontos inicial/final do gradiente

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

Quatro funções de consulta de canto/ponto final: as coordenadas do canto inicial (`points` com índice sempre 0) e do canto final (índice `((len(points)-1)//6)*3`), esse próprio índice, e os pontos inicial/final do gradiente (que são iguais aos cantos inicial/final, para gradientes de `set_stroke`/`set_fill`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | obrigatório | a face vetorial 3D a consultar (uma única face, não uma casca `VGroup`) |

> **Retorna**: as funções que retornam coordenadas devolvem `Point3D` (`np.ndarray`); `get_3d_vmob_end_corner_index` retorna um índice `int`; para um `vmob` vazio as funções de canto retornam `ORIGIN`. Há também `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`, que sempre retorna 0 — veja "Não demonstrado" ao final da página.

#### Exemplo: cantos inicial/final e marcadores de normal

Pega uma face de um cubo translúcido, marca seu canto inicial (esfera vermelha) e canto final (esfera amarela), e imprime no console os pontos finais do gradiente e as normais inicial/final.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # cubo translúcido
        face = cube[0]   # pega uma face (um único VMobject; essas funções só fazem sentido para ela)
        p0 = get_3d_vmob_start_corner(face)   # coordenadas do canto inicial (o índice é sempre 0)
        p1 = get_3d_vmob_end_corner(face)   # coordenadas do canto final
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # pontos inicial/final do gradiente = cantos inicial/final
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # normal unitária no canto inicial
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # normal unitária no canto final
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # imprime os resultados da consulta no console
        print("gradient:", g0, g1)   # os pontos inicial/final do gradiente são apenas os cantos inicial/final
        print("normals:", n0, n1)   # normais unitárias nos cantos inicial/final
        d0 = Dot3D(p0, radius=0.09, color=RED)   # esfera vermelha marca o canto inicial
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # esfera amarela marca o canto final
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # seta de normal no canto inicial
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # seta de normal no canto final
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver os marcadores
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele constrói um cubo translúcido, pega sua primeira face com `cube[0]` (um único `VMobject`), consulta o canto inicial `p0`, o canto final `p1`, os pontos inicial/final do gradiente e as normais unitárias inicial/final, e os imprime no console.

Na tela, uma esfera vermelha marca o canto inicial e uma amarela o canto final, e uma seta verde é desenhada a partir de cada canto ao longo de sua normal. Orbitar 90° mostra as duas setas de normal sempre apontando perpendicularmente para fora da face — o significado intuitivo de uma "normal local à face".

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> Nota:
>
> - Na saída do console `end idx: 6` — o índice do canto final é calculado sobre o array `points` (`((len-1)//6)*3`), não é um número de face/vértice, então não o use como `faces[6]`.
> - As duas coordenadas retornadas pelos pontos inicial/final do gradiente são exatamente os cantos inicial/final (`g0 == p0`); é uma entrada de conveniência preparada para interfaces como "sombreamento de gradiente ao longo da direção inicial→final".

## Consultas de normal unitária

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

Consulta a normal unitária em qualquer posição por índice de âncora; os dois invólucros inicial/final equivalem a sempre passar 0 / o índice do canto final. A normal vem da normal de sombreamento 3D da face naquele ponto, e cai para `UP` quando `vmob` está vazio.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | obrigatório | a única face 3D a consultar |
| `point_index` | `int` | obrigatório (apenas `get_3d_vmob_unit_normal`) | o índice da âncora no array `points` |

> **Retorna**: `Vector3D` (um vetor de direção unitário, `np.ndarray`).

#### Exemplo: `get_3d_vmob_unit_normal` em um índice de âncora

Pega as âncoras inicial / central / final de uma face lateral de um cubo e desenha uma seta de normal verde perpendicular à face em cada uma.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        face = Cube(side_length=2)[1]   # usa uma face diferente (uma lateral) para amostrar várias âncoras
        end_idx = get_3d_vmob_end_corner_index(face)   # índice do canto final em points
        idxs = [0, end_idx // 2, end_idx]   # as três âncoras: inicial / central / final
        arrows = VGroup()
        for i in idxs:   # desenha uma seta de normal em cada âncora
            p = face.points[i]   # coordenadas da âncora
            n = get_3d_vmob_unit_normal(face, i)   # consulta a normal unitária pelo índice da âncora
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # coloca os três índices no rótulo
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver as três setas de normal
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele pega apenas uma face lateral do cubo (sem o cubo inteiro), usa `get_3d_vmob_end_corner_index` para calcular o índice do canto final, depois pega as âncoras inicial / central / final, consulta a normal unitária em cada uma e desenha uma seta verde, com os três índices impressos no rótulo. As três setas são todas perpendiculares ao mesmo plano e apontam na mesma direção; orbitar 90° para o lado confirma que elas realmente estão "presas à face" e giram com ela.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> Nota:
>
> - O índice para `face.points[i]` e o `point_index` de `get_3d_vmob_unit_normal` são o mesmo índice do array `points`; índices fora do intervalo ou ímpares (pontos de controle Bézier) podem dar uma normal geometricamente sem sentido.
> - Em uma única face plana as normais inicial/central/final são quase idênticas (a normal de um plano é constante); para ver a normal variar você precisa de uma face de superfície curva.

Não demonstrado:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — ela sempre retorna `0`, sem parâmetro para variar e sem quadro que mude; até no console é apenas um único 0, então um vídeo não vale a pena.
- Este grupo de funções é puro cálculo (recebe um `VMobject`, retorna um `ndarray`); as esferas vermelha/amarela e as setas verdes no quadro são o resultado desenhado de seus valores de retorno — as funções em si não participam da renderização.
- Chamá-las diretamente sobre uma casca `VGroup`, como um `Cube` ou `Sphere` inteiro, degenera: um `VGroup` não tem `points` próprios, então os cantos caem para `ORIGIN` e as normais para `UP` — você precisa pegar primeiro uma única face como `cube[i]`, como fazem os exemplos.

---

Veja também: [Poliedros](03-Poliedros-a-família-Polyhedron-e-envoltórias-convexas.md) · [Superfícies](02-Superfícies-3D-Surface-Sphere-Torus.md)
