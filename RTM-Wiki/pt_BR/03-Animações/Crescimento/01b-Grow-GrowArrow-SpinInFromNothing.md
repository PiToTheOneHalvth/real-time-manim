# Grow: GrowArrow / SpinInFromNothing

As duas especializações da família Grow: `GrowArrow` faz uma seta crescer do seu início em direção à ponta, e `SpinInFromNothing` faz um objeto crescer enquanto gira.

## Parâmetros

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

A seta **cresce do seu início em direção à ponta**; esta é a forma padrão de trazer setas e vetores. O estado inicial faz `scale(0)` e `move_to(arrow.get_start)`, executados pelos canais `_grow_scale` / `_grow_point` do renderer, de modo que a ponta sempre cresce na direção do alvo. Herda de `GrowArrow(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (obrigatório) | o objeto seta que aparece |
| `point_color` | `ParsableManimColor \| None` | `None` | cor inicial; `None` mantém a cor própria do objeto. **aceita** qualquer cor |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time=1.0`, `rate_func`…). Não é uma subclasse de `Transform`, então `path_arc`/`path_func` são engolidos e não fazem nada |

> **Retorna**: uma instância de `GrowArrow`.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

Cresce **a partir do centro enquanto gira**: a implementação do RTM escreve `_grow_rot = angle * alpha` no renderer e não passa por uma função de caminho. `angle` é a rotação extra total durante o crescimento (`2*PI` = uma volta completa). Herda de `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (a cadeia nativa do RTM).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que aparece |
| `angle` | `float` | `PI / 2` | rotação extra total durante o crescimento. **aceita** qualquer valor em radianos (`2*PI` uma volta completa, `PI/2` apenas 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | cor inicial; `None` mantém a cor própria do objeto |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation`. A versão nativa do RTM **não tem parâmetro `path_func` algum** (a rotação é feita pelo canal `_grow_rot`, não por interpolação de caminho), então passar `path_func=` é apenas engolido por `**kwargs` e não faz nada |

> **Retorna**: uma instância de `SpinInFromNothing`.

#### Exemplo: uma seta crescendo do seu início / spin-in em dois ângulos

`GrowArrow` (`point_color=RED`, a seta cresce do seu início em direção à ponta) e `SpinInFromNothing` (`angle=2*PI` uma volta extra completa + `point_color=BLUE`, contrastado com a pequena rotação no `angle=PI/2` padrão).

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetro w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow: a seta cresce do seu início em direção à ponta ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # parâmetro arrow
                      point_color=RED,              # parâmetro point_color=RED (avermelhada no início, voltando ao dourado conforme cresce)
                      run_time=1.7),                # parâmetro **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing: cresce enquanto gira (ângulo diferente do padrão: uma volta extra completa) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # parâmetro mobject
                star,
                angle=2 * PI,                       # parâmetro angle=2*PI (uma volta extra completa enquanto cresce)
                point_color=BLUE,                   # parâmetro point_color=BLUE
                run_time=1.9),                      # parâmetro **kwargs(run_time)
            run_time=1.9,
        )
        # contraste: a pequena rotação no ângulo padrão PI/2
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # parâmetro mobject
                ci,
                angle=PI / 2,                       # parâmetro angle=PI/2 (= o padrão, apenas 90°)
                run_time=1.5),                      # parâmetro **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: três segmentos em sequência.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` faz a seta dourada crescer do seu início à esquerda em direção à ponta à direita, com um toque de vermelho no início.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` faz a estrela roxa crescer enquanto dá uma volta extra completa, começando azulada.
- (3) O grupo de controle `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` usa o ângulo padrão e gira apenas 90°; a diferença no número de voltas é óbvia à primeira vista.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> Nota:
>
> - `angle` afeta apenas "o quanto ele gira enquanto cresce" e não a pose final (o estado final é sempre o ângulo próprio do objeto).
> - Para personalizar o **caminho de entrada** (entrar voando ao longo de uma curva, etc.), note que o `SpinInFromNothing` / `GrowArrow` do próprio RTM **não têm `path_func`** (não são subclasses de `Transform`, então ele é engolido); use `Transform(path_func=...)` ou `MoveAlongPath` em vez disso.

Não demonstrado:

- `point_color=None`: sem clipe separado (o padrão = mantém a cor própria do objeto).
- Um caminho personalizado com `path_func`: o `SpinInFromNothing` do próprio RTM **não tem esse parâmetro** (a rotação é feita por `_grow_rot`, não por interpolação de caminho), então passá-lo não faz nada; apenas a versão CE usa `spiral_path(angle)` para ocupar `path_func`.

O texto antigo na docstring dos exemplos segue a linha CE; a tabela de parâmetros desta página é a autoritativa.

---

Veja também: [A Família Grow (Point / Center / Edge)](01-Grow-a-família-Grow-a-partir-de-um-ponto-centro-borda.md) · [Ênfase e Piscar](../Ênfase-e-Destaques/01-Indicate-e-Flash-Indicate-Flash-Blink.md) · [Núcleo de Transform](../Transformações/01-Núcleo-de-transformação-transformar-A-em-B.md)
