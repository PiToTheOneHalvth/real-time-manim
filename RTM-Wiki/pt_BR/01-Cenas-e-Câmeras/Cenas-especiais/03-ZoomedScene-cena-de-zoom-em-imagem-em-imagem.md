# ZoomedScene (cena de zoom em imagem em imagem)

Uma cena de zoom em imagem em imagem: uma subclasse de `MovingCameraScene` com uma "câmera de zoom" embutida (`self.zoomed_camera`, ela própria uma `MovingCamera`) e uma janela pequena que mostra o resultado ampliado (`self.zoomed_display`); `setup()` cria ambos os objetos automaticamente.

Depois que o zoom é ativado, a janela pequena continua mostrando o que a câmera de zoom captura — coloque o quadro de visualização sobre um alvo pequeno e esse alvo cresce na janela. Nos testes RTM, toda a cadeia de imagem em imagem funciona (incluindo a animação de entrada com `animate=True` e o sequenciamento manual).

## Parâmetros

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | classe da câmera principal. **Não recomendado** alterar: registrar a janela pequena na câmera principal depende de `add_image_mobject_from_camera` do `MultiCamera` |
| `zoomed_display_height` | `float` | `3` | altura da janela de zoom (espaço de tela, sem relação proporcional com o quadro principal); **aceita** qualquer número positivo |
| `zoomed_display_width` | `float` | `3` | largura da janela de zoom; **aceita** qualquer número positivo, o exemplo 2 usa `4` |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | coordenada central da janela pequena; quando `None` (o padrão), ela é posicionada por `corner`, normalmente deixe vazio |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | em qual canto a janela pequena fica; **aceita** `UP + RIGHT` (canto superior direito, padrão), `DOWN + LEFT` (canto inferior esquerdo) e outras combinações de direção |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | espaço entre a janela pequena e o canto; **aceita** números positivos, o exemplo 2 usa `0.3` |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | configuração da câmera de zoom (quadro de visualização), normalmente não altere |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | configuração do `ImageMobject` da imagem da janela pequena, normalmente deixe vazio |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | posição inicial do quadro de visualização do zoom (decide o que é ampliado logo após ser ativado); você pode alterá-la, mas os exemplos a movem no lugar com `frame.move_to()` |
| `zoom_factor` | `float` | `0.15` | o inverso do fator de zoom: tamanho do quadro de visualização = janela pequena × `zoom_factor`, então **quanto menor, maior o zoom**; **aceita** `0.05` ~ `0.5`, os exemplos contrastam `0.15` e `0.08` |
| `image_frame_stroke_width` | `float` | `3` | largura do contorno da borda branca da janela pequena; **aceita** `0` (sem borda) ~ `6` |
| `zoom_activated` | `bool` | `False` | **não recomendado definir manualmente**: gerenciado por `activate_zooming()`; defini-lo como `True` manualmente apenas pula a etapa de registro e falha por completo |
| `**kwargs` | `Any` | — | repassado para `MovingCameraScene.__init__` (o quadro de visualização etc., veja [MovingCameraScene](01-MovingCameraScene-pan-e-zoom-da-câmera.md)) |

> **Retorna**: nada (constrói uma instância).

#### Exemplo: alterando os parâmetros do construtor

A mesma cena e o mesmo conjunto de animações, com apenas quatro parâmetros do construtor trocados: o passo padrão (`0.15`, `3×3`, canto superior direito) e um mais agressivo (`0.08`, `4×2.5`, canto inferior esquerdo).

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # um alvo "pequeno e denso": texto e pontos pequenos, ilegíveis sem zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muito pequeno
        Dot(radius=0.04, color=GREEN),              # dois pontos pequenos
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # posiciona-o à esquerda e abaixo do centro no quadro

class ZoomBase(ZoomedScene):
    LABEL = ""   # as subclasses preenchem com o texto de título deste clipe
    KW = {}      # as subclasses preenchem com os parâmetros do construtor a passar para ZoomedScene.__init__

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # passa as chaves em "KW" para ZoomedScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        target = make_target()   # o alvo pequeno no qual aplicar zoom
        self.add(target)   # adiciona-o à cena (ele é pequeno demais para ser lido aqui)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # o título superior mostra os parâmetros atuais do construtor
        self.add(cap)   # adiciona-o à cena (em uma cena 2D o texto é fixado à tela por padrão)
        self.activate_zooming(animate=False)   # ativa o zoom: a janela pequena aparece instantaneamente, sem animação
        self.zoomed_camera.frame.move_to(target)   # coloca o quadro de visualização da lupa sobre o alvo
        win.play(Wait(0.8))   # pausa de 0.8s para ver o resultado do zoom
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # move o alvo para a direita, para fora do quadro de visualização
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # o quadro de visualização o segue
        win.play(Wait(0.4))   # pausa de 0.4s e termina
        win.close()   # fecha a janela RTM


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # o passo padrão: quadro a 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # o passo mais agressivo: quadro a 8% = cerca de 12x de zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

O que este código faz: cada clipe coloca um alvo pequeno demais para ler (texto pequeno + dois pontos pequenos), `activate_zooming(animate=False)` faz a janela pequena aparecer instantaneamente, e então o quadro de visualização do zoom faz `move_to` sobre o alvo — a janela pequena mostra imediatamente a imagem ampliada. Em seguida, o alvo se move para a direita para fora do quadro de visualização (a janela fica em branco), e o quadro de visualização faz `animate.move_to` atrás dele para se alinhar novamente.

A única diferença entre os dois clipes são os parâmetros do construtor: o primeiro é o passo padrão `0.15` / `3×3` / canto superior direito; o segundo é `0.08` / `4×2.5` / canto inferior esquerdo a `0.3` da borda, cerca de 12x de zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> Nota: `zoom_factor` é "o quadro de visualização em relação à janela pequena", então **quanto menor, maior o zoom** (`0.15` ≈ 6,7x, `0.08` ≈ 12,5x), e não "zoom de 0.15x".
>
> O quadro de visualização `self.zoomed_camera.frame` é apenas o quadro de visualização do `MovingCamera`; `.animate.move_to(...)` nele faz a lupa seguir o alvo (deixar o alvo sair primeiro e depois fazer o quadro alcançá-lo é a prova de que o quadro de visualização está se movendo).
>
> A largura e a altura da janela pequena não têm nenhuma relação proporcional com o quadro principal, então coloque o que quiser; alterar o canto só muda `zoomed_display_corner`.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

Ativa o zoom: registra a janela pequena na câmera principal, coloca-a na camada de primeiro plano e define `zoom_activated` como `True`. Só depois disso `self.zoomed_camera.frame` é "o quadro de visualização da lupa", e animá-lo escolhe onde aplicar zoom.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: a janela pequena aparece em um único quadro; `True`: primeiro reproduz "a câmera se aproxima" e depois "a janela pequena surge" como duas animações de entrada (internamente `self.play`, então no RTM defina `self.play = win.play` primeiro) |

> **Retorna**: nada.

#### Exemplo: alterando `activate_zooming(animate)`

A mesma cena com apenas o parâmetro `animate` trocado, executada como dois clipes: aparecimento instantâneo vs. com animações de entrada.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # um alvo "pequeno e denso": texto e pontos pequenos, ilegíveis sem zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muito pequeno
        Dot(radius=0.04, color=GREEN),              # dois pontos pequenos
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # posiciona-o à esquerda e abaixo do centro no quadro

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # as subclasses mudam para True para ver a animação de entrada da janela pequena
    LABEL = ""        # as subclasses preenchem com o texto de título deste clipe

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # ambas as classes compartilham o mesmo zoom_factor e comparam apenas animate

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # com animate=True, activate_zooming chama self.play internamente, então conecte-o à janela primeiro
        target = make_target()   # o alvo pequeno no qual aplicar zoom
        self.add(target)   # adiciona-o à cena
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # o título superior mostra o valor de animate
        self.add(cap)   # adiciona-o à cena
        self.activate_zooming(animate=self.ANIMATE)   # False = a janela pequena aparece instantaneamente; True = aproxima a câmera primeiro, depois faz a janela surgir
        self.zoomed_camera.frame.move_to(target)   # coloca o quadro de visualização da lupa sobre o alvo
        win.play(Wait(0.8))   # pausa de 0.8s para ver o resultado do zoom
        win.close()   # fecha a janela RTM


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # a janela pequena aparece diretamente
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # reproduz as animações de entrada
    LABEL = "activate_zooming(animate=True)"
```

O que este código faz: a classe base fixa `zoom_factor` em `0.15` e deixa apenas as subclasses alternarem `ANIMATE`. No primeiro clipe `animate=False`: a janela pequena aparece em um único quadro e o quadro de visualização vai direto para o alvo e começa a ampliar; no segundo `animate=True`: primeiro reproduz "a câmera se aproxima" (o quadro de visualização encolhe da tela cheia para o tamanho do zoom), depois "a janela pequena surge" (a janela se desdobra a partir do canto), e só depois que as animações terminam ele se alinha sobre o alvo.

Os dois clipes terminam com o mesmo quadro; a única diferença é como a janela pequena faz sua entrada.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> Nota: com `animate=True`, `activate_zooming` reproduz duas animações em sequência, então no RTM você deve primeiro escrever `self.play = win.play`, ou as animações não serão reproduzidas.
>
> Antes de `activate_zooming`, a janela pequena ainda não está registrada na câmera principal e não pode ser vista no quadro de forma alguma, então `frame.move_to(target)` deve vir **depois** dela. As duas subclasses diferem por um único booleano, então você pode alternar `ANIMATE` e executá-las lado a lado.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

Eles retornam, respectivamente, a animação "a câmera se aproxima", a animação "a janela pequena surge" e a proporção de zoom atual; quando você quiser sequenciar a entrada por conta própria, use este trio em vez de `activate_zooming(animate=True)`.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | duração da animação de aproximação (somente em `get_zoom_in_animation`, o exemplo usa `1.2`) |
| `**kwargs` | `Any` | — | repassado para `ApplyMethod` (ambos os métodos de animação o aceitam, por exemplo `run_time=0.8`) |

> **Retorna**: os dois métodos de animação retornam `ApplyMethod` (entregue-o a `win.play` para reproduzir); `get_zoom_factor` retorna o `float` da proporção de zoom (sem parâmetros), medido como `= altura do quadro de visualização ÷ altura da janela pequena`, correspondendo ao parâmetro do construtor `zoom_factor`.

#### Exemplo: montando `get_zoom_in_animation` manualmente

Execute manualmente as três etapas dentro de `activate_zooming(animate=True)`, controlando totalmente o ritmo, e imprima `get_zoom_factor()` no final.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # um alvo "pequeno e denso": texto e pontos pequenos, ilegíveis sem zoom
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # texto de título muito pequeno
        Dot(radius=0.04, color=GREEN),              # dois pontos pequenos
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # posiciona-o à esquerda e abaixo do centro no quadro

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # o passo padrão de 0.15

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # todas as animações sequenciadas manualmente abaixo passam por win.play
        target = make_target()   # o alvo pequeno no qual aplicar zoom
        self.add(target)   # adiciona-o à cena

        # executa manualmente as três etapas de activate_zooming(animate=True), controlando o ritmo:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) registra a janela pequena na câmera principal
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "a câmera se aproxima": o quadro de visualização encolhe da tela cheia para o tamanho do zoom
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "a janela pequena surge": ela se desdobra a partir da posição da janela
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # coloca o quadro de visualização e a janela pequena no topo

        ratio = self.get_zoom_factor()   # proporção de zoom = altura do quadro de visualização do zoom / altura da janela pequena
        print("get_zoom_factor() =", ratio)   # imprime a proporção de zoom no console
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # mostra uma cópia no topo também
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # adiciona-o à cena
        self.zoomed_camera.frame.move_to(target)   # coloca o quadro de visualização da lupa sobre o alvo
        win.play(Wait(0.8))   # pausa de 0.8s para ver o resultado do zoom
        win.close()   # fecha a janela RTM
```

O que este código faz: ele desmonta `activate_zooming(animate=True)` e o constrói por conta própria — (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` registra a janela pequena na câmera principal (esta é a primeira coisa que `activate_zooming` faz internamente), (2) ele reproduz `get_zoom_in_animation(run_time=1.2)` para que o quadro de visualização encolha da tela cheia para o tamanho do zoom, (3) ele reproduz `get_zoomed_display_pop_out_animation(run_time=0.8)` para que a janela pequena surja a partir do canto, e então `add_foreground_mobjects` coloca o quadro de visualização e a janela pequena na camada superior.

Em seguida, `get_zoom_factor()` imprime a proporção de zoom tanto no console quanto no topo da tela e, por fim, ele se alinha sobre o alvo para mostrar o resultado do zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> Nota: a ordem das três etapas não pode ser alterada — a janela pequena deve ser registrada antes de as duas animações serem reproduzidas, e por fim `add_foreground_mobjects(...)` coloca o quadro de visualização e a janela pequena na camada superior, ou o conteúdo da cena ficará por cima da janela pequena.
>
> `get_zoom_in_animation` usa `run_time=2` por padrão; ao sequenciar manualmente, passe seu próprio valor para corresponder ao ritmo.
>
> Mede-se que `get_zoom_factor()` retorna `0.15`, exatamente o valor do parâmetro do construtor `zoom_factor` (altura do quadro de visualização ÷ altura da janela pequena).

---

Veja também: [MovingCameraScene](01-MovingCameraScene-pan-e-zoom-da-câmera.md), [MovingCamera](../Câmeras/02-MovingCamera-a-câmera-móvel.md), [Fundamentos de Scene](../Cenas/01-Fundamentos-de-cena.md)
