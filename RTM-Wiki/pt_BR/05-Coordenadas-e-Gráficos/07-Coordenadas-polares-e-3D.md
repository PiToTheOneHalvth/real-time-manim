# Coordenadas polares e 3D

Esta seção trata de coordenadas não cartesianas e de 3D:

- `PolarPlane`, o plano polar (`plot_polar_graph` desenha uma linha para `r=f(θ)`);
- `ThreeDAxes`, o sistema de coordenadas 3D (conversão `c2p(x,y,z)`, `move_camera` rotaciona a visualização);
- `Axes.plot_surface`, superfícies paramétricas.

Todos os três exemplos são realmente renderizados (`surface` é abordado na última seção).

> Nota: uma cena 3D deve usar `ThreeDScene`, e você precisa conectar `self.play = win.play` antes de `move_camera`. `move_camera` chama `self.play` internamente, portanto, se você não fizer essa conexão, ocorre erro ou a imagem congela.

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

Plano polar: círculos concêntricos = marcações de raio, linhas radiais = marcações de ângulo; suporta `add_coordinates()` (números de raio + rótulos de ângulo).

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | raio máximo |
| `size` | `float \| None` | `None` | diâmetro do plano (uma vez informado, substitui a escala automática a partir do raio) |
| `radius_step` | `float` | `1` | espaçamento entre os círculos concêntricos |
| `azimuth_units` | `str` | `"PI radians"` | unidade do rótulo de ângulo: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | espaçamento das linhas radiais (número de frações de π) |
| `azimuth_direction` | `str` | `"CCW"` | sentido positivo do ângulo (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | tamanho da fonte do rótulo de ângulo |
| `background_line_style` | `dict \| None` | `None` | estilo dos círculos concêntricos e das linhas radiais (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | densidade das linhas de subdivisão esmaecidas (`0` as desativa) |

#### Exemplo: `plot_polar_graph` desenhando uma rosa de cinco pétalas

`PolarPlane(size=6)` rotula os ângulos em frações de π, `add_coordinates()` adiciona os números das marcações; `plot_polar_graph(lambda th: 2*sin(5θ))` desenha uma rosa de cinco pétalas.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        win.play(Write(title), run_time=1.0)   #escreve o título

        plane = PolarPlane(size=5,   #parâmetro "size": diâmetro do plano
                           azimuth_units="PI radians",   #parâmetro "azimuth_units": rotula os ângulos azimutais em frações de π
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #estilo dos círculos concêntricos e das linhas radiais
                           ).add_coordinates()   #"add_coordinates": números de raio + rótulos de ângulo
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": desenha uma curva polar para r=f(θ)
                                      theta_range=[0, TAU], color=ORANGE)   #rosa de cinco pétalas
        lab = VGroup(
            Text("plot_polar_graph", font_size=18, color=GREY_B),
            MathTex(r"(2\sin(5\theta))", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN, buff=0.3)   #rótulo de legenda do parâmetro
        win.play(Create(plane), FadeIn(lab), run_time=1.7)   #o plano polar (com rótulos) e a legenda aparecem juntos
        win.play(Create(rose), run_time=2.0)   #desenha a curva da rosa
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM


# ===== Exemplo 2: sistema de coordenadas 3D ThreeDAxes ==========================
```

O que este código faz:

- Os círculos concêntricos e as linhas radiais de `PolarPlane` formam uma grade estilizada uniformemente por `background_line_style`.
- `plot_polar_graph` aceita uma função escalar `r(θ)` (não um vetor `(x,y)`), amostra-a em `theta_range=[0, TAU]` e converte para pontos cartesianos para conectá-los; `2*sin(5θ)` é a clássica rosa de cinco pétalas.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> Nota:
>
> - A função passada para `plot_polar_graph` retorna um **raio** (escalar), não coordenadas.
> - RTM e CE diferem ligeiramente na ordem de desenho dos quadros intermediários de `Create(PolarPlane)` (a imagem final é idêntica); ao comparar quadro a quadro, aceite no quadro final.

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

Sistema de coordenadas 3D (a versão 3D de `Axes`): eixos x/y/z + conversão 3D `c2p(x, y, z)`, `add_coordinates(x, y, z)` adiciona marcações por eixo.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | intervalo de dados e passo das marcações de cada eixo |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | comprimento na tela de cada eixo |
| `z_axis_config` | `dict \| None` | `None` | estilo do eixo z |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | orientação do eixo z |
| `gloss` | `float` | `0.5` | **Parâmetro do upstream; o caminho de renderização Vulkan do RTM não o lê (sem efeito visual)** — ele aparece apenas nos shaders OpenGL do próprio manim (`manim/renderer/shaders/**/*.glsl`); o RTM não passa por esse caminho, então alterar esse valor não tem efeito |

#### Exemplo: `ThreeDAxes` + `move_camera` para ver a profundidade

Depois de configurar as marcações em `ThreeDAxes`, posicione dois pontos no espaço `c2p(1,1,2)` / `c2p(-2,2,-3)`; `move_camera(theta=-0.6, phi=1.1)` rotaciona para uma visualização 3D e a diferença de profundidade entre os dois pontos torna-se imediatamente visível.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #move_camera chama self.play internamente, então faça a conexão primeiro
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        self.add_fixed_in_frame_mobjects(title)
        win.play(Write(title), run_time=1.0)   #escreve o título

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #intervalo de dados dos três eixos
                        x_length=7, y_length=7, z_length=5)   #comprimento na tela de cada eixo
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": marcações dadas para x/z, padrão para y
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": coordenadas 3D de dados -> ponto da cena
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = MathTex(r"\mathrm{ThreeDAxes} + \mathrm{c2p}(1,1,2)\ \text{/}\ \mathrm{c2p}(-2,2,-3)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   #rótulo de legenda do método
        self.add_fixed_in_frame_mobjects(lab)
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #os eixos 3D e a legenda aparecem juntos
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.9)   #os dois pontos no espaço surgem com fade in
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #"move_camera": rotaciona para uma visualização 3D para mostrar a profundidade
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM


# ===== Exemplo 3: superfície paramétrica Axes.plot_surface =====================
```

O que este código faz:

- `self.play = win.play` conecta o `self.play` do manim à janela RTM (`move_camera` o chama internamente).
- `c2p(1,1,2)` converte coordenadas 3D de dados em um ponto da cena, entregue diretamente ao `Dot`.
- `move_camera(theta=-0.6, phi=1.1)` rotaciona a câmera — na visualização inicial a sobreposição dos pontos vermelho e verde esconde a profundidade, mas após a rotação a distância ao longo de z se abre imediatamente.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> Nota:
>
> - A **ordem** é `win.scene = self` primeiro, depois `self.play = win.play`, para que `move_camera` tenha efeito.
> - Os três argumentos de `add_coordinates` correspondem aos eixos x/y/z (`None` = marcações padrão).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` amostra `f(u, v)` em uma superfície paramétrica (`resolution=(segmentos u, segmentos v)`) e retorna uma `Surface`. Ela pode receber `FadeIn` / `Create` / ser transformada como um mobject comum.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | obrigatório | função de altura paramétrica `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | os dois intervalos de parâmetros |
| `resolution` | `Sequence[int]` | `(32,32)` | quantos segmentos cortar ao longo de u/v (menos segmentos, faces mais grosseiras) |

#### Exemplo: `plot_surface(sin(u)·cos(v))` para ver a ondulação da superfície

Desenhe `sin(u)*cos(v)` nos mesmos `ThreeDAxes`; `resolution=(12, 12)` mantém as faces claramente visíveis; por fim, `move_camera` rotaciona para uma visualização 3D para mostrar a ondulação.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, MathTex, Text, VGroup, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, RIGHT, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #move_camera chama self.play internamente, então faça a conexão primeiro
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #título da página
        self.add_fixed_in_frame_mobjects(title)   #pin the title to the screen: text stays upright when the camera turns
        win.play(Write(title), run_time=1.0)   #write the title

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #intervalo de dados dos três eixos
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": superfície paramétrica
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #intervalos u/v e resolução da grade
        lab = VGroup(
            Text("plot_surface", font_size=24, color=GREY_B),
            MathTex(r"(\sin(u)\cos(v))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   #rótulo de legenda do método
        self.add_fixed_in_frame_mobjects(lab)   #pin the caption too, so the camera cannot tilt it
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and caption arrive together
        win.play(FadeIn(surf), run_time=1.2)   #fade the surface in
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #turn to a 3D view to see the surface
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: `plot_surface` primeiro corta `u_range × v_range` em uma grade paramétrica de acordo com `resolution`; para cada célula da grade, ela toma os quatro cantos `c2p(u, v, f(u,v))` e os une em uma face, entregando-a então ao renderizador.

`resolution=(12, 12)` resulta em 144 faces no total; após o `FadeIn`, cada face é sombreada pela própria normal, então, após rotacionar a visualização, você consegue ver os picos e vales de `sin(u)·cos(v)`. Esta é uma **superfície paramétrica** — `u` / `v` não passam por `c2p`; eles são alimentados diretamente na função de altura própria de `plot_surface`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> Nota:
>
> - `plot_surface` é uma **superfície paramétrica** (`(u,v) → f(u,v)`), não é a mesma coisa que `plot` (`x → f(x)`).
> - `resolution` conta **segmentos**, não pontos: `(12, 12)` produz 12×12 = 144 faces; segmentos de menos fazem a superfície parecer poligonal.
>
> A versão RTM desta página está alinhada quadro a quadro com a versão ManimCE (198 quadros / 3.30s, `frames>4.0: 0`, coberta por `tests/test_plot_surface.py`).

---

Veja também: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Grades e o plano complexo](04-Grades-e-o-plano-complexo-NumberPlane-ComplexPlane.md) · [Plotagem de curvas de funções](05-Plotando-curvas-de-funções-plot-e-curvas-paramétricas.md)
