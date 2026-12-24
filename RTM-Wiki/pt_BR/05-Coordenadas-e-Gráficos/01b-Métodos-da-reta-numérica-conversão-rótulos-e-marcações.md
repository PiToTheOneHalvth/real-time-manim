# Métodos da reta numérica (conversão, rótulos e marcações)

Todos os métodos comumente usados em `NumberLine`, além dos parâmetros do seu construtor, estão aqui:

- Conversão bidirecional valor ⇄ ponto da cena: `n2p` / `p2n`
- Números pendurados e rótulos arbitrários após a criação: `add_numbers` / `add_labels`
- Adicionar marcações e recolorir todas de uma vez: `add_ticks` / `get_tick_marks`
- Rotacionar em torno de um valor: `rotate_about_number`

## Métodos

### n2p / p2n (valor ⇄ ponto da cena)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # alias n2p
def point_to_number(point: Point3DLike) -> float:                # alias p2n
```

A conversão bidirecional "valor ↔ coordenada da cena" em uma reta numérica, e a única forma correta de posicionar qualquer elemento (`Dot`, `Text`, `next_to`); uma reta numérica escalonada (`LogBase`) passa primeiro por `scaling.inverse_function`. A forma `number_line @ value` também é suportada.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | obrigatório | o valor na reta numérica; você pode passar um array para converter vários de uma vez |
| `point` | `Point3DLike` | obrigatório | ponto da coordenada da cena `[x, y, z]`; você também pode passar um array de pontos |

> **Retorna**: `n2p` → um ponto da cena `np.ndarray`; `p2n` → `float` (uma entrada de array retorna um `np.ndarray`).

#### Exemplo: conversão bidirecional com `n2p`/`p2n`/`@`

O ponto vermelho surge primeiro via `n2p(1.5)` (uma etiqueta vermelha `n2p(1.5)` acima dele aponta para o ponto com uma seta, enquanto a leitura inferior mostra `p2n(red point) = 1.50`); depois ele se move para `n2p(-1.5)`, a etiqueta muda para `n2p(-1.5)` e a leitura inferior é atualizada para `p2n(red point) = -1.50` com uma legenda indicando "ponto -> valor (inverso de n2p)". O ponto amarelo demonstra `line @ 3 == n2p(3)`, novamente com uma etiqueta em seta e uma legenda inferior. A leitura fixa na parte inferior e as legendas dos passos tornam cada correspondência "valor ⇄ ponto" diretamente legível.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10).shift(UP * 0.5)   # half-unit-step number line with room below for captions
        line.add_numbers(x_values=[-2, 0, 2])   # only label -2/0/2
        legend = Text("n2p: value -> point      p2n: point -> value", font_size=24,
                      color=GREY_B).next_to(title, DOWN, buff=0.3)   # both directions explained
        win.play(Create(line), FadeIn(legend), run_time=1.5)   # draw the number line and the two-way legend
        step = Text("n2p(1.5): value 1.5 -> red dot on the line", font_size=24,
                    color=YELLOW).to_edge(DOWN, buff=1.45)
        readout = Text("p2n(red point) = %.2f" % line.p2n(line.n2p(1.5)),
                       font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        red = Dot(line.n2p(1.5), color=RED, radius=0.1)   # "n2p": value 1.5 -> scene point
        tag1 = Text("n2p(1.5)", font_size=24, color=RED).next_to(red, UP, buff=1.05)
        arrow1 = Arrow(tag1.get_bottom(), red.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)   # arrow points at the red dot
        callout1 = VGroup(tag1, arrow1)
        win.play(FadeIn(red), FadeIn(callout1), FadeIn(step), FadeIn(readout), run_time=0.9)
        win.play(Wait(1.4))   # hold 1.4s to read the n2p result and the p2n read-back
        dest = Dot(line.n2p(-1.5))
        tag2 = Text("n2p(-1.5)", font_size=24, color=RED).next_to(dest, UP, buff=1.05)
        arrow2 = Arrow(tag2.get_bottom(), dest.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)
        callout2 = VGroup(tag2, arrow2)
        step_move = Text("n2p(-1.5): value -1.5 -> red dot moves", font_size=24,
                         color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_move)
        win.play(FadeOut(callout1), FadeOut(readout),
                 red.animate.move_to(line.n2p(-1.5)), run_time=1.7)   # move the red dot to -1.5
        readout2 = Text("p2n(red point) = %.2f" % line.p2n(red.get_center()),
                        font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        step_inv = Text("p2n(red point) = %.2f: point -> value (inverse of n2p)"
                        % line.p2n(red.get_center()), font_size=24,
                        color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_inv)
        win.play(FadeIn(callout2), FadeIn(readout2), run_time=0.8)   # new callout and read-out
        win.play(Wait(1.4))   # hold 1.4s to see the read-back result -1.50
        yel = Dot(line @ 3, color=YELLOW, radius=0.1)   # the "@" form: equivalent to n2p(3)
        tag3 = Text("line @ 3 == n2p(3)", font_size=24, color=YELLOW)
        tag3.next_to(yel, UP, buff=1.0)
        arrow3 = Arrow(tag3.get_bottom(), yel.get_top() + UP * 0.06, buff=0.05,
                       color=YELLOW, stroke_width=4, tip_length=0.18)
        step_at = Text("line @ 3 == n2p(3): value 3 -> yellow dot", font_size=24,
                       color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_at)
        win.play(FadeIn(yel), FadeIn(tag3), FadeIn(arrow3), run_time=0.9)


        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

O que este código faz: o ponto vermelho nasce em `n2p(1.5)` (o ponto da cena para o valor 1.5), e a leitura verde na parte inferior mostra imediatamente `1.50` por meio de `p2n(red.get_center())`; depois que o ponto vermelho se move para `n2p(-1.5)`, a leitura se torna `-1.50`, observando que `p2n` converte um ponto de cena de volta para um valor — os dois métodos são inversos um do outro. O ponto amarelo usa `line @ 3` para se posicionar no valor 3, com a etiqueta em seta e a legenda explicando que é equivalente a `n2p(3)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> Nota: `number_line @ value` aceita apenas um valor escalar; inversamente, `point @ number_line` só pode receber um `list`/`tuple` simples — um `np.ndarray` é capturado pelo numpy e interpretado como multiplicação de matrizes, gerando um erro; para segurança, use `p2c`/`p2n`.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` pendura rótulos `DecimalNumber` nos valores dados; com `x_values=None` ele usa todos os valores de marcação de `get_tick_range()`, e após a criação eles ficam acessíveis via `self.numbers`. `add_labels` posiciona rótulos arbitrários em posições dadas usando um dict `{value: label}` (`Axes.add_coordinates(dict)` o chama internamente), e o grupo de rótulos é armazenado em `self.labels`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | valores a rotular; todas as marcações por padrão |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | valores a excluir |
| `dict_values` | `dict[float, str \| float \| VMobject]` | obrigatório | por exemplo, `{1: "Monday"}`; um `str` é entregue a `label_constructor` |
| `direction` | `Point3DLike \| None` | `label_direction` | direção de posicionamento dos rótulos em relação à reta numérica |
| `buff` | `float \| None` | `line_to_number_buff` | distância até a reta numérica |
| `font_size` | `float \| None` | `font_size` | tamanho da fonte (o rótulo deve ter um atributo `font_size`, caso contrário um `AttributeError` é levantado) |
| `label_constructor` | `type \| None` | o `label_constructor` da reta numérica | classe usada para renderizar rótulos `str` |
| `**kwargs` | — | — | `add_numbers` os repassa para `get_number_mobject` (por exemplo, `num_decimal_places`) |

> **Retorna**: `Self` (encadeável).

#### Exemplo: `add_numbers` com valores explícitos + `add_labels` arbitrário

Na mesma reta numérica com passo de meio unitário: `add_numbers([-2,0,2], num_decimal_places=1)` rotula apenas três valores com uma casa decimal, e `add_labels({0:"start", 3:"end"}, direction=UP)` coloca dois rótulos de texto acima do eixo.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # half-unit-step number line
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": label only the given values, keeping one decimal place
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": replace values with arbitrary text labels
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # method description label
        win.play(Create(line), run_time=1.5)   # draw the number line
        win.play(FadeIn(lab), run_time=0.9)   # the label fades in
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

O que este código faz: a reta numérica tem marcações a cada 0.5, mas `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` pendura números apenas em -2.0, 0.0 e 2.0. As posições dos números não precisam corresponder uma a uma com as marcações; `num_decimal_places` é repassado ao gerador de números através de `**kwargs`.

`add_labels({0: "start", 3: "end"}, direction=UP)` então coloca dois textos personalizados **acima** do eixo, com as chaves do dict decidindo a posição e os valores sendo exatamente o conteúdo exibido.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> Nota:
>
> - `add_labels` renderiza valores `str` com `MathTex` por padrão (itálico matemático); para uma aparência ereta, passe um objeto `Text` como valor ou mude para `label_constructor=Text`.
> - `font_size` exige que o objeto do rótulo tenha um atributo de mesmo nome; `Text`/`MathTex`/`DecimalNumber` todos têm um, enquanto um `VMobject` puro não tem e levanta `AttributeError`.

### Marcações e rotação: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # compute the array of tick values from x_range
def add_ticks(self) -> None                             # draw the ticks from x_range
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # the full tick group
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # how many Manim units 1 value unit is
def get_unit_vector(self) -> Vector3D                   # the directed step per unit
```

`get_tick_range()` leva em conta `exclude_origin_tick` e `scaling`, e é o cálculo nos bastidores para `include_numbers`/`add_ticks`. `get_tick(x)` constrói uma única marcação, e `get_tick_marks()` recupera o grupo de marcações inteiro para que você possa recolorir ou animar tudo de uma vez. `rotate_about_number` rotaciona o eixo inteiro em torno do ponto correspondente a um valor (`ThreeDAxes` o usa para posicionar o eixo z também).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` / `number` | `float` | obrigatório | o valor onde a marcação fica / o valor no centro da rotação |
| `size` | `float \| None` | `tick_size` | fator de escala de uma única marcação (apenas `get_tick`) |
| `angle` | `float` | obrigatório | ângulo de rotação (radianos) |
| `axis` | `Vector3D` | `OUT` | eixo de rotação |

> **Retorna**: consulte a assinatura; `rotate_about_number` retorna `Self` (encadeável).

#### Exemplo: `add_ticks`/`get_tick_marks` para adicionar e recolorir marcações, `rotate` em torno de zero

Primeiro construa uma reta numérica sem marcações, depois `add_ticks()` as preenche posteriormente, `get_tick_marks()` pega todas as marcações e as colore de amarelo, em seguida o valor de `get_unit_size()` é exibido e o eixo inteiro é rotacionado 0.5 radianos em torno do valor 0.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False).shift(UP * 0.5)   # no ticks at first; lift it to leave room to rotate
        line.add_ticks()   # "add_ticks": fill in the ticks afterwards from x_range
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": grab all ticks and recolor them at once
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B)   # method description label
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": the on-screen length of 1 value unit
                    font_size=26, color=GREEN)
        labels = VGroup(lab1, lab2).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.85)   # fixed at the bottom, clear of the rotating line
        win.play(Create(line), run_time=1.5)   # draw the number line (including the added yellow ticks)
        win.play(FadeIn(labels), run_time=0.9)   # the two label lines fade in
        win.play(Wait(0.9))   # pause to look at the tick color
        win.play(line.animate(run_time=1.7).rotate(0.5, about_point=line.n2p(0)))   # rotate the whole axis about the point for the value 0
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

O que este código faz: `include_ticks=False` constrói um eixo nu, `add_ticks()` recoloca as marcações posteriormente a partir de `x_range`, e `get_tick_marks()` as pega todas de uma vez e as colore de amarelo (`get_tick(2.0)` também pode construir ou editar uma única). A parte inferior da tela mostra `get_unit_size()` — aqui `length=6` sobre uma extensão de 4, portanto exatamente 1.5 unidades Manim por unidade de valor. Por fim, `rotate(0.5, about_point=line.n2p(0))` gira o eixo inteiro em torno do ponto da cena para o valor 0, com o mesmo efeito de `rotate_about_number(0, 0.5)`. O eixo é elevado e as duas linhas de rótulo são fixadas na parte inferior, de modo que o arco varrido pela extremidade esquerda nunca cobre as legendas.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### Mobjects de número: get_number_mobject / get_number_mobjects / get_labels (apenas tabela)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

Gera um mobject de número posicionado **sem adicioná-lo** imediatamente à reta numérica, o que é útil para animar um único número por conta própria; `get_labels()` é equivalente a `get_number_mobjects()` sem argumentos.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x` | `float` | obrigatório | o valor para o qual gerar um rótulo |
| `direction` | `Vector3D \| None` | `label_direction` | direção de posicionamento |
| `buff` | `float \| None` | `line_to_number_buff` | distância até o eixo |
| `font_size` | `float \| None` | `font_size` | tamanho da fonte |
| `label_constructor` | `type \| None` | a configuração da reta numérica | classe construtora de texto |
| `**number_config` | — | — | mesclado em `decimal_number_config`, por exemplo `num_decimal_places=2` |

---

Veja também: [Reta numérica NumberLine](01-Linha-numérica-NumberLine.md) · [Conversão de coordenadas](03-Conversão-de-coordenadas-c2p-p2c-add_coordinates.md) · [Marcações e escalonamento](10-Marcações-e-escala.md)
