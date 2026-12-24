# Campos vetoriais: ArrowVectorField e VectorField

As três herdam de `VectorField`: passe um `func(point) -> vector` e ela cuida da coloração, gera os elementos visíveis e empurra mobjects ao longo do campo.

A constante de módulo `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` é a paleta padrão de "gradiente por magnitude"; ela não é exportada no nível superior, então importe-a com `from manim.mobject.vector_field import ...`.

O RTM não tem um renderizador dedicado a campos vetoriais; ele passa pelo fallback vetorial genérico. Nos testes, a grade de setas, um passo de RK4, o fluxo contínuo via updater e a deriva de grupos de submobjects funcionam (veja os exemplos abaixo).

## ArrowVectorField — representando um campo vetorial com uma grade de setas

### classe ArrowVectorField (renderização pelo fallback vetorial genérico do RTM)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

Amostra `func` em uma grade regular e desenha um campo inteiro de setas `Vector`; por padrão, **a cor das setas faz gradiente ao longo de `colors` conforme a magnitude** (se `color` for dado, o campo inteiro fica de uma única cor), e os comprimentos são comprimidos com `length_func` para que não fiquem longos demais. **Retorna** um `ArrowVectorField` (um `VGroup`, diretamente utilizável em `self.add`).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | obrigatório | função do campo: posição → vetor |
| `color` | `ParsableManimColor \| None` | `None` | se definido, o campo inteiro fica de uma única cor e a coloração por posição é desativada |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | mapeamento vetor → escalar; o padrão é `np.linalg.norm` (magnitude) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | faixa de escalares mapeada para a primeira/última cor do gradiente |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | lista de cores do gradiente |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]`; o padrão é a extensão do quadro, com step padrão de 0.5 |
| `three_dimensions` | `bool` | `False` | amostragem 3D; torna-se automaticamente `True` se `z_range` for fornecido |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | magnitude real → comprimento exibido (compressão saturante por padrão) |
| `opacity` | `float` | `1.0` | opacidade das setas |
| `vector_config` | `dict \| None` | `None` | repassado ao construtor de `Vector` (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | repassados para `VectorField` |

Outro método público ⚪: `get_vector(point)` — monta uma única seta a partir da função do campo e da coloração (normalmente chamado automaticamente).

#### Exemplo: parâmetros do construtor de ArrowVectorField

O mesmo campo renderizado duas vezes. O primeiro trecho usa a coloração padrão e a função de comprimento padrão, com gradiente azul→verde→amarelo→vermelho por magnitude; o segundo usa `color=RED` para uma cor única, `length_func=lambda x: x/3` para um comprimento linear constante e `vector_config={"stroke_width": 2}` para hastes mais finas.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False usa a coloração e a função de comprimento padrão; True troca para cor única + comprimento linear

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # mostra os parâmetros atuais do construtor
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # função do campo: posição -> vetor
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # parâmetro "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # grade de amostragem
                color=RED,                              # parâmetro "color": campo inteiro de uma única cor
                length_func=lambda x: x / 3,            # parâmetro "length_func": comprimento linear constante
                vector_config={"stroke_width": 2},      # parâmetro "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # parâmetro "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # grade de amostragem
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # o campo de setas inteiro surge com fade
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele monta uma função de campo posição→vetor com `sin/cos` e amostra uma seta a cada 1 unidade em uma grade sobre `x∈[-4,4]`, `y∈[-2.5,2.5]`; `vf.shift(DOWN * 0.75)` move todo o campo para baixo, de modo que a linha superior de setas deixe um espaço abaixo da legenda do cabeçalho.

O primeiro trecho usa o comportamento padrão do construtor: as setas fazem gradiente azul-verde-amarelo-vermelho conforme a magnitude, com comprimentos comprimidos pela sigmoide.

O segundo trecho troca três parâmetros de uma vez:

- o campo inteiro fica vermelho;
- o comprimento passa a ser o linear `x/3`, então setas de maior magnitude ficam visivelmente mais longas;
- as hastes afinam para largura 2.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> Nota:
>
> - `color` e `colors` / `color_scheme` são mutuamente exclusivos na prática: uma vez definido `color`, o campo inteiro fica com uma cor só; para recuperar o gradiente por posição, deixe `color` como `None`.
> - `length_func` recebe a **magnitude normalizada**, e seu valor de retorno é usado diretamente como comprimento da seta; passe uma função constante para desenhar setas de comprimento igual.

## VectorField — classe base de campo vetorial (não desenha nada, apenas fornece as regras de movimento)

### classe VectorField (renderização pelo fallback vetorial genérico do RTM)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

A classe base compartilhada por `ArrowVectorField` e `StreamLines`; ela própria não produz elementos visíveis. Ela fornece todo o conjunto de métodos para "fazer um mobject se mover ao longo do campo" mais o mecanismo de coloração por posição; os parâmetros são os mesmos da tabela acima (sem os parâmetros relacionados à grade).

### Métodos públicos

| Assinatura | Frequência | Efeito |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | empurra `mob` um passo ao longo do campo com RK4; um `dt` maior move mais longe, um `substeps` maior é mais preciso; `pointwise=True` empurra ponto a ponto (o que distorce) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | retorna um updater; entregue-o a `mob.add_updater(...)` para manter o mobject fluindo ao longo do campo |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | empurra cada um dos seus próprios submobjects um passo |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | anexa um updater para manter todos os submobjects fluindo; chamá-lo de novo substitui o updater antigo |
| `stop_submobject_movement() -> VectorField` | 🟡 | para o updater anterior |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | auxiliar estático: retorna `lambda p: func(p - shift_vector)`, transladando o domínio da função do campo |
| `scale_func(func, scalar) -> Callable` | 🟡 | auxiliar estático: retorna `lambda p: func(p * scalar)`, escalando o domínio da função do campo |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | converte os pontos de ancoragem do campo para o sistema de coordenadas dado (**chame apenas uma vez**; transforma no lugar) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | constrói um bitmap colorido por posição (`StreamLines` o usa internamente para coloração); um campo de cor única gera erro |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | uma função de gradiente vetorizada de "array de escalares → array RGBA" (usada pelo renderizador OpenGL) |

### nudge / get_nudge_updater — empurrão de um passo e fluxo contínuo

`vf.nudge(dot, dt=1, substeps=20)` empurra o ponto vermelho um grande passo ao longo do campo com RK4 (**ele aterrissa no lugar imediatamente**, sem produzir animação — combine com uma anotação `Line` para tornar o deslocamento visível); depois que `dot.add_updater(vf.get_nudge_updater(speed=1))` o transforma em um updater contínuo, o ponto vermelho segue fluindo ao longo das linhas de campo.

#### Exemplo: nudge de um passo e updater contínuo

Um campo semitransparente como fundo; o ponto vermelho é primeiro empurrado para uma nova posição com um passo de RK4 (uma linha laranja marca o deslocamento desse passo), depois `get_nudge_updater` é anexado para fluir ao longo do campo por 2 segundos e, por fim, `clear_updaters` o para.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # rótulo de assinatura em duas linhas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # função do campo
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # um campo semitransparente como fundo
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # o campo e o ponto vermelho surgem com fade
        start = dot.get_center().copy()   # lembra o ponto inicial
        vf.nudge(dot, dt=1, substeps=20)   # parâmetros "dt" / "substeps": um grande passo de RK4 (instantâneo, sem animação)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # desenha o deslocamento deste passo
        win.play(Create(step), run_time=0.9)   # o segmento laranja marca o deslocamento de um passo
        win.play(Wait(0.8))   # espera 0.8 s
        dot.add_updater(vf.get_nudge_updater(speed=1))   # parâmetro "speed": muda para fluxo contínuo ao longo do campo
        win.play(Wait(2.0))   # o ponto vermelho flui ao longo do campo por 2.0 segundos
        dot.clear_updaters()   # desanexa o updater; o ponto para
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: uma grade de setas com `opacity=0.4` como pano de fundo, deslocada para baixo com `y_range=[-3.3, 0.7, 0.8]` para deixar espaço para as três linhas do cabeçalho; o ponto vermelho fica em `[1.5, -2.2]`, onde as setas apontam sempre para cima e para a esquerda, de modo que o fluxo é fácil de seguir.

`vf.nudge(dot, dt=1, substeps=20)` é **disparo único**: o ponto salta ao longo das setas direto para a nova posição acima e à esquerda, então um segmento laranja é desenhado manualmente a partir do início para marcar o deslocamento desse passo.

Em seguida, `add_updater(vf.get_nudge_updater(speed=1))` muda para o modo contínuo; o ponto vermelho continua fluindo para cima e para a esquerda ao longo das mesmas linhas de campo (acompanhando a direção das setas e nunca saindo do quadro), e uma única chamada a `clear_updaters()` o congela.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> Nota:
>
> - `nudge` em si **não produz animação** (o ponto teleporta); se você quer que o processo seja visível, adicione sua própria anotação `Line` ou mude para um updater.
> - Com `substeps=1` o RK4 degenera para uma única amostra; um `dt` grande facilmente ultrapassa o alvo, então animações costumam usar `dt=1, substeps=20`, um "empurrão grande e rápido".
> - Depois que o updater contínuo é anexado, **o ponto se move enquanto o quadro continuar sendo renderizado** — lembre-se sempre de `clear_updaters()`.

### start_submobject_movement / stop_submobject_movement — deriva de grupo

Chame `start_submobject_movement(speed=...)` em um `ArrowVectorField` inteiro (`StreamLines` se comporta da mesma forma) e cada uma de suas setas deriva ao longo do campo individualmente; `stop_submobject_movement()` as congela nas posições atuais. O exemplo desloca o campo para baixo e usa `speed=0.6`, mantendo a deriva abaixo das legendas e dentro do quadro.

#### Exemplo: deriva de grupo de submobjects

Uma grade de setas verdes um pouco mais esparsa (`y_range=[-2.6, 0.4, 1.0]`, deslocada para baixo como um todo): após `start_submobject_movement(speed=0.6)` todas as setas derivam juntas ao longo do campo por 2 segundos, então `stop_submobject_movement()` as congela.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo de assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo surge com fade vindo de baixo
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # função do campo
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # uma grade de setas verdes um pouco mais esparsa
        win.play(FadeIn(vf), run_time=1.0)   # o campo de setas inteiro surge com fade
        vf.start_submobject_movement(speed=0.6)   # parâmetro "speed": todas as setas derivam juntas ao longo do campo
        win.play(Wait(2.0))   # deriva por 2.0 segundos
        vf.stop_submobject_movement()   # para na posição atual
        win.play(Wait(2.8))   # espera 2.8 s
        win.close()   # fecha a janela RTM
```

O que este código faz: ele amplia o passo da grade para 1.5 e colore o campo inteiro de verde, obtendo um arranjo esparso de setas. `start_submobject_movement(speed=0.6)` anexa um updater ao longo do campo a **cada seta**, então em 2 segundos o campo inteiro deriva em uníssono como se fosse soprado pelo vento, e uma única chamada a `stop_submobject_movement()` congela todas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> Nota:
>
> - Este método move os submobjects do próprio objeto de campo (cada `Vector`); ele **não** faz um mobject arbitrário seguir junto — para empurrar outra coisa, use `nudge` / `get_nudge_updater`.
> - Chamá-lo de novo substitui o updater antigo; ele só pode ser parado com `stop_submobject_movement()`, e `clear_updaters()` não tem efeito sobre ele.

---

Veja também: [StreamLines](02b-StreamLines.md) · [Graph and DiGraph](01-Teoria-dos-grafos-Graph-e-DiGraph.md) · [Graph Editing and Layout](01b-Edição-de-grafos-e-transformações-de-layout.md)
