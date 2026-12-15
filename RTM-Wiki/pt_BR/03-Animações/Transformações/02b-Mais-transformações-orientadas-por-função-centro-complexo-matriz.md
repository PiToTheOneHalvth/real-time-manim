# Mais transformações orientadas por função (centro / complexo / matriz)

As entradas avançadas da família orientada por função: reposicionamento movendo apenas o ponto central, um mapa conforme por uma função complexa e uma transformação linear por uma matriz.

## Parâmetros

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

Aplica uma função `center -> center` apenas ao **ponto central**, depois faz `move_to` do objeto inteiro para o resultado — bom para animações que "reposicionam por uma regra" sem alterar a forma.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (obrigatório) | centro -> novo centro |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo transformado |
| `**kwargs` | … | — | inclui `run_time=3.0` e os parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ApplyPointwiseFunctionToCenter` (subclasse de `ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

Aplica a função complexa `z -> f(z)` a cada ponto do objeto (internamente chama `mobject.apply_complex_function`); bom para mapas conformes como `exp`, rotação e escala. Também define automaticamente o arco do caminho de rotação a partir de `log(f(1)).imag`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (obrigatório) | um mapa do plano complexo para o plano complexo |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo transformado |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ApplyComplexFunction` (subclasse de `ApplyComplexFunction(ApplyMethod)` ← `Transform`).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

Aplica uma matriz de transformação linear ao objeto (`2x2` ou `3x3`; `2x2` é preenchida para `3x3` automaticamente, outros tamanhos geram `ValueError("Matrix has bad dimensions")`); bom para cisalhamento, alongamento e espelhamento. A fórmula é `p' = (p - about_point) @ matrix.T + about_point`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (obrigatório) | uma matriz de transformação linear 2x2 ou 3x3 |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo transformado |
| `about_point` | `np.ndarray` | `ORIGIN` | a origem da transformação |
| `**kwargs` | … | — | inclui `run_time=3.0` e os parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ApplyMatrix` (subclasse de `ApplyMatrix(ApplyPointwiseFunction)`).

## Exemplos

#### Exemplo: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): um segmento por classe, com `run_time` sempre passado explicitamente:

- reposicionamento do centro: `lambda c: c + UP * 2.2`, a forma permanece no lugar.
- um mapa conforme por uma função complexa: `lambda z: np.exp(z)`.
- uma matriz de cisalhamento 2x2: `[[1, 1], [0, 2 / 3]]` mais a âncora não padrão `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
    ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter,
)
# As três classes abaixo não estão na lista de exportação do RTM; importe-as de real_time_manim com o ManimCE incluído; testadas e funcionando
# (o __init__ de ApplyPointwiseFunctionToCenter é corrigido por real_time_manim.compat no momento da importação)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ApplyPointwiseFunctionToCenter: apenas o ponto central muda, a forma permanece no lugar ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(d), run_time=0.9)
        win.play(                                   # o centro é reposicionado pela regra fornecida
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=2.0),   # parâmetro run_time ✓ (padrão 3.0)
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=1.0)

        # --- 2. ApplyComplexFunction: um mapa conforme por uma função complexa (relativo a ORIGIN) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # parâmetros function + mobject ✓
                                      run_time=2.4), run_time=2.4)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ApplyMatrix: uma transformação linear 2x2 em torno de uma âncora personalizada ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # parâmetro matrix ✓ (2x2 é preenchida para 3x3 automaticamente)
                        about_point=DOWN * 2.6,      # parâmetro about_point ✓ (ORIGIN não padrão)
                        run_time=2.3),               # parâmetro run_time ✓ (padrão 3.0)
            run_time=2.3,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02b_More_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02b-More-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: três segmentos, cada um com um tipo de transformação "orientada por função".

- (1) o centro do ponto amarelo é reposicionado pela regra `c + UP * 2.2` — o próprio ponto não é escalado nem deformado, ele apenas se translada para cima como um todo.
- (2) o quadrado verde passa por um mapa conforme `exp(z)` relativo a ORIGIN: as bordas retas se curvam em arcos e o todo se espalha para cima e para a direita.
- (3) o texto `Hello` é transformado pela matriz de cisalhamento `[[1, 1], [0, 2/3]]` — cisalhado para a direita horizontalmente, comprimido verticalmente — com a âncora na parte inferior do quadro (`about_point=DOWN * 2.6`), então o texto cisalha em torno de sua base em vez de seu centro.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> Nota: nenhuma dessas três classes está na lista de exportação do RTM; basta importá-las de `real_time_manim`.
>
> **`ApplyPointwiseFunctionToCenter` tem um bug upstream em seu construtor no ManimCE 0.21** (`super().__init__` falha em passar `mobject`, então usá-lo diretamente gera `TypeError`); o RTM o corrige automaticamente quando `real_time_manim.compat` é importado — e é por isso que o comentário do exemplo diz "corrigido por real_time_manim.compat no momento da importação".
>
> `ApplyMatrix` só aceita 2x2 / 3x3; qualquer outro tamanho gera `ValueError("Matrix has bad dimensions")`.

Não demonstrado: nenhum — todo parâmetro visível das três classes nesta página é mostrado explicitamente.

Veja também: [Transformações orientadas por método e função](02-Transformações-orientadas-por-métodos-e-funções.md) · [Transformação central](01-Núcleo-de-transformação-transformar-A-em-B.md) · [Salvando estado / estilo no lugar](03-Salvando-estado-estilo-no-lugar-Restore-ScaleInPlace.md)
