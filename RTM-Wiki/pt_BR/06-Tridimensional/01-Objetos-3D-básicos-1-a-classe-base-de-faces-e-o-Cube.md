# Objetos 3D básicos (1): a classe base de faces e o Cube

Um objeto 3D precisa ser colocado em uma `ThreeDScene` e ter a visão da câmera definida (`set_camera_orientation(phi=..., theta=...)`) antes que sua forma sólida apareça.

Esta página aborda a classe base de faces vetoriais 3D `ThreeDVMobject`, além de três primitivas comuns `Cube` / `Prism` / `Dot3D`.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

A variante 3D de `VMobject` e a classe base de toda face vetorial 3D; ela recebe sombreamento pela iluminação 3D (o visual 3D de "frente clara / lado escuro" vem daí). No uso cotidiano, você vai direto para suas subclasses (faces de `Cube`, um `Polygon` convertido para 3D etc.) e raramente a constrói sozinha.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | se ela participa do sombreamento por iluminação 3D; com `False` ela é sombreada como um objeto plano comum (todas as seis faces igualmente claras, o visual 3D desaparece) |
| `**kwargs` | `Any` | — | repassados para `VMobject.__init__` (`stroke_width`, `fill_color`, …) |

> **Retorna**: nada (constrói uma instância). A classe base não tem vídeo de exemplo próprio; o efeito de iluminação é visível diretamente no exemplo de `Cube` abaixo (as faces dos dois cubos são iluminadas com brilhos diferentes).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

Um cubo formado por 6 faces `Square` (uma subclasse de `VGroup`), azul translúcido e sem contorno por padrão.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | comprimento da aresta; **aceita** qualquer número positivo |
| `fill_opacity` | `float` | `0.75` | opacidade do preenchimento (0–1); diminua-a e as faces traseiras ficam visíveis |
| `fill_color` | `ParsableManimColor` | `BLUE` | cor de preenchimento; **aceita** qualquer constante de cor ou hexadecimal |
| `stroke_width` | `float` | `0` | largura do contorno das faces; **aceita** qualquer número não negativo, sem contorno por padrão |
| `**kwargs` | `Any` | — | repassados para `VGroup`/`Mobject` |

#### Exemplo: variações de `Cube`

Um cubo azul translúcido padrão, contrastado com um pequeno cubo verde sólido de contorno mais espesso; `move_camera` orbita 90° para mostrar o outro lado.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela para que sempre fique de frente para o espectador
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # padrões: comprimento da aresta 2, azul translúcido, sem contorno
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # verde sólido, contorno mais espesso
        b.next_to(a, RIGHT, buff=1.2)   # coloca-o à direita do cubo padrão
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver o efeito 3D
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # anima uma órbita de 90° para ver o outro lado
        win.play(Wait(1.6))   # pausa de 1.6s e encerra
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro abre uma janela RTM, vincula a cena a ela e fixa o título do exemplo na tela.

Em seguida, posiciona dois cubos: à esquerda os padrões (comprimento da aresta 2, azul translúcido, sem contorno), à direita o ajustado (comprimento da aresta 1.2, verde sólido, contorno 6), cada um com um rótulo no chão.

`set_camera_orientation` salta para a visão oblíqua em um único quadro e pausa por 1.5s; depois `move_camera` anima uma órbita de 90°, e você pode ver as faces laterais do cubo mudarem de brilho conforme ele gira — é o sombreamento por iluminação 3D em ação.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> Nota:
>
> - `move_camera` chama `self.play` internamente; no RTM você deve escrever `self.play = win.play` primeiro, ou a câmera não se moverá.
> - O `Cube` usa `fill_opacity=0.75` por padrão (translúcido), então as faces traseiras aparecem levemente; passe `1.0` para um cubo sólido.
> - Os rótulos são texto 3D comum (deitado no chão) e se inclinam com a visão — o que é exatamente a prova de que eles vivem no espaço 3D.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

A generalização de `Cube`: um paralelepípedo esticado para os três comprimentos de lado `[x, y, z]`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | os três comprimentos de lado `[x, y, z]`; **aceita** quaisquer três números positivos |
| `**kwargs` | `Any` | — | o mesmo que `Cube` (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### Exemplo: variações de `Prism`

O paralelepípedo achatado padrão `[3, 2, 1]`, contrastado com um prisma vermelho alto e fino `[1, 1, 3]`, orbitando 90° para mostrar as três proporções laterais.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        a = Prism(dimensions=[3, 2, 1])   # comprimentos de lado padrão [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # prisma vermelho alto e fino
        b.next_to(a, RIGHT, buff=1.2)   # coloca-o à direita do prisma padrão
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver a diferença de comprimento dos lados
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e encerra
        win.close()   # fecha a janela RTM
```

O que este código faz: posiciona dois prismas — o padrão `[3, 2, 1]` à esquerda (largo e achatado) e `[1, 1, 3]` recolorido em vermelho translúcido à direita (fino e alto) — cada um com um rótulo no chão listando seus comprimentos de lado. Após a visão oblíqua pausar por 1.5s, ele orbita 90°, e quando chega ao lado você consegue ver claramente o "pilar alto" `[1, 1, 3]` em pé.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> Nota: `Prism` é apenas `Cube` redimensionado ao longo dos três lados; `dimensions` está ordenado como `[x, y, z]` (z é vertical), então não os troque. Passar `[1, 1, 1]` resulta em um `Cube` de comprimento de aresta 1.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

Uma especialização de `Sphere`: uma pequena esfera de baixa resolução usada para marcar um ponto no espaço 3D (o análogo 3D do `Dot` 2D).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | centro da esfera; **aceita** `[x, y, z]` ou um vetor de direção como `UR` |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | raio; **aceita** qualquer número positivo, o exemplo usa `0.4` / `0.5` para facilitar a visualização |
| `color` | `ParsableManimColor` | `WHITE` | cor |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | contagens de amostragem u/v; maior é mais suave e mais lento; o exemplo usa `(4, 2)` para contrastar o aspecto facetado |
| `**kwargs` | `Any` | — | repassados para `Sphere` |

#### Exemplo: variações de `Dot3D`

Três esferas ampliadas: uma grande vermelha marca um ponto, e duas verdes comparam a suavidade da resolução muito baixa `(4, 2)` com a padrão `(8, 8)`.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # grande esfera vermelha marcando um ponto 3D
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # resolução muito baixa: facetas nítidas
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # padrão (8, 8): um pouco mais suave
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   #hold 1.5s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # fecha a janela RTM
```

O que este código faz: posiciona três esferas ampliadas no espaço 3D.

- Uma grande esfera vermelha para cima e para a direita (`radius=0.5`), demonstrando como marcar um ponto por coordenadas.
- Uma esfera verde no canto inferior esquerdo, usando `resolution=(4, 2)`, com muito poucas faces e facetas nítidas.
- Uma esfera verde no canto inferior direito, usando o padrão `(8, 8)`, claramente mais suave.

Orbitar 90° mostra as "bordas poligonais" da esfera de baixa resolução ao lado da superfície suave da de alta resolução.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> Nota:
>
> - O `radius=0.08` padrão do `Dot3D` é muito pequeno; o clipe o amplia para 0.4–0.5 apenas para vê-lo. Ao marcar pontos reais, escolha o raio de acordo com a escala da cena.
> - Quanto menor a `resolution`, menor o tempo de renderização; para fins de marcação, ela já é suficiente como está.

---

Veja também: [Objetos 3D básicos (2)](01b-Objetos-3D-básicos-2-segmentos-de-linha-setas-e-sólidos-de-revolução.md) · [Superfícies](02-Superfícies-3D-Surface-Sphere-Torus.md)
