# Métodos de Table

Os quatro métodos de instância de [Tabelas](14-Tabelas.md): adicionar um bloco de destaque a uma célula, extrair uma célula, obter um bloco de fundo "já destacado" e a própria animação de entrada organizada da tabela. Um exemplo por método.

> **A posição `pos` é `(row, column)`, começando em 1**: `(1, 1)` é a célula superior esquerda — diferente da indexação do Python (que começa em 0), os quatro métodos usam esse mesmo sistema de coordenadas.

## Parâmetros

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | a posição da célula `(row, column)`, começando em 1; o exemplo adiciona um em `(1, 2)` e outro em `(2, 1)` |
| `color` | `ManimColor` | `YELLOW` | cor do bloco de destaque; o exemplo usa `YELLOW` / `BLUE` |
| `**kwargs` | `Any` | — | repassado ao bloco de fundo (`BackgroundRectangle`); o exemplo usa `fill_opacity=0.4` |

Adiciona um **destaque de fundo** à tabela no lugar e retorna a própria tabela (para que possa ser encadeada); o bloco de destaque então se transforma junto com a tabela.

#### Exemplo: duas células, duas cores, adicionando `fill_opacity`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos localiza com (row, column) (começando em 1), color é a cor do bloco de destaque ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # os parâmetros "pos / color"
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs é repassado ao bloco de fundo (por exemplo fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # o parâmetro "**kwargs"
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: get_cell / get_highlighted_cell —— extraindo uma célula =====
```

O que este código faz: ele coloca uma tabela 2×2 primeiro, depois `add_highlighted_cell((1, 2), color=YELLOW)` destaca a célula superior direita. Em seguida, `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` destaca a célula inferior esquerda e a torna semitransparente — `**kwargs` vai direto para o bloco de fundo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> Nota: o bloco de destaque é um **subobjeto da tabela**, então um `scale`/`shift`/`set_row_colors` posterior na tabela o move junto; chamá-lo repetidamente na mesma célula empilha um novo bloco de fundo (não substitui o antigo).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | a posição da célula `(row, column)`, começando em 1; o exemplo usa `(1, 2)` |
| `**kwargs` | `Any` | — | repassado ao `Polygon` retornado (por exemplo `color=`, `fill_opacity=`) |

Retorna o **polígono** da célula (`Polygon`), que pode ser colorido ou animado por conta própria — bom para "destacar apenas o contorno/preenchimento desta célula".

#### Exemplo: extraindo uma célula e colorindo-a por conta própria

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: obtém o polígono da célula e altera seu estilo por conta própria ——
        cell = t.get_cell((1, 2))   # o parâmetro "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: obtém diretamente o bloco de fundo "já destacado" ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # os parâmetros "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: create —— a animação de entrada organizada da tabela ========
```

O que este código faz: constrói uma tabela 2×2, `cell = t.get_cell((1, 2))` extrai o polígono da célula superior direita, e `cell.animate.set_fill(RED, 0.45)` pinta apenas essa célula de vermelho. Depois `get_highlighted_cell((2, 2), TEAL)` obtém diretamente o bloco de fundo da célula inferior direita e o faz aparecer com fade in.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Nota: `get_cell` retorna o **polígono da célula** (com contorno visível), que não é a mesma coisa que o **retângulo de fundo** de `get_highlighted_cell`; para "uma célula com cor de fundo", o último é mais fácil (ele cuida do `buff`/`fill_opacity` do `BackgroundRectangle` para você).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | a posição da célula `(row, column)`, começando em 1; o exemplo usa `(2, 2)` |
| `color` | `ManimColor` | `YELLOW` | cor do bloco de fundo; o exemplo usa `TEAL` |
| `**kwargs` | `Any` | — | repassado ao `BackgroundRectangle` (por exemplo `fill_opacity=`, `buff=`) |

Retorna um objeto **retângulo de fundo** (ele não se adiciona à tabela; faça `FadeIn`/`add` você mesmo), bom quando você quer obtê-lo primeiro e decidir quando mostrá-lo.

#### Exemplo: obtendo o bloco de fundo e fazendo fade in

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: obtém o polígono da célula e altera seu estilo por conta própria ——
        cell = t.get_cell((1, 2))   # o parâmetro "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: obtém diretamente o bloco de fundo "já destacado" ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # os parâmetros "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: create —— a animação de entrada organizada da tabela ========
```

O que este código faz: a segunda metade da mesma cena da entrada anterior — `hl = t.get_highlighted_cell((2, 2), color=TEAL)` obtém o bloco de fundo da célula inferior direita, e então `win.play(FadeIn(hl))` o faz aparecer. Como o que ele retorna é um mobject comum, você também pode fazer `hl.set_opacity(0)` primeiro e animar depois.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Nota: o objeto que ele retorna **não** é adicionado à tabela automaticamente — para fazer o destaque se transformar junto com a tabela, faça `t.add(hl)`; para apenas mostrá-lo temporariamente, use `FadeIn` diretamente.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | a razão de defasagem entre os grupos (linhas / rótulos / células); o `0.15` do exemplo faz com que apareçam quase simultaneamente |
| `line_animation` | `class` | `Create` | a animação de entrada das linhas da grade; o exemplo a troca por `Write` |
| `label_animation` | `class` | `Write` | a animação de entrada dos rótulos de linha e de coluna |
| `element_animation` | `class` | `Create` | a animação de entrada do conteúdo das células |
| `entry_animation` | `class` | `FadeIn` | a animação para as entradas da célula inteira |
| `**kwargs` | `Any` | — | repassado ao `AnimationGroup` interno (por exemplo `run_time=`) |

Retorna um **`AnimationGroup`** para entregar diretamente a `win.play(...)` — ele dá mais a sensação de camadas "primeiro as linhas, depois a escrita" do que `Create(table)`.

#### Exemplo: o `create()` padrão e `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— create() padrão: linhas Create, rótulos Write, elementos Create, entradas FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation podem ser substituídos ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # os parâmetros "lag_ratio / line_animation"
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: a primeira tabela é simplesmente `win.play(t1.create())`, mostrando a ordem padrão "linhas → rótulos → células". A segunda tabela passa a usar `t2.create(lag_ratio=0.15, line_animation=Write)` — com o `lag_ratio` reduzido, os grupos começam quase ao mesmo tempo, e as linhas ganham a sensação de escrita do `Write`; o contraste entre as duas é bem claro.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> Nota: `create()` retorna um **grupo de animação**, não a própria tabela — o objeto table ainda precisa ser construído primeiro (não faça `add` da tabela à cena antes de `win.play`, senão ela aparecerá duas vezes).

---

Veja também: [Tabelas](14-Tabelas.md) · [Matrizes](13-Matrizes.md) · [Text](08-Texto.md)
