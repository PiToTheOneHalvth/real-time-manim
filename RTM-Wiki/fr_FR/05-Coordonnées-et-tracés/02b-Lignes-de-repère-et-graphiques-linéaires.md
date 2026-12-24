# Lignes de repère et graphiques linéaires

Méthodes sur `Axes` pour l'annotation « lire un graphique » et pour les « graphiques linéaires de données discrètes » : ajouter des lignes de repère horizontales et verticales à une courbe/un point (`get_vertical_line`, etc.), et tracer un graphique linéaire à partir de points de données discrets (`plot_line_graph`).

## Méthodes

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

Trace une ligne de repère depuis l'axe des x / l'axe des y vers un point de la scène (une `DashedLine` par défaut) ; l'annotation la plus courante pour « lire un graphique » ; `get_lines_to_point` donne à la fois la ligne horizontale et la ligne verticale.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | requis | le point cible (généralement issu de `ax.c2p(...)`) |
| `**kwargs` | — | — | transmis à `get_line_from_axis_to_point` : `line_func` (par ex. `Line`), `line_config` (par ex. `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **Renvoie** : `Line` / `VGroup` (passez-le à `play`, ou ajoutez-le à la scène avec `add`).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

La version générale derrière les deux méthodes ci-dessus : trace une ligne depuis l'axe numéro `index` jusqu'à `point`, avec une classe de ligne personnalisable.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `index` | `int` | requis | `0`=axe des x, `1`=axe des y |
| `point` | `Point3DLike` | requis | point cible |
| `line_func` | `type[Line]` | `DashedLine` | classe de ligne, par ex. `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | paramètres transmis à `line_func` |
| `color` | `ParsableManimColor \| None` | la couleur par défaut du mobject | couleur de la ligne |
| `stroke_width` | `float` | `2` | épaisseur du trait |

> **Renvoie** : `Line`.

#### Exemple : une ligne verticale en pointillés / les deux lignes / la version générale avec une classe de ligne choisie

Trois types de lignes de repère tracées l'une après l'autre sur le même système de coordonnées : une ligne verticale bleue en pointillés depuis l'axe des x jusqu'à un point, une paire grise de lignes horizontale et verticale, et une ligne verte **pleine** depuis l'axe des y jusqu'à un point (la version générale avec `line_func=Line`).

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # un système de coordonnées avec les nombres des graduations
        p = ax.c2p(2, 1.5)   # point cible : coordonnées de données (2, 1.5)
        dot = Dot(p, color=RED)   # le point (Dot) de la cible
        vline = ax.get_vertical_line(p, color=BLUE)   # « get_vertical_line » : une ligne verticale en pointillés depuis l'axe des x jusqu'au point
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # « get_lines_to_point » : à la fois une ligne de repère horizontale et une ligne de repère verticale
        solid = ax.get_line_from_axis_to_point(   # « get_line_from_axis_to_point » : la version générale, avec une classe de ligne choisie
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # tirer une ligne pleine depuis l'axe des y (index=1) jusqu'au point
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette de description de la méthode
        win.play(Create(ax), run_time=1.5)   # dessiner le système de coordonnées
        win.play(FadeIn(lab), run_time=0.8)   # l'étiquette de description apparaît en fondu
        win.play(FadeIn(dot), run_time=0.8)   # le point cible apparaît en fondu
        win.play(Create(vline), run_time=1.2)   # la ligne verticale bleue en pointillés s'étend de l'axe des x jusqu'au point
        win.play(Create(both), run_time=1.2)   # les lignes de repère horizontale et verticale grises
        win.play(Create(solid), run_time=1.2)   # la ligne pleine verte relie l'axe des y au point
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : un point rouge est fixé à la coordonnée de données (2, 1,5), et `get_vertical_line` fait monter une ligne en pointillés depuis l'**axe des x** ; `get_lines_to_point` donne une ligne horizontale et une ligne verticale en (-3, -1) en une seule fois ; enfin la version générale `get_line_from_axis_to_point(1, ...)` tire une ligne **pleine** (`line_func=Line`) depuis l'**axe des y** (`index=1`) jusqu'à (3, -2). Les résultats des trois méthodes sont des objets ordinaires de la famille `Line` que `Create` peut dessiner directement.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> Remarque :
>
> - Le point d'ancrage d'une ligne de repère est un **point de la scène**, pas une coordonnée de données : appelez d'abord `ax.c2p(...)`, puis passez-le.
> - `get_vertical_line` part toujours de l'axe des x ; pour partir de l'axe des y, utilisez la version générale avec `index=1`.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

Trace un graphique linéaire à partir de **points de données discrets** (et non d'un échantillonnage de fonction) : chaque point est converti par `c2p` puis relié par des segments droits, et par défaut un `Dot` est placé à chaque sommet. Renvoie un `VDict` ; la polyligne est `line_graph["line_graph"]` et les points sont `line_graph["vertex_dots"]`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | requis | données x |
| `y_values` | `Iterable[float]` | requis | données y (doit avoir la même longueur que x) |
| `z_values` | `Iterable[float] \| None` | `None` (tous à 0) | données 3D |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | couleur de la polyligne |
| `add_vertex_dots` | `bool` | `True` | faut-il dessiner les points aux sommets |
| `vertex_dot_radius` | `float` | `0.08` | rayon des points |
| `vertex_dot_style` | `dict \| None` | `None` | style transmis à `Dot` |
| `**kwargs` | — | — | transmis au `VGroup` de la polyligne (par ex. `stroke_width=4`) |

> **Renvoie** : un `VDict` (clé `"line_graph"` pour la polyligne, `"vertex_dots"` pour les points).

#### Exemple : un graphique linéaire discret avec `plot_line_graph`

Quatre points de données discrets reliés en une polyligne dorée (épaisseur de trait 4), puis les points aux sommets apparaissent en fondu — le « coin » entre les deux segments est le point de données lui-même.

```python
from real_time_manim import (
    Scene, Axes, Dot, Line, Text, VGroup,
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, GOLD_E, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # un système de coordonnées du premier quadrant
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # « plot_line_graph » : relie des points de données discrets (pas un échantillonnage de fonction)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # paramètres « line_color »/« stroke_width » : couleur et épaisseur de trait de la polyligne
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette de description des paramètres
        win.play(Create(ax), run_time=1.3)   # dessiner le système de coordonnées
        win.play(FadeIn(lab), run_time=0.8)   # l'étiquette de description apparaît en fondu
        win.play(Create(lg["line_graph"]), run_time=1.7)   # la polyligne elle-même (la clé « line_graph » du VDict retourné)
        win.play(FadeIn(lg["vertex_dots"]), run_time=1.0)   # les points aux sommets (la clé « vertex_dots »)
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `plot_line_graph` prend les quatre points de données `(0,1) (1.5,3) (2.8,4) (4,2.5)`, convertit chacun avec `c2p` et les relie par des segments droits — il trace une **polyligne discrète** et n'interpole pas entre les points ; les « coins » sont donc les points de données eux-mêmes. La valeur de retour est un `VDict` : récupérez la polyligne dans `lg["line_graph"]` et les points aux sommets dans `lg["vertex_dots"]`, et les deux peuvent être animés séparément (l'exemple trace d'abord la ligne puis allume les points ensuite).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> Remarque : `x_values`/`y_values` doivent avoir la même longueur (en interne `zip(strict=True)`, une longueur différente lève `ValueError`) ; pour une courbe lisse, utilisez plutôt [`ax.plot`](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md).

---

Voir aussi : [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md) · [Étiquettes de tracé et lignes auxiliaires](05b-Étiquettes-de-courbes-et-lignes-auxiliaires.md)