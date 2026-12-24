# Play e wait: a família play / wait

O núcleo da condução de animações. No RTM você sempre escreve a reprodução como `win.play(...)`, e as esperas são melhor escritas como `win.play(Wait(...))`. As formas do manim `self.wait` / `self.pause` / `self.wait_until` também funcionam, mas antes você precisa ligar `self.play` a `win.play`.

## Parâmetros

### `Scene.play` (forma RTM: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | as animações a reproduzir; várias são permitidas (**reproduzidas em paralelo**, a duração total é o maior `run_time`); construtores `.animate...` são resolvidos automaticamente |
| `subcaption` | `str \| None` | `None` | texto da sublegenda: a sublegenda deste play é registrada a partir de "relógio de início do play + `subcaption_offset`"; ao término da gravação, um `.srt` de mesmo nome é gravado automaticamente ao lado do mp4 de saída (veja [Sublegendas e som](04-Seções-sublegendas-e-som.md)) |
| `subcaption_duration` | `float \| None` | `None` | por quanto tempo a sublegenda aparece (segundos); omitido = a duração real deste play |
| `subcaption_offset` | `float` | `0` | deslocamento inicial (segundos): relógio da sublegenda = hora de início do play + este deslocamento |
| `**kwargs` | `Any` | — | apenas dois são reconhecidos: `run_time=seconds` (substitui a duração de cada animação neste play), `rate_func=function` (substitui a curva de taxa); outras palavras-chave emitem um aviso em vez de serem silenciosamente ignoradas |

> **Retorna**: nada. No RTM o método da janela é `win.play(...)`; se o método da sua cena chama `self.play` internamente (por exemplo, `move_camera`, a reprodução interna de `Write`), primeiro escreva `self.play = win.play` para fazer a ligação.

#### Exemplo: paralelismo / run_time / rate_func / `.animate` do `win.play`

Colocar duas animações em um único `play` resulta em paralelo; `rate_func=linear` é velocidade constante e, se omitido, o padrão é suave (lento nas pontas, rápido no meio).

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #duração da animação: mude para 1.2 para ver uma versão em meia velocidade

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #liga a cena manim chamada "self" à janela RTM chamada "win"
        a = Circle(color=RED).shift(LEFT * 2.5)   #o círculo à esquerda
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #o quadrado à direita
        self.add(a, b)   #coloca ambos os objetos na tela
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #várias animações em um play = reproduzidas em paralelo
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #construtor ".animate" + taxa linear
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #taxa suave padrão: lenta nas pontas, rápida no meio
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #animação de escrita Write
        win.play(Wait(0.4))   #espera 0.4 s
        win.close()   #fecha a janela RTM
```

O que este código faz: primeiro faz `FadeIn` do círculo e do quadrado ao mesmo tempo (duas animações em um `play` = paralelo, a duração total é `RUN_TIME`); depois usa `.animate` para mover o círculo para a direita em velocidade constante e de volta com a taxa suave padrão — mesmo deslocamento, curvas de taxa diferentes; por fim, `Write` escreve uma linha de texto e espera 0,4 segundos para terminar.

Aumente `RUN_TIME` e todos os quatro segmentos de animação ficam mais lentos juntos.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> Nota: `run_time` / `rate_func` são parâmetros comuns deste play e substituem a configuração de **cada** animação; para dar durações diferentes a duas animações, divida-as em duas chamadas `win.play`. Para as curvas `rate_func` disponíveis, veja [Funções de taxa](../../08-Utilitários/02-Rate-functions.md).

### Espera: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# Wait do RTM (importado de real_time_manim.vulkan_bind), mesmos parâmetros do Wait do manim
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# as formas de wait do manim (todas viram uma reprodução internamente, então faça self.play = win.play primeiro)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | duração da espera (segundos); deve ser > 0; escrever 0 ou um valor negativo levanta `ValueError` diretamente, como no manim (veja `validate_run_time`). Prefira `win.play(Wait(0.5))` (o `Wait` do RTM); `self.wait(0.5)` é equivalente |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | avaliada a cada quadro: a função de condição é chamada uma vez após cada quadro ser desenhado e, se verdadeira, a espera termina antes do fim (mesmo momento de verificação do manim). Nota: só tem efeito durante a reprodução para frente (`play` / `wait`); a extração de quadros com acesso aleatório (`FrameServer`) ainda renderiza a duração completa. Quando a função de condição levanta uma exceção, a espera termina de forma graciosa em vez de derrubar todo o play. É mutuamente exclusiva com `frozen_frame=True`; passar ambas levanta `ValueError` (o mesmo erro do manim) |
| `frozen_frame` | `bool \| None` | `None` | controla se a imagem fica "congelada" ou "passo a passo" durante a espera: `True` = nenhum updater é acionado durante toda a espera e a imagem fica congelada (`self.pause` é exatamente isso); `False` = os updaters da cena continuam sendo acionados quadro a quadro; `None` (padrão) decide automaticamente — congelado quando não há updater, função de atualização de nível de cena ou `stop_condition`, caso contrário, passo a passo. As mesmas regras do manim |
| `max_time` | `float` | `60` | apenas `wait_until`: limite superior da duração da espera; se `stop_condition` se tornar verdadeira antes, para antes desse limite |

#### Exemplo: quatro formas de esperar

`win.play(Wait(...))`, `self.wait` e `self.pause` se comportam de forma idêntica (imagem congelada, duração honesta). A condição de `self.wait_until` é avaliada a cada quadro e termina antes assim que for verdadeira — `lambda: True` é verdadeira após o primeiro quadro, então a espera renderiza apenas um quadro extra.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #forma de espera: quatro sabores, veja as subclasses abaixo

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #liga a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #self.wait / self.pause / self.wait_until chamam self.play internamente, então faça a ligação primeiro
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #mostra a forma atual no topo da tela
        sq = Square(color=BLUE).shift(DOWN)   #um quadrado estático, para deixar claro que a imagem realmente não se move durante a espera
        self.add(tag, sq)   #adiciona o rótulo e o quadrado à cena
        win.play(FadeIn(sq), run_time=0.3)   #fade in de 0.3 s primeiro
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #forma RTM: win.play(Wait(segundos))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #forma manim: encaminhada por self.play, espera 0,7.0 s
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #uma pausa que congela a imagem, espera 0,4.6 s
        else:
            self.wait_until(lambda: True, max_time=0.3)   #espera condicional; a condição é verdadeira após o primeiro quadro, então a espera termina imediatamente
        win.close()   #fecha a janela RTM






```

O que este código faz: o topo da tela mostra qual forma de espera está em uso, o quadrado faz fade in por 0,3 segundos, depois uma das quatro esperas é escolhida por `FLAVOR`, durante a qual a imagem fica completamente congelada.

Os quatro segmentos de vídeo são, em ordem:

- `win.play(Wait(0.5))` (48 quadros = 18 quadros de fade-in + 30 quadros de espera)
- `self.wait(0.5)` (48 quadros)
- `self.pause(0.3)` (36 quadros)
- `self.wait_until(lambda: True, max_time=0.3)` (19 quadros = 18 quadros de fade-in + 1 quadro de espera)

A condição do último segmento é avaliada a cada quadro e é verdadeira após o primeiro quadro, então a espera termina enquanto boa parte de `max_time` ainda resta — esse é exatamente o uso de "esperar até alguma condição".

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> Nota: três pegadinhas.
>
> - ① `self.wait` / `self.pause` / `self.wait_until` chamam todos `self.play` internamente; esqueça `self.play = win.play` e eles seguem o caminho de renderização do próprio manim, então a imagem não aparecerá na janela do RTM.
> - ② Na família de espera, apenas `win.play(Wait(...))` usa o `Wait` do RTM; `self.wait` e similares usam o `Wait` do manim, que carrega um `Mobject` vazio e insere um objeto vazio em `scene.mobjects` a cada espera (sem efeito na imagem, mas `len(self.mobjects)` conta a mais).
> - ③ `stop_condition` só é avaliada quadro a quadro durante a reprodução para frente: a extração de quadros com acesso aleatório (`FrameServer` / `render_at`) ainda renderiza a duração completa, então não a use como sincronização de eventos segura para acesso aleatório.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | uma função de atualização de nível de cena chamada a cada quadro com o intervalo de quadro `dt`; ela roda depois que todos os updaters de nível de mobject rodaram (mesma ordem do manim). `remove_updater` a remove da lista, e ela para de rodar imediatamente depois |

Updaters de nível de mobject (`mobject.add_updater`) também são acionados a cada quadro, veja [Updaters](../../02-Mobject/08-Updaters-métodos-em-Mobject.md); as duas formas podem ser misturadas.

#### Exemplo: updater de nível de cena vs. de nível de mobject

No mesmo `wait`, o quadrado azul (updater de nível de mobject) e o quadrado vermelho (updater de nível de cena) sobem junto com seus rótulos; após remover os updaters, tanto os quadrados quanto os rótulos param no segundo `wait`.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #liga a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método da cena chama self.play internamente, então faça a ligação primeiro
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #um quadrado movido por um updater de nível de mobject
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #um quadrado movido por um updater de nível de cena
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #nível de cena: o RTM o aciona a cada quadro
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #registra a função na cena
        win.play(Wait(0.5))   #espera 0.5 s: o quadrado azul e seu rótulo sobem, o vermelho e seu rótulo também
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #fecha a janela RTM
```

O que este código faz: coloca um quadrado de cada lado; o da esquerda tem um updater de nível de mobject (`shift(UP * 1.8 * dt)`, 1,8 unidade por segundo), e o da direita registra a mesma lógica na cena com `self.add_updater`.

Durante a primeira espera de 0,5 segundo, os dois quadrados e seus rótulos sobem 0,9 unidade em sincronia — a velocidade é multiplicada por `dt`, portanto independe da taxa de quadros; ambos os tipos de updater agora são acionados pelo RTM a cada quadro, e o de nível de cena roda depois do de nível de mobject (igual ao manim). Após remover o updater de cena, o do quadrado e o do rótulo da esquerda, os dois quadrados e os dois rótulos ficam parados durante a segunda espera — o rótulo da esquerda não continua mais subindo depois que seu quadrado para.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> Nota: a assinatura da função de um updater de nível de mobject fica a seu critério: `func()`, `func(m)`, `func(m, dt)` funcionam (despachadas pelo número de parâmetros); filhos aninhados em um `VGroup` também são acionados um a um.
>
> Um updater de nível de cena sempre recebe um parâmetro `dt`, e alterar outros objetos dentro do updater também funciona bem.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `run_time` | `float` | — | a duração a validar (segundos); deve ser positiva, caso contrário um `ValueError` é levantado |
| `method` | `Callable` | — | o método mostrado na mensagem de erro (por exemplo, `self.play`) |
| `parameter_name` | `str` | `"run_time"` | o nome do parâmetro mostrado na mensagem de erro |

Retorna o `float` validado (um valor menor que um quadro gera aviso e é limitado a um quadro).

`win.play` **de fato** o chama para você agora: escrever `run_time` como 0 ou negativo levanta `ValueError` diretamente (o erro amigável do manim), um valor menor que um quadro gera aviso e é limitado a um quadro; `wait` / `wait_until` também passam por `play` e são protegidos da mesma forma. Você também pode chamá-lo manualmente ao escrever sua própria classe de animação que precise validar duração; sem vídeo.

---

Veja também: [Noções básicas de Scene](01-Fundamentos-de-cena.md) · [Sublegendas e som](04-Seções-sublegendas-e-som.md) · [parâmetros de play e wait](../../03-Animações/Comum/02-Parâmetros-de-Scene.play-wait-pause-wait_until.md) · [Updaters](../../02-Mobject/08-Updaters-métodos-em-Mobject.md) · [Métodos de gravação](../../00-Introdução/03-Métodos-de-gravação.md)
