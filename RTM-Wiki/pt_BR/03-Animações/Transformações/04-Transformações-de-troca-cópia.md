# Transformações de troca / cópia

Esta página aborda três tipos de transformação:

- a transformação "de cópia", que deixa o original intacto (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, que trocam dois objetos ao longo de um arco
- `CyclicReplace` / `Swap`, que rotacionam vários objetos para as posições uns dos outros

## Parâmetros

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**Deixa o original imóvel** e faz com que `target_mobject` primeiro se alinhe à forma do original e depois interpole de volta à própria forma e posição; visualmente, parece que "uma cópia evolui a partir do original". Um objeto de destino que não está na cena é adicionado automaticamente.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto de origem, **mantido inalterado** |
| `target_mobject` | `Mobject` | — (obrigatório) | o objeto de destino; ele é adicionado à cena e transformado |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `TransformFromCopy` (subclasse de `TransformFromCopy(Transform)`).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

Força os pontos a se moverem até a posição de destino ao longo de um **arco de meia-volta no sentido horário / anti-horário** (ângulos de arco padrão `-π` / `+π`), de modo que dois objetos "troquem de lugar" em vez de se cruzarem em linha reta. Ambos recebem exatamente os mesmos parâmetros; apenas o valor padrão de `path_arc` difere.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto de origem |
| `target_mobject` | `Mobject` | — (obrigatório) | o objeto de destino |
| `path_arc` | `float` | Horário `-np.pi` / Anti-horário `+np.pi` | o ângulo do arco; alterável |
| `**kwargs` | … | — | `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) e os parâmetros comuns de `Animation` |

> **Retorna**: uma instância da classe correspondente (ambas são subclasses de `Transform`).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

Faz vários objetos **girarem pelas posições uns dos outros**: o primeiro se move para a posição do segundo, o segundo para a do terceiro … e o último de volta para a do primeiro, seguindo um arco de 90° por padrão; com dois objetos, é simplesmente uma "troca". `Swap` não tem construtor próprio — é a mesma coisa sob um nome mais simples.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` ou vários `Mobject`s | — (obrigatório) | se um único `Group` for passado, ele é usado diretamente; caso contrário, o código monta `Group(*mobjects)` internamente |
| `path_arc` | `float` | `90 * DEGREES` | o ângulo do arco seguido pela rotação |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância da classe correspondente (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## Exemplos

#### Exemplo: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap` troca duas letras usando o `path_arc=180 * DEGREES` não padrão;
- `TransformFromCopy` usa fórmulas MathTex para mostrar o original permanecendo no lugar;
- `Clockwise` / `Counterclockwise` trocam dois pontos ao longo de arcos de meia-volta ±π;
- `CyclicReplace` rotaciona três números pelas posições uns dos outros.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# As cinco classes abaixo não estão na lista de exportação do RTM; importe-as de real_time_manim com o ManimCE incluído; testadas e funcionando
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Swap: dois objetos trocam de lugar ao longo de um arco ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=2.0), run_time=2.0)   # parâmetros *mobjects / path_arc ✓
        # nota: no RTM, objetos adicionados à cena com self.add devem receber FadeOut individualmente
        #     separadamente (um fade de VGroup afeta apenas membros adicionados por uma animação win.play), então aqui eles recebem fade out um a um.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=1.0)

        # --- 2. TransformFromCopy: o original permanece, o destino evolui a partir dele ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(eq1), run_time=1.2)
        win.play(TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth), run_time=2.0)   # parâmetro ✓ (o original permanece)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=1.0)

        # --- 3. ClockwiseTransform: o ponto troca ao longo de um arco de meia-volta no sentido horário ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=2.0), run_time=2.0)   # parâmetro path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=1.0)

        # --- 4. CounterclockwiseTransform: troca ao longo de um arco de meia-volta no sentido anti-horário (direção oposta a (3)) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=2.0), run_time=2.0)   # parâmetro ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=1.0)

        # --- 5. CyclicReplace: três objetos giram para as posições uns dos outros ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.9)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=2.3), run_time=2.3)   # parâmetro ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_04_Swapping_and_Copy_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "04-Swapping-and-Copy-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: cinco segmentos mostrando cinco tipos de "troca / cópia".

- (1) `Swap(a, b, path_arc=180°)` faz A e B trocarem de lugar ao longo de um arco de meia-volta.
- (2) `TransformFromCopy` "copia" do original `x = 1` e evolui `x^2 = 1` a partir dele, com o original permanecendo no lugar à esquerda.
- (3) (4) dois pontos voam ao longo de um arco de meia-volta no sentido horário / anti-horário até as posições um do outro (direções opostas, caminhos simétricos).
- (5) `CyclicReplace` envia 1 -> posição de 2, 2 -> posição de 3 e 3 de volta à posição de 1, com os três girando ao longo de um arco de 90° ao mesmo tempo.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> Nota: nenhuma dessas cinco classes está na lista de exportação do RTM; basta importá-las de `real_time_manim` — elas funcionam bem nos testes.
>
> O exemplo também tem duas ressalvas do lado do RTM:
>
> - objetos adicionados à cena com `self.add` devem **receber `FadeOut` separadamente, cada um** (um fade de VGroup afeta apenas membros adicionados por uma animação `win.play`; objetos adicionados diretamente com `self.add` não receberão fade mesmo que você os envolva em um).
> - para inverter a direção do arco de `Clockwise` / `CounterclockwiseTransform`, basta alterar `path_arc`; o exemplo passa explicitamente o padrão documentado ±π para que o arco fique visível aos olhos.

Veja também: [Transformação central](01-Núcleo-de-transformação-transformar-A-em-B.md) · [Trade-offs entre cópia e fade-through, veja a página de fade-through](05-Transformações-de-fade-out-fade-in.md) · [A família Grow](../Crescimento/01-Grow-a-família-Grow-a-partir-de-um-ponto-centro-borda.md)
