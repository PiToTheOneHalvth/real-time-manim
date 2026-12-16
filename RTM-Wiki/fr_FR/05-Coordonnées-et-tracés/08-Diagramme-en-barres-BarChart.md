# Diagramme en barres BarChart

RTM utilise le moteur de rendu vectoriel générique de secours (vérifié par un rendu réel le 2026-10-11 ; le rendu de secours dessine correctement). Les diagrammes en barres héritent de `Axes`, donc `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config` sont tous disponibles.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

La construction dispose les barres, ajoute automatiquement les nombres sur l'axe y et les libellés `bar_names` sur l'axe x. En interne, `x_range=[0, len(values), 1]` et `tips=False` sont fixes ; l'axe x utilise par défaut `font_size=24` et `label_constructor=Tex`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | requis | la valeur de chaque barre, **peut être négative** |
| `bar_names` | `Sequence[str] \| None` | `None` | libellés de l'axe x ; plus court que `values` ne pose pas de problème, **plus long que `values` provoquera un dépassement d'indice** ; les libellés des barres négatives sont placés automatiquement au-dessus de l'axe |
| `y_range` | `Sequence[float] \| None` | automatique `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | plage et pas de l'axe y ; passer un 2-uplet remplit automatiquement le pas |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | longueur de l'axe x |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | longueur de l'axe y |
| `bar_colors` | `Iterable[str]` | palette de 5 couleurs (voir la signature) | couleur des barres ; interpole automatiquement un dégradé lorsque la longueur diffère de celle de `values` ; **doit être une liste** (passer une `str` est supprimé après la v0.17 et génère un avertissement) |
| `bar_width` | `float` | `0.6` | largeur de la barre (0~1, fraction de la cellule) |
| `bar_fill_opacity` | `float` | `0.7` | opacité du remplissage |
| `bar_stroke_width` | `float` | `3` | largeur du contour de la barre |
| `**kwargs` | — | — | transmis à `Axes` : `x_axis_config`, `y_axis_config`, `y_range`, etc. |

Attributs clés : `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

Ajoute un libellé de valeur au sommet de chaque barre (au-dessus pour les barres positives, en dessous pour les barres négatives). Il **ne fait que renvoyer ; il n'ajoute pas automatiquement** — vous devez appeler `self.add(...)` vous-même. Il n'écrit pas non plus dans `chart.bar_labels` (cet attribut vaut `None` à la construction) ; stockez la valeur de retour dans une variable.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (suit la couleur de remplissage de la barre) | couleur du libellé |
| `font_size` | `float` | `24` | taille de police |
| `buff` | `float` | `0.25` | distance par rapport à la barre |
| `label_constructor` | `type[MathTex]` | `Tex` | classe de texte (passez `MathTex` pour une police mathématique) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**Met à jour les hauteurs de barres sur place** (sans reconstruire le diagramme) ; c'est la méthode centrale pour les animations de « croissance de valeur » (`Transform` / `always_redraw`). Les nouvelles `values` ne doivent pas nécessairement avoir la même longueur que les anciennes (les entrées supplémentaires sont ignorées) ; une barre dont l'ancienne hauteur était 0 est reconstruite.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | requis | les nouvelles valeurs des barres |
| `update_colors` | `bool` | `True` | s'il faut réappliquer le dégradé `bar_colors` |

## Exemple 1 : construction + `get_bar_labels`

La construction dispose les barres, ajoute automatiquement les nombres sur l'axe y et les libellés `bar_names` sur l'axe x ; `get_bar_labels` **renvoie** en plus les libellés de valeur au sommet des barres. L'exemple utilise des `values` contenant des nombres négatifs pour que les barres négatives pointent automatiquement vers le bas, et fournit `y_range` sous forme d'un simple 2-uplet afin que le pas soit rempli automatiquement.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        chart = BarChart(values=[-4, 6, -2, 3],   #paramètre "values" : peut être négatif ; les barres négatives pointent vers le bas automatiquement
                         bar_names=["one", "two", "three", "four"],   #paramètre "bar_names" : libellés de l'axe x
                         y_range=[-7, 9, 2],   #paramètre "y_range" : un 2-uplet remplit automatiquement le pas
                         y_length=5.5, x_length=10,   #longueur à l'écran des deux axes
                         x_axis_config={"font_size": 24})   #transmis à Axes : taille de police des graduations de l'axe x
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels" : libellés de valeur au sommet des barres (renvoie seulement ; ajoutez-les vous-même)
        win.play(FadeIn(chart), run_time=1.5)   #tout le système de coordonnées et les barres apparaissent en fondu
        win.play(FadeIn(labels), run_time=0.9)   #les libellés de valeur apparaissent en fondu
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code :

- `BarChart` hérite de `Axes` ; à la construction, il transforme `values` en une rangée de `Rectangle`s (`chart.bars`), les barres négatives étant dessinées vers le bas ; les nombres des graduations de l'axe y et les libellés `bar_names` de l'axe x sont générés en même temps (`label_constructor` vaut `Tex` par défaut).
- `get_bar_labels()` génère ensuite un `VGroup` de libellés de valeur au sommet de chaque barre (en bas pour les barres négatives) — il **ne fait que renvoyer et ne place rien à l'écran automatiquement** ; l'exemple effectue explicitement `FadeIn(labels)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> Remarque :
>
> - `bar_names` **plus long que** `values` **provoquera un dépassement d'indice** (plus court ne pose pas de problème).
> - La valeur de retour de `get_bar_labels` n'est pas réécrite dans `chart.bar_labels` (cet attribut vaut `None` à la construction) ; stockez-la vous-même dans une variable avant de la placer à l'écran.

## Exemple 2 : `change_bar_values` modifie les hauteurs de barres sur place

`change_bar_values(values)` **modifie les hauteurs de barres sur place** sans reconstruire le diagramme ; en le jouant via `.animate`, on obtient une croissance / décroissance fluide. L'exemple passe de `[3, 4, 2]` à `[7, 5, 3]` puis à `[1, 2, 9]`.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        chart = BarChart(values=[3, 4, 2],   #hauteurs de barres de départ
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #place la légende sous le titre
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #le système de coordonnées et la légende apparaissent ensemble
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values" : modifie les hauteurs de barres sur place
                 run_time=1.7)   #transition fluide via .animate
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #les modifie à nouveau
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : `change_bar_values` est elle-même une méthode synchrone, donc l'appeler directement ne fait qu'appliquer le changement à l'image suivante. L'exemple l'enveloppe dans une animation avec `chart.animate.change_bar_values(...)`, de sorte que les hauteurs et les couleurs des barres s'interpolent continûment sur 1 seconde.

C'est la technique centrale des animations de « croissance de valeur » ; combinée à `always_redraw` / `ValueTracker`, elle peut suivre image par image.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> Remarque :
>
> - La longueur des nouvelles `values` **n'a pas besoin** de correspondre aux anciennes (les entrées supplémentaires sont ignorées ; une barre dont l'ancienne hauteur était 0 est reconstruite).
> - `update_colors=True` (le défaut) réapplique le dégradé `bar_colors`.

Voir aussi : [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md) · [Aires et rectangles de Riemann](06-Aires-et-rectangles-de-Riemann.md)