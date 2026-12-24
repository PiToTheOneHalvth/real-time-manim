# Escalonamento, Rotação e Alongamento (Avançado)

Ajustar a um tamanho alvo e transformações personalizadas por ponto — dimensione um mobject por uma métrica como "width = 7", ou aplique seu próprio mapeamento a cada vértice. Todos os métodos abaixo retornam `self`.

## Parâmetros

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `length` | `float` | — | comprimento alvo |
| `dim` | `int` | — | **apenas** `0`=largura, `1`=altura, `2`=profundidade |
| `stretch` | `bool` | `False` | `False` escala proporcionalmente até esse comprimento; `True` alonga apenas esta dimensão até esse comprimento (distorce) |
| `**kwargs` | `Any` | — | repassado para o `scale` / `stretch` subjacente (como `about_point=`) |

> **Retorna**: self. Este é o ponto de entrada geral para "**o comprimento de uma dimensão**" — os seis métodos `scale_to_fit_*` / `stretch_to_fit_*` são todos açúcar sintático para ele.

#### Exemplo: `rescale_to_fit` proporcional vs. alongado

Um quadrado 1×1 primeiro tem sua largura definida como 4 (`stretch=False`, proporcional, então a altura também se torna 4), depois sua altura é forçada para 1 (`stretch=True`, a largura permanece 4).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #um quadrado 1×1
        self.add(sq)   #adiciona à cena
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=1.2)   #define a largura como 4.0: stretch=False, proporcional
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=1.2)   #força a altura para 1.0: comprime apenas esta dimensão
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: um quadrado 1×1 primeiro chama `rescale_to_fit(4.0, 0)` — `dim=0` significa uma largura alvo de 4, e `stretch=False` então ele escala proporcionalmente, transformando o quadrado em um quadrado grande 4×4 (console `4.0 4.0`); depois `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` tem como alvo a altura 1, `stretch=True` comprime apenas essa dimensão, resultando em uma barra plana 4×1 (console `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> Nota: com `stretch=False` (o padrão), o escalonamento é proporcional ao longo dessa dimensão e as outras duas acompanham; `dim=2` (profundidade) não tem efeito em objetos planos e só é usado em 3D. Para o dia a dia "deixe a largura com 5", escrever `stretch_to_fit_width(5)` ou `scale_to_fit_width(5)` diretamente é mais prático — veja a próxima seção.

### scale_to_fit_* / stretch_to_fit_* (seis deles)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | tamanho alvo |
| `**kwargs` | `Any` | — | repassado (como `about_point=`) |

> **Retorna**: self. **`scale_*` preserva a proporção** (equivalente a `rescale_to_fit(..., stretch=False)`), enquanto **`stretch_*` distorce** (ajusta apenas essa dimensão, equivalente a `stretch=True`). `*_depth` é um no-op seguro para objetos 2D.

#### Exemplo: `scale_to_fit` vs `stretch_to_fit`

Dois retângulos 1×1: o da esquerda usa `scale_to_fit_*` (proporcional; a segunda chamada desfaz a primeira e volta a 1×1), o da direita usa `stretch_to_fit_*` (distorcendo; termina em 3×1).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #esquerda: o par que mantém a proporção
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #direita: o par que distorce
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #adiciona à cena
        cap = Text("scale_to_fit_width(3.0) -> uniform, height becomes 3", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #left: uniform scale
        self.add(cap)
        win.play(a.animate.scale_to_fit_width(3.0), run_time=1.2)   #uniform: width 3 makes height 3
        win.play(Wait(0.6))   #pause: it is 3×3 now
        cap.become(Text("scale_to_fit_height(1.0) -> uniform, width returns to 1", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        a.scale_to_fit_height(1.0)   #proporcional: define a altura como 1, a largura também volta a 1
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(Wait(1.0))   #instant methods also need a pause or they look like a jump
        cap.become(Text("stretch_to_fit_width(3.0) -> width only, height unchanged", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=1.2)   #width only, height unchanged
        win.play(Wait(0.6))
        cap.become(Text("stretch_to_fit_height(1.0) -> height only, width stays 3", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        b.stretch_to_fit_height(1.0)   #comprime apenas a altura
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(1.0))
        win.play(Wait(1.6))
        win.close()   #fecha a janela RTM
```

O que este código faz: dois retângulos 1×1 lado a lado passam pelas mesmas duas chamadas de "ajuste ao tamanho" para comparação. O azul à esquerda usa `scale_to_fit_*`: definir a largura como 3 o torna 3×3 porque a **proporção é preservada**, e então definir a altura como 1 encolhe tudo de volta para 1×1; o vermelho à direita usa `stretch_to_fit_*`: definir a largura como 3 alonga apenas a largura (uma barra plana 3×1), e definir a altura como 1 o deixa como já estava. O console imprime `1.0 1.0` e `3.0 1.0` — um preserva a proporção, o outro preserva uma única dimensão.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> Nota: os **nomes das duas famílias diferem por uma única letra**, e um erro de digitação distorce seu objeto: use `scale_to_fit_*` para manter a forma, `stretch_to_fit_*` para controlar uma dimensão com precisão. `*_depth` é seguro para objetos 2D (`length_over_dim(2)` é 0, então não há divisão por zero — um no-op testado).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | repassado para `rotate` (como `about_point=`) |

> **Retorna**: self. Equivalente a `rotate(TAU / 14, RIGHT + UP, **kwargs)` — uma rotação de 360°/14 ≈ 25,7° em torno do eixo diagonal, o "ângulo de exibição natural" para objetos 3D.

#### Exemplo: aplicando pose com `pose_at_angle`

Um triângulo posicionado a 25,7° em torno do eixo diagonal (sua caixa delimitadora encolhe após a projeção oblíqua); o triângulo cinza à direita permanece parado como referência.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #o triângulo que recebe a pose
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #a referência sem pose
        self.add(tri, flat)   #adiciona à cena
        print("before pose: width =", round(tri.width, 2))   #largura antes da pose
        win.play(tri.animate.pose_at_angle(), run_time=1.3)   #equivalente a rotate(TAU/14, RIGHT + UP)
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #menor após a projeção oblíqua
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o triângulo amarelo executa `pose_at_angle()` — uma rotação de 25,7° em torno do eixo diagonal `RIGHT + UP`, que inclina o objeto e aparece em uma tela 2D como um achatamento oblíquo; o console imprime uma largura que encolhe de 2,08 para 1,98. O triângulo cinza à direita permanece como está para comparação, e a diferença entre os dois contornos na tela é exatamente esse ângulo.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> Nota: o nome é um pouco enganoso — ele só "fica bom sob um ponto de vista 3D". Em uma tela 2D ele apenas comprime o objeto obliquamente; seu propósito real é dar a objetos 3D, como cubos e esferas, um ângulo padrão. O eixo é `RIGHT + UP` (a diagonal superior direita) e o ângulo é fixo em `TAU / 14`; para mudar o ângulo, use `rotate` diretamente.

### apply_function / apply_matrix / apply_complex_function (e as duas variantes de posição)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | chamável | — | um mapeamento ponto a ponto `f(point) -> point` (`apply_matrix` recebe uma matriz; `apply_complex_function` trata `(x, y)` como um número complexo) |
| `about_point` | ponto ou `None` (palavra-chave) | `None` | ponto de referência da transformação; se omitido, assume **a origem** por padrão. Os `VMobject.apply_function` / `apply_complex_function` do ManimCE 0.21 puro **ignoram silenciosamente** isso (um bug upstream); dentro de um processo RTM isso **é respeitado** (a cópia embarcada repassa isso mais um patch de runtime em `homotopy.py` — veja a nota). Os exemplos deformam todos em torno da origem para que possam ser comparados quadro a quadro com CE sem patch |
| `about_edge` | vetor ou `None` (palavra-chave) | `None` | a borda de referência da transformação |

> **Retorna**: self. Os três primeiros atuam em **cada vértice** (uma deformação verdadeira); os dois últimos apenas movem **centros** (`apply_function_to_position` move o centro do próprio mobject, `apply_function_to_submobject_positions` move o centro de cada submobject) e não alteram a forma.

#### Exemplo: cinco transformações por ponto / de posição

Três círculos demonstram, sucessivamente, um cisalhamento por ponto (`apply_function`), um cisalhamento por matriz (`apply_matrix`) e um mapeamento complexo (`apply_complex_function`) — **todos deformando em torno da origem** e depois movidos para longe; os dois pontos abaixo demonstram as duas variantes de posição que apenas movem o centro.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #primeiro círculo: deforma na origem primeiro
        self.add(c1)   #adiciona à cena
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=1.2)   #mapeamento por ponto: y cresce com x = um cisalhamento
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.9)   #após deformar, move para o canto superior esquerdo
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #segundo círculo: também na origem primeiro
        self.add(c2)   #adiciona à cena
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=1.2)   #transformação linear: cisalhamento
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.9)   #após deformar, move para o centro superior
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #terceiro círculo: também na origem primeiro
        self.add(c3)   #adiciona à cena
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=1.2)   #mapeamento complexo: o círculo vira um formato de feijão
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.9)   #após deformar, move para o canto superior direito
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #um ponto cujo centro apenas se move
        self.add(d1)   #adiciona à cena
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=1.0)   #move apenas o próprio centro
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #dois submobjects
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #adiciona à cena
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=1.0)   #desloca o centro de cada submobject pela sua própria quantidade
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: todos os três círculos **deformam na origem primeiro, depois se movem para longe** — o `apply_function` do círculo azul eleva o y de cada ponto pelo seu x (o círculo se distorce em um cisalhamento), o `apply_matrix` do círculo vermelho cisalha com uma matriz 3×3 (o mesmo viés, escrito de forma mais matemática), e o `apply_complex_function` do círculo verde trata `(x, y)` como um número complexo e aplica o mapeamento `0.5·e^{z}` (o círculo vira um formato de feijão); cada um é então colocado no canto superior esquerdo / centro superior / canto superior direito com um único `move_to`. Na linha de baixo, o `apply_function_to_position` do ponto amarelo apenas translada seu próprio centro (um ponto não tem forma para deformar), e o par azul-petróleo usa `apply_function_to_submobject_positions` para mover o centro de cada submobject 0,8 para cima, mantendo o espaçamento.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> Nota: **um bug upstream no ManimCE 0.21 puro; corrigido no lado do RTM**.
>
> A implementação de `VMobject.apply_function` descarta `about_point` / `about_edge` (ela apenas chama `super.apply_function(function)` internamente), então **no CE puro** `apply_function` e `apply_complex_function` em objetos vetoriais como `Circle` / `Square` / `Text` **não têm efeito mesmo se você passar `about_point`** — eles sempre usam a origem (nos testes o objeto é arremessado para longe completamente); `apply_matrix` e `apply_points_function_about_point` não são afetados e respeitam o ponto de referência normalmente.
>
> **Em um processo RTM isso não se aplica**: a cópia embarcada `real_time_manim/manim/mobject/types/vectorized_mobject.py` já repassa o ponto de referência para `super`, e o patch de runtime idempotente em `animations/homotopy.py` também corrige o caso em que **um manim externo foi importado primeiro**, então sob o RTM `apply_function(about_point=)` é respeitado. Os exemplos mantêm a solução alternativa de "**mover o objeto para a origem, depois deformar**" apenas para que sejam comparáveis quadro a quadro com CE sem patch.
>
> As duas funções de "posição" mudam o centro **instantaneamente**; você só obtém uma transição em combinação com `.animate`. Elas não alteram a forma — para alterar a forma, use as três primeiras.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | chamável | — | uma função que processa um **array de pontos** em lote: `f(points) -> points`, em que `points` tem shape `(N, 3)` |
| `about_point` | ponto ou `None` | `None` | ponto de referência da transformação |
| `about_edge` | vetor ou `None` | `None` | borda de referência da transformação |

> **Retorna**: self. Internamente, ele segue três etapas — "transladar até o ponto de referência → aplicar `func` → transladar de volta" — e é a **base compartilhada** de quase toda transformação geométrica, como `scale` / `rotate` / `stretch`. No dia a dia, `scale` / `rotate` bastam; mexa nele diretamente apenas quando precisar alterar um bloco inteiro de pontos de uma vez.

#### Exemplo: processando um array de pontos em lote

Uma linha horizontal primeiro multiplica seu array de pontos por 1,6 em torno do próprio centro (aumentando a escala de tudo), depois translada tudo 1,4 para baixo.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #um segmento horizontal
        ln.shift(UP * 1.5)
        self.add(ln)   #adiciona à cena
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=1.2)   #processa pontos em lote: escala 1,6 em torno do centro
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=1.2)   #translação em lote: desloca tudo para baixo
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: uma linha horizontal primeiro chama `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` — multiplicando o **array de pontos inteiro** (shape `(N, 3)`) por 1,6; como o ponto de referência é o próprio centro da linha, o efeito é um escalonamento proporcional em torno desse centro. A segunda chamada passa `lambda pts: pts + [0, -1.4, 0]` para deslocar todo o bloco de pontos 1,4 para baixo (a translação é insensível ao ponto de referência). `func` recebe o array inteiro de uma vez, calculando todos os pontos em uma só passada — mais rápido que um laço por ponto sobre `f(point)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> Nota: `func` recebe e retorna um array `(N, 3)` e **deve retornar o mesmo shape**; alterar o número de pontos corrompe a renderização. Sua diferença em relação a `apply_function` é "o bloco inteiro de pontos de uma vez" vs. "um callback por ponto" — o primeiro é mais suave para escalonamento/translação de objetos inteiros, o segundo para calcular a partir da posição de cada ponto. Para uma "transformação personalizada", prefira primeiro os métodos prontos `scale` / `stretch`.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `count` | `int` | — | quantas vezes a sequência de vértices é repetida (apenas `repeat`) |

> **Retorna**: self. `repeat(n)` copia a sequência de vértices n vezes como está — **a aparência não muda** enquanto a contagem de pontos dobra, o que pode deixar algumas animações de transição mais suaves; `reverse_points()` troca o início e o fim do caminho (normalmente também deixando a aparência inalterada, mas `get_start` / `point_from_proportion` todos invertem). Ambos atuam em toda a árvore de família.

#### Exemplo: `reverse_points` inverte a direção, `repeat` dobra a contagem de pontos

Um arco aberto: um ponto vermelho marca o ponto de 25% do caminho e, após `reverse_points()`, ele salta para a outra extremidade do arco conforme a direção se inverte; em seguida, `repeat(2)` leva a contagem de pontos de 32 para 64.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #um arco aberto: início e fim claramente distintos
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #um marcador em 25% do caminho
        self.add(arc, mark)   #adiciona à cena
        arc.reverse_points()   #inverte a direção do caminho: início e fim trocam (a aparência do arco não muda)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=1.0)   #o ponto de 25% salta para a outra extremidade com a direção
        print("points before repeat =", len(arc.points))   #a contagem de pontos após a inversão
        arc.repeat(2)   #repete a sequência de vértices duas vezes: a aparência não muda
        print("points after repeat =", len(arc.points))   #dobrada
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: em um arco amarelo de 252°, o ponto vermelho marca a posição "25% do caminho a partir do início" (o canto superior direito do arco). `reverse_points()` troca o início e o fim do caminho — a forma do arco não muda em nada, mas "25%" agora conta a partir do **novo início** (o antigo fim), então o ponto vermelho salta para o canto inferior esquerdo do arco: prova visual da mudança de direção. Depois, `repeat(2)` cola a sequência de vértices novamente como está, o arco parece idêntico, e o console imprime a contagem de pontos indo de 32 para 64.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> Nota: `repeat` / `reverse_points` alteram a **sequência de pontos**, não a aparência, então não espere que a imagem mude (os exemplos verificam isso imprimindo a contagem de pontos e a posição do ponto). Após uma inversão, `get_start()` / `get_end()` trocam, e `point_from_proportion` / `proportion_from_point`, que dependem da direção do caminho, calculam todos ao longo da nova direção; após `repeat`, o significado da proporção passada para `point_from_proportion` também muda (o caminho agora está dobrado), então lembre-se de não continuar usando proporções antigas como âncoras.

---

Veja também: [Escalonamento, Rotação e Alongamento](04-Escalonamento-rotação-e-alongamento.md) | [Medição](03-Medição-lendo-tamanhos-e-posições.md)
