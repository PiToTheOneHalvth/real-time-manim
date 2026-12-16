# Transformações orientadas por métodos e funções

Em vez de escrever um alvo manualmente, você transforma "chamar algum método / função" diretamente em uma animação: ela copia o objeto, executa a chamada na cópia e então interpola o original até ela. Um passo a menos que `Transform` ("configurar o alvo primeiro").

## Parâmetros

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

Transforma "chamar um método de mobject" em uma animação: internamente, copia o objeto, executa `method(*args)` na cópia para obter o alvo e então interpola o original até ele. **Você deve passar um método vinculado, e o método deve retornar um mobject**; escrever `sq.shift(RIGHT)` (já chamado) gera `ValueError`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `method` | `Callable` (um método vinculado) | — (obrigatório) | ex.: `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | qualquer | — | argumentos posicionais passados ao método; **a última posição pode conter um dict**, que é tratado como os argumentos nomeados do método |
| `**kwargs` | … | — | repassados para `Transform`/`Animation` (`run_time`, `rate_func`, `path_arc`…) |

> **Retorna**: uma instância de `ApplyMethod` (subclasse de `ApplyMethod(Transform)`).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

Transforma qualquer **função pura** `mobject copy -> mobject` em uma animação (mais liberdade que `ApplyMethod`); se o valor de retorno não for um `Mobject`, gera `TypeError`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (obrigatório) | recebe uma cópia do mobject e retorna um novo mobject |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo transformado |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ApplyFunction` (subclasse de `ApplyFunction(Transform)`).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

Aplica uma função `point -> point` a **cada ponto** (internamente chama `mobject.apply_function`), para deformar / curvar formas.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (obrigatório) | coordenada -> coordenada |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo transformado |
| `run_time` | `float` | `3.0` | duração (constante `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `ApplyPointwiseFunction` (subclasse de `ApplyPointwiseFunction(ApplyMethod)` ← `Transform`).

## Exemplos

#### Exemplo: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

O exemplo específico desta página (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) cobre quatro usos:

- `ApplyMethod`, dois segmentos: um método vinculado + um argumento posicional + encaminhamento de `run_time` / `path_arc` / `rate_func`; um dict na última posição de `*args` como argumento nomeado do método `{'about_edge': UP}`.
- `ApplyPointwiseFunction`, um segmento: deformação ponto a ponto em uma onda, `run_time=1.5` substituindo o padrão 3.0.
- `ApplyFunction`, um segmento: uma função pura, cópia -> novo objeto.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    ApplyFunction, ApplyMethod, ApplyPointwiseFunction,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction não estão na lista de exportação do RTM;
# importe-os de real_time_manim (= a versão nativa do ManimCE incluída); testado e win.play os reproduz sem problemas
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: um método vinculado + um argumento posicional + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.8, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(m), run_time=1.0)
        win.play(                                   # "chamar um método" transformado em uma animação
            ApplyMethod(m.shift, RIGHT * 4.5,       # parâmetros method + *args ✓ (método vinculado + argumento posicional)
                        run_time=1.8,               # parâmetro run_time ✓
                        path_arc=0.6,               # parâmetro path_arc ✓ (**kwargs repassados para Transform)
                        rate_func=smooth),          # parâmetro rate_func ✓
            run_time=1.8,
        )
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. ApplyMethod: um dict na última posição de *args é tratado como os argumentos nomeados do método ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(                                   # escala com a borda superior fixa (about_edge=UP se aplica apenas à cópia)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.7),
            run_time=1.7,
        )
        win.play(FadeOut(lab2), run_time=1.0)

        # --- 3. ApplyPointwiseFunction: cada ponto segue seu próprio caminho ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(                                   # cada ponto se desloca horizontalmente pela própria coordenada y -> o quadrado vira uma onda
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=2.4),    # parâmetro run_time ✓ (padrão 3.0)
            run_time=2.4,
        )
        win.play(FadeOut(lab3), run_time=1.0)

        # --- 4. ApplyFunction: qualquer função pura (cópia -> novo objeto) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(                                   # função pura: recebe a cópia e retorna um novo objeto
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.8),
            run_time=1.8,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02_Method_and_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Method-and-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: o mesmo quadrado azul é "transformado em outra forma" de quatro maneiras diferentes.

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` o translada para a direita ao longo de um arco de 0,6 radiano.
- (2) em seguida, `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` o escala com a borda superior fixa (o último dict é passado para `scale` como está).
- (3) `ApplyPointwiseFunction` desloca cada ponto horizontalmente pela própria coordenada y, torcendo o quadrado em uma onda.
- (4) por fim, a função pura de `ApplyFunction` escala a cópia para 0,6x e a deixa verde.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> **Nota**: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` **não estão na lista de exportação do RTM**; importe-os diretamente de `real_time_manim`, e `win.play(...)` os reproduz sem problemas nos testes.
>
> - não escreva o argumento de `ApplyMethod` como `sq.shift(RIGHT)` — esse é um valor de retorno já chamado, não um método vinculado, e gera `ValueError`; `m.shift` (sem parênteses) é a forma correta.
> - o `run_time` padrão de `ApplyPointwiseFunction` é 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`), visivelmente mais longo que o de outras animações; o exemplo o substitui explicitamente por 1.5.

Veja também: [Transform central](01-Núcleo-de-transformação-transformar-A-em-B.md) · [Mais transformações orientadas por funções](02b-Mais-transformações-orientadas-por-função-centro-complexo-matriz.md) · [Salvando estado / estilo no lugar](03-Salvando-estado-estilo-no-lugar-Restore-ScaleInPlace.md)
