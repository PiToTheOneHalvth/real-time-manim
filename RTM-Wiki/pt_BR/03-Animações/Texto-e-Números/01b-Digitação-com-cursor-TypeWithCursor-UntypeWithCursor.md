# Digitação com cursor: TypeWithCursor / UntypeWithCursor

O efeito de máquina de escrever em que um mobject de cursor acompanha o final à medida que cada caractere é digitado, e sua versão em reprodução reversa.

## Parâmetros

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

Digita caractere por caractere enquanto **um cursor acompanha o final**, movendo-se para a direita conforme os caracteres são digitados (`buff` controla a distância); ao terminar, você pode escolher deixar ou ocultar o cursor. Frequentemente combinado com `Blink` para um efeito de entrada completo (veja [01-Indicate-e-Flash-Indicate-Flash-Blink](../Ênfase-e-Destaques/01-Indicate-e-Flash-Indicate-Flash-Blink.md)).

**Herda** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. Com `run_time=None` ele é calculado automaticamente como `time_per_char × number of characters` (o 0,14×9=1,26 s nos comentários do exemplo é exatamente isso).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `Text` | — | o texto que está sendo digitado |
| `cursor` | `Mobject` | — (obrigatório, sem padrão) | o cursor (por exemplo, um retângulo fino / underscore); ele é reposicionado temporariamente durante a animação |
| `buff` | `float` | `0.1` | a distância entre o cursor e o último caractere |
| `keep_cursor_y` | `bool` | `True` | `True` mantém o y do cursor no centro do texto inteiro; caso contrário, ele acompanha o centro do caractere atual |
| `leave_cursor_on` | `bool` | `True` | se o cursor é mantido após o fim da animação (`False` o oculta) |
| `time_per_char` | `float` | `0.1` | o intervalo por caractere (também determina a duração automática quando `run_time=None`) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | passá-lo explicitamente substitui o valor automático |
| `rate_func` | `Callable` | `smooth` (`Animation` padrão) | a versão própria do RTM **não** tem o padrão `linear` do `AddTextLetterByLetter` do CE |
| `reverse_rate_function` | `bool` | `False` | reverso (encaminhado para `Animation` via `**kwargs`, **não é um parâmetro explícito**) |
| `introducer` | `bool` | `False` (`Animation` padrão) | a versão própria do RTM **não o fixa** (passa pelo padrão `False` de `Animation` e pode receber `True` explicitamente, como o exemplo faz) |
| `**kwargs` | — | — | parâmetros comuns de `Animation` (`suspend_mobject_updating`, …). A versão do RTM não tem os padrões `int_func` / `suspend_mobject_updating=False` do `AddTextLetterByLetter` do CE |

> **Retorna**: uma instância de `TypeWithCursor`.

Em uma linha:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

**Digitação reversa** com um cursor (os caracteres desaparecem do final um a um, com o cursor acompanhando), removido da cena ao terminar — para o plano em que "esta entrada é apagada". **Herda** `UntypeWithCursor(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `Text` | — | o texto que está sendo apagado caractere por caractere |
| `cursor` | `VMobject` | — (**obrigatório, sem padrão**) | na versão própria do RTM, `cursor` é o **segundo parâmetro posicional obrigatório**, sem padrão `None` |
| `buff` | `float` | `0.1` | a distância entre o cursor e o último caractere |
| `keep_cursor_y` | `bool` | `True` | trava o y do cursor |
| `leave_cursor_on` | `bool` | `True` | se o cursor é mantido ao terminar |
| `time_per_char` | `float` | `0.1` | o intervalo por caractere |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | passá-lo explicitamente substitui o valor automático |
| `reverse_rate_function` / `remover` | — | — | a versão própria do RTM **não tem nenhum desses parâmetros** (nem `introducer`); a direção reversa é codificada diretamente na classe (`index = n - floor(alpha*n)`), então `remover`/`introducer` só podem ser passados via `**kwargs` para `Animation`, e `clean_up_from_scene` é o `pass` da classe base, de modo que ele na verdade não remove nada da cena ao terminar. Apenas a versão do ManimCE tem esses dois parâmetros explícitos |
| `**kwargs` | — | — | parâmetros comuns de `Animation` (`rate_func`, etc.) |

> **Retorna**: uma instância de `UntypeWithCursor`.

Em uma linha:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### Exemplo: TypeWithCursor / UntypeWithCursor demonstrados item por item

O clipe da página demonstra TypeWithCursor (incluindo o cursor piscando duas vezes após terminar) → UntypeWithCursor nessa ordem, um segmento cada, com cada parâmetro rotulado na tela.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ no final do arquivo


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   # o título usa apenas ASCII: o fallback de fonte permanece confiável em ambos os motores
        win.play(Write(title), run_time=1.5)

        # —— etapa 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                             leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # cor do cursor: definida quando o cursor é criado
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # parâmetro text ✓
                cur01,                                # parâmetro cursor ✓ (um cursor retangular fino, RED)
                buff=0.12,                            # parâmetro buff=0.12 ✓ (padrão 0.1: a distância entre o cursor e o último caractere)
                keep_cursor_y=True,                   # parâmetro keep_cursor_y=True ✓ (y travado no centro do texto inteiro)
                leave_cursor_on=True,                 # parâmetro leave_cursor_on=True ✓ (o cursor permanece ao terminar)
                time_per_char=0.14,                   # parâmetro time_per_char=0.14 ✓ (padrão 0.1)
                reverse_rate_function=False,          # parâmetro reverse_rate_function=False ✓
                introducer=True,                      # parâmetro introducer=True ✓ (adicionado à cena antes da reprodução)
            ),
            Wait(2.5),                                # um pouco mais longo que o run_time automático (=0.14*9=1.26s) para que o último quadro atinja alpha 1
        )
        win.play(                                     # exemplo da página: pisca o cursor duas vezes após a digitação
            Blink(
                cur01,                                # parâmetro mobject ✓
                time_on=0.3,                          # parâmetro time_on=0.3 ✓
                time_off=0.3,                         # parâmetro time_off=0.3 ✓
                blinks=2,                             # parâmetro blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— etapa 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                               introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # parâmetro introducer=False → adicionado à cena manualmente antes
        win.play(
            UntypeWithCursor(
                txt02,                                # parâmetro text ✓
                cur02,                                # parâmetro cursor ✓
                buff=0.12,                            # parâmetro buff ✓ (herdado de TypeWithCursor)
                keep_cursor_y=True,                   # parâmetro keep_cursor_y ✓
                leave_cursor_on=True,                 # parâmetro leave_cursor_on ✓
                time_per_char=0.14,                   # parâmetro time_per_char=0.14 ✓
                reverse_rate_function=True,           # parâmetro reverse_rate_function=True ✓ (ao contrário do False do pai)
                introducer=False,                     # parâmetro introducer=False ✓ (ao contrário do True do pai)
                remover=True,                         # parâmetro remover=True ✓ (removido da cena ao terminar)
            ),
            Wait(2.5),                                # como acima: estica a duração para que o último quadro atinja alpha 1
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: dois segmentos, um digitando para frente e outro apagando em reverso.

- O primeiro segmento é uma máquina de escrever: um cursor retangular fino vermelho é preso ao início de "Inserting"; `TypeWithCursor` o digita caractere por caractere com `time_per_char=0.14` enquanto o cursor se move para a direita logo atrás (`buff=0.12` deixa uma folga); quando a digitação termina o cursor permanece (`leave_cursor_on=True`) e `Blink` o faz piscar duas vezes; `Wait(1.6)` estica esta batida além da duração automática (0,14×9=1,26 s) para que o último quadro atinja o progresso 1.
- O segundo segmento é reproduzido em reverso: "Deleting" e o cursor são primeiro adicionados à cena com `self.add` (`introducer=False`); `UntypeWithCursor` apaga os caracteres do final um a um enquanto o cursor é puxado de volta junto com eles, e todo o texto é removido da cena ao terminar.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> Nota:
>
> - O cursor é apenas um mobject comum, então **sua cor/espessura são definidas quando ele é criado** (o exemplo usa um retângulo vermelho fino); a assinatura da animação não tem parâmetro de cor.
> - O `introducer` de `UntypeWithCursor` **não é um parâmetro explícito** na versão própria do RTM (ele chega a `Animation` via `**kwargs`, com padrão `False`) — sem um `self.add(text, cursor)` antes, o objeto não está na cena e a animação gira em torno de nada.
> - Se você quer que o ritmo da digitação seja determinístico, não comprima com um `run_time` no nível do play uma animação que carrega sua própria duração total, como `Blink`: as duas tratam a "semântica de encurtamento" de forma diferente e a fase do piscar sofre deriva (o `Blink(..., run_time=1.2)` do exemplo é exatamente esse caso, veja a nota de comparação).

Não demonstrado:

- a "cor" do cursor não está na assinatura da animação — `cursor` é apenas um mobject, e sua cor é definida quando o retângulo é criado (o exemplo usa RED, o exemplo da página usa GREY_A).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — a versão própria do RTM **não tem nenhum desses parâmetros** (a direção reversa é codificada diretamente na classe, e `remover` não o remove da cena mesmo se passado).
- os demais parâmetros comuns em `**kwargs` não têm efeito visual.

Veja também: [Writing and Unwriting](01-Escrita-e-apagamento-letra-por-letra-AddTextLetterByLetter-e-companhia.md) · [Number Animations](02-Animações-numéricas-ChangingDecimal-ChangeDecimalToValue.md)
