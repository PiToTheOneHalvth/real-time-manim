# Números e variáveis

Exibições numéricas, contadores e a composição de equações "variável = valor" ficam todos em `mobject/text/numbers.py`. Eles costumam ser acionados por um `ValueTracker` (um número animável, abordado em sua própria seção do manual) junto com atualizações de `set_value()`.

Quatro classes, um exemplo cada; cada exemplo altera uma vez cada um dos **parâmetros configuráveis** dessa classe.

> **`Integer` e `DecimalNumber` são os mesmos parâmetros com dois padrões diferentes**: `Integer` é apenas a versão abreviada com `num_decimal_places=0`, e todos os outros parâmetros são compartilhados.
> `show_ellipsis=True` acrescenta um `...` quando "o número é truncado pelo arredondamento" (por exemplo, `3.14159` com 2 casas decimais → `3.14...`).
>
> **Específico da RTM: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — uma classe de exibição equivalente renderizada com `Text`, que **não precisa de LaTeX**, para cenas que não dependem de TeX.
> Ela **não** é um substituto para `DecimalNumber`: não tem `unit`/`edge_to_fix` e outros parâmetros, e seus parâmetros do construtor são apenas `number`/`font_size`/`font`/`num_decimal_places`.
> O ManimCE 0.21 **não tem** essa classe; somente a RTM a fornece.

## Parâmetros

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | valor inicial (o exemplo usa `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | casas decimais; o exemplo tenta 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | a classe que renderiza o número; o exemplo a troca por `Text` (sem necessidade de LaTeX) |
| `include_sign` | `bool` | `False` | se números positivos também mostram um sinal `+` |
| `group_with_commas` | `bool` | `True` | separadores de milhares (`1,234,567.89`); o exemplo compara `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | fator de espaçamento entre dígitos (escala com o tamanho da fonte); o `0.02` do exemplo os separa claramente |
| `show_ellipsis` | `bool` | `False` | acrescenta `...` quando o número é truncado pelo arredondamento |
| `unit` | `str \| None` | `None` | sufixo de unidade (a string passa por LaTeX; o exemplo usa `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | espaçamento entre a unidade e o número; o exemplo usa `0.02` |
| `include_background_rectangle` | `bool` | `False` | um retângulo de fundo próprio (melhora a legibilidade em cenas carregadas) |
| `edge_to_fix` | `array-like` | `LEFT` | qual borda permanece fixa quando o valor muda (alinhado à esquerda/direita, para o número não "tremer") |
| `font_size` | `float` | `48` | tamanho da fonte |
| `stroke_width` | `float` | `0` | largura do contorno |
| `fill_opacity` | `float` | `1.0` | opacidade |

Métodos: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` é um atributo legível e gravável. `digit_to_depth` e `show_tractable_zeros`, que aparecem em algumas referências, **não existem** no código-fonte atual.

#### Exemplo: percorrendo os 13 parâmetros do construtor + três métodos

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título
        def row(items, run_time=0.55):
            """Fade in one (number, caption) pair at a time, hold, then fade the row out together so nothing overlaps."""
            grp = VGroup(*[
                VGroup(mob, Text(text, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3))
                for mob, text in items

        # —— 2 casas decimais padrão / um num_decimal_places maior / show_ellipsis sugerindo truncamento ——
            ])
            grp.arrange(RIGHT, buff=1.2).move_to(UP * 0.35)
            for pair in grp:
                win.play(FadeIn(pair), run_time=run_time)
            win.play(Wait(0.75))
            win.play(FadeOut(grp), run_time=0.5)

        # —— include_sign / group_with_commas: sinal e separadores de milhares ——
        d1 = DecimalNumber(3.14159)
        d2 = DecimalNumber(3.14159, num_decimal_places=5)
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True)
        row([(d1, "default 2 places"), (d2, "num_decimal_places=5"), (d3, "show_ellipsis=True")])
        d4 = DecimalNumber(3.14, include_sign=True)
        d5 = DecimalNumber(1234567.89, group_with_commas=True)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d6 = DecimalNumber(1234567.89, group_with_commas=False)
        row([(d4, "include_sign=True"), (d5, "commas=True"), (d6, "commas=False")])
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.02, font_size=60)
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02)
        row([(d7, "digit_buff=0.02"), (d8, "unit=pi")])

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text)
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6, color=ORANGE)
        row([(d9, "mob_class=Text"), (d10, "bg rect + stroke + fill")])
        head_edge = Text("edge_to_fix: which edge stays fixed", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-2.9, 0.9, 0])
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([2.9, 0.9, 0])
        cap_l = VGroup(
            Text("edge_to_fix=LEFT", font_size=22, color=GREY_B),
            Text("left edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(left, DOWN, buff=0.35)
        cap_r = VGroup(
            Text("edge_to_fix=RIGHT", font_size=22, color=GREY_B),
            Text("right edge fixed", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(right, DOWN, buff=0.35)
        win.play(FadeIn(head_edge), FadeIn(left), FadeIn(right), FadeIn(cap_l), FadeIn(cap_r), run_time=0.9)
        win.play(Wait(0.8))

        # —— edge_to_fix: qual borda permanece fixa quando o valor muda (o número não "treme") ——
        left.set_value(100.0)   # o método "set_value(number)"
        right.set_value(100.0)
        win.play(Wait(1.2))   # see which edge did not move
        win.play(FadeOut(VGroup(head_edge, left, right, cap_l, cap_r)), run_time=0.6)
        head_inc = Text("get_value / increment_value", font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.35)
        n = DecimalNumber(5, num_decimal_places=0, font_size=72).move_to(UP * 0.4)
        cap_n = Text("get_value() = 5", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeIn(head_inc), FadeIn(n), FadeIn(cap_n), run_time=0.8)
        win.play(Wait(0.8))

        # —— get_value / increment_value ——
        n.increment_value(3)   # o método "increment_value(delta_t)"
        cap_n2 = Text("increment_value(3) = 8", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n), FadeIn(cap_n2), run_time=0.6)
        win.play(Wait(0.9))
        n.increment_value(-1)
        cap_n3 = Text("increment_value(-1) = 7", font_size=24, color=GREY_B).next_to(n, DOWN, buff=0.4)
        win.play(FadeOut(cap_n2), FadeIn(cap_n3), run_time=0.6)
        win.play(Wait(1.4))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: Integer —— um contador de inteiros =============================
```

O que este código faz: ele percorre os parâmetros e métodos de `DecimalNumber` uma seção por vez.

- A metade superior dispõe primeiro quatro números: as 2 casas padrão, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- A linha seguinte ativa e desativa o separador de milhares, além de `digit_buff_per_font_unit` e `unit`+`unit_buff_per_font_unit`.
- Depois, um número é renderizado com `mob_class=Text`, e outro recebe um retângulo de fundo, além de contorno e preenchimento.
- Em seguida, um bloco separado compara `edge_to_fix=LEFT` com `RIGHT`: ambos mudam de `9.99` para `100.0`, e dá para ver que o alinhado à esquerda mantém sua borda esquerda e o alinhado à direita mantém sua borda direita.
- Por fim, `get_value()` imprime a leitura, e `increment_value(3)` / `increment_value(-1)` fazem o número saltar duas vezes seguidas.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Nota:
>
> - `edge_to_fix` só mostra efeito quando o **valor fica mais longo ou mais curto** (`9.99 → 100.0`); quando o comprimento não muda, nenhuma das bordas se move.
> - `set_value`/`increment_value` **alteram o objeto imediatamente**; para animar a alteração, use um `ValueTracker` com um updater (veja o próximo exemplo).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `number` | `int` | `0` | inteiro inicial |
| `num_decimal_places` | `int` | `0` | casas decimais (a versão inteira fixa isso em 0; o exemplo o coloca lado a lado com `DecimalNumber(5, num_decimal_places=2)`) |
| Outros | — | — | todos os parâmetros de `DecimalNumber` (o exemplo usa `font_size`, `color`, `include_sign`) |

Métodos: `get_value()` (herdado de `DecimalNumber`).

#### Exemplo: padrão / negativo / `include_sign` / comparado com a versão decimal / contagem com `ValueTracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— num_decimal_places=0 padrão: sem ponto decimal ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # o parâmetro "number"
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # os outros parâmetros são compartilhados com DecimalNumber
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=1.0)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=1.0)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=1.0)

        # —— num_decimal_places deve ser 0 na versão inteira (escrever 2 revela casas decimais) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # o parâmetro "num_decimal_places"
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=1.2)

        # —— combine com um ValueTracker para "contar para cima": set_value dentro do updater ——
        t = ValueTracker(0)   # o número animável
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # o método "set_value"
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=1.2)
        win.play(t.animate.set_value(100), run_time=3.2)   # o número se move e a exibição acompanha
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.9)   # o método "get_value()"
        win.play(Wait(1.6))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: Variable —— "variável = valor" ============================
```

O que este código faz: três blocos demonstrados um após o outro.

- Primeiro, três valores estáticos: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Depois, `Integer(5)` e `DecimalNumber(5, num_decimal_places=2)` lado a lado, mostrando que a "versão inteira" é apenas 0 casas decimais.
- Por fim, um `ValueTracker(0)` conectado a `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`, de modo que `t.animate.set_value(100)` faz o contador subir de 0 a 100, e no final `get_value()` é impresso como leitura.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Nota: `set_value` espera um número, então dentro do updater é melhor arredondar de acordo com o que deve ser exibido (`int(...)`). O updater roda a cada quadro, então não crie novos objetos dentro dele, ou o lixo continua se acumulando.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `var` | `int \| float` | obrigatório | valor inicial da variável |
| `label` | `str \| Tex \| Text \| MathTex` | obrigatório | nome da variável; uma string é convertida automaticamente em `MathTex` (o exemplo fornece `"v"` e `r"{a}_{i}"`), e um `Text` também pode ser passado diretamente |
| `var_type` | `class` | `DecimalNumber` | a classe que renderiza o valor; o exemplo a troca por `Integer` |
| `num_decimal_places` | `int` | `2` | casas decimais; o exemplo usa `4` |

Retorna uma `Variable` (um `VGroup`); os atributos `variable.label` (o rótulo), `variable.value` (o objeto de valor) e `variable.tracker` (um `ValueTracker`), e `tracker.animate.set_value(x)` atualiza o valor exibido.

#### Exemplo: padrão / rótulo de fórmula + casas / `var_type=Integer` / atualização via `tracker` / os três atributos

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título
        v1 = Variable(2.5, "v").move_to([-4.4, 1.7, 0])   # the "var / label" parameters
        c1 = cap('Variable(2.5, "v")', v1, buff=0.35)
        win.play(FadeIn(v1), FadeIn(c1), run_time=0.9)
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.7, 0])   # the "label (LaTeX) / num_decimal_places" parameters
        c2 = cap("num_decimal_places=4", v2, buff=0.35)
        win.play(FadeIn(v2), FadeIn(c2), run_time=0.9)
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.7, 0])   # the "var_type" parameter
        c3 = cap("var_type=Integer", v3, buff=0.35)
        win.play(FadeIn(v3), FadeIn(c3), run_time=0.9)

        # —— padrão: var_type=DecimalNumber, num_decimal_places=2 ——

        # —— num_decimal_places + um rótulo de fórmula ——

        # —— var_type: renderiza o valor com Integer; o rótulo também pode ser dado diretamente como um Text ——

        # —— tracker: anima o valor exibido ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=2.0)   # o atributo "tracker": um ValueTracker
        c4 = VGroup(
            Text("v1.tracker.animate", font_size=18, color=GREY_B),
            Text("set_value(8.75)", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.08).next_to(v1, DOWN, buff=0.35)
        win.play(FadeOut(c1), FadeIn(c4), run_time=0.7)
        info = VGroup(
            Text("label = %s" % type(v1.label).__name__, font_size=24, color=GREY_B),
            Text("value = %s" % type(v1.value).__name__, font_size=24, color=GREY_B),
            Text("tracker = %s" % type(v1.tracker).__name__, font_size=24, color=GREY_B),
            Text("value.get_value() = %s" % v1.value.get_value(), font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.2).move_to([0, -1.45, 0])
        win.play(FadeIn(info), run_time=1.0)
        win.play(Wait(1.5))   # hold to see the result

        # —— os três atributos: label / value / tracker ——
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: TextDecimalNumber —— números sem LaTeX (específico da RTM) ==
```

O que este código faz: primeiro, três peças "variável = valor" lado a lado.

- `Variable(2.5, "v")`: as 2 casas decimais padrão, com um rótulo `MathTex`.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: um rótulo LaTeX + 4 casas decimais.
- `Variable(2024, Text("count"), var_type=Integer)`: o rótulo é fornecido diretamente como um `Text`, e o valor é renderizado como inteiro.

Depois, `v1.tracker.animate.set_value(8.75)` anima o valor dentro da equação, e no final os tipos dos três atributos `v1.label` / `v1.value` / `v1.tracker` e `value.get_value()` são impressos como leituras.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Nota: o que deve ser animado é o **`tracker`** (`v.tracker.animate.set_value(...)`), não `value` — chamar `v.value.set_value(...)` diretamente altera na hora, sem transição. Além disso, a string do rótulo de `Variable` passa por LaTeX, então algo como `"{a}_{i}"` pode ser escrito diretamente.

### `TextDecimalNumber` específico da RTM

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `number` | `float` | `0` | valor inicial (formatado com `f"{number:.Nf}"` e passado para `Text`) |
| `font_size` | `float` | `48` | tamanho da fonte (parte da chave de cache) |
| `font` | `str` | `"Times New Roman"` | nome da fonte (passa pelo Pango; o exemplo a troca por `"Arial"`) |
| `num_decimal_places` | `int` | `2` | casas decimais; o exemplo faz 2 / 4 / 0 uma vez cada |
| `**kwargs` | — | — | o restante é passado para `Text` (como `color`) |

**O ManimCE 0.21 não tem essa classe** (ela só existe em `real_time_manim.animations.text`; este clipe, portanto, não tem uma contraparte oficial no ManimCE comparável byte a byte, e os shims de compatibilidade em outras versões podem diferir em fonte ou classe pai — confie na saída do RTM aqui). É uma subclasse de `Text`, e seu método `set_value(number)` reutiliza os glifos no `_value_cache` interno, então alterar o valor não recompõe a tipografia.

Como o que ela precisa é de uma string, **aceita apenas números**; não tem nenhum dos parâmetros `unit`/`edge_to_fix`/`include_sign` de `DecimalNumber`.

#### Exemplo: `number` / `num_decimal_places` / `font_size`+`font` / acionado por um `tracker`

```python
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.animations.text import TextDecimalNumber
def cap(text, mob, buff=0.3, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— number / num_decimal_places: valor inicial e casas decimais ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # o parâmetro "number" (2 casas decimais padrão)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # o parâmetro "num_decimal_places"
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=1.0)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=1.0)

        # —— font_size / font: tamanho da fonte e fonte (ambos renderizados com Text, sem necessidade de LaTeX) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # os parâmetros "font_size / font"
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=1.0)

        # —— alterando o valor: set_value altera imediatamente; somente um ValueTracker com um updater anima ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # o método "set_value"
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=1.2)
        win.play(tracker.animate.set_value(9.5), run_time=2.5)   # o número muda continuamente
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([3.6, 1.6, 0])
        c5a = Text("RTM-only: Text subclass, no LaTeX", font_size=18, color=GREY_B).next_to(t5, DOWN, buff=0.3)
        c5b = VGroup(
            Text("args: number / font_size", font_size=15, color=GREY_B),
            Text("font / num_decimal_places", font_size=15, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(c5a, DOWN, buff=0.15)
        win.play(FadeIn(t5), FadeIn(c5a), FadeIn(c5b), run_time=1.2)

        # —— é realmente um Text: todo atributo de Text funciona ——
        win.play(Wait(1.6))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro seções (esta é uma classe exclusiva do RTM — o ManimCE não tem `TextDecimalNumber`, então esta seção é um exemplo de um só lado).

- Primeiro, `TextDecimalNumber(3.14159)` (as 2 casas padrão) e `num_decimal_places=4` (duas casas a mais).
- Depois, `font_size=72` e `font="Arial"` são fornecidos juntos, mostrando que tanto o tamanho da fonte quanto a fonte podem ser alterados e que **não é necessário LaTeX**.
- Em seguida, um `ValueTracker(0)` é conectado ao seu `set_value`, fazendo o número rolar continuamente de 0 a 9.5 (internamente ele troca glifos em cache em vez de recompilar LaTeX, então a rolagem é muito leve).
- Por fim, `12.5` é mostrado com uma observação de que se trata de uma subclasse `Text` que não precisa de LaTeX e que seus parâmetros são apenas `number/font_size/font/num_decimal_places`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Nota: ela **não** é um substituto para `DecimalNumber` — os dígitos de `DecimalNumber` passam por LaTeX (fonte matemática, pode escrever `unit`, pode usar `edge_to_fix`), enquanto esta é tipografia de texto comum. Para exibir números em um ambiente sem TeX, ela é uma boa opção; para um "sabor matemático" de número, use `DecimalNumber`.

---

Veja também: [LaTeX](09-LaTeX.md) · [Texto](08-Texto.md) · [Matrizes](13-Matrizes.md)
