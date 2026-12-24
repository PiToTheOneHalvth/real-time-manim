# MovingCameraScene (pan e zoom da câmera)

Uma cena cuja câmera pode se mover: o quadro de visão `self.camera.frame` é um `ScreenRectangle`, e animá-lo faz pan e zoom da tomada. Enquanto `frame` se move, a cena inteira conta como "em movimento" e é redesenhada quadro a quadro.

## Parâmetros

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | classe da câmera. **Você pode passar**: `MovingCamera` (padrão), `MultiCamera` (ela também tem um `frame`, mais uma câmera de zoom extra), qualquer outra subclasse de `Camera`; **não recomendado**: `Camera` — ela não tem `frame`, e todo o pan e zoom deixa de funcionar |
| `**kwargs` | `Any` | — | repassado para `Scene.__init__`; **apenas as quatro palavras-chave abaixo** podem ser passadas (`camera_class` já está ocupado pelo parâmetro de mesmo nome na linha acima), qualquer outra coisa levanta `TypeError` |

> **Retorna**: nada (constrói uma instância).

As quatro palavras-chave que `**kwargs` aceita:

| Palavra-chave | Tipo / Padrão | Valores aceitos | Vale a pena mudar? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (usa `config.seed`) | qualquer inteiro | você pode mudá-la; fixe um número no código para reprodutibilidade; as diferenças de quadros estão no exemplo abaixo |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **não vale a pena mudar**: o RTM aciona os updaters a cada quadro, e ambos os valores renderizam de forma idêntica nos testes |
| `skip_animations` | `bool` / `False` | `True`, `False` | **não vale a pena mudar**: o RTM não segue o caminho de skip do manim, `animate` roda normalmente, e os quadros são idênticos nos testes |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | normalmente deixe vazio | **não vale a pena mudar**: o RTM cuida da janela e da gravação por conta própria; um renderer personalizado não foi testado, então não pise nesse terreno |

#### Exemplo: mudando `camera_class`

O quadro de visão `self.camera.frame` só existe quando `camera_class` é `MovingCamera` (o padrão); troque para um `Camera` simples e `frame` some, então todo o pan e zoom deixa de funcionar.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # classe da câmera: mude para "Camera" e execute de novo, o quadro de visão desaparece

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # passa "camera_class" para Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # quadrado azul à esquerda do quadro
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # quadrado vermelho à direita do quadro
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # linha 1: o nome da classe da câmera atual
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # linha 2: existe um quadro de visão
        ).arrange(DOWN, buff=0.08)   # empilha as duas linhas verticalmente
        head.move_to(left)   # coloca as duas linhas dentro do quadrado esquerdo; elas também aumentam quando a câmera dá zoom
        self.add(left, right, head)   # adiciona os três objetos à cena
        win.play(FadeIn(left), run_time=0.9)   # faz o fade in do quadrado esquerdo
        if hasattr(self.camera, "frame"):   # só "MovingCamera" tem "frame"; um "Camera" simples nunca entra neste ramo
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # encolhe o quadro para 4 e o move para a esquerda = zoom in
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # aumenta o quadro para 14 e recentraliza = zoom out
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele primeiro abre uma janela RTM e vincula a cena atual a ela, depois coloca um quadrado em cada lado do quadro e posiciona duas linhas de texto — "qual câmera está em uso" e "esta câmera tem um quadro de visão" — dentro do quadrado esquerdo.

Durante a reprodução, ele faz o fade in do quadrado esquerdo, depois verifica se `self.camera` tem um `frame`: se sim, encolhe o quadro para 4 e o move para o quadrado esquerdo (zoom in), depois o aumenta para 14 e recentraliza (zoom out); se não, não faz nada e apenas espera 0.5s. Então mude `CAM` para `Camera`, execute de novo, e o pan e zoom nunca acontece, enquanto as duas linhas passam de `frame=True` para `frame=False`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> Nota: `MLWindow(w, h)` renderiza exatamente o tamanho solicitado; uma combinação válida mas não testada imprime uma linha de aviso, e um tamanho fora do intervalo levanta `OutputFormatError`.
>
> Os dois rótulos ficam **dentro** do quadrado (coordenadas de mundo), então eles aumentam junto com ele quando a câmera dá zoom — o que é exatamente a prova de que "a câmera realmente está se movendo".
>
> Além disso, depois de trocar para `Camera` o `self.camera.frame` não existe, e o exemplo recorre ao ramo `hasattr` — se seu próprio código escrever `self.camera.frame` diretamente, ele levanta `AttributeError`.

#### Exemplo: mudando `**kwargs`

`**kwargs` é repassado para `Scene.__init__` como está. `random_seed` muda a sequência aleatória, o que é diretamente visível; nos testes `always_update_mobjects` / `skip_animations` não mudam os quadros do RTM (veja a tabela de `**kwargs` no início desta seção).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # semente aleatória: mude para 7 e execute de novo, a ordem de cores da fileira de quadrados muda

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # repassa "random_seed" para Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # mostra a semente atual no topo da tela
        order = [0, 1, 2, 3, 4]   # prepara uma lista de índices 0~4
        random.shuffle(order)   # embaralha; o resultado é decidido pelo parâmetro do construtor "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # cinco cores
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # imprime a ordem no console para comparação
        win.play(FadeIn(g), run_time=1.0)   # faz o fade in da fileira inteira
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele embaralha `[0, 1, 2, 3, 4]` com a sequência aleatória decidida por `random_seed`, depois faz o fade in de cinco quadrados coloridos arranjados da esquerda para a direita na ordem embaralhada, enquanto a semente atual aparece no topo da tela e o resultado do embaralhamento também é impresso no console.

A cena não tem outra fonte de aleatoriedade, então a ordem de cores da fileira é decidida inteiramente pelo único número `random_seed`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> Nota: `random_seed` afeta apenas os números aleatórios, não a animação em si; fixe `SEED` no código se quiser que toda execução saia idêntica, e outro inteiro dá outro arranjo. Além disso, `Square` é apenas contorno por padrão, sem preenchimento; para um sólido adicione `.set_fill(color, 0.6)` você mesmo.

Com apenas este único número mudado na mesma cena, os dois vídeos diferem pixel a pixel — enquanto mudar apenas os outros parâmetros (como `always_update_mobjects`, `skip_animations`) faz o RTM produzir dois quadros byte-idênticos:

| `**kwargs` | Medição do RTM |
| --- | --- |
| `random_seed` | os quadros mudam com a semente (tabela acima) |
| `always_update_mobjects` | sem diferença: o RTM aciona os updaters a cada quadro, ao contrário do "um Wait estático congela tudo" do manim |
| `skip_animations` | sem diferença: o RTM não segue o caminho de skip do manim, `animate` roda normalmente |

### self.camera.frame (o quadro de visão)

**O que ele faz**: o mobject do quadro de visão da câmera (`ScreenRectangle`). Chamar `save_state()` / `animate.set(width=...)` / `Restore(...)` nele faz pan e zoom da tomada; ele é fornecido por `MovingCamera` e não tem parâmetro de construtor próprio.

As propriedades que você pode ler e escrever diretamente estão abaixo (mudá-las com `.animate` produz movimento de câmera):

| Parâmetro | Tipo | Padrão | Valores aceitos | Vale a pena mudar? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | qualquer número positivo, comumente `2` ~ `14` | você pode mudá-la (o zoom é exatamente isto); não a deixe tão pequena que nem um único objeto caiba, ou a tela inteira fica preta |
| `height` | `float` | `8.0` | qualquer número positivo | **não vale a pena definir diretamente**: `width` / `height` estão travados em 16:9, mude um e o outro segue automaticamente (`width=4` → `height=2.25`) |
| posição (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (centro do quadro) | quaisquer coordenadas | você pode mudá-la (o pan é exatamente isto); note que `center()` é um método e não pode receber atribuição |

**Retorna**: a propriedade em si é um `ScreenRectangle`; você pode ler e escrever sua posição e tamanho (padrão `height=8.0`, `width=14.222`).

#### Exemplo: `self.camera.frame`

`set(width=...)` só muda o zoom e `move_to(...)` só muda o centro — as duas tarefas são claramente separadas; `save_state()` + `Restore(...)` traz a câmera de volta à visão completa inicial.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # largura do quadro de visão: defina como 2.0 para um passo mais próximo, 14.0 para a visão completa

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # o alvo da esquerda
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # o alvo da direita
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # mostra a largura atual do quadro de visão

        def pin(m):   # mantém o rótulo na parte inferior do quadro de visão e o escala com a largura do quadro, para que seu tamanho na tela nunca mude
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # fixa o rótulo de largura na parte inferior do quadro de visão
        self.add(a, b, t)   # adiciona os três objetos à cena
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # altura padrão 8.0, largura 14.222
        self.camera.frame.save_state()   # lembra o estado atual (visão completa) para que Restore possa trazê-lo de volta depois
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # muda apenas a largura = apenas zoom, o centro do quadro não se move
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # muda apenas o centro = apenas pan, o zoom não muda
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # a largura ainda é o valor definido acima, o centro se moveu para a
        win.play(Restore(self.camera.frame), run_time=1.5)   # volta à visão completa a partir de save_state
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele primeiro coloca um quadrado em cada lado e um rótulo de largura que acompanha a câmera na parte inferior, e imprime o tamanho inicial do quadro de visão (`height=8.0`, `width=14.222`), depois `save_state()` lembra a visão completa.

Depois disso ele dá três passos em ordem — muda apenas `width` (o centro do quadro não se move, só o zoom), muda apenas `move_to` (o zoom não muda, só o pan), e `Restore` para voltar à visão completa original de uma vez, então espera 0.5s e termina. O console imprime o tamanho antes e depois do zoom, onde você pode ver que a largura se torna `WIDTH` e a altura segue automaticamente em 16:9.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> Nota: o quadro de visão é 16:9, então `set(width=...)` calcula `height` para você (`width=4` → `height=2.25`); portanto **não** mude `height` você mesmo, ou a proporção quebra.
>
> Também não dê zoom demais — quando `width` é tão pequena que nem um único objeto cabe, a tela inteira fica preta; o exemplo coloca os dois quadrados em `±1.5` justamente para que ainda haja algo no quadro em `width=2.0`.
>
> O rótulo de largura é fixado na parte inferior do quadro de visão e escalado com a largura do quadro, então ele sempre parece ter o mesmo tamanho na tela, não importa como você dê zoom.

As três larguras do quadro de visão renderizam três quadros visivelmente diferentes; em cada clipe `move_to(a)` move apenas o centro e `Restore` redefine tanto o zoom quanto o centro.

---

Veja também: [MovingCamera](../Câmeras/02-MovingCamera-a-câmera-móvel.md), [ZoomedScene](03-ZoomedScene-cena-de-zoom-em-imagem-em-imagem.md), [Scene Basics](../Cenas/01-Fundamentos-de-cena.md)
