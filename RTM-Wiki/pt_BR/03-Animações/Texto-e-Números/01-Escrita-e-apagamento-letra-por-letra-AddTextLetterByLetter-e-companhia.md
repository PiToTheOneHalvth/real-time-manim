# Escrita e apagamento letra por letra: AddTextLetterByLetter e companhia

Três classes de animação que mostram/ocultam um `Text` um caractere por vez. `AddTextLetterByLetter` e `RemoveTextLetterByLetter` foram verificadas por renderização (alinhadas quadro a quadro nos dois motores); `AddTextWordByWord` é uma implementação upstream quebrada e não é recomendada (veja abaixo).

Para o efeito de máquina de escrever com cursor, veja [01b-Digitação-com-cursor-TypeWithCursor-UntypeWithCursor](01b-Digitação-com-cursor-TypeWithCursor-UntypeWithCursor.md). `Write`/`Unwrite` são "escrever/apagar em um único traço" e pertencem ao capítulo de criação e remoção, veja [Create and the drawing family](../Criação-e-Remoção/01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md) e [Reverse removal](../Criação-e-Remoção/02-Remoção-reversa-Uncreate-Unwrite-Add.md); esta página não os cobre.

## Parâmetros

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

Faz um `Text` **surgir uma letra por vez** (mostrando-o caractere por caractere em vez de esmaecê-lo suavemente); `time_per_char` controla a velocidade de digitação. Quando `run_time` não é passado, ele é calculado automaticamente como `max(1/frame rate, time_per_char) * number of characters`. **Só dá suporte a `Text`, não a `MathTex`**; texto vazio gera `ValueError`. **Herda** `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `Text` | — | o texto a revelar letra por letra (deve ser não vazio) |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender os updaters |
| `int_func` | `Callable` | `np.ceil` | a função de arredondamento do progresso (`ceil` = mostrar assim que for alcançado) |
| `rate_func` | `Callable` | `linear` | velocidade de digitação uniforme |
| `time_per_char` | `float` | `0.1` | o intervalo mínimo de exibição por caractere (segundos) |
| `run_time` | `float \| None` | `None` | se não for passado, automaticamente = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | se `True`, ele coleciona em ordem reversa |
| `introducer` | `bool` | `True` | adicionar à cena antes de executar |
| `**kwargs` | — | — | parâmetros comuns de `ShowIncreasingSubsets`/`Animation` |

> **Retorna**: uma instância de `AddTextLetterByLetter`.

Em uma linha:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

A reprodução reversa da classe pai — **desaparece uma letra por vez** e é removida da cena ao terminar. A única diferença em relação à classe pai são os padrões, que a assinatura já mostra. **Herda** `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text` | `Text` | — | o texto sendo removido letra por letra |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender os updaters |
| `int_func` | `Callable` | `np.ceil` | a função de arredondamento do progresso |
| `rate_func` | `Callable` | `linear` | uniforme |
| `time_per_char` | `float` | `0.1` | o intervalo por caractere (segundos) |
| `run_time` | `float \| None` | `None` | calculado automaticamente como na classe pai |
| `reverse_rate_function` | `bool` | `True` | reproduzir em ordem reversa (ao contrário do `False` da classe pai) |
| `introducer` | `bool` | `False` | não adicionado à cena antes de executar (ao contrário do `True` da classe pai) |
| `remover` | `bool` | `True` | remover da cena ao terminar |
| `**kwargs` | — | — | parâmetros comuns de `ShowIncreasingSubsets`/`Animation` |

> **Retorna**: uma instância de `RemoveTextLetterByLetter`.

Em uma linha:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (implementação upstream quebrada, não recomendada)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

A intenção é aparecer "uma palavra por vez", mas o código-fonte upstream está anotado com `# TODO, this is broken...` e sua docstring também diz *currently broken*: dividir um `Text` simples em palavras não produz nada, então ele renderiza um quadro estático — o mesmo resultado; isso é um bug do upstream, não uma lacuna do RTM. **Não recomendado em novos scripts**; para um efeito palavra por palavra use o fatiamento em nível de linha do `Text` mais `LaggedStart(FadeIn)`. **Herda** `AddTextWordByWord(Succession)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | o texto sendo revelado palavra por palavra |
| `run_time` | `float \| None` | `None` | a duração total (calculada a partir da sequência interna se não for passada) |
| `time_per_char` | `float` | `0.06` | o intervalo por palavra |
| `**kwargs` | — | — | parâmetros comuns de `Succession`/`AnimationGroup` |

> **Retorna**: uma instância de `AddTextWordByWord` (não recomendado construí-la).

#### Exemplo: AddTextLetterByLetter / RemoveTextLetterByLetter demonstrados item por item

O clipe da página demonstra AddTextLetterByLetter → RemoveTextLetterByLetter nessa ordem, um segmento cada, com cada parâmetro rotulado na tela.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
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
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   #o título usa apenas ASCII: o fallback de fonte permanece confiável nos dois motores
        win.play(Write(title), run_time=1.5)

        # —— passo 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # parâmetro text ✓ (apenas Text é suportado)
                suspend_mobject_updating=False,        # parâmetro suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # parâmetro int_func=np.ceil ✓ (mostrado assim que alcançado)
                rate_func=linear,                      # parâmetro rate_func=linear ✓ (velocidade de digitação uniforme)
                time_per_char=0.25,                    # parâmetro time_per_char=0.25 ✓ (padrão 0.1)
                run_time=3.7,                          # parâmetro run_time=2.4 ✓ (se não for passado, é calculado a partir da contagem de caracteres)
                reverse_rate_function=False,           # parâmetro reverse_rate_function=False ✓
                introducer=True,                       # parâmetro introducer=True ✓ (adicionado à cena antes de executar)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— passo 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # parâmetro introducer=False → adicionado à cena manualmente primeiro
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # parâmetro text ✓
                suspend_mobject_updating=False,        # parâmetro suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # parâmetro int_func=np.ceil ✓
                rate_func=linear,                      # parâmetro rate_func=linear ✓
                time_per_char=0.2,                     # parâmetro time_per_char=0.2 ✓
                run_time=3.2,                          # parâmetro run_time=2.0 ✓
                reverse_rate_function=True,            # parâmetro reverse_rate_function=True ✓ (ao contrário do False da classe pai)
                introducer=False,                      # parâmetro introducer=False ✓ (ao contrário do True da classe pai)
                remover=True,                          # parâmetro remover=True ✓ (removido da cena ao terminar)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: primeiro escreve o título, depois demonstra dois segmentos de digitação.

- Segmento 1: o "Typing..." azul surge um caractere por vez com `time_per_char=0.25` (`run_time=2.4` sobrescreve a duração automática).
- Segmento 2: o "Vanishing" vermelho é primeiro `self.add`ado à cena (`introducer=False` não o introduz automaticamente), depois desaparece um caractere por vez a partir do fim com `reverse_rate_function=True`; `remover=True` remove o texto inteiro da cena assim que ele termina.

Depois de rodar no console você pode conferir: a contagem de caracteres de cada segmento × `time_per_char` dá o seu ritmo.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> Nota:
>
> - `RemoveTextLetterByLetter` usa `introducer=False` por padrão: **sem um `self.add(...)` antes o objeto não está na cena de forma alguma** e a animação gira em torno de nada; a classe pai `AddTextLetterByLetter` é o oposto (`introducer=True` o introduz automaticamente).
> - Ambas as classes **só dão suporte a `Text`**; passar um `MathTex` para elas dá errado.
> - Para `run_time`, se você quer "digitação uniforme", dê o suficiente conforme `time_per_char * number of characters`; dê pouco demais e os caracteres surgem amontoados.
