# Operações booleanas

Estas classes são definidas em `mobject/geometry/boolean_ops.py`; tanto a entrada quanto a saída são `VMobject` — os caminhos das formas precisam ser fechados e preenchíveis.

Cada uma das quatro funções recebe um exemplo, e cada um desenha "formas de entrada → resultado" lado a lado e altera o estilo `**kwargs` uma vez ao longo do caminho.

> **O resultado é um novo objeto**: todas as quatro funções retornam um `VMobject` **totalmente novo**, ou seja, o contorno da união / diferença / interseção / diferença simétrica. Os objetos originais que você passa não são modificados — cada exemplo coloca os `a`/`b` originais de volta na tela intactos, para comparação.
>
> O estilo `**kwargs` (`color`, `stroke_width`, `.set_fill(...)` etc.) atua diretamente no valor de retorno.

## Parâmetros

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | obrigatório | as formas que participam da mesclagem (pelo menos 2); o exemplo fornece tanto o caso de 2 formas quanto o de 3 formas |
| `**kwargs` | — | — | estilo passado ao `VMobject` resultante; o exemplo usa `color=GOLD, stroke_width=6` além de `.set_fill(GOLD, 0.85)` |

Union: mescla várias formas em um único contorno, mantendo apenas uma camada onde elas se sobrepõem.

#### Exemplo: 2 formas / 3 formas / kwargs de estilo / os originais não são modificados

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— a união de duas formas: a sobreposição mantém apenas uma camada de contorno ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # o parâmetro "*vmobjects"
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=1.2)

        # —— a união de três formas: ainda apenas um contorno ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=1.2)

        # —— kwargs de estilo: a união também é um VMobject comum ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # o parâmetro "**kwargs"
        win.play(FadeIn(src2), run_time=0.9)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.2)

        # —— os originais não são afetados: disponha a / b de volta como estavam, para comparação ——
        originals = VGroup(a.copy(), b.copy()).move_to([3.35, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=1.2)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: Difference — a diferença ===============================
```

O que este código faz: quatro blocos de comparação são dispostos na tela.

- No canto superior esquerdo, primeiro são dispostos o círculo e o quadrado participantes (com um preenchimento tênue, para comparação), e à direita fica o resultado de `Union(a, b, color=GREEN)`.
- Em seguida, `Union(c, d, e)` é aplicado a três formas e o resultado ainda tem apenas um contorno externo.
- No canto inferior esquerdo, aplicam-se tanto `color=GOLD, stroke_width=6` quanto `.set_fill(GOLD, 0.85)`, provando que o valor de retorno é um `VMobject` comum.
- Por fim, os `a`/`b` originais são colocados de volta na tela e suas formas permanecem completamente inalteradas.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> Nota:
>
> - As formas participantes devem ser **fechadas**; `Circle`/`Square`/`Polygon` funcionam; com um objeto não fechado, como `Line`, o resultado não é confiável.
> - O número de caminhos de contorno na união é igual ao número de "limites visíveis", portanto não é um simples "empilhamento" de formas.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `subject` | `VMobject` | obrigatório | a forma principal da qual se subtrai |
| `clip` | `VMobject` | obrigatório | a forma usada para subtrair (recortá-la da forma principal) |
| `**kwargs` | — | — | estilo do resultado; o exemplo usa `color=PURPLE, stroke_width=6` |

Difference: subtrai de `subject` a parte que se sobrepõe a `clip`. **A subtração tem direção**, então trocar os dois parâmetros produz um resultado diferente.

#### Exemplo: círculo menos quadrado / quadrado menos círculo / kwargs de estilo / recortar um buraco para formar um anel

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— subject menos clip: o quadrado recorta um pedaço do círculo ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # os parâmetros "subject / clip"
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=1.3)

        # —— invertido: quadrado menos círculo (a subtração tem direção) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=1.3)

        # —— kwargs de estilo ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # o parâmetro "**kwargs"
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=1.3)

        # —— recorte: quando clip está inteiramente dentro de subject, o resultado é um "buraco" ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([3.45, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([3.45, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # o círculo interno permanece vazio = um anel
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: Intersection — a interseção ===========================
```

O que este código faz: os quatro exemplos abordam, um a um, os pontos principais da diferença.

- O primeiro é "o quadrado recorta um pedaço do círculo".
- O segundo troca os parâmetros (quadrado menos círculo) e a forma resultante é claramente diferente, mostrando que a ordem importa.
- O terceiro aplica `color`/`stroke_width`/`.set_fill`.
- O quarto coloca `clip` inteiramente dentro de `subject`, abrindo um buraco do tamanho do círculo interno — o que desenha exatamente um anel.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> Nota:
>
> - `Difference` realiza uma única subtração booleana e não "abre um buraco em um anel" automaticamente; o anel é o resultado natural de "o círculo interno ser recortado inteiramente".
> - Para abrir vários buracos, subtraia repetidamente ou use `Exclusion` para a diferença simétrica.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | obrigatório | as formas que participam da interseção (pelo menos 2); o exemplo usa 2 e 3 |
| `**kwargs` | — | — | estilo do resultado; o exemplo usa `color=ORANGE, stroke_width=6` |

Intersection: mantém apenas a região comum onde todas as formas se sobrepõem.

#### Exemplo: dois círculos / três círculos / kwargs de estilo / resultado vazio com formas totalmente separadas

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— duas formas: mantém apenas a região comum ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # o parâmetro "*vmobjects"
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.95, color=TEAL).move_to([1.30, 1.45, 0])
        d = Circle(radius=0.95, color=GREEN).move_to([2.20, 1.45, 0])
        e = Circle(radius=0.95, color=PURPLE).move_to([1.75, 0.66, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8)
        three.scale(1.8).move_to([4.85, 1.25, 0])

        # —— três formas: a região comum é menor ——
        win.play(FadeIn(inputs(c, d, e)), FadeIn(three),   #draw the three input circles too, or only the intersection shows
                 FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.35)), run_time=1.3)

        # —— kwargs de estilo ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # o parâmetro "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.3)

        # —— quando não há sobreposição, a interseção é vazia: dá uma pequena dica (um resultado vazio não desenha nada) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=1.0)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=1.0)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: Exclusion — a diferença simétrica ======================
```

O que este código faz: os quatro exemplos desenham um caso cada.

- Os dois círculos à esquerda produzem a região em "lente" no meio.
- Os três círculos no canto superior direito são aproximados com um raio maior, de modo que a interseção comum é maior; o resultado é ampliado e colocado separadamente à direita, com sua legenda abaixo, para que nada fique coberto.
- O canto inferior esquerdo passa para um quadrado e um círculo e aplica um estilo.
- O canto inferior direito coloca dois círculos completamente separados; não há nada na interseção, então resta apenas uma linha de explicação na tela — portanto, não ver nenhuma forma nova na imagem é um **resultado normal**, não uma falha de renderização.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> Nota:
>
> - Quando as formas não se intersectam de modo algum, o resultado é um objeto vazio: ele ainda retorna um `VMobject`, apenas não tem pontos visíveis.
> - Ao escrever uma animação, não espere até executar `Create`/`Write` nele para descobrir que não há "nada" — primeiro confirme que as duas figuras realmente se sobrepõem.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `subject` | `VMobject` | obrigatório | a forma principal |
| `clip` | `VMobject` | obrigatório | a forma com a qual calcular a diferença simétrica em relação à forma principal |
| `**kwargs` | — | — | estilo do resultado; o exemplo usa `color=PURPLE, stroke_width=6` |

Diferença simétrica (XOR): mantém as partes de `subject` e `clip` que **não** se sobrepõem e recorta a sobreposição.

#### Exemplo: círculo e quadrado / círculo e círculo (dois crescentes) / kwargs de estilo

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— círculo e quadrado: mantém apenas as partes não sobrepostas (recorta a sobreposição) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # os parâmetros "subject / clip"
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.85, color=ORANGE).move_to([1.20, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([1.80, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.9, 1.2, 0])
        cap2 = VGroup(
            Text("Exclusion(circle, circle)", font_size=18, color=GREY_B),
            Text("= two crescents", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(ex2, DOWN, buff=0.25)
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2), FadeIn(cap2), run_time=1.3)

        # —— dois círculos: você obtém dois crescentes (XOR) ——

        # —— kwargs de estilo ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # o parâmetro "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: três exemplos.

- O primeiro calcula a diferença simétrica de um círculo e um quadrado, e a região sobreposta é recortada.
- O segundo calcula a diferença simétrica de dois círculos que se intersectam e produz dois crescentes, à esquerda e à direita — as entradas estão mais próximas e o resultado é colocado separadamente à direita, com folga, de modo que ambos os crescentes fiquem fáceis de ver.
- O terceiro aplica `color`/`stroke_width`/`.set_fill`, mostrando que o valor de retorno é um `VMobject` comum, assim como nas outras três funções.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> Nota: `Exclusion(a, b)` e `Union(a, b)` são complementos exatos — um mantém apenas as partes não sobrepostas, o outro mantém apenas o contorno da união.
>
> Esse par costuma ser usado junto para "destaque por recorte": desenhe primeiro `Union`, depois sobreponha `Exclusion`, e visualmente você obtém "contorno geral + a interseção recortada".

---

Veja também: [Polígonos e estrelas](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Retângulos e polígonos especiais](03b-Polígonos-e-estrelas-2-retângulos-e-polígonos-especiais.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
