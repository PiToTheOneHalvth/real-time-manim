# Grilles et plan complexe (NumberPlane / ComplexPlane)

Poser une grille de fond sur des `Axes` donne le système de coordonnées « canevas » le plus courant : `NumberPlane` fournit le papier millimétré, et `ComplexPlane` en est la version en nombres complexes (les étiquettes de l'axe y portent un `i`). `c2p`/`n2p`/`plot`/`add_coordinates` fonctionnent sur les deux ; pour les paramètres, voir [Systèmes de coordonnées 2D](02-Système-de-coordonnées-bidimensionnel-Axes.md).

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

Aucun numéro de graduation et aucune pointe de flèche par défaut ; les étiquettes d'axes pointent vers le bas à droite ; `c2p`/`plot`/`add_coordinates` sont tous hérités de `Axes`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, pas 1 | identique à `Axes` ; le défaut utilise les rayons de frame **non arrondis** |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 unité de données = 1 unité Manim (la grille remplit l'écran) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | style des lignes principales de la grille (`stroke_color`/`stroke_width`/`stroke_opacity` sont tous ajustables) |
| `faded_line_style` | `dict \| None` | le style principal avec ses valeurs divisées par deux | style des lignes de subdivision atténuées |
| `faded_line_ratio` | `int` | `1` | densité de subdivision : `2` → 4 parties par cellule, `3` → 9 parties, `0` ne dessine aucune ligne atténuée |
| `make_smooth_after_applying_functions` | `bool` | `True` | sans effet pour l'instant, conserver le défaut |
| `**kwargs` | — | — | transmis à `Axes` (`axis_config`, `y_axis_config`, `tips`…) |

> **Renvoie** : une instance de `NumberPlane`. Après construction, `background_lines` et `faded_lines` (tous deux des `VGroup`) peuvent être récupérés séparément.

#### Exemple : canevas de grille avec `background_line_style` / `faded_line_ratio`

Les lignes principales de la grille deviennent des lignes épaisses bleu-vert semi-transparentes (`stroke_opacity=0.6`, `stroke_width=4`), et `faded_line_ratio=2` subdivise à nouveau chaque cellule en 2×2 lignes atténuées, si bien que tout l'écran est une feuille de papier millimétré uniformément subdivisée.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # paramètre "background_line_style" : style des lignes principales de la grille
            faded_line_ratio=2,   # paramètre "faded_line_ratio" : subdiviser chaque cellule en 2x2 lignes atténuées
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(plane), run_time=2.0)   # dessiner la grille principale + les lignes de subdivision atténuées
        win.play(FadeIn(lab), run_time=0.8)   # l'étiquette récapitulative apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `NumberPlane()` sans plage passée est « la feuille de papier millimétré par défaut remplissant l'écran » ; `background_line_style` ne change que la couleur/largeur/opacité de la grille principale, et `faded_line_ratio` contrôle la densité de subdivision de chaque cellule (le mettre à `0` pour ne dessiner que la grille principale). `Create` dessine la grille principale et les lignes atténuées ensemble, dans l'ordre.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> Remarque : `NumberPlane` utilise par défaut `x_length=None` (1 unité de données = 1 unité Manim), donc modifier `x_range` change directement la densité de la grille ; pour fixer les proportions à l'écran, passer explicitement `x_length`/`y_length`, exactement comme pour `Axes`.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

Un `NumberPlane` adapté aux nombres complexes : les étiquettes de l'axe y portent automatiquement un `i` (`1i, 2i, -1i…`), et tous les paramètres sont hérités de `NumberPlane` (`x_range`, `y_range`, `background_line_style`…).

| Méthode | Signature | Description |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → point de la scène ; un nombre complexe localise directement le point |
| `point_to_number` / `p2n` | `(point) -> complex` | point de la scène → nombre complexe (l'inverse de `n2p`) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | produit par défaut des étiquettes réelles sur l'axe x et `1i, 2i…` sur l'axe y |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | ajoute des étiquettes de coordonnées ; passer `[2, 1j, -3, -2j]` pour personnaliser |

#### Exemple : placer un nombre complexe avec `n2p` + un vecteur avec `get_vector`

Sur un plan complexe bleu : un point jaune est placé directement avec `n2p(2+1j)` et accompagné d'une étiquette `MathTex`, et une flèche verte va de l'origine à `1-2i` avec `get_vector([1, -2])`.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # les paramètres de plage/pas sont les mêmes que pour NumberPlane
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # passer les lignes de la grille en bleus
        ).add_coordinates()   # les étiquettes de l'axe y portent automatiquement un i (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p" : convertir directement le nombre complexe 2+i en point de la scène
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # étiquette du nombre complexe
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector" : une flèche de l'origine vers (1,-2)
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des méthodes
        win.play(Create(cplane), run_time=1.7)   # dessiner le plan complexe (y compris les étiquettes i)
        win.play(FadeIn(lab), run_time=0.8)   # l'étiquette récapitulative apparaît en fondu
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # le point jaune et l'étiquette "2+i" entrent
        win.play(GrowArrow(vec), run_time=1.2)   # la flèche verte pousse depuis l'origine
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `ComplexPlane` n'est qu'un `NumberPlane` doté d'une sémantique de nombres complexes. Après `add_coordinates()`, les étiquettes de l'axe y deviennent `1i/2i` ; `n2p(2+1j)` convertit directement le nombre complexe en coordonnées de scène pour le point jaune ; `get_vector([1, -2])` tire une flèche de l'origine vers `1-2i` (les coordonnées sont passées dans l'ordre x/y).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> Remarque :
>
> - `get_vector` prend une **séquence de nombres x/y** `[1, -2]`, pas un nombre complexe ; pour un nombre complexe, appeler d'abord `n2p` puis dessiner la flèche à la main.
> - les étiquettes `i` de l'axe y passent par `MathTex` ; la police dépend du moteur de composition RTM/CE et constitue une différence normale.

## NumberPlane.get_vector (tableau uniquement)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `coords` | sequence | requis | coordonnées de données (ordre x, y) ; renvoie une `Arrow` de l'**origine** jusqu'à ce point (`buff=0`) |
| `**kwargs` | — | — | transmis à `Arrow` (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **Renvoie** : une `Arrow` ; voir la section ComplexPlane ci-dessus pour un exemple (`GrowArrow` la fait pousser).

## NumberPlane.prepare_for_nonlinear_transform (tableau uniquement)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | nombre minimal de segments de Bézier insérés dans chaque chemin, pour rendre fluides les animations non linéaires ultérieures telles que `ApplyFunction` ; l'appeler une fois avant l'animation de déformation |

---

Voir aussi : [Systèmes de coordonnées 2D](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md) · [Systèmes de coordonnées polaires et 3D](07-Coordonnées-polaires-et-3D.md)