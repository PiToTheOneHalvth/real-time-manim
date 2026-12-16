# Animações numéricas: ChangingDecimal / ChangeDecimalToValue

Duas classes de animação que conduzem uma mudança no valor exibido por um `DecimalNumber` — uma obtém seu valor de uma função arbitrária, a outra salta linearmente do valor atual para um valor alvo.

## Parâmetros

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

Altera continuamente o número exibido por um `DecimalNumber` de acordo com a função `f(alpha) -> value` que você fornece (a cada quadro, `set_value(f(rate_func(alpha)))`), de modo que pode realizar qualquer mapeamento tempo-para-valor. Uma entrada que não seja `DecimalNumber` levanta `TypeError`. **Herda** `ChangingDecimal(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | o objeto numérico sendo animado (deve ser um `DecimalNumber`) |
| `number_update_func` | `Callable[[float], float]` | — | recebe o progresso `alpha` e retorna o valor a exibir |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender os updaters (por padrão não é suspenso, então pode coexistir com um `ValueTracker`) |
| `**kwargs` | … | — | parâmetros comuns de `Animation` (`run_time`, `rate_func`, …) |

> **Retorna**: uma instância de `ChangingDecimal`.

Em uma linha:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**Interpola linearmente um `DecimalNumber` do valor atual até um valor alvo** (internamente `lambda a: interpolate(start, target, a)`); este é o idioma mais comum de "contador salta para X". **Herda** `ChangeDecimalToValue(ChangingDecimal)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | o objeto numérico sendo animado |
| `target_number` | `int` | — | o valor alvo; o código-fonte anota `int`, mas na verdade ele passa por `interpolate`, então passar um float funciona igualmente bem |
| `**kwargs` | … | — | o `suspend_mobject_updating=False` de `ChangingDecimal` e parâmetros comuns de `Animation` (por exemplo, `run_time=3`) |

> **Retorna**: uma instância de `ChangeDecimalToValue`.

Em uma linha:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> Dica: para **acompanhar um `ValueTracker`** exibindo um valor a **longo prazo**, um updater é mais apropriado: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — esse é exatamente o terceiro segmento do clipe desta página.
>
> Esta seção do manual cobre apenas as duas classes acima. O RTM também exporta `TextDecimalNumber` (já suportado, `real_time_manim.animations.text`), mas o manual não documenta sua assinatura, então esta página não entra em detalhes sobre ele.

#### Exemplo: ChangingDecimal / ChangeDecimalToValue / acompanhamento com ValueTracker

O clipe da página demonstra ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater nessa ordem, um segmento para cada, com cada parâmetro rotulado na tela.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ no final do arquivo


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   #o título usa apenas ASCII: o fallback de fonte permanece confiável em ambos os motores
        win.play(Write(title), run_time=1.5)

        # —— passo 1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # parâmetro decimal_mob ✓ (deve ser um DecimalNumber)
                lambda a: 5 * a,                      # parâmetro number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # parâmetro suspend_mobject_updating=False ✓ (pode coexistir com um ValueTracker)
                run_time=3.7,                         # parâmetro **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # parâmetro **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— passo 2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # parâmetro decimal_mob ✓
                10,                                   # parâmetro target_number=10 ✓ (o código-fonte anota int; um float funciona igualmente bem)
                run_time=3.7,                         # parâmetro **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # parâmetro **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # parâmetro **kwargs: herdado de ChangingDecimal ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— passo 3: a "dica" da página — use ValueTracker + updater para acompanhamento de longo prazo ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: os três segmentos são "um número mudando".

- Segmento 1: o `DecimalNumber` azul usa `ChangingDecimal` com `lambda a: 5 * a` para subir uniformemente de 0.00 até 5.00 (`rate_func=linear`, 2.4 s).
- Segmento 2: o número vermelho usa `ChangeDecimalToValue` para saltar diretamente do valor atual para 10.00.
- Segmento 3 demonstra o idioma de acompanhamento a longo prazo — um `ValueTracker` é impulsionado de 0 a 7.5 e `num.add_updater(...)` faz o número verde ler seu valor a cada quadro (ao terminar, `clear_updaters()` desfaz a vinculação).

Os dois primeiros segmentos são animações "de disparo único", enquanto o terceiro é uma "vinculação", e essa é a lição mais útil desta página.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> Nota:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` aceitam apenas um `DecimalNumber`; passar outro tipo para elas levanta `TypeError`.
> - Elas são animações **de disparo único**: ao terminarem, o número para no ponto final; não espere que ele continue acompanhando.
> - Para "um número que sempre acompanha alguma grandeza", use o idioma `add_updater` do terceiro segmento, e lembre-se de `clear_updaters()` antes de desfazer a vinculação; caso contrário, operações posteriores como `FadeOut` ainda serão puxadas de volta ao valor antigo pelo updater.

Veja também: [Animações com updater](../Animações-com-Updater/01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md) · [Writing e Unwriting](01-Escrita-e-apagamento-letra-por-letra-AddTextLetterByLetter-e-companhia.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-números-animáveis.md)
