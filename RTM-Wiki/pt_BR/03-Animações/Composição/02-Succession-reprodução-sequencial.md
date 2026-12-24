# Succession: reprodução sequencial

A segunda metade do "8. Composing animations" do handbook: uma composição serial em que uma animação termina antes de a próxima tocar, com apenas uma animação filha em execução por vez. Usa a implementação própria do RTM e é verificado que renderiza; `Wait` pode ser usado diretamente como animação filha para deixar um espaço em branco.

## Parâmetros

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

Herda `Succession(AnimationGroup)`, fonte `animation/composition.py`. **Uma termina antes de a próxima tocar** (`lag_ratio` tem padrão fixo em `1`, ou seja, 100% de sucessão), usado para organizar uma ordem narrativa: wait → add → wait → transform… reunindo várias peças de ação em um único `play`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animações filhas (listas/geradores são achatados automaticamente; cada uma passa por `prepare_animation`). **O que pode ser passado**: qualquer animação, um builder `.animate` e `Wait` |
| `lag_ratio` | `float` | `1` | padrão fixo de 100% de sucessão; defina abaixo de 1 para deixar animações adjacentes se sobreporem. O `Succession` próprio do RTM agora herda o `AnimationGroup` do RTM, então este parâmetro tem efeito |
| `**kwargs` | `Any` | — | o mesmo que `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` e os parâmetros comuns de `Animation`; `run_time` agora é aceito: quando não é `None`, ele estica todo o eixo serial proporcionalmente (`None` = a soma dos `run_time` das animações filhas) |

> **Retorna**: uma `Animation` (entregue-a a `play`).

> `Wait` (já suportado) pode ir direto para a linha do tempo do `Succession` como animação filha para deixar um espaço em branco entre duas peças de ação; a classe base `Animation` também pode ser instanciada diretamente como preenchimento (veja [Wait, rate and speed](../Espera-e-Taxa/01-Espera-taxa-e-velocidade-Wait-ChangeSpeed-Animation.md)).
>
> Para as conclusões medidas sobre `AnimationGroup` e `LaggedStart`/`LaggedStartMap`, veja [01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap](01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap.md).

#### Exemplo: mover → mover → branco → recolorir, quatro segmentos agendados em um único play

Três quadrados se alinham, e um único `play` agenda todos os quatro segmentos "mover → mover → `Wait` branco → recolorir" na linha do tempo serial.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela do RTM
        win.scene = self   #vincula a janela do manim chamada "self" à janela do RTM chamada "win"
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #rótulos de assinatura
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   #quadrado azul
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   #quadrado verde
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   #quadrado cinza
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   #rótulos e quadrados surgem com fade
        win.play(Succession(                                      #parâmetro "*animations" (4 animações filhas)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            #parâmetro "*animations" (Wait usado diretamente como segmento vazio)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   #segura para ver o resultado
        win.close()   #fecha a janela do RTM
```

O que este código faz: o quadrado azul se move até a posição do quadrado verde (1 segundo), em seguida o quadrado verde se move até a posição do quadrado cinza (1 segundo), depois `Wait(0.6)` deixa um branco por 0,6 segundos, e por fim o quadrado cinza fica vermelho ao longo de 0,8 segundos.

Os quatro segmentos são reunidos em um único `play`; apenas um pequeno segmento se move por vez, então a ordem é absolutamente confiável (compare com o comportamento paralelo/escalonado de `AnimationGroup`). Quando nenhum `run_time` de nível de grupo é passado, a duração total é a soma dos `run_time` das animações filhas.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> Nota: quando `Succession` não recebe um `run_time` de nível de grupo, a duração total = a **soma** dos `run_time` das animações filhas; passar `run_time` estica todo o eixo serial proporcionalmente. `Wait` pode simplesmente ser passado como animação filha. Se você quiser que as animações filhas se **sobreponham**, defina `lag_ratio` abaixo de 1, ou troque para `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`.

#### Exemplo: rate_func=smooth aplicado a toda a linha do tempo serial

Dois círculos se movem para cima um após o outro; o `rate_func=smooth` de nível de grupo se aplica a toda a linha do tempo serial.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela do RTM
        win.scene = self   #vincula a janela do manim chamada "self" à janela do RTM chamada "win"
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #rótulos de assinatura
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   #círculo vermelho
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   #círculo azul
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   #rótulos e círculos surgem com fade
        win.play(Succession(                                      #parâmetro "rate_func" (aplicado a toda a linha do tempo serial)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   #segura para ver o resultado
        win.close()   #fecha a janela do RTM
```

O que este código faz: dois círculos se movem para cima um após o outro, e `smooth` atua como `rate_func` de **nível de grupo** sobre toda a linha do tempo serial — o início e o fim do conjunto todo entram e saem suavemente e a junção no meio também é suave, em vez de cada animação filha suavizar uma vez por conta própria.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> Nota: o `rate_func` de nível de grupo atua sobre a **linha do tempo serial inteira** (suavização no início/fim, suavidade nas emendas); para ajustar o ritmo de uma animação filha, escreva `rate_func` no próprio construtor dessa animação filha.

### Diferença em relação às proporções de defasagem

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| Ritmo padrão | `lag_ratio=1`, totalmente serial | `lag_ratio=0`, totalmente paralelo | `lag_ratio=0.05`, leve escalonamento |
| Em qualquer instante | apenas uma animação filha | todas / sobrepostas pela proporção | majoritariamente sobrepostas |
| Uso típico | ordem narrativa, explicação passo a passo | ações lado a lado, composição geral | aparição em fluxo, uma a uma |

Não demonstrado: `lag_ratio` — suportado, não demonstrado aqui; `run_time` — suportado (quando não é `None`, estica todo o eixo serial proporcionalmente), não demonstrado aqui (os exemplos não o passam, então o padrão é a soma dos `run_time` das animações filhas).

---

Veja também: [AnimationGroup and lag ratios](01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap.md) · [Wait, rate and speed](../Espera-e-Taxa/01-Espera-taxa-e-velocidade-Wait-ChangeSpeed-Animation.md) · [Updater animations](../Animações-com-Updater/01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md)
