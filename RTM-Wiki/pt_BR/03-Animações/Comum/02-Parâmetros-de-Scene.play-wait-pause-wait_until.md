# Parâmetros de Scene.play / wait / pause / wait_until

O ponto de entrada que conduz todas as animações. A cena do RTM não usa o renderizador do manim; a reprodução é uniformemente escrita `win.play(...)` e, para esperar, a forma recomendada é `win.play(Wait(...))`.

## Parâmetros

### `Scene.play` (forma RTM: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*anims` | `Animation` / construtor `.animate` | — | pode ser **vários objetos de animação** (reproduzidos em paralelo, duração total = o maior `run_time`), ou um construtor `.animate`. **Não aceita** um método solto (`win.play(sq.shift, RIGHT)` gera `TypeError`), nem um mobject solto |
| `subcaption` | `str \| None` | `None` | legenda secundária no nível do play: o `win.play` do RTM coleta o texto da legenda secundária em memória, em par com `subcaption_duration`; quando a gravação termina, `export_srt()` grava um `.srt` automaticamente ao lado do mp4 (demonstração em [Legendas secundárias e som](../../01-Cenas-e-Câmeras/Cenas/04-Seções-sublegendas-e-som.md)). Chamar `Scene.add_subcaption` diretamente grava no mesmo armazenamento e também aparece no `.srt` (revisado em 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | quantos segundos cada legenda secundária permanece (usado com `subcaption`; sem vídeo nesta página) |
| `subcaption_offset` | `float` | `0` | deslocamento da legenda secundária em segundos em relação ao início da animação (o mesmo que acima) |
| `**kwargs` | `Any` | — | as palavras-chave que entram em vigor: `run_time=` substitui a duração de **todas** as animações deste play, `rate_func=` substitui a curva de taxa (setattr em cada instância de animação), e `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (desde 2026-10-17; o `apply_*` do manim propaga o ângulo do arco por meio de `play(...)`). Outras palavras-chave (por exemplo, `lag_ratio=` no nível do play) **não são suportadas**: agora elas imprimem um aviso explícito (listando o item não reconhecido + "RTM does not support this parameter") em vez de serem silenciosamente engolidas; escreva o escalonamento no construtor da animação ou em `AnimationGroup` |

> **Retorna**: nada. Ponto-chave: a duração total de um `play` = `max(anim.run_time)`; você pode reproduzir uma lista/gerador de uma vez: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# animação de espera do RTM (importada de real_time_manim.vulkan_bind); os mesmos parâmetros do Wait do manim
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | duração da espera em segundos. **O que pode ser passado**: qualquer número positivo; a forma recomendada é `win.play(Wait(1.2))`, e `Scene.wait(1.2)` é equivalente (internamente reproduz um `Wait`) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | avaliado a cada quadro: chamado uma vez após cada quadro ser desenhado; quando verdadeiro, a espera termina antes do previsto. Mutuamente exclusivo com `frozen_frame=True`; fornecer ambos gera `ValueError`. Veja [Play e wait (capítulo Scene)](../../01-Cenas-e-Câmeras/Cenas/03-Play-e-wait-a-família-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = os updaters não são acionados de forma alguma durante a espera e a imagem fica congelada; `False` = avança quadro a quadro como de costume; `None` (padrão) decide automaticamente — congela quando não há updaters, caso contrário avança |

> **Retorna**: nada.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: uma pausa forçada de quadro parado durante a qual os updaters não são acionados e a imagem fica congelada |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | avaliado a cada quadro; quando a condição é verdadeira, a espera termina imediatamente (sem atingir `max_time`). Só tem efeito durante a reprodução para frente; a extração de quadros com acesso aleatório ainda renderiza a duração completa |
| `max_time` | `float` | `60` | o limite superior da espera; se `stop_condition` se tornar verdadeiro antes, ela não atinge essa duração |

> **Retorna**: nada.

#### Exemplo: parâmetros de paralelismo/substituição de win.play e Wait

Um `play` reproduz várias animações; `run_time=1.6` / `rate_func=linear` no nível do play recebem setattr em cada animação, uma após a outra; em seguida, uma lista é desempacotada com `win.play(*[FadeIn(m) for m in dots])`. Por fim, `win.play(Wait(1.2))` mantém a imagem parada por 1,2 segundos.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— Etapa 1: um play com várias animações + run_time / rate_func no nível do play ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # parâmetro *anims: Create
            FadeIn(ci, scale=0.5),               # parâmetro *anims: FadeIn(scale)
            run_time=1.6,                        # parâmetro **kwargs: run_time (ambas as animações estendidas para 1,6 s)
            rate_func=linear,                    # parâmetro **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— Etapa 2: desempacotando uma lista: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # parâmetro *anims (lista/gerador desempacotado)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— Etapa 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # parâmetro duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: três etapas —

- ① um `win.play` executa `Create(sq)` e `FadeIn(ci, scale=0.5)` ao mesmo tempo, e `run_time=1.6, rate_func=linear` no nível do play estende ambas as animações para 1,6 segundo em velocidade constante (o efeito do setattr em cada uma);
- ② o desempacotamento de uma lista faz seis pontos coloridos aparecerem de uma vez (`*anims` aceita um gerador/lista);
- ③ um triângulo e um rótulo "still for 1.2 seconds" são posicionados, e `win.play(Wait(1.2))` espera os 1,2 segundos completos sem que a imagem se mova.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> Nota: entre as palavras-chave de `win.play(...)`, `run_time` / `rate_func` entram em vigor, e também `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` (desde 2026-10-17; o `apply_*` do manim usa esses para passar o ângulo do arco). Outras palavras-chave imprimem um aviso explícito "RTM does not support this parameter" (não mais engolidas silenciosamente) — se você vir o aviso, verifique se escreveu por engano no nível do play.
>
> Use o `Wait` de `real_time_manim.vulkan_bind`, não o `Wait` do manim.

> **Atualização de 2026-10-16**:
>
> - os três parâmetros `subcaption` no nível do play estão conectados (coleta em memória + `export_srt()`, que grava um `.srt` ao lado do mp4 quando a gravação termina; chamar `Scene.add_subcaption` diretamente grava no mesmo armazenamento, revisado em 2026-10-19);
> - palavras-chave não reconhecidas no nível do play agora imprimem um aviso explícito em vez de serem silenciosamente ignoradas;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, um verdadeiro quadro parado) e `Scene.wait_until` (a condição é avaliada a cada quadro e interrompe quando verdadeira) estão ambos implementados.

Não demonstrado:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — os três parâmetros no nível do play são suportados (coleta em memória + `export_srt`, que grava um `.srt` ao lado do mp4 quando a gravação termina), não demonstrados aqui; veja [Legendas secundárias e som](../../01-Cenas-e-Câmeras/Cenas/04-Seções-sublegendas-e-som.md); chamar `Scene.add_subcaption` diretamente grava no mesmo armazenamento (revisado em 2026-10-19);
- `Scene.pause` / `Scene.wait_until` e `stop_condition` / `frozen_frame` do `Wait` — suportados, não demonstrados aqui; veja [Play e wait (capítulo Scene)](../../01-Cenas-e-Câmeras/Cenas/03-Play-e-wait-a-família-play-wait.md);
- `lag_ratio` no nível do play — sem vídeo: o `win.play` do RTM substitui as palavras-chave `run_time` / `rate_func` (e, desde 2026-10-17, `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`); uma passagem equivocada imprime o aviso "RTM does not support this parameter" (não mais silencioso), e o escalonamento deve ser escrito no construtor da animação ou em `AnimationGroup`.

---

Veja também: [Ciclo de vida e parâmetros comuns](01-Ciclo-de-vida-das-animações-e-parâmetros-comuns-do-construtor.md) · [Sintaxe de .animate](03-Sintaxe-do-.animate-e-generate_target-MoveToTarget.md) · [Play e wait (capítulo Scene)](../../01-Cenas-e-Câmeras/Cenas/03-Play-e-wait-a-família-play-wait.md)
