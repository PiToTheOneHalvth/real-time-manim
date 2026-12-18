# Circumscribe e Focus (Circumscribe, FocusOn, Wiggle)

Três animações de atenção: um quadro temporário desenhado ao redor de um objeto, um brilho encolhendo até um foco e uma rápida "sacudida" de um objeto.

## Parâmetros

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**Desenha um quadro temporário ao redor do objeto e depois o apaga**; **observe que `shape` recebe uma classe, não uma instância**.

As duas versões validam `shape` de maneiras diferentes:

- A **versão CE** aceita apenas `Rectangle` / `Circle` e lança `ValueError("shape should be either Rectangle or Circle.")` para qualquer outra coisa.
- **A versão própria da RTM não lança**: `shape is Rectangle` passa por `SurroundingRectangle`, e **todo o resto é tratado como `Circle`** (passar um `Dot` ou algo parecido desenha um círculo silenciosamente).

**Herda** `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (a cadeia própria da RTM é isomórfica à da CE).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo circulado |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | a **classe** de forma do quadro (`Rectangle` ou `Circle`) |
| `fade_in` | `bool` | `False` | o quadro aparece com fade in (e a direção do desenho é invertida) |
| `fade_out` | `bool` | `False` | o quadro desaparece com fade out |
| `time_width` | `float` | `0.3` (padrão sentinela) | agora conectado (2026-10-16, teste `tests/test_gap_indication_fade.py`): quando passado **explicitamente** (incluindo um `0.3` explícito), o ramo sem fade muda para a semântica de feixe do `ShowPassingFlash` (apenas um pequeno trecho de largura `time_width` é aceso a cada quadro); **quando não é passado, mantém o antigo desenho progressivo do `Create`** (as renderizações existentes permanecem inalteradas quadro a quadro; o padrão é identificado por um objeto sentinela e `signature` ainda imprime `0.3`); o ramo `fade_in`/`fade_out=True` **ignora** este parâmetro (ambos os exemplos desta página usam o ramo de fade) |
| `buff` | `float` | `SMALL_BUFF` | o espaço entre o quadro e o objeto |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | a cor do quadro. A versão própria da RTM escreve `None` como padrão e recorre internamente ao **`YELLOW`** do manim (no lado cremoso) |
| `run_time` | `float` | `1` | a duração total (no modo fade ela é dividida igualmente entre as duas metades) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | a largura da linha do quadro |
| `**kwargs` | … | — | repassados para a `Succession` interna e suas subanimações |

> **Retorna**: uma instância de `Circumscribe`.

Resumo em uma linha:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

Um efeito de "foco" em que **um grande brilho encolhe até o ponto alvo** e deixa um pequeno ponto brilhante (internamente, ele primeiro constrói um `Dot` grande com raio = raio da tela, depois o transforma em um pequeno ponto preso ao alvo); ele é removido automaticamente quando termina (`remover=True`). **Herda** `FocusOn(Transform)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (obrigatório) | o ponto de foco; quando um mobject é fornecido, seu centro é usado |
| `opacity` | `float` | `0.2` | a opacidade do brilho após o foco |
| `color` | `ParsableManimColor` | `GREY` | a cor do brilho |
| `run_time` | `float` | `2` | a duração |
| `**kwargs` | … | — | parâmetros comuns de `Transform`/`Animation` |

> **Retorna**: uma instância de `FocusOn`.

Resumo em uma linha:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

O objeto **escala levemente e balança para a esquerda e para a direita `n_wiggles` vezes** no lugar, depois retorna ao normal (usando a rate function `wiggle`), como se recebesse uma "sacudida"; a diferença em relação a `ApplyWave` é que `Wiggle` balança o objeto inteiro enquanto `ApplyWave` propaga uma onda por seu interior. **Herda** `Wiggle(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto sendo sacudido |
| `scale_value` | `float` | `1.1` | o aumento temporário de escala |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | o ângulo de um único balanço |
| `n_wiggles` | `int` | `6` | o número de balanços |
| `scale_about_point` | `Point3DLike \| None` | `None` | o centro de escala; `None` usa o centro do objeto |
| `rotate_about_point` | `Point3DLike \| None` | `None` | o centro de rotação; `None` usa o centro do objeto |
| `run_time` | `float` | `2` | a duração |
| `**kwargs` | … | — | parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `Wiggle`.

Resumo em uma linha:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### Exemplo: ambos os quadros de Circumscribe / FocusOn / Wiggle demonstrados item a item

O clipe da página demonstra Circumscribe (retângulo) → Circumscribe (círculo) → FocusOn → Wiggle nessa ordem, um segmento cada, com todos os parâmetros rotulados na tela.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado pelo __main__ no final do arquivo


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #title usa apenas ASCII: o fallback de fonte permanece confiável nos dois motores
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— etapa 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # parâmetro mobject ✓
            shape=Rectangle,                         # parâmetro shape=Rectangle (uma classe, não uma instância) ✓
            fade_in=False,                           # parâmetro fade_in=False ✓
            fade_out=True,                           # parâmetro fade_out=True ✓ (padrão False: o quadro desaparece com fade out)
            time_width=0.3,                          # parâmetro time_width=0.3 (aqui fade_out=True: o ramo de fade ignora este parâmetro)
            buff=SMALL_BUFF,                         # parâmetro buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # parâmetro color=PURE_YELLOW ✓
            run_time=2.5,                            # parâmetro run_time=1.6 ✓ (o modo fade o divide igualmente entre as duas metades)
            stroke_width=6,                          # parâmetro stroke_width=6 ✓ (padrão 4)
        )
        # adiciona o rótulo lbl à cena manualmente (o .mobject de Circumscribe é None e não carrega texto);
        # desde 2026-10-16 o quadro _frame também é trazido para a cena automaticamente pela "apresentação agrupada de subanimações" da camada de play,
        # então o self.add aqui se torna um fallback idempotente; clean_up_from_scene ainda remove _frame quando termina.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— etapa 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # parâmetro mobject ✓
            shape=Circle,                            # parâmetro shape=Circle ✓ (padrão Rectangle)
            fade_in=True,                            # parâmetro fade_in=True ✓ (padrão False: o quadro aparece com fade in)
            buff=0.18,                               # parâmetro buff=0.18 ✓ (padrão SMALL_BUFF)
            color=TEAL,                              # parâmetro color=TEAL ✓ (padrão PURE_YELLOW)
            stroke_width=6,                          # parâmetro stroke_width=6 ✓
            run_time=2.5,                            # parâmetro run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— etapa 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # parâmetro focus_point (passar um mobject → seu centro) ✓
                opacity=0.4,                           # parâmetro opacity=0.4 ✓ (padrão 0.2)
                color=PURPLE,                          # parâmetro color=PURPLE ✓ (padrão GREY)
                run_time=2.3,                          # parâmetro run_time=1.4 ✓ (padrão 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— etapa 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # parâmetro mobject ✓
                scale_value=1.35,                      # parâmetro scale_value=1.35 ✓ (padrão 1.1)
                rotation_angle=0.03 * TAU,             # parâmetro rotation_angle=0.03*TAU ✓ (padrão 0.01*TAU)
                n_wiggles=4,                           # parâmetro n_wiggles=4 ✓ (padrão 6)
                scale_about_point=None,                # parâmetro scale_about_point=None ✓ (usa o centro do objeto)
                rotate_about_point=None,               # parâmetro rotate_about_point=None ✓ (usa o centro do objeto)
                run_time=2.5,                          # parâmetro run_time=1.6 ✓ (padrão 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: ele escreve o título, posiciona um texto verde "Circumscribe" e então demonstra quatro segmentos.

- Segmento 1: um quadro retangular amarelo é desenhado e então desaparece com fade out (`fade_out=True`), circulando o texto.
- Segmento 2: um quadro circular azul-petróleo aparece com fade in e depois é apagado (`fade_in=True` + `shape=Circle`).
- Segmento 3: um grande brilho roxo encolhe até um pequeno ponto (`FocusOn`, `opacity=0.4`).
- Segmento 4: o texto "Wiggle" é ampliado em 1,35× como um todo e balança 4 vezes antes de voltar ao normal.

`self.add(lbl, cs1._frame)` é o que traz o **rótulo** para a cena (o `.mobject` de `Circumscribe` é `None` e não carrega texto), enquanto o quadro interno é apresentado automaticamente pela camada de play (o comentário do código explica o motivo).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> Nota:
>
> - `shape` recebe uma **classe** (`Rectangle` / `Circle`), não uma instância; quando você passa **qualquer outra classe**, a **versão CE lança `ValueError`** enquanto a **versão própria da RTM não lança** (qualquer coisa que não seja `Rectangle` desenha um círculo como `Circle`, veja a tabela de parâmetros).
> - O `.mobject` de `Circumscribe` é `None` e **não carrega o texto sendo circulado**, então o exemplo adiciona o rótulo à cena manualmente com `self.add(lbl, ...)`; desde a "apresentação agrupada de subanimações" de 2026-10-16 (em que `_ensure_animated_present` percorre uma camada dos mobjects das `animations`) o quadro interno `_frame` também é trazido para a cena automaticamente, então `self.add(cs1._frame)` se tornou um **fallback idempotente** — parece igual com ou sem adicioná-lo, e `clean_up_from_scene` limpa `_frame` quando termina.
> - `FocusOn` se remove quando termina (`remover=True`), então não é preciso aplicar `FadeOut` nele.

Veja também: [Indicate e Flash](01-Indicate-e-Flash-Indicate-Flash-Blink.md), [Varreduras e Ondas](01b-Varreduras-e-Ondas-ShowPassingFlash-ApplyWave.md), [A Família Grow](../Crescimento/01-Grow-a-família-Grow-a-partir-de-um-ponto-centro-borda.md)
