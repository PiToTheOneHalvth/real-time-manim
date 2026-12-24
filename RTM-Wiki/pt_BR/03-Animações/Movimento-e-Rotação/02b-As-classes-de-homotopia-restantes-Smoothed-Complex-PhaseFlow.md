# As classes de homotopia restantes: Smoothed / Complex / PhaseFlow

As três classes da seção "7.3 Homotopy" do manual além de `Homotopy`: um remapeamento pontual suavizado, um acionamento por função complexa e um campo vetorial que acumula deslocamento.

Todas as três classes estão verificadas como renderizáveis (assinaturas copiadas do manual, fonte `animation/movement.py`), e os três exemplos têm cada um seu próprio clipe. `SmoothedVectorizedHomotopy` precisa de uma solução alternativa para um bug upstream na renderização comum por linha de comando (veja o exemplo e a nota).

## Parâmetros

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Herda de `SmoothedVectorizedHomotopy(Homotopy)` (**sem `__init__` próprio**; a assinatura é herdada inteiramente de `Homotopy`), de `animation/movement.py` (sem docstring; organizado a partir do código-fonte). Usado como `Homotopy`, mas chama `make_smooth()` no resultado a cada quadro para manter a curva suave (válido apenas para `VMobject`, caso contrário, um `assert` falha).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | recebe as coordenadas antigas e o tempo, retorna as novas coordenadas (igual a `Homotopy`). **aceita** qualquer função de quatro argumentos |
| `mobject` | `Mobject` | — | o objeto sendo deformado, **deve ser um `VMobject`** (um objeto vetorial) |
| `run_time` | `float` | `3` | duração (segundos) |
| `apply_function_kwargs` | `dict \| None` | `None` | parâmetros repassados a `Mobject.apply_function`. Corrigido (2026-10-16, teste `tests/test_gap_transform_motion.py`): a causa real era `VMobject.apply_function` upstream declarar `about_point` / `about_edge` sem repassá-los à classe pai (verdadeiro em 0.19-0.21), e o RTM corrige isso com uma alteração de uma linha na cópia embarcada mais um patch de runtime idempotente (que também tem efeito para um manim externo já importado) |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`rate_func`…) |

> **Retorna**: `Animation` (passe-o para `play` para reproduzi-lo).

#### Exemplo: um círculo suavemente comprimido e depois esticado

Um círculo azul é mapeado ponto a ponto por `squash(x, y, z, t)`: ele se estica ao longo de x e se comprime ao longo de y conforme `t` avança, e seu contorno permanece suave o tempo todo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # círculo azul
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # faz aparecer o rótulo e o círculo

        def squash(x, y, z, t):   # parâmetro "homotopy": estica x, comprime y
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # fecha a janela RTM
```

O que este código faz: `squash(x, y, z, t)` mapeia cada ponto para `(x*(1+0.9t), y*(1-0.45t))` — ao longo de 1,8 segundos o círculo azul se estica lateralmente até 1,9 vez enquanto é comprimido à metade de sua altura.

`SmoothedVectorizedHomotopy` chama `make_smooth()` no resultado a cada quadro, então o contorno permanece uma curva suave enquanto se estica e nunca desenvolve cantos.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> Nota: o `SmoothedVectorizedHomotopy.interpolate_submobject` do manim 0.21 upstream usa `VMobject` sem importá-lo, então, no manim comum, a primeira interpolação levanta `NameError`; adicionar `movement.VMobject = VMobject` corrige isso (o `compat.py` do RTM já traz essa correção, e o exemplo é renderizado sem problemas).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

Herda de `ComplexHomotopy(Homotopy)`, de `animation/movement.py`. Descreve a deformação com uma função complexa `C × [0,1] -> C`: internamente trata `(x, y)` como o número complexo `z`, calcula `complex_homotopy(complex(x, y), t)` e então toma as partes real e imaginária (a coordenada `z` permanece inalterada).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | recebe um número complexo e o tempo, retorna um novo número complexo. **aceita**, por exemplo, `lambda z, t: z * np.exp(1j * t * PI / 2)` (uma rotação no plano complexo) |
| `mobject` | `Mobject` | — | o objeto sendo deformado |
| `**kwargs` | `Any` | — | `run_time=3`, `apply_function_kwargs` de `Homotopy`, e parâmetros comuns de `Animation` |

> **Retorna**: `Animation` (passe-o para `play` para reproduzi-lo).

#### Exemplo: multiplicar por e^(i*t*PI/2) gira-o 90° no lugar no plano complexo

Cada ponto do quadrado vermelho é tratado como um número complexo; após a multiplicação pelo fator de rotação, ele gira 90° no lugar.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # quadrado vermelho
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # faz aparecer o rótulo e o quadrado
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # parâmetro "complex_homotopy" (rotação no plano complexo)
                                 run_time=2.9))
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` é "multiplicar um número complexo por um de módulo 1 cujo argumento cresce de 0 a PI/2 com `t`", o que, geometricamente, equivale a girar cada ponto 90° no sentido anti-horário em torno da origem.

Ao longo de 1,8 segundos, o quadrado vermelho completa seu giro de 90° no lugar, e a coordenada `z` (perpendicular à página) não é afetada.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

Herda de `PhaseFlow(Animation)`, de `animation/movement.py` (sem docstring; organizado a partir do código-fonte). Ele **acumula deslocamento quadro a quadro** ao longo do campo vetorial `function(point) -> velocity` (deslocamento por quadro `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), fazendo uma forma se mover ao longo do fluxo de fase.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | o campo vetorial: recebe um ponto, retorna uma velocidade. **aceita**, por exemplo, `lambda p: np.array([-p[1], p[0], 0])` (um campo que gira em torno da origem) |
| `mobject` | `Mobject` | — | o objeto sendo empurrado |
| `virtual_time` | `float` | `1` | multiplicador de deslocamento |
| `suspend_mobject_updating` | `bool` | `False` | se deve suspender os updaters (em uma cena sem updaters, `True`/`False` parecem iguais) |
| `rate_func` | `Callable` | `linear` | função de progresso |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` |

> **Retorna**: `Animation` (passe-o para `play` para reproduzi-lo).

#### Exemplo: um ponto empurrado por um campo vetorial para traçar um arco em torno de um centro

Um ponto cinza é empurrado por um campo vetorial rotativo para traçar um arco em torno de um ponto central no canto inferior esquerdo.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # o ponto empurrado pelo campo vetorial
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # o centro de rotação do campo vetorial
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # faz aparecer o rótulo e os pontos
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # parâmetro "function" (o campo vetorial)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # parâmetro "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # mantém para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: o campo vetorial `lambda p: [-p[1]-1.3, p[0], 0]` é o campo de "rotação no sentido anti-horário em torno do ponto `(-1.3, 0)`" — `PhaseFlow` integra um pequeno passo na velocidade atual a cada quadro, e o ponto cinza é empurrado para traçar um arco em torno do ponto central cinza abaixo.

`virtual_time=1.2` é o multiplicador de passo (quanto maior, mais rápido), e `rate_func=linear` mantém toda a execução em uma taxa constante.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

Não demonstrado:

- `apply_function_kwargs` de `SmoothedVectorizedHomotopy` — corrigido e utilizável (2026-10-16, teste `tests/test_gap_transform_motion.py`); com o `None` padrão, a imagem corresponde à versão antiga, então esta página não tem clipe separado para ele.
- `suspend_mobject_updating` de `PhaseFlow` — sem vídeo: em uma cena sem updaters, passar `True`/`False` parece exatamente igual (`PhaseFlow` não tem nenhum parâmetro `apply_function_kwargs`; veja sua linha `**kwargs`).

---

Veja também: [Ao longo do caminho e homotopia](02-Movendo-se-ao-longo-de-um-caminho-e-homotopia-MoveAlongPath-Homotopy.md) · [Animações de rotação](01-Animações-de-rotação-Rotate-e-Rotating.md)
