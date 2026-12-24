# Objetos 3D básicos (2): segmentos de linha, setas e sólidos de revolução

Continuando da página anterior, esta página aborda o segmento de linha 3D espesso `Line3D`, a seta 3D `Arrow3D` e os dois sólidos de revolução `Cone` / `Cylinder` construídos a partir de uma superfície de varredura.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

Um cilindro com espessura, usado como uma "linha" no espaço 3D; `Arrow3D` é sua subclasse. Os métodos de classe `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` constroem um segmento paralelo/perpendicular.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start` | `Point3DLike` ou `Mobject` | `LEFT` | ponto inicial; **aceita** `[x, y, z]` ou outro mobject (seu centro é obtido automaticamente) |
| `end` | `Point3DLike` ou `Mobject` | `RIGHT` | ponto final |
| `thickness` | `float` | `0.02` | raio do cilindro (espessura da linha); **aceita** qualquer número positivo, o exemplo usa `0.06` para facilitar a visualização |
| `color` | `ParsableManimColor \| None` | `None` | cor; `None` mantém o branco padrão |
| `resolution` | `int \| tuple[int,int]` | `24` | int = número de pontos de amostragem; passar `(u, v)` também controla a contagem do tabuleiro de xadrez |
| `**kwargs` | `Any` | — | repassados para `Cylinder` (`stroke_width`, `fill_opacity`, …) |

#### Exemplo: variações de `Line3D`

Um segmento principal amarelo mais espesso, desenhado peça por peça com `Create`, com dois segmentos de referência construídos pelos métodos de classe `parallel_to` / `perpendicular_to`, orbitando 90° para mostrar a relação espacial.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então vincule-o à janela primeiro (o Create deste exemplo passa por win.play e não precisa de vinculação)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # segmento principal amarelo mais espesso
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # um segmento que passa pelo ponto dado, paralelo ao segmento principal
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # um segmento que passa pelo ponto dado, perpendicular ao segmento principal
        self.add(para, perp)   # primeiro adiciona os dois segmentos de referência à cena
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma visão oblíqua
        win.play(Create(line), run_time=1.5)   # desenha o segmento principal peça por peça
        win.play(Wait(1.0))   # pausa de 1.0 s para ver a relação paralelo/perpendicular
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro posiciona os dois segmentos de referência.

- Um é construído com `Line3D.parallel_to(segmento principal, point=..., length=4)`, passando pelo ponto dado e paralelo ao segmento principal.
- O outro é construído com `perpendicular_to` e é perpendicular ao segmento principal.

Em seguida, `Create` desenha o segmento principal amarelo peça por peça do início ao fim; após uma pausa de 1.0 s, ele orbita 90°, confirmando de lado que a relação paralelo/perpendicular dos três segmentos vale no espaço 3D.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> Nota:
>
> - `Create` funciona no RTM (`Line3D` oferece suporte a desenho peça por peça).
> - **Testado em 2026-10-17**: neste exemplo, a única coisa que realmente precisa da vinculação `self.play = win.play` é `move_camera` (ela chama `self.play` internamente, então sem a vinculação a órbita não se moverá); `Create` é reproduzido diretamente como `win.play(Create(...))`, contornando `Scene.play`, então ele desenha mesmo sem a vinculação.
> - O `thickness=0.02` padrão é muito fino; o vídeo o aumenta para 0.06 para torná-lo visível.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

Uma seta 3D composta por uma haste cilíndrica + uma ponta cônica (uma subclasse de `Line3D`), usada para vetores de eixo, direções de força/velocidade; `get_end()` retorna as coordenadas da ponta.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | ponto inicial |
| `end` | `Point3DLike` | `RIGHT` | ponto final (a localização da ponta da seta) |
| `thickness` | `float` | `0.02` | raio da haste |
| `height` | `float` | `0.3` | altura do cone; **aceita** qualquer número positivo |
| `base_radius` | `float` | `0.08` | raio da base do cone |
| `color` | `ParsableManimColor` | `WHITE` | cor da seta inteira |
| `resolution` | `int \| tuple[int,int]` | `24` | contagem de amostras da haste |
| `**kwargs` | `Any` | — | repassados para `Line3D`/`Cone` |

#### Exemplo: variações de `Arrow3D`

A seta branca padrão contrastada com uma seta vermelha de "cone grande" (`height=0.6`, `base_radius=0.18`), com um rótulo que acompanha a ponta, feito a partir das coordenadas da ponta lidas por `get_end()`.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então vincule-o à janela primeiro
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # seta 3D branca padrão
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # seta vermelha: cone maior
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # formata as coordenadas da ponta da seta em um rótulo
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # posiciona-o ao lado da ponta da seta
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        self.add(a, b)   #add the two arrows to the scene
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        print("arrow tip:", a.get_end())   # também imprime uma cópia no console
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver as duas setas
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele posiciona duas setas 3D.

- A branca usa todos os padrões.
- A vermelha engrossa a haste (`thickness=0.08`) e aumenta o cone (`height=0.6`, `base_radius=0.18`), mostrando de imediato que o cone é ajustável de forma independente.

Em seguida, `a.get_end()` lê as coordenadas da ponta da seta branca e as formata em um rótulo de texto fixado ao lado da ponta (`add_fixed_orientation_mobjects` trava apenas a orientação, então o texto sempre fica voltado para a câmera). Ao orbitar 90°, o rótulo acompanha a ponta pelo quadro.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> Nota: `end` é a localização da **ponta da seta**, não o fim da haste — então o cone sobressai um pouco além de `end` (pela altura do cone `height`). Para apontar "de A para B", passe as coordenadas de B diretamente como `end`.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

Um cone definido por um raio da base e uma altura (uma subclasse de `Surface`), com o ápice ao longo de `direction`; `set_direction()` altera a orientação e `get_start()/get_end()` retornam o centro da base / o ápice.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | raio da base; **aceita** qualquer número positivo |
| `height` | `float` | `1` | altura da base ao ápice |
| `direction` | `Vector3DLike` | `Z_AXIS` | direção do ápice (o cone é rotacionado para ela) |
| `show_base` | `bool` | `False` | se deve desenhar o disco da base; **aceita** `True` / `False` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | intervalo de azimute; é possível cortar um cone em forma de leque (por exemplo, `(0, PI)` para meia volta) |
| `u_min` | `float` | `0` | raio no ápice (>0 gera um tronco de cone "truncado") |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | cores do tabuleiro de xadrez; `False` significa uma cor uniforme |
| `**kwargs` | `Any` | — | repassados para `Surface` (`fill_color`, `resolution`, …) |

#### Exemplo: variações de `Cone`

À esquerda, um cone padrão com o disco da base (`show_base=True`); à direita, um cone em forma de leque cortado por `u_min=0.5` (topo truncado) + `v_range=(0, PI)` (apenas meia volta).

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então vincule-o à janela primeiro
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        a = Cone(base_radius=1, height=2, show_base=True)   # um cone padrão com o disco da base
        a.shift(LEFT * 2.5)   # posiciona-o à esquerda
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # topo truncado + apenas meia volta
        b.set_color(GREEN)   # recolore: o parâmetro "color=" de uma subclasse de Surface não tem efeito; chame set_color após a construção
        b.shift(RIGHT * 2.5)   # posiciona-o à direita
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cones to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver a diferença de forma
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: à esquerda, posiciona um cone padrão com `show_base=True`, com a base fechada por um disco; o da direita altera três coisas ao mesmo tempo:

- `u_min=0.5` achata o ápice em um tronco de cone.
- `v_range=(0, PI)` gera apenas meia volta de azimute, tornando-se um "meio cone cortado e aberto".
- e ele é recolorido de verde com `.set_color(GREEN)` (o parâmetro `color=` não tem efeito; veja a nota abaixo).

Orbitar 90° para o lado revela a seção transversal cortada e o topo achatado.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> Nota:
>
> - `u_min > 0` trunca o ápice do cone em um tronco de cone, deixando um furo circular de raio `u_min` no topo.
> - Depois que `v_range` é reduzido, o cone fica "aberto" e é possível ver diretamente para o interior.
> - `direction` usa `Z_AXIS` por padrão (ápice para cima); passar `RIGHT` o deita de lado.
> - Para recolorir, **não** escreva `Cone(..., color=GREEN)` — uma subclasse de `Surface` engole `color=` durante a construção antes que as faces sejam geradas, então a cor não tem efeito (comportamento da biblioteca original, idêntico em ambos os motores); a forma correta é chamar `.set_color(...)` após a construção (como no exemplo), ou passar `checkerboard_colors=False, fill_color=...`.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

Um cilindro com `direction` como seu eixo central (uma subclasse de `Surface`), com tampas superior e inferior por padrão; é a classe base de `Line3D`. `set_direction()` e `add_bases()` são comumente usados.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | raio |
| `height` | `float` | `2` | altura ao longo do eixo central |
| `direction` | `Vector3DLike` | `Z_AXIS` | direção do eixo central; **aceita** vetores de direção como `Z_AXIS`, `RIGHT` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | intervalo de azimute; é possível fazer um semicilindro (por exemplo, `(0, PI)`) |
| `show_ends` | `bool` | `True` | se deve desenhar as tampas superior/inferior; **aceita** `True` / `False` |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | resolução de amostragem |
| `**kwargs` | `Any` | — | repassados para `Surface` |

#### Exemplo: variações de `Cylinder`

À esquerda, o cilindro padrão (com tampas superior e inferior); à direita, `show_ends=False` + `v_range=(0, PI)` meia volta da lateral + `direction=RIGHT` deitado na horizontal.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então vincule-o à janela primeiro
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        a = Cylinder(radius=0.8, height=2.5)   # um cilindro padrão com tampas superior e inferior
        a.shift(LEFT * 2.5)   # posiciona-o à esquerda
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # sem tampas + meia volta da lateral
                     direction=RIGHT)   # torna o eixo central horizontal
        b.set_color(RED)   # recolore: o parâmetro "color=" de uma subclasse de Surface não tem efeito; chame set_color após a construção
        b.shift(RIGHT * 2.5 + UP * 0.4)   # posiciona-o à direita, um pouco mais alto
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cylinders to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(1.5))   # pausa de 1.5 s para ver a diferença de forma
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6 s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: à esquerda há um cilindro com os padrões (`show_ends=True`, com tampas superior e inferior, um tubo sólido); o da direita altera três coisas:

- `show_ends=False` remove as tampas.
- `v_range=(0, PI)` mantém apenas meia volta da lateral, tornando-se um semicilindro em forma de calha.
- `direction=RIGHT` deita o eixo central de vertical para horizontal.

Por fim, `.set_color(RED)` o recolore de vermelho. Orbitar 90° mostra o interior da lateral pelo lado aberto.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> Nota:
>
> - `direction` altera a **direção do eixo central**: depois de passar `RIGHT`, `height` é medido ao longo do eixo x, então não continue tratando-o como uma altura vertical.
> - `Cylinder` é a classe base de `Line3D`, portanto todos os parâmetros de `Line3D` (`thickness` na verdade é `radius`) são herdados daqui.
> - A recoloração é igual à de `Cone`: o parâmetro `color=` não tem efeito (ele é sobrescrito pelas faces do tabuleiro de xadrez, comportamento da biblioteca original); chame `.set_color(...)` após a construção.

---

Veja também: [Objetos 3D básicos (1)](01-Objetos-3D-básicos-1-a-classe-base-de-faces-e-o-Cube.md) · [Superfícies](02-Superfícies-3D-Surface-Sphere-Torus.md)
