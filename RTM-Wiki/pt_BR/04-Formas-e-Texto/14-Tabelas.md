# Tabelas

Gera uma tabela com linhas de grade a partir de uma lista 2D; definida em `mobject/table.py`. Um exemplo por classe, e o exemplo de `Table` percorre **todos os seus parâmetros do construtor**; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` costumavam ser “não gravados separadamente” e agora foram adicionados.

> **A classe de renderização da célula decide “o que pode entrar”**:
>
> - `Table` usa `Paragraph` por padrão (texto simples)
> - `MathTable` usa `MathTex` por padrão (passa pelo LaTeX)
> - `MobjectTable` usa a função identidade por padrão (coloca objetos prontos diretamente)
> - `IntegerTable`/`DecimalTable` usam `Integer`/`DecimalNumber` por padrão (**números**)
>
> Se o tipo de um elemento não corresponder à classe de renderização, um erro é gerado (um elemento numérico entregue a `Text`/`MathTex` gera `AttributeError`, a mesma armadilha que em [Matrizes](13-Matrizes.md)).
>
> **`Table` herda de `VGroup`**: assim, toda técnica geral de `VGroup` (`arrange`, `scale`, colorir o conjunto inteiro, indexação com subscritos) funciona; veja [Métodos de tabela](14b-Métodos-de-Table.md) para os três métodos específicos de tabela `get_cell` / `add_highlighted_cell` / `create`.

## Parâmetros

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `table` | `list[list]` | obrigatório | conteúdo 2D (os elementos devem ser aceitáveis para `element_to_mobject`) |
| `row_labels` | `list[Mobject] \| None` | `None` | rótulos de linha (o exemplo fornece dois `Text`s) |
| `col_labels` | `list[Mobject] \| None` | `None` | rótulos de coluna |
| `top_left_entry` | `Mobject \| None` | `None` | a célula superior esquerda; **só pode ser usada quando rótulos de linha e de coluna são fornecidos** |
| `v_buff` | `float` | `0.8` | espaçamento entre linhas; o exemplo usa `1.6` |
| `h_buff` | `float` | `1.3` | espaçamento entre colunas; o exemplo usa `2.6` |
| `include_outer_lines` | `bool` | `False` | se deve desenhar as linhas da moldura mais externa; o exemplo compara em combinação com `include_inner_lines` |
| `include_inner_lines` | `bool` | `True` | se deve desenhar as linhas internas da grade |
| `add_background_rectangles_to_entries` | `bool` | `False` | adiciona um fundo a **cada célula** |
| `entries_background_color` | `ManimColor` | `BLACK` | cor de fundo por célula; o exemplo usa `TEAL` |
| `include_background_rectangle` | `bool` | `False` | adiciona um fundo para a **tabela inteira** |
| `background_rectangle_color` | `ManimColor` | `BLACK` | cor de fundo da tabela inteira; o exemplo usa `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | classe de renderização da célula; o exemplo a troca por `Text` |
| `element_to_mobject_config` | `dict` | `{}` | o config passado para a classe de renderização (por exemplo, `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | config de arranjo da grade; o exemplo usa `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | estilo das linhas; o exemplo usa `{"stroke_width": 4, "color": YELLOW}` |

Métodos: `get_rows()` / `get_columns()` / `get_entries()` (retornam as subestruturas), `get_horizontal_lines()` / `get_vertical_lines()` (retornam os objetos de linha), `set_row_colors(*colors)` / `set_column_colors(*colors)` (colorem por linha/coluna), `add_background_to_entries(color)` (adiciona um fundo a cada célula depois).

#### Exemplo: percorrendo os 15 parâmetros do construtor + seis métodos

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        stage = VGroup()   # tabela + legenda da seção atual: primeiro faz fade out da seção anterior para que nada se sobreponha
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— padrão: apenas as linhas internas da grade são desenhadas, as células são renderizadas com Paragraph ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # o parâmetro "table"
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: moldura externa e linhas internas ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # os parâmetros "include_outer_lines / include_inner_lines"
        show(t2, "outer=True inner=False")

        # —— line_config: estilo das linhas ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # o parâmetro "line_config"
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # o parâmetro "row_labels"
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # o parâmetro "col_labels"
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # o parâmetro "top_left_entry"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # os parâmetros "v_buff / h_buff"
                   arrange_in_grid_config={"cell_alignment": UP},   # o parâmetro "arrange_in_grid_config"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— dois tipos de fundo: fundo por célula + fundo da tabela inteira ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # os parâmetros "add_background_rectangles_to_entries / entries_background_color"
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # os parâmetros "include_background_rectangle / background_rectangle_color"
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.7)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— métodos: leitura de linhas/colunas/células, coloração de linhas e colunas, moldura e segmentos internos, adição de fundo depois ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # os métodos "get_rows / get_columns / get_entries"
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # os métodos "get_horizontal_lines / get_vertical_lines"
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=1.0)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.8)
        t7.set_column_colors(RED, BLUE)   # o método "set_column_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # o método "set_row_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # o método "add_background_to_entries(color)"
        win.play(Write(t7), run_time=1.0)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: MathTable —— uma tabela de fórmulas =============================
```

O que este código faz: ele troca um parâmetro ou um grupo de parâmetros por vez, cada seção com uma linha de legenda.

- Padrão: apenas as linhas internas da grade; as células passam por `Paragraph`.
- `include_outer_lines=True` + `include_inner_lines=False`: apenas a moldura externa.
- `line_config` alterado para linhas amarelas grossas.
- `row_labels`/`col_labels`/`top_left_entry` fornecidos juntos.
- `v_buff`/`h_buff` afastados, além de `arrange_in_grid_config={"cell_alignment": UP}`.
- Demonstração de fundo por célula `TEAL`.
- Demonstração de fundo da tabela inteira `GREEN`.
- A última seção executa os métodos: as contagens de `get_rows`/`get_columns`/`get_entries` e de `get_horizontal_lines`/`get_vertical_lines` são exibidas como leituras; em seguida, `set_column_colors`, `set_row_colors` e `add_background_to_entries(TEAL)` em sequência.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> Nota: `top_left_entry` só é exibido quando **ambos** os rótulos de linha e de coluna são fornecidos (a tabela precisa reservar espaço para ele no canto superior esquerdo); `set_row_colors`/`set_column_colors` são “pincelar cor por linha/coluna”, e uma chamada posterior sobrescreve a cor de uma anterior nas mesmas células.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | obrigatório | texto da célula (passa pelo modo matemático do LaTeX, então `r"\frac{a}{b}"` pode ser escrito diretamente) |
| `element_to_mobject` | `class` | `MathTex` | classe de renderização da célula; o exemplo a troca por `Text` (mudando para composição de texto comum) |
| Outros | — | — | exatamente o mesmo que `Table` (o exemplo usa rótulos, `line_config`, `v_buff`/`h_buff`, um fundo por célula) |

#### Exemplo: células de fórmula / trocado para `Text` / rótulos + estilo de linha + espaçamento + fundo

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: as células são renderizadas com MathTex (modo matemático do LaTeX) ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True, fill_opacity=0)   # the "table" parameter
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: troca para Text (só faz sentido para células que podem ser lidas como texto) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # o parâmetro "element_to_mobject"
                        include_outer_lines=True, fill_opacity=0)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=1.3)

        # —— os demais parâmetros são iguais aos de Table: rótulos, linhas, espaçamento, fundo ——
        self.clear()   # limpa o palco: remove junto a tabela e a legenda da seção anterior
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: MobjectTable —— formas nas células =====================
```

O que este código faz: três blocos.

- À esquerda, quatro fórmulas são renderizadas com `MathTex` (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), mostrando a composição do modo matemático do LaTeX.
- À direita, `element_to_mobject` é trocado por `Text`, e o mesmo conteúdo de célula é composto como texto comum.
- O de baixo é uma configuração completa: rótulos de linha e de coluna + `top_left_entry`, todos com `MathTex`, um `line_config` laranja grosso, `v_buff`/`h_buff` afastados e um fundo por célula `BLUE`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> Nota: as strings de célula de `MathTable` **devem ser LaTeX válido** (um sublinhado não escapado, `%`, etc. falha na compilação); para inserir texto comum, use `Text` ou `element_to_mobject=Text`.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | obrigatório | cada célula é um Mobject pronto (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | a função identidade | função de conversão de elemento; o exemplo fornece `lambda m: m.copy().scale(0.5)` para reduzir uniformemente |
| Outros | — | — | o mesmo que `Table` (o exemplo usa `v_buff`/`h_buff`/`line_config`) |

#### Exemplo: posicionando objetos prontos / reduzindo com uma função de conversão / misturando formas e texto

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— o element_to_mobject padrão é a função identidade: posiciona objetos prontos diretamente ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # o parâmetro "table"
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=1.6)

        # —— element_to_mobject: uma conversão uniforme (aqui todo objeto é reduzido pela metade) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # o parâmetro "element_to_mobject"
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=1.6)

        # —— formas + texto misturados: uma célula com objeto, outra com texto ——
        self.clear()   # limpa o palco: remove junto a tabela e a legenda da seção anterior
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: IntegerTable —— uma tabela de inteiros ========================
```

O que este código faz: três blocos.

- À esquerda, quatro formas são posicionadas diretamente (círculo, quadrado, ponto, estrela).
- À direita, os elementos são aumentados primeiro e então entregues a `element_to_mobject=lambda m: m.copy().scale(0.5)`; na tela, os dois grupos ficam do mesmo tamanho, mostrando que esse parâmetro é “a função de conversão para o objeto de cada célula”.
- O de baixo mistura texto e formas na mesma tabela, uma célula de texto e uma célula de forma.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> Nota: dentro da função de conversão, chame `m.copy()` antes de modificar; modificar diretamente o objeto passado também altera aquele que o chamador está segurando. As linhas da tabela são **objetos separados** e não escalam junto com as células.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | obrigatório | dados inteiros |
| `element_to_mobject` | `class` | `Integer` | classe de renderização da célula; o exemplo a troca por `DecimalNumber` (elementos numéricos são aceitos, com `num_decimal_places=0`) |
| Outros | — | — | o mesmo que `Table` (o exemplo usa rótulos de linha e de coluna + `color`) |

#### Exemplo: padrão / troca para `DecimalNumber` / com rótulos e colorido

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: as células são renderizadas com Integer ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # o parâmetro "table"
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: troca para DecimalNumber (qualquer elemento numérico é aceito) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # os parâmetros "element_to_mobject / config"
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=1.5)

        # —— os demais parâmetros são iguais aos de Table: rótulos de linha e de coluna + cor ——
        self.clear()   # limpa o palco: remove junto a tabela e a legenda da seção anterior
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: DecimalTable —— uma tabela de decimais =========================
```

O que este código faz: três blocos.

- À esquerda, uma tabela de inteiros 2×3 renderizada com o `Integer` padrão.
- À direita, ela é trocada para `DecimalNumber` com `element_to_mobject_config={"num_decimal_places": 0}`, visualmente idêntica à versão com inteiros, provando que as duas são equivalentes.
- O de baixo adiciona rótulos de linha e de coluna, afasta `v_buff`/`h_buff` e dá à tabela inteira `color=TEAL`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> Nota: não troque elementos numéricos por `Text`/`MathTex` (eles esperam strings); troque por outra classe numérica; `color` atua nas células e nas linhas da grade ao mesmo tempo.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | obrigatório | dados decimais |
| `element_to_mobject` | `class` | `DecimalNumber` | classe de renderização da célula; o exemplo a troca por `Integer` (exibição arredondada) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | config da célula; o exemplo usa 3 casas decimais e `{"font_size": 40}` |
| Outros | — | — | o mesmo que `Table` |

#### Exemplo: 1 casa padrão / 3 casas / troca para `Integer`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— num_decimal_places=1 padrão ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # o parâmetro "table"
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 3 casas decimais ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # o parâmetro "element_to_mobject_config"
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject: troca para Integer (qualquer elemento numérico é aceito; aqui ele arredonda) ——
        self.clear()   # limpa o palco: remove junto a tabela e a legenda da seção anterior
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # o parâmetro "element_to_mobject"
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=1.5)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: três blocos.

- À esquerda, o padrão de 1 casa decimal.
- À direita, `element_to_mobject_config` é alterado para `{"num_decimal_places": 3}`, e os dados mantêm mais casas.
- O de baixo troca `element_to_mobject` por `Integer` com `{"font_size": 40}`, então as células ficam arredondadas — mostrando que essa classe de tabela só decide “como os números são renderizados por padrão”.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> Nota: `element_to_mobject_config` é uma **substituição total** (não é mesclado com os padrões), então, ao alterar o número de casas decimais, é mais seguro incluir também `font_size` (que é o que o exemplo faz).

---

Veja também: [Métodos de tabela](14b-Métodos-de-Table.md) · [Matrizes](13-Matrizes.md) · [Text](08-Texto.md)
