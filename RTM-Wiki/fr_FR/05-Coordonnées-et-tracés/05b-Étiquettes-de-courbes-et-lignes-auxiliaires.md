# Étiquettes de courbes et lignes auxiliaires

Cette section explique comment annoter et accompagner une courbe tracée par `ax.plot` :

- `plot_implicit_curve` trace la courbe implicite `f(x,y)=0` ;
- `get_graph_label` / `get_T_label` placent des étiquettes et des marqueurs triangulaires sur la courbe ;
- `get_vertical_lines_to_graph` trace des lignes pointillées verticales depuis l'axe des x jusqu'à la courbe ;
- `get_secant_slope_group` construit un groupe Δx / Δy / ligne sécante.

Les tangentes et les dérivées sont traitées dans [Dérivées, primitives et tangentes](05c-Dérivées-primitives-et-tangentes.md).

> Remarque : ces méthodes sont toutes rattachées à `Axes` (et à ses sous-classes comme `NumberPlane`), un système de coordonnées doit donc exister au préalable. De plus, le paramètre `graph` doit être la valeur de retour de `ax.plot(...)`, car les méthodes lisent sa fonction d'échantillonnage en interne.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

Elle trouve la courbe de niveau de `f(x, y) = 0` et renvoie un `ImplicitFunction`. Un quadtree subdivise récursivement la région d'échantillonnage ; `min_depth` est la profondeur de récursion minimale et `max_quads` le nombre maximal de blocs de subdivision.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | requis | p. ex. `lambda x, y: x**2 + y**2 - 4`, pour trouver la courbe de niveau zéro |
| `min_depth` | `int` | `5` | profondeur minimale du quadtree ; plus elle est petite, plus le calcul est rapide et grossier |
| `max_quads` | `int` | `1500` | nombre maximal de blocs de subdivision, pour éviter qu'une fonction pathologique n'explose |
| `**kwargs` | — | — | transmis à la courbe (`color`, `stroke_width`…) |

#### Exemple : tracer un cercle implicite avec `plot_implicit_curve`

Le cadrage du système de coordonnées correspond au rayon 2 (`x_range=[-3,3]`, `y_range=[-2,2]`), et la courbe de niveau de `x²+y²-4=0` est le cercle de rayon 2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # l'intervalle correspond au rayon 2
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # « plot_implicit_curve » : la courbe de niveau de f(x,y)=0
                                        color=TEAL, min_depth=8, max_quads=6000)   # x²+y²=4, i.e. the circle of radius 2
        lab = VGroup(
            Text("plot_implicit_curve", font_size=24, color=GREY_B),
            MathTex(r"(x^2+y^2-4=0)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(circle), run_time=2.0)   # tracer le cercle implicite
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `plot_implicit_curve` n'a pas besoin d'un intervalle x. À l'intérieur de la région de cadrage, elle effectue une subdivision par quadtree sur `f(x,y)`, en divisant par deux les blocs dont le signe change jusqu'à `min_depth`, puis relie les points de bord en une courbe de niveau. Notez que le cadrage (`x_range` / `y_range`) doit pouvoir englober toute la courbe, sinon seule la partie visible est tracée.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> Remarque :
>
> - `plot_implicit_curve` n'évalue qu'à l'intérieur de la région de cadrage du système de coordonnées ; la partie de la courbe au-delà du cadrage n'est pas tracée.
> - elle renvoie un `ImplicitFunction`, qui **ne peut pas** être passé aux méthodes telles que `get_area` / `plot_derivative_graph` qui nécessitent une fonction analytique.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

Elle place une étiquette à la position `x_val` donnée sur la courbe (rendue en `MathTex` par défaut), en ajoutant éventuellement un point sur la courbe en même temps.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la valeur de retour de `ax.plot` |
| `label` | `float \| str \| VMobject` | `"f(x)"` | contenu de l'étiquette (une chaîne est rendue via `MathTex`) |
| `x_val` | `float \| None` | `None` → le milieu de la courbe | l'abscisse x où se trouve l'étiquette |
| `direction` | `Sequence[float]` | `RIGHT` | direction de l'étiquette par rapport au point, p. ex. `DL` (en bas à gauche) |
| `buff` | `float` | `MED_SMALL_BUFF` | espacement entre l'étiquette et le point |
| `color` | `ParsableManimColor \| None` | `None` → la couleur de la courbe | couleur de l'étiquette |
| `dot` | `bool` | `False` | s'il faut aussi ajouter un point sur la courbe |
| `dot_config` | `dict \| None` | `None` | configuration du point (`radius`, `color`…) |

#### Exemple : étiquettes de courbe avec `get_graph_label` + `get_T_label`

Deux types d'annotation sont illustrés sur la parabole `y=x²` :

- `get_graph_label(x_val=-2, direction=DL, dot=True)` place une étiquette « x² » en bas à gauche et ajoute un point ;
- `get_T_label(x_val=2.2, label="x-value")` construit à x=4 un groupe de marquage composé d'un triangle + d'une ligne verticale + d'un texte.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-2.8, 2.8, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # cadrage de la parabole
        curve = ax.plot(lambda x: x**2, x_range=[-2.6, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_graph_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=-2", font_size=32, color=GREY_B),
            Text(") + get_T_label(", font_size=24, color=GREY_B),
            MathTex(r"x_{\mathrm{val}}=2.2", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(curve), run_time=1.5)   # tracer la parabole

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # « get_graph_label » : placer une étiquette à x=-2 sur la courbe
                                   direction=DL, dot=True)   # paramètre « dot » : ajouter aussi un point sur la courbe
        win.play(FadeIn(label), run_time=1.0)   # l'étiquette et le point apparaissent en fondu

        t_label = ax.get_T_label(x_val=2.2, graph=curve,   # « get_T_label » : le groupe de marquage à x=4
                                 label="x-value")   # triangle + ligne verticale + étiquette textuelle
        win.play(FadeIn(t_label), run_time=1.0)   # le groupe de marquage T apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les deux annotations suivent le principe « construire d'abord, jouer ensuite ».

- `get_graph_label` produit l'étiquette avec `MathTex("x^2")` puis la place avec `next_to` à côté du point de la courbe en x=-2 ; `direction=DL` définit la direction de placement et `dot=True` épingle également un point sur la courbe.
- `get_T_label` renvoie un `VGroup` (triangle + ligne verticale tracée depuis l'axe des x jusqu'à la courbe + texte), et un seul `FadeIn` fait apparaître tout le groupe à l'écran.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> Remarque :
>
> - le `label` de `get_graph_label` passe par `MathTex` (du vrai LaTeX par défaut ; compilé par le backend Typst lorsque l'extra `real-time-manim[typst]` est installé et que `RTM_TYPST=0` n'est pas défini), écrivez donc `x^2` plutôt que `x²`.
> - le triangle de `get_T_label` se trouve sur l'axe des x et le texte à côté de la ligne ; leurs `color` sont distinctes et se contrôlent avec `triangle_color` / `label_color`.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

Elle construit tout le groupe de marquage « triangle sur l'axe des x + ligne verticale + étiquette textuelle », couramment utilisé pour pointer le point de la courbe correspondant à une valeur de x.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_val` | `float` | requis | l'abscisse x où se trouve le marqueur |
| `graph` | `ParametricFunction` | requis | la courbe jusqu'à laquelle la ligne verticale est tracée |
| `label` | `float \| str \| Mobject \| None` | `None` → pas de texte | étiquette textuelle (une chaîne passe par `MathTex`) |
| `label_color` | `ParsableManimColor \| None` | `None` | couleur du texte |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | taille du triangle |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | couleur du triangle |
| `line_func` | `type[Line]` | `Line` | type de ligne verticale ; peut être remplacé par `DashedLine` |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | couleur de la ligne verticale |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

En `(x, f(x))`, elle construit un groupe : segment horizontal Δx + segment vertical Δy + étiquettes textuelles facultatives + la ligne sécante ; utilisez-la directement pour expliquer « pente de la sécante = Δy/Δx ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | abscisse x de départ de la sécante |
| `graph` | `ParametricFunction` | requis | la courbe cible |
| `dx` | `float \| None` | `None` → 10 % de la longueur de l'axe des x | incrément horizontal |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | couleur du segment Δx |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → identique à `dx` | couleur du segment Δy |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | étiquettes textuelles à côté des segments |
| `include_secant_line` | `bool` | `True` | s'il faut inclure la ligne sécante elle-même |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | couleur de la ligne sécante |
| `secant_line_length` | `float` | `10` | longueur de la ligne sécante (unités de la scène) |

#### Exemple : `get_vertical_lines_to_graph` + groupe sécant

D'abord, `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` trace 9 lignes pointillées verticales grises régulièrement espacées jusqu'à la courbe pour montrer les positions d'échantillonnage ; ensuite `FadeOut` les retire, et enfin un groupe sécant avec Δx=1 est construit en x=2.

```python
from real_time_manim import (
    Scene, Axes, MathTex, Text, VGroup,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, RIGHT, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-1, 3.2, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # cadrage de la parabole
        curve = ax.plot(lambda x: x**2, x_range=[-1, 2.6], color=PURPLE_B)   # the parabola y=x²
        lab = VGroup(
            Text("get_vertical_lines_to_graph(9) + secant(", font_size=24, color=GREY_B),
            MathTex("dx=1", font_size=32, color=GREY_B),
            Text(")", font_size=24, color=GREY_B),
        ).arrange(RIGHT, buff=0.04).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(curve), run_time=1.5)   # tracer la parabole

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 2.4],   # « get_vertical_lines_to_graph » : tracer des lignes pointillées verticales régulièrement jusqu'à la courbe
                                                num_lines=9, color=GREY)   # paramètre « num_lines » : nombre de lignes pointillées
        win.play(Create(vlines), run_time=1.2)   # tracer le groupe de lignes pointillées verticales
        win.play(FadeOut(vlines), run_time=0.8)   # retirer les lignes pointillées pour faire de la place au groupe sécant

        group = ax.get_secant_slope_group(x=1.6, graph=curve, dx=0.6,   # « get_secant_slope_group » : ligne horizontale Δx + ligne verticale Δy + ligne sécante en un seul groupe
                                          dx_label="dx", dy_label="dy",   # paramètres « dx_label »/« dy_label » : étiquettes à côté des lignes
                                          secant_line_color=GREEN, secant_line_length=4)   # paramètres « secant_line_color »/« secant_line_length » : style de la ligne sécante
        win.play(FadeIn(group), run_time=1.5)   # le groupe sécant apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code :

- `get_vertical_lines_to_graph` prend `num_lines=9` lignes à espacement égal dans `x_range=[0,4]`, chacune tracée verticalement depuis l'axe des x jusqu'à la courbe (`**kwargs` transmet le style, p. ex. `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)` construit un `VGroup` — le segment horizontal [2,3], le segment vertical [f(2),f(3)], le texte « dx »/« dy » et la ligne sécante verte — et `FadeIn` fait apparaître tout le groupe à l'écran.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> Remarque :
>
> - le `secant_line_length` de `get_secant_slope_group` est exprimé en **unités de la scène**, et non en unités de données ; donnez-lui une petite valeur (p. ex. 4) pour qu'elle ne dépasse pas de l'écran.
> - `dx_label` / `dy_label` passent par `MathTex`.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

Elle trace des lignes pointillées verticales régulièrement depuis l'axe des x jusqu'à la courbe, pour marquer les positions d'échantillonnage.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la courbe cible |
| `x_range` | `Sequence[float] \| None` | `None` → l'intervalle complet de la courbe | `[x_min, x_max]`, l'intervalle sur lequel les segments sont répartis |
| `num_lines` | `int` | `20` | nombre de lignes |
| `**kwargs` | — | — | transmis à chaque `DashedLine` (`color`, `stroke_width`…) |

---

Voir aussi : [Graphes de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md) · [Dérivées, primitives et tangentes](05c-Dérivées-primitives-et-tangentes.md) · [Aires et rectangles de Riemann](06-Aires-et-rectangles-de-Riemann.md)