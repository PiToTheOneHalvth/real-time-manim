# ThreeDScene (cena 3D)

Uma cena com controle de visão 3D: ela troca `Scene` por uma `ThreeDCamera` e permite alterar a visão (`phi` / `theta` / `gamma`), o zoom (`zoom`) e o centro do quadro a qualquer momento, além da rotação ambiente, do balanço de ilusão 3D, da família fixa que prende objetos à tela, e da subclasse aprimorada `SpecialThreeDScene`. Os ângulos são sempre em **radianos** (`70 * DEGREES` é 70°).

No RTM tudo isso é renderizado e verificado como funcional; observe que ambos os parâmetros de "visão" do construtor são apenas armazenados e não têm efeito por si só (veja o exemplo 1).

## Parâmetros

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | classe da câmera. **Você pode passar**: `ThreeDCamera` (padrão); **não recomendado** trocá-la — todo `phi`/`theta`/`gamma`/`zoom` abaixo funciona com base nas propriedades da `ThreeDCamera` |
| `ambient_camera_rotation` | `dict \| None` | `None` | **armazenado mas não utilizado**: no formato `{"theta": 0.15}`; o upstream apenas o pendura em `self.ambient_camera_rotation`, nada na biblioteca inteira o lê, e nos testes o quadro não se mexe; para rotacionar, chame `begin_ambient_camera_rotation()` em `construct` (exemplo 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **armazenado, usado só depois**: ele também é armazenado primeiro e só é lido e aplicado quando `set_to_default_angled_camera_orientation()` é chamado (exemplo 1); para definir um ângulo diretamente, use `set_camera_orientation` |
| `**kwargs` | `Any` | — | repassado para `Scene.__init__` (`random_seed` e assim por diante, veja [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)) |

> **Retorna**: nada (constrói uma instância).

O método companheiro (o único lugar que lê `default_angled_camera_orientation_kwargs`):

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

Ele entrega o dicionário armazenado da visão angulada (`kwargs` pode sobrescrever na hora, por exemplo `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) a `set_camera_orientation`; **retorna**: nada.

#### Exemplo: alterando os parâmetros do construtor

Sem nada passado, a visão inicial é na verdade **de frente** (`phi=0°`, `theta=0°`; o ângulo oblíquo clássico não aparece por si só). Ambos os parâmetros de visão do construtor são armazenados mas não utilizados — `default_angled_camera_orientation_kwargs` espera por `set_to_default_angled_camera_orientation()` antes de se aplicar, e no upstream simplesmente ninguém lê `ambient_camera_rotation`.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos da cena chamam self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   # um cubo azul como referência
        cap = Text("", font_size=30, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela para que ele fique de frente para o observador independentemente de como a visão gire
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, cube, cap)   # adiciona os eixos, o cubo e o título à cena
        say(cap, "default phi=0° theta=0°")   # nada passado: o início é a visão de frente
        win.play(FadeIn(cube), run_time=0.5)   # faz o cubo aparecer com fade in
        win.play(Wait(1.4))   # pausa de 1,4s para ver a visão padrão
        self.set_to_default_angled_camera_orientation()   # aplica a visão angulada padrão armazenada {phi:70°, theta:-135°}
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # salta para a visão oblíqua clássica do manim
        win.close()   # fecha a janela RTM


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # o parâmetro do construtor é apenas armazenado em self.default_angled_camera_orientation_kwargs; ninguém o usa por conta própria
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos da cena chamam self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   # um cubo azul como referência
        cap = Text("", font_size=30, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, cube, cap)   # adiciona os eixos, o cubo e o título à cena
        say(cap, "ctor kwarg stored ... view unchanged")   # um parâmetro do construtor foi passado, mas ninguém o lê
        win.play(FadeIn(cube), run_time=0.5)   # faz o cubo aparecer com fade in
        win.play(Wait(1.4))   # ainda a visão de frente: passar o parâmetro sozinho não tem efeito
        self.set_to_default_angled_camera_orientation()   # só chamar este método o lê e o aplica
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # desta vez salta para o phi=60° theta=-45° personalizado
        win.close()   # fecha a janela RTM


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # este parâmetro do construtor também é apenas armazenado em self.ambient_camera_rotation; ninguém na biblioteca o lê (o upstream é assim)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos da cena chamam self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   # um cubo azul como referência
        cap = Text("", font_size=30, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, cube, cap)   # adiciona os eixos, o cubo e o título à cena
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # define primeiro uma visão oblíqua para você conseguir perceber se ela gira
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # faz o cubo aparecer com fade in
        win.play(Wait(1.5))   # o quadro não se mexe: ninguém lê este parâmetro
        self.begin_ambient_camera_rotation(rate=0.15)   # a rotação ambiente só funciona pelo método
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # agora ele começa a girar
        self.stop_ambient_camera_rotation()   # para
        win.play(Wait(0.3))   # pausa de 0,3s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: três clipes em sequência, todos sobre parâmetros do construtor.

- O primeiro não passa nada, começa de frente e então chama `set_to_default_angled_camera_orientation()` para saltar para a visão oblíqua clássica armazenada (70° / -135°).
- O segundo passa um `{phi: 60°, theta: -45°}` personalizado no momento da construção, e o quadro **ainda não se move** (o parâmetro sozinho não é usado) até o mesmo método ser chamado, o que salta para o ângulo personalizado.
- O terceiro passa `ambient_camera_rotation={"theta": 0.15}` e o quadro não se mexe, então troca para chamar `begin_ambient_camera_rotation()` e ele começa a girar — um controle que prova que ambos os parâmetros são "armazenados mas não utilizados".

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> Nota: parâmetros do construtor não fazerem efeito é comportamento existente do `manim` 0.21 upstream; a renderização por linha de comando e o RTM são exatamente iguais, então não é um problema do RTM.
>
> No uso diário, a forma mais direta de definir uma visão oblíqua é `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` em `construct`; o propósito de `default_angled_camera_orientation_kwargs` é "predefinir um passo e voltar a ele a qualquer momento".
>
> O parâmetro `ambient_camera_rotation` pode ser ignorado de vez; a rota correta para a rotação ambiente é `begin_ambient_camera_rotation()` do exemplo 3.

### set_camera_orientation / move_camera

`set_camera_orientation` define a visão **instantaneamente** (sem animação, um salto de um quadro); `move_camera` move **com animação** (ele chama `self.play(...)` internamente, então no RTM você precisa definir `self.play = win.play` primeiro). Os parâmetros significam o mesmo em ambos, e qualquer parâmetro passado como `None` permanece inalterado.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (inalterado) | ângulo polar (radianos): `0` = de cima para baixo a partir da frente, `70 * DEGREES` ≈ a visão oblíqua clássica; **aceita** qualquer valor em radianos |
| `theta` | `float \| None` | `None` (inalterado) | azimute (radianos): quanto rotacionar em torno do eixo vertical, o valor clássico é `-135 * DEGREES` |
| `gamma` | `float \| None` | `None` (inalterado) | ângulo de rolagem (radianos): o quadro "inclina a cabeça" em torno do eixo de visão; **não recomendado** torná-lo grande, ou o texto fica de cabeça para baixo |
| `zoom` | `float \| None` | `None` (inalterado, ou seja, `1.0`) | fator de zoom: `>1` aproxima, `<1` afasta; **aceita** comumente `0.5` ~ `3`, muito grande e só resta preto |
| `focal_distance` | `float \| None` | `None` (inalterado) | distância focal (intensidade da perspectiva), normalmente deixe vazio, só ajuste junto com `zoom` |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (centro do quadro) | move o centro do quadro para algum objeto ou coordenada; **aceita** um mobject ou `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | apenas em `move_camera`: outras animações tocadas **ao mesmo tempo** que o movimento da câmera |
| `**kwargs` | `Any` | — | apenas em `move_camera`: repassado para `self.play` (por exemplo `run_time=1.2`); `set_camera_orientation` não tem animação, então passá-lo não faz nada |

> **Retorna**: nada.

#### Exemplo: alterando `set_camera_orientation` / `move_camera`

`set_camera_orientation` chega em um passo e `move_camera` desliza suavemente; um exemplo percorre cinco pontos de entrada — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — e redefine tudo no final.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   # um cubo azul como referência
        cap = Text("", font_size=30, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, cube, cap)   # adiciona os três objetos à cena

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # salta instantaneamente para uma nova visão, sem animação
        win.play(Wait(0.8))   # pausa de 0,8s para ver o resultado

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # anima a órbita até o novo phi/theta
        win.play(Wait(0.3))   # pausa de 0,3s

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # rola o quadro em 25° em torno do eixo de visão
        win.play(Wait(0.3))   # pausa de 0,3s

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # aproxima para 1,8x
        win.play(Wait(0.3))   # pausa de 0,3s

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # move o centro do quadro para o cubo
        win.play(Wait(0.6))   # pausa de 0,6s

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # redefine phi/theta/gamma/zoom em um passo
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # pausa de 0,5s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro usa `set_camera_orientation` para saltar em um quadro para uma visão de cima com `phi=30°`, depois usa `move_camera` para deslizar até `70°/-45°`, e então o mesmo `move_camera` demonstra três parâmetros "locais" por vez: `gamma` rola o quadro em 25°, `zoom=1.8` aproxima, e `frame_center=cube` move o centro do quadro para o cubo (os dois primeiros não movem o centro, este não altera o zoom).

Por fim, um único `set_camera_orientation` redefine `phi`/`theta`/`gamma`/`zoom`/`frame_center` de uma só vez, e a câmera volta à visão oblíqua completa clássica.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> Nota: `set_camera_orientation` não tem animação (um salto de um quadro); para uma transição suave use `move_camera`. `move_camera` chama `self.play` internamente, então no RTM você precisa escrever `self.play = win.play` primeiro, ou a câmera não se moverá. Os ângulos são todos em radianos, então `25 * DEGREES` é 25°.
>
> Ao redefinir, não esqueça de `frame_center=ORIGIN` — só com `phi/theta`, o centro do quadro que você moveu antes permanece onde estava.
>
> Além disso: o **parâmetro do construtor** `zoom` sempre funcionou, mas `move_camera(zoom=…)` / `set_zoom` em tempo de execução só passaram a ter efeito real no RTM em 2026-10-17 (antes disso `camera_state` lia `camera.zoom`, um atributo morto de escrita única da `ThreeDCamera`, enquanto a animação movia `zoom_tracker` / `get_zoom`), então o zoom `zoom=1.8` deste clipe não tinha efeito na época; esta entrada foi escrita após a correção.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

A rotação ambiente gira continuamente em torno de um eixo (um valor negativo a inverte), e o giro só avança "durante a reprodução", então combiná-la com `Wait` produz a transição orbitante familiar; a rotação de ilusão 3D oscila levemente em torno da visão atual para criar uma sensação de profundidade.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (rotação de ilusão `1`) | radianos girados por segundo / velocidade da oscilação; **aceita** qualquer número real, o exemplo usa `0.15`, `0.2`; um valor negativo a inverte |
| `about` | `str` | `"theta"` | em torno de qual eixo girar: um de `"theta"` (órbita em torno do eixo vertical), `"phi"` (arfagem), `"gamma"` (rolagem) |
| `origin_phi` | `float \| None` | `None` (usa o valor atual) | o ângulo polar em torno do qual a ilusão oscila, normalmente deixe vazio |
| `origin_theta` | `float \| None` | `None` (usa o valor atual) | o azimute em torno do qual a ilusão oscila, normalmente deixe vazio |

> **Retorna**: nada (o `about` de `stop_*` e `begin_*` deve vir em pares).

#### Exemplo: alterando a rotação ambiente / ilusão 3D

A rotação ambiente gira continuamente em torno de um eixo, e enquanto gira o quadro precisa estar "em reprodução" (no RTM isso significa durante `win.play(Wait(...))`); a ilusão 3D oscila levemente em torno da visão atual.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # os métodos da cena chamam self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.5).set_color(BLUE)   # um cubo azul como referência
        cap = Text("", font_size=30, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, cube, cap)   # adiciona os três objetos à cena
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # define primeiro uma visão oblíqua

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # orbita continuamente em torno do eixo vertical, 0,15 radianos por segundo
        win.play(Wait(1.6))   # continua esperando enquanto gira, para que o quadro siga rotacionando
        self.stop_ambient_camera_rotation()   # para (o about deve corresponder ao passado em begin)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # troca para girar na direção do ângulo polar
        win.play(Wait(1.6))   # continua esperando enquanto gira
        self.stop_ambient_camera_rotation(about="phi")   # para

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # oscila levemente em torno da visão atual para uma sensação de profundidade
        win.play(Wait(1.6))   # continua esperando enquanto oscila
        self.stop_3dillusion_camera_rotation()   # para
        win.play(Wait(0.3))   # pausa de 0,3s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro define a câmera para uma visão oblíqua, depois inicia três segmentos de rotação: o primeiro orbita continuamente em torno do eixo vertical (`about="theta"`) por 1,6 segundo e para; o segundo troca para `about="phi"` e gira na direção da arfagem por mais 1,6 segundo, e o `stop` recebe o mesmo `about` de volta; o terceiro inicia a rotação de ilusão 3D (`rate=1`), o quadro oscila levemente em torno da visão atual para dar sensação de profundidade, e por fim ela para e finaliza.

Durante todo o tempo, o título superior permanece de frente para o observador porque está preso à tela.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> Nota: o `about` de `stop_*` deve corresponder ao passado em `begin_*` (`theta` e `phi` param cada um o seu; passe o errado e não para).
>
> A rotação só avança "durante a reprodução", o que no RTM significa que ela gira durante esperas como `win.play(Wait(1.6))` — não troque para uma forma que não entre no loop de reprodução. O parâmetro do construtor `ambient_camera_rotation` não tem esse efeito (veja o exemplo 1); para rotacionar você deve chamar o método.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` "prende" um objeto à tela (tanto a posição quanto a orientação são travadas, então ele não se move por mais que a câmera gire — bom para títulos e fórmulas em uma cena 3D); `add_fixed_orientation_mobjects` trava apenas a **orientação** (o texto sempre fica de frente para a câmera, mas sua posição continua no espaço 3D e se desloca com a perspectiva da câmera); `remove_*` libera o travamento correspondente.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | os objetos a prender (ou liberar); vários podem ser passados de uma vez |
| `**kwargs` | `Any` | — | apenas em `add_fixed_orientation_mobjects`: `use_static_center_func: bool`, `center_func: Callable`, que controlam o algoritmo do ponto central do travamento de orientação, normalmente deixe vazio |

> **Retorna**: nada.

#### Exemplo: alterando `add_fixed_in_frame_mobjects`

Dois objetos na mesma cena: o título usa `fixed_in_frame` (posição e orientação ambas travadas) e o rótulo usa `fixed_orientation` (apenas a orientação); após orbitar uma vez eles são liberados e ambos imediatamente voltam a ser objetos 3D comuns.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        axes = ThreeDAxes()   # eixos 3D padrão
        cube = Cube(side_length=1.2).set_color(BLUE)   # um cubo azul como referência
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # título demonstrando a fixação à tela
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # rótulo demonstrando o travamento de orientação
        tag.next_to(cube, UP)   # coloca o rótulo acima do cubo no espaço 3D
        self.add_fixed_in_frame_mobjects(title)   # título: posição e orientação ambas travadas à tela
        title.to_edge(UP)   # move o título para o topo do quadro
        self.add_fixed_orientation_mobjects(tag)   # rótulo: apenas a orientação travada, posição ainda no espaço 3D
        self.add(axes, cube, tag)   # adiciona os eixos, o cubo e o rótulo à cena (o título já está preso)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # define uma visão oblíqua
        win.play(Wait(0.8))   # pausa de 0,8s para ver a posição dos dois objetos

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # orbita 90°: o título não se mexe, o rótulo se move com o cubo no quadro
        win.play(Wait(0.4))   # pausa de 0,4s

        self.remove_fixed_in_frame_mobjects(title)   # libera a fixação à tela
        self.remove_fixed_orientation_mobjects(tag)   # libera o travamento de orientação
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # orbita mais uma vez: ambos os objetos se tornam objetos 3D comuns e inclinam com a visão
        win.play(Wait(0.4))   # pausa de 0,4s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro define uma visão oblíqua para ver o estado inicial dos dois objetos — o título amarelo preso ao topo da tela, o rótulo verde pendurado acima do cubo no espaço 3D.

O primeiro `move_camera` orbita 90°: o título não se mexe (está preso), enquanto o rótulo desloca sua posição no quadro junto com o cubo (porque sua posição ainda está no espaço 3D). Depois ambos os travamentos são liberados, e na segunda órbita ambos se tornam objetos 3D comuns e inclinam com a visão, girando juntos para as costas.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> Nota: `add_fixed_in_frame_mobjects` adiciona o objeto **diretamente à cena**, então não é preciso `self.add(...)` de novo (é por isso que o título não aparece entre os argumentos de `self.add` no exemplo); `remove_*` apenas libera o travamento, e o objeto permanece na cena.
>
> Para texto que deve "sempre ficar de frente para a câmera mas ainda ser empurrado pela perspectiva" (como um rótulo preso a um objeto) use `fixed_orientation`; para algo completamente imóvel (títulos, legendas) use `fixed_in_frame`.

### class SpecialThreeDScene

Uma `ThreeDScene` aprimorada: o sombreamento e a projeção exponencial vêm ativados por padrão, e ela traz seus próprios parâmetros padrão para um conjunto de eixos 3D e uma esfera.

Métodos companheiros: `get_axes()` constrói eixos 3D, `get_sphere(**kwargs)` constrói uma esfera, `get_default_camera_position()` retorna o dicionário da visão padrão, e `set_camera_to_default_position()` redefine a câmera para a visão oblíqua padrão.

> O `manim` 0.21 upstream tem **três bugs** nesta subclasse (ela lê `self.renderer` durante a construção, o `three_d_axes_config` padrão contém o removido `tick_frequency`, e `get_axes` usa o removido `axis.tick_marks`); herdá-la como está quebra também na renderização por linha de comando.
>
> O exemplo fornece três soluções alternativas; copie-as e a renderização funciona.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | corta os eixos no raio da esfera (em vez de estendê-los para sempre); **aceita** `False` para deixar os eixos atravessarem a esfera |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | sombreamento + projeção exponencial; normalmente deixe como está |
| `three_d_axes_config` | `dict` | veja o código-fonte | os parâmetros de `get_axes()`; o padrão upstream contém o defunto `tick_frequency`, então o exemplo substitui por seu próprio `AXIS_CFG` |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | os parâmetros padrão de `get_sphere()`, que `get_sphere(**kwargs)` pode sobrescrever na hora |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | a visão oblíqua padrão própria da subclasse (observe que é `-110°`, não o `-135°` armazenado por `ThreeDScene`) |
| `low_quality_config` | `dict` | veja o código-fonte | **não vale a pena se preocupar**: é a configuração de substituição que o ManimCE usa para a faixa `-ql`, e o RTM não tem faixas, então o campo não é lido |
| `**kwargs` | `Any` | — | repassado para `ThreeDScene.__init__` |

> **Retorna**: nada (constrói uma instância).

#### Exemplo: alterando `SpecialThreeDScene`

`SpecialThreeDScene` traz eixos cortados, uma esfera translúcida e sua própria visão padrão; as três soluções alternativas correspondem aos três bugs upstream e estão escritas nos comentários.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# bug 2 do manim 0.21 upstream: o tick_frequency no three_d_axes_config padrão
# não existe mais no NumberLine do 0.21, então passá-lo como está gera TypeError; remova essa entrada
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # bug 1 do manim 0.21 upstream: SpecialThreeDScene lê self.renderer
        # antes de super().__init__(), então coloque um substituto que carregue apenas camera_config
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # substitui a configuração de eixos padrão que carrega tick_frequency

    def get_axes(self):
        # bug 3 do manim 0.21 upstream: NumberLine não tem mais um atributo tick_marks,
        # então use get_tick_marks() no lugar; o resto é palavra por palavra do código-fonte do manim
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # move_camera chama self.play internamente, então conecte-o à janela primeiro
        axes = self.get_axes()   # construídos a partir de three_d_axes_config; os eixos são cortados no raio da esfera
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # os padrões de sphere_config: radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # título superior
        self.add_fixed_in_frame_mobjects(cap)   # prende o título à tela
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(axes, sphere, cap)   # adiciona os eixos, a esfera e o título à cena
        self.set_camera_to_default_position()   # volta para default_angled_camera_position (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # imprime a visão padrão no console
        win.play(Wait(0.8))   # pausa de 0,8s para ver a visão oblíqua padrão
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # orbita para mostrar a sensação de profundidade
        win.play(Wait(0.4))   # pausa de 0,4s e finaliza
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro contorna os bugs upstream com três soluções alternativas (um substituto de `renderer`, remover `tick_frequency`, sobrescrever `get_axes`), depois constrói os eixos "cortados no raio da esfera" e a esfera translúcida a partir do config, e prende o título.

`set_camera_to_default_position()` retorna à visão oblíqua padrão própria desta subclasse (o console também imprime o conteúdo de `get_default_camera_position()`), e após uma pausa de 0,8 segundo `move_camera` orbita uma vez para mostrar a sensação de profundidade.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> Nota: as três soluções alternativas são necessárias (o substituto de `self.renderer`, remover `tick_frequency`, `get_tick_marks()`); faltando qualquer uma delas, quebra, então basta copiá-las — não são patches específicos do RTM, e a renderização comum por linha de comando também precisa delas.
>
> A visão padrão de `SpecialThreeDScene` é `phi=70° theta=-110°`, que não é a mesma que o `-135°` armazenado no construtor de `ThreeDScene`, então não as misture.
>
> `low_quality_config` existe para a faixa de baixa qualidade `-ql` do ManimCE; o RTM não tem faixas, então este campo nunca é lido.

---

Veja também: [ThreeDCamera](../Câmeras/03-ThreeDCamera-a-câmera-3D.md), [MovingCameraScene](01-MovingCameraScene-pan-e-zoom-da-câmera.md), [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)
