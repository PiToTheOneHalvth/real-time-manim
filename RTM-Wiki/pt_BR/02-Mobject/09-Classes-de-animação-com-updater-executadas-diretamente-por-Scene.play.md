# Classes de animação com updater (executadas diretamente por `Scene.play`)

Três animações com updater que você pode passar para `Scene.play`: animações no estilo callback com um começo e um fim.

## Parâmetros

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto conduzido (ele aparece na cena durante a animação) |
| `update_function` | `Callable[[Mobject], Any]` | — | a função `f(mob)` que recebe `mobject` a cada quadro |
| `suspend_mobject_updating` | `bool` | `False` | se deve pausar o updater **existente** do objeto durante a animação |
| `**kwargs` | `Any` | — | repassado para `Animation` (`run_time=`, `rate_func=`, …) |

> **Retorna**: `Animation`. Ela chama `update_function(mobject)` repetidamente por **toda a duração** do `play`. A diferença em relação a `add_updater`: é uma **animação finita** (ela para quando `run_time` termina), enquanto um updater permanece montado permanentemente.

#### Exemplo: um mostrador que segue o ponto

Um ponto amarelo atravessa a tela. No segundo play o ponto volta e `UpdateFromFunc(lab, follow)` mantém o rótulo **logo acima do ponto**, mostrando sua coordenada x em tempo real — o callback para assim que a animação termina.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # ponto amarelo
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # rótulo do mostrador
        lab.to_edge(UP, buff=0.5)   # coloque-o no topo primeiro
        self.add(dot, lab)   # adiciona à cena

        def follow(m):   # chamada a cada quadro durante a animação: fixa o rótulo acima do ponto e mostra a coordenada x do ponto
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 1.6s

        win.close()   # fecha a janela RTM
```

O que este código faz: o ponto amarelo primeiro atravessa a tela sozinho (o rótulo continua fixado no topo e não se move).

O segundo `play` executa duas animações ao mesmo tempo — o ponto volta enquanto `UpdateFromFunc(lab, follow)` chama `follow` a cada quadro durante **todos os 1,2 segundos**, movendo o rótulo para acima do ponto e escrevendo sua coordenada x (o número rola em tempo real).

Assim que `run_time` acaba, o callback para automaticamente e o rótulo permanece onde o último quadro o deixou.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> Nota: escolha uma das duas opções com `add_updater` — para "seguir para sempre" use um updater, para "seguir apenas durante uma animação" use `UpdateFromFunc`.
>
> O objeto conduzido é adicionado à cena automaticamente (não é preciso `add` nele antes); `suspend_mobject_updating=True` suprime o próprio updater dele durante o callback para que ambos não briguem.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto conduzido |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | a assinatura é `func(mobject, alpha)`, onde `alpha` é o progresso de 0→1 após `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | se deve pausar o updater existente do objeto durante a animação |
| `**kwargs` | `Any` | — | repassado para `Animation` |

> **Retorna**: `Animation`. Uma subclasse de `UpdateFromFunc` para animações personalizadas que **interpolam exatamente pelo progresso** — o callback recebe um `alpha` extra, então ele pode fazer transformações **determinísticas**, como gradientes de cor e mapeamento de posição.

#### Exemplo: interpolação pelo progresso

Um quadrado azul se move do centro para a direita ao longo de 1 segundo enquanto sua cor interpola de azul para vermelho por `alpha` — o próprio progresso vem do argumento `alpha` e é um valor definido em cada quadro.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # quadrado azul
        self.add(sq)   # adiciona à cena
        start = sq.get_center().copy()   # lembra o ponto inicial

        def morph(m, alpha):   # interpola por progresso: cor azul→vermelho, move para a direita
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha vai de 0→1 após rate_func
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o `alpha` que o `morph(m, alpha)` do quadrado recebe é o **progresso após `rate_func`** (por padrão ease-in-out, 0→1) — a cor interpola linearmente via `interpolate_color(BLUE, RED, alpha)` e a posição mapeia linearmente via `start + alpha * RIGHT * 3.0`.

Durante a animação de 1 segundo os dois ficam estritamente em sincronia: na metade do caminho, a cor está exatamente no meio do caminho para o roxo. Este é o caminho mais curto para "conduzir vários atributos a partir de um único callback".

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> Nota:
>
> - `alpha` já passou por `rate_func` — use `rate_func=linear` para velocidade constante.
> - O que o callback faz **precisa ser uma função pura de alpha** (o mesmo alpha dá o mesmo estado), caso contrário a reprodução vai saltar entre quadros repetidos.
> - Transformações incrementais (como girar 5° por quadro) devem usar `UpdateFromFunc` + `dt` ou um updater.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto cuja posição relativa é mantida |
| `tracked_mobject` | `Mobject` | — | o objeto de referência sendo rastreado |
| `**kwargs` | `Any` | — | repassado para `Animation` |

> **Retorna**: `Animation`. Mantém a posição de `mobject` em relação a `tracked_mobject` durante a animação (o deslocamento inicial é registrado e seguido a cada quadro).

#### Exemplo: um satélite e sua referência

Um pequeno círculo roxo fica inicialmente acima de um quadrado verde; executar `MaintainPositionRelativeTo(sat, ref)` junto com um deslocamento do quadrado para a direita mantém o deslocamento, então o círculo viaja junto como um satélite.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # quadrado de referência
        sat = Circle(color=PURPLE, radius=0.35)   # satélite
        sat.next_to(ref, UP, buff=0.25)   # encaixa-o acima da referência primeiro: esta é a posição relativa a manter
        self.add(ref, sat)   # adiciona à cena
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # a posição relativa se mantém: eles se movem juntos
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o círculo roxo primeiro usa `next_to` para ficar logo acima do quadrado verde — esse deslocamento inicial é a "posição relativa" que fica memorizada.

No mesmo `play` o quadrado se move 7 unidades para a direita e `MaintainPositionRelativeTo(sat, ref)` mantém o círculo roxo em sincronia com esse deslocamento a cada quadro, então parece um satélite voando junto com o quadrado. Quando `run_time` termina, a vinculação é liberada e o círculo permanece onde está.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> Nota: a posição relativa é registrada **quando a animação começa** — configure as posições antes de executar.
>
> Depois que a animação termina, a vinculação é liberada automaticamente (não é um acompanhamento permanente); para um acompanhamento permanente use `add_updater(lambda m: m.move_to(ref.get_center() + offset))` ou `always`.

---

Veja também: [Updaters](08-Updaters-métodos-em-Mobject.md) | [Utilitários de updater](08b-Utilitários-de-updater-nível-de-módulo.md) | [ValueTracker](10-ValueTracker-números-animáveis.md)
