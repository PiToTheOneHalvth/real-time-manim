# Texto

As três classes de texto `Text` / `MarkupText` / `Paragraph`, além de `register_font` (registra temporariamente um arquivo de fonte). Um exemplo para cada uma das quatro.

> **`remove_invisible_chars` não está disponível**: a versão atual não exporta essa função de `real_time_manim` (`from real_time_manim import remove_invisible_chars` gera `ImportError` diretamente); se precisar remover caracteres invisíveis, filtre por glifo manualmente.

## Parâmetros

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `str` | obrigatório | o conteúdo do texto; `\n` para quebra de linha |
| `font` | `str` | `""` (fonte padrão) | nome da família da fonte; o exemplo usa `"Arial"` |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 40 / 34 |
| `weight` | `str` | `"NORMAL"` | peso da fonte; o exemplo usa `"BOLD"` |
| `slant` | `str` | `"NORMAL"` | inclinação (itálico); o exemplo usa `"ITALIC"` |
| `color` | `ManimColor \| None` | `None` | cor geral; o exemplo usa `TEAL` |
| `line_spacing` | `float` | `-1` (automático) | espaçamento entre linhas; o exemplo usa `1.2` |
| `t2c` | `dict \| None` | `None` | substring → cor (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | substring → fonte / peso / inclinação |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | preenchimento e contorno |

#### Exemplo: fonte / tamanho da fonte / peso / inclinação / espaçamento entre linhas / cor por substring

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— padrão: uma única linha de texto ——

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing: cor geral e espaçamento entre linhas para duas linhas ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c: colore uma substring específica individualmente ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: MarkupText —— texto de marcação Pango ==========================
```

O que este código faz: cada uma das quatro linhas de texto demonstra um grupo de parâmetros.

- A primeira linha é o texto padrão.
- A segunda define `font="Arial"`, `font_size=40`, `weight="BOLD"` e `slant="ITALIC"` de uma só vez.
- A terceira é um texto de duas linhas, usando `color=TEAL` e `line_spacing=1.2` para mostrar o espaçamento entre linhas.
- A quarta usa `t2c` para colorir as palavras `red`/`green`/`blue` de vermelho, verde e azul, respectivamente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> Nota: as chaves de `t2c`/`t2f`/`t2w`/`t2s` são **substrings** e são correspondidas em ordem de aparição; `line_spacing=-1` significa "automático", então apenas um número positivo explícito é tratado como multiplicador.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `str` | obrigatório | texto de marcação Pango; o exemplo usa apenas `<b>` / `<i>` |
| `font_size` | `float` | `48` | tamanho da fonte; o exemplo usa 36 / 32 / 30 |
| `color` | `ManimColor \| None` | `None` | cor geral; o exemplo usa `TEAL` |
| `line_spacing` | `float` | `-1` | espaçamento entre linhas; o exemplo usa `1.4` |
| `font` / `weight` / `slant` | `str` | padrão / `NORMAL` | igual a `Text` |
| `justify` | `bool` | `False` | justificação Pango em ambas as margens (multilinha) |
| `gradient` | `Iterable[color] \| None` | `None` | gradiente de cor da string inteira |
| `height` / `width` | `int \| None` | `None` | encaixa o texto no tamanho fornecido (`should_center` controla a centralização) |
| `tab_width` | `int` | `4` | espaços por `\t` |
| `warn_missing_font` | `bool` | `True` | avisa quando `font` não puder ser carregada |

#### Exemplo: `<b>`/`<i>` / cor geral / espaçamento entre linhas

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— sintaxe de marcação: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # o parâmetro "text" (marcação Pango)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size: a cor geral e o tamanho da fonte (cores na marcação têm precedência) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # os parâmetros "color / font_size"
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify: várias linhas e alinhamento ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # o parâmetro "line_spacing"
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: Paragraph —— vários blocos de texto, alinhados linha a linha ===
```

O que este código faz: a primeira linha usa as tags `<b>` e `<i>` para negrito e itálico; a segunda colore a string inteira com `TEAL`; a terceira é um texto de duas linhas com `line_spacing=1.4`, que as espaça.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> Nota: o RTM analisa a marcação pelo caminho Pango→SVG, e **atributos como `<span foreground=…>` falham ao analisar** (`ElementTree.ParseError: no element found`, por isso o exemplo usa apenas `<b>`/`<i>`); para colorir uma coisa específica individualmente, dê uma `color` à string inteira ou use `t2c` em `Text`.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*text` | `str...` | obrigatório | cada argumento posicional é um bloco; o exemplo usa 3 blocos / 2 blocos |
| `line_spacing` | `float` | `-1` | espaçamento entre blocos; o exemplo usa `0.6` |
| `alignment` | `str \| None` | `None` | alinhamento do bloco inteiro (`left`/`center`/`right`); o exemplo usa `"left"` / `"center"` |
| `**kwargs` | `Any` | — | passado para o texto (`font_size` / `color` / `font`); o exemplo usa `color=ORANGE, font="Arial"` |

#### Exemplo: três blocos alinhados à esquerda / espaçamento entre blocos 0.6 / cor e fonte repassadas

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— cada argumento posicional é um bloco; alignment controla o bloco inteiro ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # os parâmetros "*text / alignment"
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing: espaçamento entre blocos ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # o parâmetro "line_spacing"
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— **kwargs repassados: cor / fonte ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # os parâmetros "**kwargs (color / font)"
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: register_font —— registra temporariamente um arquivo de fonte ========
```

O que este código faz: na parte superior esquerda há três blocos de texto com `alignment="left"`; os dois abaixo reduzem `line_spacing` para 0.6 e passam para centralizado; o segundo bloco à direita repassa `color=ORANGE` e `font="Arial"` para o bloco inteiro com `**kwargs`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> Nota: `alignment` alinha o **bloco inteiro**, não cada bloco independentemente; o espaçamento entre blocos é controlado com `line_spacing`, não com `\n` (`\n` vira uma quebra de linha dentro do mesmo bloco).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | obrigatório | caminho para o arquivo de fonte; o exemplo usa `C:\Windows\Fonts\arial.ttf` |

**Gerenciador de contexto**: registrar dentro de um bloco `with register_font(path):` significa que um `Text` criado dentro do bloco pode usar a fonte pelo nome da família.

#### Exemplo: registro dentro de um bloco `with` + reutilização fora dele + fallback quando não registrado

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— uso: registra um arquivo de fonte dentro de um bloco with; um Text criado no bloco pode usar esse nome de família ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # o parâmetro "font_file": caminho para o arquivo de fonte
        with register_font(font_file):   # o parâmetro "font_file"
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— mesmo nome de família fora do bloco: já está no cache de fontes, então ainda é composto ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— caso de controle sem registro: um nome de família que o sistema não possui avisa e recorre ao padrão ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: dentro de `with register_font(r"C:\Windows\Fonts\arial.ttf"):` uma linha é composta com `font="Arial"`; após sair do bloco `with`, o mesmo nome de família ainda é composto (o cache de fontes já o conhece); a última linha omite `font`, usando a fonte padrão como controle — o que mostra que o que é registrado é o mapeamento do nome de família para o arquivo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> Nota: o registro entra em vigor pelo **nome da família dentro do arquivo de fonte** (não pelo nome do arquivo); o bloco `with` afeta apenas quando o registro acontece, não o uso posterior (ele fica em cache no mesmo processo), então um processo diferente precisa registrar novamente. O exemplo usa o caminho de fonte do Windows `C:\Windows\Fonts\arial.ttf`; no macOS, use, por exemplo, `/System/Library/Fonts/Supplemental/Arial.ttf`, e no Linux, aponte para seu arquivo Arial ou Liberation Sans instalado (como `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`).

---

Veja também: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [Contêineres e agrupamento](06-Contêineres-VGroup-e-agrupamento.md)
