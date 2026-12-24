# Rate functions

Uma rate function mapeia o progresso da animação `t ∈ [0, 1]` para o progresso real `f(t)`; passe-a via `play(..., rate_func=...)` — o mesmo deslocamento com uma curva diferente parece completamente diferente.

As funções comuns são exportadas no nível superior (`rate_func=smooth`); os easings padrão `ease_*` **não são exportados**, então você deve escrever `rate_func=rate_functions.ease_out_bounce`. Parentes próximos como `smoothstep` / `smootherstep` e a família `ease_*` passam pelo fallback genérico, renderizados pelo RTM com avaliação ponto a ponto (`use_vectorized=False`; a implementação escalar é igualmente segura).

Os três exemplos desenham “quatro curvas comuns”, “quatro curvas decoradas” e “um movimento × quatro taxas”, respectivamente; todos foram renderizados no RTM.

> **atualização de 2026-10-17 (contagem unificada)**: no manim 0.21 o módulo `manim.utils.rate_functions` **define 50 nomes** = **47 rate functions** (`__all__` lista 17 explicitamente + a família completa `ease_*` de 30 tomada como atributos de módulo) + 2 decoradores (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`) — correspondendo às quatro seções desta página 12 + 5 + 30 + 3 = 50 item por item. `real_time_manim` exporta **17** deles no nível superior (12 comuns + 5 especiais/factory); os 30 `ease_*` e os decoradores/`Protocol` não estão no nível superior e precisam do prefixo `rate_functions.`

## `rate_func` (o parâmetro de animação de `play`)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | Pode ser: uma função comum do nível superior (`linear`, `smooth`, `rush_into`, …), um produto de factory (`squish_rate_func(smooth, 0.2, 0.8)`) ou um easing padrão `rate_functions.ease_*`; entrada `t ∈ [0, 1]`, saída = progresso real (**pode ultrapassar 0-1** — tudo bem para movimento, mas não use funções com overshoot para propriedades do tipo `set_opacity`) |

#### Exemplo: um movimento × quatro taxas

Quatro faixas desenham exatamente a mesma trilha de movimento; em uma pequena caixa à esquerda de cada trilha há uma miniatura da curva de taxa daquela faixa, e quatro pontos da mesma cor partem juntos — só o `rate_func` difere, e suas posições se separam imediatamente; o ponto `there_and_back` até volta ao início no final.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela do manim chamada "self" à janela RTM chamada "win"
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        names = ["linear", "smooth", "rush_into", "there_and_back"]   #uma taxa por faixa
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   #início e fim da trilha de movimento (idênticos para as quatro)
        mx0, mx1 = -5.0, -3.0   #extensão horizontal da pequena caixa de curva à esquerda
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   #coordenada y de cada faixa
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   #pequena caixa vazada como área do gráfico
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   #nome da faixa à esquerda da caixa da curva

            def g(u, f=f):   #desenha a rate function desta faixa na caixa (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   #limita valores fora do intervalo à borda da caixa
                return y + (v - 0.5) * 0.8   #f=0 → base da caixa, f=1 → topo da caixa

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   #miniatura da curva de taxa desta faixa
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   #trilha de movimento (linha cinza translúcida)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   #ponto inicial, mesma cor da curva
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   #nota inferior
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=1.0)   #as quatro faixas e a nota se acomodam
        self.add(*[d for d, _, _ in dots])   #adiciona os quatro pontos à cena (todos partem da extremidade esquerda da trilha)
        win.play(*[d.animate(run_time=2.5, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   #o parâmetro "rate_func": um movimento × quatro taxas partindo juntas
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #fecha a janela RTM
```

O que este código faz: as quatro faixas têm trilhas, pontos de partida e durações idênticos; a única variável é o `rate_func` passado para `animate`:

- `linear` percorre em velocidade constante;
- `smooth` é lento nas duas pontas, rápido no meio;
- `rush_into` começa extremamente lento e dispara no final;
- `there_and_back` vai até o final e retorna ao início.

A curva da mesma cor em cada pequena caixa é o formato de `f(t)` daquela faixa; a posição ao vivo do ponto corresponde à altura da curva quadro a quadro.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> Nota:
>
> - `rate_func` recebe uma função **progresso→progresso**, não um timestamp de easing.
> - Funções como `there_and_back` / `wiggle` retornam a zero no final da animação, o que aparece como “volta ao início” para um movimento; usá-las para controlar propriedades estritamente 0-1 como `set_fill(opacity=...)` se comporta mal.

## Rate functions comuns (usáveis diretamente no nível superior) (12)

| Função | RTM | Frequência | Forma da curva |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | linha identidade `y = t`, velocidade constante |
| `smooth` | — | 🔴 | sigmoide em forma de S (`inflection=10`), início e fim suaves — **padrão do Manim para a maioria das animações** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, primeira derivada 0 nos extremos, o SmoothStep clássico |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, primeira e segunda derivadas 0 nos extremos, mais suave que smoothstep |
| `smoothererstep` | — | ⚪ | versão suave de terceira ordem (até a terceira derivada zero), a forma de S mais suave |
| `there_and_back` | — | 🔴 | ida e volta: 0→1→0, mais rápido no ponto médio, bom para “quicar e reiniciar” |
| `there_and_back_with_pause` | — | 🟡 | como acima, mas permanece no extremo por `pause_ratio=1/3` do tempo antes de retornar |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: dispara perto do final instantaneamente e depois uma longa cauda converge; bom para “entrar voando e assentar” |
| `rush_into` | — | 🟡 | curva acelerada: início muito lento, arrancada forte até o final (parada abrupta) |
| `rush_from` | — | 🟡 | curva desacelerada: início forte, assentamento suave |
| `slow_into` | — | ⚪ | quarto de círculo `sqrt(1−(1−t)²)`: começa em velocidade máxima, decai para 0 (sem ease-in) |
| `double_smooth` | — | ⚪ | um `smooth` sobre cada metade; uma breve “pausa” perto do ponto médio |

#### Exemplo: curvas de quatro rate functions comuns

Em um sistema de coordenadas com o progresso `t` no eixo x e o progresso real `f(t)` no eixo y, desenhe as quatro curvas `linear`, `smooth`, `rush_into`, `rush_from` uma a uma, com uma legenda da mesma cor à direita — quando `f(t)` está acima da diagonal, a animação corre à frente; abaixo, fica atrás.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela do manim chamada "self" à janela RTM chamada "win"
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        x0, x1, y0, y1 = -4.25, 2.45, -2.95, 0.45   #área do gráfico: t da esquerda para a direita, f(t) de baixo para cima
        lo, hi = -0.05, 1.05   #intervalo vertical de exibição (margem de 5% em cada extremidade)

        def plot(f, color):   #desenha uma rate function como curva: mapeia o x da tela de volta para t e então mapeia f(t) para a área do gráfico
            def g(u):
                t = (u - x0) / (x1 - x0)   #x da tela → progresso t
                y = f(t)   #progresso real dado pela rate function
                if y < lo:
                    y = lo   #limita valores fora do intervalo (o wiggle do exemplo 2 ultrapassa 0-1)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   #mapeia para uma coordenada y da cena
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #eixo x: progresso t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #eixo y: progresso real f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nome do eixo x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nome do eixo y
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   #marca da origem
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #marca de t=1
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   #marca de f(t)=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.9)   #primeiro posiciona os eixos

        names = ["linear", "smooth", "rush_into", "rush_from"]   #quatro rate functions comuns
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #a i-ésima curva
            lab = Text(nm, font_size=17, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #desenha cada curva por vez
            win.play(FadeIn(lab), run_time=0.7)   #depois adiciona seu nome
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #fecha a janela RTM
```

O que este código faz: ele primeiro monta o sistema de coordenadas “t na horizontal, f(t) na vertical” e então desenha as quatro rate functions comuns uma a uma:

- cinza `linear` é a diagonal (velocidade constante);
- azul `smooth` é a forma de S, suave nas pontas e íngreme no meio;
- verde `rush_into` fica abaixo da diagonal o tempo todo (início lento, recupera depois);
- vermelho `rush_from` é o oposto (início rápido, final atrasado).

As quatro curvas compartilham um único wrapper `plot`: a coordenada x da tela é mapeada de volta para `t`, e `f(t)` é então mapeado linearmente para a área do gráfico. O sistema de coordenadas é estreitado para `(-4.25..2.45) × (-2.95..0.45)`, e a legenda à direita é alinhada de forma consistente com uma folga em relação às extremidades das curvas, de modo que toda a composição fica centralizada e não toca mais as bordas nem fica sobre as curvas.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> Nota:
>
> - As 12 funções comuns como `linear` / `smooth` são exportadas diretamente no nível superior do `manim`; `from manim import linear` ou `from manim.utils.rate_functions import linear` funcionam ambos.
> - A família `smoothstep`, quando não listada separadamente, passa pelo fallback genérico com avaliação ponto a ponto (`use_vectorized=False`); o formato da curva é idêntico, mas ela não usa o caminho rápido vetorizado.

## Funções de propósito especial e factory (5)

| Função | RTM | Frequência | Formato da curva e uso |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | puxa **para trás** um pouco primeiro e depois dispara até o final — uma sensação elástica de “antecipação” |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, oscilando entre 0 e 1 `wiggles` vezes |
| `lingering` | — | ⚪ | linear em `[0, 0.8]`, depois fica parado nos últimos 20% (final prolongado) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **factory**: atinge apenas `proportion` × o resultado de `func`, sempre “quase lá” |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **factory**: comprime `func` no intervalo de tempo `[a, b]`, mantendo 0 antes e 1 depois |

#### Exemplo: curvas de factory / ida e volta / easing padrão

Quatro rate functions “decoradas” no mesmo sistema de coordenadas:

- `squish_rate_func(smooth, 0.2, 0.8)` comprime a curva em S para 0,2-0,8;
- `wiggle(t, 3)` oscila três vezes;
- `lingering` permanece no final;
- `rate_functions.ease_out_bounce` é uma bola quicando ao aterrissar.

Este grupo ultrapassa 0-1, então o intervalo do eixo y é ampliado para −1,1-1,4.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import rate_functions
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela do manim chamada "self" à janela RTM chamada "win"
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        x0, x1, y0, y1 = -4.85, 1.85, -2.95, 0.45   #área do gráfico
        lo, hi = -1.1, 1.4   #este grupo ultrapassa 0-1 (o wiggle oscila, o ease puxa para trás), então amplie o intervalo

        def ypos(v):   #converte um valor de f para uma coordenada y da cena (para rótulos de marca)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   #da mesma forma, desenha uma rate function como curva
            def g(u):
                t = (u - x0) / (x1 - x0)   #x da tela → progresso t
                y = f(t)   #progresso real dado pela rate function
                if y < lo:
                    y = lo   #limita aos limites de exibição
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #eixo x: progresso t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #eixo y: progresso real f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nome do eixo x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nome do eixo y
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   #três marcas do eixo y: 1 no topo, 0 no meio, -1 na base
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #marca de t=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.9)   #primeiro posiciona os eixos

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   #quatro rate functions "decoradas"
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #a i-ésima curva
            lab = Text(nm, font_size=16, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #desenha cada curva por vez
            win.play(FadeIn(lab), run_time=0.7)   #depois adiciona seu nome
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #fecha a janela RTM
```

O que este código faz: cada uma das quatro curvas é uma “decoração”.

- roxo é o produto da factory `squish_rate_func(smooth, 0.2, 0.8)` — a curva em S que antes ocupava todo o intervalo é comprimida para 0,2-0,8 (horizontal nas duas pontas);
- vermelho `wiggle(t, 3)` balança para frente e para trás três vezes entre 0 e 1;
- amarelo `lingering` completa 80% e então fica parado;
- azul-petróleo `ease_out_bounce` é o quique de aterrissagem entre os easings padrão: ultrapassa 1 e volta quicando.

Juntas, as quatro mostram que uma rate function não precisa ser um nome predefinido: você pode fabricá-la na hora com uma factory, e ela pode até ultrapassar 0-1. O layout também é recentralizado para os nomes mais longos à direita (`(-4.85..1.85) × (-2.95..0.45)`), com os nomes alinhados à esquerda e uma folga em relação aos extremos das curvas, então nada se sobrepõe a uma curva nem sai da tela.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> Nota:
>
> - `squish_rate_func` é uma **factory** — você deve chamá-la (`squish_rate_func(smooth, 0.2, 0.8)` retorna uma nova função); escrever `rate_func=squish_rate_func` passa a factory em si e só explode em tempo de execução.
> - `ease_out_bounce` não é exportada no nível superior; escreva o caminho completo `rate_functions.ease_out_bounce`.

## Easings padrão `rate_functions.ease_*` (30, de easings.net)

> 10 famílias × 3 tipos (`_in` ease-in / `_out` ease-out / `_in_out` ambas as pontas), **todas devem ter o prefixo `rate_functions.`**; o exemplo 2 já apresenta `ease_out_bounce` (quique de aterrissagem), e o restante dessa família é desenhado exatamente da mesma forma.

| Família | Ease-in `ease_in_*` | Ease-out `ease_out_*` | Ease-in-out `ease_in_out_*` | Caráter da família |
| --- | --- | --- | --- | --- |
| `_sine` | aceleração senoidal com início lento | desaceleração senoidal com final lento | lento nas duas pontas, rápido no meio | mais suave, sem overshoot |
| `_quad` | início com aceleração quadrática | desaceleração quadrática até o final | quadrática, lenta nas duas pontas | sensação básica de aceleração |
| `_cubic` | início cúbico (quase não se move no começo) | final cúbico | cúbica, lenta nas duas pontas | quanto maior a potência, mais acentuado o meio |
| `_quart` | início quártico | final quártico | quártica, lenta nas duas pontas | como acima, mais extremo |
| `_quint` | início quíntico | final quíntico | quíntica, lenta nas duas pontas | o polinômio com o início mais sem graça entre as 10 famílias |
| `_expo` | exponencial: quase não se move nos primeiros 90% | exponencial: chega instantaneamente e depois ajusta finamente | quase parada nas duas pontas | contraste mais forte |
| `_circ` | ease-in em arco circular | ease-out em arco circular | circular, lento nas duas pontas | uma sensação distinta de ângulo reto na fronteira |
| `_back` | puxa para trás, ultrapassa e então retorna | ultrapassa o alvo e então ricocheteia uma vez | puxa para trás uma vez em cada ponta | **tem recuo/overshoot** |
| `_elastic` | oscilação de estiramento de mola no início (pode ser negativa) | oscilação de rebote de mola no final | oscila nas duas pontas | oscilação mais pronunciada, pode ultrapassar [0,1] |
| `_bounce` | quique reverso (como uma aterrissagem reproduzida) | bola quicando várias vezes ao aterrissar | quica nas duas pontas | quique em degraus |

> Nota: os valores intermediários de `_back`, `_elastic` e `_bounce` ultrapassam `[0, 1]`; tudo bem para animações de movimento, mas não os use para controlar propriedades estritamente 0-1 como `set_opacity`.

## Decoradores e protocolo (raramente usados, 3)

> Estes 3 nomes **não** são exportados no nível superior do `manim` e precisam do prefixo `rate_functions.`; nenhum é nativo do RTM (fallback genérico).

| Nome | Tipo | Significado |
| --- | --- | --- |
| `unit_interval(func)` | decorador | garante `t<0 → 0`, `t>1 → 1`, chamando o original só dentro do intervalo; aplicado a todas as rate functions de “progresso normal” |
| `zero(func)` | decorador | garante que `t` fora de `[0,1]` retorne 0; usado por `there_and_back`, `wiggle` para “reiniciar no final” |
| `RateFunction` | classe Protocol | para anotações de tipo: `def __call__(self, t: float, *args, **kwargs) -> float` |

Não demonstrado: `unit_interval` / `zero` / `RateFunction` — os decoradores envolvem outras funções e o Protocol é apenas para tipos, então um clipe separado seria idêntico em quadros à função original (as curvas do exemplo 1 já são a forma final após `unit_interval` ser aplicado).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` e outras variantes em forma de S, além dos 29 `ease_*` restantes — desenhados exatamente como nos exemplos 1/2 (usando o mesmo `plot`); as diferenças de formato estão na tabela acima.

`running_start` / `not_quite_there` e outros não listados passam pelo fallback genérico; veja a tabela para os formatos.

---

Veja também: [Cores](01-Cores-1-o-objeto-ManimColor-e-transformações-de-cor.md) | [Direções e Constantes](03-Direções-e-constantes-matemáticas.md)
