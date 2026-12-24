# Caminhos de transformação e utilitários de sequência: paths, simple_functions, iterables

Três pequenos módulos utilitários: trajetórias de transformação, pequenas funções matemáticas e manipulação de sequências; todos disponíveis via `from manim import ...` a menos que indicado de outra forma. O RTM reutiliza diretamente a implementação do manim — o hook `path_func` de `Transform` e as operações de sequência do numpy são idênticas bit a bit. Os dois exemplos desta página demonstram as três trajetórias de `path_along_arc` e as arestas fechadas de `adjacent_pairs` + os valores de três pequenas funções matemáticas; todos foram renderizados no RTM.

## `path_along_arc` — transformação ao longo de um arco (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

Para `Transform(m1, m2, path_func=...)`: faz cada ponto percorrer um arco, girando `arc_angle` radianos para alcançar o destino (em torno de `axis`). `arc_angle=TAU/2` é meia volta, `-TAU/2` é o sentido inverso; `|arc_angle| < 0.01` degenera automaticamente para um caminho reto.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `arc_angle` | `float` | obrigatório | ângulo varrido por cada ponto (radianos, pode ser negativo) |
| `axis` | `Vector3DLike` | `OUT` | eixo de rotação |

> **Retorna**: `PathFuncType` com assinatura `(start_points, end_points, alpha) -> points`; passe-o diretamente para `Transform(..., path_func=...)`.

#### Exemplo: três trajetórias de transformação da mesma corda

Três faixas têm pontos inicial e final idênticos (a mesma corda) e partem juntas: a faixa superior `path_along_arc(-TAU / 2)` projeta-se acima da corda, a faixa do meio é o caminho reto padrão, e a faixa inferior `path_along_arc(TAU / 2)` projeta-se abaixo — o arco de meia volta é exatamente um semicírculo com a corda como diâmetro.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        xs0, xs1 = -1.8, 1.8   # x inicial e final compartilhados das três faixas (mesmo comprimento de corda)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   # superior: meia volta no sentido inverso (arco se projeta para cima)
            (-0.2, BLUE, "straight (default)", None),   # meio: caminho reto padrão
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   # inferior: meia volta no sentido direto (arco se projeta para baixo)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   # corda (linha reta de referência, translúcida)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   # nome da faixa acima da trilha
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   # anel inicial
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   # anel final
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   # ponto que parte
            target = Dot([xs1, y, 0], radius=0.14, color=c)   # ponto alvo no final
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   # posições das faixas primeiro
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   # os três pontos tomam posição
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   # uma corda × três path_funcs partindo juntos
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   # nota inferior
        win.play(FadeIn(note), run_time=0.8)   # a nota surge
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: a corda cinza translúcida em cada faixa é a referência de "distância em linha reta", e três pontos coloridos executam simultaneamente um `Transform` para o mesmo ponto final — apenas o `path_func` difere. Os pontos verde e vermelho se projetam como semicírculos em lados opostos da corda (`±TAU/2` são exatamente semicírculos com diâmetro igual à corda), enquanto o ponto azul segue reto por padrão. Capture qualquer quadro no meio do caminho e você verá os três pontos em trajetórias completamente diferentes.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> Nota:
>
> - O arco de `path_along_arc` é **um arco varrido em torno do ponto médio entre início e fim**; em `±π` é um semicírculo com a corda como diâmetro, e a "altura de projeção" do arco é igual à metade do comprimento da corda — uma corda longa demais leva o arco para fora da tela, então deixe espaço suficiente ao enquadrar.
> - Em ângulos pequenos (`< 0.01`) ele degenera automaticamente para uma reta e não oscila por problemas numéricos.

## Outras funções de caminho (`utils/paths.py`)

| Assinatura | Significado |
| --- | --- |
| `straight_path() -> PathFuncType` | caminho reto (comportamento padrão de `Transform`) |
| `clockwise_path() -> PathFuncType` | semicírculo no sentido horário (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | semicírculo no sentido anti-horário (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | cada ponto circula em torno do **seu próprio** centro (não é de nível superior; requer `real_time_manim.manim.utils.paths.path_along_circles`) |
| `spiral_path(angle, axis=OUT)` | caminho em espiral girando enquanto converge para o ponto final (não é de nível superior; requer `real_time_manim.manim.utils.paths.spiral_path`) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | ângulos abaixo disto degeneram automaticamente para um caminho reto (não é de nível superior) |

## `iterables` — auxiliares de sequência

> As entradas marcadas com ⚙ requerem `from real_time_manim.manim.utils.iterables import ...` (caminho profundo; os aliases do RTM resolvem para o mesmo módulo empacotado); as demais estão disponíveis via `from real_time_manim import ...`.

| Assinatura | Frequência | Significado |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | conversão inteligente para lista: uma string vira `[str]`, um iterável vira `list(...)`, qualquer outra coisa vira `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | o mesmo, para tupla |
| `adjacent_pairs(objects)` | 🟡 | pares adjacentes circulares: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (comum para desenhar as arestas de um polígono) |
| `adjacent_n_tuples(objects, n)` | ⚪ | tuplas circulares de comprimento `n` (generalização de `adjacent_pairs`) |
| `remove_nones(sequence) -> list` | 🟡 | descarta todos os elementos "falsy" (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | mescla com deduplicação, **preservando a ordem de l2** |
| `list_difference_update(l1, l2) -> list` | 🟡 | elementos de `l1` que não estão em `l2` |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | achata várias listas em uma |
| `remove_list_redundancies(lst) -> list` | 🟡 | deduplica mantendo a **última** ocorrência (ordenado pela última posição); substitui `list(set(...))` |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | preenche o mais curto **repetindo elementos anteriores** até igualar o comprimento |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | o mesmo, mas preenchendo por **ciclagem** |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | se todos os elementos são de um tipo |
| `stretch_array_to_length(nparray, length)` | ⚪ | reamostra um array por índice até um comprimento alvo |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | divide uma sequência em lotes contíguos de mesma propriedade |
| ⚙ `resize_array(nparray, length)` | ⚪ | preenche/trunca ciclicamente até um comprimento |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | redimensiona duplicando elementos (preservando a ordem) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | redimensiona por interpolação linear |
| ⚙ `uniq_chain(*args)` | ⚪ | gerador: produz todos os elementos deduplicados na ordem dada |
| ⚙ `hash_obj(obj) -> int` | ⚪ | hash para contêineres mutáveis (dict/set/list) |

#### Exemplo: arestas fechadas de `adjacent_pairs` e três pequenas funções matemáticas

À esquerda, quatro pontos têm suas arestas desenhadas uma a uma com `adjacent_pairs` — note que a quarta aresta vai automaticamente do último ponto **de volta ao primeiro**, fechando o quadrilátero; à direita, três linhas mostram os valores reais de `choose(5, 2)` (compostos como `\binom{5}{2} = 10`), `clip(3.7, 0, 1)` e `sigmoid(0)`. O cabeçalho, as três linhas matemáticas e a nota inferior são todos compostos com `MathTex` (rota Typst) usando setas `\to` em vez de ASCII simples `->`.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   # quatro pontos à esquerda (um quadrilátero irregular)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   # título da figura da esquerda
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   # quatro vértices
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   # título e vértices posicionados primeiro
        edges = [Line(a, b, color=BLUE, stroke_width=4)   # pares adjacentes: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   # o último par (4,1) é adicionado automaticamente, fechando o quadrilátero
        for e in edges:
            win.play(Create(e), run_time=0.8)   # desenha as quatro arestas uma a uma (a quarta retorna ao início)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   # três linhas de valores à direita
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   # as três linhas de valores surgem
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   # a nota inferior surge
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro pontos vermelhos fornecidos em ordem a `adjacent_pairs` produzem os quatro pares `(1,2)(2,3)(3,4)(4,1)`. As quatro arestas azuis são desenhadas uma a uma e a última naturalmente **fecha** a forma — esse é o sentido de "pares adjacentes circulares" (desenhar o contorno de um polígono arbitrário em uma única linha).

As três linhas à direita são os valores em tempo real de três pequenas funções matemáticas: binomial `C(5,2)=10`, limite `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

A linha inferior explica que a função de deduplicação "mantém a última ocorrência" — o último `2` está no final, então vem depois do `3`.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> Nota:
>
> - `adjacent_pairs` retorna um **iterador zip**, não uma lista (envolva em `list(...)` para reiterar ou obter `len`).
> - `remove_list_redundancies` mantém a **última** ocorrência, então `[1,2,1,3,2]` dá `[1,3,2]`, não `[1,2,3]` — para a ordem de primeira ocorrência use `dict.fromkeys` por conta própria.

## `simple_functions` — pequenos auxiliares matemáticos (`utils/simple_functions.py`)

| Assinatura | Frequência | Significado |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | logística `1/(1+e^-x)`; usada pelo `length_func` padrão de `ArrowVectorField` para saturação; o lado direito do exemplo 2 já apresenta `sigmoid(0) = 0.500` |
| `clip(a, min_a, max_a)` | 🟡 | limita `a` a `[min_a, max_a]`; funciona com quaisquer objetos comparáveis; o exemplo 2 apresenta `clip(3.7, 0, 1) = 1.0` |
| `choose(n, k) -> int` | ⚪ | binomial `C(n,k)` (com `lru_cache`); o exemplo 2 apresenta `choose(5, 2) = 10` |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | bisseção numérica: encontra `x` no intervalo com `function(x) == target`, ou `None` se não encontrado |

Não demonstrados: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — os três primeiros grupos são funções puramente de dados com entradas e saídas de lista/tupla/número, então a tela só pode reafirmar seus resultados como texto (o exemplo 2 já fornece representantes das mesmas famílias).

`clockwise_path` / `counterclockwise_path` são idênticas bit a bit a `path_along_arc(±π)` no exemplo 1, e `straight_path` é o comportamento padrão da faixa do meio no exemplo 1.

---

Veja também: [Utilitários de Vetores e Geometria](04-Utilitários-de-vetores-e-geometria-1-space_ops.md) | [Direções e Constantes](03-Direções-e-constantes-matemáticas.md)
