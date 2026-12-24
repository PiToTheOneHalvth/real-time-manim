# Superfícies 3D: Surface, Sphere, Torus

`Surface` é o ponto de entrada geral para superfícies paramétricas; `Sphere` / `Torus` (e [Cone / Cylinder](01b-Objetos-3D-básicos-2-segmentos-de-linha-setas-e-sólidos-de-revolução.md)) são todas as suas subclasses. Recolorir cada subclasse de `Surface` nesta página exige chamar **`.set_color(...)` após a construção** — o parâmetro de construtor `color=` é ignorado no upstream e não tem efeito (veja a nota em cada seção).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

Defina uma superfície com `func(u, v) -> (x, y, z)`; ela é cortada em `resolution` células de tabuleiro de xadrez. Com eixos, normalmente se escreve `lambda u, v: axes.c2p(...)`.

Dois métodos são comumente usados para colorir: `set_fill_by_checkerboard(*colors, opacity=None)` alterna cores por `(u_index + v_index) % n`, e `set_fill_by_value` aplica um gradiente por valor de coordenada.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | required | equação paramétrica que retorna uma coordenada 3D |
| `u_range` | `tuple[float,float]` | `(0, 1)` | intervalo para u |
| `v_range` | `tuple[float,float]` | `(0, 1)` | intervalo para v |
| `resolution` | `int \| Sequence[int]` | `32` | int define u e v ao mesmo tempo; passar `(u_res, v_res)` os define separadamente; **não recomendado** definir grande — a contagem de faces cresce como `u_res × v_res` e o tempo de renderização também |
| `surface_piece_config` | `dict` | `{}` | config extra para cada face |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | cor de preenchimento da face (sobrescrita por `checkerboard_colors`; para usá-la, primeiro desative o tabuleiro de xadrez) |
| `fill_opacity` | `float` | `1.0` | opacidade |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | cores alternadas do tabuleiro de xadrez; passe `False` para desativar o tabuleiro de xadrez |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | cor do contorno de cada face |
| `stroke_width` | `float` | `0.5` | largura do contorno |
| `should_make_jagged` | `bool` | `False` | alterna as âncoras Bézier de suaves para polilinha (aparência irregular) |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | fator de escala da âncora de amostragem (deixe como está) |
| `**kwargs` | `Any` | — | repassado para `VGroup`; `color=` é ignorado aqui (veja a nota) |

#### Exemplo: variações de `Surface`

Uma superfície paramétrica de rampa em espiral, tabuleiro de xadrez azul por padrão; no meio do caminho `set_fill_by_checkerboard` a recolore para um esquema verde/amarelo no lugar, depois ela orbita 90°.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # equação paramétrica de uma rampa em espiral
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u dá uma volta completa, v cobre o raio interno/externo
                       resolution=(16, 8))   # baixa resolução: mantém o tempo de renderização baixo enquanto as faces permanecem legíveis
        self.add(surf)   # adiciona a superfície à cena
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver o tabuleiro de xadrez azul padrão
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # método: recolore o tabuleiro de xadrez no lugar
        win.play(Wait(1.2))   # pausa de 1.2s para ver as novas cores
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: ele define uma rampa em espiral com `lambda u, v` — `u` dá uma volta completa definindo o azimute enquanto a altura sobe como `u * 0.5`, e `v` define o comprimento do "raio" do raio interno 0.3 ao externo 1.8. Com `resolution=(16, 8)` ela é cortada em células de baixa resolução, então as células ficam nítidas e a renderização permanece rápida.

Ele pausa 1.5s para mostrar o tabuleiro de xadrez azul padrão, depois `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` a recolore para um esquema alternado verde/amarelo no lugar (mantendo por 1.2s), e por fim orbita 90° para mostrar a forma 3D da rampa.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> Nota:
>
> - `resolution` é a primeira alavanca no tempo de renderização: contagem de faces = `u_res × v_res`, cada célula é um polígono independente. Uma superfície ilustrativa em `(16, 8)` (128 células) já basta para ler a estrutura; o padrão `32` (1024 células) é perceptivelmente mais lento.
> - **Não** confie em `Surface(..., color=...)` para recolorir: `Mobject.__init__` aplica `color=` primeiro e as faces do tabuleiro de xadrez são geradas depois, então a cor é sobrescrita (comportamento do upstream, idêntico em ambos os motores); recolora com `set_fill_by_checkerboard(...)` ou `.set_fill(...)`.

### Parâmetros de set_fill_by_value

Colore a superfície por valor de coordenada (um gradiente); não demonstrado nos exemplos (precisa de um `ThreeDAxes` para inverter de volta para coordenadas de dados — uso avançado):

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | required | usado para mapear coordenadas de pontos de volta para coordenadas de dados |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | esquema de cores; a forma de tupla permite personalizar os pivôs |
| `axis` | `int` | `2` | qual valor de eixo colore a superfície: 0=x, 1=y, 2=z |
| `colors` | (alias de `**kwargs`) | - | equivalente a `colorscale`; você pode passar apenas um dos dois |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

Uma esfera padrão; altere `u_range` (azimute) / `v_range` (ângulo polar) para recortar uma calota esférica, hemisfério etc.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | centro |
| `radius` | `float` | `1` | raio |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | resolução de amostragem; o mesmo que `Surface`, **não recomendado** definir grande |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | intervalo de azimute |
| `v_range` | `tuple[float,float]` | `(0, PI)` | intervalo do ângulo polar (0 = direção do polo norte); `v_range=(0, PI/2)` recorta o hemisfério superior |
| `**kwargs` | `Any` | — | repassado para `Surface`; `color=` não tem efeito, recolora com `.set_color(...)` (`Dot3D` faz exatamente isso internamente) |

#### Exemplo: variações de `Sphere`

Uma esfera completa vs o hemisfério superior (calota esférica) recortado por `v_range=(0, PI/2)`, orbitando 90° para mostrar a borda do corte.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        full = Sphere(radius=1, resolution=(24, 12))   # esfera completa: u dá uma volta completa, v do polo norte ao polo sul
        full.shift(LEFT * 2.5)   # posiciona à esquerda
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range recorta o hemisfério superior
        half.set_color(RED)   # recolore: o parâmetro "color=" de uma subclasse de Surface não tem efeito; chame set_color após a construção
        half.shift(RIGHT * 2.5)   # posiciona à direita
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver o formato da calota esférica
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: à esquerda, uma esfera completa (`v_range` padrão é `(0, PI)`, do polo norte ao polo sul em uma varredura); a da direita estreita `v_range` para `(0, PI/2)` — o ângulo polar só chega ao equador, produzindo o hemisfério superior vermelho (uma calota esférica) cuja base aberta mostra vagamente o interior. Ao orbitar 90°, a borda do corte (o círculo do equador) fica claramente visível.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> Nota: o 0 de `v_range` é a direção do **polo norte**; `(0, PI/2)` é o hemisfério superior e `(PI/2, PI)` o inferior. `Sphere(..., color=RED)` não tem efeito (`color=` é ignorado no upstream, idêntico em ambos os motores) — chame `.set_color(RED)` após a construção, que é exatamente o que `Dot3D` faz internamente.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

Um anel/toro em forma de boia salva-vidas; `major_radius` é o raio do anel e `minor_radius` o raio do tubo.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | raio maior (raio do anel) |
| `minor_radius` | `float` | `1` | raio menor (raio do tubo) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | intervalo do ângulo ao redor do anel (recorte um segmento para obter um "tubo dobrado") |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | intervalo do ângulo ao redor do tubo (corte pela metade para obter um meio tubo) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | resolução de amostragem; o mesmo que `Surface`, **não recomendado** definir grande |
| `**kwargs` | `Any` | — | repassado para `Surface`; `color=` não tem efeito, recolora com `.set_color(...)` |

#### Exemplo: variações de `Torus`

Um anel completo vs o meio tubo recortado por `v_range=(0, PI)` (fatiado ao meio na seção transversal do tubo), orbitando 90° para mostrar a seção transversal.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # título do exemplo
        self.add_fixed_in_frame_mobjects(title)   # fixa o título na tela
        full = Torus(major_radius=1.6, minor_radius=0.5)   # anel completo padrão: raio do anel 1,6, raio do tubo 0,5
        full.shift(LEFT * 2.5)   # posiciona à esquerda
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range recorta metade do tubo
        half.set_color(GREEN)   # recolore: o parâmetro "color=" de uma subclasse de Surface não tem efeito; chame set_color após a construção
        half.shift(RIGHT * 2.5)   # posiciona à direita
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # define uma vista oblíqua
        win.play(Wait(1.5))   # pausa de 1.5s para ver a seção transversal do meio tubo
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anima uma órbita de 90°
        win.play(Wait(1.6))   # pausa de 1.6s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: à esquerda, um toro completo reduzido (raio do anel 1,6, raio do tubo 0,5); o da direita usa `v_range=(0, PI)` para reduzir pela metade o ângulo ao redor do tubo, abrindo o tubo verde ao longo de sua seção transversal longitudinal, de modo que a seção da parede do tubo fica visível. Orbitar 90° para o lado torna óbvia a diferença entre as duas formas.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> Nota:
>
> - Para `Torus`, `u` percorre o anel e `v` percorre o tubo: recortar `u_range` dá um "segmento de tubo dobrado", recortar `v_range` dá um "tubo aberto" — não os troque.
> - O `major_radius=3` padrão é mais largo que o quadro; reduza-o para sua cena quando for realmente usá-lo.
> - Recolorir é o mesmo que em `Sphere`: apenas `.set_color(...)` funciona.

## Malha de profundidade: `MeshBatch` (avançado)

As faces de `Surface` são pintadas na ordem do pintor por padrão. Essa ordem não consegue resolver uma superfície que cruza a si mesma ou uma borda que passa por uma face. Em vez disso, `MeshBatch` envia quads pelo buffer de profundidade da GPU.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # abre uma janela RTM
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), coordenadas de mundo
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # enviado a cada quadro
        win.play(Wait(0.8))
        win.close()
```

O quad laranja fica em `z = 0.6` e o azul em `z = -0.6`; o teste de profundidade faz o laranja ocluir o azul. Para usar isso com uma `Surface`, coloque os quatro cantos de cada face em `quads`.

### `MeshBatch`

| Membro | Significado |
| --- | --- |
| `MeshBatch()` | lote vazio |
| `append(quads, colors)` | acrescenta quads; retorna self |
| `quads` | `(Q, 4, 3)` float, quatro cantos em coordenadas de mundo |
| `colors` | `(Q, 4, 4)` float, RGBA por canto em 0–1 |
| `build_vertices(viewport, width, height)` | chamado pela janela a cada quadro; projeta para NDC + profundidade (raramente chamado à mão) |

Pré-processe uma `Surface` plana em vez de escrever quads à mão:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # a malha carrega cores planas
surf.set_stroke(width=0)             # a malha não desenha contorno nas faces
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| Membro | Significado |
| --- | --- |
| `MeshBatch.from_surface(surface)` | pré-processa cada face em um único lote indexado; retorna um novo `MeshBatch` |
| `append_indexed(vertices, quads, colors=None)` | vértices únicos `(N, 3)` + índices `(Q, 4)`; cantos compartilhados são projetados uma vez |
| `mark_geometry_dirty()` | descarta a projeção em cache após editar os arrays privados de vértices |
| `len(mesh)` / `mesh.quad_count` | número de quads |

`from_surface` aceita faces opacas com preenchimento plano e 3–4 cantos. Uma face sombreada (`shade_in_3d=True`), um preenchimento translúcido ou um contorno visível levantam `ValueError` com o índice da face problemática; passe `ignore_strokes=True` para descartar contornos deliberadamente (um aviso). O pré-processamento é um snapshot: ele não acompanha transformações ou mudanças de cor posteriores da `Surface` — reconstrua-o, ou edite os arrays e chame `mark_geometry_dirty()`.

A malha substitui o pintor para essa superfície, então não faça `self.add(surf)` também. Para mover ou animar a geometria, use o `MeshMobject` abaixo: ele é um mobject de cena, então `shift`/`rotate`/`.animate` editam a malha. Uma `Surface` sombreada padrão usa `MeshMobject.from_surface(surf, shade=True)`.

### Animando a malha: `MeshMobject`

Um `MeshBatch` é um snapshot: `shift`/`rotate`/`scale` na `Surface` pré-processada nunca chegam a ele. `MeshMobject` coloca a malha na cena como um mobject, então transformações manim comuns (e `.animate`) a editam e a janela a envia a cada quadro:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # não é necessário win.set_mesh
self.play(mesh.animate.shift(RIGHT * 2))
```

| Membro | Significado |
| --- | --- |
| `MeshMobject.from_surface(surface)` | pré-processa uma `Surface` plana em um mobject de cena |
| `MeshMobject.from_surface(surface, shade=True)` | também pré-processa a iluminação de face `shade_in_3d` |
| `MeshMobject.from_surface(surface, lit=True)` | mantém as cores base e carrega normais para `win.set_mesh_light` |
| `MeshMobject(vertices, quads, colors=None)` | vértices únicos explícitos + índices `(Q, 4)` + RGBA por canto |
| `mesh.quad_count` | número de quads |
| `mesh.to_mesh_batch()` | o `MeshBatch` do quadro, atualizado após uma transformação |

- Adicione o `MeshMobject` à cena; não adicione a `Surface` pré-processada também.
- Todo `MeshMobject` na cena (também aninhado dentro de um `Group`) e um lote explícito de `win.set_mesh(...)` são mesclados na única malha nativa do quadro. O total mesclado ainda é limitado por `MeshBatch.MAX_QUADS`.
- A malha é gravada antes das primitivas do pintor, então sobreposições 2D permanecem por cima; outros mobjects 3D são pintados depois da malha independentemente da profundidade (veja Limitações).
- Um `Transform` entre dois `MeshMobject`s que altera as cores por canto as interpola; uma transformação apenas de geometria mantém o cache de projeção.
- `shade=True` aceita as faces padrão com `shade_in_3d=True` e pré-processa a iluminação de face em dois estágios do manim: a luz do mundo é lida no primeiro quadro com uma câmera 3D, os dois tons sombreados são distribuídos pelos quatro cantos do quad, e a grade então os interpola como o gradiente por face do pintor. Transformações aplicadas antes desse quadro (`shift`/`rotate`/`scale`) são incluídas — as tangentes de sombreamento são reconstruídas a partir dos cantos atuais, então isso corresponde a pré-processar a superfície transformada. A iluminação é atualizada quando os vértices da malha ou a luz do mundo mudam, então transformações e movimentos de luz posteriores também são acompanhados; uma transformação apenas de cor mantém suas cores interpoladas, e um movimento de câmera sozinho não refaz o sombreamento (o sombreamento é independente da câmera). Sem uma câmera 3D, a face mantém sua cor de preenchimento plana.

Anexe-a à janela:

| Método | Significado |
| --- | --- |
| `win.set_mesh(mesh)` | envia a malha deste quadro (um `MeshBatch`, um `MeshGroup` ou uma lista de lotes); `None` é o mesmo que `clear_mesh()` |
| `win.clear_mesh()` | desanexa a malha e retorna ao pintor |
| `MeshGroup(*batches)` | vários lotes desenhados como uma única malha, na ordem da lista |

Um `MeshGroup` permite que partes independentes tenham sua própria geometria sem acrescentar nos arrays umas das outras:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # ou win.set_mesh([terrain, markers])
```

A ordem da lista é a ordem de desenho, o que importa para quads translúcidos; quads opacos são resolvidos por pixel pelo buffer de profundidade.


### Malhas iluminadas (`lit=True`)

O caminho `shade=True` acima pré-processa a iluminação do manim nas cores dos vértices na CPU. O caminho nativo mantém as cores base e envia normais de face para a GPU, para que um material possa adicionar um realce que acompanha a câmera:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| Parâmetro | Padrão | Significado |
| --- | --- | --- |
| `direction` | `None` | direção no espaço da câmera para a luz; `None` segue o `light_source` da câmera |
| `ambient` | 0.35 | luz plana em todos os pontos |
| `diffuse` | 0.75 | termo de Lambert |
| `specular` | 0.0 | realce Blinn-Phong |
| `shininess` | 32 | expoente do realce |

Para geometria construída à mão, `MeshBatch(lit=True)` calcula uma normal plana por quad; `append(quads, colors, normals=...)` e `append_indexed(vertices, quads, colors, normals=...)` aceitam normais explícitas (`(N, 3)` por vértice único para sombreamento suave, ou `(Q, 4, 3)` por canto para faces planas). As normais estão no espaço do mundo e são rotacionadas para o espaço da câmera no envio. O shader inverte uma normal em direção ao observador, então superfícies abertas de dois lados são iluminadas em ambos os lados. `ambient=1, diffuse=0, specular=0` é idêntico em pixels ao caminho não iluminado; `shade=True` e `lit=True` não podem ser combinados em uma única malha.

### Profundidade em relação à malha

A malha escreve o buffer de profundidade; primitivas do pintor (vetores, texto, imagens) fazem teste de profundidade contra ele **sem escrever profundidade**. Por padrão, texto e sobreposições 2D permanecem na frente, exatamente como antes. Um vetor ou imagem 3D participa quando você o marca:

```python
label.set_shade_in_3d(True)     # ou label.shade_in_3d = True
img.set_shade_in_3d(True)
```

Sua profundidade de unidade de pintura (a mesma chave no espaço da câmera que o manim usa para ordenar conteúdo 3D) é mapeada para o intervalo `[0, 1]` da malha, então a parte atrás da malha fica oculta enquanto a parte fora de sua silhueta ainda é desenhada. Unidades sem o sinalizador mapeiam para profundidade 0 e permanecem por cima.

### Limitações

- Apenas quads; divida os triângulos em quads degenerados você mesmo, ou use `MeshBatch.from_surface` / `MeshMobject.from_surface` / o caminho automático de `Surface`.
- Por quadro: `MAX_MESH_VERTS = 524288` vértices — até 131072 quads pelo caminho de envio indexado (`MeshBatch.MAX_QUADS`). Adicionar além disso levanta `ValueError` em vez de recortar a malha nativa; apenas arrays aumentados diretamente são truncados, com um `RuntimeWarning`.
- Builds nativos mais antigos sem `AddMeshIndexed` usam o fallback expandido de seis vértices: 87381 quads.
- Vários lotes compartilham esse único orçamento de quadro; `MeshGroup` muda a propriedade e a ordem, não a capacidade.
- `append` acrescenta; `win.set_mesh` envia o lote atual a cada quadro e não empilha chamadas.
- A malha é desenhada primeiro e o 2D depois, então texto, fórmulas e imagens sempre ficam por cima.
- Quads translúcidos sobrepostos continuam sendo uma aproximação; não há ordenação por pixel.
- Ao girar a câmera, tudo é reprojetado na CPU a cada quadro; com muitas faces isso tem custo.

### Profundidade automática (experimental)

Desde o RTM 2.0.3, uma `Surface` elegível pode usar o buffer de profundidade sem escrever `MeshBatch` à mão:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

Elegibilidade: uma câmera 3D, uma `Surface` de nível superior, faces opacas, `shade_in_3d=False`, cor de contorno igual ao preenchimento e nenhuma outra geometria 3D iluminada no quadro.

Isso corrige a oclusão; não remove o custo Python de `set_fill` / `set_stroke` por face. Para muitas faces, atualize as cores em uma única escrita de array, ou use `MeshBatch`.

---

Veja também: [Objetos 3D básicos (1)](01-Objetos-3D-básicos-1-a-classe-base-de-faces-e-o-Cube.md) · [Poliedros](03-Poliedros-a-família-Polyhedron-e-envoltórias-convexas.md)
