# MovingCamera (a câmera móvel)

Uma câmera que segue o visor `frame`: onde quer que o `frame` esteja e seja qual for o seu tamanho, a imagem mostra aquele pedaço do espaço. Esta página cobre os parâmetros do construtor **próprios** da câmera, seus atributos e o `auto_zoom`; a animação do visor para pan/zoom/inclinação (`frame.animate`, `Restore`) é abordada na página [MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md).

## Parâmetros

### class MovingCamera (parâmetros do construtor)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | o mobject do visor; **não passe**: mesmo que passe, `Camera.__init__` o redefine para o padrão — ao final da construção ele grava `frame_height`/`frame_width`/`frame_center` em sequência, puxando um visor personalizado de volta para 8.0×14.222 e movendo-o de volta para a origem; medido, passá-lo equivale a não passá-lo (imagens idênticas byte a byte em ambos os motores) |
| `fixed_dimension` | `int` | `0` | qual lado é fixo ao ajustar o quadro (0 = derivar a altura a partir da largura); **não passe**: na 0.21 ele é armazenado mas não usado (o código que o lê está comentado), então nada do que você passar altera a imagem |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | cor do contorno do visor; afeta o contorno do próprio visor: por padrão o quadro não está na cena e nenhum dos dois é desenhado; quando você faz `self.add(self.camera.frame)` explicitamente e o contorno está visível, **o RTM agora também o desenha** |
| `default_frame_stroke_width` | `int` | `0` | largura do contorno do visor; como acima (padrão `0` = nenhuma saída de pixel, nenhuma alteração nas renderizações existentes) |
| `**kwargs` | `Any` | — | repassados para `Camera.__init__` (por exemplo, `background_color`, veja [Camera](01-Camera-a-câmera-base-do-Cairo.md)) |

**Retorna**: nada (constrói uma instância). Atributos comuns (todos legíveis/graváveis, veja a próxima seção): `frame_height`, `frame_width`, `frame_center`; o próprio `frame` é o mobject do visor (faça pan/zoom/inclinação alterando-o, veja a página MovingCameraScene).

Por que esta seção não tem vídeo: `frame` é puxado de volta ao padrão por `Camera.__init__` e `fixed_dimension` é armazenado mas não usado (ambos os motores igualmente); os dois parâmetros de contorno só desenham o visor se você adicionar explicitamente `self.camera.frame` à cena com `add`, e um quadro com a largura de contorno padrão 0 e preenchimento 0 não produz saída de pixel em nenhum dos motores, então renderizar um trecho com os valores padrão não mostra diferença.

Incidentalmente, o `camera_class` da `Scene` aceita apenas uma **classe**, e o renderizador constrói a câmera com uma chamada `camera_class()` sem argumentos. Para realmente passar parâmetros do construtor, você precisa usar `functools.partial(MovingCamera, ...)` ou uma subclasse que sobrescreva os padrões — não vale o esforço para esses parâmetros.

### MovingCamera.frame_height / frame_width / frame_center (propriedades)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | altura atual da imagem (unidades manim); **aceita** qualquer número positivo; atribuí-la **junto com** `frame_width` em um par 16:9 é o que dá um zoom proporcional |
| `frame_width` | `float` | `14.222` | largura atual da imagem; **aceita** qualquer número positivo; alterá-la / `frame_height` por conta própria distorce a imagem (veja a nota) |
| `frame_center` | `Point3DLike` ou `Mobject` | `[0, 0, 0]` (centro da imagem) | centro do visor; **aceita** quaisquer coordenadas, ou você pode passar um mobject diretamente (a câmera faz pan até ele) |

**Retorna**: o getter retorna `float` / `Point3D`; o setter não retorna nada (tem efeito imediato).

#### Exemplo: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #a altura da imagem que você quer ver: mude para 2.0 e execute de novo para dar um zoom de 4×

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        cam = self.camera   #a câmera móvel embutida da MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #o alvo à esquerda
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #o alvo à direita
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #a altura e a largura do visor (posicionado dentro da imagem: após o zoom, um rótulo colado à borda sai da tela)
        self.add(a, b, info)   #adiciona os dois quadrados e a leitura à cena
        win.play(FadeIn(a, b), run_time=0.5)   #os dois quadrados aparecem com fade: neste momento ainda o quadro padrão
        win.play(Wait(0.4))   #mantém por 0.4s
        cam.frame_height = self.HEIGHT   #altera a altura
        cam.frame_width = self.HEIGHT * 16 / 9   #altera a largura para combinar em 16:9: só uma atribuição em par dá um zoom proporcional
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #atualiza a leitura
        win.play(Wait(1.0))   #mantém por 1.0s para ver a imagem ampliada
        win.close()   #fecha a janela RTM


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        cam = self.camera   #a câmera móvel embutida da MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #o alvo à esquerda
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #o alvo à direita
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #centro do visor
        self.add(a, b, info)   #adiciona os dois quadrados e a leitura à cena
        win.play(FadeIn(a, b), run_time=0.5)   #os dois quadrados aparecem com fade
        win.play(Wait(0.4))   #mantém por 0.4s
        cam.frame_center = b   #move o centro do visor para o quadrado vermelho (um array de coordenadas também é aceito)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #atualiza a leitura
        win.play(Wait(1.0))   #mantém por 1.0s: a câmera faz pan para a direita
        win.close()   #fecha a janela RTM
```

O que este código faz: o primeiro trecho mostra dois quadrados afastados por 5 unidades no quadro padrão (`8.00 × 14.22`), depois define `frame_height` como 4.0 e `frame_width` como 7.11 em 16:9 — atribuir ambos é o que dá um zoom proporcional limpo, a imagem se torna instantaneamente um close de 2×, e a leitura se atualiza em sincronia.

O segundo trecho demonstra o pan: `cam.frame_center = b` move todo o centro do visor para o quadrado vermelho (esta linha também aceita um array de coordenadas, por exemplo, `cam.frame_center = [4, 0, 0]`), a imagem faz pan para a direita, o quadrado vermelho fica centralizado e o quadrado azul sai da vista.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> Nota:
>
> - `frame_height`/`frame_width` são dois setters **independentes** — alterar **um** deles por conta própria estica o visor para fora do 16:9: o CE escala cada um dos dois eixos separadamente (distorcendo a imagem), enquanto o RTM escala proporcionalmente pela altura e ignora a largura completamente, então os dois motores diferem.
> - para um zoom proporcional seguro: atribua o par em 16:9 (como no exemplo), ou use `frame.animate.set(width=...)` (ele trava automaticamente em 16:9, veja a página MovingCameraScene).
> - posicionar o texto de leitura dentro da imagem (`move_to(UP * 1.6)`) é também uma pequena pegadinha: após o zoom, um texto colado à borda via `to_edge(UP)` sai direto da tela.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

Aponta automaticamente a câmera para um grupo de objetos e dá zoom para enquadrá-los exatamente. Válido apenas para conteúdo 2D no plano XY (é impreciso se a câmera tiver sido rotacionada).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | os objetos a focalizar; um único mobject ou uma lista funcionam |
| `margin` | `float` | `0` | preenchimento extra do visor (unidades manim); qualquer número não negativo; **adicionado apenas no lado "mais apertado"** (o tamanho é decidido por qual entre largura/altura tem a maior proporção) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: considerar apenas os objetos **atualmente na tela**, e ignorar os que estão fora da tela |
| `animate` | `bool` | `True` | `True` retorna um construtor de animação reproduzível (para entregar ao `win.play`); `False` tem efeito imediato, a imagem salta direto para lá |

**Retorna**: quando `animate=True`, um construtor de animação reproduzível; caso contrário, o visor atualizado.

#### Exemplo: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        cam = self.camera   #a câmera móvel embutida da MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #o quadrado à esquerda
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #o círculo à direita
            Dot(color=YELLOW).shift(DOWN * 2),   #o pequeno ponto abaixo
        )   #os três objetos como um único grupo
        self.add(group)   #adiciona os três objetos à cena
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #dá zoom com uma animação para enquadrar exatamente os três objetos
        win.play(Wait(0.6))   #mantém por 0.6s
        win.close()   #fecha a janela RTM


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        cam = self.camera   #a câmera móvel embutida da MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #o quadrado à esquerda
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #o círculo à direita
            Dot(color=YELLOW).shift(DOWN * 2),   #o pequeno ponto abaixo
        )   #os três objetos como um único grupo
        self.add(group)   #adiciona os três objetos à cena
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: tem efeito imediato, a imagem salta direto para lá
        win.play(Wait(1.0))   #mantém por 1.0s
        win.close()   #fecha a janela RTM


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        cam = self.camera   #a câmera móvel embutida da MovingCameraScene
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #um quadrado bem à esquerda
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #o círculo à direita
        self.add(sq, circ)   #adiciona o quadrado e o círculo à cena
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #dá zoom no círculo primeiro: o quadrado sai do quadro
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #o quadrado está fora da tela e é ignorado: a câmera não se move
        win.play(Wait(0.5))   #mantém por 0.5s
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #sem restrição: o quadrado também conta, então a câmera se afasta
        win.play(Wait(0.5))   #mantém por 0.5s e encerra
        win.close()   #fecha a janela RTM
```

O que este código faz: o vídeo tem três trechos em sequência.

- o primeiro junta três objetos (quadrado, círculo, ponto pequeno) em um único grupo; `cam.auto_zoom(group, margin=0.5)` retorna uma animação que "ajusta o visor ao redor deles", e reproduzi-la com `win.play` é um zoom in suave mais meio unit de preenchimento.
- o segundo usa o mesmo grupo e a mesma margem, mas `animate=False` — nenhuma animação é retornada, e a imagem salta direto para a vista alvo no momento em que é chamado.
- o terceiro cobre `only_mobjects_in_frame`: primeiro dá zoom no círculo à direita (empurrando o quadrado à esquerda para fora do quadro), depois chama `[circle, square]` com `only_mobjects_in_frame=True` — o quadrado está fora da tela e é ignorado, então a câmera não se move; por fim, a mesma chamada sem a restrição conta o quadrado também, então a câmera se afasta para enquadrar ambos.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> Nota:
>
> - `auto_zoom` retorna um construtor de animação `frame.animate`, e ele **deve** ser entregue ao `win.play` para se mover (com `animate=False` ele simplesmente ajusta o visor e retorna, então não o envolva em `play`).
> - `margin` não é metade adicionada a cada um dos quatro lados — é adicionado inteiramente ao tamanho do lado que estiver proporcionalmente mais apertado.
> - o uso típico de `only_mobjects_in_frame=True` é "focar no que já está no enquadramento atual, não arrastar a câmera para alcançar objetos fora da tela".

---

Veja também: [Camera](01-Camera-a-câmera-base-do-Cairo.md), [MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md), [ZoomedScene](../Cenas-especiais/03-ZoomedScene-cena-de-zoom-em-imagem-em-imagem.md), [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)