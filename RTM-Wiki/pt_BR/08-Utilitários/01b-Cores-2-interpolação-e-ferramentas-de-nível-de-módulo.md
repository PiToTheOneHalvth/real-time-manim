# Cores (2): interpolação e ferramentas de nível de módulo

Continuando de [Cores](01-Cores-1-o-objeto-ManimColor-e-transformações-de-cor.md): interpolação de duas cores para `ManimColor`, uma tabela rápida de métodos por canal e interpolação / média / escolha aleatória de cores, além de um conjunto de funções de conversão cor↔float, todas disponíveis via `from manim import ...`. Ambos os exemplos desta página foram renderizados em RTM (o exemplo de cores aleatórias usa uma seed fixa para que ambos os motores desenhem as mesmas cores).

## Parâmetros

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

Interpolação linear no espaço RGBA: `alpha=0` é self, `alpha=1` é `other`; gradientes, coloração orientada por valor e transições de cor animadas dependem todos dela.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `other` | `ManimColor` | obrigatório | cor de destino; qualquer cor analisável funciona |
| `alpha` | `float` | obrigatório | posição de interpolação 0-1; 0 = self, 1 = destino, linear entre eles |

> **Retorna**: um novo `ManimColor` (o original permanece inalterado).

#### Exemplo: uma faixa de interpolação `RED → BLUE` em nove passos

`alpha` é dividido igualmente em 9 passos de 0 a 1 e aceso bloco a bloco; o bloco do meio passa para a forma de nível de módulo `interpolate_color(...)` — sua cor é bit a bit idêntica à de `interpolate`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha dividido igualmente em 9 passos de 0 a 1
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 blocos de cor
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #organiza em uma faixa de interpolação, da esquerda para a direita
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #o bloco do meio passa para a forma de função; a cor é bit a bit idêntica à de interpolate
        lab = MathTex(r"\text{RED.interpolate}(\text{BLUE},\, i/8)", font_size=28, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #rotula a chamada acima da faixa
        l0 = MathTex(r"\alpha = 0\;\; \text{RED}", font_size=28, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #left end = self
        l1 = MathTex(r"\alpha = 1\;\; \text{BLUE}", font_size=28, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #right end = target color
        lm = MathTex(r"\text{interpolate_color}(\text{RED}, \text{BLUE}, 0.5)", font_size=24, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #o bloco do meio = o mesmo resultado da forma de função
        self.add(lab, l0, l1, lm)   #adiciona os rótulos à cena primeiro (os blocos aparecem um a um depois)
        for m in sq:   #aparece bloco a bloco com alpha crescente para que a mudança de cor fique visível
            win.play(FadeIn(m), run_time=0.4)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=1.0)   #os três rótulos aparecem
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: nove blocos acendem um a um de vermelho a azul em `alpha = 0, 1/8, …, 1`; o bloco do meio é deliberadamente reescrito como `interpolate_color(RED, BLUE, 0.5)` — nenhuma diferença de cor é visível, provando que as duas formas dão o mesmo resultado. A extremidade esquerda é rotulada `alpha=0` (original) e a direita `alpha=1` (destino), mostrando a interpolação avançando um passo por vez. A fórmula de interpolação, os rótulos `α = 0/1` e o nome da função são todos compostos com `MathTex` (rota Typst) como texto matemático.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> Nota: `interpolate` interpola no espaço **RGBA** — quando as duas extremidades têm opacidades diferentes, o `alpha` intermediário também varia linearmente; para alterar apenas a cor e não a opacidade, combine com `opacity(...)`.

### Outros métodos `ManimColor` usados com frequência (tabela rápida)

Suporta os operadores `+ - * / // % **`, `~color`, `int()`, `color[i]` e `==` (indexação e comparação); as entradas marcadas como cobertas aparecem nos dois exemplos abaixo.

| Assinatura | Frequência | Significado |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 floats 0-1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 ints 0-255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 floats 0-1 (com alpha) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 ints 0-255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | array RGBA com um alpha diferente |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | o mesmo, na forma int |
| `to_integer() -> int` | ⚪ | int `0xRRGGBB` (descarta o alpha) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, cada um 0-1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, cada um 0-1 |
| `invert(with_alpha=False) -> Self` | 🟡 | inversão linear por canal (retorna um novo objeto) — **mostrado no exemplo 2** |
| `opacity(opacity) -> Self` | 🟡 | substitui apenas o alpha, mantém a cor — **mostrado no exemplo 2** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | retorna o mais legível de um par por luminância (branco/preto por padrão) — texto branco em fundo escuro, texto preto em fundo claro — **mostrado no exemplo 2** |
| `into(class_type) -> Self` | ⚪ | converte para outra classe de espaço de cor (por exemplo, `HSV`), valor interno inalterado |
| `gradient(colors, length)` | ⚪ | **lança `NotImplementedError`** — use `color_gradient` de nível de módulo em vez disso |
| `ManimColorDType` | ⚪ | dtype float interno, apenas para trabalho em nível de numpy |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

As funções de escolha de cor fazem cada uma a sua coisa:

- `interpolate_color(c1, c2, alpha)` é a forma de função de `c1.interpolate(c2, alpha)`, útil para `lambda`s;
- `average_color(*colors)` faz a média por canal para a cor do meio (**ignora o alpha**; opacidade do resultado 1.0);
- `random_color()` escolhe uma cor aleatória de toda a paleta Manim;
- `random_bright_color()` é uma cor aleatória misturada pela metade com `WHITE` (**custosa** — não a chame em massa dentro de um loop).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | obrigatório | as duas extremidades da interpolação; qualquer cor analisável funciona |
| `alpha` | `float` | obrigatório | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | obrigatório | cores a calcular a média (≥1) |

> **Retorna**: um `ManimColor`.

#### Exemplo: funções de escolha de cor e três métodos de instância juntos

Três linhas, cada uma demonstrando um grupo:

- A primeira linha são três funções de escolha de cor (média / aleatória / aleatória brilhante, com a parte aleatória fixada por `random.seed(7)`);
- A segunda linha é `invert()` / `opacity(0.35)`;
- A terceira linha é a cor de texto que `contrasting()` escolhe automaticamente em painéis escuro e claro.

```python
import random
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        random.seed(7)   #fixa a seed aleatória para que toda execução (em qualquer motor) desenhe as mesmas cores
        # —— linha 1: três funções de escolha de cor ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #média / aleatória / aleatória brilhante
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #três blocos em uma linha, espaçados para os rótulos
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #nome da função abaixo de cada bloco
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #resultado hex acima de cada bloco
        # —— linha 2: três métodos de instância ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #original / inversão por canal / troca apenas de alpha
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #três blocos em uma linha
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #nome do método abaixo de cada bloco
        # —— linha 3: contrasting escolhe uma cor de texto legível ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #painel de fundo escuro
        dtx = MathTex(r"\text{dark bg} \to \text{white text}", font_size=30,
                      color=ManimColor("#333333").contrasting()).move_to(dark)   #picks white text on the dark panel
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #painel de fundo claro
        ltx = MathTex(r"\text{light bg} \to \text{black text}", font_size=30,
                      color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #picks black text on the light panel
        self.add(gt, gh, mt)   #os rótulos entram primeiro
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=1.2)   #blocos e rótulos da linha 1
        win.play(FadeIn(msw), FadeIn(mt), run_time=1.2)   #blocos e rótulos da linha 2
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=1.2)   #painéis de contraste da linha 3
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: três linhas, cada uma demonstrando um grupo.

- Os três blocos da primeira linha são a "média vermelho-azul" (um roxo rosado), a cor sorteada por `random_color()` e a cor pálida que `random_bright_color()` produz ao misturá-la pela metade com branco; acima de cada bloco está seu `to_hex()`.
- A segunda linha parte do vermelho puro: `invert()` dá o complementar ciano-azul, `opacity(0.35)` dá um vermelho translúcido (vermelho escuro no fundo preto).
- Os dois painéis da terceira linha são escuro e claro, e `contrasting()` escolhe texto branco e preto para eles — as legendas são compostas com `MathTex` como texto matemático com setas `\to` (fundo escuro → texto branco, fundo claro → texto preto), não mais o ASCII simples `->`.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> Nota:
>
> - `random_color()` / `random_bright_color()` usam o estado aleatório global do Python, então **as cores mudam a cada execução** — o `random.seed(7)` no início do exemplo existe para que ambos os motores e toda renderização desenhem as mesmas cores; em projetos reais, lembre-se de controlar a seed você mesmo.
> - `random_bright_color()` é oficialmente marcada como "custosa" — não a coloque em um loop grande.

### Outras ferramentas do módulo de cores

| Assinatura | Significado |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | qualquer cor analisável → 3 floats 0-1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 floats 0-1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 ints 0-255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 ints 0-255 |
| `rgb_to_color(rgb) -> ManimColor` | array de 3 → cor |
| `rgba_to_color(rgba) -> ManimColor` | array de 4 → cor |
| `rgb_to_hex(rgb) -> str` | array de 3 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 floats |
| `invert_color(color) -> ManimColor` | forma de função de `color.invert()` |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | sombreia pela orientação da superfície em relação à fonte de luz (sombreamento 3D personalizado) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` com atributos de leitura/escrita `hue/saturation/value` (aliases `h/s/v`); `RGBA` é um alias de `ManimColor` |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | gerador de cores com seed; `sample_colors` restringe a paleta de candidatas |

Não demonstrados: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — todos são leituras de valor / mudanças de representação que retornam números e não produzem nada visual.

`ManimColor.gradient` — sempre lança `NotImplementedError`; use `color_gradient` em vez disso.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — bit a bit equivalentes aos métodos correspondentes já mostrados nos exemplos (`RandomColorGenerator(seed=...)` é apenas um `random_color()` controlável), então um clipe separado não traz informação nova.

---

Veja também: [Cores](01-Cores-1-o-objeto-ManimColor-e-transformações-de-cor.md) | [Rate Functions](02-Rate-functions.md)
