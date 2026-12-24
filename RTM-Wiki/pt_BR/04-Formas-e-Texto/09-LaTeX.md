# LaTeX

Esta seção cobre as três classes de composição tipográfica `Tex` / `MathTex` / `SingleStringMathTex`: texto corrido misturado com fórmulas, fórmulas puras (com partes separáveis) e a fórmula de string única mais leve. Cada classe vem com um exemplo.

> **Tanto o RTM quanto o ManimCE passam pelo LaTeX**: `Tex` / `MathTex` exigem uma distribuição LaTeX utilizável na máquina; se você não quiser instalar o LaTeX, use [Typst](10-Typst.md) (`Typst` / `TypstMath`, ou apenas escreva `MathTex` e deixe o RTM rotear automaticamente).
>
> **A primeira renderização espera o compilador**: com cache frio, uma compilação LaTeX pode travar por 1–2 segundos; com uma janela visível, o RTM exibe um pequeno aviso de "compilando fórmula" (veja [Guia de início rápido](../00-Introdução/02-Guia-de-início-rápido.md)); não é um travamento.

## Parâmetros

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | obrigatório | texto corrido misturado com fórmulas; as fórmulas vão dentro de `$...$`, por exemplo o `r"The area is $A = \pi r^2$."` do exemplo |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 40 / 48 / 36 |
| `color` | `ManimColor \| None` | `None` | cor geral (texto corrido e fórmulas mudam juntos); o exemplo usa `TEAL` |
| `tex_environment` | `str` | `"document"` | ambiente LaTeX externo; o exemplo o troca para `"align*"` (um ambiente matemático) |

#### Exemplo: tamanho da fonte / cor / troca de ambiente

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: escreve fórmulas em $...$ dentro do texto corrido; font_size controla o tamanho geral ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # os parâmetros "*tex_strings / font_size"
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: a cor geral (texto corrido e fórmulas mudam juntos) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # o parâmetro "color"
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: troca para um ambiente matemático ("document" por padrão) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # o parâmetro "tex_environment"
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: MathTex —— fórmulas puras com partes separáveis ===========
```

O que este código faz:

- O primeiro é texto corrido misturado (`$A = \pi r^2$` é uma fórmula inline, tamanho de fonte 40).
- O segundo contém apenas uma fórmula, colorida de `TEAL` por inteiro.
- O terceiro troca `tex_environment` para `"align*"` para ver como o mesmo conteúdo se distribui em um ambiente matemático.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> Nota: com `tex_environment="document"` **não** use `\\` para quebrar linhas manualmente (a compilação falha, comportamento consistente nos dois motores nos testes); para obter uma quebra de linha, divida em vários objetos `Tex` ou troque para um ambiente como `align*`/`gather*`.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | obrigatório | cada argumento posicional é uma parte; `{{ }}` então divide uma parte em várias (veja [Métodos de partes](09b-Métodos-de-partes-do-MathTex-listas-e-títulos.md)) |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 48 / 44 |
| `color` | `ManimColor \| None` | `None` | cor geral; o exemplo usa `ORANGE` |

#### Exemplo: uma string de fórmula inteira / colorir partes explícitas / estilo geral

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: cada argumento posicional é uma parte; uma única string pode conter vários $...$ ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # o parâmetro "*tex_strings"
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— partes explícitas: cada parte é sua própria unidade, prático para colorir uma depois ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # a divisão em partes com "{{ }}"
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: o estilo geral ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # os parâmetros "color / font_size"
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: SingleStringMathTex —— uma única string de fórmula ===========
```

O que este código faz: o primeiro escreve uma string de fórmula inteira diretamente; o segundo usa `{{ }}` para dividir `x^2+y^2=z^2` em cinco partes e colore as partes `x`/`y`/`z` de vermelho, verde e azul; o terceiro é uma integral definida, com `color=ORANGE` e tamanho de fonte 44.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> Nota: dentro de `MathTex` você não escreve `$` novamente (já está em modo matemático); para buscar por parte, divida explicitamente, pois `{{ }}` dentro de uma única string só separa a primeira parte (comportamento consistente nos dois motores nos testes).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `tex_string` | `str` | obrigatório | aceita **uma** string apenas e não divide partes; é a folha de glifos de `Text` / `MathTex` |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 44 / 64 |
| `color` | `ManimColor \| None` | `None` | cor geral; o exemplo usa `TEAL` |

#### Exemplo: um somatório / colorir a string inteira / aumentar o tamanho da fonte

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— aceita apenas uma única string: sem divisão em partes, o objeto de fórmula mais leve ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # o parâmetro "tex_string"
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— diferença em relação a MathTex: tem uma única parte, então você não pode buscar por parte ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— muda font_size mais uma vez para ver a escala ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz:

- O primeiro é uma fórmula de somatório (tamanho 44).
- O segundo colore a string inteira de `TEAL`.
- O terceiro eleva `font_size` para 64 para ver a escala proporcional — todos os três são uma única parte, sem subpartes para dividir.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> Nota: `SingleStringMathTex` é o mais leve dos três (uma única camada de folhas de glifos) e serve para casos em que a fórmula só precisa ser exibida, não dividida em partes; para colorir por termo, use `MathTex` e divida explicitamente.

---

Veja também: [Substrings e listas](09b-Métodos-de-partes-do-MathTex-listas-e-títulos.md) · [Typst](10-Typst.md) · [Text](08-Texto.md)
