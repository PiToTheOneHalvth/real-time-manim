# AnimationGroup e razões de defasagem: LaggedStart / LaggedStartMap

A primeira metade do capítulo "8. Composing animations" do manual: a ferramenta básica de composição que reproduz várias animações como uma só, mais suas duas variantes escalonadas em fluxo.

`AnimationGroup` usa a implementação própria do RTM. `LaggedStart` / `LaggedStartMap` não estão na lista de exportações próprias do RTM; usam as classes nativas do manim renderizadas pela linha do tempo do RTM, e tanto o escalonamento em fluxo quanto os efeitos de animação em lote mediram idêntico.

## Parâmetros

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

Herda de `AnimationGroup(Animation)`, fonte `animation/composition.py`. Reproduz várias animações **como uma única animação**: com `run_time=None` a duração total é automaticamente o tempo final máximo da linha do tempo disposta por `lag_ratio`; se `run_time` for dado, o conjunto é esticado/comprimido até essa duração. `lag_ratio` decide **em que fração da animação anterior a próxima começa** (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

Os filhos podem ser qualquer animação ou um construtor `.animate`, e os `AnimationGroup`s podem ser **aninhados**.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animações filhas (listas/geradores são achatados automaticamente; cada uma passa por `prepare_animation`). **O que pode ser passado**: qualquer animação e um construtor `.animate` |
| `group` | `Group \| None` | `None` | especifica manualmente o contêiner do grupo inteiro; por padrão os mobjects de todas as animações filhas não introdutoras são reunidos em um `Group`. Aceito com semântica CE (os mobjects do contêiner são reunidos no grupo e retornados por `get_all_mobjects()`) |
| `run_time` | `float \| None` | `None` | duração total; `None` = calculada automaticamente a partir da linha do tempo dos filhos. A passagem no construtor agora é suportada: quando não é `None`, a linha do tempo dos filhos é esticada/comprimida como um todo com semântica CE; a atribuição de atributo `ag.run_time = 1.8` continua funcionando (o exemplo a usa) |
| `rate_func` | `Callable` | `linear` | função de taxa **no nível do grupo** (aplicada à linha do tempo inteira; as animações filhas mantêm sua própria `rate_func`). **O que pode ser passado**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` todos começam juntos; `0.5` a próxima começa quando a anterior está pela metade; `1` totalmente em sucessão |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock` não é suportado e é **explicitamente rejeitado**: `True` lança `ValueError` |

> **Retorna**: uma `Animation` (entregue-a a `play`).

Dicas de composição (mesma seção do manual):

- passar `run_time=1.5` no nível de `play` achata várias animações uniformemente;
- `lag_ratio=0.3` produz um efeito de "começar em turno";
- ao aninhar, o nível externo molda o ritmo geral e o nível interno os movimentos pequenos;
- um `lag_ratio=1` externo significa "o grupo anterior termina completamente antes de o próximo ser reproduzido".

#### Exemplo: três construtores .animate começam em turno, o eixo inteiro esticado para 1,8 segundos

Um quadrado vermelho, um círculo azul e um triângulo verde recebem cada um um `.animate.shift` empacotado em um `AnimationGroup`; `lag_ratio=0.5` faz as três ações começarem em turno; a atribuição de atributo `ag.run_time = 1.8` estica a linha do tempo inteira para 1,8 segundos.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #rótulos da assinatura
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #quadrado vermelho
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #círculo azul
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #triângulo verde
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #rótulos e formas surgem com fade
        ag = AnimationGroup(                                      #parâmetro "*animations" (3 construtores .animate)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #parâmetro "lag_ratio" (vermelho → azul → verde começam em turno)
            rate_func=linear,                                     #parâmetro "rate_func" (nível do grupo)
        )
        ag.run_time = 1.8                                         #parâmetro "run_time" (a atribuição de atributo estica o eixo inteiro para 1,8s)
        win.play(ag)   #as três ações começam em turno
        win.play(Wait(1.6))   #segura para ver o resultado
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado vermelho se move primeiro, o círculo azul só começa quando o quadrado vermelho está pela metade, e o triângulo verde espera mais uma rodada — `lag_ratio=0.5` é "a próxima começa quando a anterior está 50% concluída".

Depois que as três ações são reunidas em um único `play`, a atribuição de atributo `ag.run_time = 1.8` estica a linha do tempo inteira para 1,8 segundos.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> Nota: `lag_ratio` é "**em que fração da animação anterior** a próxima começa", não uma pausa em segundos.
>
> - `0.5` = metade concluída
> - `1` = totalmente em sucessão
> - `0` = todas juntas
>
> Tanto passar `run_time` ao construtor quanto a atribuição de atributo `ag.run_time = 1.8` funcionam.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

Herda de `LaggedStart(AnimationGroup)`, fonte `animation/composition.py`. É uma versão de conveniência do `AnimationGroup`: `lag_ratio` tem padrão **0.05**, ou seja, "a próxima começa depois que a anterior foi reproduzida 5%", usada para criar um **escalonamento em fluxo**. A semântica é exatamente a mesma do `AnimationGroup`; apenas o padrão é escalonado em vez de simultâneo.

O exemplo usa o `LaggedStart` nativo do manim renderizado pela linha do tempo do RTM; o escalonamento funciona normalmente.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animações filhas, como em `AnimationGroup`. **O que pode ser passado**: por exemplo `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | razão de defasagem (diferente do `0` de `AnimationGroup`). **O que pode ser passado**: 0~1 |
| `**kwargs` | `Any` | — | o mesmo que `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` e os parâmetros comuns de `Animation` |

> **Retorna**: uma `Animation` (entregue-a a `play`).

#### Exemplo: 5 pontos coloridos surgem com um escalonamento em fluxo

Cinco `FadeIn`s em cores diferentes vão para `LaggedStart`, com a razão de defasagem elevada a 0,3; os pontos surgem um após o outro como um fluxo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #rótulos da assinatura
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #cores das 5 faixas
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 pontos coloridos
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #rótulos surgem com fade
        win.play(LaggedStart(                                    #parâmetro "*animations" (5 FadeIns em cores diferentes)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #parâmetro "lag_ratio" (escalonamento em fluxo)
            run_time=2.5,                                        #parâmetro "run_time"
        ))
        win.play(Wait(1.6))   #segura para ver o resultado
        win.close()   #fecha a janela RTM
```

O que este código faz: a única diferença em relação a `AnimationGroup` é o padrão — `LaggedStart` define `lag_ratio` como 0,05 por padrão, e aqui ele é elevado a 0,3. Os cinco pontos surgem um após o outro como um fluxo, e `run_time=1.6` controla a duração total do grupo.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> Nota: `LaggedStart` / `LaggedStartMap` não estão na lista de exportações próprias do RTM de 39 classes. O exemplo (veja o bloco de código) pode simplesmente usar `from real_time_manim import LaggedStart`; o que você recebe é a **versão embutida do ManimCE** (o nível superior = `from manim import *`, então `from manim import LaggedStart` é a mesma classe). A linha do tempo a conduz como de costume, idêntica quadro a quadro à CE.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

Herda de `LaggedStartMap(LaggedStart)`, fonte `animation/composition.py`. Para **cada submobject** de `mobject` ele constrói um `animation_class` e os reproduz escalonados — o caminho mais curto para "aplicar uma animação a uma família inteira por classe". `arg_creator(submob)` transforma um submobject na lista de argumentos dessa animação; quando não é fornecido, o próprio submobject é passado por padrão.

O exemplo igualmente usa a classe nativa do manim e foi renderizado de verdade.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | a classe de animação a instanciar em lote. **O que pode ser passado**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | o contêiner percorrido, **submobject** por submobject |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (tupla de argumentos da animação)`; com `None`, `submob` é passado como o único argumento. **O que pode ser passado**: por exemplo `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | duração total do grupo |
| `lag_ratio` | `float` | `0.05` | razão de defasagem (se passada novamente em `**kwargs` ela é removida; este parâmetro prevalece) |
| `**kwargs` | `Any` | — | parâmetros passados a **cada** instância de `animation_class` (por exemplo `rate_func=there_and_back`) |

> **Retorna**: uma `Animation` (entregue-a a `play`).

#### Exemplo: arg_creator tinge cada letra de amarelo em turno e depois reverte

`arg_creator` transforma cada letra de "manim" em `ApplyMethod(set_color)`; cada letra é tingida de amarelo e então, via `there_and_back`, retorna à sua própria cor.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #rótulos da assinatura
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #a palavra tingida letra por letra
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #rótulos e palavra surgem com fade
        win.play(LaggedStartMap(                                 #parâmetro "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #parâmetro "arg_creator" (submob -> tupla de argumentos)
            lag_ratio=0.15,                                      #parâmetro "lag_ratio"
            run_time=3.2,                                        #parâmetro "run_time"
            rate_func=there_and_back,                            #parâmetro "**kwargs" (repassado a cada animação filha)
        ))
        win.play(Wait(1.6))   #segura para ver o resultado
        win.close()   #fecha a janela RTM
```

O que este código faz: não é preciso escrever à mão 5 `ApplyMethod`s — `LaggedStartMap` percorre cada letra de "manim" e `arg_creator` transforma um submobject em argumentos da animação (aqui, tingindo-o de amarelo). `there_and_back` é passado a cada animação filha através de `**kwargs`, então uma letra retorna à sua cor original após ser tingida.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> Nota: os `**kwargs` de `LaggedStartMap` são passados a **cada animação filha** (como `rate_func=there_and_back` aqui), e não a parâmetros de nível do grupo; quando `arg_creator` não é fornecido, o próprio submobject é usado como o único argumento.

---

Veja também: [Succession](02-Succession-reprodução-sequencial.md) · [Special entrances](../Movimento-e-Rotação/03-Entradas-especiais-Broadcast.md) · [play and wait parameters](../Comum/02-Parâmetros-de-Scene.play-wait-pause-wait_until.md)
