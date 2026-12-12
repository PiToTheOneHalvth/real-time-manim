# Anotações com chaves

A família de anotações para "desenhar uma chave ao lado de um objeto + uma legenda": definida em `mobject/svg/brace.py`; a entrada do manual é `BraceText` (não há `BraceWithText`). Um exemplo por classe, e cada exemplo altera cada um dos **parâmetros preenchíveis** dessa classe uma vez.

> **Os kwargs de `get_text` / `get_tex` vão apenas para `put_at_tip`**: dentro de `Brace.get_text(*text, **kwargs)`, os `**kwargs` são todos repassados para `put_at_tip(mob, **kwargs)` (o que acaba como `mob.next_to(..., **kwargs)`), então `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` geram `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'`.
> O tamanho da fonte/cor deve ser definido **depois de obter o objeto de volta**: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; apenas parâmetros de `next_to`, como `buff` e `aligned_edge`, podem ser passados diretamente.

## Parâmetros

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | obrigatório | o objeto anotado (a chave assume automaticamente sua posição e comprimento) |
| `direction` | `array-like` | `DOWN` | a orientação da chave; o exemplo desenha as quatro direções `DOWN`/`UP`/`LEFT`/`RIGHT` |
| `buff` | `float` | `0.2` | espaçamento em relação ao objeto; o exemplo compara `0.9` com o padrão |
| `sharpness` | `float` | `2` | o quão afiado é o canto; o exemplo usa `6` (ponta mais afiada, transição mais acentuada) |
| `stroke_width` | `float` | `0` | largura do contorno; o exemplo usa `2` |
| `fill_opacity` | `float` | `1.0` | opacidade do preenchimento; o exemplo usa `0.5` |
| `background_stroke_width` | `float` | `0` | largura do contorno de fundo; o exemplo usa `10` (um anel externo mais espesso) |
| `background_stroke_color` | `ManimColor` | `BLACK` | cor do contorno de fundo; o exemplo usa `RED` |

Métodos: `get_text(*text, **kwargs)` (coloca um `Tex` na ponta e o retorna), `get_tex(*tex, **kwargs)` (o mesmo, mas com `MathTex`), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (as coordenadas da ponta), `get_direction()` (o vetor de orientação).

#### Exemplo: as quatro direções / `buff` + `sharpness` / contorno e preenchimento / cinco métodos

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— direção: de que lado do objeto a chave fica ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # o parâmetro "direction"
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # os parâmetros "mobject / direction"
            lbl = br.get_text(name, buff=0.06)   # o método "get_text": os kwargs vão apenas para put_at_tip (ou seja, o buff de next_to)
            lbl.scale(0.55).set_color(GREY_B)   # o tamanho da fonte/cor de um Tex deve ser definido depois (get_text não aceita esses kwargs)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # as quatro direções aparecem uma após a outra
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: espaçamento em relação ao objeto, afiação do canto ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # os parâmetros "buff / sharpness"
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # o método "get_text"
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # os parâmetros "stroke_width / fill_opacity / background_*"
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # o método "get_text" (Tex está em modo matemático: não coloque sublinhados na string)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— métodos: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # o método "get_tex": troca para um rótulo MathTex
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # o método "get_tip()": obtém as coordenadas da ponta
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # o método "get_direction()": obtém o vetor de orientação
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # o rótulo da ponta e o rótulo de get_tex compartilham uma posição; remova o antigo primeiro
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # o método "put_at_tip(mob)": coloca o objeto na ponta
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: BraceText —— chave + texto comum em uma etapa ==========
```

O que este código faz: quatro seções.

- A primeira seção desenha uma chave no mesmo quadrado para cada uma das quatro `direction` e escreve o nome da direção em cada chave com `get_text`.
- A segunda eleva `buff` para 0.9 e `sharpness` para 6; a chave fica claramente mais afastada e a ponta fica mais afiada.
- A terceira adiciona uma chave a uma linha horizontal e altera `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) e `background_stroke_color` (RED) ao mesmo tempo.
- A última seção demonstra os métodos: `get_tex` para um rótulo de fórmula, `get_tip()` para obter as coordenadas da ponta e desenhar um ponto amarelo, `get_direction()` para imprimir o vetor de orientação como leitura e `put_at_tip()` para colocar outro objeto na ponta.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> Nota: quando `sharpness` é pequeno demais (por exemplo, 1), a ponta fica romba e parece um arco; `background_stroke_*` desenha uma borda espessa no anel **externo** da chave (`stroke_width` é o anel interno), então as duas camadas podem ter cores diferentes.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `obj` | `Mobject` | obrigatório | o objeto anotado |
| `text` | `str \| Mobject` | obrigatório | o texto da anotação |
| `label_constructor` | `class` | `Text` | a classe de renderização de texto; o exemplo a troca para `MathTex` para comparação (`MathTex` passa por LaTeX, então as fórmulas ficam mais elegantes) |
| `brace_direction` | `array-like` | `DOWN` | a orientação da chave; o exemplo usa `RIGHT` / `UP` |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | tamanho da fonte do rótulo; o exemplo usa `24` / `60` |
| `buff` | `float` | `0.2` | espaçamento entre a chave e o objeto; o exemplo usa `0.7` |
| `brace_config` | `dict \| None` | `None` | o estilo passado para o `Brace` interno; o exemplo usa `{"color": ORANGE}` |

É a versão `Text` de `BraceLabel`: constrói "chave + texto comum" de uma só vez, com o texto automaticamente posicionado logo fora da ponta.

#### Exemplo: padrão / troca para `MathTex` / direção + espaçamento + estilo / uma fonte grande

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— padrão: label_constructor=Text, a chave abaixo ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # os parâmetros "obj / text"
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # o texto é automaticamente posicionado logo fora da ponta

        # —— label_constructor: troca o rótulo para MathTex ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # o parâmetro "label_constructor"
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: direção, espaçamento, estilo da chave ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # os parâmetros "brace_direction / buff / brace_config"
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— a chave acima, com uma fonte maior ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # o parâmetro "font_size"
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: BraceLabel —— rótulo MathTex padrão + quatro métodos =======
```

O que este código faz: quatro quadrados, cada um com um `BraceText`.

- O primeiro é o padrão: um rótulo `Text`, chave abaixo.
- O segundo troca `label_constructor` para `MathTex` e lhe dá `a^2`.
- O terceiro troca para `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`.
- O quarto eleva `font_size` para 60 e aponta a chave para cima.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> Nota: os `**kwargs` de `BraceText` são repassados para `BraceLabel`, então todos os parâmetros de `BraceLabel` (`brace_direction`, `font_size`, `buff`, `brace_config`) estão disponíveis aqui.

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `obj` | `Mobject` | obrigatório | o objeto anotado |
| `text` | `str \| Mobject` | obrigatório | o conteúdo do rótulo (a string passa por LaTeX, então, por padrão, fórmulas podem ser escritas diretamente) |
| `brace_direction` | `array-like` | `DOWN` | a orientação da chave; o exemplo usa `LEFT` |
| `label_constructor` | `class` | `MathTex` | a classe de renderização do rótulo (`BraceText` é apenas esta trocada para `Text`) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | tamanho da fonte do rótulo; o exemplo usa `30` |
| `buff` | `float` | `0.2` | espaçamento |
| `brace_config` | `dict \| None` | `None` | estilo da chave; o exemplo usa `{"color": TEAL}` |

Métodos: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (um grupo de animação que traz a chave e o rótulo juntos), `change_label(*text)` (altera apenas o rótulo), `change_brace_label(obj, *text)` (altera o objeto + o rótulo), `shift_brace(obj)` (reanexa a chave ao objeto).

#### Exemplo: padrão / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— padrão: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # os parâmetros "obj / text"
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # o método "creation_anim"

        # —— change_label: troca o texto do rótulo ——
        old_label = bl.label   # a animação de entrada adiciona o rótulo antigo à cena separadamente: remova-o também ao trocar o rótulo
        bl.change_label(r"\sqrt{2}")   # o método "change_label(*text)"
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: move a chave para o outro lado (o texto acompanha) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # os parâmetros "brace_direction / font_size / brace_config"
        bl.shift_brace(sq)   # o método "shift_brace(obj)": reanexa ao objeto
        win.play(GrowFromCenter(bl2), run_time=0.6)   # mais uma à esquerda para comparação

        # —— change_brace_label: altera o objeto + o rótulo ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # o método "change_brace_label(obj, *text)"
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: BraceBetweenPoints —— marcando a distância entre dois pontos
```

O que este código faz: ele dá a um quadrado um `BraceLabel` padrão (um rótulo `MathTex` `2 \times 2`) e o traz diretamente com `creation_anim()`, depois demonstra três métodos em sequência.

- `change_label(r"\sqrt{2}")` troca o texto.
- Outra instância apontando para a esquerda com uma chave azul-petróleo é construída para comparação e, entre elas, `shift_brace(sq)` é chamado uma vez para demonstrar "reanexar ao objeto".
- Por fim, a instância do rótulo é movida para outro quadrado verde com `change_brace_label(sq2, "moved")`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> Nota: `change_label` / `change_brace_label` / `shift_brace` todos **alteram o objeto imediatamente** (não são animações); para ver o processo, prossiga com `win.play(bl.creation_anim())` ou faça `Write`/`Transform` em `bl.label` separadamente.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point_1` | `array-like` | obrigatório | ponto final 1 |
| `point_2` | `array-like` | obrigatório | ponto final 2 |
| `direction` | `array-like` | `ORIGIN` | orientação (com `ORIGIN`, assume automaticamente a direção perpendicular à linha de conexão); o exemplo usa `DOWN` / `UP` / `LEFT` |

Ele não depende de um Mobject e desenha uma chave diretamente entre dois pontos, bom para anotar "a distância entre dois pontos / algum intervalo"; ele também pode ser rotulado com `get_text` / `get_tex`.

#### Exemplo: `DOWN`/`UP` horizontais + um rótulo de fórmula + `LEFT` vertical

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— direction=DOWN: abaixo de dois pontos horizontais ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # os parâmetros "point_1 / point_2 / direction"
        lbl = bb.get_text("distance")   # o método "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: acima do mesmo par de pontos ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # o parâmetro trocado para UP
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: usa uma fórmula como rótulo; o mesmo objeto pode simplesmente receber um rótulo ——
        lbl2 = bb2.get_tex(r"\Delta x")   # o método "get_tex"
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— dois pontos verticais + uma direção LEFT ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: ArcBrace —— uma chave curva ===============================
```

O que este código faz: ele desenha chaves entre dois pontos azuis à esquerda e à direita, uma vez para cada uma de três direções.

- Primeiro abaixo (`direction=DOWN`), rotulada com `get_text("distance")`.
- Depois uma acima do mesmo par de pontos (`direction=UP`), trocando para `get_tex(r"\Delta x")`.
- Por fim, uma à esquerda de dois pontos dispostos verticalmente com `direction=LEFT`, rotulada `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> Nota: quando `direction` é `ORIGIN` (o padrão), a chave encontra sozinha a direção "perpendicular à linha de conexão"; mas, quando a própria linha é inclinada, o resultado pode ser menos intuitivo do que especificar a direção, então, para linhas inclinadas, é melhor fornecer `UP`/`DOWN` explicitamente.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | o arco anotado; com `None`, usa o **círculo unitário** (a última seção do exemplo demonstra isso) |
| `direction` | `array-like` | `RIGHT` | a orientação da chave (o lado de fora/dentro do arco); o exemplo usa `RIGHT` / `LEFT` |

Uma chave curva desenhada ao longo de um arco, usada para anotar um ângulo/segmento de arco; ela também pode ser rotulada com `get_text`.

#### Exemplo: as duas direções `RIGHT`/`LEFT` + um arco personalizado + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— adiciona uma chave a um arco: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # os parâmetros "arc / direction"
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: vai para o outro lado do arco ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # o parâmetro trocado para LEFT
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— com arco próprio: um arco maior + um rótulo ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # o método "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: o círculo unitário por padrão ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # o parâmetro "arc=None"
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: três blocos.

- Uma chave é adicionada a um arco de 90° à esquerda (`direction=RIGHT`), depois outra com `direction=LEFT` é adicionada no mesmo arco para comparação.
- À direita, outro arco de 90° é desenhado com uma chave, e o ângulo é rotulado com `get_text("90 deg")`.
- Por fim, nada é passado para `arc`, gerando uma chave que abraça o círculo unitário, rotulada `arc=None (unit circle)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> Nota: o raio da chave de `ArcBrace` acompanha o arco, então quanto mais curto o arco, mais achatada fica a chave; ao anotar um ângulo, você normalmente coloca `direction` no lado de fora do arco (o padrão `RIGHT` é o que aponta para fora).

---

Veja também: [Ângulos e caixas de destaque](04-Ângulos-e-caixas-de-anotação-1-ângulos-e-caixas-de-destaque.md) · [Anotações rotuladas](04b-Ângulos-e-caixas-de-destaque-2-anotações-rotuladas.md) · [Imagens e SVG](15-Imagens-e-SVG.md)
