# Matrizes

Renderiza uma lista 2D como uma matriz com colchetes (`mobject/matrix.py`): os colchetes são renderizados com LaTeX e os elementos com `MathTex` por padrão. Um exemplo por função, e o exemplo de `Matrix` percorre **todos os seus parâmetros do construtor**.

> **`font_size` não é um parâmetro de matriz**: `Matrix(..., font_size=40)` gera `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` (`**kwargs` acaba chegando a `Mobject.__init__`).
> Para ajustar o tamanho da fonte dos elementos, use `element_to_mobject_config={"font_size": …}`.
> Quando os elementos forem **números**, não troque `element_to_mobject` por `Text`/`MathTex` (eles esperam strings, e `Text(1.2)` gera `AttributeError: 'int' object has no attribute 'find'`); use `DecimalNumber`/`Integer` para elementos numéricos.

## Parâmetros

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obrigatório | dados 2D; os elementos são fornecidos como strings (renderizados com `MathTex` por padrão) ou números |
| `v_buff` | `float` | `0.8` | espaçamento entre linhas; o `1.6` do exemplo os afasta para comparação |
| `h_buff` | `float` | `1.3` | espaçamento entre colunas; o exemplo usa `2.6` |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | espaçamento **horizontal** entre os colchetes e o conteúdo; o exemplo usa `0.8` |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | espaçamento **vertical** entre os colchetes e o conteúdo; o exemplo usa `0.7` |
| `add_background_rectangles_to_entries` | `bool` | `False` | adiciona um bloco de fundo a **cada elemento** |
| `include_background_rectangle` | `bool` | `False` | adiciona um fundo à **matriz inteira** |
| `element_to_mobject` | `class`/`callable` | `MathTex` | classe de renderização de elementos; quando os elementos da matriz forem **números**, use uma classe que aceite números (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | o config passado para a classe de renderização de elementos (por exemplo, `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | o canto de alinhamento de um elemento dentro da sua célula; o exemplo compara `UL` com o `DR` padrão |
| `left_bracket` | `str` | `"["` | formato do colchete esquerdo; o exemplo o troca por `"("` e `r"\langle"` |
| `right_bracket` | `str` | `"]"` | formato do colchete direito; combinado com `r"\rangle"` |
| `stretch_brackets` | `bool` | `True` | se os colchetes se esticam com a altura da matriz; com `False`, os colchetes de uma matriz alta e estreita não crescem mais |
| `bracket_config` | `dict` | `{}` | config de estilo dos colchetes; o exemplo usa `{"color": ORANGE}` |

Métodos: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` retornam as estruturas correspondentes; `set_row_colors(*colors)` / `set_column_colors(*colors)` coloram por linha/coluna; `add_background_to_entries()` adiciona um fundo a cada célula depois.

#### Exemplo: percorrendo os doze parâmetros do construtor + três métodos

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        stage = VGroup()   # a matriz + legenda da etapa anterior: desaparece antes da próxima etapa para que nada se sobreponha
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.7)
            stage = grp

        # —— parâmetros padrão: uma matriz inteira 2x2 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: espaçamento entre linhas e colunas ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: espaçamento entre os colchetes e o conteúdo ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: troca os formatos dos colchetes ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: os colchetes não se esticam mais com a altura (óbvio em uma matriz alta e estreita) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: troca a classe de renderização dos elementos ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: troca o canto de alinhamento dentro da célula (visível quando os elementos têm tamanhos diferentes) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: altera apenas o estilo dos colchetes ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— métodos: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.7)   # limpa primeiro a comparação da etapa anterior
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=1.0)
        m.set_column_colors(RED, BLUE)   # o método "set_column_colors(*colors)"
        win.play(Write(m), run_time=0.8)
        win.play(FadeOut(m), run_time=0.7)
        m2.set_row_colors(GREEN, PURPLE)   # o método "set_row_colors(*colors)"
        m2.add_background_to_entries()   # o método "add_background_to_entries()"
        win.play(Write(m2), run_time=1.0)   # cores por linha + um bloco de fundo por célula
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.8)   # os métodos "get_entries / get_rows / get_columns / get_brackets"
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: DecimalMatrix —— uma matriz decimal ========================
```

O que este código faz: ele refaz a mesma matriz 2×2 uma seção de cada vez.

- Primeiro a aparência padrão, depois, uma de cada vez: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (parênteses, colchetes angulares), `stretch_brackets`, os dois tipos de bloco de fundo, `element_to_mobject`, `element_alignment_corner` e `bracket_config`; cada seção tem uma linha de legenda de parâmetro abaixo.
- A última seção demonstra os métodos: `set_column_colors` colore por coluna, `set_row_colors` colore por linha, `add_background_to_entries()` adiciona um fundo depois, e então os comprimentos de `get_entries/get_rows/get_columns/get_brackets` são impressos como uma linha de valores.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> Nota: `**kwargs` passa direto até `Mobject.__init__`, então uma chave como `font_size`, que "parece que deveria existir", na verdade gera `TypeError`. Os colchetes são desenhados pelo LaTeX — `stretch_brackets=False` apenas impede o alongamento, o formato ainda passa pelo LaTeX — então o estilo dos colchetes também pode ser colorido com `bracket_config`.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obrigatório | dados numéricos (floats) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | classe de renderização de elementos. Você **pode** colocar `DecimalNumber` (o padrão) ou outra classe que aceite números (como `Integer`); não coloque `Text`/`MathTex` — `Text(1.2)` gera `AttributeError` |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | config dos elementos; o exemplo faz 1 / 3 / 0 casas decimais uma vez cada |

#### Exemplo: 1 casa / 3 casas / 0 casas + troca para renderização com `Integer`

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— padrão: element_to_mobject=DecimalNumber, num_decimal_places=1 no config ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)   # 1 casa decimal por padrão

        # —— element_to_mobject_config: muda para 3 casas decimais ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # mantém 3 casas

        # —— element_to_mobject_config: 0 casas decimais = exibição arredondada ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(LEFT * 2.6 + DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=1.2)   # 0 casas = exibição arredondada

        # —— element_to_mobject: troca a classe inteira (muda para renderização com Integer, os elementos viram inteiros) ——
        # não troque por Text/MathTex: eles esperam strings, enquanto os elementos de DecimalMatrix são floats,
        # então Text(1.2) gera AttributeError imediatamente (medido).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(RIGHT * 2.6 + DOWN * 1.8)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=1.2)   # muda para renderização com Integer (apaga as casas decimais)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: IntegerMatrix —— uma matriz inteira =======================
```

O que este código faz: as quatro matrizes decimais diferem apenas em `num_decimal_places` dentro de `element_to_mobject_config` ou em `element_to_mobject` — a linha superior tem 1 casa (o padrão) e 3 casas (mantendo mais decimais), e a linha inferior compara 0 casas (exibição arredondada) com `element_to_mobject=Integer` (alterar para renderização de inteiros) lado a lado; ambas ficam visíveis ao mesmo tempo, em vez de redesenhar o mesmo ponto, para que você veja diretamente que renderizam de forma idêntica.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> Nota: `element_to_mobject_config` é uma **substituição completa**, não é mesclado com os padrões, então ao mudar o número de casas é mais seguro escrever `font_size` também (que é o que o exemplo faz).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obrigatório | dados numéricos |
| `element_to_mobject` | `class`/`callable` | `Integer` | classe de renderização de elementos; o exemplo a troca por `DecimalNumber` para que os elementos sejam compostos como decimais (`Text`/`MathTex` geram exceção em elementos numéricos) |
| Outros | — | — | o mesmo que em `Matrix` (o exemplo usa `v_buff` / `h_buff`) |

#### Exemplo: padrão / troca para `DecimalNumber` / espaçamento entre linhas e colunas

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— padrão: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=1.2)

        # —— element_to_mobject: muda para renderização com DecimalNumber (elementos compostos como decimais) ——
        # não troque por Text/MathTex: eles esperam strings, enquanto os elementos da matriz são números, então Text(1)
        # gera AttributeError (medido de forma idêntica nos dois motores).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=1.2)

        # —— os parâmetros restantes são os mesmos de Matrix: v_buff / h_buff também funcionam ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: MobjectMatrix —— os elementos são Mobjects arbitrários =====
```

O que este código faz: à esquerda está o padrão (renderização de inteiros) e à direita troca-se `element_to_mobject` por `DecimalNumber` com `num_decimal_places=1`, então os elementos ganham pontos decimais; a terceira matriz 2×3 altera `v_buff`/`h_buff`, provando que os parâmetros restantes são totalmente compartilhados com `Matrix`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> Nota: a classe de renderização padrão de `IntegerMatrix` é `Integer` (a escolha mais natural para elementos inteiros); para mostrar decimais, não use `IntegerMatrix`, use `DecimalMatrix` diretamente.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | obrigatório | cada célula é um **Mobject pronto** (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | a função identidade (`lambda m: m`) | função de conversão de elementos; o exemplo fornece `lambda m: m.copy().scale(0.5)` para encolher tudo pela metade |
| Outros | — | — | o mesmo que em `Matrix` (o exemplo usa `v_buff` / `h_buff`) |

#### Exemplo: colocando objetos prontos / encolhendo com uma função de conversão

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— o element_to_mobject padrão é a função identidade: coloca objetos prontos diretamente ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=1.6)

        # —— element_to_mobject: fornece uma função de conversão (aqui ela encolhe tudo pela metade) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # o parâmetro "element_to_mobject"
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=1.6)
        win.play(Wait(1.6))   # aguarda para comparar os dois grupos
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: get_det_text —— um título de determinante =====================
```

O que este código faz: o grupo superior coloca quatro objetos prontos diretamente como elementos da matriz, passando apenas o espaçamento. Os elementos do grupo inferior são aumentados primeiro e então entregues a `element_to_mobject=lambda m: m.copy().scale(0.5)`; na tela os dois grupos ficam do mesmo tamanho — mostrando que esse parâmetro é "a função de conversão para o objeto de cada célula", e pode ser usado para escalar, recolorir ou copiar uniformemente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> Nota: dentro da função de conversão, chame `m.copy()` antes de modificar; modificar diretamente o objeto passado também altera aquele que o chamador está segurando.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | obrigatório | um objeto de matriz já construído (usado para ler o sinal e o tamanho) |
| `determinant` | `int \| str \| None` | `None` | o valor do determinante; com `None`, ele escreve apenas `det(...)`, e se fornecido escreve `det(A) = value` |
| `background_rect` | `bool` | `False` | se adiciona um retângulo de fundo a este texto |
| `initial_scale_factor` | `float` | `2` | escala inicial (o exemplo compara 1.0 / 1.4) |

#### Exemplo: apenas det / com um valor / fundo e ampliado

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=1.0)   # coloca a matriz primeiro

        # —— determinant=None: escreve apenas det(...) ——
        d0 = get_det_text(m, initial_scale_factor=1.0)   # the "matrix / initial_scale_factor" parameters
        cap0 = Text("get_det_text(m, determinant=None): brackets only", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(Write(d0), FadeIn(cap0), run_time=1.4)   #the matrix sits inside the parens: det( [1 2; 3 4] )

        # —— determinant com um valor: escreve det(A) = valor ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0)   # the "determinant" parameter
        cap1 = Text("determinant=-2: appends = -2 on the right", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d0), FadeOut(cap0), run_time=0.4)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)

        # —— background_rect=True: preenche este texto com um fundo preto ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4)   # the "background_rect / initial_scale_factor" parameters
        cap2 = Text("background_rect=True, initial_scale_factor=1.4: shaded det, larger", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d1), FadeOut(cap1), run_time=0.4)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # larger text with a background
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 6: matrix_to_tex_string —— convertendo para uma string LaTeX =====
```

O que este código faz: depois de colocar uma matriz 2×2, `get_det_text` é chamado três vezes — o primeiro não passa `determinant` (apenas `det(...)`), o segundo fornece `-2` (escrevendo `det(A) = -2`), e o terceiro fornece tanto `background_rect=True` quanto um `initial_scale_factor` maior, então o texto ganha um fundo e uma fonte maior.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> Nota: ele retorna um `VGroup` (o texto + um bloco de fundo opcional), então pode ser posicionado diretamente com `next_to(matrix, DOWN)` e também pode receber `FadeIn`/`Transform` como um todo.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obrigatório | dados 2D; retorna uma string LaTeX de array puro **sem colchetes** |

#### Exemplo: convertendo dois tamanhos de matriz em strings LaTeX e renderizando-as com `MathTex`

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— apenas um parâmetro: os dados 2D; retorna uma str (um array puro, sem colchetes) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # o parâmetro "matrix"
            rendered = MathTex(s, font_size=56).move_to([0, 1.0 - i * 2.1, 0])
            cap = Text("MathTex(matrix_to_tex_string(%d x %d))" % data.shape,
                       font_size=22, color=GREY_B).next_to(rendered, DOWN, buff=0.35)
            win.play(Write(rendered), FadeIn(cap), run_time=1.2)   # render the returned LaTeX with MathTex
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 7: matrix_to_mobject —— convertendo para um objeto MathTex ======
```

O que este código faz: as matrizes 2×2 e 2×3 são convertidas em uma string LaTeX `s = matrix_to_tex_string(data)` e então passadas para `MathTex(s)` para renderizar como matriz na tela (a legenda identifica o tamanho da matriz e a cadeia de chamadas) — esta é a função de baixo nível a usar quando você "quer montar LaTeX por conta própria", além de `MathTex(..., tex_to_color_map=...)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> Nota: a string retornada **não tem colchetes** (não é um objeto de matriz); se você quiser colchetes, escreva `\left[` / `\right]` você mesmo, ou simplesmente use `Matrix`.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obrigatório | dados 2D; retorna um `MathTex` que pode ir direto para a tela (novamente sem colchetes) |

#### Exemplo: convertendo um array de inteiros e um array decimal em objetos

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— novamente o único parâmetro são os dados 2D; retorna um MathTex que pode ir direto para a tela / receber animação ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # o parâmetro "matrix"
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=1.3)   # composição de array puro (sem colchetes)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=1.3)   # decimais também são compostos
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: dois arrays se tornam um objeto `MathTex` cada e são escritos com `Write` — o de inteiros é exibido como está e o decimal é composto pelo LaTeX; como são `MathTex` comuns, você pode continuar com `set_color_by_tex`, `Transform` e assim por diante.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> Nota: a única diferença em relação a `matrix_to_tex_string` é se ele entrega uma string ou um objeto pronto; nenhum dos dois vem com colchetes, então use `Matrix` se quiser colchetes.

---

Veja também: [LaTeX](09-LaTeX.md) · [Números e variáveis](12-Números-e-variáveis.md) · [Tabelas](14-Tabelas.md)
