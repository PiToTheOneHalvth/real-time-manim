# Movendo-se ao longo de um caminho e homotopia (MoveAlongPath / Homotopy)

As duas classes principais das seções "7.2 Move along a path" e "7.3 Homotopy (pointwise function driven)" do manual: uma avança um objeto proporcionalmente ao longo de um caminho vetorial, a outra remapeia toda a forma ponto a ponto com `(x, y, z, t) -> (x', y', z')`.

Ambas as classes foram verificadas como renderizáveis (passam pela implementação nativa do RTM), e os dois exemplos têm cada um seu próprio clipe. As outras três classes da mesma seção estão em [Mais classes de homotopia](02b-As-classes-de-homotopia-restantes-Smoothed-Complex-PhaseFlow.md).

## Parâmetros

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

Herda de `MoveAlongPath(Animation)`, de `animation/movement.py`. Ela avança um objeto **proporcionalmente ao longo do caminho de outro VMobject** (a cada quadro toma `path.point_from_proportion(rate_func(alpha))` e faz `move_to`); esta é a resposta padrão para "um ponto traçando uma trajetória" e "um objeto movendo-se ao longo de uma curva".

Nota: ela move apenas a posição, não altera a orientação.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto sendo movido |
| `path` | `VMobject` | — | o caminho. **aceita** apenas objetos vetoriais: `Line`, `Arc`, `Circle`, um `VMobject` personalizado… |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender os updaters (mantenha `False` quando o caminho precisa de updaters; com um caminho que não tem nenhum, `True`/`False` parecem iguais) |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time`, `rate_func`, `lag_ratio`…) |

> **Retorna**: `Animation` (passe-a para `play` para reproduzi-la).

#### Exemplo: um ponto laranja dá uma volta em um caminho circular desenhado

Um caminho circular cinza é desenhado primeiro (para que a trajetória fique visível), e um ponto laranja percorre uma volta completa ao longo dele a taxa constante.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # caminho circular cinza
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # ponto laranja no ponto inicial
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # surge o rótulo e o ponto
        win.play(Create(path, run_time=1.5, rate_func=linear))   # desenha o caminho (para que a trajetória fique visível)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # parâmetros "path / run_time / rate_func"
        win.play(Wait(1.6))   # pausa para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro usa `Create` para desenhar o próprio caminho circular cinza, depois `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` move o ponto laranja para a trajetória a cada quadro tomando `path.point_from_proportion(alpha)` — apenas a posição se move, a orientação não muda. `rate_func=linear` torna a volta completa uniforme.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> Nota:
>
> - `rate_func` decide diretamente a curva de velocidade ao longo do caminho: `linear` é taxa constante, `smooth` é lenta nas duas pontas e rápida no meio.
> - Mude a forma do caminho e o próximo ponto amostrado muda junto, e é por isso que um caminho faz sentido como uma linha de trajetória visível.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Herda de `Homotopy(Animation)`, de `animation/movement.py`. Ela **remapeia toda a forma ponto a ponto** pela função que você fornece, `(x, y, z, t) -> (x', y', z')`, com `t` indo de 0 a 1.

Ela pode produzir deformações contínuas de corpo inteiro, como "um bloco empurrado para dentro de uma onda" ou "gosma fluindo".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | recebe as coordenadas antigas e o tempo, devolve as novas coordenadas. **aceita** qualquer função de quatro argumentos (por exemplo `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | o objeto sendo deformado (recalculado a cada quadro a partir de uma cópia do estado inicial) |
| `run_time` | `float` | `3` | duração (segundos) |
| `apply_function_kwargs` | `dict \| None` | `None` | parâmetros repassados a `Mobject.apply_function` (por exemplo `about_point` / `about_edge`). Já aceito e repassado (concluído em 2026-10-16, teste `tests/test_gap_transform_motion.py`): uma chave ilegal levanta `TypeError` no momento da construção; quando não passado, o comportamento é idêntico bit a bit ao anterior |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`rate_func`…) |

> **Retorna**: `Animation` (passe-a para `play` para reproduzi-la).

#### Exemplo: um retângulo remapeado ponto a ponto em uma faixa ondulada

Um retângulo amarelo é remapeado quadro a quadro por `wave(x, y, z, t)` ao longo de 2 segundos em uma faixa ondulada.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # retângulo amarelo
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # surge o rótulo e o retângulo

        def wave(x, y, z, t):   # parâmetro "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # parâmetros "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # pausa para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` remapeia cada vértice do retângulo quadro a quadro por `wave(x, y, z, t)` ao longo de 2 segundos — uma senoide que varia com `x` e com o tempo é adicionada ao longo de `y`, então o retângulo se torna uma faixa ondulada que oscila para lá e para cá.

`t` vai de 0 a 1 e a função não deixa deslocamento residual, então no final ele volta à forma original.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> Nota: `Homotopy` recalcula a cada quadro a partir de uma **cópia do estado inicial**, então não espere que ela "pare em um estado intermediário" ao terminar; para a versão suavizada (que chama `make_smooth()` a cada quadro) veja `SmoothedVectorizedHomotopy` em [Mais classes de homotopia](02b-As-classes-de-homotopia-restantes-Smoothed-Complex-PhaseFlow.md).

---

Veja também: [Animações de rotação](01-Animações-de-rotação-Rotate-e-Rotating.md) · [Mais classes de homotopia](02b-As-classes-de-homotopia-restantes-Smoothed-Complex-PhaseFlow.md) · [Animações com updater](../Animações-com-Updater/01-Animações-updater-e-ferramentas-updater-UpdateFromFunc-e-similares.md)
