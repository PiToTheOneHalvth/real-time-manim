# Remoção reversa: Uncreate / Unwrite / Add

Esta seção cobre as classes classificadas em "remoção reversa":

- `Uncreate`: `Create` reproduzido ao contrário.
- `Unwrite`: simula apagar texto à mão.
- `Add`: a versão animada de "colocar na cena" — não apaga nada, mas, como as duas anteriores, controla objetos entrando e saindo da cena por meio de uma animação, e pode ser sequenciado em uma linha do tempo.

## Parâmetros

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

Herda `Uncreate(Create)`. É `Create` reproduzido ao contrário: **apaga ao longo do caminho em ordem reversa** um objeto que já foi desenhado e, por padrão, remove o objeto da cena ao terminar. A diferença em relação a `FadeOut`: é um "redesenho reverso" que expõe o caminho do contorno, enquanto `FadeOut` esmaece a opacidade do conjunto.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | o objeto vetorial a apagar |
| `reverse_rate_function` | `bool` | `True` | reproduzir ao contrário. Desde 2026-10-16 o padrão é a curva `smooth(1-t)` do CE (este parâmetro pode ser passado explicitamente); não é mais um reverso linear |
| `remover` | `bool` | `True` | remove da cena ao terminar; **não recomendado** alterá-lo para `False` (após apagar, permanecer na cena geralmente não é o que você quer) |
| `introducer` | `bool` | `False` | a versão RTM **aceita** este parâmetro (passa pelo padrão `False` de `Animation`; passar `True` explicitamente tem efeito) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | mesmos padrões de `Create` |
| rest | — | — | parâmetros comuns de `Create`/`Animation` (`rate_func=smooth`, etc.) |

> **Retorna**: uma instância de `Uncreate`.

#### Exemplo: desenhe primeiro, depois apague ao contrário ao longo do caminho

Primeiro `Create` desenha um quadrado azul; em seguida, os cinco parâmetros de `Uncreate` são nomeados um a um para reproduzi-lo ao contrário e apagá-lo, removendo-o da cena ao terminar.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de duas linhas com a assinatura de "Uncreate"
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # o quadrado azul a desenhar primeiro e apagar depois
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo aparece com fade de baixo para cima
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # desenha o quadrado primeiro
        win.play(
            Uncreate(sq,                            # parâmetro "mobject"
                     reverse_rate_function=True,    # parâmetro "reverse_rate_function": reproduzir ao contrário
                     remover=True,                  # parâmetro "remover": removido da cena assim que apagado
                     lag_ratio=1.0,                 # parâmetro "lag_ratio"
                     run_time=2.0,                  # parâmetro "run_time"
                     rate_func=smooth),             # parâmetro "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro `Create(sq, run_time=1.0)` desenha o quadrado azul por completo, depois `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` apaga de volta ao longo do mesmo caminho — na tela ele "desaparece contorno por contorno", e o quadrado inteiro sai da cena assim que é apagado. A reprodução reversa vem de `reverse_rate_function=True` (é o padrão; ele é nomeado um a um aqui apenas para deixar isso claro).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

Herda `Unwrite(Write) ← DrawBorderThenFill(Animation)`. Simula apagar texto/formas à mão: a imagem vai **de completa → inexistente** (`_apply_two_phase` calcula `rate_func(1 - sub_alpha)` manualmente).

`reverse` decide apenas **de qual extremidade apagar** — `True` (padrão) apaga o último submobject primeiro, `False` começa pelo primeiro submobject. `run_time` **tem padrão explícito `1.0`** (a versão RTM não usa a escolha "a partir do comprimento" de `Write`), e `lag_ratio` continua sendo escolhido automaticamente como `min(4/length, 0.2)` quando não informado.

O `DrawBorderThenFill.interpolate` herdado **lê `reverse_rate_function`** (ele inverte `alpha` primeiro e depois o entrega ao cálculo reverso acima), então passar `True` inverte a imagem mais uma vez.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | o objeto a apagar |
| `rate_func` | `Callable` | `linear` | **não recomendado alterar**: o apagamento em velocidade constante corresponde melhor à intuição de "apagar à mão" |
| `reverse` | `bool` | `True` | `True`: apaga a partir do último submobject; `False`: a partir do primeiro. Na versão RTM, `reverse` **não arrasta mais `remover` junto** (`remover` está na linha seguinte) |
| `run_time` | `float` | `1.0` | **aceita** qualquer número positivo. A versão RTM **fixa o padrão em `1.0`** e não escolhe a partir do comprimento |
| `lag_ratio` | `float \| None` | `None` (→ automático) | **aceita** `0`~`1`; quando não informado, é `min(4/max(1,length), 0.2)` |
| `remover` | `bool` | `False` | Na versão RTM, é **sempre `False`** por padrão e **não está mais vinculado a `reverse`**. No lado RTM, o progresso do contorno/submobject é definido como 0 para que fique invisível, mas `Unwrite` não tem `clean_up_from_scene` próprio (a classe base é `pass`), então **ele não é desanexado da cena ao terminar** — mesmo passando `remover=True` explicitamente não é possível desanexá-lo, apenas o valor do atributo muda |
| `reverse_rate_function` | `bool` | `False` | medido como **funcional** (o `DrawBorderThenFill.interpolate` herdado inverte `alpha` por ele primeiro e depois o entrega ao cálculo reverso): o padrão `False` = apagar de completo para inexistente; passar `True` inverte mais uma vez, de modo que a imagem volta a "do nada para o completo". A versão RTM usa `False` por padrão, a versão ManimCE usa `True` (os dois padrões são opostos); o `unwrite` finalizado nesta página usa a **versão CE importada no nível superior** (veja a nota de "import" acima), portanto se alinha com o CE quadro a quadro e não implica que os quadros intermediários da versão RTM também correspondam quadro a quadro |
| rest | — | — | parâmetros comuns de `Write`/`DrawBorderThenFill`/`Animation` |

> **Retorna**: uma instância de `Unwrite`.

#### Exemplo: apagamento linear em velocidade constante à mão, reverse=False apagando desde o início

Escreva "Goodbye Manim" primeiro e depois use o `reverse=False` não padrão para apagar à mão desde a primeira letra, com `run_time`/`lag_ratio` substituindo explicitamente os valores automáticos.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de duas linhas com a assinatura de "Unwrite"
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # o texto a escrever primeiro e apagar depois
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # o rótulo aparece com fade de baixo para cima
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # escreve o texto primeiro
        win.play(
            Unwrite(txt,                            # parâmetro "vmobject"
                    rate_func=linear,               # parâmetro "rate_func": apagamento em velocidade constante à mão
                    reverse=False,                  # parâmetro "reverse": não padrão, apaga desde o início
                    run_time=2.3,                   # parâmetro "run_time"
                    lag_ratio=0.2),                 # parâmetro "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro `Write(txt, rate_func=linear, run_time=1.0)` escreve "Goodbye Manim", depois `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` apaga à mão; `reverse=False` é a direção não padrão — apaga a partir do **primeiro** submobject (o padrão `True` apaga a partir do último). A versão RTM **não** o remove da cena automaticamente ao terminar (`remover` é sempre `False`, ele apenas define o progresso como 0), então o texto permanece na tela depois de apagado.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> Nota: o reverso de `Unwrite` é calculado manualmente dentro da classe como `rate_func(1-alpha)`. Embora `reverse_rate_function` não seja um parâmetro do próprio `Unwrite`, a cadeia de herança o lê: o padrão `False` apaga de completo para inexistente, e passar `True` inverte mais uma vez (veja a tabela de parâmetros). Na versão RTM, `run_time` **tem padrão fixo em `1.0`** e não é escolhido a partir do comprimento; `lag_ratio` continua automático quando não informado.
>
> Os `Uncreate` / `Unwrite` / `Create` / `Write` do exemplo nesta página são importados do **nível superior** de `real_time_manim`; a **versão RTM deve usar `from real_time_manim.vulkan_bind import`**, e as duas versões têm vários padrões opostos. O exemplo passa explicitamente `run_time=1.4, lag_ratio=0.2` e `reverse=False`, então a direção da imagem é a mesma.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

Herda `Add(Animation)`. É a versão animada de colocar um ou mais mobjects **instantaneamente na cena**, equivalente a `Scene.add`, mas, por ser uma animação, pode ser combinado por `Succession`/`AnimationGroup` e sequenciado em uma linha do tempo. Vários mobjects são combinados em um único `Group`; o padrão `run_time=0.0` significa "inserção é conclusão", e `run_time>0` transforma isso em "permanecer esse tempo após colocar".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(required) | um ou mais; mais de 1 é encapsulado em um `Group` internamente |
| `run_time` | `float` | `0.0` | por quanto tempo permanecer após ser adicionado (a inserção em si é instantânea). **aceita** `0` ou qualquer número positivo |
| `introducer` | `bool` | `False` | o `Add` do próprio RTM **não fixa** este parâmetro (passa pelo padrão `False` de `Animation`; passar `True` explicitamente tem efeito) |
| rest | — | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `Add`.

#### Exemplo: Add sequenciado em uma linha do tempo Succession, adição instantânea vs. espera de meio segundo

Três pontos em uma caixa amarela entram na cena em dois lotes: o ponto verde com `run_time=0.0` é adicionado instantaneamente e, após 0,4 segundos, os pontos vermelho e azul são encapsulados em um `Group`, adicionados juntos e mantidos por meio segundo — tudo sequenciado em uma única linha do tempo `Succession`.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # a caixa amarela que contém os pontos
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # o primeiro ponto a ser adicionado
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # o segundo ponto a ser adicionado
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # adicionado no mesmo grupo que "dot_b"
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # o rótulo aparece com fade de baixo para cima
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # desenha a caixa amarela
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # parâmetro "run_time=0.0": adicionado instantaneamente
                Wait(0.9),                          # intervalo de 0.9 s
                Add(dot_b, dot_c, run_time=1.0),    # mais de 1 é encapsulado em um Group; run_time=0.5 mantém por meio segundo
            ),
        )
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: depois que a caixa amarela é desenhada, um `Succession` alinha três etapas — `Add(dot_a, run_time=0.0)` traz o ponto verde instantaneamente para a cena (inserção é conclusão), `Wait(0.4)` espera 0,4 segundos, e `Add(dot_b, dot_c, run_time=0.5)` encapsula os pontos vermelho e azul em um `Group`, adiciona-os juntos e mantém por meio segundo. Os três pontos só aparecem quando cada um chega à sua própria etapa, contrastando claramente `run_time=0` (instantâneo) com `run_time>0` (manter após adicionar).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> Nota: dois ou mais mobjects são encapsulados por `Add` em um `Group` e reproduzidos como uma única animação (no exemplo, `dot_b` e `dot_c`).
>
> O exemplo nesta página mantém o estilo de importar `Add` / `Succession` de `real_time_manim.vulkan_bind`. O problema de interoperabilidade anterior — "o `Succession` do manim segurando um `Wait` do RTM gerava `TypeError`, e o `Add` do manim não era registrado na cena" — **foi corrigido** (`window/patches.py`: religação de `prepare_animation` nos módulos de composição/cena + ponte de semântica de `_RtmAnimationAdapter` + reconhecimento do `Add` do manim, teste `tests/test_gap_interop.py`), e importar ambos de `manim` agora também funciona. Reproduzir `win.play(Add(x))` diretamente é equivalente a `self.add(x)`, mas pode receber `run_time`.

---

Veja também: [Create e a família de desenho](01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Revelando subconjuntos](03-Revelando-submobjects-um-a-um-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [A família Fade](../Desvanecimentos/01-A-família-Fade-FadeIn-FadeOut.md)
