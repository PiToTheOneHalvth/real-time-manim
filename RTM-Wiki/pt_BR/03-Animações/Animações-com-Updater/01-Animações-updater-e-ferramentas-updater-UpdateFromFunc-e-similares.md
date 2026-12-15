# Animações updater e ferramentas updater: UpdateFromFunc e similares

As três classes de animação controlam o estado do objeto durante a reprodução com um callback por quadro.

Elas vêm do próprio `animation/updaters/update.py` do manim — não estão na lista de exportação `vulkan_bind` do RTM, mas os hooks de renderização do RTM assumem como de costume. Renderizado e verificado; os dois motores se alinham quadro a quadro.

Para as 12.1 funções utilitárias updater e os objetos que mudam automaticamente, veja [01b-Funções-utilitárias-de-updater-e-objetos-que-mudam-automaticamente-12.1-changing.py](01b-Funções-utilitárias-de-updater-e-objetos-que-mudam-automaticamente-12.1-changing.py.md).

## Parâmetros

### `UpdateFromFunc` 

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Durante a reprodução, ele **chama `update_function(mobject)` a cada quadro** para controlar o estado do objeto; adequado a "o estado de um objeto depende de outro objeto que está se movendo" (por exemplo, uma linha que sempre conecta dois pontos em movimento).

Seu `rate_func` não é passado para a função; o que ela faz depende da própria função. **Herda** `UpdateFromFunc(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto sendo controlado |
| `update_function` | `Callable[[Mobject], Any]` | — | chamada a cada quadro; o argumento é esse mobject |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender seu próprio updater (**mantenha `False`** para que possa coexistir com esta animação) |
| `**kwargs` | … | — | parâmetros comuns de `Animation` (`run_time` deve ser fornecido explicitamente, caso contrário ele para de chamar após 1 segundo) |

> **Retorna**: uma instância de `UpdateFromFunc`.

Início rápido:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc` 

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Igual ao acima, mas o callback recebe um **argumento de progresso** extra: `update_function(mobject, rate_func(alpha))`. `alpha` avança monotonicamente de 0 a 1, adequado a "interpolar para algum estado conforme o progresso". **Herda** `UpdateFromAlphaFunc(UpdateFromFunc)` — **não tem `__init__` próprio**; apenas sobrescreve como a interpolação é feita.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto sendo controlado |
| `update_function` | `Callable[[Mobject, float], Any]` | — | o segundo argumento é o progresso após `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender o updater integrado |
| `**kwargs` | … | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `UpdateFromAlphaFunc`.

Início rápido:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo` 

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

Durante a reprodução, ele mantém inalterado o **deslocamento relativo no início** entre `mobject` e `tracked_mobject`: quando o último se move, o primeiro o segue. Sem docstring; compilado a partir do código-fonte. **Herda** `MaintainPositionRelativeTo(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o seguidor |
| `tracked_mobject` | `Mobject` | — | o que é seguido |
| `**kwargs` | … | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `MaintainPositionRelativeTo`.

Início rápido:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### Exemplo: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo item a item

O clipe final desta página demonstra um segmento de cada, na ordem UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo, com cada parâmetro rotulado na tela.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ no final do arquivo


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   #title usa apenas ASCII: o fallback de fonte dos dois motores é mais estável
        win.play(Write(title), run_time=1.5)

        # —— Etapa 1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # parâmetros mobject=dot + controla label a cada quadro
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # parâmetro mobject ✓
                lambda l: l.next_to(dot, UP),        # parâmetro update_function ✓ (chamada a cada quadro)
                suspend_mobject_updating=False,      # parâmetro suspend_mobject_updating=False ✓
                run_time=3.7,                        # parâmetro **kwargs: run_time=2.4 ✓ (deve ser fornecido explicitamente)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— Etapa 2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # parâmetro mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # parâmetro update_function ✓ (recebe um argumento de progresso extra)
                suspend_mobject_updating=False,       # parâmetro suspend_mobject_updating=False ✓
                run_time=3.2,                         # parâmetro **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— Etapa 3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # parâmetros mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # parâmetro mobject (o seguidor) ✓
                a,                                   # parâmetro tracked_mobject (o que é seguido) ✓
                run_time=3.4,                        # parâmetro **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: todos os três segmentos são "callbacks por quadro".

- Segmento 1: um ponto vermelho percorre 7 unidades da esquerda para a direita, e `UpdateFromFunc` faz o rótulo "hi" executar novamente `next_to(dot, UP)` a cada quadro, para que ele fique preso ao ponto — o callback recebe apenas o objeto; o que ele faz depende dele.
- Segmento 2: um quadrado verde usa `UpdateFromAlphaFunc` para tornar seu preenchimento vermelho conforme o progresso `a` (`opacity=a` aparece gradualmente de transparente a sólido).
- Segmento 3: um ponto verde se move, e um ponto roxo o segue com `MaintainPositionRelativeTo`, mantendo o deslocamento relativo inicial.

Todos os três callbacks usam `suspend_mobject_updating=False`, coexistindo com os updaters integrados dos objetos.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> Nota:
>
> - O `run_time` de `UpdateFromFunc` **deve ser fornecido explicitamente**. Se você não fizer isso, o padrão interno de 1 segundo para de chamar o callback e seu objeto trava no meio do caminho.
> - Mantenha `suspend_mobject_updating` como `False`. Passar `True` também suspende o updater do próprio objeto, o que quebra o "controle por quadro".
> - O callback de `UpdateFromAlphaFunc` recebe um argumento de progresso extra (já processado por `rate_func`); uma assinatura errada gera erro no primeiro quadro.

Veja também: [Funções utilitárias updater e objetos que mudam automaticamente](01b-Funções-utilitárias-de-updater-e-objetos-que-mudam-automaticamente-12.1-changing.py.md) · [Updaters (métodos de Mobject)](../../02-Mobject/08-Updaters-métodos-em-Mobject.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-números-animáveis.md)
