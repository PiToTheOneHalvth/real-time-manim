# Create e a família do desenho: Create / Write / DrawBorderThenFill / ShowPartial

Esta seção cobre as classes arquivadas em "desenhe traço por traço": todas percorrem o caminho vetorial e trazem um objeto à existência a partir do nada.

- `Create`: a animação de desenho mais padrão.
- `Write`: a animação de entrada mais usada.
- `DrawBorderThenFill`: boa para formas que têm preenchimento.
- `ShowPartial`: a classe base abstrata compartilhada por elas.

## Parâmetros

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

Herda de `Create(Animation)` (implementação própria do RTM, `real_time_manim/animations/create.py`; **não** é subclasse de `ShowPartial`). Ela desenha gradualmente **do início ao fim** ao longo do caminho vetorial — a animação de "desenho" mais padrão. A versão do RTM **não faz verificação de tipo**; o `lag_ratio=1.0` padrão faz com que múltiplos subcontornos terminem **um após o outro**.

> **Atualização de 2026-10-17 · import**: a assinatura desta página descreve o `Create` **próprio do RTM**, que deve ser importado com `from real_time_manim.vulkan_bind import Create` (ou `real_time_manim.animations`).
>
> O código de exemplo importa do **nível superior** de `real_time_manim`, então obtém a **versão embutida do ManimCE 0.21**:
>
> - `Create(ShowPartial)`
> - `introducer` é fixado em `True`
> - objetos não vetoriais levantam `TypeError`
>
> As duas versões compartilham o mesmo nome, os mesmos parâmetros e o mesmo uso; os exemplos não dependem dessa diferença.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obrigatório) | o objeto a desenhar. **aceita** qualquer `VMobject`: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; a versão própria do RTM não faz verificação de tipo, então um `Mobject` simples também constrói (a imagem ainda avança traço por traço) |
| `run_time` | `float` | `1.0` | segundos necessários para terminar o desenho; **aceita** qualquer número positivo |
| `lag_ratio` | `float` | `1.0` | proporção de defasagem dos subcontornos; **aceita** `0`~`1`, `1.0` = desenha um após o outro, `0` = todos os contornos crescem ao mesmo tempo |
| `introducer` | `bool` | `False` | adiciona o objeto à cena antes de executar. O `Create` próprio do RTM **não fixa** este parâmetro (ele segue o padrão `False` de `Animation`; passar `True` explicitamente tem efeito). O exemplo passa `True` explicitamente, então ambas as versões são equivalentes |
| rest | — | — | herda `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` de `Animation` (veja [Ciclo de vida e parâmetros comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md)) |

> **Retorna**: uma instância de `Create`.

#### Exemplo: todos os parâmetros comuns, letras desenhadas uma após a outra por lag_ratio

Um único Text recebe o conjunto completo de parâmetros comuns de `Animation`: `lag_ratio=0.3` faz as letras se defasarem e aparecerem uma após a outra, e os demais são nomeados um a um.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de duas linhas da assinatura de "Create"
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # as letras desenhadas traço por traço
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo surge de baixo
        win.play(
            Create(obj1,                               # parâmetro "mobject"
                   lag_ratio=0.3,                      # parâmetro "lag_ratio": as letras são desenhadas uma após a outra
                   introducer=True,                    # parâmetro "introducer"
                   run_time=2.1,                       # parâmetro "run_time"
                   rate_func=smooth,                   # parâmetro "rate_func"
                   remover=False,                      # parâmetro "remover": mantido após o desenho
                   name="Create(Text)",                # parâmetro "name"
                   suspend_mobject_updating=True,      # parâmetro "suspend_mobject_updating"
                   reverse_rate_function=False,        # parâmetro "reverse_rate_function"
                   use_override=True),                 # parâmetro "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele passa de uma só vez todo o conjunto de parâmetros comuns de `Animation` para `Create`; observe especialmente `lag_ratio=0.3`.

- `lag_ratio=0.3`: cada letra do Text é desenhada com 30% de defasagem em sequência (o padrão `1.0` é uma após a outra, e `0` faz todos os contornos crescerem ao mesmo tempo).
- `rate_func=smooth`: o término tem suavização.
- `remover=False`: as letras permanecem na tela depois de desenhadas.
- `introducer=True`: não é preciso adicionar o objeto à cena manualmente antes de executar.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

Herda de `Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`. Simula "escrita à mão / desenho à mão": primeiro contorna o contorno, depois preenche, aparecendo traço por traço — a animação de entrada mais usada; `Text`, `Tex`, `MathTex` e qualquer `VMobject` funcionam.

A taxa padrão é `linear`. `run_time` e `lag_ratio` têm ambos padrão `None` e são escolhidos automaticamente a partir da complexidade do objeto (`run_time=1` quando `length < 15`, caso contrário `2`; `lag_ratio = min(4/length, 0.2)`); passe-os explicitamente e seus valores prevalecem. `reverse=True` transforma em "escrita ao contrário" e define automaticamente `remover=True`, `introducer=False`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(obrigatório) | o objeto a escrever |
| `rate_func` | `Callable` | `linear` | **não recomendado alterar**: a velocidade constante é o que corresponde à intuição de escrita à mão |
| `reverse` | `bool` | `False` | `True` escreve na ordem inversa e assume `remover=True` por padrão (removido ao terminar de escrever) |
| `run_time` | `float \| None` | `None` | **aceita** qualquer número positivo; se não for passado, é escolhido a partir do comprimento como `1` ou `2` |
| `lag_ratio` | `float \| None` | `None` | **aceita** `0`~`1`; se não for passado, é `min(4/max(1,length), 0.2)` |
| rest | — | — | parâmetros comuns de `Animation` + `stroke_width=2`/`stroke_color=None` de `DrawBorderThenFill` |

> **Retorna**: uma instância de `Write`.

#### Exemplo: escrita à mão linear em velocidade constante substituindo o run_time / lag_ratio automáticos

"Hello Manim" é escrito com `Write`, com `run_time=1.5` / `lag_ratio=0.2` substituindo o padrão baseado no comprimento.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de duas linhas da assinatura de "Write"
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # o texto sendo escrito
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # o rótulo surge de baixo
        win.play(
            Write(obj2,                                # parâmetro "vmobject"
                  rate_func=linear,                    # parâmetro "rate_func": escrita à mão em velocidade constante
                  reverse=False,                       # parâmetro "reverse": escreve na ordem direta
                  run_time=2.4,                        # parâmetro "run_time": substitui o valor automático
                  lag_ratio=0.2,                       # parâmetro "lag_ratio": substitui o valor automático
                  stroke_width=2,                      # parâmetro "stroke_width"
                  stroke_color=None),                  # parâmetro "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` contorna primeiro o contorno, depois preenche, escrevendo "Hello Manim" traço por traço. Apenas a velocidade constante de `linear` parece escrita à mão; passar `run_time` / `lag_ratio` explicitamente substitui a lógica padrão baseada no comprimento (veja a nota).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> Nota: quando `run_time` / `lag_ratio` não são passados, `Write` os escolhe a partir da contagem de letras (`length<15` → `run_time=1`, caso contrário `2`; `lag_ratio=min(4/max(1,length), 0.2)`) — passe-os explicitamente para controlar com precisão; o exemplo faz exatamente isso.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

Herda de `DrawBorderThenFill(Animation)` (implementação própria do RTM). É uma **animação em dois estágios que desenha o contorno primeiro e depois mostra o preenchimento**, e também é a classe pai direta de `Write`; mas não tem lógica própria de `lag_ratio` automático nem subdivide traço por traço, então é adequada para fazer uma "forma com preenchimento" aparecer por inteiro. A versão própria do RTM **não faz verificação de tipo**.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obrigatório) | o objeto vetorial animado; a versão própria do RTM não faz verificação de tipo |
| `run_time` | `float` | `2` | duração total (compartilhada pelos dois estágios). **aceita** qualquer número positivo |
| `rate_func` | `Callable` | `double_smooth` | cada um dos dois estágios recebe uma passada de suavização, dando a sensação de "pausa, depois preenche"; **não recomendado alterar** |
| `stroke_width` | `float` | `2` | largura do contorno no primeiro estágio. **aceita** qualquer número positivo |
| `stroke_color` | `str \| None` | `None` | cor do contorno; quando `None`, usa a cor de contorno do próprio objeto (ou a cor de preenchimento se não houver contorno) |
| `introducer` | `bool` | `True` | adiciona à cena antes de executar (a versão própria do RTM torna isso um parâmetro explícito, padrão `True`, e `False` pode ser passado) |
| rest | — | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `DrawBorderThenFill`.

#### Exemplo: contorno azul com stroke_width=6 + preenchimento gaguejante com double_smooth

Um quadrado laranja sólido passa pelos dois estágios: primeiro um contorno espesso é traçado com `stroke_width=6`, `stroke_color=BLUE`, depois ele pausa antes de preencher de laranja.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de três linhas da assinatura
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # o quadrado laranja preenchido
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # o rótulo surge de baixo
        win.play(
            DrawBorderThenFill(                        # parâmetro "vmobject"
                obj3,
                run_time=2.9,                          # parâmetro "run_time"
                rate_func=double_smooth,               # parâmetro "rate_func": uma passada de suavização por estágio
                stroke_width=6,                        # parâmetro "stroke_width": um contorno mais espesso
                stroke_color=BLUE,                     # parâmetro "stroke_color": um contorno azul
                introducer=True),                      # parâmetro "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: dois estágios — `DrawBorderThenFill` primeiro contorna o quadrado com uma linha azul de `stroke_width=6` (`stroke_color=BLUE`), `double_smooth` faz com que haja uma pausa entre os dois estágios, e então o preenchimento laranja entra. Diferente de `Write`, ele não subdivide traço por traço; o contorno inteiro aparece de uma só vez.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (classe base abstrata, não recomendado usar diretamente)

```python
ShowPartial(mobject, **kwargs)
```

Herda de `ShowPartial(Animation)` (**esta é uma classe do ManimCE**: `ShowPartial` não está na lista de exportação das 39 animações próprias do RTM, então ela vem do ManimCE embutido importado do nível superior de `real_time_manim`).

É uma **classe base abstrata** e, no CE, é a classe pai das animações que "mostram apenas uma parte do traço a cada quadro" (`Create`, `ShowPassingFlash`). Na construção ela verifica se o objeto tem um método `pointwise_become_partial` e levanta `TypeError` se não tiver.

Instanciá-la diretamente reporta `NotImplementedError("Please use Create or ShowPassingFlash")` ao executar, então **os usuários não devem usá-la diretamente**; ela está listada aqui apenas para explicar a cadeia de herança do lado do CE.

O `Create` / `ShowPassingFlash` **próprios** do RTM **não** são subclasses dela (cada um herda `Animation` diretamente). No RTM ela de fato pode ser executada passando-a diretamente: `real_time_manim/compat.py` corrige `_get_bounds`, renderizando com limites no estilo de Create.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(obrigatório) | o objeto animado |
| rest | — | — | parâmetros comuns de `Animation` (esta classe não tem parâmetros extras) |

> **Retorna**: uma instância de `ShowPartial` (**não a execute diretamente**, use `Create` / `ShowPassingFlash`).

#### Exemplo: a classe base abstrata executada diretamente, um círculo desenhado ao longo do seu caminho

`ShowPartial(obj4, run_time=1.3, introducer=True)` é construída e executada uma vez para ver o efeito de "desenhar uma parte" que ela compartilha com `Create` (executável no RTM graças ao patch de compatibilidade).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # o círculo desenhado quadro a quadro
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # o rótulo surge de baixo
        win.play(
            ShowPartial(obj4,                          # parâmetro "mobject"
                        run_time=2.1,                  # parâmetro "run_time"
                        introducer=True),              # parâmetro "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pausa 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: a classe base abstrata `ShowPartial(obj4, run_time=1.3)` é executada diretamente — um círculo verde é desenhado ao longo do seu caminho, do ponto inicial ao ponto final, a mesma família de `Create`; seu valor é ser a classe pai de `Create` / `ShowPassingFlash`, então o código normal não deve usá-la diretamente.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

Veja também: [Ciclo de vida e parâmetros comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) · [Remoção inversa](02-Remoção-reversa-Uncreate-Unwrite-Add.md) · [Revelando subconjuntos](03-Revelando-submobjects-um-a-um-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
