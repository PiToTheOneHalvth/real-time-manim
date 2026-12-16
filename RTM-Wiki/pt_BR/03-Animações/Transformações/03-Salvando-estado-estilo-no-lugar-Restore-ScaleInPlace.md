# Salvando estado / estilo no lugar (Restore, ScaleInPlace)

O par `save_state()` + `Restore` para "bagunçar e depois colocar de volta", além de `ScaleInPlace`, a animação de escalonamento no lugar cujo significado é lido da forma mais clara.

## Parâmetros

### Restore

```python
Restore(mobject, **kwargs)
```

Restaura o objeto para **o estado salvo pelo `save_state()` mais recente** (posição, tamanho, cor, opacidade…), muitas vezes combinado com `.animate` para "bagunçar e depois colocar de volta".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | você **deve ter chamado** `mobject.save_state()` primeiro, caso contrário ele restaura para o estado padrão |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `Restore` (subclasse de `Restore(ApplyMethod)` ← `Transform`).

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

Um invólucro de animação para escalonamento no lugar (equivalente a `ApplyMethod(m.scale, factor)`); seu significado é lido de forma mais clara que `.animate.scale()`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo escalonado |
| `scale_factor` | `float` | — (obrigatório) | o fator de escala |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ScaleInPlace` (subclasse de `ScaleInPlace(ApplyMethod)` ← `Transform`).

## Exemplos

#### Exemplo: Restore / ScaleInPlace

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): primeiro `sq.save_state()`, depois use `.animate` para tornar o quadrado roxo e ampliá-lo, e `Restore` com `run_time` / `rate_func` o coloca de volta; `ScaleInPlace` usa os dois fatores não padrão 1.8 / 0.6 para mostrar a ampliação e a redução no lugar.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace não estão na lista de exportação do RTM; importe-os de real_time_manim com o ManimCE incluído; testado e funcionando
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate para bagunçar ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # parâmetro save_state() ✓ (o pré-requisito para Restore)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # parâmetro .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: volte para o save_state() mais recente ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # parâmetro Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: escalonamento no lugar, o fator aparece de forma clara ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # parâmetro scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # parâmetro scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: primeiro ele cria um quadrado azul e chama `save_state()` enquanto ele ainda está "normal"; depois usa `.animate` para torná-lo roxo e ampliá-lo 1.8x (a fase de bagunçar); em seguida, um único `Restore(sq)` traz o quadrado de volta ao seu tamanho, cor e posição arquivados. O terceiro segmento usa `ScaleInPlace` no texto verde, primeiro ampliando-o 1.8x e depois reduzindo-o para 0.6x — o fator é escrito diretamente no argumento, então você nunca calcula o tamanho alvo sozinho.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> Nota: `Restore` traz de volta **o snapshot mais recente** de `save_state()` — `save_state()` pode ser chamado várias vezes, cada uma sobrescrevendo a anterior; se você esquecer de chamar `save_state()` e chamar `Restore` diretamente, ele restaura o estado padrão do objeto, o que parece que "nada aconteceu".
>
> `Restore` / `ScaleInPlace` não estão na lista de exportação do RTM; basta importá-los de `real_time_manim` — eles funcionam bem nos testes.

Não demonstrado: nenhum — todos os parâmetros visíveis das duas classes nesta página são mostrados explicitamente.

Veja também: [Encolher e recolorir](03b-Estilo-no-lugar-ShrinkToCenter-FadeToColor.md) · [Transformações orientadas por método e função](02-Transformações-orientadas-por-métodos-e-funções.md) · [Transform principal](01-Núcleo-de-transformação-transformar-A-em-B.md)
