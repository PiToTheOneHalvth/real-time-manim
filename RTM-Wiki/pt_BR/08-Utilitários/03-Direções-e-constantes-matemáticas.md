# Direções e constantes matemáticas

As constantes ficam em `constants.py` e estão todas disponíveis via `from manim import ...`; as tabelas abaixo cobrem todos os 64 nomes exportados. As constantes de direção são `numpy.ndarray`s, então você pode somá-las e multiplicá-las por escalares diretamente (`2 * UP + 3 * RIGHT`).

O RTM reutiliza diretamente o módulo de constantes do manim; os valores são bit-idênticos aos do upstream.

Ambos os exemplos — construção de direções e divisão de círculo — foram renderizados no RTM; constantes de valor puro, como tamanhos, qualidade e pesos de fonte, não têm visual próprio e estão reunidas nas tabelas da segunda metade da página.

## Vetores de direção e eixo (14)

| Constante | Valor | Significado |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | origem |
| `UP` | `[0, 1, 0]` | +Y uma unidade |
| `DOWN` | `[0, -1, 0]` | −Y uma unidade |
| `RIGHT` | `[1, 0, 0]` | +X uma unidade |
| `LEFT` | `[-1, 0, 0]` | −X uma unidade |
| `IN` | `[0, 0, -1]` | −Z uma unidade (**para dentro da tela**) |
| `OUT` | `[0, 0, 1]` | +Z uma unidade (**para fora da tela**, o eixo padrão 3D) |
| `X_AXIS` | `[1, 0, 0]` | vetor de base X |
| `Y_AXIS` | `[0, 1, 0]` | vetor de base Y |
| `Z_AXIS` | `[0, 0, 1]` | vetor de base Z |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | diagonal superior esquerda |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | diagonal superior direita |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | diagonal inferior esquerda |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | diagonal inferior direita |

#### Exemplo: oito direções e construção das diagonais

Um ponto marca a origem; as quatro setas cardeais são desenhadas na ordem direita → cima → esquerda → baixo, e então as quatro setas diagonais aparecem todas de uma vez; a nota na parte inferior explica como as diagonais são construídas e o significado no eixo Z de `IN` / `OUT`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   #origem ORIGIN
        win.play(FadeIn(origin), run_time=0.8)   #mostra a origem primeiro
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN + LEFT, buff=0.25)   #nudge down-left: all four arrows start here
        win.play(FadeIn(lab0), run_time=0.7)   #rótulo da origem

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   #quatro direções cardeais
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   #desenha as setas direita → cima → esquerda → baixo em sequência
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   #seta de direção de comprimento uma unidade
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   #escreve o nome da constante fora da seta
            win.play(Create(ar), run_time=1.0)   #desenha a seta
            win.play(FadeIn(lb), run_time=0.7)   #depois adiciona seu nome

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   #quatro direções diagonais
        dgrp = VGroup()
        for nm, d in diags:   #diagonal = soma de duas direções cardeais, todas de uma vez
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=1.0)   #o grupo inteiro de setas diagonais aparece com fade
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   #nota sobre como as diagonais são construídas e o eixo Z
        win.play(FadeIn(note), run_time=0.8)   #a nota aparece com fade
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: coloca um ponto branco na origem com o rótulo "ORIGIN", depois desenha uma seta com o dobro do comprimento para direita → cima → esquerda → baixo, com o nome da constante na cor correspondente fora da seta; as quatro diagonais (`UR` / `UL` / `DL` / `DR`) são agrupadas e aparecem todas de uma vez, e a nota inferior explica que "diagonal = soma de duas direções cardeais" e que `IN` / `OUT` seguem ao longo do eixo Z.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> Nota: as constantes de direção são `numpy.ndarray`s **sem** aliases além de `IN` / `OUT` — `IN = [0, 0, -1]` aponta para dentro da tela, `OUT = [0, 0, 1]` para fora dela; você também pode simplesmente escrever `UP + RIGHT` para uma diagonal, já que `UR` é apenas seu alias pronto.

## Constantes matemáticas `PI` / `TAU` / `DEGREES` e `compass_directions`

| Constante | Valor | Significado |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | circunferência/raio (radianos em uma volta completa) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | fator grau→radiano: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` rotaciona `start_vect` por `TAU / n` ` n ` vezes, retornando `n` vetores de direção igualmente espaçados ao redor de um círculo (`dot[0]` é a direção inicial); use-o para bússolas, divisões e setas com ângulos iguais.

#### Exemplo: dividindo um círculo em 8 e três comprimentos de arco

A metade esquerda usa `compass_directions(8, start_vect=RIGHT)` para posicionar 8 pontos de direção igualmente espaçados em um círculo auxiliar (o 0º é marcado como a direção inicial); a metade direita sobrepõe três arcos no mesmo centro — `TAU` (volta completa), `PI` (meia volta) e `45 * DEGREES` (um arco de 45°) — e lista os três valores abaixo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        # —— metade esquerda: compass_directions rotaciona start_vect n vezes ——
        c = [-3.6, -0.4, 0]   #centro da figura da esquerda
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   #círculo auxiliar
        pts = compass_directions(8, start_vect=RIGHT)   #começa à direita e rotaciona TAU/8 a cada vez, para 8 direções
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   #o índice 0 é start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   #título da figura da esquerda
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   #o ponto azul é a direção inicial
        win.play(Create(ring), FadeIn(lab_l), run_time=1.0)   #círculo auxiliar e título
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=1.0)   #8 pontos de direção igualmente espaçados
        # —— metade direita: as três constantes matemáticas TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   #centro da figura da direita
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   #uma volta completa = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   #meia volta = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   #45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   #três linhas de valor, com as mesmas cores dos três arcos
        vals.move_to([3.0, -2.4, 0])   #posicionadas abaixo da figura da direita
        win.play(Create(full), run_time=1.3)   #desenha a volta completa primeiro
        win.play(Create(half), run_time=1.0)   #depois sobrepõe a meia volta
        win.play(Create(wedge), run_time=0.8)   #por fim o arco de 45°
        win.play(FadeIn(vals), run_time=1.0)   #as três linhas de valor aparecem com fade
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: à esquerda, um círculo auxiliar é desenhado e `compass_directions(8, start_vect=RIGHT)` posiciona 8 pontos de direção igualmente espaçados, com o 0º deliberadamente colorido de azul para mostrar "esta é a direção inicial".

À direita, três arcos de espessuras diferentes são desenhados no mesmo centro na ordem "volta completa → meia volta → 45°", e três linhas de valor nas mesmas cores abaixo mostram os tamanhos reais de `TAU`, `PI` e `45 * DEGREES` — para converter graus em radianos, basta multiplicar por `DEGREES`.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> Nota:
>
> - `compass_directions` retorna **vetores de direção** (comprimento 1); para posicionar pontos você ainda precisa multiplicar por um raio (`1.6 * p + c` no exemplo); `clockwise=True` rotaciona no sentido contrário.
> - `Arc(angle=...)` recebe **radianos** — escreva `45 * DEGREES`, não `45`.

## Tamanhos padrão, buffers e temporização (19)

| Constante | Valor | Significado | Constante | Valor | Significado |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | largura inicial da tela (px, interno) | `START_Y` | `20` | altura inicial da tela (px, interno) |
| `DEFAULT_DOT_RADIUS` | `0.08` | raio padrão de `Dot` / `Dot3D` | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | raio padrão menor de ponto |
| `DEFAULT_DASH_LENGTH` | `0.05` | comprimento padrão do segmento de `DashedLine` | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | comprimento padrão da ponta da seta |
| `SMALL_BUFF` | `0.1` | menor unidade de espaçamento | `MED_SMALL_BUFF` | `0.25` | unidade de espaçamento pequena-média |
| `MED_LARGE_BUFF` | `0.5` | unidade de espaçamento média-grande | `LARGE_BUFF` | `1` | unidade de espaçamento grande |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | preenchimento padrão mobject→borda do quadro | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | preenchimento padrão entre dois mobjects |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | duração padrão (s) para animações do tipo `apply_points_function` | `DEFAULT_WAIT_TIME` | `1.0` | duração padrão (s) de `self.wait()` |
| `DEFAULT_POINT_DENSITY_2D` | `25` | densidade de amostragem de curva 2D | `DEFAULT_POINT_DENSITY_1D` | `10` | densidade de amostragem de curva 1D |
| `DEFAULT_STROKE_WIDTH` | `4` | largura de contorno padrão | `DEFAULT_FONT_SIZE` | `48` | tamanho de fonte padrão |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | fator ponto de fonte → escala | | | |

## Qualidade de renderização, renderizador e diversos (10)

| Constante | Valor/Tipo | Significado | Constante | Valor/Tipo | Significado |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | tabela de qualidade: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, sem flag)` | `DEFAULT_QUALITY` | `"high_quality"` | qualidade padrão (`-ql/-qm/-qh` sobrescrevem) |
| `EPILOG` | `str` | texto de créditos ao fim da renderização | `CONTEXT_SETTINGS` | `cloup.Context.settings` | configurações de exibição de agrupamento/restrição de parâmetros da CLI |
| `SHIFT_VALUE` | `65505` | código de tecla Shift do teclado (para keybinds) | `CTRL_VALUE` | `65507` | código de tecla Ctrl do teclado |
| `RESAMPLING_ALGORITHMS` | `dict` | mapa de nomes de algoritmos de redimensionamento de imagem: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (padrão 2D/vetorial) e `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"` converte para ele |
| `LineJointType` | `Enum` | estilo de junção de polilinha: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (usado via `joint_type=`) | `CapStyleType` | `Enum` | estilo de extremidade de linha: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (usado via `cap_style=`) |

## Peso/inclinação de texto (constantes Pango; passe para `Text(weight=, slant=)`) (14)

| Constante | Significado | Constante | Significado |
| --- | --- | --- | --- |
| `NORMAL` | normal | `BOLD` | negrito |
| `ITALIC` | itálico (nativo da fonte) | `THIN` | extra fino (100) |
| `OBLIQUE` | oblíquo | `ULTRALIGHT` | ultra leve (200) |
| `MEDIUM` | médio (500) | `LIGHT` | leve (300) |
| `SEMIBOLD` | seminegrito (600) | `SEMILIGHT` | semileve (250) |
| `ULTRABOLD` | ultranegrito (800) | `BOOK` | peso de corpo de texto (400) |
| `HEAVY` | pesado (900) | `ULTRAHEAVY` | ultra pesado (950) |

## Constantes de mensagens da CLI (4)

| Constante | Significado | Constante | Significado |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — mensagem de falha na busca de cena | `CHOOSE_NUMBER_MESSAGE` | mensagem ao escolher uma cena/parâmetro interativamente |
| `INVALID_NUMBER_MESSAGE` | mensagem para número de cena inválido | `NO_SCENE_MESSAGE` | mensagem quando o script não tem cenas |

Não demonstradas: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` e as outras 47 constantes de valor puro ou texto puro — todas são padrões e mensagens que só podem ser "usadas incidentalmente" na tela e não conseguem mostrar diferença por si mesmas; os valores vêm do mesmo código-fonte do manim e o RTM os reutiliza bit a bit, então estão reunidos nas tabelas acima. As partes visíveis das constantes de direção e matemáticas já estão cobertas pelos dois exemplos.

---

Veja também: [Funções de taxa](02-Rate-functions.md) | [Utilitários de vetores e geometria](04-Utilitários-de-vetores-e-geometria-1-space_ops.md)
