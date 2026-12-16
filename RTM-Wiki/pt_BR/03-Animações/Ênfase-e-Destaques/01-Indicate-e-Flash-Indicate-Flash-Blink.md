# Indicate e Flash (Indicate, Flash, Blink)

Três animações que atraem brevemente o olhar do espectador para um objeto: ênfase por escala e coloração (`Indicate`), uma faísca irradiante (`Flash`) e piscar ligado/desligado (`Blink`).

## Parâmetros

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

**Aumenta brevemente a escala do objeto, aplica-lhe uma cor de destaque e depois devolve-o ao normal** (`rate_func=there_and_back` garante o movimento de "ir e voltar"); é a animação de "chamar a atenção para aqui" mais utilizada. **Herda de** `Indicate(Animation)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que está a ser destacado |
| `scale_factor` | `float` | `1.2` | o fator de escala durante o destaque |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | a cor durante o destaque (restaurada para a cor original quando termina). A versão própria do RTM usa por padrão o **`YELLOW`** do manim (`#F7D96F`, amarelado em vez de amarelo puro) — as duas versões têm cores padrão diferentes; passe um valor explicitamente para que coincidam |
| `rate_func` | `RateFunction` | `there_and_back` | a curva de progresso de ida e volta |
| `run_time` | `float` | `1.0` (fixo) | o `kwargs.pop('run_time')` do construtor **é descartado por completo**: `Indicate(sq, run_time=3)` não tem efeito e é sempre `1.0`; para alterar a duração só é possível passá-la **ao nível do play** (`win.play(Indicate(...), run_time=1.4)` sobrepõe-se-lhe) |
| `**kwargs` | … | — | parâmetros comuns de `Animation` (`reverse_rate_function`, `name`, …). O `Indicate` próprio do RTM **não é uma subclasse de `Transform`**, por isso passar algo como `path_arc` não tem efeito (é engolido por `**kwargs`) |

> **Retorna**: uma instância de `Indicate`.

Uma linha:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**Irradia um anel de linhas curtas a piscar** para fora a partir de um ponto (cada linha é um `ShowPassingFlash`, combinados por um `AnimationGroup`); `point` pode ser um ponto de coordenadas ou um mobject (o seu centro é tomado automaticamente). **Herda de** `Flash(AnimationGroup)`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (obrigatório) | o centro do flash |
| `line_length` | `float` | `0.2` | o comprimento de cada linha |
| `num_lines` | `int` | `12` | o número de linhas |
| `flash_radius` | `float` | `0.1` | a distância do centro ao início das linhas |
| `line_stroke_width` | `int` | `3` | a largura da linha |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | a cor das linhas |
| `time_width` | `float` | `1` | a largura do feixe passada a `ShowPassingFlash` |
| `run_time` | `float` | `1.0` | a duração |
| `**kwargs` | … | — | armazenados como `animation_config` e passados a cada linha de `ShowPassingFlash` (por exemplo, `rate_func=rush_from`) |

> **Retorna**: uma instância de `Flash`.

Uma linha:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

Faz o objeto **piscar**: mostrado repetidamente durante `time_on` segundos / ocultado durante `time_off` segundos, `blinks` vezes; frequentemente combinado com `TypeWithCursor` para um cursor a piscar (ver [01b-Digitação-com-cursor-TypeWithCursor-UntypeWithCursor](../Texto-e-Números/01b-Digitação-com-cursor-TypeWithCursor-UntypeWithCursor.md)). **Herda de** `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obrigatório) | o objeto que pisca |
| `time_on` | `float` | `0.5` | a duração visível de cada vez |
| `time_off` | `float` | `0.5` | a duração oculta de cada vez |
| `blinks` | `int` | `1` | o número de piscadelas |
| `hide_at_end` | `bool` | `False` | se `True`, fica oculto no final |
| `run_time` | `float` | calculado a partir de `time_on`/`time_off`/`blinks` | `kwargs.pop('run_time')` **é descartado por completo**: a duração real é sempre `blinks × (time_on + time_off)` (`hide_at_end=False` acrescenta mais um `time_on`); passar `run_time=` no construtor não tem efeito |
| `**kwargs` | … | — | encaminhados para o `Succession` interno (exceto `run_time`, ver a linha acima) |

> **Retorna**: uma instância de `Blink`.

Uma linha:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### Exemplo: Indicate / Flash / Blink demonstrados item a item

O clipe da página demonstra Indicate → Flash → Blink nessa ordem, um segmento cada, com todos os parâmetros legendados no ecrã.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ no fim do ficheiro


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parâmetro win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   #o título usa apenas ASCII: o fallback de fontes mantém-se fiável em ambos os motores
        win.play(Write(title), run_time=1.5)

        # —— passo 1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # parâmetro mobject ✓
                scale_factor=1.6,                        # parâmetro scale_factor=1.6 ✓ (padrão 1.2)
                color=RED,                               # parâmetro color=RED ✓ (padrão PURE_YELLOW)
                rate_func=there_and_back,                # parâmetro rate_func ✓ (explícito: vai e volta)
            ),
            run_time=2.3,                                # parâmetro **kwargs(run_time): sobreposto ao nível do play ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— passo 2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # parâmetro point (passar um mobject → o seu centro) ✓
                line_length=0.3,                         # parâmetro line_length=0.3 ✓ (padrão 0.2)
                num_lines=30,                            # parâmetro num_lines=30 ✓ (padrão 12)
                flash_radius=0.18,                       # parâmetro flash_radius=0.18 ✓ (padrão 0.1)
                line_stroke_width=5,                     # parâmetro line_stroke_width=5 ✓ (padrão 3)
                color=RED,                               # parâmetro color=RED ✓ (padrão PURE_YELLOW)
                time_width=1.5,                          # parâmetro time_width=1.5 ✓ (padrão 1)
                run_time=2.0,                            # parâmetro run_time=1.2 ✓ (padrão 1.0)
                rate_func=rush_from,                     # parâmetro **kwargs → passado ao ShowPassingFlash de cada linha ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— passo 3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  #Blink não introduz o objeto: adicione-o primeiro à cena ou não conseguirá piscar
        win.play(
            Blink(
                txt,                                     # parâmetro mobject ✓
                time_on=0.35,                            # parâmetro time_on=0.35 ✓ (padrão 0.5)
                time_off=0.25,                           # parâmetro time_off=0.25 ✓ (padrão 0.5)
                blinks=3,                                # parâmetro blinks=3 ✓ (padrão 1)
                hide_at_end=True,                        # parâmetro hide_at_end=True ✓ (padrão False: fica oculto no final)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: abre uma janela RTM, liga a cena a ela, escreve primeiro o título e depois demonstra três segmentos.

- Segmento 1: uma legenda de parâmetros e um quadrado azul surgem com fade in, e depois `Indicate` aumenta a escala do quadrado 1,6×, colore-o de vermelho e devolve-o ao normal.
- Segmento 2: um ponto cinzento-escuro, do cujo centro `Flash` irradia 30 linhas curtas (`rate_func=rush_from` faz os raios dispararem para fora).
- Segmento 3: o texto verde "Blinking" é primeiro adicionado à cena com `self.add`, depois pisca 3 vezes com `time_on=0.35` / `time_off=0.25`; `hide_at_end=True` mantém-no oculto no fim.

Cada segmento faz o fade out da sua legenda e do seu objeto quando termina; no final o título é removido e a janela é fechada.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> Nota:
>
> - `Blink` **não traz o objeto para a cena** — esqueça o `self.add(txt)` primeiro e obtém um ecrã negro sem nada a piscar (o exemplo é salvo exatamente por essa linha).
> - Lembre-se de deixar uma curva de **ida e volta**, como `there_and_back`, no `rate_func` do `Indicate`: a metade do "voltar" é a sua função; mude para uma curva de sentido único e o objeto fica parado no estado ampliado e colorido.
> - Os `**kwargs` do `Flash` são passados diretamente ao `ShowPassingFlash` de cada linha; para mudar o ritmo dos raios, coloque `rate_func` dentro de `Flash(...)`.
> - `Blink` usa por padrão `hide_at_end=False`, portanto o objeto continua lá depois de piscar; passe `True` para "desaparecer quando terminar".

Veja também: [Circumscribe e Focus](02-Circumscribe-e-Focus-Circumscribe-FocusOn-Wiggle.md), [Sweeps e Waves](01b-Varreduras-e-Ondas-ShowPassingFlash-ApplyWave.md), [A família Grow](../Crescimento/01-Grow-a-família-Grow-a-partir-de-um-ponto-centro-borda.md)
