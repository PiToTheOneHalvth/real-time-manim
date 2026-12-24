# Espera, taxa e velocidade: Wait / ChangeSpeed / Animation

As classes agrupadas em "espera e taxa":

- `Wait`: uma espera pura.
- `ChangeSpeed`: atribui um multiplicador de velocidade a qualquer animação por porcentagem de tempo.
- `Animation`: a classe base, instanciada diretamente como um placeholder.

Todos os três foram medidos para renderizar (`Wait` usa a implementação própria do RTM; `ChangeSpeed` é conectado por `window/patches.py` com `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` (não em `compat.py`); `Animation` é a classe base do manim renderizada pela linha do tempo). Também está incluída uma comparação na mesma cena de 8 `rate_func`s.

## Parâmetros

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

Herda de `Wait(Animation)`. É a animação "não faz nada": uma espera pura de `run_time` segundos.

`stop_condition` é uma função sem argumentos avaliada a cada quadro; retornar um valor verdadeiro a encerra antecipadamente; `frozen_frame` controla se ela é renderizada como um quadro estático (`None` deixa a cena decidir automaticamente, enquanto `False` ainda executa os updaters). Você só precisa construir `Wait` explicitamente quando quiser **colocá-la em uma linha do tempo de `Succession`/`AnimationGroup`**.

API relacionada: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | segundos de espera |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | a condição de término avaliada a cada quadro; encerra antecipadamente quando verdadeira; **fornecê-la junto com `frozen_frame=True` gera `ValueError`** (o mesmo erro do manim). O próprio `Wait` do RTM também a suporta, veja [Reproduzir e esperar (capítulo Cenas)](../../01-Cenas-e-Câmeras/Cenas/03-Play-e-wait-a-família-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | se deve congelar o quadro; `None` decide automaticamente (congela quando a cena não tem nenhum updater, caso contrário avança); durante `True` os updaters nunca são acionados e a imagem fica congelada |
| `rate_func` | `Callable` | `linear` | a função de progresso durante a espera (normalmente não é preciso alterar — não há nada interpolável na tela durante uma espera) |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` |

> **Retorna**: uma `Animation` (entregue-a a `play`, ou coloque-a em uma linha do tempo de `Succession`/`AnimationGroup`).

#### Exemplo: espera pura de 1.7 segundos com run_time

Um quadrado azul com `Wait(1.7)` simplesmente para por 1.7 segundos, entrando e saindo da cena com `FadeIn`/`FadeOut` ao redor.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # criar uma janela RTM
        win.scene = self   # vincular a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escrever o título

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # o quadrado azul durante a espera
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # o texto de dica de espera
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # o rótulo e o quadrado aparecem com fade in
        win.play(Wait(1.7))   # parâmetro "run_time": espera 1.7 segundo sem fazer nada
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # o grupo inteiro desaparece com fade out para encerrar
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: depois que o rótulo aparece gradualmente, o `win.play(Wait(1.7))` para por 1.7 segundos — `run_time` é o número de segundos que ele para, a imagem congela e nada acontece, então todo o grupo desaparece gradualmente para fechar.

O fade-in e o fade-out de 0.9 segundos em torno da espera permitem que o resultado se estabilize antes e depois.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

Herda de `ChangeSpeed(Animation)`, de `animation/speedmodifier.py`; no lado do RTM, é conectado por **`window/patches.py`** (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` conecta as subanimações próprias do RTM ao `ChangeSpeed` do manim — **não em `compat.py`**).

**Adicionar mudanças de velocidade a outra animação**: especifique multiplicadores de velocidade diferentes em nós dados como porcentagens de `run_time` (`1` = normal, `0.1` = câmera lenta, `0` = parado), com transições suaves entre os nós. Internamente, ele reescreve o `rate_func` das subanimações e recalcula a duração total na nova linha do tempo.

Apenas um `ChangeSpeed` com `affects_speed_updaters=True` pode estar em execução por vez; caso contrário, `AssertionError`.

Método estático `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: apenas updaters adicionados com ele respondem à mudança de velocidade (quando a assinatura da função recebe `dt`, o `dt` com velocidade alterada é fornecido).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | a animação cuja velocidade está sendo alterada (`AnimationGroup` é processado por subanimação e reconstruído como está) |
| `speedinfo` | `dict[float, float]` | — | `{porcentagem de tempo: multiplicador de velocidade}`. **aceita** por exemplo `{0.3:1, 0.6:0.1, 1:1}`; um `0` ausente é preenchido com `1`, um `1` ausente com o último multiplicador |
| `rate_func` | `Callable \| None` | `None` | substitui a rate function da animação envolvida (`None` usa a dela própria) |
| `affects_speed_updaters` | `bool` | `True` | se updaters adicionados com `ChangeSpeed.add_updater` também seguem a mudança de velocidade |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time` é calculado internamente na nova linha do tempo) |

> **Retorna**: uma `Animation` (entregue-a a `play`).

#### Exemplo: speedinfo por porcentagem, dois pontos colidindo

Dois pontos colidindo executam cada um uma translação de 1 segundo (`AnimationGroup` os inicia juntos), envolvida em `ChangeSpeed` para ritmá-los por porcentagem de progresso: velocidade normal nos primeiros 30%, câmera lenta de 0,25× no meio, avanço rápido de 2× no final.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # criar uma janela RTM
        win.scene = self   # vincular a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escrever o título

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura de duas linhas
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # o rótulo e os dois pontos colidindo aparecem com fade in
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # parâmetro "speedinfo": velocidade normal nos primeiros 30%, 0,25× no meio, 2× no final
            rate_func=linear,                      # parâmetro "rate_func"
            affects_speed_updaters=True))          # parâmetro "affects_speed_updaters"
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: os pontos vermelho e azul transladam um em direção ao outro, e `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` os ritma por porcentagem de progresso — velocidade normal nos primeiros 30%, caindo para câmera lenta de 0,25× de 30% a 50% (uma pausa visível), depois avanço rápido de 2× após 50% até o final.

`rate_func=linear` mantém a velocidade constante dentro de cada segmento, sem suavização.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### Exemplo: um updater anexado com add_updater segue a mudança de velocidade

O deslocamento do ponto amarelo não é reproduzido como uma animação, mas acumulado por um updater anexado com `ChangeSpeed.add_updater` de acordo com `dt`; envolvido em `ChangeSpeed(Wait(2.5), ...)`, **até o updater segue a mudança de velocidade** — durante o segmento intermediário de 0,15× o ponto amarelo quase para.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # criar uma janela RTM
        win.scene = self   # vincular a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escrever o título

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura de duas linhas
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # o rótulo e a trilha aparecem com fade in
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # parâmetro "ChangeSpeed.add_updater": anexa um updater que altera a velocidade
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # parâmetro "speedinfo": câmera lenta de 0,15× no meio
                             affects_speed_updaters=True))
        m.clear_updaters()   # desanexa o updater
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o deslocamento do ponto amarelo é acumulado pelo updater anexado com `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` de acordo com `dt`, envolvido em `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` — deslizamento em velocidade normal nos primeiros 30%, quase parando a 0,15× no meio, depois voltando à velocidade normal para terminar.

Após a reprodução, `clear_updaters` o desanexa.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> Nota:
>
> - As chaves de `ChangeSpeed.speedinfo` são **porcentagens de progresso** (0~1), não segundos.
> - Apenas um `affects_speed_updaters=True` pode estar em execução por vez; empilhar vários gera `AssertionError`.
> - Para que seu próprio updater responda à mudança de velocidade, ele deve ser anexado com `ChangeSpeed.add_updater`; o `dt` de um `add_updater` comum não é afetado pela mudança de velocidade.

### `Animation` (a classe base usada diretamente)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

A classe base de todas as animações, de `animation/animation.py`. Quando instanciada diretamente, ela "**ocupa `run_time` segundos sem alterar nada**" (interpola o mobject de volta para si mesmo a cada quadro), comumente usada como placeholder em `Succession`/`LaggedStartMap`.

É também o ponto de partida para animações personalizadas: crie uma subclasse e sobrescreva `interpolate_mobject()` para escrever sua própria animação.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto sobre o qual a animação atua |
| `lag_ratio` | `float` | `0.0` | a proporção de defasagem quando combinada com outras animações |
| `run_time` | `float` | `1.0` | duração (segundos) |
| `rate_func` | `Callable` | `smooth` | função de progresso |
| `reverse_rate_function` | `bool` | `False` | se deve inverter a função de progresso |
| `name` | `str \| None` | `None` | nome da animação |
| `remover` | `bool` | `False` | se deve remover da cena ao terminar |
| `suspend_mobject_updating` | `bool` | `True` | se deve suspender o updater do próprio mobject durante a reprodução |
| `introducer` | `bool` | `False` | se deve adicionar à cena antes da reprodução |
| `use_override` | `bool` | `True` | se deve usar a reescrita de `override_animation` |

> **Retorna**: uma `Animation`. Uma `Animation` simples não altera a imagem; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` não têm efeito visível (veja "Não demonstrável").

#### Exemplo: marcador de posição da classe base por 2.0 segundos

Um `Animation` simples ocupa 2.0 segundos sem mudar nada — o quadrado verde não se move, o que é exatamente como ele é usado como um espaço reservado em uma linha do tempo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # criar uma janela RTM
        win.scene = self   # vincular a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escrever o título

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # o quadrado verde que fica parado como placeholder
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # o rótulo e o quadrado aparecem com fade in
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # parâmetro "mobject" / "run_time" / "rate_func": ocupa 2.0 segundos
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o `Animation(sq, run_time=2.0, rate_func=linear)` interpola o quadrado verde de volta para si mesmo a cada quadro — nada acontece na tela, e a linha do tempo realmente passa 2.0 segundos.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## Visão geral das rate functions

`rate_func` é um parâmetro comum de todas as animações (veja [Parâmetros Comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) para a sintaxe e os padrões).

A mesma animação de translação é comparada com as 8 rate functions mais usadas de uma vez: a família de 4 suavização/impulso roda primeiro, depois os mesmos pontos são redefinidos e a família de 4 ida e volta/ultrapassagem roda.

#### Exemplo: a mesma animação de translação × 8 rate functions

Quatro pontos coloridos executam o mesmo `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)`, alterando apenas `rate_func`: o primeiro lote `linear` / `smooth` / `rush_into` / `rush_from`, e após a redefinição o segundo lote `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # criar uma janela RTM
        win.scene = self   # vincular a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escrever o título

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo aparece com fade in vindo de baixo
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # as quatro trilhas entram no lugar
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # parâmetro "rate_func" x4: executando juntos para separar as posições
        win.play(Wait(0.9))   # pausa para ver o resultado
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # troca o rótulo
        for d in dots1:   # colocá-los de volta no início sem animação: alterar os atributos diretamente
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura do segundo lote
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # o rótulo do segundo lote aparece com fade in
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # parâmetro "rate_func" x4: ida e volta / decaimento / squish / oscilação
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro pontos coloridos em quatro trilhas executam **a mesma** animação de translação, alterando apenas `rate_func` e começando de uma vez, então as posições imediatamente se separam:

- `linear` velocidade constante no meio;
- `smooth` lento nas duas extremidades;
- `rush_into` lento na entrada, rápido na saída;
- `rush_from` rápido na entrada, lento na saída.

Depois, os mesmos pontos são colocados de volta no início sem animação e o segundo lote roda:

- `there_and_back` retorna ao início;
- `exponential_decay` dispara até o final em um único passo;
- `squish_rate_func(linear, .35, .65)` rápido no meio, lento nas duas extremidades;
- `wiggle` oscila para frente e para trás com uma ultrapassagem.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> Nota:
>
> - `squish_rate_func(linear, 0.35, 0.65)` é o idioma "a chamada retorna uma função" — chame-a primeiro para obter a função envolvida, depois passe-a.
> - `rate_func` serve para **animações com deslocamento**; usá-la em `Wait` não tem efeito visível.

---

Veja também: [parâmetros de play e wait](../Comum/02-Parâmetros-de-Scene.play-wait-pause-wait_until.md) · [Succession](../Composição/02-Succession-reprodução-sequencial.md) · [Animações com updater](../Animações-com-Updater/01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md)
