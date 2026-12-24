# Revelando submobjects um a um: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

Esta seção cobre as três classes classificadas em “revelar submobjects um a um”; todas atuam em cada submobject de um contêiner:

- `ShowIncreasingSubsets`: surge um após o outro, e os anteriores permanecem.
- `ShowSubmobjectsOneByOne`: mostra apenas um de cada vez.
- `SpiralIn`: entra voando ao longo de uma trajetória em espiral.

## Parâmetros

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

Herda `ShowIncreasingSubsets(Animation)`. Ele revela submobjects **um após o outro no ritmo, e os já revelados permanecem na tela** (a opacidade salta de 0 para 1, então ele “surge” em vez de aparecer gradualmente).

**Nota**: na construção, ele define imediatamente todos os submobjects como `set_opacity(0)`, então ou faça `self.add(group)` primeiro e depois construa-o, ou garanta que ele só entre na cena no momento do `play`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(obrigatório) | o contêiner revelado um a um (`VGroup`, etc.) |
| `suspend_mobject_updating` | `bool` | `False` | **não recomendado alterar**: por padrão o updater não é suspenso (a opacidade é controlada externamente) |
| `int_func` | `Callable` | `np.floor` | a função que arredonda o progresso contínuo para um “número revelado”. **aceita** `np.floor`/`np.ceil`/um callable personalizado |
| `reverse_rate_function` | `bool` | `False` | `True` recolhe em ordem inversa (de todos revelados até desaparecerem um a um) |
| rest | — | — | parâmetros comuns de `Animation` (`lag_ratio` é substituído por `int_func` nesta classe) |

> **Retorna**: uma instância de `ShowIncreasingSubsets`.

#### Exemplo: quatro formas surgem no ritmo, as anteriores permanecem

Uma fileira de quatro formas é adicionada à cena com `self.add` primeiro; depois, os cinco parâmetros são nomeados um a um — `int_func=np.floor` arredonda o progresso para um “número revelado”, e as formas surgem uma após a outra e todas permanecem na tela.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura em duas linhas
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # as quatro formas reveladas uma a uma
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(g1)   # os submobjects recebem set_opacity(0) na construção, então adicione à cena primeiro
        win.play(
            ShowIncreasingSubsets(                  # parâmetro "group"
                g1,
                suspend_mobject_updating=False,     # parâmetro "suspend_mobject_updating"
                int_func=np.floor,                  # parâmetro "int_func": arredonda o número revelado
                reverse_rate_function=False,        # parâmetro "reverse_rate_function"
                run_time=3.2,                       # parâmetro "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: as quatro formas são organizadas em uma fileira, `self.add(g1)` as coloca na cena primeiro (construir `ShowIncreasingSubsets` já definiu os submobjects como `set_opacity(0)`), depois `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` é executado no ritmo. `int_func=np.floor` arredonda o progresso contínuo para um “número revelado”; as formas surgem uma após a outra e as que surgiram antes permanecem na tela.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> Nota: `ShowIncreasingSubsets` define todos os submobjects como `set_opacity(0)` na construção — a linha `self.add(g1)` no exemplo serve para “adicionar à cena primeiro e depois reproduzir a animação”; pule essa linha e os objetos ficarão invisíveis quando entrarem na tela.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

Herda `ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`. É o oposto de `ShowIncreasingSubsets` — **mostra apenas um** submobject por vez e oculta os anteriores automaticamente (“piscando alternadamente”). Na construção, ele envolve o iterável passado em um `Group`. Esta classe não está na lista de exportação do RTM; ela vem com o ManimCE incluído, importado de `real_time_manim`, e teve reprodução confirmada.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(obrigatório) | um contêiner iterável de submobjects (convertido internamente em um `Group`) |
| `int_func` | `Callable` | `np.ceil` | a função de arredondamento do progresso. **aceita** o mesmo que acima |
| rest | — | — | herda de `ShowIncreasingSubsets` os parâmetros `suspend_mobject_updating=False`, `reverse_rate_function=False` e os parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `ShowSubmobjectsOneByOne`.

#### Exemplo: só um acende por vez, quatro formas piscam alternadamente

O mesmo conjunto de formas é trocado para `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` — `int_func=np.ceil` é exatamente o oposto do anterior; só um acende por vez e os anteriores são ocultados automaticamente. Novamente, adicione com `self.add` primeiro e depois reproduza.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # as quatro formas piscando alternadamente
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(g2)   # definido como 0 na construção, então adicione à cena primeiro
        win.play(
            ShowSubmobjectsOneByOne(                # parâmetro "group"
                g2,
                int_func=np.ceil,                   # parâmetro "int_func": a função de arredondamento
                run_time=3.2,                       # parâmetro "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o mesmo conjunto de formas é trocado para `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`. `int_func=np.ceil` arredonda o progresso para “qual delas deve estar acesa agora”; apenas um submobject acende por vez e os anteriores são ocultados automaticamente, então as quatro formas piscam alternadamente. Ele herda `ShowIncreasingSubsets` e também define os submobjects como 0 na construção, então `self.add(g2)` também é necessário primeiro.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> Nota: `ShowSubmobjectsOneByOne` não está na lista de exportação do RTM; importe-o de `real_time_manim` (veja o bloco de código), e sua reprodução foi confirmada; troque `int_func` por outro callable e a regra de arredondamento muda junto.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

Herda `SpiralIn(Animation)`. **Cada submobject** de `shapes` voa até a posição ao longo de uma **trajetória em espiral** a partir de “uma posição escalada `scale_factor` vezes em relação ao centro de todo o grupo”, aparecendo gradualmente durante a primeira fração `fade_in_fraction` do progresso; bom como uma entrada caprichada para um grupo de formas.

**Atenção**: o construtor **move os submobjects imediatamente** (levando-os para o início da espiral), então não faça `self.add(shapes)` antecipadamente. A demonstração nesta página importa do nível superior de `real_time_manim`, então ela entra na cena como introducer no momento do `play`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(obrigatório) | o contêiner sendo animado; **cada submobject voa separadamente** |
| `scale_factor` | `float` | `8` | quantas vezes a posição inicial é expandida para fora em relação ao centro de todo o grupo. **aceita** qualquer número positivo (maior = voa de mais longe) |
| `fade_in_fraction` | `float` | `0.3` | quanto do progresso é usado para aparecer gradualmente. **aceita** `0`~`1` |
| `introducer` | `bool` | `False` | a versão do próprio RTM **aceita** (passa pelo padrão `False` de `Animation`; passar `True` explicitamente tem efeito) |
| rest | — | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `SpiralIn`.

#### Exemplo: quatro formas voam ao longo de uma trajetória em espiral

Em `samples`, `scale_factor=6` não é o padrão (padrão 8), e `fade_in_fraction=0.3` faz aparecer gradualmente durante os primeiros 30%; este trecho **não** faz `self.add` antecipadamente.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura em duas linhas
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # as quatro formas voando em uma espiral
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        # não adicione antecipadamente: SpiralIn move os submobjects para o início da espiral na construção e entra na cena como introducer
        win.play(
            SpiralIn(g3,                            # parâmetro "shapes"
                     scale_factor=6,                # parâmetro "scale_factor": não padrão (padrão 8)
                     fade_in_fraction=0.3,          # parâmetro "fade_in_fraction"
                     run_time=2.9),                 # parâmetro "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` faz as quatro formas voarem cada uma até a posição ao longo de uma trajetória em espiral a partir de uma posição “expandida 6 vezes em relação ao centro de todo o grupo”, aparecendo gradualmente durante os primeiros 30% do progresso. Note que este trecho não faz `self.add` antecipadamente — `SpiralIn` move os submobjects para o início da espiral na construção, permitindo que ele entre na cena como introducer no momento do `play`.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> Nota: `SpiralIn` é o oposto dos dois primeiros — **não** faça `self.add` antecipadamente (na construção ele move os submobjects para o início da espiral; adicionar antes colocaria essa posição inicial diretamente na tela).

Não demonstrável:

- `introducer`: o `SpiralIn` do próprio RTM **aceita**; `ShowIncreasingSubsets` não tem esse parâmetro, e as duas versões concordam.
- verificação de tipo de mobject: a versão do próprio RTM não faz verificação de tipo.

---

Veja também: [Create e a família de desenho](01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Remoção reversa](02-Remoção-reversa-Uncreate-Unwrite-Add.md) · [Ciclo de vida e parâmetros comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md)
