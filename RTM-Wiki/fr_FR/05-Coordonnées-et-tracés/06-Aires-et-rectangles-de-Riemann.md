# Aires et rectangles de Riemann

Cette section couvre l'aire sous une courbe et l'approximation d'intégrale :

- `get_area` produit l'aire remplie depuis la courbe jusqu'à l'axe des x (ou jusqu'à une autre courbe) ;
- `get_riemann_rectangles` produit le groupe de rectangles de somme de Riemann (échantillonnage à gauche / à droite / au point milieu).

Les tangentes et les dérivées se trouvent dans [Dérivées, primitives et tangentes](05c-Dérivées-primitives-et-tangentes.md).

> Remarque :
>
> - les deux méthodes exigent que `graph` soit la valeur de retour de `ax.plot` ; en interne, elles lisent sa fonction d'échantillonnage et `t_min` / `t_max`.
> - le signe de l'aire est géré automatiquement — lorsque la courbe est sous l'axe des x, `get_riemann_rectangles` inverse la couleur pour afficher l'aire négative.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

Elle renvoie un `Polygon` représentant l'aire sous la courbe dans `x_range` (ou l'aire entre deux courbes).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la courbe cible |
| `x_range` | `tuple[float, float] \| None` | `None` → la plage complète de la courbe | l'intervalle en x de l'aire |
| `color` | couleur unique / séquence de couleurs | `(BLUE, GREEN)` | une liste crée un dégradé le long de x |
| `opacity` | `float` | `0.3` | opacité du remplissage |
| `bounded_graph` | `ParametricFunction \| None` | `None` | courbe de limite supérieure ; une fois fournie, l'aire se trouve **entre** les deux courbes |
| `**kwargs` | — | — | transmis à `Polygon` |

#### Exemple : aire sous une courbe avec `get_area`

Deux types d'aire sont démontrés successivement sur la parabole `0.5x²-0.5` :

- d'abord l'aire en dégradé vert de `[0,2]` à l'axe des x ;
- après sa suppression, la droite `y=3` est ajoutée et l'aire entre deux courbes de `bounded_graph` est démontrée.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # système de coordonnées avec les numéros de graduation
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # la parabole
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(quad), run_time=1.3)   # dessiner la parabole

        area = ax.get_area(quad, x_range=(0, 2),   # « get_area » : l'aire sous la courbe jusqu'à l'axe des x
                           color=(GREEN_B, GREEN_D), opacity=1)   # paramètres « color »/« opacity » : couleur unique, liste de dégradé et opacité
        win.play(FadeIn(area), run_time=1.2)   # l'aire en dégradé vert apparaît en fondu
        win.play(FadeOut(area), run_time=0.8)   # la retirer pour faire de la place à la démonstration de l'aire entre deux courbes

        bound = ax.plot(lambda x: 3, color=RED)   # la deuxième courbe y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # « get_area » plus « bounded_graph » : l'aire entre les deux courbes
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.9)   # dessiner la ligne de limite supérieure
        win.play(FadeIn(area2), run_time=1.2)   # l'aire entre les deux lignes apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code :

- le premier `get_area` ne reçoit pas de `bounded_graph`, l'aire est donc celle entre la courbe et l'axe des x ; passer une liste de couleurs `color=(GREEN_B, GREEN_D)` crée un dégradé le long de x, et `opacity=1` la rend opaque.
- le second dessine d'abord la limite supérieure `y=3`, puis `bounded_graph=bound` fait passer la région d'intégration entre les deux courbes (la courbe en dessous, la droite au-dessus), et `opacity=0.6` conserve un peu de transparence.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> Remarque :
>
> - `bounded_graph` doit être **au-dessus** de `graph`, sinon l'aire est négative et le sens s'inverse.
> - `get_area` renvoie un `Polygon`, qui peut être enveloppé dans des animations `FadeIn` / `Transform`.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

Elle produit le groupe de rectangles de somme de Riemann (un `VGroup`), divisé en cellules par `dx` et dont les hauteurs sont définies par échantillonnage selon `input_sample_type`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la courbe à approximer |
| `x_range` | `Sequence[float] \| None` | `None` → la plage complète de la courbe | l'intervalle sur lequel les rectangles sont répartis |
| `dx` | `float` | `0.1` | largeur des rectangles (en unités de données) |
| `input_sample_type` | `str` | `"left"` | point d'échantillonnage : `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | largeur du contour des rectangles |
| `stroke_color` | `ParsableManimColor` | `BLACK` | couleur du contour |
| `fill_opacity` | `float` | `1` | opacité du remplissage |
| `color` | couleur / séquence de couleurs | `(BLUE, GREEN)` | couleur unique ou dégradé (interpolé selon la position) |
| `show_signed_area` | `bool` | `True` | inverse la couleur pour afficher l'aire négative lorsque la courbe est sous l'axe des x |
| `bounded_graph` | `ParametricFunction \| None` | `None` | rectangles de Riemann entre deux courbes |
| `blend` | `bool` | `False` | si les rectangles voisins mélangent leurs couleurs |
| `width_scale_factor` | `float` | `1.001` | facteur de réglage fin de la largeur des rectangles (suppression des coutures au niveau du contour) |

#### Exemple : approximation par somme de Riemann avec `get_riemann_rectangles`

Deux versions de rectangles sont dessinées pour la même parabole :

- échantillonnage à l'extrémité gauche avec `dx=0.25` (jaune, l'aire négative est automatiquement inversée en couleur) ;
- après leur suppression, échantillonnage au point milieu avec `dx=0.5` + un dégradé `(BLUE, GREEN)`.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # système de coordonnées avec les numéros de graduation
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # la parabole à approximer
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(quad), run_time=1.3)   # dessiner la parabole

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # « get_riemann_rectangles » : le groupe de rectangles de somme de Riemann
                                          dx=0.25,   # paramètre « dx » : largeur des rectangles
                                          input_sample_type="left",   # paramètre « input_sample_type » : échantillonnage à l'extrémité gauche
                                          color=YELLOW)   # paramètre « color » : remplissage d'une seule couleur (l'aire négative est automatiquement inversée en couleur)
        win.play(FadeIn(rects), run_time=1.2)   # les rectangles à l'extrémité gauche apparaissent en fondu
        win.play(FadeOut(rects), run_time=0.8)   # les retirer et passer à l'échantillonnage au point milieu

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # plus larges, donc il y a moins de rectangles
                                           input_sample_type="center",   # échantillonnage au point milieu
                                           color=(BLUE, GREEN))   # liste multicolore : un dégradé est créé automatiquement
        win.play(FadeIn(rects2), run_time=1.2)   # les rectangles au point milieu + dégradé apparaissent en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code :

- `dx=0.25` découpe 20 rectangles sur `[-2.5, 2.5]` ; l'échantillonnage à l'extrémité gauche signifie que la hauteur est la valeur de la fonction à l'**extrémité gauche** de chaque petit intervalle — les hauteurs sont négatives là où la courbe est sous l'axe des x, et `show_signed_area=True` inverse automatiquement leur couleur (bleu-vert).
- la seconde version a `dx=0.5`, soit la moitié du nombre, et `input_sample_type="center"` prend le point milieu (une meilleure approximation) ; `color=(BLUE, GREEN)` fait évoluer les couleurs des rectangles du bleu au vert selon la position.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> Remarque :
>
> - plus `dx` est petit, meilleure est l'approximation, mais plus il y a de rectangles, plus c'est lent.
> - `input_sample_type` doit être écrit en toutes lettres sous la forme `"left"` / `"right"` / `"center"` ; les abréviations ne sont pas acceptées.
> - l'aire négative inversée est contrôlée par `show_signed_area`.

---

Voir aussi : [Graphiques de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md) · [Étiquettes de tracé et lignes auxiliaires](05b-Étiquettes-de-courbes-et-lignes-auxiliaires.md) · [Dérivées, primitives et tangentes](05c-Dérivées-primitives-et-tangentes.md)