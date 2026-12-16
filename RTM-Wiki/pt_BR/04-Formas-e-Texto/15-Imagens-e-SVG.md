# Imagens e SVG

As classes de entrada para colocar fotos bitmap e arquivos vetoriais SVG em uma cena. Um exemplo por classe, e cada exemplo altera cada um dos **parâmetros preenchíveis** daquela classe uma vez (`ImageMobjectFromCamera` e `VMobjectFromSVGPath` costumavam ser "não filmados separadamente" e agora foram adicionados).

> **Três armadilhas fáceis (todas verificadas nos exemplos, idênticas em ambos os motores)**
> 1. O nome da classe é **`ImageMobject`** (`m` minúsculo), não o `ImageMObject` de documentos antigos; `real_time_manim` exporta `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` e `Camera` no nível superior; `AbstractImageMobject` **não** está no nível superior e precisa ser importada de `manim.mobject.types.image_mobject` (normalmente você não a constrói diretamente).
> 2. `SVGMobject(..., svg_default={...})` é a tabela de estilo padrão **inteira**: toda chave precisa estar presente (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), e uma chave faltante gera `KeyError: 'color'`.
> 3. `VMobjectFromSVGPath(path_obj, ...)` quer um **`svgelements.Path` já analisado** (`se.Path("M 0 0 L 2 0 L 2 2 Z")`); passar uma string `d` diretamente gera `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` — o `str` escrito na tabela antiga da página está errado.

## Parâmetros

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | obrigatório | caminho da imagem (png/jpg…) ou um array de pixels; o exemplo usa `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` |
| `scale_to_resolution` | `int` | `1080` | a altura de resolução alvo para a qual a imagem é escalada; defina como `120` com `NEAREST` e ela pixeliza claramente |
| `invert` | `bool` | `False` | inversão de cores (comum para digitalizações/imagens com fundo escuro) |
| `image_mode` | `str` | `'RGBA'` | modo de pixel (`'RGBA'` com canal alfa, `'RGB'` sem) |

Métodos: `set_opacity(alpha)`, `get_pixel_array()` (retorna um array `uint8` de `(H, W, 4)`), `set_resampling_algorithm(algorithm)`.

#### Exemplo: padrão / baixa resolução + NEAREST / `invert` / `set_opacity` + `image_mode` / leitura do array de pixels

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título
        photo = os.path.join(ASSETS, "demo_photo.png")   # o parâmetro "filename_or_array": o caminho da imagem

        # —— padrão: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution reduzido + reamostragem NEAREST: pixelização ——
        b = ImageMobject(photo, scale_to_resolution=120)   # o parâmetro "scale_to_resolution"
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # o método "set_resampling_algorithm"
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: inverte as cores ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: sobrepõe semitransparente sobre outra ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # o método "set_opacity(alpha)"
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: imprime o shape do array de pixels como leitura ——
        arr = d.get_pixel_array()   # o método "get_pixel_array()"
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 2: ImageMobjectFromCamera —— usando a imagem da câmera como uma imagem
```

O que este código faz: o mesmo arquivo renderizado cinco vezes.

- O primeiro usa o padrão (`scale_to_resolution=1080`).
- O segundo reduz a resolução para 120 e troca o algoritmo de reamostragem para `NEAREST`, o que parece um mosaico de ladrilhos ao ser ampliado.
- O terceiro é `invert=True`, invertendo todas as cores.
- O quarto é `image_mode='RGB'` com `set_opacity(0.5)`, sobreposto semitransparente sobre outra cópia da mesma imagem, para que você veja a de baixo aparecendo.
- Por fim, o shape e o dtype de `get_pixel_array()` são impressos como leituras.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> Nota: `scale_to_resolution` decide "até quanto os pixels são reduzidos no carregamento", enquanto o tamanho com que a imagem aparece na tela é decidido por `.scale()`/`.set(height=…)`; o mosaico só é visível quando ambos são pequenos, então o exemplo deliberadamente reduz as duas direções.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `camera` | `Camera` | obrigatório | a câmera de origem; em uma cena é `self.camera`, e você precisa chamar `capture_mobject(...)` primeiro para capturar a imagem em `pixel_array` antes de haver qualquer conteúdo |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | o estilo padrão da moldura externa; o exemplo usa uma moldura amarela espessa `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

Métodos: `add_display_frame(**kwargs)` (adiciona/altera a moldura externa depois; os kwargs sobrescrevem `default_display_frame_config`), `get_pixel_array()`.

#### Exemplo: `capture_mobject` + a moldura do construtor + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— coloque alguns objetos na cena primeiro, depois os "fotografe" com a câmera ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # desenha estes três objetos no array de pixels da câmera

        # —— default_display_frame_config: especifica o estilo da moldura na construção ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # os parâmetros "camera / default_display_frame_config"
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # a moldura é uma amarela espessa

        # —— add_display_frame: adiciona a moldura depois (pode sobrescrever o estilo) ——
        img2 = ImageMobjectFromCamera(self.camera)   # o parâmetro "camera"
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # o método "add_display_frame(**kwargs)"
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 3: AbstractImageMobject —— os três métodos do array de pixels ===
```

O que este código faz: primeiro coloca três objetos na cena (um quadrado, um triângulo, um ponto) e usa `self.camera.capture_mobject(...)` para "fotografá-los" na câmera. Depois, a mesma imagem da câmera é transformada em dois objetos de imagem — o da esquerda recebe uma moldura amarela espessa na construção (`default_display_frame_config`), e o da direita usa a moldura padrão e depois `add_display_frame(stroke_color=TEAL, buff=0.1)` a altera para uma moldura verde-azulada.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> Nota: ele pega o `pixel_array` da câmera naquele **momento**, então a ordem é "colocar os objetos → `capture_mobject` → então construir o objeto de imagem"; alterar a cena depois não escreve de volta nesta imagem (é um instantâneo estático).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | obrigatório | altura da resolução alvo (a classe concreta `ImageMobject` preenche `1080` para você) |
| `pixel_array_dtype` | `str` | `'uint8'` | tipo do array de pixels; o exemplo escreve `"uint8"` e o imprime como leitura |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | o algoritmo de reamostragem usado ao escalar; o exemplo compara `Image.Resampling.BICUBIC` com `NEAREST` |

**Não a construa diretamente** (é uma classe base abstrata e também não é exportada no nível superior): quando você se importa com o array de pixels e a reamostragem, use seus métodos — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### Exemplo: `NEAREST` + `set_color` + uma comparação com `BICUBIC`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— uma classe base abstrata não é construída diretamente: pegue uma instância concreta e use seus métodos ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # os parâmetros "scale_to_resolution / pixel_array_dtype"
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # o método "set_resampling_algorithm"
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # o método "get_pixel_array()"
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: tinge o todo ——
        img.set_color(RED)   # o método "set_color(color)"
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— a mesma imagem com um algoritmo de reamostragem diferente (BICUBIC): bordas mais suaves ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # o parâmetro "resampling_algorithm"
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 4: SVGMobject —— arquivos vetoriais ===============================
```

O que este código faz: usa uma instância de `ImageMobject` para demonstrar a interface da classe base.

- Primeiro são dados `scale_to_resolution=200` e `pixel_array_dtype="uint8"`, com reamostragem `NEAREST`, e o dtype/shape de `get_pixel_array()` é lido uma vez e impresso abaixo.
- Depois `set_color(RED)` tinge a imagem inteira.
- À direita, a mesma imagem é colocada mas com `resampling_algorithm=BICUBIC`, e suas bordas são mais suaves que as da esquerda.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> Nota: `set_color()` "tinge uma camada de cor" sobre a imagem inteira (uma multiplicação), não uma substituição de paleta; para fade in/out, `set_opacity()` é mais natural.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | caminho do arquivo SVG (o exemplo usa `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg`) |
| `should_center` | `bool` | `True` | se move a forma para a origem e a centraliza; `False` mantém a origem do sistema de coordenadas do arquivo |
| `height` | `float \| None` | `2` | a altura após o carregamento (o exemplo usa `1.1`, `1.5`) |
| `width` | `float \| None` | `None` | escala pela largura (escolha um entre `height` e `width`; o exemplo usa `2.2`) |
| `color` | `ManimColor \| None` | `None` | uma única cor para tudo (preenchimento e contorno mudam); o exemplo usa `WHITE` |
| `opacity` | `float \| None` | `None` | opacidade geral; o exemplo usa `0.6` |
| `fill_color` | `ManimColor \| None` | `None` | cor de preenchimento; o exemplo usa `TEAL` |
| `fill_opacity` | `float \| None` | `None` | opacidade do preenchimento; o exemplo usa `0.8` |
| `stroke_color` | `ManimColor \| None` | `None` | cor do contorno; o exemplo usa `ORANGE` |
| `stroke_opacity` | `float \| None` | `None` | opacidade do contorno; o exemplo usa `1.0` |
| `stroke_width` | `float \| None` | `None` | largura do contorno; o exemplo usa `8` |
| `svg_default` | `dict \| None` | `None` | a tabela de estilo padrão **inteira** (toda chave precisa estar presente, caso contrário `KeyError: 'color'`); geralmente os parâmetros `fill_*`/`stroke_*` acima são mais fáceis |
| `path_string_config` | `dict \| None` | `None` | o config passado à análise de cada caminho (por exemplo `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | reutiliza o cache de análise para o mesmo arquivo; desative ao comparar desenhos |

Retorna um `SVGMobject` (seus subobjetos são os caminhos individuais, cada um dos quais pode ser recolorido/animado); o próprio `Text` é uma subclasse dele.

#### Exemplo: padrão / `height` + `color` / `width` / `should_center` / o conjunto de preenchimento e contorno / `svg_default` / recoloração caminho por caminho

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # o parâmetro "file_name"

        # —— padrão: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: apenas muda a altura e unifica a cor ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # os parâmetros "height / color"
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: escala pela largura (escolha um entre height e width) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # o parâmetro "width"
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: não mais centralizado (a origem fica na origem do arquivo) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # o parâmetro "should_center"
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— o conjunto de preenchimento/contorno + opacidade ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # os parâmetros "opacity / fill_* / stroke_* / use_svg_cache"
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: sobrescrevem os estilos padrão dentro do arquivo ——
        # svg_default é a tabela de estilo padrão **inteira** (toda chave precisa estar presente; faltando uma, é um KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # os parâmetros "svg_default / path_string_config"
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— os subobjetos são os caminhos individuais: você pode recolorí-los um a um ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # o primeiro caminho (a estrela)
        i7[1].set_color(GREEN)   # o segundo caminho (o círculo)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM


# ===== Exemplo 5: VMobjectFromSVGPath —— dados de caminho em mãos =================
```

O que este código faz: sete tomadas do mesmo ícone.

- Padrão: altura 2, centralizado.
- `height=1.1` mais `color=WHITE`.
- `width=2.2`.
- `should_center=False`: você pode ver que ele não é movido de volta para a origem.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` dados juntos, com `use_svg_cache=False`.
- `svg_default` recebe uma tabela de estilo inteira (preenchimento vermelho, contorno amarelo), junto com `path_string_config`.
- Por fim `i7[0]` (a estrela) e `i7[1]` (o círculo) são tingidos de roxo e verde, provando que os subobjetos são os caminhos individuais.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> Nota: `color` sobrescreve tanto o preenchimento quanto o contorno, então se você quer preenchimento e contorno em cores diferentes, não use `color`, use `fill_color` + `stroke_color`; uma vez que `svg_default` é dado, ele **substitui** todo o conjunto de estilos padrão (não é mesclado), e é por isso que o exemplo escreve todas as sete chaves.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | obrigatório | um objeto de caminho **já analisado**: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; passar uma `str` gera `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` |
| `long_lines` | `bool` | `False` | como segmentos retos longos são divididos (o exemplo compara com `True`) |
| `should_subdivide_sharp_curves` | `bool` | `False` | subdivide em cantos acentuados (o exemplo usa `True`) |
| `should_remove_null_curves` | `bool` | `False` | remove segmentos de comprimento zero (o exemplo usa `True`; dois pontos duplicados são deliberadamente inseridos no caminho) |

Cada folha de glifo de `Text` / `MathTex` é um objeto desse tipo (então na verdade ele vem sendo renderizado rotineiramente o tempo todo); você só precisa construir um manualmente quando "tem apenas os dados `d` em mãos e nenhum arquivo SVG".

#### Exemplo: um triângulo / `long_lines` / os três interruptores / um `d` copiado de um arquivo SVG

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=0.9)   # escreve o título

        # —— path_obj precisa ser um svgelements.Path já analisado (passar uma string diretamente gera erro) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # o parâmetro "path_obj"
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: como segmentos retos longos são divididos ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # o parâmetro "long_lines"
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: subdivide em cantos acentuados ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # o parâmetro "should_subdivide_sharp_curves"
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: descarta segmentos de comprimento zero ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # o parâmetro "should_remove_null_curves"
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— um d copiado de um arquivo SVG pode ser usado da mesma forma ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # aguarda para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: quatro strings `d` são entregues a `se.Path(...)` para análise, depois passadas a `VMobjectFromSVGPath`.

- Triângulo: o uso mais básico.
- Um caminho com uma curva: combinado com `long_lines=True`.
- Quadrado: combinado com `should_subdivide_sharp_curves=True`.
- Um caminho com pontos duplicados: combinado com `should_remove_null_curves=True`.

Por fim, o `d` da estrela é copiado de `demo_icon.svg` e desenhado da mesma forma.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> Nota: os comentários dos três interruptores `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` dizem "só é efetivo sob o renderizador OpenGL" — em caminhos não OpenGL passá-los **não** gera erro, a forma simplesmente não muda, e o exemplo os desenha todos para facilitar a comparação.

---

Veja também: [Text](08-Texto.md) · [Braces](16-Anotações-com-chaves.md) · [Contêineres e agrupamento](06-Contêineres-VGroup-e-agrupamento.md)
