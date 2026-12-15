# Núcleo de transformação: transformar A em B

Há três formas centrais de interpolar um objeto em outro:

- a metamorfose de objeto inteiro `Transform`
- a entrega `ReplacementTransform`
- o "altere primeiro o alvo, depois execute" `MoveToTarget`

Para as formas que não escrevem um alvo manualmente, veja [Transformações orientadas por método e função](02-Transformações-orientadas-por-métodos-e-funções.md).

## Parâmetros

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

**Interpola** o conjunto de pontos de `mobject` em `target_mobject` (preenchendo automaticamente a contagem de pontos / submobjects quando necessário). Ao terminar, `mobject` permanece na cena e já se parece com o alvo; `target_mobject` não é adicionado à cena por padrão.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto de origem sendo transformado (alterado no lugar) |
| `target_mobject` | `Mobject` | — (**obrigatório, sem padrão**) | o alvo da metamorfose. O próprio `Transform` do RTM **deve ser passado explicitamente** (não há padrão `=None`) |
| `path_func` | `Callable \| None` | `None` | uma função de caminho personalizada `(start_pts, end_pts, alpha) -> pts`, veja `manim.utils.paths` |
| `path_arc` | `float` | `0` | ângulo do arco (radianos); `>0` é anti-horário |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | eixo de rotação do arco (usado em 3D); quando `None` é tratado internamente como `[0,0,1]` |
| `path_arc_centers` | `Point3DLike \| None` | `None` | centros dos arcos; quando fornecido e `path_func` não, um caminho `path_along_circles` é gerado automaticamente |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: ao terminar, troca `mobject` por `target_mobject` (o alvo permanece na cena) |
| `**kwargs` | … | — | parâmetros comuns de `Animation` (`run_time`, `rate_func`…) |

> **Retorna**: uma instância de `Transform` (subclasse de `Transform(Animation)`).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

A mesma metamorfose que `Transform`, mas com `replace_mobject_with_target_in_scene` fixado em `True`: **ao terminar, o objeto de origem desaparece e o alvo assume a cena**. A primeira escolha para derivações de fórmulas / substituição de conceitos.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto de origem da metamorfose |
| `target_mobject` | `Mobject` | — (obrigatório) | o alvo da metamorfose; ele permanece na cena ao terminar |
| `**kwargs` | … | — | todos repassados para `Transform` (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — passá-lo explicitamente substitui o padrão `True` — e os parâmetros comuns de `Animation`) |

> **Retorna**: uma instância de `ReplacementTransform` (subclasse de `ReplacementTransform(Transform)`).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

Transforma `mobject` em `mobject.target` — a cópia que você modificou manualmente depois de `generate_target`; a sintaxe `.animate` é um açúcar sintático para isso.

**Ambas as versões falham quando `target` está ausente, mas falham de maneiras diferentes**:

- A versão do ManimCE levanta `ValueError` durante a construção.
- A própria versão do RTM testa `hasattr(mobject, "target")`, e `Mobject` **vem com um atributo `.target` cujo valor é `None`**. Quando você não chamou `generate_target`, ele lê de volta `None`, então a construção não levanta erro — mas `begin` levanta `AttributeError: 'NoneType' object has no attribute 'copy'`.

**Chame `generate_target` antes de executar** e ambas as versões ficam estáveis.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | você deve chamar `generate_target()` primeiro e configurar `mobject.target` |
| `**kwargs` | … | — | repassa os parâmetros comuns de `Transform` / `Animation` |

> **Retorna**: uma instância de `MoveToTarget` (subclasse de `MoveToTarget(Transform)`).

## Exemplos

#### Exemplo: Transform / ReplacementTransform / MoveToTarget

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): um segmento para cada um — o caminho de arco `path_arc` de `Transform` e um `path_func` personalizado, o "a origem desaparece, o alvo assume" de `ReplacementTransform`, e o fluxo `generate_target()` de `MoveToTarget`. Origem e alvo diferem em forma / posição / cor, então você consegue ver exatamente o que muda em cada etapa.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: todo parâmetro documentado passado explicitamente; origem e alvo diferem em forma / posição / cor ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # interpolação do conjunto de pontos mais um caminho de arco
            Transform(sq, circ,                                     # parâmetros mobject / target_mobject ✓
                      path_func=None,                               # parâmetro path_func=None ✓ (a próxima etapa troca por uma função personalizada)
                      path_arc=PI / 2,                              # parâmetro path_arc ✓ (não padrão 0: segue um arco de 90°)
                      path_arc_axis=OUT,                            # parâmetro path_arc_axis ✓ (sempre o eixo z em 2D)
                      path_arc_centers=None,                        # parâmetro path_arc_centers ✓ (veja "Não demonstrado")
                      replace_mobject_with_target_in_scene=False,   # parâmetro ✓ (padrão; ao terminar a origem permanece na cena)
                      run_time=2.4),                                # parâmetro run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. path_func de Transform: um caminho de interpolação personalizado ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # os pontos interpolados formam um arco para cima ao longo do caminho personalizado e depois voltam para baixo
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: ao terminar a origem desaparece e o alvo assume a cena ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # coloque o objeto de origem na cena primeiro
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: chame generate_target() para configurar .target primeiro, depois execute ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # parâmetro mobject.target ✓ (configure o estado alvo primeiro)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: quatro segmentos.

- O primeiro segmento transforma um quadrado azul ao longo de um arco de 90° em um círculo verde (`path_arc=PI/2`; forma / posição / cor mudam todas, e ao terminar o quadrado permanece no lugar com o formato do círculo).
- O segundo segmento troca por `path_func=arc_up` personalizado: à medida que o quadrado se transforma em triângulo, cada ponto interpolado forma um arco para cima e depois volta para baixo.
- O terceiro segmento usa `ReplacementTransform` para transformar o texto `left` à esquerda no texto `right` à direita — a origem simplesmente desaparece e o alvo assume.
- O quarto segmento chama `generate_target()` para configurar o estado alvo (deslocar três unidades para a direita, escalar 1,6x, preencher de verde), depois executa `MoveToTarget` de uma vez.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> Nota: no exemplo, `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` são importados de `real_time_manim.vulkan_bind` — o RTM tem sua própria implementação desse grupo central de transformação; `FadeIn` / `FadeOut` / `Create` e `Wait` (a versão do RTM) também vêm de `vulkan_bind`, enquanto as classes de animação comuns vêm de `real_time_manim`.
>
> - quando `Transform` termina, o objeto de origem ainda está na cena, só que agora se parece com o alvo.
> - para obter o efeito de "trocar", ou passe `replace_mobject_with_target_in_scene=True` explicitamente ou simplesmente use `ReplacementTransform` diretamente.

Veja também: [Transformações orientadas por método e função](02-Transformações-orientadas-por-métodos-e-funções.md) · [Transformações de troca / cópia](04-Transformações-de-troca-cópia.md) · [Transformações de desaparecimento / aparecimento](05-Transformações-de-fade-out-fade-in.md)
