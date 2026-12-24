# Système de coordonnées bidimensionnel Axes

`Axes` est un système de coordonnées rectangulaire assemblé à partir de deux `NumberLine` : `x_range`/`y_range` définissent la plage de données et `x_length`/`y_length` la longueur à l'écran. `c2p`/`p2c` gèrent la conversion, `plot` trace des courbes et `get_area` calcule des aires (pour la conversion voir [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md), pour les courbes voir [05 Graphes de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md)).

## Paramètres

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` déterminent **la plage de données et le pas des graduations**, tandis que `x_length`/`y_length` déterminent **la longueur physique à l'écran** ; ensemble ils fixent l'échelle (= `x_length / (x_max - x_min)`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]` ; un tuple à deux éléments reçoit automatiquement `step=1` ; `step` n'affecte que la densité des graduations/étiquettes, pas l'échelle |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | identique à ci-dessus |
| `x_length` | `float \| None` | `None` → déduit de la largeur de l'image (environ 12) | la longueur à l'écran de l'axe x (unités Manim) |
| `y_length` | `float \| None` | `None` → déduit de la hauteur de l'image (environ 6) | la longueur à l'écran de l'axe y |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | paramètres communs transmis aux **deux** `NumberLine` (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | s'applique uniquement à l'axe x, fusionné avec `axis_config` (ce dernier a la priorité la plus basse) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | s'applique uniquement à l'axe y (tourné de 90° par défaut) |
| `tips` | `bool` | `True` | si les deux axes portent une flèche |
| `**kwargs` | — | — | transmis à `VGroup`/`CoordinateSystem` (`color`, `stroke_width`…) |

> **Retourne** : une instance `Axes`. Sémantique clé : lorsque 0 n'est pas dans `[min, max]`, le système de coordonnées se décale automatiquement pour que 0 (ou l'extrémité la plus proche) se retrouve au centre de l'écran, et `c2p` reste correct. Attributs courants : `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### Exemple : construction de base avec `x_range`/`length`/`tips`/`axis_config`

Plage `[-4,4]×[-3,3]`, écran `8×5`, pas de flèches aux extrémités des axes, une taille de police plus petite sur les axes, puis les numéros de graduation, les noms des axes et une parabole.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # parameters "x_range"/"y_range": data range and tick step
                  x_length=8, y_length=5,                   # parameters "x_length"/"y_length": on-screen physical length
                  tips=False, axis_config={"font_size": 24})   # parameter "tips": axis-end arrows; "axis_config": common parameters for both axes
        ax.add_coordinates()   # attach tick numbers to both axes
        labels = ax.get_axis_labels("x", "y")   # the two axis names x/y (you have to add them to the scene yourself)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # draw a parabola along the way (see page 05 for the parameters)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # parameter description label
        win.play(Create(ax), run_time=1.7)   # draw the coordinate system (including tick numbers)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # the axis names and the description label fade in
        win.play(Create(curve), run_time=1.7)   # draw the parabola
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

Ce que fait ce code : il construit d'abord le système de coordonnées à partir de « plage de données [-4,4]×[-3,3], écran 8×5 », ce qui fixe l'échelle (1 unité Manim par unité de données en x, environ 0,83 en y). `tips=False` supprime les flèches aux extrémités des axes et `axis_config={"font_size": 24}` réduit d'un coup la taille des numéros sur les deux axes.

`add_coordinates()` attache les numéros de graduation (0 est exclu par défaut), `get_axis_labels("x", "y")` génère les deux noms d'axes (vous devez ajouter la valeur de retour à la scène vous-même), et enfin `plot` trace une parabole pour démontrer « dessiner une fonction directement sur un système de coordonnées ».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> Remarque :
>
> - La valeur de retour de `get_axis_labels(...)` **n'entre pas automatiquement dans la scène** ; oubliez `self.add`/`FadeIn` et elle est simplement vide.
> - L'exclusion de 0 des numéros de graduation est le fait du défaut `numbers_to_exclude=[0]` de `axis_config` ; pour afficher 0, passez explicitement `axis_config={"numbers_to_exclude": []}`.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

Ajoute des numéros de graduation ou des étiquettes personnalisées aux axes, en prenant les arguments un par un dans l'ordre des axes :

- aucun argument : chaque axe utilise les numéros par défaut
- `None` : cet axe conserve sa valeur par défaut
- `list` : n'afficher que ces valeurs
- `dict` : associer des valeurs à des étiquettes arbitraires

Récupérez les étiquettes avec `ax.coordinate_labels` (un `VGroup`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | tous `None` | donnés un par un dans l'ordre des axes (x, y, [z]) ; `None`=numéros par défaut, `list`=les valeurs données, `dict`=valeur→étiquette |
| `**kwargs` | — | — | transmis à `NumberLine.add_numbers`/`add_labels` (par ex. `font_size`) |

> **Retourne** : `Self` (chaînable).

#### Exemple : les formes list / dict de `add_coordinates`

L'axe x utilise un dict pour associer les valeurs 1/2 à « Mon »/« Tue » ; l'axe y utilise une liste pour n'afficher que les trois nombres -2/0/2 ; un axe sans argument conserve ses numéros par défaut.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # default tips=True (arrows at the axis ends)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x axis dict value->label, y axis list shows only the given values
        labels = ax.get_axis_labels("x", "y")   # axis names
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # parameter description label
        win.play(Create(ax), run_time=1.6)   # draw the coordinate system (including arrows and custom labels)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # the axis names and the description label fade in
        win.play(Wait(1.6))   # wait for 1.6 s
        win.close()   # close the RTM window
```

Ce que fait ce code : `add_coordinates` prend les arguments un par un dans l'ordre des axes — l'axe x reçoit un dict, donc les valeurs 1/2 affichent « Mon »/« Tue » (les autres graduations ne sont plus étiquetées) ; l'axe y reçoit la liste `[-2, 0, 2]` et n'accroche des numéros que sous ces trois graduations. Pour tout garder par défaut, ne passez aucun argument ; pour laisser un axe tranquille, passez `None`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> Remarque :
>
> - La valeur `str` d'un dict est rendue avec `MathTex` (italique mathématique) ; pour une police droite, passez un objet `Tex`/`Text`.
> - `add_coordinates` **écrase** les numéros déjà présents sur cet axe ; avant de l'appeler à nouveau, supprimez d'abord `ax.coordinate_labels`, sinon les anciennes et les nouvelles étiquettes s'empilent.

### Accesseurs d'axes : get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (tableau uniquement)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `index` | `int` | requis | `0`=x, `1`=y ; `get_origin()` renvoie le point de la scène de `(0,0)`, et `get_*_unit_size()` renvoie la longueur à l'écran d'1 unité de données (l'échelle) |

### Étiquettes d'axes : get_axis_labels / get_x_axis_label / get_y_axis_label (tableau uniquement)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

Générez les étiquettes x/y en un seul appel (stockées dans `ax.axis_labels`), ou utilisez les méthodes individuelles pour contrôler précisément la position ; **les étiquettes renvoyées nécessitent `self.add(...)` de votre part** (voir le `FadeIn(labels)` dans l'exemple ci-dessus).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` sont rendus avec `MathTex` ; vous pouvez aussi passer directement `Tex`/`Text` |
| `edge` | `Vector3D` | `UR` | le bord de l'axe contre lequel l'étiquette se blottit |
| `direction` | `Vector3D` | voir la signature | direction de placement supplémentaire relative à `edge` |
| `buff` | `float` | `0.1` | distance à l'axe |
| `**kwargs` | — | — | transmis (la version `ThreeDAxes` prend aussi en charge `rotation`, `rotation_axis`) |

---

Voir aussi : [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md) · [Lignes guides et graphes linéaires](02b-Lignes-de-repère-et-graphiques-linéaires.md) · [Tracer des courbes de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md) · [Droite numérique NumberLine](01-Droite-numérique-NumberLine.md)