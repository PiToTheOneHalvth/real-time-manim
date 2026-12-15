# Contêineres: VGroup e agrupamento

Essas classes estão todas definidas em `mobject/types/vectorized_mobject.py`. Cada uma das cinco classes recebe um exemplo, e cada exemplo altera uma vez todos os **parâmetros preenchíveis** daquela classe.

Entre elas, `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` antes não tinham "vídeo próprio", e desta vez elas são contempladas.

> **`VGroup` só aceita objetos vetoriais**: `VGroup(Circle, ImageMobject("x.png"))` levanta `TypeError: Only values of type VMobject can be added as submobjects of ...`. Para agrupar objetos não vetoriais, como imagens, junto com formas, use o contêiner de uso geral `Group` (ele não restringe o tipo; veja a comparação no exemplo abaixo).
> **`VDict` é indexado por chave, não por posição**: `vd["c"]` funciona, enquanto `vd[2]` levanta `KeyError: 2` — ele é um dicionário, não uma lista.

## Parâmetros

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | pode ser vazio | os objetos vetoriais a empacotar (pode ser vazio, e você pode usar `add` depois); um objeto que não seja `VMobject` (como `ImageMobject`) levanta `TypeError`, caso em que se deve usar `Group` |

Métodos frequentemente usados: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, indexação posicional `vg[i]` (`-1` é o último) e estilização do grupo inteiro (`set_color_by_gradient` e similares atuam sobre todos os submobjects).

#### Exemplo: construção / uma transformação do grupo inteiro / `add`+`remove` / coloração por índice / um gradiente do grupo inteiro

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— construção: empacota três formas juntas ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # o parâmetro "*vmobjects"
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # o método "arrange(direction, buff)"
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— uma transformação do grupo inteiro: o conjunto todo se move junto ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # desloca o grupo inteiro para a direita e o amplia

        # —— add / remove: adiciona e remove submobjects a qualquer momento (a legenda é atualizada no lugar, sem sobreposição de texto) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # o método "add(*vmobjects)"
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # o método "remove(*vmobjects)": retira o quadrado
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— indexação e coloração um a um: vg[i] é um submobject ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # indexação posicional
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— estilo do grupo inteiro: atua sobre todos os submobjects de uma vez ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: VDict —— o contêiner com nomes ==========================
```

O que este código faz: primeiro o círculo, o quadrado e o triângulo são empacotados em um `VGroup` e alinhados horizontalmente com `arrange(RIGHT)`.

- Em seguida o grupo inteiro recebe `shift`+`scale` em conjunto, mostrando que "um grupo age como uma coisa só".
- Depois `add(Dot)` adiciona um ponto e `remove(vg[1])` retira o quadrado, então o conteúdo do contêiner pode mudar a qualquer momento.
- O segundo grupo são sete pontos, coloridos de vermelho/verde-azulado/dourado via `vg2[0]`, `vg2[3]` e `vg2[-1]` respectivamente, e por fim o grupo inteiro recebe `set_color_by_gradient` para mostrar o efeito global.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> Nota: `arrange` **reorganiza** o grupo inteiro, não apenas o que você adicionou, então depois de um `add` normalmente é preciso chamar `arrange` mais uma vez. Um estilo de grupo inteiro altera apenas o estilo, não as posições relativas.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | os pares chave-valor iniciais: um dicionário ou uma lista `[("key", mob), ...]` (o exemplo usa os dois) |
| `show_keys` | `bool` | `False` | se deve mostrar cada chave como texto ao lado do seu submobject; o exemplo compara `True`/`False` |

Métodos frequentemente usados: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; obtenha submobjects com uma **chave** (`vd["c"]`) — usar um índice posicional levanta `KeyError: 2`.

#### Exemplo: forma de dicionário / forma de lista / obtenção por chave / os três métodos de adicionar e remover

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— forma de dicionário + show_keys=True: a chave é exibida ao lado de cada submobject ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # os parâmetros "mapping_or_iterable / show_keys"
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— forma de lista chave-valor + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # o parâmetro "mapping_or_iterable" recebendo um iterável
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— obtenção por chave: vd["c"] obtém aquele submobject ——
        vd["c"].set_color(YELLOW)   # obtém um submobject por índice/chave
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: adiciona e remove a qualquer momento (observe que é por chave, não por índice) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # o método "add(mapping)"
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # o método "add_key_value_pair(key, value)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # obtenção por chave: vd3["s2"]
        vd3.remove("t")   # o método "remove(key)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: lista os submobjects e os move todos juntos ——
        subs = vd3.get_all_submobjects()   # o método "get_all_submobjects()"
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: DashedVMobject —— tracejado =================================
```

O que este código faz: este conjunto de exemplos mostra várias formas de usar `VDict`.

- O primeiro usa o dicionário `{"c": circle, "s": square}` com `show_keys=True`, e a chave de cada forma aparece ao lado dela na tela.
- O segundo usa `[("tri", …), ("dot", …)]` com `show_keys=False`.
- Depois `vd["c"].set_color(YELLOW)` obtém aquele submobject pela chave e o recolore.
- Por fim `add({"s2": …})`, `add_key_value_pair("c2", …)` e `remove("t")` demonstram a adição e a remoção, e a contagem de `get_all_submobjects()` é impressa como leitura.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> Nota: o texto com o nome da chave adicionado por `show_keys=True` também é um submobject e é reorganizado (`arrange`) / deslocado (`shift`) junto com o resto, então lembre-se ao animar que eles também estão no grupo. `get_all_submobjects()` conta o texto com o nome da chave também, então a contagem pode ser maior que o "número de formas".

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obrigatório | o objeto a tracejar (não se limita a linhas retas; círculos, retângulos e curvas funcionam) |
| `num_dashes` | `int` | `15` | número de segmentos do traço; o exemplo compara 10 / 40 |
| `dashed_ratio` | `float` | `0.5` | fração ocupada pela parte sólida; `0.1` transforma em linha pontilhada |
| `dash_offset` | `float` | `0` | deslocamento inicial (onde no caminho os traços começam) |
| `color` | `ManimColor` | `WHITE` | cor |
| `equal_lengths` | `bool` | `True` | se os segmentos têm comprimentos iguais; `False` divide por proporção de comprimento de arco (segmentos mais longos ficam mais longos) |

#### Exemplo: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / uma forma diferente

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— num_dashes: o número de segmentos do traço (10 versus 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # os parâmetros "vmobject / num_dashes"
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: a fração sólida (0.5 versus 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # o parâmetro "dashed_ratio"
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: o deslocamento inicial (onde no caminho os traços começam) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # o parâmetro "dash_offset", 0 por padrão
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: os segmentos ficam desiguais (os longos ainda seguem a proporção de comprimento de arco) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # o parâmetro "equal_lengths"
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— não se limita a círculos: qualquer objeto vetorial pode ser tracejado ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: VectorizedPoint —— a âncora invisível ====================
```

O que este código faz: o mesmo arco é usado para demonstrar várias comparações de parâmetros em sequência.

- `num_dashes` vale 10 e 40, para mostrar o número de segmentos do traço.
- `dashed_ratio` vale 0.5 e 0.1, e o último resulta em uma linha pontilhada.
- `dash_offset` vale 0 e 0.5, deslocando os traços como um todo ao longo do caminho.
- `equal_lengths=False` divide por proporção de comprimento de arco, então os segmentos mais longos ficam mais longos.
- Por fim um retângulo também é tracejado, provando que isso não depende do tipo de forma.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> Nota: `dashed_ratio` é "a fração de um segmento que é sólida", então `num_dashes=20, dashed_ratio=0.5` parece mais denso. `equal_lengths=False` não mostra diferença em um objeto com comprimentos de arco iguais, como um círculo, e só se torna visível em uma elipse ou em um caminho curvo.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | a posição do ponto |
| `color` | `ManimColor` | `BLACK` | cor (preta por padrão, então é quase invisível) |
| `fill_opacity` | `float` | `0` | opacidade do preenchimento; o exemplo usa `1.0` para transformá-lo em um pequeno ponto visível |
| `stroke_width` | `float` | `0` | largura do contorno; o exemplo usa `0` (somente preenchimento) |
| `artificial_width` | `float` | `0.01` | a **largura reportada** (afeta `p.width` e as contas de alinhamento, não o tamanho realmente desenhado); o exemplo usa `0.8` |
| `artificial_height` | `float` | `0.01` | a altura reportada; o exemplo usa `0.5` |

Métodos: `get_location()`, `set_location(new_loc)`. Costuma ser usado como âncora de posicionamento ou referência de alinhamento.

#### Exemplo: invisível por padrão / inflando o tamanho reportado / virando um ponto visível / movendo-o como âncora

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— padrão: completamente invisível, mas ocupa um "tamanho reportado" muito pequeno ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # o parâmetro "location"
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: inflam o "tamanho reportado" ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # os parâmetros "artificial_width / artificial_height"
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: também pode ser desenhado como um pequeno ponto visível ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # os parâmetros "color / fill_opacity / stroke_width"
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: mova-o como uma âncora ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # o método "set_location(new_loc)"
        win.play(FadeIn(target), run_time=0.9)

        # —— use a âncora para posicionar outro objeto: mova a caixa para onde ela está agora ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # o método "get_location()"
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: CurvesAsSubmobjects —— dividindo em segmentos ============
```

O que este código faz:

- O primeiro ponto usa os parâmetros padrão e nada aparece na tela, mas a caixa cinza desenhada a partir de `p.width`/`p.height` marca o seu "tamanho reportado" (0.01×0.01).
- O segundo ponto infla `artificial_width`/`artificial_height` para 0.8×0.5 e a caixa cinza fica claramente maior — mostrando que esses dois parâmetros alteram apenas o **tamanho reportado**, não o visual.
- Somente quando o terceiro ponto ativa `color=RED, fill_opacity=1` ele é desenhado como um pequeno ponto visível.
- Por fim `p.set_location(...)` move o primeiro ponto para o canto inferior esquerdo, e `box.animate.move_to(p.get_location())` faz a caixa cinza segui-lo, demonstrando "âncora + posicionamento com `get_location()`".

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> Nota: por padrão ele é invisível e tem apenas 0.01 de tamanho, então quando você o adiciona a um `VGroup` e usa `arrange`, não espere que ele abra espaçamento — para obter espaçamento, aumente `artificial_width/height`.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | obrigatório | o objeto a dividir; o número de submobjects resultantes = o seu número de segmentos de subcurva (o exemplo imprime a contagem de segmentos) |

Divide cada segmento de subcurva de um objeto de caminho composto em um submobject separado, o que é útil para o tratamento por segmento (animação por segmento, coloração por segmento).

#### Exemplo: dividir um círculo + colorir por segmento + mover por segmento + cor por segmento em uma `Star`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— um círculo é feito de vários segmentos de curva Bézier: depois de dividir você pode contá-los um a um ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # o parâmetro "vmobject"
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— coloração por segmento: cada segmento é um submobject separado ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— animação por segmento: afasta um pouco cada segmento, provando que são independentes ——

        # —— divide um objeto mais complexo: as linhas retas multissegmentadas de uma `Star` também podem ser coloridas por segmento ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # o parâmetro "vmobject"
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— gradiente nos segmentos divididos: colorir por segmento fica mais prático ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz:

- Um círculo é passado para `CurvesAsSubmobjects` e a legenda imprime o número de segmentos (os 8 segmentos de curva Bézier de um círculo).
- Depois `cs[i].set_color(...)` colore cada segmento de forma diferente e `cs[i].shift(...)` afasta um pouco cada um, provando que são independentes.
- O segundo grupo divide uma `Star` (10 segmentos retos), a legenda imprime a contagem de segmentos da mesma forma, e por fim os segmentos divididos recebem um gradiente do grupo inteiro.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> Nota: os submobjects divididos **continuam sendo os segmentos de curva originais** (apenas como objetos separados), então aplicar `shift` neles como um todo os faz se despedaçar — o que também é o seu uso mais comum (para "segmentos voando separados / destaque por segmento").

---

Veja também: [Formas básicas](01-Formas-básicas-1-arcos-círculos-e-pontos.md) · [Polígonos e estrelas](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
