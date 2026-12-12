# ThreeDCamera (a câmera 3D)

A câmera 3D: a visão é armazenada em cinco `ValueTracker`s (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`), então você pode tanto `set`/`get` o todo quanto animar os trackers diretamente; iluminação, sombreamento e o modo de projeção também são de sua responsabilidade.

A visão normalmente é definida através do `set_camera_orientation` / `move_camera` do `ThreeDScene` (veja [ThreeDScene](../Cenas-especiais/02-ThreeDScene-cena-3D.md)), e esta página cobre os parâmetros de construtor e métodos **próprios** da câmera.

## Parâmetros

### class ThreeDCamera (parâmetros do construtor)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | distância focal; **aceita** qualquer número positivo, quanto maior mais plana a perspectiva; use `set_focal_distance` em tempo de execução |
| `shading_factor` | `float` | `0.2` | intensidade do sombreamento claro/escuro; **não passe**: em 0.21 é armazenado mas não utilizado (nada no código-fonte o lê), então nenhum valor altera a imagem |
| `default_distance` | `float` | `5.0` | distância padrão; **não passe**: como acima, armazenado mas não utilizado |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | posição da fonte de luz; **aceita** quaisquer coordenadas — mova-a para o lado oposto e as faces clara/escura do cubo se invertem (trecho 2 do exemplo) |
| `should_apply_shading` | `bool` | `True` | se deve sombrear objetos 3D; **aceita** `True`/`False`, e alterar o atributo em tempo de execução também funciona (trecho 3 do exemplo) |
| `exponential_projection` | `bool` | `False` | usar projeção exponencial para reduzir a distorção à distância; **aceita** `True`/`False` (veja a seção de projeção para o exemplo) |
| `phi` | `float` | `0` | ângulo polar inicial (ângulo com o eixo Z, radianos); **aceita** radianos (efetivo conforme passado no construtor, trecho 1 do exemplo) |
| `theta` | `float` | `-90 * DEGREES` | azimute inicial (em torno do eixo Z, radianos); como acima |
| `gamma` | `float` | `0` | ângulo de rolagem inicial (radianos); como acima |
| `zoom` | `float` | `1` | fator de zoom inicial; como acima |
| `**kwargs` | `Any` | — | repassado para `Camera.__init__` (veja [Camera](01-Camera-a-câmera-base-do-Cairo.md)) |

**Retorna**: nada (constrói uma instância).

Como fazer os parâmetros do construtor chegarem: o `camera_class` do `Scene` só aceita uma **classe**, e o renderizador constrói a câmera com uma chamada `camera_class()` sem argumentos — para fazer os parâmetros do construtor chegarem você precisa usar `functools.partial(ThreeDCamera, ...)` ou uma subclasse que sobrescreva os padrões (os exemplos usam `partial`).

Observe também a distinção: o parâmetro de "orientação de câmera angular padrão" no construtor do `ThreeDScene` (`default_angled_camera_orientation_kwargs`) é **armazenado mas não utilizado** (ambos os motores renderizam uma visão frontal, veja a página [ThreeDScene](../Cenas-especiais/02-ThreeDScene-cena-3D.md)), então não o confunda com os `phi`/`theta` próprios do `ThreeDCamera`.

#### Exemplo: class ThreeDCamera (parâmetros do construtor)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #"camera_class" só aceita uma classe (o renderizador a chama sem argumentos para construir a câmera),
        #parâmetros do construtor precisam ser embrulhados em functools.partial para chegar
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #legenda no topo
        self.camera.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela para que ele não gire com a câmera
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cube, cap)   #adiciona os eixos, o cubo e o título à cena
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge: a visão já está inclinada
        win.play(Wait(1.2))   #segura 1.2s: a visão inicial dos parâmetros do construtor tem efeito direto
        win.close()   #fecha a janela RTM


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #também passa "light_source_start_point" ao construtor com partial: a luz vira para a parte superior-direita-frontal
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #legenda no topo
        self.camera.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cube, cap)   #adiciona os eixos, o cubo e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define explicitamente a visão de volta ao ângulo do trecho anterior, para comparar apenas a iluminação
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge: suas faces clara/escura são opostas às do trecho anterior
        win.play(Wait(1.0))   #segura 1.0s
        win.close()   #fecha a janela RTM


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #legenda no topo
        self.camera.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cube, cap)   #adiciona os eixos, o cubo e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge: as faces têm brilhos diferentes
        win.play(Wait(0.7))   #segura 0.7s
        self.camera.should_apply_shading = False   #desliga o sombreamento: todas as faces ficam da mesma cor
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #troca o texto da legenda de acordo
        win.play(Wait(1.0))   #segura 1.0s para ver a cor plana
        win.close()   #fecha a janela RTM
```

O que este código faz: três trechos contrastantes.

- o trecho 1 usa apenas o parâmetro de construtor `partial(ThreeDCamera, phi=70°, theta=-60°)` para definir uma visão inclinada — com **nenhuma** chamada `set_camera_orientation`, a imagem já está inclinada desde o início, provando que os parâmetros de construtor de visão do `ThreeDCamera` realmente funcionam.
- o trecho 2 inverte a fonte de luz do padrão "inferior-esquerda-traseira" para "superior-direita-frontal" (`9*UP + 7*RIGHT + 10*OUT`), redefine a visão para o mesmo ângulo com uma chamada explícita, e compara apenas a iluminação: as faces clara/escura do cubo se invertem completamente.
- o trecho 3 demonstra `should_apply_shading`: a primeira metade tem faces com brilhos diferentes (sombreamento ligado), e após desligá-lo no meio todas as faces ficam do mesmo azul (cor plana).

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> Nota:
>
> - uma conclusão verificada por extração de quadros: os parâmetros de construtor `phi`/`theta`/`gamma`/`zoom` próprios do `ThreeDCamera` **também têm efeito** sob RTM e ManimCE (trecho 1); o que é realmente "armazenado mas não utilizado" é `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` do lado do `ThreeDScene`.
> - mesmo assim, no uso cotidiano ainda é melhor chamar explicitamente `self.set_camera_orientation(...)` em `construct` — isso não depende da cadeia de construtores e é o mais direto e fácil de alterar.
> - `shading_factor`/`default_distance` são parâmetros mortos em 0.21, então não se preocupe em ajustá-los.
> - `MLWindow(w, h)` entrega exatamente o tamanho pedido; combinações válidas mas não testadas imprimem uma linha de aviso.

### Parâmetros de visão do ThreeDCamera (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| Parâmetro / Retorno | Tipo | Descrição |
| --- | --- | --- |
| `value` (os cinco `set_*`) | `float` | **aceita** qualquer número: `set_phi`/`set_theta`/`set_gamma` em radianos (frequentemente com `DEGREES`), `set_zoom` um multiplicador, `set_focal_distance` uma unidade de comprimento; todos têm efeito **imediatamente** (sem animação) |
| os cinco `get_*` | `float` | leem de volta a visão atual, retornam um `float` |
| `get_value_trackers()` | `list[ValueTracker]` | retorna os 5 trackers `[phi, theta, focal_distance, gamma, zoom]`; `animate`ar um tracker é uma mudança de visão animada |

#### Exemplo: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #legenda no topo
        cam.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #leituras dos cinco parâmetros de visão
        cam.add_fixed_in_frame_mobjects(info)   #fixa também as leituras à tela
        self.add(axes, cube, cap, info)   #adiciona os eixos, o cubo, o título e as leituras à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge
        cam.set_focal_distance(18.0)   #altera a distância focal: tem efeito imediatamente
        cam.set_zoom(1.15)   #altera o zoom: tem efeito imediatamente
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #atualiza as leituras
        win.play(Wait(1.2))   #segura 1.2s para ver a imagem ampliada
        win.close()   #fecha a janela RTM


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #legenda no topo
        cam.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cube, cap)   #adiciona os eixos, o cubo e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        trackers = cam.get_value_trackers()   #5 ValueTrackers: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #anima o tracker de theta: a câmera orbita
        win.play(Wait(0.6))   #segura 0.6s e encerra
        win.close()   #fecha a janela RTM


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   #um cubo azul como referência
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #legenda no topo
        cam.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cube, cap)   #adiciona os eixos, o cubo e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        win.play(FadeIn(cube), run_time=0.5)   #o cubo surge
        cam.set_phi(0.6)   #altera o ângulo polar: tem efeito imediatamente, uma visão de cima mais rasa
        cam.set_gamma(0.25)   #altera o ângulo de rolagem: tem efeito imediatamente, a imagem rola em torno do eixo de visão
        win.play(Wait(1.2))   #segura 1.2s para ver a visão após o salto
        win.close()   #fecha a janela RTM
```

O que este código faz: cada trecho demonstra um tipo de uso.

- o trecho 1 lê os cinco parâmetros de visão na tela; as duas linhas `set_focal_distance(18.0)` + `set_zoom(1.15)` **imediatamente** aproximam a imagem — as leituras se atualizam em sincronia para `zoom=1.15 focal=18.0`.
- o trecho 2 brinca com os trackers: `get_value_trackers()` retorna os 5 `ValueTracker`s na ordem `[phi, theta, focal_distance, gamma, zoom]`; animar o índice 1, o tracker de theta, faz a câmera orbitar a cena suavemente.
- o trecho 3 demonstra um salto instantâneo de visão: `set_phi(0.6)` faz a câmera olhar para baixo mais rasamente e `set_gamma(0.25)` rola a imagem em torno do eixo de visão; ambas as linhas têm efeito em um passo, sem animação de transição.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> Nota:
>
> - todos os `set_*` são saltos instantâneos; para uma transição suave, ou `animate` um tracker (trecho 2) ou use o `move_camera` do `ThreeDScene` (veja a página [ThreeDScene](../Cenas-especiais/02-ThreeDScene-cena-3D.md)).
> - um tracker é um `ValueTracker` comum e também pode entrar em um `AnimationGroup` e ser reproduzido junto com outras animações.
> - ângulos são sempre radianos — quer você escreva `0.6` à mão ou `70 * DEGREES`, ambos são valores em radianos.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | os objetos a fixar (ou desafixar) |
| `use_static_center_func` | `bool` | `False` | apenas `add_fixed_orientation_mobjects`: fixa o centro de rotação ao centro no momento da chamada (economizando um cálculo `get_center` por quadro) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | apenas `add_fixed_orientation_mobjects`: um centro de rotação personalizado para o travamento de orientação |

**Retorna**: nenhum deles retorna nada. `add_fixed_in_frame_mobjects` **fixa o objeto à tela** (tanto a posição quanto a orientação são travadas, e ele não se move por mais que a câmera gire; bom para títulos e fórmulas em uma cena 3D); `add_fixed_orientation_mobjects` trava apenas a **orientação** (o objeto ainda fica no espaço 3D e segue a perspectiva, mas não vira completamente como um objeto 3D comum); `remove_*` desfaz.

#### Exemplo: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #move_camera chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        cube = Cube(side_length=1.2).set_color(BLUE)   #um cubo azul como referência
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #um título demonstrando a fixação à tela
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #um rótulo demonstrando o travamento de orientação
        tag.next_to(cube, UP)   #posiciona o rótulo no espaço 3D acima do cubo
        cam.add_fixed_in_frame_mobjects(title)   #título: tanto posição quanto orientação travadas à tela
        title.to_edge(UP)   #move o título para o topo da imagem
        cam.add_fixed_orientation_mobjects(tag)   #rótulo: apenas a orientação é travada, a posição permanece no espaço 3D
        self.add(axes, cube, tag, title)   #adiciona os quatro objetos à cena: o add_fixed_* da câmera só registra o modo de desenho, ele não adiciona por você
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #define a visão explicitamente
        win.play(Wait(0.8))   #segura 0.8s para ver as posições dos dois objetos
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #orbita 90°: o título não se mexe, o rótulo se move com o cubo pela imagem
        win.play(Wait(0.4))   #segura 0.4s
        cam.remove_fixed_in_frame_mobjects(title)   #desfaz a fixação à tela
        cam.remove_fixed_orientation_mobjects(tag)   #desfaz o travamento de orientação
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #orbita mais uma vez: ambos os objetos se tornam objetos 3D comuns
        win.play(Wait(0.4))   #segura 0.4s e encerra
        win.close()   #fecha a janela RTM
```

O que este código faz: coloca um rótulo verde no espaço 3D acima do cubo e fixa um título amarelo ao topo da tela, então `move_camera` orbita 90°: o título não se mexe, e o rótulo se move com o cubo pela imagem mantendo sua orientação sem tombar.

Então `remove_fixed_*` libera ambos os travamentos e orbita mais uma vez — desta vez ambos os textos se tornam objetos 3D comuns e se inclinam junto com a visão. A diferença entre travado e não travado é óbvia.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> Nota:
>
> - **o `add_fixed_*` da câmera só registra o modo de desenho; ele não adiciona o objeto à cena por você** — esqueça `self.add` e ele nem aparecerá (é por isso que o exemplo coloca deliberadamente o título em `self.add` também); `ThreeDScene` também tem métodos de cena de mesmo nome, e essa versão adiciona por você ao mesmo tempo, então escolha uma das duas entradas.
> - a posição de um objeto com orientação travada ainda está no espaço 3D, e a inclinação da perspectiva o faz parecer um pouco inclinado; isso é normal.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | o(s) ponto(s) 3D a projetar (uma única coordenada ou um array de coordenadas) |

**Retorna**: coordenadas de tela projetadas de acordo com a **visão atual** (um array `[x, y, z]`; `project_points` retorna uma linha por ponto). Frequentemente usado para converter uma posição 3D em coordenadas de tela para anotações.

#### Exemplo: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #legenda no topo
        cam.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, cap)   #adiciona os eixos e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        p1 = cam.project_point(ORIGIN)   #a coordenada projetada da origem
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #as coordenadas projetadas dos três pontos
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #coloca o resultado da projeção na tela
        cam.add_fixed_in_frame_mobjects(info)   #fixa as leituras à tela
        self.add(info)   #adiciona as leituras à cena
        win.play(Wait(1.2))   #segura 1.2s para ver os valores da projeção
        win.close()   #fecha a janela RTM


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o à janela primeiro
        cam = self.camera   #o ThreeDCamera embutido do ThreeDScene
        axes = ThreeDAxes()   #os eixos 3D padrão
        near = Cube(side_length=1.2).set_color(BLUE)   #o cubo próximo
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #o cubo distante
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #legenda no topo
        cam.add_fixed_in_frame_mobjects(cap)   #fixa o título à tela
        cap.to_edge(UP)   #move o título para o topo da imagem
        self.add(axes, near, far, cap)   #adiciona os eixos, os dois cubos e o título à cena
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #define a visão explicitamente
        cam.set_focal_distance(6.0)   #aproxima a distância focal: perspectiva mais forte, para que a diferença entre as duas projeções apareça
        win.play(FadeIn(near, far), run_time=0.5)   #os dois cubos surgem
        win.play(Wait(0.8))   #segura 0.8s para ver a projeção comum
        cam.exponential_projection = True   #muda para projeção exponencial: objetos distantes não são mais superampliados
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #troca o texto da legenda de acordo
        win.play(Wait(1.0))   #segura 1.0s para comparar
        win.close()   #fecha a janela RTM
```

O que este código faz: o trecho 1 projeta a origem e os dois vetores unitários `RIGHT` e `UP` em coordenadas de tela e os imprime — note que a projeção é calculada para a **visão atual**, então só faz sentido perguntar depois que a visão inclinada está definida.

O trecho 2 puxa a distância focal para 6.0 para reforçar a perspectiva; a primeira metade é projeção comum (perspectiva linear, onde o cubo verde distante é exageradamente ampliado), e no meio `exponential_projection` é mudado para `True` e o objeto distante imediatamente encolhe de volta a um tamanho normal — essa é a diferença entre as duas fórmulas de projeção.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> Nota:
>
> - `project_*` retorna coordenadas sob a matriz de projeção atual, e os valores mudam assim que a visão gira — as leituras e a imagem sempre se alinham.
> - `exponential_projection` tem efeito assim que é atribuído em tempo de execução, e quanto menor a distância focal (mais forte a perspectiva) mais óbvia é a diferença entre as duas projeções; a projeção linear padrão já é boa o suficiente, e a projeção exponencial vale a pena ser considerada apenas para cenas profundas ultra-amplas.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | os objetos a capturar |
| `**kwargs` | `Any` | — | repassado para `get_mobjects_to_display` |

**Retorna**: nada. Semântica original: primeiro atualiza a matriz de rotação para a visão atual, depois "dispara" os objetos para o array de pixels da câmera.

**Sem vídeo**: este é o ponto de entrada da pipeline de captura de pixels do Cairo; o RTM usa renderização vetorial Vulkan e não tem array de pixels para disparar, o mesmo que a família `capture_*` na página [Camera](01-Camera-a-câmera-base-do-Cairo.md).

Entre os demais métodos de baixa frequência, `get_rotation_matrix` (a matriz de rotação 3×3 atual) e `project_*` acima são cálculos puros e sempre disponíveis; veja as seções correspondentes para `add_fixed_*`.

---

Veja também: [ThreeDScene](../Cenas-especiais/02-ThreeDScene-cena-3D.md), [Camera](01-Camera-a-câmera-base-do-Cairo.md), [MovingCamera](02-MovingCamera-a-câmera-móvel.md), [Fundamentos do Scene](../Cenas/01-Fundamentos-de-cena.md)
