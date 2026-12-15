# Grow: a família Grow (a partir de um ponto / centro / borda)

Na implementação RTM-native, toda a família herda de `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`, com um significado compartilhado: **crescer a partir do tamanho zero em um ponto dado**, opcionalmente definindo a cor inicial como `point_color`. Os três membros diferem apenas em "de onde crescem": um ponto dado, o próprio centro do objeto, ou uma borda da caixa delimitadora.

## Parâmetros

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

O objeto aparece escalando de **um ponto dado** até seu tamanho total (o estado inicial faz `scale(0)` no objeto e `move_to(point)`); esta é a forma genérica da família, e `point` pode ser uma coordenada ou um mobject.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que aparece |
| `point` | `Point3DLike` | — (obrigatório) | a origem do crescimento. **aceita** um array de coordenadas (ex.: `ORIGIN`) ou um mobject (seu centro é tomado) |
| `point_color` | `ParsableManimColor \| None` | `None` | cor inicial; `None` mantém a cor própria do objeto (sem diferença de não passar nada). **aceita** qualquer cor |
| `**kwargs` | `Any` | — | parâmetros comuns de `Animation` (`run_time=1.0`, `rate_func`…). A família Grow RTM-native **não é uma subclasse de `Transform`**: `path_arc` / `path_func` passados são engolidos por `**kwargs` e **não fazem absolutamente nada** — para personalizar o caminho de entrada, use `Transform` ou `MoveAlongPath` (veja [Núcleo do Transform](../Transformações/01-Núcleo-de-transformação-transformar-A-em-B.md)) |

> **Retorna**: uma instância de `GrowFromPoint`.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

Cresce a partir do **próprio centro** do objeto; uma das animações de entrada mais usadas (ela soa mais sólida que `FadeIn`). `point` é fornecido automaticamente a partir do centro.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que aparece |
| `point_color` | `ParsableManimColor \| None` | `None` | cor inicial; `None` mantém a cor própria do objeto |
| `**kwargs` | `Any` | — | o mesmo que `GrowFromPoint` (`point` é fornecido automaticamente a partir do centro) |

> **Retorna**: uma instância de `GrowFromCenter`.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

Cresce a partir de **uma borda** da caixa delimitadora do objeto (o ponto crítico na direção de `edge`); bom para gráficos de barras e para rótulos que se desdobram a partir de uma borda.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que aparece |
| `edge` | `Vector3DLike` | — (obrigatório) | a direção da borda a partir da qual crescer. **aceita** vetores de direção como `DOWN`/`RIGHT`/`UR` |
| `point_color` | `ParsableManimColor \| None` | `None` | cor inicial; `None` mantém a cor própria do objeto |
| `**kwargs` | `Any` | — | o mesmo que `GrowFromPoint` |

> **Retorna**: uma instância de `GrowFromEdge`.

#### Exemplo: três origens de crescimento, Ponto / Centro / Borda

`GrowFromPoint` (duas origens: a coordenada `point=ORIGIN` e `point=another mobject` / `point_color=RED` e `BLUE`), `GrowFromCenter` (`point_color=GREEN`) e `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`).

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetro w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: cresce a partir de um ponto dado (point pode ser uma coordenada ou um mobject) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # parâmetro mobject=sq
                sq,
                ORIGIN,                              # parâmetro point=ORIGIN (uma coordenada como origem)
                point_color=RED,                     # parâmetro point_color=RED (a origem é vermelha)
                run_time=2.1,                        # parâmetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # parâmetro mobject=tri
                tri,
                anchor,                              # parâmetro point=outro mobject (seu centro é tomado)
                point_color=BLUE,                    # parâmetro point_color=BLUE
                run_time=2.1,                        # parâmetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: cresce a partir do centro do próprio objeto ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # parâmetro mobject
                ci,                                 # (point é fornecido automaticamente a partir do próprio centro)
                point_color=GREEN,                  # parâmetro point_color=GREEN
                run_time=2.1,                       # parâmetro **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: cresce a partir de uma borda da caixa delimitadora ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # parâmetro mobject
                rect,
                RIGHT,                              # parâmetro edge=RIGHT (cresce a partir da borda direita)
                point_color=ORANGE,                 # parâmetro point_color=ORANGE
                run_time=2.1,                       # parâmetro **kwargs(run_time)
            ),
            run_time=2.1,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(l3, rect)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: três segmentos em sequência.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` faz o quadrado azul crescer a partir do centro do quadro (uma coordenada como origem) com um gradiente vermelho; em seguida, `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` faz o triângulo vermelho crescer a partir do ponto cinza `anchor` (um mobject como origem, seu centro é tomado).
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` faz o círculo verde crescer a partir do próprio centro.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` faz a barra laranja crescer a partir da borda direita de sua caixa delimitadora.

Entre os segmentos, o rótulo e o objeto desaparecem juntos, mantendo o quadro limpo.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> Nota:
>
> - `point_color=None` (o padrão) é exatamente o mesmo que não passá-lo, ambos mantendo a cor própria do objeto; se você quiser o efeito de "origem recolorida", forneça uma cor explícita.
> - Quando `point` é um mobject, seu **centro** é tomado, então não passe um que ainda não foi posicionado.

---

Veja também: [Setas e crescimento spin-in](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Ênfase e flash](../Ênfase-e-Destaques/01-Indicate-e-Flash-Indicate-Flash-Blink.md) · [Núcleo do Transform](../Transformações/01-Núcleo-de-transformação-transformar-A-em-B.md)
