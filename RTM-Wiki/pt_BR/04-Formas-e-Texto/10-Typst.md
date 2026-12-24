# Typst

O RTM tem um caminho de renderização **Typst** integrado: componha fórmulas e texto sem instalar LaTeX. Os três exemplos são `Typst` (composição de um bloco inteiro de conteúdo), `TypstMath` (escrita de apenas uma expressão matemática) e o **roteamento automático** do `MathTex` (escreva LaTeX como de costume e ele é convertido para composição Typst internamente).

> **Apenas RTM**: `Typst` / `TypstMath` são classes de composição do RTM; o ManimCE 0.21 **não** tem `TypstMath`, então todos os três exemplos desta seção são **apenas renderizações RTM** (não há equivalente no ManimCE).
>
> **A primeira renderização espera pelo compilador**: com cache frio, uma compilação Typst (ou LaTeX de fallback) leva de algumas centenas de milissegundos a um ou dois segundos; com uma janela visível, o RTM exibe um pequeno aviso de "compilando fórmula" (veja [Guia de início rápido](../00-Introdução/02-Guia-de-início-rápido.md)); não é um travamento.

## Parâmetros

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `typst_code` | `str` | obrigatório | o código-fonte Typst; a matemática vai dentro de `$...$` (por exemplo `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 40 / 36 |
| `typst_preamble` | `str` | `""` | **definições prefixadas** ao código-fonte (`#set`, `#let`, etc.); o exemplo usa isso para definir o tamanho do texto |
| `color` | `ManimColor \| None` | `None` | cor geral; o exemplo usa `TEAL` |
| `stroke_width` | `float \| None` | `None` | largura do contorno; o exemplo usa `1` |
| `font_paths` | `list \| None` | `None` | diretórios extras de fontes (para fontes personalizadas) |
| `track_baselines` | `bool` | `False` | se deve layoutar sobre as linhas de base (útil para texto multilinha) |
| `should_center` | `bool` | `True` | se deve centralizar o resultado na origem; `False` no exemplo mantém a posição original |
| `height` | `float \| None` | `None` | escala para uma altura dada (uma alternativa a `font_size`) |

#### Exemplo: tamanho da fonte / cor e contorno / preâmbulo / não centralizado + altura

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: font_size=48, centralizado; sintaxe Typst ($...$ contém matemática) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # os parâmetros "typst_code / font_size"
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: cor geral e contorno ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # os parâmetros "color / stroke_width"
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: prefixa definições a todo o bloco (aqui definindo uma cor) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # o parâmetro "typst_preamble"
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: não centralizado, escalado por altura ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # os parâmetros "should_center / height"
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # segure para ver o resultado
        win.close()   # fecha a janela do RTM


# ===== Exemplo 2: TypstMath —— escrevendo apenas uma expressão matemática =============
```

O que este código faz: quatro objetos `Typst`, cada um demonstrando um grupo de parâmetros.

- O primeiro é o texto Typst mais simples (`$pi r^2$` é matemática).
- O segundo adiciona `color=TEAL` e `stroke_width=1`.
- O terceiro usa `typst_preamble` para escrever `#set text(size: 12pt)` primeiro, o que faz o `#text(fill: hot)[hot]` no corpo ter efeito.
- O da parte superior direita define `should_center=False` e `height=1.2`, então apenas mostra o resultado escalado sem retornar à origem.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> Nota: a matemática Typst é envolvida em `$...$` (diferente do `$` do LaTeX, que deve ser escrito em pares dentro da string), e coisas como cores definidas com `#let` devem ir em `typst_preamble` ou antes do corpo; quando tanto `height` quanto `font_size` são fornecidos, `height` prevalece.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `math_expression` | `str` | obrigatório | escreva apenas a expressão matemática (ela é envolvida em `$ ... $` internamente); o exemplo usa `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` |
| `**kwargs` | `Any` | — | repassados para `Typst` (`font_size` / `color` / `stroke_width` …); o exemplo fornece `color=ORANGE` |

#### Exemplo: somatório / integral / matriz / raiz quadrada

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: escreve a expressão diretamente (ela é envolvida em $ ... $ automaticamente) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # o parâmetro "math_expression"
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— os parâmetros restantes são repassados para Typst: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # o parâmetro "**kwargs (color)"
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— frações / raízes quadradas / matrizes ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # segure para ver o resultado
        win.close()   # fecha a janela do RTM


# ===== Exemplo 3: roteamento automático —— MathTex passa por Typst sob o RTM =
```

O que este código faz:

- Acima está a fórmula de somatório (o tamanho padrão 44).
- No meio está uma integral definida com `color=ORANGE` (parâmetros repassados).
- Na linha inferior, `mat(1, 2; 3, 4)` à esquerda compõe uma matriz e `sqrt(2) approx 1.414` à direita, mostrando a sintaxe de funções matemáticas do Typst (`mat` / `sqrt` / `integral` / `approx`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> Nota: a sintaxe matemática do Typst difere do LaTeX (`sqrt(x)` em vez de `\sqrt{x}`, frações como `a/b`, matrizes como `mat(...)`); dentro de `TypstMath` **não** escreva `$` por conta própria, ou você terá duas camadas aninhadas.

### Roteamento automático: `MathTex` escrevendo LaTeX como de costume

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # sob o RTM ele é convertido para composição Typst internamente
```

| Item | Descrição |
| --- | --- |
| `MathTex` | escrito da mesma forma que LaTeX (`\frac`, `\sqrt`…), e o RTM **converte para Typst** internamente, então nenhuma instalação de LaTeX é necessária localmente |
| Interface de partes | a coloração / obtenção de partes do `MathTex` (`set_color_by_tex`, `get_part_by_tex`, etc.) funciona como de costume; veja [Métodos de partes](09b-Métodos-de-partes-do-MathTex-listas-e-títulos.md) |
| Contraparte `TypstMath` | a mesma fórmula escrita em sintaxe Typst (`a/b + sqrt(x)`), com a mesma forma e posição |

#### Exemplo: `MathTex` / `TypstMath` lado a lado na mesma fórmula / coloração de partes

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— MathTex escreve LaTeX como de costume; o RTM converte para composição Typst internamente (sem LaTeX local necessário) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # o parâmetro "MathTex (roteamento automático)"
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— a mesma fórmula escrita com TypstMath, mesma forma e posição ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— a coloração de partes do MathTex e outras interfaces ainda funcionam como de costume ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # segure para ver o resultado
        win.close()   # fecha a janela do RTM
```

O que este código faz: acima, `MathTex(r"\frac{a}{b} + \sqrt{x}")` escreve LaTeX; abaixo, `TypstMath("a/b + sqrt(x)")` escreve a mesma expressão, e as duas compõem quase identicamente — então a sintaxe LaTeX é convertida para Typst sob o RTM; por fim `MathTex(r"E = mc^2")` com `mt2[0].set_color(YELLOW)` colore uma parte, mostrando que a interface de partes ainda funciona.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> Nota: o roteamento automático funciona para **comandos LaTeX comuns**, mas pouquíssimas macros (`\newcommand` personalizado, as complexas no estilo `tikz`) não têm equivalente; quando algo não compuser, mude para `TypstMath` e escreva a sintaxe Typst diretamente.

---

Veja também: [LaTeX](09-LaTeX.md) · [Text](08-Texto.md) · [Métodos de partes](09b-Métodos-de-partes-do-MathTex-listas-e-títulos.md)
