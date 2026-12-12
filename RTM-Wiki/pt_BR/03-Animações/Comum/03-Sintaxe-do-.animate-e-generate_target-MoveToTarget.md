# Sintaxe do .animate e generate_target() / MoveToTarget

`Mobject.animate` é o açúcar sintático para "alterar uma propriedade e isso animar"; `win.play` / `AnimationGroup` / `Succession` do RTM reconhecem explicitamente um builder `.animate` e o convertem automaticamente, e `MoveToTarget` também é suportado.

## Parâmetros

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # deslocamento
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # encadeamento: vários métodos formam uma animação
win.play(sq.animate(run_time=2).rotate(PI / 2))      # parâmetros de animação vão logo após .animate(...), passados apenas uma vez
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` é uma propriedade que retorna `_AnimationBuilder`: internamente, ele chama `generate_target()` primeiro, registra cada método da cadeia em uma lista, e `win.play` os compõe em **uma** animação.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` (logo após `.animate(...)`) | `Any` | — | **o que pode ser passado**: atributos que podem receber `setattr` no objeto de animação: `run_time`, `rate_func`, `reverse_rate_function`, … **Só pode ser passado uma vez, antes de acessar qualquer método**; escrevê-los depois de um método encadeado ou passá-los duas vezes gera `ValueError`. `lag_ratio=...` não é descartado: ele recebe `setattr` no objeto de animação no momento da construção — com submobjects ele escalona por família e o RTM renderiza normalmente; para uma animação única sem filhos o parâmetro não tem efeito, mas agora gera um `UserWarning` explicitamente em vez de ficar em silêncio |
| chamadas de métodos encadeadas | — | — | por exemplo, `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: não são parâmetros em si; todos são registrados na lista e compostos em uma animação por `win.play` |

> **Retorna**: `_AnimationBuilder`; `win.play(...)` o converte automaticamente em uma animação.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` é açúcar sintático para `generate_target()` + `MoveToTarget`; quando o **estado alvo precisa de computação complexa** (posicionar e alinhar o `target` primeiro, depois executar), use a forma explícita: `c.generate_target()` copia um para `c.target`, altere `c.target` livremente e, por fim, `win.play(MoveToTarget(c))`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que se move em direção ao seu próprio `target`; você deve chamar `generate_target()` primeiro para que ele tenha um `target`. Executar sem essa chamada: a versão do ManimCE gera `ValueError` na construção, e a versão própria do RTM gera `AttributeError: 'NoneType' object has no attribute 'copy'` em `begin()` (o `.target` embutido de `Mobject` é `None`) |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time`, `rate_func`, `lag_ratio`, …), sem parâmetros extras |

> **Retorna**: `generate_target()` não retorna nada (ele anexa a cópia a `mobject.target`); `MoveToTarget(...)` retorna uma instância de animação para entregar a `win.play(...)`.

#### Exemplo: três formas de .animate + generate_target / MoveToTarget

O exemplo demonstra três formas de `.animate`, além do `generate_target()` + `MoveToTarget` explícito:

- o `.animate.shift(...)` encadeado;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (kwargs logo após `.animate(...)`, vários métodos compostos em uma animação);
- o `.animate(rate_func=there_and_back).scale(0.55)`;
- o `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)` explícito.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Passo 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # parâmetro .animate + método encadeado shift
        win.play(Wait(0.2))

        # —— Passo 2: kwargs logo após .animate(...), vários métodos encadeados ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # parâmetro .animate(run_time=…) (só pode ser passado uma vez)
                 .set_color(RED)                                  # método encadeado 1
                 .rotate(PI / 5))                                 # método encadeado 2 (composto em uma animação)
        win.play(Wait(0.2))

        # —— Passo 3: rate_func escrito em .animate(...) ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # parâmetro rate_func (vai e volta)
        win.play(Wait(0.2))

        # —— Passo 4: generate_target() + MoveToTarget explícitos ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # parâmetro generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # parâmetro MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: quatro passos —

- ① `sq.animate.shift(RIGHT * 1.6)`, o mais simples "altere uma propriedade e ela anima";
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, com os parâmetros de animação logo após `.animate(...)` e mais dois métodos encadeados, compostos em uma animação de recoloração + rotação de 1,3 segundo;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, escrevendo a rate function em `.animate(...)`, então a escala vai "para fora e volta";
- ④ `ci.generate_target()` constrói uma cópia alvo para o círculo; após alterar cor/posição/tamanho de `ci.target`, `MoveToTarget(ci, run_time=1.2)` o move para lá de uma vez.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> Nota: o mesmo mobject só pode ter um `.animate` em um único `play`; para vários passos, encadeie-os. `.animate` interpola entre "o conjunto de pontos antes da alteração ↔ o conjunto de pontos depois da alteração", então uma rotação ao longo de um caminho complexo ou pelo caminho mais longo viaja em linha reta em vez de um arco — para essas necessidades use `Rotate`, `MoveAlongPath` ou `ValueTracker + updater`. Quando o estado alvo precisa ser calculado antes de executar, `generate_target()` + `MoveToTarget` é mais intuitivo.

Não demonstrado: `.animate(lag_ratio=...)` — sem vídeo: a conclusão da investigação — o parâmetro não é descartado (ele recebe `setattr` no objeto de animação no momento da construção); com submobjects ele escalona por família e o RTM renderiza normalmente; não tem efeito para uma animação única sem filhos, mas agora gera um `UserWarning` explicitamente em vez de ficar em silêncio; `@override_animate` / `@override_animation` — conectados (`Animation.__new__` consulta o registro de override + fallback de mesmo nome `animation_override_for` entre namespaces, `use_override=False` mantém a classe original, `.animate` passa pelo bloqueio de regressão de `@override_animate`), ainda não demonstrado: precisa de uma subclasse de Mobject personalizada.

---

Veja também: [Ciclo de vida e parâmetros comuns](01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) · [parâmetros de play e wait](02-Parâmetros-de-Scene.play-wait-pause-wait_until.md) · [Create e a família de desenho](../Criação-e-Remoção/01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md)
