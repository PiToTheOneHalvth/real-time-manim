# StreamLines

Espalha "partículas de teste" em uma grade, integra suas trajetórias ao longo do campo com o método de Euler e as desenha como curvas suaves que mostram a direção do fluxo num relance; por padrão, as cores são amostradas do gradiente de acordo com a intensidade do campo. **A construção simula cada traçado completo**, portanto um `virtual_time` maior torna a construção mais lenta. O RTM não tem um renderizador dedicado de linhas de corrente; ele passa pelo fallback vetorial genérico. Nos testes, a criação linha a linha, o fluxo contínuo e o encerramento suave funcionam (veja os exemplos abaixo).

## class StreamLines (renderização de fallback vetorial genérico do RTM)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### Parâmetros

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | `Callable` | obrigatório | função de campo |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | mesmo que `ArrowVectorField` | mesmo que acima | relacionado a cores |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | a **área de geração** das partículas (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | linhas de corrente 3D |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | amplitude do jitter aleatório por ponto de geração (para evitar um aspecto perfeitamente regular) |
| `n_repeats` | `int` | `1` | quantas partículas gerar por ponto de geração |
| `dt` | `float` | `0.05` | passo de integração; menor = trajetórias mais precisas |
| `virtual_time` | `float` | `3` | a "duração" simulada de cada linha de corrente; maior = linhas mais longas e construção mais lenta |
| `max_anchors_per_line` | `int` | `100` | máximo de âncoras por linha; o excesso é dizimado (reduz a complexidade, não o comprimento) |
| `padding` | `float` | `3` | distância que uma partícula pode sair da caixa de geração antes de terminar |
| `stroke_width` | `float` | `1` | largura da linha |
| `opacity` | `float` | `1` | opacidade |
| `**kwargs` | - | - | repassado para `VectorField` |

**Retorna** um `StreamLines`; cada linha de corrente é armazenada no atributo `stream_lines`.

### Métodos de animação

| Assinatura | Frequência | Efeito |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | desenha as linhas de corrente uma a uma em **ordem aleatória**; `run_time` tem como padrão `virtual_time`, `lag_ratio` tem como padrão `run_time/2/número de linhas` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | inicia a animação de **fluxo contínuo** (anexa um updater, sem valor de retorno); `warm_up=True` primeiro acende as linhas uma a uma, e `time_width` é a proporção de cada linha visível de uma vez |
| `end_animation() -> AnimationGroup` | 🔴 | encerra suavemente a animação contínua (levanta `ValueError` se `start_animation` não foi chamado); retorna uma animação reproduzível |

#### Exemplo: create desenha as linhas uma a uma em ordem aleatória

Um campo `sx*sin + sy*cos` com grade de geração `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, passo 0.9, deslocado para baixo como um todo para não invadir o cabeçalho. Verde-azulado (teal) uniforme, largura de linha 4, `padding=0.45`, teto de 50 âncoras e `virtual_time=3.0` dão linhas de corrente contínuas mais longas e suaves; `sl.create(run_time=2.3)` desenha as linhas uma a uma em ordem aleatória.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo aparece com fade vindo de baixo
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # função de campo
        sl = StreamLines(
            func,                                   # parâmetro "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # desenha as linhas uma a uma em ordem aleatória
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: no momento da construção, a trajetória completa de cada linha de corrente já está integrada. `virtual_time=3.0` simula 3 segundos virtuais para trajetórias mais longas, e `max_anchors_per_line=50` mantém os arcos suaves (mais âncoras deixam a construção mais lenta); `padding=0.45` permite que as linhas se estendam um pouco para fora da caixa de geração em vez de serem cortadas na borda.

Em seguida, `sl.create(run_time=2.3)` desenha essas curvas uma a uma em **ordem aleatória** — o `lag_ratio` padrão as distribui automaticamente como `run_time/2/número de linhas`, dando a todo o segmento um ritmo de crescimento escalonado.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> Nota:
>
> - O `run_time` de `create()` **tem como padrão `virtual_time`** — deixe-o de fora e o desenho parecerá uma espera de 3 segundos.
> - Um `virtual_time` maior torna a construção mais lenta (todo o traçado é integrado na criação); para campos grandes, reduza-o primeiro, ou reduza `max_anchors_per_line`.

#### Exemplo: fluxo contínuo com start_animation / end_animation

As mesmas linhas de corrente são primeiro desenhadas com `create`; em seguida, `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` anexa o fluxo contínuo e, após 3.2 segundos, `win.play(sl.end_animation(), ...)` o encerra suavemente.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # rótulo da assinatura
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # o rótulo aparece com fade vindo de baixo
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # função de campo
        sl = StreamLines(
            func,                                   # parâmetro "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # desenha as linhas de corrente primeiro
        self.add(sl)   # coloca o próprio "sl" na cena: o updater vive nele, e sem o add o campo inteiro fica preto
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # parâmetros "flow_speed" / "time_width"
        win.play(Wait(3.2))   # o ponto de luz continua fluindo pelas linhas por 3.2 segundos
        win.play(sl.end_animation(), run_time=1.2)   # encerra suavemente a animação contínua
        win.close()   # fecha a janela RTM
```

O que este código faz: `start_animation` **anexa um updater diretamente** (não tem valor de retorno e não pode ser passado para `play` sozinho), então basta chamá-lo antes de `win.play(Wait(3.2))`.

Cada um dos três parâmetros cuida de uma coisa:

- `flow_speed=1.5` decide quão rápido o ponto de luz viaja;
- `time_width=0.5` decide que fração de cada linha fica acesa de uma vez;
- `warm_up=False` pula o "aquecimento linha a linha" e flui imediatamente.

Por fim, `end_animation()` retorna uma animação reproduzível que suaviza a saída do efeito contínuo.

A linha `self.add(sl)` no meio não pode ser omitida: `create` coloca apenas **cada linha individual** na cena; o grupo `sl` em si não está na cena, mas o updater vive no `sl`. Sem adicioná-lo, `begin()` já reduziu as linhas a vazio e o updater nunca executa, então o quadro fica todo preto (medido igualmente nos dois motores).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> Nota:
>
> - `end_animation()` levanta `ValueError` quando `start_animation` **nunca foi chamado**; por outro lado, apenas `start_animation` sem encerrar também renderiza bem (o quadro apenas permanece no estado de fluxo), mas o par deve aparecer junto para explicar adequadamente esse par de API.
> - Durante a animação contínua os pontos de luz continuam se movendo através de `Wait`, então o conteúdo do quadro difere de quadro para quadro; a fase dos pontos de luz pode diferir ligeiramente entre os dois motores — isso é normal.
> - **A armadilha mais fatal é esquecer `self.add(sl)`** — o sintoma é que todo o campo de linhas de corrente desaparece quando o fluxo começa, sem nenhum erro.

---

Veja também: [Campos Vetoriais e Linhas de Corrente](02-Campos-vetoriais-ArrowVectorField-e-VectorField.md) · [Grafo e DiGraph](01-Teoria-dos-grafos-Graph-e-DiGraph.md) · [Edição e Layout de Grafos](01b-Edição-de-grafos-e-transformações-de-layout.md)
