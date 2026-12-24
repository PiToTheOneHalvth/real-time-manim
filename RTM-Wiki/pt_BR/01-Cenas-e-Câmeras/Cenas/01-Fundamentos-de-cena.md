# Fundamentos de cena

Um script RTM = uma classe que herda de `Scene` + um `construct()` sobrescrito. `setup()` executa primeiro, para preparar objetos compartilhados; `construct()` executa em seguida, e todas as suas animações vão aqui.

O RTM conduz esse processo diretamente a partir do módulo de gravação — ele não passa pela linha de comando `manim`, nem por `Scene.render`.

## Parâmetros

### class Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **não passe**: o RTM assume a janela e a gravação por conta própria, então um renderer personalizado não faz sentido |
| `camera_class` | `type[Camera]` | `Camera` | a classe de câmera que esta cena usa. **aceita** qualquer subclasse de `Camera`; cenas especiais a substituem automaticamente (por exemplo, [MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md) usa `MovingCamera`); você normalmente não precisa passá-la manualmente |
| `always_update_mobjects` | `bool` | `False` | **não recomendado alterar**: afeta apenas a decisão do RTM sobre uma "Wait estática" (congelar ou passo a passo na contagem de quadros); a saída medida não mostra diferença |
| `random_seed` | `int \| None` | `None` (usa `config.seed`) | semente aleatória; fixe um número no código para reprodutibilidade. **aceita** qualquer inteiro; a imagem muda com a semente (veja o exemplo) |
| `skip_animations` | `bool` | `False` | **não recomendado alterar**: o RTM não segue o caminho de skip do manim, `animate` executa normalmente; a saída medida não mostra diferença |

> **Retorna**: nada (constrói uma instância). **Não** sobrescreva `__init__` de forma imprudente na sua própria cena: só o sobrescreva quando precisar passar parâmetros de construtor (como `random_seed`), e encaminhe `super().__init__(...)`; coloque qualquer outra preparação em `setup()`.

#### Exemplo: os parâmetros do construtor `Scene.__init__`

Dos cinco parâmetros, apenas `random_seed` é diretamente visível: mude só esse número na mesma cena e a disposição de cores dos cinco quadrados muda. Os valores atuais de `camera_class` / `always_update_mobjects` / `skip_animations` também são impressos na tela.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #semente aleatória: mude para 7 e execute de novo; a ordem de cores dos cinco quadrados muda

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #passa "random_seed" para Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #três linhas de rótulo: imprime os valores atuais dos parâmetros do construtor na tela
        order = [0, 1, 2, 3, 4]   #prepara uma lista de índices 0..4
        random.shuffle(order)   #embaralha; o resultado é determinado apenas por "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #cinco cores
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #cria quadrados na ordem de índices embaralhada
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #organiza da esquerda para a direita em uma linha; ordem de cores = ordem do embaralhamento
        self.add(info, row)   #adiciona os rótulos e esta linha de quadrados à cena
        win.play(FadeIn(row), run_time=1.0)   #faz a linha inteira aparecer com fade in
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: ele sobrescreve `__init__` para passar `SEED` ao `random_seed` de `Scene.__init__`; depois, em `construct`, usa a sequência aleatória determinada por essa semente para embaralhar `[0, 1, 2, 3, 4]` e faz aparecer com fade in uma linha de cinco quadrados coloridos na ordem embaralhada. O topo da tela mostra o `random_seed` atual, `camera_class` e os outros dois parâmetros booleanos.

A cena inteira não tem outra fonte de aleatoriedade, então a ordem de cores dessa linha é decidida inteiramente pelo único número `random_seed` — a primeira metade do vídeo é `SEED = 1` (verde, amarelo, branco, azul, vermelho) e a segunda metade é `SEED = 7` (branco, azul, amarelo, vermelho, verde).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> Nota: `random.seed` / `np.random.seed` já são semeados dentro de `Scene.__init__`, e qualquer chamada aleatória no seu código depois disso consome essa semente; para obter exatamente o mesmo resultado a cada execução, fixe `SEED` no código.
>
> O padrão é `camera_class=Camera`, que é a `Camera` mostrada na tela; para uma câmera especial como `MovingCamera`, veja [MovingCamera](../Câmeras/02-MovingCamera-a-câmera-móvel.md).

### Ciclo de vida da cena: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| Método | Quando executa | O RTM o chama? | Descrição |
| --- | --- | --- | --- |
| `setup()` | antes de `construct()` | sim | sem parâmetros, sem valor de retorno. Coloque aqui a preparação de objetos compartilhados (quadrados, gráficos, configuração da câmera); é também o que inicializa subclasses como `MovingCameraScene` e `ZoomedScene` |
| `construct()` | depois de `setup()` | sim | sem parâmetros, sem valor de retorno. Todo o seu código de animação vai aqui: coloque coisas na tela com `add(...)`, reproduza animações com `win.play(...)`, remova-as com `remove(...)` |
| `tear_down()` | quando a cena é encerrada | sim | sem parâmetros, sem valor de retorno. O manim o chama ao final de `Scene.render()`; o RTM o chama a partir do ciclo de vida de gravação (`scene_lifecycle` em `real_time_manim/record.py`) dentro de try/finally, garantindo que ele execute **uma vez** tanto no caminho normal quanto no caminho de exceção, e ele apenas executa seu hook sem disparar a segunda limpeza do gravador de arquivos (verificado pelo pytest `tests/test_gap_wait_timeline.py`). Você também pode colocar a limpeza de encerramento ao final de `construct()` (inclusive depois de `win.close()`) |

#### Exemplo: esqueleto de script (setup → construct)

O quadrado preparado em `setup` é desenhado em `construct`, o que prova que `setup` realmente executa primeiro; o print em `tear_down` aparece quando a cena é encerrada.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup executa antes de construct; use-o para preparar objetos compartilhados

    def tear_down(self):
        print("tear_down ran")   #(o RTM também chama isto desde 2026-10-16: o try/finally do ciclo de vida de gravação garante uma execução)

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = MathTex(r"\text{setup} \to \text{construct}", font_size=40, color=YELLOW).to_edge(UP)   #on-screen title (Typst math typesetting)
        self.add(title)   #adiciona o título à cena
        win.play(Create(self.square), run_time=1.5)   #desenha o quadrado preparado em setup()
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: `setup()` cria um quadrado azul e o guarda em `self.square`; `construct()` abre uma janela RTM, coloca uma linha de título no topo, depois desenha esse quadrado com `Create` e por fim espera 1.6 segundos para terminar.

O fato de o quadrado poder ser desenhado prova que `setup()` executa antes de `construct()`. `tear_down()` executa quando a cena é encerrada e imprime `tear_down ran` no console — execute uma vez para verificar.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> Nota: `MLWindow(w, h)` usa o tamanho que você passa; uma combinação válida mas não testada imprime uma linha de aviso, e um tamanho fora do intervalo levanta `OutputFormatError`.
>
> Coloque qualquer preparação compartilhada por várias cenas em `setup()` — o RTM adicionou uma chamada de ciclo de vida dedicada para isso, e o visor `self.camera.frame` de `MovingCameraScene` é criado em `setup()`.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | quando `True`, abre o visualizador de arquivos após a renderização |

Retorna `bool` (`True` significa que a cena precisa ser executada novamente).

**O RTM não passa por `Scene.render`**: o módulo de gravação (`fast_record_scene` / `record_scene`) conduz a cena diretamente como `setup` → `construct` e assume a gravação, então o encerramento em `render` (o `finish` do gravador de arquivos, "abrir visualizador de arquivos") nunca acontece — `tear_down` agora é chamado pelo ciclo de vida de gravação no encerramento (veja a seção anterior). Nenhum vídeo é produzido; para obter saída, use `fast_record_scene(...)` de [Métodos de gravação](../../00-Introdução/03-Métodos-de-gravação.md).

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| Atributo | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | uma instância de `camera_class` | um atributo diretamente legível: o objeto de câmera da cena atual. Pan/zoom/inclinação é apenas alterar seu estado (por exemplo, `self.camera.frame`); veja [Camera](../Câmeras/01-Camera-a-câmera-base-do-Cairo.md) |
| `self.time` | `float` | acumula com os quadros emitidos | **utilizável**: cada quadro desenhado adiciona o `dt` daquele quadro (correspondendo à semântica de `add_frame` do manim; um quadro não desenhado não adiciona nada). Para saber "quantos segundos já passaram", leia diretamente, ou acumule `run_time` você mesmo |

#### Exemplo: lendo `Scene.time` quadro a quadro

O quadrado se move e o tempo passa enquanto o rótulo se atualiza a cada quadro — evidência direta de que `self.time` acumula com os quadros emitidos.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=GREEN).shift(DOWN)   #um quadrado que se move, provando que o tempo realmente passa
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #rótulo mostrando self.time

        def show_time(m):   #atualiza "self.time" no rótulo a cada quadro
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #updater no nível do mobject: o RTM o aciona a cada quadro
        self.add(sq, label)   #adiciona o quadrado e o rótulo à cena
        win.play(sq.animate.shift(RIGHT * 4), run_time=1.5, rate_func=linear)   #o quadrado se move para a direita a velocidade constante
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: ele anexa ao rótulo um updater no nível do mobject que atualiza `self.time` em texto a cada quadro; enquanto isso, o quadrado se move para a direita a velocidade constante por 0,8 segundos, então o tempo corre e o rótulo sobe junto com ele.

`self.time` lê o relógio acumulativo do renderer: cada quadro que a Timeline desenha adiciona o `dt` de um quadro a `renderer.time` (quadros não desenhados não contam), a mesma semântica de `add_frame` do manim.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> Nota: quando você precisar saber "em que segundo estamos agora", leia `self.time` diretamente (ele acumula uma vez por quadro desenhado, e não avança quando um quadro não é desenhado); para mostrá-lo na tela, atualize um `Text` com um updater como no exemplo, ou use um `ValueTracker` para transformar o tempo em um valor visível.
>
> `self.camera` é totalmente utilizável: é um objeto de câmera comum, e operações como alterar `frame` ou `set(width=...)` são todas reconhecidas pelo RTM.
---

Veja também: [Exibindo conteúdo](02-Exibindo-conteúdo-add-remove-e-ordem-z.md) · [Play e espera](03-Play-e-wait-a-família-play-wait.md) · [Início rápido](../../00-Introdução/02-Guia-de-início-rápido.md) · [Métodos de gravação](../../00-Introdução/03-Métodos-de-gravação.md)
