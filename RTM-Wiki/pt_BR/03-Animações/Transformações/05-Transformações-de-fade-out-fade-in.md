# Transformações de fade-out / fade-in

A transformação de "trocar as coisas" em que a origem desaparece com fade-out e o destino aparece com fade-in — boa quando as formas diferem muito e um `Transform` se transformaria em uma bagunça borrada. Esta página também aborda `TransformAnimations`, que interpola **as duas animações em si** entre si.

## Parâmetros

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**A origem desaparece com fade-out enquanto o destino aparece com fade-in**, e o destino é esticado / escalado para o tamanho da origem e depois restaurado; ao terminar, a origem retorna à sua forma original e é removida, e o destino entra na cena.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | a origem (restaurada e removida da cena ao terminar) |
| `target_mobject` | `Mobject` | — (obrigatório) | o destino (adicionado à cena ao terminar) |
| `stretch` | `bool` | `True` | se deve esticar o destino para o tamanho da origem |
| `dim_to_match` | `int` | `1` | usado quando `stretch=False`: `0/1/2` correspondem ao comprimento ao longo de x/y/z, respectivamente |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `FadeTransform` (subclasse de `FadeTransform(Transform)`).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

Igual ao `FadeTransform`, mas faz fade cruzado submobject por submobject (os submobjects dos dois lados são pareados um a um), em vez de substituir o todo — para casos em que "a estrutura geral permanece, apenas cada peça é trocada". Na construção, ele chama `align_submobjects` primeiro para alinhar as contagens dos dois lados.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | a origem (restaurada e removida da cena ao terminar) |
| `target_mobject` | `Mobject` | — (obrigatório) | o destino (adicionado à cena ao terminar) |
| `stretch` | `bool` | `True` | se deve esticar o destino para o tamanho da origem |
| `dim_to_match` | `int` | `1` | usado quando `stretch=False`: `0/1/2` correspondem ao comprimento ao longo de x/y/z, respectivamente |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `FadeTransformPieces`. **Desde 2026-10-16 o construtor aceita `run_time=`** (`AnimationGroup` ganhou os parâmetros `run_time=` / `group=`), então `run_time` / `rate_func` podem ir no **construtor** ou no **nível do play**. O exemplo desta página mantém a forma no nível do play (os clipes renderizados correspondem a esta versão), e os comentários no código registram esse histórico.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

Interpola **as duas animações em si** entre si (executa `start_anim` e `end_anim` ao mesmo tempo e transforma os conjuntos de pontos dos dois mobjects um no outro). A origem está marcada como `TODO, this may be deprecated`; quando você precisa de uma "transição entre animações", normalmente troque para `AnimationGroup` + `lag_ratio` ou `Succession`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (obrigatório) | a animação inicial |
| `end_anim` | `Animation` | — (obrigatório) | a animação final |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | uma rate function que comprime o progresso para o meio |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | quando omitido, usa a maior das durações das duas animações |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `TransformAnimations` (subclasse de `TransformAnimations(Transform)`).

## Exemplos

#### Exemplo: FadeTransform / FadeTransformPieces / TransformAnimations

Exemplo específico da página (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- duas combinações de `FadeTransform`: o padrão `stretch=True`; e `stretch=False + dim_to_match=0` para corresponder ao comprimento apenas ao longo de x.
- `FadeTransformPieces` pareia submobjects peça por peça (o exemplo passa `run_time` / `rate_func` no nível do play — após 2026-10-16, o `run_time=` do construtor também é suportado, então as duas formas são equivalentes).
- `TransformAnimations` interpola as duas sub-animações nativas `MCreate` / `MFadeOut` entre si (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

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
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
    Create as MCreate, FadeOut as MFadeOut, TransformAnimations,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations é uma animação nativa do ManimCE (a RTM não a reescreveu; ela é exportada junto com a RTM);
# e ela precisa de sub-animações nativas (chama set_run_time / starting_mobject), então as sub-animações também são importadas sob aliases nativos
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. FadeTransform: a origem desaparece com fade-out enquanto o destino aparece com fade-in (e é esticado para o tamanho da origem) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # coloque o objeto de origem na cena primeiro
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # parâmetros stretch / dim_to_match ✓
                          run_time=2.0),                               # parâmetro run_time ✓
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=1.0)

        # --- 2. FadeTransform: dim_to_match só tem efeito quando stretch=False (0 = corresponder ao longo de x) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # parâmetros stretch=False / dim_to_match=0 ✓
                          run_time=2.0),
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=1.0)

        # --- 3. FadeTransformPieces: os submobjects são pareados um a um e recebem fade cruzado ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        # nota: o exemplo mantém a forma mais antiga - o FadeTransformPieces da RTM é um AnimationGroup,
        #     então run_time / rate_func vão no nível do play (desde 2026-10-16 o construtor também aceita run_time; ambos funcionam).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # parâmetros stretch / dim_to_match ✓
                 run_time=2.4,                                                    # parâmetro run_time ✓ (nível do play)
                 rate_func=smooth)                                               # parâmetro rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=1.0)

        # --- 4. TransformAnimations: as duas animações em si se interpolam entre si ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=2.4,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.2)
        win.play(                                   # as duas animações em si se interpolam entre si
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # parâmetros start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # parâmetro rate_func ✓ (não padrão)
                                run_time=2.4),                      # parâmetro run_time ✓ (não padrão)
            run_time=2.4,
        )

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab4)), run_time=1.2)
        win.close()                                 # parâmetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_05_Fade_Through_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "05-Fade-Through-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

O que este código faz: quatro segmentos.

- (1) um retângulo azul faz fade cruzado para um círculo verde — o fade-out da origem e o fade-in do destino acontecem ao mesmo tempo, e o destino é primeiro esticado para o tamanho da origem e depois restaurado (`stretch=True`).
- (2) mudando para `stretch=False + dim_to_match=0`, o triângulo de destino corresponde ao comprimento apenas ao longo de x e mantém suas próprias proporções de altura.
- (3) `FadeTransformPieces` troca "quadrado + círculo" por "círculo + triângulo" peça por peça — cada submobject é pareado e recebe fade cruzado individualmente, em vez de substituir o grupo inteiro (`run_time` / `rate_func` vão no nível do `play`, veja os comentários do exemplo).
- (4) `TransformAnimations` interpola as animações `Create` e `FadeOut` em si entre si: o quadrado é desenhado enquanto desaparece, com o progresso comprimido para o meio por `squish_rate_func`.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> Nota: `FadeTransform` / `FadeTransformPieces` são importados de `real_time_manim.vulkan_bind` (implementação própria da RTM; o fade cruzado funciona bem nos testes).
>
> `TransformAnimations` é uma animação nativa do ManimCE (a RTM não a reescreveu; ela é exportada junto com `real_time_manim`), e suas sub-animações devem usar a versão nativa (elas precisam de `set_run_time` / `starting_mobject`), então o exemplo importa `MCreate` / `MFadeOut` sob aliases.

Veja também: [Transform central](01-Núcleo-de-transformação-transformar-A-em-B.md) · [Transformações de troca / cópia](04-Transformações-de-troca-cópia.md) · [Estilo no lugar: ShrinkToCenter / FadeToColor](03b-Estilo-no-lugar-ShrinkToCenter-FadeToColor.md)
