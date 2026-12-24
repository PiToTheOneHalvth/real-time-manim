# Transformações de correspondência: TransformMatchingShapes / Tex

Esta família de transformações divide tanto a origem quanto o destino em "partes" e então as emparelha por chave: cada parte primeiro recebe uma **chave**, partes com a mesma chave fazem `Transform` umas nas outras, e partes com chaves diferentes desaparecem/aparecem gradualmente (ou são transformadas à força, dependendo dos parâmetros).

Cenas como derivar uma fórmula ou reorganizar letras, onde "apenas os termos que mudam se movem", são sua especialidade.

## Parâmetros

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

Corresponde por **forma**. Toma todos os submobjects portadores de pontos em ambos os lados, normaliza-os (move-os para a origem, define a altura como 1, mantém coordenadas em 3 casas decimais) e faz o hash deles: hashes iguais contam como "a mesma forma" e transformam-se uns nos outros; partes de origem sem correspondência desaparecem gradualmente e partes de destino aparecem gradualmente.

Um uso típico é reorganizar letras como `Text("abcdef")` → `Text("uvwxyz")`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | a origem (removida ao terminar; `target_mobject` assume) |
| `target_mobject` | `Mobject` | — | o destino (adicionado à cena ao terminar) |
| `transform_mismatches` | `bool` | `False` | `True`: partes sem correspondência também são deformadas à força com `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | `True`: partes sem correspondência transitam com `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | especifica manualmente "chaves diferentes que ainda devem ser emparelhadas": `{source key: target key}` |
| `**kwargs` | … | — | repassados para cada subtransformação interna (comumente `path_arc=PI/2`), além dos parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `TransformMatchingShapes`.

#### Exemplo: correspondência padrão por mesma forma (path_arc ao longo de um arco)

`abcdef` é reorganizado em `uvwxyz`. Com os parâmetros padrão, letras de mesma forma trocam ao longo de um arco enquanto as partes de formas diferentes desaparecem gradualmente e as novas letras aparecem gradualmente.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura em duas linhas
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(src)   # adiciona a origem à cena primeiro (ela é removida ao terminar e o destino assume)
        win.play(
            TransformMatchingShapes(                # parâmetro "mobject" (origem, removida ao terminar)
                src,
                tar,                                # parâmetro "target_mobject" (assume a cena ao terminar)
                transform_mismatches=False,         # parâmetro "transform_mismatches": False, partes de formas diferentes desaparecem e aparecem gradualmente
                fade_transform_mismatches=False,    # parâmetro "fade_transform_mismatches": False
                key_map=None,                       # parâmetro "key_map": None, sem emparelhamento manual
                path_arc=PI / 2,                    # parâmetro "path_arc" (**kwargs): partes de mesma forma percorrem um arco
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: a frase de origem `src` é primeiro `self.add`ada à cena. `TransformMatchingShapes` normaliza cada letra em ambos os lados e então as emparelha pelo hash de forma: as letras de mesma forma `h`/`e`/`o`… percorrem o arco `path_arc=PI/2` até suas posições nas novas palavras, e as letras que não correspondem desaparecem gradualmente no lugar enquanto as letras do destino aparecem gradualmente. Ao terminar, a frase de origem é removida e `tar` assume a cena.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### Exemplo: transform_mismatches=True força uma deformação

A mesma frase é executada novamente com apenas uma diferença: `transform_mismatches=True`, de modo que as partes que não correspondem não desaparecem e aparecem gradualmente, mas são deformadas à força com `Transform`.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(src2)   # adiciona a origem à cena primeiro (ela é removida ao terminar e o destino assume)
        win.play(
            TransformMatchingShapes(                # parâmetro "mobject" (origem, removida ao terminar)
                src2,
                tar2,                               # parâmetro "target_mobject" (assume a cena ao terminar)
                transform_mismatches=True,          # parâmetro "transform_mismatches": True, partes de formas diferentes também são deformadas à força
                fade_transform_mismatches=False,    # parâmetro "fade_transform_mismatches": False
                key_map=None,                       # parâmetro "key_map": None, sem emparelhamento manual
                path_arc=PI / 2,                    # parâmetro "path_arc" (**kwargs): partes de mesma forma percorrem um arco
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: mesma origem e destino do anterior, apenas `transform_mismatches=True`, então as partes cujos hashes não correspondem também são deformadas à força com `Transform` (uma transformação rígida entre formas) em vez de cada uma desaparecer/aparecer por conta própria. Coloque as duas lado a lado para distinguir as duas formas de finalização: "desaparecer e aparecer gradualmente" vs "deformação rígida".

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### Exemplo: emparelhamento manual de chaves com key_map

`cat` → `hat`: `key_map` emparelha manualmente a origem `"c"` de forma diferente com o destino `"h"`, então apenas a primeira letra troca e se transforma.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # segunda linha da assinatura
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # palavra de origem cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # palavra de destino hat (apenas a primeira letra muda)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(src3)   # adiciona a origem à cena primeiro (ela é removida ao terminar e o destino assume)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # a chave de forma da letra de origem "c"
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # a chave de forma da letra de destino "h"
        }
        win.play(
            TransformMatchingShapes(                # parâmetro "mobject" (origem, removida ao terminar)
                src3,
                tar3,                               # parâmetro "target_mobject" (assume a cena ao terminar)
                transform_mismatches=False,         # parâmetro "transform_mismatches": False
                fade_transform_mismatches=False,    # parâmetro "fade_transform_mismatches": False
                key_map=key_map,                    # parâmetro "key_map" ("c" -> "h" emparelhamento forçado)
                path_arc=PI / 2,                    # parâmetro "path_arc" (**kwargs): partes de mesma forma percorrem um arco
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` calculam na hora as chaves de forma da primeira letra da origem `c` e da primeira letra do destino `h` (formas diferentes, então naturalmente hashes diferentes). Uma vez que as duas chaves são colocadas em `key_map`, aquele par de letras é emparelhado à força: apenas a primeira letra troca e se transforma, enquanto `a`/`t` permanecem no lugar.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

Corresponde pela **`tex_string` do fragmento LaTeX**: desde que a string de origem TeX de alguma sub-parte seja a mesma em ambos os lados, elas se transformam umas nas outras — uma ótima ferramenta para "enquanto se deriva uma fórmula, apenas os termos que mudam se movem e o resto permanece no lugar". Para `Group`/`VGroup` ela desce recursivamente até as partes que realmente carregam uma `tex_string`. (O exemplo com MathTex foi medido no RTM: MathTex passa pelo canal de conversão Typst e a fórmula é renderizada caractere por caractere corretamente)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | origem |
| `target_mobject` | `Mobject` | — | destino |
| `transform_mismatches` | `bool` | `False` | se as partes sem correspondência são forçadas com `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | se as partes sem correspondência usam `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | emparelhamento manual de chaves `{source key: target key}` |
| `**kwargs` | … | — | parâmetros das subtransformações internas e os parâmetros comuns de `Animation` |

> **Retorna**: uma instância de `TransformMatchingTex`.

#### Exemplo: fade_transform_mismatches contrastado com o padrão

MathTex corresponde por `tex_string`; a mesma fórmula é executada duas vezes, `x²+y²=z²` → `x²=z²−y²`, primeiro com `fade_transform_mismatches=True`, depois de volta ao comportamento padrão para comparação.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo de assinatura em duas linhas
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # fórmula de origem x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # fórmula de destino x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # o rótulo aparece de baixo
        self.add(eq1)   # adiciona a fórmula de origem à cena primeiro (ela é removida ao terminar e o destino assume)
        win.play(
            TransformMatchingTex(                  # parâmetro "mobject" (origem, removida ao terminar)
                eq1,
                eq2,                                # parâmetro "target_mobject" (assume a cena ao terminar)
                transform_mismatches=False,         # parâmetro "transform_mismatches": False
                fade_transform_mismatches=True,     # parâmetro "fade_transform_mismatches": True, partes de formas diferentes usam FadeTransformPieces
                key_map=None,                       # parâmetro "key_map": None, sem emparelhamento manual
            ),
            run_time=3.7,
        )
        # comparação com o comportamento padrão da mesma transformação: partes de formas diferentes desaparecem/aparecem gradualmente de forma direta
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # comparação: a fórmula de origem é trocada de volta
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # comparação: a mesma fórmula de destino
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # adiciona a fórmula de origem da comparação à cena
        win.play(
            TransformMatchingTex(                  # parâmetro "mobject" (origem, removida ao terminar)
                eq3,
                eq4,                                # parâmetro "target_mobject" (assume a cena ao terminar)
                transform_mismatches=False,         # parâmetro "transform_mismatches": False
                fade_transform_mismatches=False,    # parâmetro "fade_transform_mismatches": False, partes de formas diferentes desaparecem e aparecem gradualmente de forma direta
                key_map=None,                       # parâmetro "key_map": None, sem emparelhamento manual
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: `x²+y²=z²` é transformado em `x²=z²−y²`. As strings de origem TeX de `x²`/`=`/`z²` são as mesmas em ambos os lados, então elas permanecem no lugar; apenas `+`/`y²` e `−`/`y²` se movem.

A primeira passagem tem `fade_transform_mismatches=True`, então as partes de formas diferentes transitam com `FadeTransformPieces`; após o rótulo ser trocado, a segunda passagem usa o comportamento padrão, onde as partes de formas diferentes desaparecem gradualmente e as novas partes aparecem gradualmente de forma direta. Coloque as duas lado a lado para ver a diferença do parâmetro.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> Nota:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` são importados de `real_time_manim.vulkan_bind` (implementação própria do RTM, veja o registro de correção no topo).
> - As chaves em `key_map` devem ser calculadas na hora com `Class.get_mobject_key(part)`, por exemplo `TransformMatchingShapes.get_mobject_key(src3[0])`; lembre-se de emparelhar a chave da origem com a chave do destino e não escreva a direção ao contrário.
> - Lembre-se de `self.add` o objeto de origem à cena primeiro: a origem é removida ao terminar e o destino assume.

### `TransformMatchingAbstractBase` (classe base abstrata)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

A **classe base abstrata** das duas classes acima; ela define dois hooks estáticos: `get_mobject_parts` (divide as partes) e `get_mobject_key` (calcula as chaves). Instanciá-la diretamente faz com que as chamadas dos hooks `raise NotImplementedError`; você só precisa subclassá-la para personalizar "correspondência por conteúdo de texto / por um atributo personalizado".

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | origem |
| `target_mobject` | `Mobject` | — | destino |
| `transform_mismatches` | `bool` | `False` | se as partes sem correspondência são forçadas com `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | se as partes sem correspondência usam `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | emparelhamento manual de chaves `{source key: target key}` |
| `**kwargs` | … | — | parâmetros das subtransformações internas e os parâmetros comuns de `Animation` |

> **Retorna**: uma instância da classe base (**não pode ser executada diretamente**).
>
> **Regras para lidar com partes sem correspondência** (compartilhadas pelas três classes):
>
> - `transform_mismatches=True` → usa `Transform`;
> - `fade_transform_mismatches=True` → usa `FadeTransformPieces`;
> - ambos `False` (padrão) → as partes de origem fazem `FadeOut` em direção ao destino e as partes de destino fazem `FadeIn` em direção à origem.
>
> Para personalizar a correspondência, subclassifique-a e implemente os dois hooks (o exemplo do manual `MatchByColor` usa `submobjects` + `str(get_color())` como chave).

### `TransformMatchingStrings` (o "match por string" mencionado no manual)

A capacidade de corresponder por conteúdo de string já está coberta por `TransformMatchingTex` (por `tex_string`). Foi medido que importá-la diretamente gera o erro:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

Não demonstrável: `TransformMatchingAbstractBase` é uma classe base abstrata (`get_mobject_key` diretamente `raise NotImplementedError`) e não pode ser executada diretamente; a correspondência personalizada (como por cor) exige subclassificá-la e implementar os dois hooks. `TransformMatchingStrings` não existe em nenhum dos motores atuais (veja a subseção acima e o erro bruto).

---

Veja também: [Create e a família de desenho](../Criação-e-Remoção/01-Create-e-a-família-do-desenho-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Writing e Unwriting](../Texto-e-Números/01-Escrita-e-apagamento-letra-por-letra-AddTextLetterByLetter-e-companhia.md)
