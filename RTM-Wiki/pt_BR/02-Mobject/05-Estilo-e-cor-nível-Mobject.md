# Estilo e cor (nível Mobject)

Os pontos de entrada de estilo que o próprio `Mobject` fornece; `set_fill` / `set_stroke` / `set_opacity` são definidos em `VMobject`, veja [04 Formas e Texto](../04-Formas-e-Texto/07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md). Todos os métodos abaixo retornam `self`.

## Parâmetros

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | string de cor / `ManimColor` | `PURE_YELLOW` | **você pode passar** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | qualquer | `None` | existe apenas na assinatura da classe base `Mobject`; `VMobject.set_color` **não tem esse parâmetro**, então passá-lo a um objeto vetorial gera `TypeError` imediatamente |
| `family` | `bool` | `True` | `False` altera apenas seus próprios atributos e **não recorre** aos submobjects |

> **Retorna**: self. Por padrão, recorre a todos os submobjects; `color=` também atualiza `self.color` (que o posterior `to_original_color` usa para redefinir).

#### Exemplo: o `family` de `set_color`

Um quadrado amarelo pequeno (um submobject) aninhado dentro de um quadrado azul grande: `set_color(ORANGE)` por padrão altera o grupo inteiro, incluindo os submobjects; `set_color(GREEN, family=False)` altera apenas os atributos do próprio grupo — o submobject continua laranja (o grupo em si não é desenhado, então a imagem não muda).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   #quadrado azul
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   #quadrado amarelo pequeno
        g = Group(sq, kid)   #coloca o quadrado pequeno no grupo como submobject
        self.add(g)   #adiciona à cena
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   #family=True padrão: altera o grupo inteiro incluindo os submobjects
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   #family=False: altera apenas os atributos do próprio grupo
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   #o submobject continua laranja: family=False não se propaga para baixo
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: com um "quadrado grande em volta de um quadrado pequeno", o primeiro `set_color(ORANGE)` usa o `family=True` padrão e o grupo inteiro passa de azul para laranja (o quadrado pequeno também); o segundo `set_color(GREEN, family=False)` só torna verde o atributo de cor do próprio `Group` — mas o contêiner em si não é desenhado, então nenhum dos quadrados muda na tela, e o console imprime `sq = #FF862F | kid = #FF862F`, provando que o submobject continuou laranja e que a alteração com `family=False` não se propagou para baixo.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> Nota: o parâmetro `alpha` existe apenas na assinatura da classe base `Mobject`, `VMobject.set_color` **não tem nenhum** — passar `set_color(RED, alpha=0.5)` para um quadrado gera `TypeError` imediatamente (testado na 0.21). Para alterar a opacidade, use `set_fill(opacity=...)` / `fade_to`. Usar `family=False` em um contêiner (`Group`) basicamente não muda nada — o que você alterou não faz parte do desenho.

### set_color_by_gradient / set_submobject_colors_by_gradient / gradientes radiais

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*colors` | cores | — | as cores finais do gradiente linear, pelo menos 1, normalmente 2–3 |
| `center` | ponto ou `None` | `None` | o centro do gradiente; `None` usa o próprio centro (apenas radial) |
| `radius` | `float` | `1` | a distância na qual a cor externa é atingida (apenas radial) |
| `inner_color` / `outer_color` | cores | `WHITE` / `BLACK` | a cor interna / externa do gradiente radial |

> **Retorna**: self. Ambas as versões `set_*` distribuem cores sólidas entre os **descendentes que têm vértices**, por ordem ou por distância — a cor é **por objeto**, não um gradiente real dentro de uma única forma. `set_color_by_gradient` chama internamente `set_submobject_colors_by_gradient`; o mesmo vale para os dois métodos radiais.

#### Exemplo: gradientes linear e radial

Quatro fileiras de formas pequenas, um método cada: gradiente linear (azul→vermelho, verde→roxo) e gradiente radial (branco por dentro / azul por fora, amarelo por dentro / vermelho por fora) — cada fileira obtém suas cores a partir da ordem ou da distância dos submobjects ao centro.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #uma fileira de quatro quadrados
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   #adiciona à cena
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   #gradiente pelo grupo: os quatro quadrados recebem as cores intermediárias em sequência
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #segunda fileira
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   #adiciona à cena
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   #colore os submobjects um a um diretamente (uma implementação equivalente)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #terceira fileira: círculos de tamanhos diferentes
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   #adiciona à cena
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   #radial: cores obtidas pela distância ao centro
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #quarta fileira
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   #adiciona à cena
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   #o mesmo que acima
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: quatro fileiras de formas pequenas demonstram o quarteto de gradientes. A primeira fileira de quatro quadrados, com `set_color_by_gradient(BLUE, RED)`, recebe as cores intermediárias do azul ao vermelho da esquerda para a direita (medidas `#58C4DD → #8EA3AF → #C58282 → #FC6255`); a segunda fileira usa `set_submobject_colors_by_gradient` para obter exatamente o mesmo resultado — o primeiro chama o segundo internamente. A terceira fileira, de três círculos de tamanhos diferentes, usa `set_colors_by_radial_gradient`, obtendo cores entre branco por dentro e azul por fora conforme a **distância de cada submobject ao centro** (o círculo do meio é o mais branco); a quarta fileira é a versão correspondente com `set_submobject_colors_by_radial_gradient`, amarelo por dentro e vermelho por fora.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> Nota: isso distribui cores sólidas **por submobject**, não um gradiente real dentro de uma única forma — com apenas um submobject no grupo você vê uma única cor sólida. Para fazer um gradiente **dentro de uma forma**, use algo além de `set_fill(color1, opacity).set_style(...)` (as cores por vértice de um `VMobject`) ou mude para um preenchimento de textura/padrão; a camada `Mobject` não oferece nada disso. `radius` / `center` só importam para as versões radiais.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | cor | — | cor alvo (apenas `fade_to`) |
| `alpha` | `float` | — | razão de mistura 0–1 (apenas `fade_to`) |
| `darkness` | `float` | `0.5` | quanto mais escuro / mais apagado (apenas `fade`) |
| `family` | `bool` | `True` | se deve recorrer aos submobjects |

> **Retorna**: self. `fade_to` mistura a cor em direção ao alvo na proporção `alpha` (`alpha=0.7` = sete décimos da nova cor); a lógica real de `fade` fica em `VMobject.fade` — **ele altera a opacidade, não a cor** — e funciona em objetos vetoriais, mas não em um `Mobject` puro.

#### Exemplo: mistura com `fade_to` e desvanecimento com `fade`

Dois quadrados azuis: o `fade_to(RED, 0.7)` do da esquerda o mistura em direção ao vermelho; o `fade(darkness=0.6)` do da direita o desvanece (`get_color` continua azul).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   #esquerda: mistura cores
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   #direita: desvanece
        self.add(f1, f2)   #adiciona à cena
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   #mistura 70% em direção ao vermelho
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   #desvanece o objeto vetorial em 60%
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   #verifica lendo as cores
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: dois quadrados azuis idênticos, um método cada. O `fade_to(RED, 0.7)` do da esquerda mistura a cor 70% em direção ao vermelho, imprimindo `#CA7F7D` (cerca de sete partes de vermelho e três de azul); o `fade(darkness=0.6)` do da direita desvanece visivelmente o quadrado, mas `get_color` ainda lê **azul** `#58C4DD` — porque `VMobject.fade` ajusta o canal de opacidade e deixa o atributo de cor intacto.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> Nota: `fade_to` altera a cor enquanto `fade` altera a opacidade — eles não são simétricos, então não os confunda; para uma animação de desaparecimento use `FadeOut` diretamente. Quanto maior o `darkness`, mais apagado (`1.0` = desaparecido por completo); para um `Mobject` puro sem noção de cor de preenchimento/contorno, `fade` não faz nada.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto de referência (apenas `match_color`) |

> **Retorna**: `get_color` retorna um `ManimColor`, os outros dois retornam self. `match_color` define tanto `self.color` quanto a cor para a do objeto de referência (**o antigo `self.color` também é sobrescrito**); `to_original_color` empurra `self.color` de volta por toda a família — seu uso real é limpar as cores **por submobject** de objetos como `Text`.

#### Exemplo: lendo, copiando e limpando cores de submobjects

Um quadrado vermelho faz `match_color` com a cor do quadrado verde; um texto branco tem apenas as duas primeiras letras coloridas de vermelho, e `to_original_color()` limpa as cores individuais dos glifos de uma só vez.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   #quadrado vermelho
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   #quadrado verde
        self.add(a, b)   #adiciona à cena
        print("a =", a.get_color())   #lê a cor atual
        win.play(a.animate.match_color(b), run_time=1.2)   #define a cor de a como a de b
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   #texto branco: os glifos podem ser coloridos individualmente
        w[0:2].set_color(RED)   #colore apenas as duas primeiras letras de vermelho
        self.add(w)   #adiciona à cena
        win.play(FadeIn(w), run_time=0.9)   #faz o texto aparecer com fade
        win.play(Wait(1.0))   #veja que as duas primeiras letras estão vermelhas
        w.to_original_color()   #redefine tudo para self.color: as cores individuais dos glifos são limpas
        print("after reset w =", w.get_color())   #o atributo imprime preto (a cor de Text é preta por padrão)
        win.play(Wait(1.6))   #veja que todos os glifos são restaurados
        win.close()   #fecha a janela RTM
```

O que este código faz: na fileira de cima, o quadrado vermelho primeiro lê a própria cor como vermelha (`#FC6255`) com `get_color()`, e após `match_color(b)` ele passa a corresponder ao quadrado verde (`#83C167`). Note que esse passo também sobrescreve o `self.color` de `a`, então um `to_original_color()` posterior não o tornará vermelho de novo.

A fileira de baixo mostra o uso real de `to_original_color`: um texto branco tem apenas as duas primeiras letras coloridas de vermelho (os glifos são submobjects com cores próprias), e `to_original_color()` redefine todos os glifos para a cor geral de uma só vez — o "co" vermelho na tela volta a ser branco e a palavra inteira fica consistente de novo. O `self.color` impresso no console é `#000000` (o atributo `color` do `Text` é preto por padrão, o que é diferente de os glifos serem desenhados em branco; a cor real dos glifos é gerenciada pelo `font_color` do próprio `Text`).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> Nota: após `match_color`, não conte com `to_original_color` para restaurar a cor antiga — a original foi sobrescrita; para restaurá-la, faça `save_state()` antes (veja [Cópia, Derivação e Estado](06-Cópia-Derivação-e-Estado.md)). `to_original_color` serve para casos como "colori alguns glifos de um `Text` / `MathTex` e quero revertê-los com um clique".

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | qualquer número; quanto maior, mais acima |
| `family` | `bool` | `True` | se define todos os submobjects ao mesmo tempo |

> **Retorna**: self. **A ordem de renderização é decidida por `z_index`, independentemente da ordem de `add`** (apenas valores iguais de `z_index` caem na ordem de inserção); o último define `z_index` como a **coordenada z do centro**, para oclusão longe/perto em cenas 3D.

#### Exemplo: `set_z_index` inverte o empilhamento

Dois quadrados vermelho e azul sobrepostos: por padrão o azul, adicionado depois, fica por cima; após `zA.set_z_index(2)` o vermelho o ultrapassa; em seguida, `set_z(3.0)` no azul seguido de `set_z_index_by_z_Point3D()` define seu nível como 3 a partir da sua coordenada z, e ele cobre o vermelho de novo.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   #quadrado vermelho
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   #quadrado azul
        self.add(zA, zB)   #o azul adicionado depois fica por cima (níveis iguais caem na ordem de inserção)
        win.play(Wait(1.0))   #veja primeiro o empilhamento padrão
        zA.set_z_index(2)   #define o nível do vermelho como 2: ele passa para a camada superior instantaneamente
        win.play(Wait(1.0))   #pausa para ver o vermelho cobrir o azul
        zB.set_z(3.0)   #dá ao azul uma coordenada z (sem mudança visível de posição em uma tela 2D)
        zB.set_z_index_by_z_Point3D()   #nível do azul = coordenada z do centro = 3: ele cobre de novo
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   #pausa para ver o azul cobrir o vermelho
        win.close()   #fecha a janela RTM
```

O que este código faz: dois quadrados semitransparentes se sobrepõem com um deslocamento; o primeiro `Wait` mostra a regra padrão — ambos os `z_index` são 0, e **o azul adicionado depois fica por cima**; então `zA.set_z_index(2)` eleva instantaneamente o nível do vermelho para 2, e no próximo trecho da imagem o vermelho ultrapassa e cobre o azul; por fim o azul recebe `set_z(3.0)` para ter uma coordenada z (sem mudança visível de posição em uma tela 2D), e `set_z_index_by_z_Point3D()` define seu `z_index` como o z do centro = 3, então o azul o cobre de novo. O console imprime `z_index: 2 3.0`.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> Nota:
>
> - `set_z_index` altera o nível **instantaneamente**, sem transição; para uma mudança gradual de nível, escreva seu próprio updater.
> - Só quando dois objetos compartilham o mesmo `z_index` a ordem de `add` importa, então "o último fica por cima" é apenas uma coincidência de padrões iguais.
> - `set_z_index_by_z_Point3D` só faz sentido em uma cena 3D (em 2D todo z é 0).

### add_background_rectangle (e as duas variantes recursivas)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | cor ou `None` | `None` | cor de fundo |
| `opacity` | `float` | `0.75` | opacidade do fundo |
| `**kwargs` | `Any` | — | repassados para `BackgroundRectangle` (as duas variantes seguintes recebem este conjunto diretamente) |

> **Retorna**: self. O retângulo de fundo é adicionado à lista de submobjects (desenhado por baixo), tornando texto/formas mais fáceis de ler em um fundo carregado. As três versões são: um fundo para si mesmo / um fundo próprio para cada submobject direto / um fundo próprio para cada membro da família que tem vértices.

#### Exemplo: fundos para texto e formas

Texto branco sobre um fundo listrado: um bloco atrás da palavra inteira via `add_background_rectangle`; as letras `A B` recebem cada uma o seu via a variante dois; os dois círculos recebem cada um o seu via a variante três — tudo no fundo carregado fica legível.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   #três barras verticais coloridas
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   #texto branco
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   #coloca um bloco preto semitransparente atrás dele
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   #faz o fundo e o texto aparecerem juntos com fade
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   #dá a cada letra o seu próprio bloco
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   #dá a cada membro com vértices o seu próprio bloco
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   #faz os dois grupos aparecerem com fade
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   #fecha a janela RTM
```

O que este código faz: um título no topo diz primeiro que esta seção trata das três variantes de `add_background_rectangle`; depois três barras verticais vermelha, azul e verde são colocadas como um "fundo carregado", e o texto branco `READABLE` vai por cima — ele tem um bloco preto atrás (`add_background_rectangle(color=BLACK, opacity=0.95)`), de modo que as partes que cruzam as faixas claras continuam claramente legíveis; o `A B` no meio usa a variante dois `add_background_rectangle_to_submobjects`, com um bloco atrás de **cada letra**; os dois círculos na parte de baixo usam a variante três `add_background_rectangle_to_family_members_with_points`, colocando fundo em cada membro da família que tem vértices. Três linhas de legenda na parte inferior (`1.` / `2.` / `3.`) mapeiam cada chamada para seus objetos, e o papel do fundo é fazer o primeiro plano se destacar sobre um fundo carregado.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> Nota: o retângulo de fundo é **um submobject do objeto** e se move/escala com ele; colocar fundo em um `Text` inteiro faz o retângulo envolver **todos os glifos**, então para colocar fundo apenas em algumas letras coloridas, fatie os glifos e use a variante dois. `opacity` tem padrão 0.75, o que pode parecer escuro demais em um fundo sólido — diminua conforme necessário.

---

Veja também: [Construção e Contêineres](01-Construção-contêineres-e-add-remove.md) | [Sintaxe do animate](07-A-sintaxe-do-.animate.md)
