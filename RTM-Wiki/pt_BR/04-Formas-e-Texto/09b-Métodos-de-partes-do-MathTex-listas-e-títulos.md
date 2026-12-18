# Métodos de partes do MathTex, listas e títulos

Continuando de [LaTeX](09-LaTeX.md): os métodos de coloração / obtenção / opacidade para partes de fórmulas, além da lista com marcadores do LaTeX e do título de cabeçalho de página. Um exemplo por método, cada um alterando todos os **parâmetros preenchíveis** daquele método uma vez.

> **Como as partes são divididas**: o marcador `{{ }}` só tem efeito **dentro de um único argumento de string**; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` na verdade se divide em apenas duas partes, `x` e `^2+{{y}}^2={{z}}^2` (consistente entre os dois motores nos testes). Para colorir ou obter por parte, escreva cada parte como um **argumento separado**: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. Todo exemplo abaixo usa a última forma.

## Parâmetros

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `tex` | `str` | obrigatório | o texto da parte (deve ser **exatamente igual** ao `tex_string` dessa parte, por exemplo `"x"`); o exemplo colore `x`/`y`/`z` em sequência |
| `color` | `ManimColor` | obrigatório | a cor de destino; a mesma parte pode ser colorida de forma diferente em fórmulas diferentes (a última fórmula do exemplo encadeia `x→ORANGE`, `z→PURPLE` duas vezes) |

#### Exemplo: colorir x / y / z em sequência + encadeamento duas vezes

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— a mesma fórmula, cada uma das três colorida uma vez (um par "tex / color" por vez) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # os parâmetros "tex / color"
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # os parâmetros "tex = texto da parte / color = cor de destino"
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colore x de vermelho, y de verde, z de azul em sequência

        # —— uma mesma parte pode ser colorida de forma diferente em fórmulas diferentes ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # o mesmo "x", agora laranja
        eq2.set_color_by_tex("z", PURPLE)   # mais uma vez, roxo
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # encadeado duas vezes
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: set_color_by_tex_to_color_map —— colore muitas partes de uma vez
```

O que este código faz: o mesmo conjunto de fórmulas é desenhado três vezes, colorindo exatamente uma parte a cada vez (`x` vermelho, `y` verde, `z` azul), com a legenda nomeando o `tex` usado naquela vez. A última fórmula chama `set_color_by_tex` duas vezes seguidas **no mesmo objeto**, tornando `x` laranja e `z` roxo enquanto `y` permanece branco—assim ele recolore no lugar e pode ser encadeado.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> Nota: `tex` deve ser **exatamente igual** ao `tex_string` da parte (sem correspondência por substring e sem tolerância a diferenças de espaços em branco); colorir altera apenas a cor, não a geometria, então não afeta as buscas de `get_part_by_tex`.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | obrigatório | um dicionário parte → cor, colorindo muitas partes de uma vez; equivale a chamar `set_color_by_tex` repetidamente. Também pode ser fornecido como argumento de construção `MathTex(..., tex_to_color_map={...})` (o exemplo demonstra as duas formas) |

#### Exemplo: a forma de método + a forma de argumento de construção

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— forma de método: passa um dicionário de uma vez ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # o parâmetro "texs_to_color_map"
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colore três partes de uma vez

        # —— forma de argumento de construção: totalmente equivalente, basta escrevê-lo em MathTex(...) ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # o parâmetro "tex_to_color_map"
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # colorido conforme é construído
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: get_part_by_tex —— obtendo uma parte =====================
```

O que este código faz: a fórmula acima passa `{"x": RED, "y": GREEN, "z": BLUE}` na forma de método, colorindo três partes de uma vez; a de baixo escreve o mesmo dicionário no argumento de construção `tex_to_color_map=`, com exatamente o mesmo efeito—a única diferença é se ele é fornecido quando o objeto é construído ou depois.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> Nota: partes nomeadas no dicionário que não existem na fórmula são **silenciosamente ignoradas** (sem erro), então uma chave com erro de digitação não travará o programa, mas também não colorirá nada—conferir o quadro depois é a verificação mais segura.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `tex` | `str` | obrigatório | o texto da parte; **retorna `None` quando nada corresponde** (não gera erro—um `AttributeError` só surge quando `part.width` é usado em seguida, consistente entre os dois motores nos testes) |

Retorna o subobjeto da parte correspondente.

#### Exemplo: obter uma parte para colocá-la em uma caixa / movê-la sozinha

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— o subobjeto obtido pode ser animado sozinho (aqui, com uma caixa) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # o parâmetro "tex = texto da parte"
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # coloca uma caixa apenas no "y"
        win.play(Write(eq), run_time=1.2)   # escreve a fórmula primeiro
        win.play(Create(box), run_time=1.0)   # coloca uma caixa na parte que foi obtida

        # —— a parte obtida também pode ser movida sozinha ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # levanta o "b" sozinho
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: set_opacity_by_tex —— destaque uma, escureça o restante =========
```

O que este código faz: a primeira fórmula obtém a parte `y` e constrói uma caixa amarela a partir de sua largura e altura para ajustá-la exatamente; a segunda obtém a parte `b` e usa `.animate.shift(UP * 1.2)` para levantá-la **sozinha**—ambas mostram que o que você recebe é um subobjeto real que pode ser medido e animado separadamente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> Nota: o que é retornado é **o próprio subobjeto na cena** (não uma cópia), então transformá-lo altera diretamente a fórmula na tela; quando nada corresponde você recebe `None`, então verifique se é nulo antes de usá-lo.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `tex` | `str` | obrigatório | a parte cuja opacidade será definida |
| `opacity` | `float` | `0.5` | a opacidade dessa parte; o exemplo usa o padrão 0.5 primeiro e depois fornece `1.0` explicitamente |
| `remaining_opacity` | `float \| None` | `None` | a opacidade das partes restantes; omita-a para "alterar apenas esta", preencha-a para "destacar uma e escurecer o restante" (o exemplo usa `0.25` / `0.3`) |

#### Exemplo: o padrão / destaque explícito / alteração do foco

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— a opacidade assume 0.5 por padrão; sem remaining_opacity nada mais muda ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # apenas o parâmetro "tex": opacity=0.5 por padrão
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacidade explícita + remaining_opacity: o foco claro, o restante mais escuro ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # os parâmetros "opacity / remaining_opacity"
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— duas chamadas na mesma fórmula: destaca partes diferentes em sequência ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: MathTexPart —— iterando partes e lendo tex_string =====
```

O que este código faz:

- A da esquerda fornece apenas `tex="y"`, então `y` esmaece para o padrão 0.5 e o restante permanece como está.
- A da direita fornece tanto `opacity=1.0` quanto `remaining_opacity=0.25`, então `y` fica mais brilhante e todo o resto é escurecido ("destacando o foco").
- A de baixo repete o mesmo uso em uma fórmula diferente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> Nota: `remaining_opacity` e `opacity` são **dois valores independentes**—omita o primeiro e as outras partes permanecerão como estão; preencha-o e elas mudam; chamadas sucessivas sobrescrevem os valores definidos naquelas partes na última vez.

### `MathTexPart`

```python
# não é construído diretamente: uma classe interna que representa uma única parte após a divisão do MathTex
```

| Membro | Tipo | Descrição |
| --- | --- | --- |
| `.tex_string` | `str` | o texto LaTeX dessa parte, utilizável para correspondência / exibição |
| (não construído diretamente) | — | as instâncias são geradas dentro de `MathTex`; você as encontra ao iterar `MathTex.submobjects` ou `.family_members_with_points()` |

#### Exemplo: iterar as partes e listar o `tex_string` de cada uma

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— iterando subobjetos: cada MathTexPart carrega seu próprio .tex_string ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # escreve a fórmula primeiro

        labels = VGroup()   # imprime o tex_string de cada parte abaixo em sequência
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # o atributo "tex_string"
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # lista os textos das partes um por um
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 6: BulletedList —— uma lista com marcadores =========================
```

O que este código faz: ele itera os `submobjects` da fórmula um a um, lê o `tex_string` de cada `MathTexPart` e os organiza como uma lista de rótulos abaixo—na tela você pode ver pares como `0: x`, `1: ^2`, `2: +`… e este é o texto que os métodos acima usam para corresponder às partes.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> Nota: a **ordem dos `submobjects` é a ordem de escrita do LaTeX** (incluindo partes não alfabéticas como `^2` e `+`), então conte nessa ordem ao fazer buscas baseadas em índice.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*items` | `str...` | obrigatório | uma string por item; o exemplo usa três / três itens |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | espaçamento entre itens; o exemplo o reduz para `0.6 ×` para comparação |
| `dot_scale_factor` | `float` | `2` | escala do ponto do marcador; o exemplo o amplia para 4 |
| `tex_environment` | `str \| None` | `None` | **não altere**: o ambiente LaTeX externo; normalmente basta deixá-lo no padrão (alterá-lo troca o ambiente de composição tipográfica da lista inteira) |
| `fade_all_but(index_or_string, opacity=0.5)` | método | — | apenas **índices** são suportados: passar uma string gera `Exception: Could not locate part by provided tex string '…'` (o `tex_string` de um item de `BulletedList` carrega uma quebra de linha final `\\`, então nem texto simples nem `\item x` correspondem; **consistente entre os dois motores**). O exemplo usa apenas índices |

#### Exemplo: espaçamento padrão / espaçamento reduzido + ponto ampliado / `fade_all_but` alterando o foco

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        # —— buff no padrão, dot_scale_factor no padrão 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # o parâmetro "*items"
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # espaçamento e tamanho de ponto padrão

        # —— buff reduzido + dot_scale_factor ampliado ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # o parâmetro "buff": espaçamento entre itens
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # o parâmetro "dot_scale_factor": ampliação do ponto
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: escurece todos os itens exceto um, por "índice" ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # o parâmetro "index_or_string=1": apenas o item 1 permanece como está
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # muda o parâmetro para 2: agora escurece os itens 0 e 1
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 7: Title —— o título do cabeçalho da página e seu sublinhado ==========
```

O que este código faz:

- À esquerda há uma lista com parâmetros padrão.
- À direita, `buff` é reduzido para 0.6× e `dot_scale_factor` é ampliado para 4, então os itens ficam mais próximos e os pontos maiores.
- A de baixo demonstra os dois índices de `fade_all_but`—primeiro `1` (apenas `beta` brilhante), depois `2` (`alpha` e `beta` escurecidos, deixando apenas `gamma`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> Nota: `fade_all_but` altera apenas os itens **escurecidos** para a `opacity` fornecida; itens escurecidos antes e que não fazem parte do "restante" desta chamada **não são restaurados automaticamente** (após a segunda chamada do exemplo, `beta` continua escurecido); para restaurá-los um a um, chame `set_opacity` em cada item você mesmo.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | obrigatório | o texto do título; pode ser dividido em várias partes (para que possam ser coloridas separadamente); o exemplo fornece quatro variantes com uma única parte |
| `include_underline` | `bool` | `True` | se deve desenhar o sublinhado; `False` significa que a linha não existe de forma alguma |
| `match_underline_width_to_text` | `bool` | `False` | largura do sublinhado: `False` abrange a largura da tela, `True` corresponde à largura do texto |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | a distância entre o sublinhado e o texto; o exemplo usa `0.55` para uma distância visivelmente maior |

#### Exemplo: quatro combinações (padrão / faixa na largura do texto / sem sublinhado / distância ampla)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena do manim chamada "self" à janela RTM chamada "win"

        # —— padrão: vem com um sublinhado tão largo quanto a tela ——
        t1 = Title("Chapter 1")   # o parâmetro "*text_parts"
        win.play(Write(t1), run_time=1.2)   # o sublinhado padrão abrange a largura da tela
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: o sublinhado tem apenas a largura do texto ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # o parâmetro "match_underline_width_to_text=True"
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: nenhum sublinhado ——
        t3 = Title("Chapter 3", include_underline=False)   # o parâmetro "include_underline=False"
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: a distância entre o sublinhado e o texto ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # o parâmetro "underline_buff=0.55" (MED_SMALL_BUFF por padrão)
        win.play(Write(t4), run_time=1.5)   # o sublinhado fica visivelmente mais longe do texto
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro títulos aparecem em sequência e desaparecem.

- O primeiro não passa nada, então o sublinhado abrange a largura da tela.
- O segundo usa `match_underline_width_to_text=True`, então o sublinhado corresponde à largura do texto.
- O terceiro usa `include_underline=False`, então não há sublinhado.
- O quarto eleva `underline_buff` para 0.55, ampliando visivelmente a distância em relação ao texto.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> Nota: por padrão, `Title` fica junto à **borda superior** da tela e abrange a largura total, então funciona como cabeçalho de página; várias partes de texto (`Title("A", "B")`) são unidas em uma linha e podem ser coloridas separadamente.

---

Veja também: [LaTeX](09-LaTeX.md) · [Texto](08-Texto.md) · [Chaves](16-Anotações-com-chaves.md)
