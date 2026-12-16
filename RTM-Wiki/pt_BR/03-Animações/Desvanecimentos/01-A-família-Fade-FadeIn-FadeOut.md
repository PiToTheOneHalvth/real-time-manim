# A família Fade: FadeIn / FadeOut

As animações de entrada e desaparecimento mais usadas: `FadeIn` faz fade in de "totalmente transparente + (opcional) deslocamento/escala" até o estado normal, `FadeOut` faz fade out ao contrário e se remove automaticamente da cena; `shift` / `target_position` / `scale` se combinam em um efeito composto de deslocamento, escala e opacidade.

## Parâmetros

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> No código-fonte, `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (implementação própria da RTM, `real_time_manim/animations/fade_in.py`). A linha acima é a **assinatura mesclada realmente utilizável**, igual nas duas versões.

Herda `FadeIn(Animation)`. Os três parâmetros opcionais cuidam, cada um, de uma coisa:

- `shift` decide a direção;
- `target_position` decide a posição inicial;
- `scale` decide o tamanho inicial.

No lado da RTM, `introducer` **não é fixado** (padrão `False`; passar `True` explicitamente tem efeito e é inofensivo).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obrigatório) | um ou mais (mais de 1 é agrupado em um `Group`). Passe pelo menos um: a versão CE lança `ValueError("At least one mobject must be passed.")`, enquanto a versão própria da RTM não dá erro com `mobjects` vazio e simplesmente não tem objeto para animar |
| `shift` | `np.ndarray \| None` | `None` | o vetor de deslocamento ao fazer fade in (entra a partir de `-shift`). **aceita** `UP`/`DOWN`/`LEFT`/`RIGHT`/qualquer vetor; quando é `None` e nenhum `target_position` é dado, é `ORIGIN` (uma mudança pura de opacidade) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | a posição inicial do fade in. **aceita** coordenadas ou um mobject (usa seu **centro** e calcula automaticamente `shift = target_position - mobject.get_center()`) |
| `scale` | `float` | `1` | o fator de escala inicial: faz fade in enquanto escala de `scale` vezes de volta ao tamanho original. **aceita** qualquer número positivo. Desde 2026-10-16 também tem efeito em **VMobjects folha** (`Circle`/`Square`/`Dot`) (antes só funcionava em contêineres com submobjects e as folhas eram silenciosamente ignoradas) |
| `introducer` | `bool` | `False` | **não fixado** no lado da RTM e pode ser passado (padrão `False`) |
| rest | — | — | parâmetros comuns de `Animation` (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). O `FadeIn` próprio da RTM **não é uma subclasse de `Transform`** e não tem os parâmetros `path_arc` / `path_func` (passá-los é absorvido por `**kwargs` e não tem efeito) |

> **Retorna**: uma instância de `FadeIn`.

#### Exemplo: os três estilos de entrada shift / scale / target_position

O quadrado `FadeIn(sq, shift=DOWN, scale=0.5, ...)` cresce de volta ao lugar vindo de baixo, com metade do tamanho, e o círculo `FadeIn(ci, target_position=ORIGIN, ...)` entra deslizando a partir do centro da imagem.

A mesma linha também nomeia, um a um, os parâmetros comuns de `Animation` `run_time` / `lag_ratio` / `name` etc., e coloca os dois `FadeIn` em um único `win.play` para terminarem juntos.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # objeto de demonstração "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # objeto de demonstração "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo faz fade in vindo de baixo
        win.play(
            FadeIn(sq,                               # um dos "*mobjects"
                   shift=DOWN,                       # parâmetro "shift": entra por baixo
                   scale=0.5,                        # parâmetro "scale": cresce de volta ao tamanho cheio a partir da metade
                   run_time=1.8,                     # parâmetro "run_time"
                   lag_ratio=0.0,                    # parâmetro "lag_ratio"
                   name="FadeIn(Square)",            # parâmetro "name"
                   suspend_mobject_updating=True,    # parâmetro "suspend_mobject_updating"
                   reverse_rate_function=False,      # parâmetro "reverse_rate_function"
                   use_override=True),               # parâmetro "use_override"
            FadeIn(ci,                               # o segundo de "*mobjects" (outra instância)
                   target_position=ORIGIN,           # parâmetro "target_position": entra deslizando a partir do centro
                   run_time=1.8),                    # parâmetro "run_time"
            run_time=1.8, rate_func=smooth,          # "rate_func" no nível do play
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o rótulo primeiro expõe a chamada completa, depois os dois objetos fazem fade in separadamente.

- O quadrado "cresce" de volta ao lugar vindo de baixo em metade do tamanho — `shift` dá a direção, `scale` o tamanho inicial.
- O círculo entra deslizando a partir do centro da imagem `ORIGIN` — `target_position` define o ponto inicial.

Dentro dos parênteses, `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` são todos parâmetros comuns de `Animation`; veja [Ciclo de vida e parâmetros comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) para uma explicação linha a linha. Quando o fade in termina, os objetos permanecem inalterados na cena.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> O mesmo que `FadeIn`: o `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` próprio da RTM, com os três parâmetros opcionais herdados da classe pai `_Fade`. A linha acima é a **assinatura mesclada realmente utilizável**, igual nas duas versões.

Herda `FadeOut(Animation)`. O objeto **faz fade out** até desaparecer e é automaticamente removido da cena ao terminar.

`remover=True` é um **valor fixo** na versão própria da RTM: ela chama `super.__init__` primeiro e depois sobrescreve `self.remover = True`, então passar `remover=False` é sobrescrito.

Algo como `shift=UP*2` pode criar um efeito de "afastar-se à deriva", e `target_position=other` pode fazer um objeto desaparecer em direção a outro objeto.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obrigatório) | um ou mais (mais de 1 é agrupado em um `Group`). Passe pelo menos um: a versão CE lança `ValueError`, enquanto a versão própria da RTM não dá erro, mas não tem objeto para animar |
| `shift` | `np.ndarray \| None` | `None` | o vetor de deslocamento ao fazer fade out (desliza para fora nessa direção). **aceita** o mesmo que `FadeIn`; quando é `None` e nenhum `target_position` é dado, é `ORIGIN` (fade out no lugar) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | a posição final do fade out. **aceita** coordenadas ou um mobject (usa o centro e calcula `shift` automaticamente) |
| `scale` | `float` | `1` | o fator de escala final: encolhe até `scale` vezes durante o fade out. **aceita** qualquer número positivo. Desde 2026-10-16 também tem efeito em **VMobjects folha** (o mesmo que `FadeIn`) |
| rest | — | — | o mesmo que `FadeIn`: parâmetros comuns de `Animation` (`introducer` tem padrão `False` e pode ser passado, `remover` é **fixado em `True`**). A versão própria da RTM tem um método interno adicional `_park_opacity(mob, value)` (ele estaciona a opacidade da animação no nó que a travessia de pintura visita, então apenas subclasses com wrappers destacados precisam sobrescrevê-lo), um parâmetro não público |

> **Retorna**: uma instância de `FadeOut`.

#### Exemplo: deriva com shift / encolhimento com scale / desaparecimento com target_position

O quadrado e o círculo deixados pelo segmento anterior são primeiro colocados estaticamente na cena e depois demonstrados com dois `FadeOut`:

- `FadeOut(sq, shift=UP, ...)` faz o quadrado derivar para cima;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` faz o círculo encolher para 30% enquanto desaparece em direção ao centro.

O rótulo de troca também é alterado para um novo com um `FadeOut`.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # o rótulo de assinatura deixado pelo segmento anterior
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # o objeto "sq" que fará fade out
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # o objeto "ci" que fará fade out
        self.add(lab1, sq, ci)   # coloca os objetos de demonstração estaticamente na cena primeiro (o astro deste exemplo é o "FadeOut")
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # o rótulo de troca (no mesmo espaço que lab1)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # o rótulo antigo faz fade out e o novo entra no lugar
        win.play(
            FadeOut(sq,                              # um dos "*mobjects"
                    shift=UP,                        # parâmetro "shift": deriva para fora para cima
                    run_time=1.7,                    # parâmetro "run_time"
                    lag_ratio=0.0),                  # parâmetro "lag_ratio"
            FadeOut(ci,                              # o segundo de "*mobjects"
                    scale=0.3,                       # parâmetro "scale": encolhe para 0,3 vezes durante o fade out
                    target_position=ORIGIN,          # parâmetro "target_position": desaparece em direção ao centro
                    run_time=1.7,                    # parâmetro "run_time"
                    name="FadeOut(Circle)"),         # parâmetro "name"
            run_time=1.7, rate_func=linear,          # "rate_func" no nível do play
        )
        win.play(FadeOut(l3), run_time=0.9)   # o rótulo também faz fade out
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: o "resultado" do segmento anterior é colocado diretamente na cena com `self.add` (o astro deste segmento é o fade out, então não há necessidade de encenar a entrada novamente), e um `FadeOut(lab1)` no início troca o rótulo antigo por um novo.

Em seguida, o quadrado com `shift=UP` deriva para cima, e o círculo com `scale=0.3` encolhe para 30% e com `target_position=ORIGIN` desaparece em direção ao centro.

Quando `FadeOut` termina, ele remove automaticamente o objeto da cena (`remover=True`), então, depois que o rótulo faz fade out no final, a imagem se encerra de forma limpa.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### "Troca de página" no estilo do manual: `AnimationGroup` um para um

O idioma clássico de troca de página do manual: um `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` tira o objeto antigo para cima enquanto os novos entram por baixo ao mesmo tempo (veja [AnimationGroup e razões de lag](../Composição/01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap.md) para os parâmetros próprios do `AnimationGroup` e mais usos).

O `AnimationGroup` importado do nível superior de `real_time_manim` funciona normalmente sob a RTM, e o exemplo o utiliza. A **versão própria** da RTM anteriormente fazia essa combinação "sair como de costume, mas a entrada faltava"; isso foi corrigido em 2026-10-16 e ambas as versões agora funcionam (veja a nota abaixo).

#### Exemplo: um sai, outro entra

Um quadrado vermelho é desenhado primeiro com `Create`, depois um `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` o troca por um "círculo amarelo + triângulo verde".

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura da combinação
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # o quadrado vermelho "x" a ser trocado
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # objeto de entrada um: empilhado na posição original de "x"
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # objeto de entrada dois
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # o rótulo faz fade in vindo de baixo
        win.play(Create(x), run_time=1.3)   # desenha primeiro o quadrado a ser trocado
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # saída: deriva para fora para cima
                FadeIn(ya, yb, shift=UP),            # entrada: os novos objetos fazem fade in vindos de baixo
                lag_ratio=0.0,                       # parâmetro "lag_ratio": surgem e somem juntos
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: `AnimationGroup` coloca a "saída" e a "entrada" no mesmo `win.play`, e `lag_ratio=0.0` faz as duas metades surgirem e sumirem juntas — no vídeo, enquanto o quadrado vermelho se afasta para cima, o círculo amarelo e o triângulo verde fazem fade in vindos de baixo na posição original de "x", visualmente como um cartão antigo sendo substituído por cartões novos.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> Nota:
>
> - `introducer`/`remover` de `FadeIn`/`FadeOut` **na versão CE** são valores fixos do construtor, então não os passe explicitamente (isso gera um `TypeError`); a versão própria da RTM aceita `FadeIn(introducer=...)`.
> - `FadeTransform` / `FadeTransformPieces` pertencem ao capítulo de "transformações" e não estão nesta página.

Não demonstrável:

- `introducer`: o `FadeIn` próprio da RTM **não o fixa** e ele pode ser passado (padrão `False`); apenas a versão CE o fixa em `True` e passá-lo gera um `TypeError`; não há diferença visual entre as duas versões. O `remover` de `FadeOut` é fixado em `True` dos dois lados, sem diferença.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: o `FadeIn`/`FadeOut` próprio da RTM não são subclasses de `Transform` e não têm nenhum desses parâmetros (passá-los é absorvido e não visível em um fade in/out puro).
- `*mobjects` vazio: a versão CE lança `ValueError`, a versão própria da RTM não dá erro, e nenhuma das duas tem imagem visível.

---

Veja também: [Ciclo de vida e parâmetros comuns](../Comum/01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) · [Create e a família de desenho](../Criação-e-Remoção/01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Remoção reversa](../Criação-e-Remoção/02-Remoção-reversa-Uncreate-Unwrite-Add.md)
