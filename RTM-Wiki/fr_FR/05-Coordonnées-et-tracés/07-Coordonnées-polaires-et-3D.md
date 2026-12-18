# Coordonnées polaires et 3D

Cette section traite des coordonnées non cartésiennes et de la 3D :

- `PolarPlane`, le plan polaire (`plot_polar_graph` trace une ligne pour `r=f(θ)`) ;
- `ThreeDAxes`, le système de coordonnées 3D (conversion `c2p(x,y,z)`, `move_camera` fait tourner la vue) ;
- `Axes.plot_surface`, les surfaces paramétriques.

Les trois exemples sont réellement rendus (`surface` est couvert dans la dernière section).

> Remarque : une scène 3D doit utiliser `ThreeDScene`, et vous devez brancher `self.play = win.play` avant `move_camera`. `move_camera` appelle `self.play` en interne, donc si vous ne le branchez pas, cela provoque une erreur ou l'image se fige.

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

Plan polaire : cercles concentriques = graduations de rayon, droites radiales = graduations d'angle ; prend en charge `add_coordinates()` (nombres de rayon + étiquettes d'angle).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | rayon maximal |
| `size` | `float \| None` | `None` | diamètre du plan (s'il est fourni, il remplace la mise à l'échelle automatique à partir du rayon) |
| `radius_step` | `float` | `1` | espacement entre les cercles concentriques |
| `azimuth_units` | `str` | `"PI radians"` | unité des étiquettes d'angle : `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | espacement des droites radiales (nombre de fractions de π) |
| `azimuth_direction` | `str` | `"CCW"` | sens des angles positifs (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | taille de police des étiquettes d'angle |
| `background_line_style` | `dict \| None` | `None` | style des cercles concentriques et des droites radiales (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | densité des lignes de subdivision atténuées (`0` les désactive) |

#### Exemple : `plot_polar_graph` dessine une rose à cinq pétales

`PolarPlane(size=6)` étiquette les angles en fractions de π, `add_coordinates()` ajoute les nombres de graduation ; `plot_polar_graph(lambda th: 2*sin(5θ))` dessine une rose à cinq pétales.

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
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        plane = PolarPlane(size=5,   #paramètre "size" : diamètre du plan
                           azimuth_units="PI radians",   #paramètre "azimuth_units" : étiqueter les angles azimutaux en fractions de π
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #style des cercles concentriques et des droites radiales
                           ).add_coordinates()   #"add_coordinates" : nombres de rayon + étiquettes d'angle
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph" : trace une courbe polaire pour r=f(θ)
                                      theta_range=[0, TAU], color=ORANGE)   #rose à cinq pétales
        lab = VGroup(
            Text("plot_polar_graph", font_size=18, color=GREY_B),
            MathTex(r"(2\sin(5\theta))", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN, buff=0.3)   #étiquette de légende de la méthode
        win.play(Create(plane), FadeIn(lab), run_time=1.7)   #le plan polaire (avec étiquettes) et la légende apparaissent ensemble
        win.play(Create(rose), run_time=2.0)   #trace la courbe de la rose
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM


# ===== Exemple 2 : système de coordonnées 3D ThreeDAxes ==========================
```

Ce que fait ce code :

- Les cercles concentriques et les droites radiales de `PolarPlane` forment une grille stylisée uniformément par `background_line_style`.
- `plot_polar_graph` accepte une fonction scalaire `r(θ)` (et non un vecteur `(x,y)`), l'échantillonne sur `theta_range=[0, TAU]`, puis la convertit en points cartésiens à relier ; `2*sin(5θ)` est la rose à cinq pétales classique.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> Remarque :
>
> - La fonction passée à `plot_polar_graph` renvoie un **rayon** (scalaire), pas des coordonnées.
> - RTM et CE diffèrent légèrement dans l'ordre de dessin des images intermédiaires de `Create(PolarPlane)` (l'image finale est identique) ; lors d'une comparaison image par image, validez sur l'image finale.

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

Système de coordonnées 3D (la version 3D de `Axes`) : axes x/y/z + conversion 3D `c2p(x, y, z)`, `add_coordinates(x, y, z)` ajoute les graduations par axe.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | plage de données et pas des graduations de chaque axe |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | longueur à l'écran de chaque axe |
| `z_axis_config` | `dict \| None` | `None` | style de l'axe z |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | orientation de l'axe z |
| `gloss` | `float` | `0.5` | **Paramètre en amont ; le chemin de rendu Vulkan de RTM ne le lit pas (aucun effet visuel)** — il n'apparaît que dans les shaders OpenGL propres à manim (`manim/renderer/shaders/**/*.glsl`) ; RTM ne passe pas par ce chemin, donc modifier cette valeur n'a aucun effet |

#### Exemple : `ThreeDAxes` + `move_camera` pour voir la profondeur

Après avoir configuré les graduations sur `ThreeDAxes`, placez deux points de l'espace `c2p(1,1,2)` / `c2p(-2,2,-3)` ; `move_camera(theta=-0.6, phi=1.1)` fait tourner vers une vue 3D et la différence de profondeur entre les deux points devient immédiatement visible.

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
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   #move_camera appelle self.play en interne, donc branchez-le d'abord
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        self.add_fixed_in_frame_mobjects(title)
        win.play(Write(title), run_time=1.0)   #écrit le titre

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #plage de données des trois axes
                        x_length=7, y_length=7, z_length=5)   #longueur à l'écran de chaque axe
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates" : graduations données pour x/z, par défaut pour y
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p" : coordonnées de données 3D -> point de la scène
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = MathTex(r"\mathrm{ThreeDAxes} + \mathrm{c2p}(1,1,2)\ \text{/}\ \mathrm{c2p}(-2,2,-3)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   #étiquette de légende de la méthode
        self.add_fixed_in_frame_mobjects(lab)
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #les axes 3D et la légende apparaissent ensemble
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.9)   #les deux points de l'espace apparaissent en fondu
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #"move_camera" : tourne vers une vue 3D pour montrer la profondeur
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM


# ===== Exemple 3 : surface paramétrique Axes.plot_surface =====================
```

Ce que fait ce code :

- `self.play = win.play` branche le `self.play` de manim sur la fenêtre RTM (`move_camera` l'appelle en interne).
- `c2p(1,1,2)` convertit des coordonnées de données 3D en un point de la scène, transmis directement à `Dot`.
- `move_camera(theta=-0.6, phi=1.1)` fait tourner la caméra — depuis la vue initiale, le chevauchement des points rouge et vert masque la profondeur, mais après rotation, la distance selon z se révèle immédiatement.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> Remarque :
>
> - L'**ordre** est `win.scene = self` d'abord, puis `self.play = win.play`, pour que `move_camera` prenne effet.
> - Les trois arguments de `add_coordinates` correspondent aux axes x/y/z (`None` = graduations par défaut).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` échantillonne `f(u, v)` en une surface paramétrique (`resolution=(segments u, segments v)`) et renvoie une `Surface`. Elle peut être passée à `FadeIn` / `Create` / transformée comme un mobject ordinaire.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | requis | fonction de hauteur paramétrique `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | les deux intervalles de paramètres |
| `resolution` | `Sequence[int]` | `(32,32)` | nombre de segments découpés selon u/v (moins de segments, facettes plus grossières) |

#### Exemple : `plot_surface(sin(u)·cos(v))` pour voir l'ondulation de la surface

Tracez `sin(u)*cos(v)` sur les mêmes `ThreeDAxes` ; `resolution=(12, 12)` garde les facettes bien visibles ; enfin `move_camera` tourne vers une vue 3D pour montrer l'ondulation.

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
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   #move_camera appelle self.play en interne, donc branchez-le d'abord
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        self.add_fixed_in_frame_mobjects(title)   #pin the title to the screen: text stays upright when the camera turns
        win.play(Write(title), run_time=1.0)   #write the title

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #plage de données des trois axes
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface" : surface paramétrique
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #plages u/v et résolution de la grille
        lab = VGroup(
            Text("plot_surface", font_size=24, color=GREY_B),
            MathTex(r"(\sin(u)\cos(v))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   #étiquette de légende de la méthode
        self.add_fixed_in_frame_mobjects(lab)   #pin the caption too, so the camera cannot tilt it
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and caption arrive together
        win.play(FadeIn(surf), run_time=1.2)   #fade the surface in
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.7)   #turn to a 3D view to see the surface
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : `plot_surface` découpe d'abord `u_range × v_range` en une grille paramétrique selon `resolution` ; pour chaque cellule de la grille, elle prend les quatre coins `c2p(u, v, f(u,v))` et les assemble en une facette, puis la transmet au moteur de rendu.

`resolution=(12, 12)` donne 144 facettes au total ; après `FadeIn`, chaque facette est ombrée selon sa propre normale, donc après rotation de la vue, vous voyez les pics et les creux de `sin(u)·cos(v)`. Il s'agit d'une **surface paramétrique** — `u` / `v` ne passent pas par `c2p` ; ils sont transmis directement à la fonction de hauteur propre à `plot_surface`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> Remarque :
>
> - `plot_surface` est une **surface paramétrique** (`(u,v) → f(u,v)`), ce n'est pas la même chose que `plot` (`x → f(x)`).
> - `resolution` compte des **segments**, pas des points : `(12, 12)` produit 12×12 = 144 facettes ; trop peu de segments rend la surface polygonale.
>
> La version RTM de cette page est alignée image par image sur la version ManimCE (198 images / 3,30 s, `frames>4.0: 0`, couvert par `tests/test_plot_surface.py`).

---

Voir aussi : [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Grilles et plan complexe](04-Grilles-et-plan-complexe-NumberPlane-ComplexPlane.md) · [Tracer des courbes de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md)