# Funções utilitárias de updater e objetos que mudam automaticamente: 12.1 + changing.py

Esta página cobre duas coisas: as funções utilitárias de updater 12.1 (funções de nível de módulo, não classes de animação) e os objetos que mudam automaticamente ao longo do tempo (`changing.py`).

O primeiro retorna um **mobject com um updater anexado**; o segundo é um **Mobject que carrega seu próprio updater (não uma Animation)**. Ambos são usados da mesma forma: chame primeiro e depois `self.add(...)`; não é necessário `play`.

Tudo renderizado e verificado (`override_animation` está conectado, mas não tem diferença visível de parâmetro; veja o final da página). Para as classes de animação, veja [01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares](01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md).

## Parâmetros

### Funções utilitárias de updater 12.1 (funções de nível de módulo, não classes de animação)

**Propósito**: maneiras convenientes de anexar um updater a um objeto. **Retorna**: o mobject que recebeu o updater (basta `self.add(...)` nele).

| Função (fonte `mobject_update_utils.py`) | Assinatura | Propósito |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | **regenera** o objeto a cada quadro com `func()` (`mob.become(func())`); combiná-lo com `ValueTracker` para desenhar "uma tangente / círculo auxiliar que muda com um parâmetro" é o uso clássico |
| `always` | `always(method, *args, **kwargs) -> Mobject` | chama `method(*args, **kwargs)` a cada quadro (`method` deve ser um método vinculado de um mobject), por exemplo, `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | igual a `always`, mas os argumentos são **funções geradoras** reavaliadas a cada quadro, por exemplo, `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | desloca `rate` unidades ao longo de `direction` por segundo a velocidade constante |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | rotaciona `rate` radianos por segundo (`**kwargs` vão para `rotate`, por exemplo, `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | transforma qualquer animação **em um updater naquele mobject**: sem `play`; ele avança automaticamente com o tempo da cena; `delay` é o atraso em segundos |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, um loop infinito |
| `override_animation` | `override_animation(animation_class) -> decorator` | decora um método de uma subclasse de `Mobject` para que uma determinada classe de animação seja **sobrescrita** naquele mobject (fonte `animation/animation.py`). Agora conectado: o `Animation.__new__` do RTM consulta o registro de sobrescrita, `animation_override_for` oferece suporte a fallback de mesmo nome entre namespaces, `use_override=False` mantém a classe original, e funciona nos dois sentidos; não há diferença visível de parâmetro, então não é demonstrado |

Início rápido:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # sem play; escreve automaticamente com o tempo
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**Registra o caminho traçado por uma função de ponto e o desenha como uma linha**: a cada quadro ele chama `traced_point_func()` (uma função sem argumentos, normalmente `dot.get_center`) e acrescenta o novo ponto a si mesmo. Quando `dissipating_time` é fornecido, o traço **se dissipa segmento por segmento** após essa quantidade de segundos, produzindo um efeito de rastro. **Herda** `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | uma função sem argumentos que retorna o ponto rastreado (por exemplo, `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | largura da linha do traço |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | cor do traço |
| `dissipating_time` | `float \| None` | `None` | duração da dissipação; `None` = mantido para sempre |
| `**kwargs` | … | — | outros parâmetros de `VMobject` (`stroke_opacity=[0,1]` dá um rastro translúcido, `fill_opacity`, …) |

> **Retorna**: uma instância de `TracedPath` (é um `VMobject`; basta `self.add(...)` nela).

Início rápido:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

Envolve um objeto em uma **borda que continua mudando de cor e sendo desenhada de ida e volta**, ciclando automaticamente; bom para manter um trecho de texto continuamente chamativo. A borda é feita de duas cópias de contorno, uma "desenhando" e outra "sumindo". **Herda** `AnimatedBoundary(VGroup)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | o objeto ao redor do qual a borda é desenhada |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | sequência de cores usada ciclicamente |
| `max_stroke_width` | `float` | `3` | largura máxima do contorno |
| `cycle_rate` | `float` | `0.5` | multiplicador da velocidade do ciclo |
| `back_and_forth` | `bool` | `True` | `True` desenha de ida e volta, `False` cicla em um sentido |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | rate function para desenhar / sumir |
| `**kwargs` | … | — | parâmetros de `VGroup` |

> **Retorna**: uma instância de `AnimatedBoundary` (um `VGroup`; basta `self.add(...)` nela).

Início rápido:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### Exemplo: utilitários 12.1 / TracedPath / AnimatedBoundary item por item

O clipe final desta página demonstra um segmento de cada, na ordem always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary, com cada parâmetro rotulado na tela.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ no final do arquivo


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   #title usa apenas ASCII: o fallback de fonte dos dois mecanismos é mais estável
        win.play(Write(title), run_time=1.5)

        # —— Etapa 1: always_redraw(func) —— regenera o objeto a partir de func() a cada quadro ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # parâmetro func: regenerado a cada quadro ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Etapa 2: always / f_always —— chama um método vinculado a cada quadro / reavalia os argumentos a cada quadro ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # parâmetro method(*args): argumentos fixos, chamado a cada quadro ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # parâmetro method(*funções geradoras): reavaliadas a cada quadro ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Etapa 3: always_shift / always_rotate —— sem play, muda automaticamente com o tempo ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # parâmetro direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # parâmetro rate=PI ✓ (padrão 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Etapa 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # parâmetro animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # parâmetro cycle=False / delay=0.3 ✓
        cycle_animation(                                    # parâmetro animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # a própria animação não é executada; o updater avança com o tempo
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Etapa 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— registra o caminho de um ponto e o desenha como uma linha ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # parâmetro traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # parâmetro stroke_width=5 ✓ (padrão 2)
            stroke_color=YELLOW,                            # parâmetro stroke_color=YELLOW ✓ (padrão WHITE)
            dissipating_time=0.6,                           # parâmetro dissipating_time=0.6 ✓ (o rastro se dissipa)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Etapa 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # parâmetro vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # parâmetro colors ✓ (padrão [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # parâmetro max_stroke_width=4 ✓ (padrão 3)
            cycle_rate=3,                                   # parâmetro cycle_rate=3 ✓ (padrão 0.5)
            back_and_forth=True,                            # parâmetro back_and_forth=True ✓ (desenha de ida e volta)
            draw_rate_func=smooth,                          # parâmetro draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # parâmetro fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: seis segmentos de "ele se move sem play".

- Segmento 1: `always_redraw` regenera um ponto azul a cada quadro a partir do ângulo do `ValueTracker`; leve `alpha` de 0 a π e você vê o ponto percorrer um arco.
- Segmento 2: `always` faz um quadrado laranja executar `next_to(the red dot, DOWN)` a cada quadro; `f_always` faz o rótulo grudar no ponto vermelho usando um `dot2.get_center` **reavaliado**. O ponto vermelho se move 5 unidades para a direita.
- Segmento 3: `always_shift` + `always_rotate` fazem um triângulo subir e girar ao mesmo tempo; você apenas `Wait(1.5)` e o tempo segue sozinho.
- Segmento 4: `turn_animation_into_updater(Write(...))` escreve automaticamente "Welcome" após um atraso de 0,3 s, e `cycle_animation(ApplyWave(...))` repete uma onda para sempre; durante `Wait(2.0)`, apenas os updaters se movem.
- Segmento 5: `TracedPath` desenha a trajetória do ponto inicial do círculo em rotação como um rastro amarelo (`dissipating_time=0.6`; ele se dissipa à medida que é desenhado).
- Segmento 6: `AnimatedBoundary` envolve "So shiny!" em uma borda de ida e volta que cicla vermelho/verde/azul.

Cada segmento termina com `clear_updaters()` antes de limpar o palco, para que um updater não sobreviva até o próximo segmento.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> Nota:
>
> - Esses objetos "que mudam automaticamente" só se movem porque **o tempo da cena avança**. No RTM, você precisa de `win.play(Wait(...))` (ou algum outro play) para deixar o tempo fluir; apenas `self.add` e esperar não faz nada.
> - `turn_animation_into_updater` / `cycle_animation` agora estão conectados às próprias classes de animação do RTM (`t = origin + alpha*run_time` com acionamento normalizado, removidos no final; animações do manim ainda passam por suas funções originais), e ambas as fontes podem ser fornecidas; os exemplos desta página permanecem com as classes nativas do manim (a demonstração não foi renderizada novamente).
> - o `method` de `always`/`f_always` deve ser um **método vinculado** de um mobject.
> - Lembre-se de `clear_updaters()` antes de trocar de segmento; caso contrário, o objeto continua sendo arrastado pelo updater antigo.

Veja também: [Animações de updater](01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md) · [Updaters (métodos de Mobject)](../../02-Mobject/08-Updaters-métodos-em-Mobject.md) · [Funções utilitárias de updater (Mobject)](../../02-Mobject/08b-Utilitários-de-updater-nível-de-módulo.md)
