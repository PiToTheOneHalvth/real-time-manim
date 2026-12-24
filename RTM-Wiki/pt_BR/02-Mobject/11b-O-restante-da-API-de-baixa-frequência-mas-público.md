# O restante da API: de baixa frequência, mas público

Últimos detalhes: exportação de bitmap, reordenação de submobjects, operações em toda a família e obtenção de pontos ao longo de um caminho. Os três grupos renderizáveis têm vídeos de exemplo; os dois que **não podem ser renderizados** têm o motivo escrito na seção, sem slot de vídeo vazio.

## Parâmetros

### get_image / show / save_image — não podem ser renderizados

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `camera` | `Camera` ou `None` | `None` | câmera personalizada |
| `name` | `str` ou `None` | `None` | nome do arquivo (sem extensão); o padrão é o nome do objeto |

> **Retorna**: `get_image` retorna uma `Image` do PIL; `show` abre um visualizador de imagens; `save_image(name)` salva em `name.png` sob o `video_dir` atual. Como projetado na documentação, esses métodos servem para depurar "com o que essa coisa realmente se parece".

**Por que não há vídeo**: na implementação do manim 0.21 esses três métodos referenciam `Camera` internamente **sem importá-la** (um bug upstream), portanto chamá-los diretamente levanta `NameError: name 'Camera' is not defined` — o RTM e o motor padrão **falham de forma idêntica** nos testes, não há imagem para renderizar, então esta seção não tem vídeo.

Alternativa: para um bitmap, use diretamente a saída do pipeline de renderização (um quadro gravado pelo RTM / um quadro salvo com `-s` do `manim`), ou desenhe você mesmo a partir do array de pontos.

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (idêntico nos dois motores)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | calcula a chave de ordenação a partir de um ponto (`sort`) |
| `submob_func` | callable ou `None` | `None` | calcula a chave de ordenação diretamente a partir de um submobject, **tem prioridade** |
| `recursive` | `bool` | `False` | se deve recursar nos submobjects |

> **Retorna**: o próprio objeto. Ele reordena a lista `submobjects`, o que afeta diretamente a ordem de desenho e a ordem que `arrange` usa: `sort` ordena pelo centro em x por padrão, `shuffle` randomiza, `invert` inverte.

#### Exemplo: quatro reordenações seguidas

Cinco quadrados coloridos espalhados: `sort` (por posição) → `invert` (inverter) → `shuffle` com seed (aleatório) → `sort(submob_func=...)` (pelo nome da cor), com `arrange` mostrando a nova ordem após cada etapa.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinco cores
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # cinco posições distintas e espalhadas
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # espalha primeiro
        self.add(v)   # adiciona à cena
        win.play(Wait(0.9))   # pausa para ver as posições iniciais espalhadas
        v.sort()   #sort: reordena a lista da esquerda para a direita pelo centro x atual
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # alinha na ordem da lista: cores ordenadas pela posição
        v.invert(recursive=False)   #invert: inverte a ordem da lista
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # a ordem fica totalmente invertida
        random.seed(7)   # fixa a semente aleatória para reprodutibilidade
        v.shuffle(recursive=False)   #shuffle: randomiza
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # ordem aleatória
        v.sort(submob_func=lambda m: str(m.color))   #submob_func tem prioridade: ordena pelo nome da cor
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # nomes de cores de A a Z
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: cinco quadrados coloridos são primeiro espalhados pela grade e, em seguida, a ordem da lista muda quatro vezes seguidas.

- `sort()` reordena a lista pelo **centro x** atual, então após `arrange` as cores da esquerda para a direita correspondem às posições da esquerda para a direita.
- `invert()` vira a lista inteira ao contrário; após realinhar, a ordem fica espelhada.
- `shuffle()` randomiza (o exemplo fixa a sequência aleatória antes com `random.seed(7)`, para que dois motores / duas execuções concordem).
- Por fim, `sort(submob_func=lambda m: str(m.color))` usa a chave de submobject de **maior prioridade** — ordenando pelo nome da cor em ordem alfabética: BLUE→GREEN→PURPLE→RED→YELLOW.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> Nota: os três métodos alteram a **ordem da lista** (o que afeta tanto a ordem de desenho quanto `arrange`) e nunca tocam nas coordenadas; `shuffle` sem seed dá um resultado diferente a cada vez.
>
> `recursive=True` também reordena as listas dentro dos submobjects.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | chamado uma vez para cada descendente **com pontos** |

> **Retorna**: o próprio objeto. Ele chama `func` em si mesmo e em cada descendente com pontos, o que é mais prático do que escrever um laço.

#### Exemplo: reestilização em lote

Três quadrados e dois círculos reestilizam seus contornos em lote, cada um com uma linha de `apply_to_family` — três linhas menos do que um laço `for m in ...`.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # três quadrados
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # adiciona à cena
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # chamado uma vez para cada membro com pontos
        win.play(FadeIn(v), run_time=0.9)   # quadrados com contornos grossos aparecem com fade in
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # dois círculos
        self.add(g)   # adiciona à cena
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # funciona para os círculos também
        win.play(FadeIn(g), run_time=0.9)   # círculos com contornos grossos vermelhos aparecem com fade in
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: uma fileira de três quadrados recebe contornos mais grossos de uma só vez com `apply_to_family(lambda m: m.set_stroke(width=6))`; os dois círculos abaixo também recebem contornos grossos vermelhos a partir de uma única linha. O callback é **enviado apenas aos membros com pontos** (os próprios contêineres não o recebem), equivalente ao laço escrito à mão `for m in v.family_members_with_points(): f(m)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> Nota: o callback recebe **cada membro da família que tenha pontos** — incluindo ele mesmo (quando tem pontos). Ele não retorna um novo objeto; modifica o estado no lugar.
>
> Para "mudanças em lote a cada quadro", use um updater.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | número de segmentos em que cortar (apenas `get_pieces`) |
| `alpha` | `float` | — | proporção do caminho 0~1 (apenas `point_from_proportion`) |
| `point` | ponto | — | o ponto alvo a ser invertido de volta para uma proporção (apenas `proportion_from_point`) |

> **Retorna**: `get_start` / `get_end` retornam o **primeiro / último vértice**; `point_from_proportion` / `proportion_from_point` são os pontos de entrada gerais para "obter um ponto ao longo de uma curva", e a **classe base levanta `NotImplementedError`**, com `Line` / `Arc` / `VMobject` e afins implementando-os; `get_pieces(n)` corta o objeto em um grupo de n segmentos. Os primeiros métodos sem argumento retornam `np.ndarray` / `tuple`.

#### Exemplo: obter pontos ao longo de uma linha e cortar segmentos

Os primeiros e últimos vértices da linha, um ponto vermelho em 25%, `get_pieces(4)` cortado em quatro segmentos com cores em gradiente; no círculo, obtém-se o ponto de 25% e inverte-se de volta para uma proporção com `proportion_from_point` (`0.25`).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # um segmento de reta
        self.add(line)   # adiciona à cena
        print("get_start =", line.get_start().round(2))   # primeiro vértice
        print("get_end =", line.get_end().round(2))   # último vértice
        p = line.point_from_proportion(0.25)   # 25% ao longo do caminho
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # marca com um ponto
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # corta em 4 segmentos
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # adiciona à cena
        win.play(FadeIn(pieces), run_time=1.0)   # os quatro segmentos em gradiente aparecem
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # círculo: obter um ponto em uma curva é mais intuitivo
        self.add(c)   # adiciona à cena
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # inverte de volta para uma proporção
        win.play(FadeIn(c), run_time=0.9)   # o círculo aparece com fade in
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: `get_start` / `get_end` da linha amarela imprimem as coordenadas do primeiro e do último vértice; `point_from_proportion(0.25)` obtém o ponto a 25% ao longo do caminho e o marca com um ponto vermelho (um quarto do caminho a partir da esquerda da linha); `get_pieces(4)` corta a linha em quatro segmentos, colore-os com um gradiente e os faz aparecer com fade in — os quatro segmentos têm cores todas diferentes.

O círculo no canto inferior direito demonstra como obter um ponto em uma curva e **invertê-lo**: `point_from_proportion(0.25)` obtém um ponto e `proportion_from_point(q)` calcula de volta a proporção `0.25` exatamente.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> Nota: `get_start` / `get_end` levantam erro em objetos sem pontos (um `Group` vazio); verifique `has_points()` primeiro.
>
> `point_from_proportion` obtém o ponto por **comprimento de arco acumulado**, o que corresponde à intuição para caminhos uniformes como `Line` / `Arc` / `Circle`; `proportion_from_point` exige que o ponto **esteja realmente sobre o caminho** (em um `Circle` ele retorna 0.25 conforme medido, mas mesmo ligeiramente fora ele levanta `ValueError: does not lie on this curve`).

### mobject/utils.py — fábricas de classe base do renderizador — sem visual

```python
def get_mobject_class() -> type           # the current renderer's Mobject base class
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| (sem parâmetros) | — | — | retorna a classe base correspondente para o renderizador atual |

**Por que não há vídeo**: essas três funções retornam **objetos de classe** (`Mobject` / `VMobject` / `PMobject`) e não produzem imagem por si mesmas; servem apenas para impressão. Elas existem para o código do próprio Manim e para autores de plugins, e **scripts de animação comuns nem precisam nem devem chamá-las**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

Veja também: [Medição](03-Medição-lendo-tamanhos-e-posições.md) | [Moldura da Tela e Faixas](11-Quadros-de-tela-e-o-banner-da-marca.md)
