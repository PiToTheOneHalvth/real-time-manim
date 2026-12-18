# LinearTransformationScene

Uma cena de ensino com grades próprias (uma grade de fundo cinza mais uma grade de primeiro plano verde-azulada que é transformada), vetores de base `î`/`ĵ` e um sistema de rótulos, usando a família `apply_*` de métodos para reproduzir animações de transformação por matriz/função; se você quer apenas desenhar vetores sem transformar a grade, use [VectorScene](04-VectorScene.md).

Sob RTM tudo isso está verificado como funcionando (as opções do construtor, os quatro tipos de `apply_*` e os rótulos de transformação reescritos automaticamente).

## Parâmetros

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | se deve adicionar a grade de fundo cinza; desligar apenas isto ainda deixa **uma grade no quadro** (o plano de primeiro plano tem a sua própria), e para limpá-la você deve desligar também a próxima linha (exemplo 1, terceiro clipe) |
| `include_foreground_plane` | `bool` | `True` | se deve adicionar a grade de primeiro plano verde-azulada que é transformada; desligue-a e `self.plane` será `None`, então `apply_*` transforma apenas os vetores de base |
| `background_plane_kwargs` | `dict \| None` | `None` (estilo embutido de linhas finas cinza) | sobrescreve os parâmetros do `NumberPlane` de fundo; normalmente deixe vazio |
| `foreground_plane_kwargs` | `dict \| None` | `None` (`x/y_range=±frame_width`, `faded_line_ratio=1` embutidos) | sobrescreve os parâmetros do `NumberPlane` de primeiro plano; normalmente deixe vazio |
| `show_coordinates` | `bool` | `False` | a grade de fundo mostra os números das marcações; **aceita** `True` (exemplo 1, segundo clipe) |
| `show_basis_vectors` | `bool` | `True` | se deve mostrar `î`/`ĵ`; **aceita** `False` para ocultar os vetores de base |
| `basis_vector_stroke_width` | `float` | `6` | largura do contorno dos vetores de base, o mesmo parâmetro de [VectorScene](04-VectorScene.md) |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | a cor de `î`; **aceita** qualquer cor |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | a cor de `ĵ`; **aceita** qualquer cor |
| `leave_ghost_vectors` | `bool` | `False` | mantém o "fantasma" da posição antiga dos vetores de base após a transformação; **aceita** `True` (exemplo 1, quarto clipe) |
| `**kwargs` | `Any` | — | repassado para `VectorScene.__init__` → `Scene.__init__` (veja [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)) |

> **Retorna**: nenhum (constrói uma instância). As grades e os vetores de base são adicionados automaticamente por `setup()` quando a cena inicia e estão prontos para uso em `construct`.

#### Exemplo: alterando os parâmetros do construtor

Quatro clipes, cada um alterando uma etapa dos parâmetros do construtor: a montagem padrão, `show_coordinates=True`, ambos os planos desligados (restando apenas os vetores de base) e `leave_ghost_vectors=True` (com um cisalhamento para ver o fantasma).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # as subclasses preenchem os parâmetros do construtor a passar para LinearTransformationScene.__init__
    LABEL = ""         # as subclasses preenchem o texto do título deste clipe
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # subclasses com True executam um cisalhamento no final

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # passa as chaves em "KW" para LinearTransformationScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # as chamadas apply_* usam self.play internamente, então conecte-o à janela primeiro
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # o título superior mostra os parâmetros atuais do construtor
        cap.to_edge(UP)   # move o título para o topo do quadro
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # adiciona-o à cena (setup adiciona as grades e os vetores de base automaticamente)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # um cisalhamento horizontal: só então a opção de fantasma fica visível
            win.play(Wait(1.6))   # pausa de 1.6s para ver o fantasma
        win.close()   # fecha a janela RTM








```

O que este código faz: a classe base reúne os parâmetros do construtor em um dict `KW` e os passa para `LinearTransformationScene.__init__`, e as quatro subclasses alteram uma etapa cada.

- A primeira não passa nada, mostrando a montagem padrão (grade de fundo cinza + grade de primeiro plano verde-azulada + `î` verde/`ĵ` vermelho)
- A segunda é `show_coordinates=True`, e a grade de fundo ganha números nas marcações
- A terceira desliga ambos os planos, deixando apenas os dois vetores de base no quadro (o contraste mais forte)
- A quarta é `leave_ghost_vectors=True`: após um cisalhamento horizontal no final, os vetores de base deixam um fantasma na posição antiga

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> Nota: **desligar apenas o plano de fundo ainda deixa uma grade no quadro** (o plano de primeiro plano verde-azulado tem suas próprias linhas de grade), e para limpá-la completamente você deve desligar ambos os parâmetros — é por isso que o terceiro clipe existe. O fantasma se aplica apenas aos **vetores de base** (a grade não deixa fantasma), e ele só aparece quando "uma transformação acontece", então uma configuração estática não mostra nada. Os números de `show_coordinates` são desenhados no plano de fundo, então desligar esse plano naturalmente também os remove.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

Os quatro pontos de entrada de transformação linear, todos atuando sobre a grade de primeiro plano, os vetores de base e `moving_vectors` (incluindo o quadrado unitário):

- `apply_matrix` aplica a matriz M
- `apply_inverse` aplica a inversa de M (desfaz)
- `apply_transposed_matrix` recebe M e na verdade aplica sua transposta
- `apply_inverse_transpose` aplica a inversa da transposta

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | uma matriz 2×2 (uma lista serve); **aceita** qualquer matriz invertível; `apply_inverse` exige que a matriz seja invertível (uma matriz singular gera erro) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | o mesmo que acima; o que você passa é a matriz original "antes da transposição" — o que é realmente aplicado é a sua transposta (no exemplo, passar `[[1,1],[0,1]]` é na verdade um cisalhamento vertical) |
| `**kwargs` | `Any` | — | repassado para `self.play`: `run_time` (o exemplo usa `1.2`), `path_arc` e assim por diante. `path_arc` viaja pela propagação **no nível de play** (é assim que o `apply_transposed_matrix` do manim é escrito); antes de 2026-10-17, o `win.play()` do RTM só repassava `run_time`/`rate_func` e engolia isso, o que agora está corrigido (o setter de `Transform.path_arc` reconstrói `path_func`) |

> **Retorna**: nenhum (ele reproduz a animação via `self.play` internamente, então sob RTM você deve primeiro definir `self.play = win.play`).

#### Exemplo: alterando a família apply

Uma matriz de cisalhamento percorre quatro etapas: aplicar (cisalhamento horizontal) → inverter para desfazer → transpor (tornando-se um cisalhamento vertical) → inversa da transposta para desfazer. Quatro plays em sequência, e a direção em que a grade muda é visível a olho nu.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # todo apply_* chama self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=26, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # cisalhamento horizontal: toda a grade se inclina para cima e para a direita
        win.play(Wait(1.0))   # pausa de 1.7s

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # inverte M e a aplica, desfazendo a etapa anterior
        win.play(Wait(1.0))   # pausa de 1.7s

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # passa M, aplica sua transposta (um cisalhamento vertical)
        win.play(Wait(1.0))   # pausa de 1.7s

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # aplica a inversa da transposta, voltando à grade original
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: ele percorre o ciclo completo com uma única matriz, `[[1, 1], [0, 1]]`.

- (1) `apply_matrix` cisalha a grade horizontalmente (inclina a direção x)
- (2) `apply_inverse` a inverte de volta para uma grade ortogonal
- (3) `apply_transposed_matrix` aplica a transposta, transformando a grade em um cisalhamento vertical (visivelmente diferente de (1))
- (4) `apply_inverse_transpose` aplica a inversa da transposta e retorna à grade original mais uma vez

A "direção de ação" dos quatro métodos pode ser comparada um após o outro na mesma tela.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> Nota: os parâmetros de `apply_transposed_matrix` / `apply_inverse_transpose` são a **matriz original** (o método a transpõe internamente), então não passe uma matriz já transposta. `apply_inverse` lança `LinAlgError` diretamente para uma matriz singular (determinante 0). `run_time` é repassado para `self.play` e pode ser passado a todos os quatro métodos.

### apply_nonlinear_transformation / apply_function

Dois pontos de entrada não lineares: o primeiro subdivide a grade de primeiro plano antes (`prepare_for_nonlinear_transform`) e então aplica a função (linhas suaves onde ela curva), o segundo aplica a função ponto a ponto (bom para um esticamento simples).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | a função de transformação de ponto: ela recebe `[x, y, z]` e **deve retornar três componentes** `np.array([x', y', z'])` (não descarte `p[2]`); **aceita** qualquer função ponto a ponto |
| `added_anims` | `list[Animation]` | `[]` | apenas `apply_function`: outras animações reproduzidas ao mesmo tempo que a transformação |
| `**kwargs` | `Any` | — | repassado para `self.play`: `run_time` (o exemplo usa `1.6`) e assim por diante |

> **Retorna**: nenhum (ele reproduz a animação via `self.play` internamente).

#### Exemplo: alterando as transformações não lineares

Duas funções ponto a ponto reproduzidas em sequência: `swirl` (quanto mais longe da origem, mais gira) e `squash` (achatando verticalmente com `tanh`, o que a mantém limitada).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # todo apply_* chama self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=26, color=YELLOW)   # texto da legenda superior (conteúdo trocado depois)
        cap.to_edge(UP)   # move o título para o topo do quadro
        self.add(cap)   # adiciona-o à cena
        self.add_unit_square(animate=False)   # adiciona um quadrado unitário para tornar a curvatura mais óbvia

        def swirl(p):   # gira pela distância até a origem: quanto mais longe, mais gira
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # gira 0.5 radianos a mais por unidade de raio
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # achata verticalmente: quanto mais longe do eixo x, mais forte a compressão
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh mantém limitado

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # subdivide o plano primeiro, depois aplica a função
        win.play(Wait(1.2))   # pausa de 2.0s

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # aplica a função a cada ponto diretamente
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro coloca um quadrado unitário na tela como referência, depois (1) `apply_nonlinear_transformation(swirl)` — cada ponto gira `0.5 × radius` radianos em torno da origem, então a grade inteira gira formando um redemoinho e o quadrado é torcido em bordas curvas; (2) `apply_function(squash)` — a coordenada y passa por `3·tanh(y/3)`, então quanto mais longe do eixo x, mais forte a compressão (as linhas de grade distantes se aglomeram em faixas densas enquanto o centro permanece como estava), e o quadrado é achatado lateralmente.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> Nota: a assinatura da função é `p -> np.array([x', y', z'])`, e o valor de retorno **deve ter três componentes** (`p[2]` é a componente z; apenas copie-a), retornar duas gera um erro de shape.
>
> `apply_nonlinear_transformation` subdivide a grade primeiro (linhas mais suaves, quadros mais pesados), enquanto `apply_function` vai ponto a ponto (bom para transformações suaves como `squash`). Ambos atuam ao mesmo tempo sobre a grade de primeiro plano, os vetores de base, o quadrado unitário e `moving_vectors`.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | conteúdo do título; uma `str` passa pela tipografia `Tex` e automaticamente ganha uma barra de fundo e entra na camada de primeiro plano |
| `scale_factor` | `float` | `1.5` | escala apenas para um título `str` (ignorado se já for um `Mobject`); o título é fixado com `to_edge(UP)` no **topo do quadro** e pressiona o conteúdo superior (por isso o texto de legenda do exemplo 4 vai embaixo) |
| `animate` | `bool` | `False` | com `True` ele reproduz `Write` internamente (sob RTM defina `self.play = win.play` primeiro) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | apenas `get_unit_square`: a cor do quadrado |
| `opacity` | `float` | `0.3` | apenas `get_unit_square`: opacidade do preenchimento |
| `stroke_width` | `float` | `3` | apenas `get_unit_square`: largura do contorno |
| `**kwargs` | `Any` | — | apenas `add_unit_square`: repassado para a animação (`run_time` e assim por diante) |

> **Retorna**: `add_title` / `add_unit_square` retornam `Self` (já na cena e registrados como transformáveis); `get_unit_square` apenas constrói um `Rectangle`.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | uma lista de coordenadas (como `[2, 1]`) ou um `Arrow` pronto; registrado em `moving_vectors` para que `apply_*` o transforme junto |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | apenas `add_vector`: cor do vetor |
| `animate` | `bool` | `False` | apenas `add_vector`: diferentemente de `VectorScene`, **nenhuma animação é reproduzida por padrão**; passe `True` para uma entrada `GrowArrow` (exemplo 4) |
| `label` | `MathTex \| str` | — | apenas `add_transformable_label`: o rótulo reescrito automaticamente em uma transformação (o `w` no exemplo) |
| `transformation_name` | `str \| MathTex` | `"L"` | apenas `add_transformable_label`: o prefixo após a reescrita, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (constrói automaticamente `L(...)`) | apenas `add_transformable_label`: rótulo reescrito totalmente personalizado |
| `label_scale_factor` | `float` | `0.8` | apenas `add_transformable_label`: escala do rótulo |
| `**kwargs` | `Any` | — | repassado para `Arrow` / a animação / a criação do rótulo |

> **Retorna**: `add_vector` retorna um `Arrow`; `write_vector_coordinates` retorna uma `Matrix` (uma matriz coluna, também adicionada à camada de primeiro plano); `add_transformable_label` retorna um `MathTex`.

#### Exemplo: alterando a composição

Os métodos acima são encadeados em uma "aula de álgebra linear" completa: título → quadrado unitário → vetor → matriz de coordenadas → rótulo reescrevível → girar 90°, tudo conectado.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # troca instantaneamente o texto da legenda superior sem gastar tempo de animação
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # apenas para ComposeDemo: coloca a legenda embaixo para abrir espaço para add_title no topo
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   # add_title / add_unit_square / add_vector chamam self.play internamente, então conecte-o à janela primeiro
        cap = Text("", font_size=26, color=YELLOW)   # coloque a legenda embaixo para abrir espaço para o título no topo
        cap.to_edge(DOWN)   # move o título para a parte inferior do quadro
        self.add(cap)   # adiciona-o à cena

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # o grande título superior (ganha automaticamente uma barra de fundo e entra na camada de primeiro plano)
                       scale_factor=0.9, animate=True)   # com animate=True ele reproduz Write internamente
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # pausa de 2.1s

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # desenha o quadrado unitário (DrawBorderThenFill)
        win.play(Wait(1.0))   # pausa de 1.7s

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # adiciona um vetor e o registra em moving_vectors
        win.play(Wait(1.2))   # pausa de 2.0s

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # escreve as coordenadas como matriz coluna
        win.play(Wait(1.2))   # pausa de 2.0s

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # um rótulo reescrito automaticamente em uma transformação
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # pausa de 2.0s

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # gira 90°: o quadrado fica vertical, o rótulo é reescrito com a matriz
        win.play(Wait(1.6))   # pausa de 1.6s e termina
        win.close()   # fecha a janela RTM
```

O que este código faz: o clipe inteiro demonstra "como um conjunto de elementos de ensino se conecta".

- (1) `add_title(..., animate=True)` faz `Write` do grande título no topo (com uma barra de fundo automaticamente)
- (2) `add_unit_square(animate=True)` desenha o quadrado unitário
- (3) `add_vector([2, 1], animate=True)` faz o vetor amarelo crescer com `GrowArrow` e o registra em `moving_vectors`
- (4) `write_vector_coordinates(v)` escreve a matriz coluna `★[2, 1]` ao lado dele
- (5) `add_transformable_label(v, "w", ...)` adiciona um rótulo que é reescrito com a transformação
- (6) `apply_matrix` gira 90° — o quadrado fica vertical, o vetor aponta para cima e para a esquerda, o rótulo `w` é reescrito para `L(w)`, e a matriz de coordenadas permanece no lugar (a camada de primeiro plano não participa da transformação)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> Nota: `add_title` é fixado no **topo** do quadro, então este exemplo coloca o texto da legenda embaixo (`say_low`) — abra espaço para o título da mesma forma nas suas próprias cenas.
>
> Em `LinearTransformationScene`, `add_vector` **tem `animate=False` por padrão** (o oposto do `True` de `VectorScene`), então passe-o explicitamente para uma animação de entrada.
>
> A reescrita do rótulo acontece enquanto `apply_*` é reproduzido (no final do vídeo `w` → `L(w)`); a matriz coluna está na camada de primeiro plano e **não se move com a transformação**, o que é intencional (os valores das coordenadas são os anteriores à transformação).

---

Veja também: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-cena-3D.md), [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)
