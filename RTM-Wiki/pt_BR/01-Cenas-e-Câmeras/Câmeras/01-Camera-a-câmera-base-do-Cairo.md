# Camera (a câmera base do Cairo)

A câmera base que discretamente faz o trabalho por trás de toda cena: o RTM a constrói para você a partir da janela, e você dificilmente vai construí-la à mão. No uso cotidiano, apenas três coisas são de fato utilizáveis: a cor de fundo, o teste `is_in_frame` e a ordem de desenho `use_z_index`.

Os demais parâmetros do construtor, e a metade "ler pixels / capturar quadros à mão" da API, pertencem ao pipeline de pixels do Cairo — o RTM renderiza com Vulkan e não tem ligação para eles (marcados abaixo).

## Parâmetros

### class Camera (parâmetros do construtor)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | caminho da imagem de fundo; **não conectado**: imagens de fundo pertencem à composição de pixels do Cairo, que a renderização vetorial do RTM não reconhece |
| `frame_center` | `Point3D` | `ORIGIN` | centro do quadro; **não é aconselhável alterar**: o CE desloca o quadro por ele, enquanto o quadro do RTM permanece fixo no centro (ele só muda o centro usado pelo teste `is_in_frame`), de modo que os dois motores diferem |
| `image_mode` | `str` | `"RGBA"` | modo de pixel; **não conectado** (apenas pixel-array; o RTM não tem `pixel_array`) |
| `n_channels` | `int` | `4` | número de canais de pixel; **não conectado**, como acima |
| `pixel_array_dtype` | `str` | `"uint8"` | dtype do pixel-array; **não conectado**, como acima |
| `cairo_line_width_multiple` | `float` | `0.01` | múltiplo da largura de linha do Cairo; **não conectado**: o RTM rasteriza os contornos por conta própria e não usa esse fator |
| `use_z_index` | `bool` | `True` | se deve desenhar ordenado por `z_index`; **aceita** `True`/`False`, efetivo nos dois motores (alterar o atributo em tempo de execução também funciona, veja o exemplo 3) |
| `background` | `PixelArray \| None` | `None` | pixel-array de fundo inicial; **não conectado**, apenas pixel-array |
| `pixel_height` | `int \| None` | `None` → usa `config` | altura em pixels registrada pela câmera Cairo; **não determina a saída do RTM**: a altura da saída vem de `MLWindow(w, h)` / do `width=`/`height=` do gravador (padrão 1080), então alterar isso não modifica a imagem |
| `pixel_width` | `int \| None` | `None` → usa `config` | largura em pixels registrada pela câmera Cairo; da mesma forma, a largura da saída vem de `MLWindow(w, h)` (padrão 1920) |
| `frame_height` | `float \| None` | `None` → usa `config` | altura lógica do quadro (padrão 8.0); **não é aconselhável alterar**: as coordenadas seguem o quadro do `config`, e os parâmetros do construtor não chegam à câmera de qualquer maneira |
| `frame_width` | `float \| None` | `None` → usa `config` | largura lógica do quadro (padrão 14.222, atualizada pela proporção de pixels de `MLWindow`); como acima |
| `frame_rate` | `float \| None` | `None` → usa `config` | taxa de quadros registrada pela câmera Cairo; **não determina a saída do RTM**: a taxa de quadros vem de `MLWindow(..., fps=)` / do `fps=` do gravador (padrão 60) |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | cor de fundo; qualquer cor é aceita, mas o parâmetro do construtor não consegue passar (veja abaixo), então a propriedade é mais direta (exemplo 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | opacidade do fundo 0–1; legível e gravável, mas a saída não muda (exemplo 1) |
| `**kwargs` | `Any` | — | parâmetros de palavra-chave extras (listados na assinatura) |

**Retorna**: nada (constrói uma instância). Todo parâmetro que é `None` automaticamente assume o valor de mesmo nome em `config`.

Por que esta seção não tem vídeo: o `Scene` armazena apenas a **classe** `camera_class`, e o renderizador constrói a câmera com uma chamada sem argumentos `camera_class()` — os parâmetros do construtor simplesmente não conseguem passar (para passá-los você precisa usar `functools.partial(Camera, ...)` ou uma subclasse que sobrescreva os padrões).

E nenhum desses parâmetros vale o esforço:

- os parâmetros do pipeline de pixels, que o RTM não usa de jeito nenhum;
- os dois relacionados ao fundo — altere a propriedade diretamente (exemplo 1);
- `use_z_index` — alterar o atributo em tempo de execução funciona igualmente bem (exemplo 3).

### Camera.background_color / Camera.background_opacity (propriedades)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | a atribuição reconstrói o fundo imediatamente; **aceita** qualquer string ou constante de cor (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **legível e gravável, mas o quadro de saída não muda** — o vídeo armazena apenas RGB, sem canal alfa |

**Retorna**: o getter retorna `ManimColor` / `float`; o setter não retorna nada, e a atribuição tem efeito imediato (não precisa esperar a animação do próximo quadro).

#### Exemplo: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela do RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #um quadrado azul como referência
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #legenda no topo
        self.add(sq, cap)   #adiciona o quadrado e a legenda à cena
        win.play(FadeIn(sq), run_time=1.0)   #o quadrado surge com fade: neste momento ainda o fundo preto padrão
        win.play(Wait(0.9))   #segura 0.9s
        self.camera.background_color = "#1E3A5F"   #muda a cor de fundo: a atribuição tem efeito imediato
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #troca o texto da legenda pela cor de fundo
        win.play(Wait(1.5))   #segura 1.5s para ver o fundo azul-marinho
        self.camera.background_opacity = 0.6   #muda a opacidade do fundo: legível e gravável
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #lê a opacidade de volta: a saída é um MP4 opaco
        self.add(info)   #adiciona a leitura à cena
        win.play(Wait(1.6))   #segura 1.6s: o quadro não desbota
        win.close()   #fecha a janela do RTM
```

O que este código faz: primeiro coloca um quadrado azul no quadro; neste momento o fundo ainda é o preto padrão do manim.

Depois, a única linha `self.camera.background_color = "#1E3A5F"` troca o fundo para azul-marinho — nenhuma animação precisa ser executada; o quadro muda no instante em que a atribuição acontece, e você consegue ver claramente o fundo trocar de cor no vídeo.

Em seguida ele grava `background_opacity = 0.6` e imprime o valor atual na tela: o valor pode ser lido e gravado, mas a saída é um MP4 opaco (somente RGB), então o quadro na segunda metade não se altera.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> Nota:
>
> - a cor de fundo pode ser alterada a qualquer momento e tem efeito imediato, então uma "transição de troca de cor" não precisa de animação extra.
> - `background_opacity` é apenas um número registrado na câmera e é descartado ao exportar o vídeo — para um efeito translúcido defina `fill_opacity` no próprio mobject, e não espere que o fundo desbote.
> - `MLWindow(w, h)` renderiza exatamente o tamanho solicitado; uma combinação válida mas não testada imprime uma linha de aviso, e um tamanho fora do intervalo levanta `OutputFormatError`.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto a testar; **aceita** qualquer mobject (seus filhos não são contados separadamente) |

**Retorna**: `bool`. Um teste puramente matemático contra os limites do visor: se o objeto estiver inteiramente fora da tela retorna `False`, e **mostrar nem que seja um fio conta como `True`** (no RTM o visor segue o quadro atual: o padrão 1920×1080 corresponde a 14.222×8, `config.frame_width` muda com a proporção de `MLWindow(w, h)`, centro `ORIGIN`; no `MovingCamera` ele é calculado a partir do seu `frame`).

#### Exemplo: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela do RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #o quadrado no meio da tela: dentro do visor
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #o círculo distante: fora do visor
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #legenda no topo
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #primeiro conjunto de leituras: quadrado True, círculo False
        self.add(near, far, cap, info)   #adiciona os quatro objetos à cena
        win.play(FadeIn(near), run_time=1.0)   #o quadrado surge com fade
        win.play(Wait(1.0))   #segura 1.0s
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #empurra o quadrado para fora do visor
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #segundo conjunto de leituras: o quadrado passa a False
        win.play(Wait(1.6))   #segura 1.6s e encerra
        win.close()   #fecha a janela do RTM
```

O que este código faz: coloca um quadrado no meio da tela e um círculo bem à direita (tão longe que é completamente invisível), e primeiro lê um conjunto de resultados de `is_in_frame` na tela — quadrado `True`, círculo `False`; depois desliza o quadrado para fora do quadro e testa novamente após a animação, e a leitura passa a `False`.

O teste inteiro é um cálculo puramente geométrico que não toca na renderização, então chamá-lo a qualquer momento retorna instantaneamente; ele é frequentemente usado para lógicas como "trocar o enquadramento quando um objeto sai do quadro".

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> Nota:
>
> - o critério é "ele intersecta o visor", e um objeto metade fora da tela ainda retorna `True`; o círculo colocado em `RIGHT * 10` e adicionado à cena é completamente invisível, que é exatamente o efeito de `False` — você não precisa adivinhar se algo está na tela, basta perguntar a ele.
> - o visor de uma `Camera` simples acompanha o quadro atual (padrão 14.222×8, atualizado com a proporção de `MLWindow`); `frame_center` também desloca o centro do teste (mas a imagem não se move, veja a tabela acima), então em caso de dúvida, deixe `frame_center` em paz.

### Camera.use_z_index

**O que ele faz**: se deve desenhar ordenado por `z_index`. O atributo é legível e gravável (`True`/`False`), e alterá-lo tem efeito no próximo quadro.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **aceita** `True` (ordenado por `z_index`, maior `z_index` desenhado por cima) / `False` (desenhado na ordem de adição, adições posteriores por cima) |

**Retorna**: nada (uma atribuição de atributo comum).

#### Exemplo: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela do RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #o quadrado azul: adicionado à cena primeiro
        a.z_index = 1   #ordem z alta: desenhado por cima quando use_z_index=True
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #o quadrado vermelho: adicionado à cena depois
        b.z_index = 0   #ordem z baixa: desenhado por cima apenas quando desenhando puramente na ordem de adição
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #legenda no topo
        self.add(a, b, cap)   #adiciona a depois b à cena
        win.play(Wait(1.7))   #segura 1.7s: azul por cima (desenhado ordenado por z_index)
        self.camera.use_z_index = False   #desliga a ordem z: muda para desenhar na ordem de adição
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #troca o texto da legenda de acordo
        win.play(Wait(1.7))   #segura 1.7s: vermelho por cima (adições posteriores desenhadas por cima)
        win.close()   #fecha a janela do RTM
```

O que este código faz: dois quadrados translúcidos empilhados com um deslocamento; o azul é adicionado primeiro mas tem `z_index=1`, o vermelho é adicionado depois mas tem `z_index=0`.

Na primeira metade `use_z_index=True` (o padrão), o desenho é ordenado por `z_index` e a sobreposição fica com o azul sobre o vermelho; no meio, a única linha `self.camera.use_z_index = False` desliga a ordem z e muda imediatamente para desenhar na ordem de adição, invertendo a sobreposição para vermelho sobre azul.

O mesmo par de objetos na mesma posição; mudando apenas este único booleano inverte-se toda a empilhagem.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> Nota: este é um atributo de tempo de execução e a câmera não precisa ser reconstruída — parâmetros do construtor não conseguem entrar na `Camera` (veja o topo desta página), então basta escrever `self.camera.use_z_index = False`.
>
> Além disso, quando dois objetos têm o mesmo `z_index` os dois modos parecem exatamente iguais (ambos seguem a ordem de adição), então para ver uma diferença você deve dar aos objetos valores de `z_index` diferentes, como no exemplo.

### Leitura de pixels e captura manual (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: os objetos a capturar |
| `mobject` | `Mobject` | — | `capture_mobject`: o objeto a capturar |
| `**kwargs` | `Any` | — | repassado para `get_mobjects_to_display`, por exemplo `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: quando `None`, usa o quadro atual |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: recebe um par de coordenadas (x,y) e retorna um array float RGBA de 4 elementos |

**Retorna**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` não retornam nada; `get_image` retorna um `PIL.Image.Image`.

**Sem vídeo**: estes quatro são APIs do pipeline de pixel-array do Cairo — eles desenham o quadro em `camera.pixel_array` e o leem de volta. O RTM usa renderização vetorial Vulkan e vai direto para a janela/codificador após desenhar, então não há pixel-array legível algum, e essas chamadas não conseguem obter a imagem do quadro atual.

Para "pegar um quadro", use `fast_record_scene` para produzir um clipe e depois extraia um quadro com ffmpeg.

**Uma distinção adicional**: o `background_image` da **câmera** (um parâmetro do construtor) não está conectado no RTM (veja a tabela de parâmetros no topo desta página); o que se quer dizer aqui é `Mobject.color_using_background_image`, para **um mobject** — o RTM apenas usa a cor média dessa imagem como cor de contorno do objeto (`real_time_manim/background_color.py:1-40`), o que não tem nada a ver com "pegar um quadro como fundo" e nem é um método de captura de quadro.

---

Veja também: [MovingCamera](02-MovingCamera-a-câmera-móvel.md), [ThreeDCamera](03-ThreeDCamera-a-câmera-3D.md), [MovingCameraScene](../Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md), [Noções básicas de Scene](../Cenas/01-Fundamentos-de-cena.md)
