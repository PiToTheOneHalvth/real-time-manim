# Estilo no lugar: ShrinkToCenter / FadeToColor

Dois wrappers de animação de "estilo no lugar": `ShrinkToCenter`, que encolhe um objeto em direção ao seu centro até desaparecer, e `FadeToColor`, que faz a transição da cor para uma cor dada.

## Parâmetros

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

Encolhe o objeto até 0 (colapsando em direção ao centro até desaparecer). **Nota**: não é um removedor — quando termina, o objeto ainda está na cena (apenas invisível); para realmente removê-lo, chame `self.remove(m)` depois, ou troque por `FadeOut` / `Uncreate`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo encolhido |
| `**kwargs` | … | — | internamente fixa `scale_factor=0`; os demais são os parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ShrinkToCenter` (subclasse de `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

**Faz a transição** da cor do objeto para a cor dada (equivalente a `ApplyMethod(m.set_color, color)`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo recolorido |
| `color` | `str \| ManimColor` | — (obrigatório) | a cor alvo |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `FadeToColor` (subclasse de `FadeToColor(ApplyMethod)` ← `Transform`).

## Exemplos

#### Exemplo: ShrinkToCenter / FadeToColor

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): depois que `ShrinkToCenter` colapsa o objeto em direção ao centro, uma linha `self.remove(word)` vem logo em seguida (mostrando que ele não é um removedor); `FadeToColor` faz a transição da mesma peça de texto para duas cores alvo diferentes (branco → vermelho → amarelo).

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor não estão na lista de exportação do RTM; importe-os de real_time_manim com o ManimCE empacotado; testado e funcionando
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: encolhe até 0, colapsando em direção ao centro ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # param ShrinkToCenter ✓
        self.remove(word)      # nota: ShrinkToCenter não é um removedor; quando termina o objeto ainda está na cena (apenas invisível)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: faz a transição da cor para uma cor dada (mostrando duas cores alvo diferentes) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # param color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # param color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # param win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: o primeiro segmento escreve `Bye` e então executa `ShrinkToCenter` — o texto encolhe até 0 em torno do seu próprio centro e some; a linha `self.remove(word)` que vem em seguida demonstra "não é um removedor": sem essa linha o objeto ainda ficaria na cena ocupando espaço.

O segundo segmento pega `Hello World!` e faz a transição para vermelho com `FadeToColor`, depois para amarelo — ambas são transições suaves de cor (não uma troca instantânea de cor), com a cor alvo escrita diretamente no argumento.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> Nota: quando `ShrinkToCenter` termina, o objeto **ainda está na cena** (`points` encolhidos até 0, invisível). Se depois você quiser animá-lo ou fazer o fade da cena inteira, lembre-se de chamar `self.remove` primeiro, ou troque por um removedor de verdade (`FadeOut` / `Uncreate`).
>
> Nenhuma dessas duas classes está na lista de exportação do RTM; basta importá-las de `real_time_manim`.

Não demonstrado: nenhum — todo parâmetro visível das duas classes nesta página é mostrado explicitamente.

Veja também: [Salvando estado / escala no lugar](03-Salvando-estado-estilo-no-lugar-Restore-ScaleInPlace.md) · [Transformações de fade-out / fade-in](05-Transformações-de-fade-out-fade-in.md) · [Transform básico](01-Núcleo-de-transformação-transformar-A-em-B.md)
