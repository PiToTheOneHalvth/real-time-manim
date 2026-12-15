# Quadro e coordenadas

O **sistema de coordenadas lógico** da imagem: por padrão tem 8.0 de altura e 14.222... de largura (= 8×16/9), com o centro na origem — coordenadas como `to_edge(UP)` e `[7.11, 0, 0]` são todas calculadas dentro dessa caixa.

Este conjunto de chaves serve como **valores de referência de layout** no RTM: lê-las é tranquilo (as funções de layout funcionam normalmente e as imagens dos dois motores coincidem), mas **escrevê-las não é controlado** — a geração de imagens do RTM não tem garantia de ser igual à do ManimCE (o bug anterior de "curvas não escalam junto com retas" foi corrigido em 2026-10-16, mas os dois motores ainda as leem em momentos diferentes, veja os exemplos abaixo).

Se você quiser mover a câmera, use o `self.camera.frame` de `MovingCameraScene` (veja [Special Scenes / 01-MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md)).

## Parâmetros

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (tamanho lógico do quadro)

```python
config.frame_width: float = 14.222222   # largura lógica da imagem; frame_x_radius = metade dela
config.frame_height: float = 8.0        # altura lógica da imagem; frame_y_radius = metade dela
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | altura lógica da imagem (unidades manim). Legível: as margens de `to_edge` / `next_to` são calculadas a partir dela. **Não recomendado escrever**: a CE a lê quando a câmera é construída, o RTM a lê apenas durante a conversão da imagem, então as imagens dos dois motores não têm garantia de coincidir (veja o exemplo abaixo; o bug em que curvas/retas escalavam de forma inconsistente foi corrigido em 2026-10-16) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | largura lógica da imagem. Legível; **não recomendado escrever**, o mesmo que acima |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`. Escrevê-la também altera `frame_height`, mesma armadilha que acima |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`. Escrevê-la também altera `frame_width`, mesma armadilha que acima |

#### Exemplo: quadro padrão

Coloque pontos vermelhos nos quatro cantos da imagem e ponha um quadrado e um círculo no meio: os pontos vermelhos ficam exatamente encostados nos quatro cantos do quadro, o quadrado é quadrado e o círculo é redondo — a área visível é a caixa 16:9 de 14.222×8.0, e a conversão de coordenadas é uniforme e sem distorção.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        edge_x = 14.222222 / 2   # x da borda direita da imagem: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # y da borda superior da imagem: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # rotula o tamanho do quadro na tela
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # um ponto vermelho em cada canto: os quatro cantos do quadro
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # quadrado: prova de que o quadro não está distorcido
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # círculo: o mesmo que acima
        self.add(label)   # coloca o rótulo na cena
        win.play(FadeIn(corners), run_time=1.2)   # faz aparecer os pontos vermelhos nos quatro cantos
        win.play(Create(sq), Create(circ), run_time=1.5)   # desenha o quadrado e o círculo
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: primeiro calcula os quatro cantos da área visível a partir de `frame_width/2 ≈ 7.111` e `frame_height/2 = 4.0` e coloca um ponto vermelho em cada um; depois desenha um quadrado e um círculo no meio.

Se a proporção do quadro estivesse errada, o círculo seria esticado em uma elipse e o quadrado em um retângulo; no vídeo ambos têm formas padrão e os pontos vermelhos ficam exatamente nos quatro cantos, mostrando que a área visível é a caixa 16:9 de 14.222×8.0. O texto no topo imprime o tamanho atual do quadro.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> Nota: constantes como `edge_x = 14.222222 / 2` escritas diretamente no código são o mais robusto (coincidem com os padrões do `config` do manim); você também pode ler `config.frame_x_radius` diretamente, o que dá o mesmo resultado sob os padrões.
>
> Os pontos vermelhos são recuados em 0.25, então apenas revelam a fronteira sem sair da tela — perto demais e a borda da tela corta meio ponto.

#### Exemplo: reescrevendo o quadro (os dois motores se comportam de forma diferente)

O mesmo código divide pela metade `config.frame_x_radius` / `frame_y_radius` em `__init__` (quadro 7.11×4.0) e então coloca os mesmos objetos.

- **No ManimCE o campo de visão realmente cai pela metade** (a câmera lê o config na construção, e a imagem é ampliada para preencher a tela inteira).
- **No RTM retas e curvas escalam pelo mesmo fator** (o bug de conversão de curvas foi corrigido em 2026-10-16; o RTM lê a mesma chave de `config` durante a conversão da imagem).

Os dois lados acabam consistentes; este vídeo de exemplo foi re-renderizado em 2026-10-17 (`mean|diff|` 0.417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # lembra primeiro os dois raios padrão
        config.frame_x_radius = 3.555   # reescreve "frame_x_radius": a largura da imagem passa a ser 7.11
        config.frame_y_radius = 2.0     # reescreve "frame_y_radius": a altura da imagem passa a ser 4.0
        super().__init__(**kwargs)   # a câmera é construída aqui, a CE lê o quadro alterado

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=18,
                     color=WHITE).to_edge(UP, buff=0.3)   # rotula os raios reescritos na tela
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # os pontos vermelhos dos cantos posicionados para o quadro reescrito
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # quadrado: igual ao exemplo anterior
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # círculo: igual ao exemplo anterior
        self.add(label)   # coloca o rótulo na cena
        win.play(FadeIn(corners), run_time=1.2)   # faz aparecer os pontos vermelhos nos quatro cantos
        win.play(Create(sq), Create(circ), run_time=1.5)   # desenha o quadrado e o círculo
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
        config.frame_x_radius, config.frame_y_radius = self._saved   # restaura os padrões para não afetar os exemplos seguintes
```

O que este código faz: coloca exatamente os mesmos objetos do exemplo anterior, só que primeiro altera os dois raios do quadro para 3.555 / 2.0 em `__init__` (ou seja, quadro 7.11×4.0) antes de construir a cena, e os restaura no final.

A mudança está inteiramente na geração da imagem: o ManimCE lê o novo quadro, o campo de visão cai pela metade e os mesmos objetos preenchem a tela inteira; o RTM lê o mesmo `config.frame_height` durante a conversão da imagem, retas e curvas escalam pelo mesmo fator, e a imagem final coincide com o ManimCE (inconsistência de conversão curvas/retas corrigida em 2026-10-16, clipe re-renderizado em 2026-10-17).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> Nota:
>
> - **Não ajuste o quadro alterando as chaves de quadro do `config`** — CE e RTM têm cada um sua própria interpretação (a CE as lê quando a câmera é construída, o RTM durante a conversão da imagem), e as imagens não têm garantia de coincidir.
> - Para o campo de visão desejado use `self.camera.frame.animate.set(width=...)` de `MovingCameraScene` ([Special Scenes / 01-MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md)); esse caminho é consistente entre os dois motores.
> - `config` é global: lembre-se de restaurá-lo após o exemplo, caso contrário o layout de toda cena posterior também encolhe.

### `top` / `bottom` / `left_side` / `right_side` (pontos médios das bordas), `aspect_ratio` / `frame_size` (somente leitura)

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | somente leitura: as coordenadas do ponto médio da borda superior/inferior; para posicionar rótulos basta `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | somente leitura: as coordenadas do ponto médio da borda esquerda/direita, o mesmo que acima |
| `aspect_ratio` | `float` | `1.777...` | somente leitura: proporção de aspecto em pixels. Ela acompanha `MLWindow(w, h)` (em 16:9 é 16/9) e não é um valor fixo; para mudar o quadro, mude o tamanho da janela |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | somente leitura: `(pixel_width, pixel_height)`, o mesmo que acima |

#### Exemplo: pontos médios das bordas

Quatro pontos vermelhos são colocados nas posições de `top` / `bottom` / `left_side` / `right_side` e rotulados com seus nomes, e um cursor branco percorre os quatro em laço — essas quatro coordenadas são as âncoras mais úteis ao fazer layout.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        edge_x = 14.222222 / 2   # x da borda direita da imagem: a coordenada x de "right_side"
        edge_y = 8.0 / 2   # y da borda superior da imagem: a coordenada y de "top"
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: o ponto médio da borda superior
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: o ponto médio da borda direita
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: o ponto médio da borda inferior
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: o ponto médio da borda esquerda
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # cursor: começa em "left_side"
        self.add(pts, names, walker)   # coloca os quatro pontos de borda, as quatro linhas de nome e o cursor na cena
        win.play(FadeIn(pts), FadeIn(names), run_time=1.2)   # faz aparecer os quatro pontos de borda e os nomes
        win.play(walker.animate.move_to(pts[0]), run_time=1.0)   # o cursor vai até "top"
        win.play(walker.animate.move_to(pts[1]), run_time=1.0)   # o cursor vai até "right_side"
        win.play(walker.animate.move_to(pts[2]), run_time=1.0)   # o cursor vai até "bottom"
        win.play(Wait(1.6))   # espera 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: coloca os quatro pontos vermelhos respectivamente nos pontos médios das bordas superior, direita, inferior e esquerda (as coordenadas são `±frame_x_radius`, `±frame_y_radius`), os rotula com seus nomes ao lado, depois faz um cursor branco partir de `left_side` e percorrer `top`, `right_side`, `bottom` em sequência.

No vídeo dá para ver claramente essas quatro âncoras tocando exatamente os centros das quatro bordas da imagem — ao escrever o layout, use-as para encostar numa borda, ou simplesmente `move_to(config.top)`.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> Nota:
>
> - `top` / `bottom` / `left_side` / `right_side` são propriedades calculadas somente leitura; não tente atribuir a elas. Para pôr algo na borda, tanto `move_to(config.top)` quanto `to_edge(UP, buff=...)` funcionam.
> - `aspect_ratio` / `frame_size` também são somente leitura — "mudar o quadro" significa mudar `MLWindow(w, h)`: a proporção de aspecto em pixels decide `frame_width = frame_height * w / h` (demonstração no exemplo de `MLWindow` em [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)).

Dos três exemplos, `frame_layout` e `edge_points` são idênticos pixel a pixel (114 quadros / 1.90s, 156 quadros / 2.60s); `frame_override` tem a mesma contagem de quadros (114 quadros), e os dois lados acabam consistentes (o bug de inconsistência de conversão curvas/retas foi corrigido em 2026-10-16, clipe re-renderizado em 2026-10-17); para a comparação veja `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`.

---

Veja também: [01-Qualidade-e-Saída](01-Qualidade-e-Saída.md) | [03-Caminhos-e-Janelas](03-Caminhos-e-Janelas.md) | [05-Opções-de-Gravação-e-Janela-do-RTM](05-Opções-de-Gravação-e-Janela-do-RTM.md)
