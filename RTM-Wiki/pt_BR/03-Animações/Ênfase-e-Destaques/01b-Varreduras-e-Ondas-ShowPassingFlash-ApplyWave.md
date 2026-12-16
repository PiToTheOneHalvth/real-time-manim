# Varreduras e Ondas (ShowPassingFlash, ApplyWave)

Três animações de "luzes em movimento / perturbação": um feixe que varre ao longo de um contorno e uma ondulação que atravessa um objeto.

## Parâmetros

### `ShowPassingFlash` 

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

Cada quadro mostra apenas um pequeno "feixe deslizante" que varre ao longo do contorno (em vez de desenhá-lo gradualmente); ao terminar, o objeto é tratado de acordo com `remover`. Bom para dar a um contorno ou curva um efeito de "energia fluindo". **Herda** `ShowPassingFlash(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (obrigatório) | o objeto vetorial sendo varrido |
| `time_width` | `float` | `0.1` | o comprimento do feixe como fração de todo o contorno (`1` = um contorno inteiro, `2` = o dobro do comprimento) |
| `run_time` | `float` | `1.0` | a duração |
| `remover` | `bool` | `True` | se o objeto deve ser removido da cena ao terminar. Desde 2026-10-16, **é possível passar `False` explicitamente** (antes sempre `True`): com `False`, o objeto permanece na cena e seu contorno completo é restaurado |
| `**kwargs` | … | — | parâmetros comuns de `Animation` (`rate_func`, `lag_ratio`, …) |

> **Retorna**: uma instância de `ShowPassingFlash`.

Em uma linha:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth` 

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

Reproduz `n_segments` `ShowPassingFlash` com largura de contorno decrescente e largura de feixe decrescente empilhadas em conjunto, produzindo uma varredura cuja "cauda de cometa se afina gradualmente" (esta classe **não tem docstring**; isto foi montado a partir do código-fonte). **Herda** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (obrigatório) | o objeto vetorial sendo varrido |
| `n_segments` | `int` | `10` | o número de segmentos |
| `time_width` | `float` | `0.1` | a largura inicial do feixe |
| `remover` | `bool` | `True` | se deve ser removido ao terminar |
| `**kwargs` | … | — | repassados para o `ShowPassingFlash` de cada segmento (seu `time_width` é removido primeiro) |

> **Retorna**: uma instância de `ShowPassingFlashWithThinningStrokeWidth`.

Em uma linha:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave` 

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

Envia uma **ondulação através do objeto**, deslocando periodicamente seu conjunto de pontos ao longo de uma direção e depois restaurando-o (a forma acaba totalmente recuperada); `ripples` controla o número de cristas, e `time_width` controla o comprimento da onda em relação à largura do objeto. **Herda** `ApplyWave(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo perturbado |
| `direction` | `Vector3DLike` | `UP` | a direção na qual a onda empurra os pontos (ela é normalizada) |
| `amplitude` | `float` | `0.2` | o deslocamento máximo |
| `wave_func` | `RateFunction` | `smooth` | a função de forma de uma única crista |
| `time_width` | `float` | `1` | o comprimento da onda como fração da largura do objeto |
| `ripples` | `int` | `1` | o número de ondulações |
| `run_time` | `float` | `2` | a duração |
| `**kwargs` | … | — | parâmetros comuns de `Animation`. O `ApplyWave` do próprio RTM **não tem `apply_function_kwargs`** (ele não é uma subclasse de `Homotopy`, então esse kwarg é engolido por `**kwargs` e não tem efeito) |

> **Retorna**: uma instância de `ApplyWave`.

Em uma linha:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### Exemplo: ShowPassingFlash / cauda de cometa que se afina / ApplyWave demonstrados item a item

O clipe da página demonstra ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave nessa ordem, um segmento cada, com cada parâmetro rotulado na tela.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #title usa apenas ASCII: o fallback de fonte permanece confiável em ambos os mecanismos
        win.play(Write(title), run_time=1.5)

        # —— etapa 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # parâmetro mobject ✓
                time_width=0.5,                          # parâmetro time_width=0.5 ✓ (padrão 0.1: o feixe cobre 50% de todo o contorno)
                run_time=2.5,                            # parâmetro **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # A versão do RTM usa remover=True por padrão, removendo o mobject da cena quando termina, então o pentágono não recebe FadeOut novamente
        #(desde 2026-10-16 remover pode ser passado como False explicitamente, deixando o objeto na cena).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— etapa 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # parâmetro vmobject ✓
                n_segments=12,                           # parâmetro n_segments=12 ✓ (padrão 10)
                time_width=0.15,                         # parâmetro time_width=0.15 ✓ (padrão 0.1)
                remover=True,                            # parâmetro remover=True ✓ (o padrão, passado explicitamente)
                run_time=2.9,                            # parâmetro **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— etapa 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # parâmetro mobject ✓
                direction=UP,                            # parâmetro direction=UP ✓ (explícito: a direção em que a onda empurra)
                amplitude=0.35,                          # parâmetro amplitude=0.35 ✓ (padrão 0.2)
                wave_func=smooth,                        # parâmetro wave_func=smooth ✓ (a forma de uma única crista)
                time_width=1,                            # parâmetro time_width=1 ✓ (a fração do comprimento de onda)
                ripples=3,                               # parâmetro ripples=3 ✓ (padrão 1)
                run_time=3.2,                              # parâmetro run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: primeiro escreve o título e depois demonstra três segmentos.

- Segmento 1: um pentágono cinza-escuro; `ShowPassingFlash` varre um feixe que cobre 50% de todo o contorno uma vez ao redor de suas bordas (1,6 s).
- Segmento 2: um anel azul; `ShowPassingFlashWithThinningStrokeWidth` empilha 12 varreduras com largura de contorno decrescente para produzir uma "cauda de cometa que se afina".
- Segmento 3: o texto amarelo "WaveWaveWave"; `ApplyWave` envia 3 cristas através dele de baixo para cima, e a forma é totalmente restaurada ao terminar.

Cada segmento limpa o palco ao terminar; a janela fecha no final.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> Nota:
>
> - O `remover` de `ShowPassingFlash` tem padrão `True` (por compatibilidade retroativa): ao terminar, o objeto **é removido da cena** (o exemplo usa o padrão, então o pentágono não recebe `FadeOut` novamente); com `remover=False` explícito, o objeto permanece na cena e seu contorno completo é restaurado (`_restore_full_stroke`).
> - O `time_width`/`ripples` de `ApplyWave` são ambos relativos à **largura** do objeto; use os mesmos parâmetros em um objeto mais largo e a onda fica mais plana.

Não demonstrado: o comportamento de "restaurar o contorno completo" (`remover=False`) de `ShowPassingFlash` após ele terminar — isso está implementado (o parâmetro `remover` foi concluído em 2026-10-16, teste `tests/test_gap_indication_fade.py`): com `remover=True` (o padrão), `clean_up_from_scene` remove o pentágono da cena; o exemplo demonstra apenas a varredura em si, então esta página ainda não tem vídeo com `remover=False`.
Veja também: [Indicate e Flash](01-Indicate-e-Flash-Indicate-Flash-Blink.md), [Circumscribe e Focus](02-Circumscribe-e-Focus-Circumscribe-FocusOn-Wiggle.md), [Núcleo de Transform](../Transformações/01-Núcleo-de-transformação-transformar-A-em-B.md)
