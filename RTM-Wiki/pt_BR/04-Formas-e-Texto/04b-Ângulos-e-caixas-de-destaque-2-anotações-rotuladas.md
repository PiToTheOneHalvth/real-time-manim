# Ângulos e caixas de destaque (2): anotações rotuladas

As classes de linha/polígono rotuladas são definidas em `mobject/geometry/labeled.py` e são todas baseadas em `Label` (uma combinação de três camadas de "texto + caixa de fundo + quadro"). Cada classe tem um exemplo, e cada exemplo altera cada um dos **parâmetros preenchíveis** daquela classe uma vez.

> **Os dicionários de config só entram em vigor quando o rótulo é uma string**: `label_config` / `box_config` / `frame_config` só são usados quando `label` é um `str` (uma string é renderizada com `MathTex`); quando você passa diretamente um objeto `Text`/`MathTex` pronto, os três dicionários são ignorados e o estilo do próprio objeto prevalece (o primeiro bloco do exemplo demonstra isso).

## Parâmetros

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | conteúdo do rótulo; uma **string** é renderizada com `MathTex` (e só então os três dicionários abaixo entram em vigor), ou você pode passar um objeto pronto diretamente |
| `label_config` | `dict \| None` | `None` | config passado ao rótulo (só tem efeito para strings; os padrões são `color=WHITE`, `font_size=48`), por exemplo `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | config passado à caixa de fundo, por exemplo `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | config passado ao quadro, por exemplo `{"color": ORANGE, "stroke_width": 6}` |

Retorna um `VGroup` (quadro + caixa de fundo + texto, três camadas), que você pode `.scale()` e `.move_to()` como um todo.

#### Exemplo: o padrão / cada um dos três dicionários alterado uma vez / passando um objeto pronto

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— padrão: texto branco + a caixa de fundo padrão ——
        l1 = Label("x")   # o parâmetro "label": uma string é renderizada com MathTex
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: só tem efeito para rótulos string (cor / tamanho da fonte) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # o parâmetro "label_config"
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: cor e opacidade da caixa de fundo ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # o parâmetro "box_config"
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: cor e largura do contorno do quadro ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # o parâmetro "frame_config"
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— quando label não é uma string, *_config não é lido: use um mobject pronto como rótulo ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # o parâmetro "label" recebe um Mobject: config é ignorado
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: LabeledLine —— um rótulo em uma linha ===========================
```

O que este código faz: o primeiro bloco é o estilo padrão. Os três blocos seguintes alteram apenas um dicionário cada, e a legenda abaixo de cada um diz qual parâmetro esse bloco altera:

- `label_config` (texto vermelho, tamanho 72);
- `box_config` (um fundo turquesa semitransparente);
- `frame_config` (um quadro laranja espesso).

O último bloco passa um `Text` diretamente como rótulo e ainda fornece `label_config={"color": RED}`, mas o texto na tela continua sendo o próprio texto pequeno e amarelo do `Text` — mostrando que o dicionário só tem efeito para rótulos string.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> Nota: para reestilizar um `Text`/`MathTex` pronto, defina o estilo no próprio objeto (`Text("hi", color=YELLOW)`) e não espere que `label_config` faça isso.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | o rótulo na linha (uma string é renderizada com `MathTex`) |
| `label_position` | `float` | `0.5` | proporção da posição do rótulo ao longo da linha (0 início a 1 fim); o exemplo compara 0.2 / 0.5 / 0.8 em sequência |
| `label_config` | `dict \| None` | `None` | config do rótulo (só tem efeito para rótulos string) |
| `box_config` | `dict \| None` | `None` | config da caixa de fundo |
| `frame_config` | `dict \| None` | `None` | config do quadro |
| `*args` / `**kwargs` | — | — | **`start`/`end` devem ser escritos como palavras-chave** (`LabeledLine("3cm", start=..., end=...)`): os 5 primeiros parâmetros posicionais da assinatura são ocupados por `label` / `label_position` / `label_config` / `box_config` / `frame_config`, então passar do 2º ao 6º parâmetro posicionalmente desloca todos eles (isso atinge um bug upstream do manim, anotado em 98-Feature-List §5.2) |

#### Exemplo: três valores de `label_position` + o trio de config + um objeto pronto como rótulo

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— label_position: proporção da posição do rótulo ao longo da linha (0 início a 1 fim) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # o parâmetro "label_position"
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # os parâmetros "start / end devem ser palavras-chave"
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # o rótulo desliza ao longo da linha

        # —— o trio label_config / box_config / frame_config ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— a mesma linha também pode receber um mobject pronto como rótulo ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: LabeledArrow —— a versão seta ==========================
```

O que este código faz: a imagem se divide em um bloco à esquerda e um à direita.

- À esquerda, três linhas idênticas recebem `label_position` 0.2 / 0.5 / 0.8 em sequência, e o rótulo desliza da esquerda para a direita ao longo da linha.
- À direita, a linha superior fornece `label_config` / `box_config` / `frame_config` juntos (texto vermelho, fundo turquesa, quadro laranja).
- A inferior passa um `Text` como rótulo e define `label_position` como 0.35.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> Nota: com `label_position=0` / `1` o rótulo fica exatamente sobre um ponto final (deixe espaço nas extremidades ao desenhar a linha); parâmetros diferentes de `start`/`end`, como cor e largura do contorno, ainda são passados para a `Line` subjacente como palavras-chave.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # encaminha para LabeledLine / Arrow; a assinatura é a mesma de LabeledLine
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | same as `LabeledLine` | exatamente o mesmo conjunto de parâmetros de `LabeledLine` |
| `start` / `end` | `array-like` | required | da mesma forma, **devem ser palavras-chave** |
| `**kwargs` | — | — | todo o resto continua sendo encaminhado para `Arrow` (o exemplo fornece `color=GOLD`) |

#### Exemplo: dois valores de `label_position` + o trio de config

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— o mesmo conjunto de parâmetros de LabeledLine, só que a forma é uma seta ——
        for i, pos in enumerate([0.2, 0.6]):   # o parâmetro "label_position"
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # cor e afins continuam sendo encaminhados para Arrow
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— o trio de config também funciona aqui ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: LabeledPolygram —— ele encontra a posição dentro do polígono ===
```

O que este código faz: as duas setas douradas acima diferem apenas em `label_position` (0.2 / 0.6); a de baixo fornece o trio de config completo — texto vermelho, fundo roxo, quadro amarelo — provando que é a mesma interface de configuração de `LabeledLine`, só que a forma é uma seta.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> Nota: a largura da ponta da seta consome o comprimento da linha, então com o mesmo `label_position` o rótulo parece um pouco mais à frente do que na versão linha; para controle preciso, leia `label_position` como uma "proporção", não como uma escala percentual.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | required | **cada grupo de vértices deve ser um anel inteiro de vértices**: `LabeledPolygram([v1, v2, v3], label=...)`. Passar os três pontos como três parâmetros posicionais (`LabeledPolygram(v1, v2, v3, ...)`) gera `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` (medido idêntico em ambos os motores); um anel aberto é fechado automaticamente |
| `label` | `str \| Mobject` | required | o rótulo colocado no "ponto mais interno" do polígono (polo de inacessibilidade) |
| `precision` | `float` | `0.01` | precisão do algoritmo PolyLabel, e ela **deve corresponder à escala da figura**: o padrão basta quando a figura abrange algumas unidades, mas uma figura que abrange dezenas de milhares de unidades precisa de 1 a 10 (o exemplo compara com 0.5) |
| `label_config` | `dict \| None` | `None` | config do rótulo |
| `box_config` | `dict \| None` | `None` | config da caixa de fundo |
| `frame_config` | `dict \| None` | `None` | config do quadro |

Ele coloca apenas **um** rótulo: quando vários grupos de vértices são passados juntos, o PolyLabel encontra o maior anel por área entre todos eles e coloca o rótulo ali, não um rótulo por anel.

#### Exemplo: um único anel / `precision` / dois anéis / o trio de config

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.5)   # escreve o título

        # —— um grupo de vértices (um anel fechado): o rótulo cai automaticamente no ponto "mais espaçoso" dentro do polígono ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # o parâmetro "*vertex_groups": cada grupo é um anel de vértices
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # o parâmetro "label"
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: a precisão de busca do algoritmo PolyLabel, que deve corresponder à escala da figura ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # o parâmetro "precision=0.5"
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— vários grupos de vértices: cada anel se fecha sozinho e o rótulo cai no maior ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # primeiro anel: o triângulo grande
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # segundo anel: o triângulo pequeno
                              label="2x", color=ORANGE)   # o parâmetro "*vertex_groups": dois anéis
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— o trio de config do rótulo: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # aguarde para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro blocos são comparados.

- À esquerda, um triângulo recebe apenas um anel de vértices (o rótulo cai automaticamente no ponto interior mais espaçoso).
- O quadrado no centro superior define `precision` como 0.5.
- O canto superior direito passa **dois anéis inteiros** de vértices juntos (um triângulo grande + um triângulo pequeno) e o rótulo cai no maior.
- O quarto triângulo no canto inferior esquerdo fornece o trio de config completo — texto vermelho, fundo turquesa, quadro laranja.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> Nota: forneça cada grupo de vértices como "um anel" e não misture coordenadas de anéis diferentes na mesma lista; quando `precision` é maior que a escala da figura, a busca fica grosseira e a posição do rótulo pode variar, então a dica "precision corresponde à escala" é a escolha mais segura.

---

Veja também: [Ângulos e caixas de destaque](04-Ângulos-e-caixas-de-anotação-1-ângulos-e-caixas-de-destaque.md) · [Polígonos e estrelas](03-Polígonos-e-estrelas-1-a-família-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-preenchimento-contorno-e-estilo-do-objeto-inteiro.md)
