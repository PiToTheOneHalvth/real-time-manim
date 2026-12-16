# Probabilité et espace d’échantillonnage SampleSpace

RTM utilise le moteur de rendu vectoriel générique de repli (vérifié par un rendu réel le 2026-10-11 ; le repli dessine correctement). En pratique, la section 9 du manuel n’a qu’une seule entrée, `SampleSpace` (les autres mobjects de probabilité tels que `Tree` et `Bayes` ne sont pas inclus).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

Un bloc rectangulaire 2D « espace d’échantillonnage » (la boîte utilisée dans les vidéos de probabilités) ; il peut être divisé horizontalement / verticalement en sous-blocs par une liste de probabilités, avec des accolades et des étiquettes textuelles. C’est une sous-classe de `Rectangle`, et `sample_space[i]` indexe le i-ème bloc.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | taille |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | couleur de remplissage |
| `fill_opacity` | `float` | `1` | opacité |
| `stroke_width` | `float` | `0.5` | largeur du contour |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | couleur du contour |
| `default_label_scale_val` | `float` | `1` | facteur d’échelle des étiquettes |

## Aperçu des méthodes

| Méthode | Signature | Fréquence | Objectif |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | ajoute un titre `Tex` au-dessus (s’il est trop large, il est automatiquement réduit à la largeur de la boîte) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | découpe horizontalement ; le résultat est stocké dans `horizontal_parts` et ajouté à lui-même via `add` |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | découpe verticalement ; le résultat est stocké dans `vertical_parts` |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | génère uniquement les pièces horizontales sans les ajouter |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | génère uniquement les pièces verticales sans les ajouter |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | découpage générique (`dim` : 0=vertical, 1=horizontal) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | complète automatiquement le reste lorsque les probabilités totalisent moins de 1 |
| `add_label` | `(label) -> None` | ⚪ | enregistre une chaîne d’étiquette dans `self.label` (ne crée pas de mobject) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | non pris en charge | ajoute des accolades et des étiquettes à `horizontal_parts`. **manim 0.21 en amont a un bug ; l’appeler provoque un plantage** (voir ci-dessous) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | non pris en charge | idem ci-dessus (ajoute des accolades en haut de `vertical_parts`) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | non pris en charge | idem ci-dessus (en bas) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | non pris en charge | la version générique des trois ; c’est la cause du plantage (voir ci-dessous) |

> **Les quatre assistants « accolades + étiquettes » ci-dessus sont inutilisables dans manim 0.21** (identique dans les deux moteurs) :
> `get_subdivision_braces_and_labels` transmet `min_num_quads` à `Brace(...)`
> (`manim/mobject/graphing/probability.py:159`), mais le `Brace` de la 0.21 n’a plus ce paramètre formel,
> il lève donc `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'`.
> Pour obtenir des étiquettes d’accolades, **faites-le vous-même avec `Brace(part, direction)` + `brace.get_text(...)`**, ce que font exactement les exemples de cette page.
| `add_braces_and_labels` | `() -> None` | ⚪ | fusionne dans lui-même les accolades et étiquettes déjà générées |

## Paramètres (pour le découpage)

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | requis | part de chaque bloc (complète automatiquement `1-sum` lorsque la somme < 1) |
| `colors` | `Sequence[ParsableManimColor]` | voir le tableau des méthodes | jeu de couleurs (un `color_gradient` est appliqué) |
| `vect` | `Vector3D` | voir le tableau des méthodes | direction du découpage/des étiquettes |
| `labels` | `list[str \| VMobject]` | requis | étiquette de chaque bloc |
| `buff` | `float` | `0.1` | espacement de l’accolade |
| `min_num_quads` | `int` | `1` | nombre de segments de subdivision de l’accolade |

## Exemple 1 : `divide_vertically` + étiquettes d’accolades

`divide_vertically(p_list, colors, vect)` découpe la boîte verticalement en plusieurs blocs selon une liste de probabilités ; le résultat est stocké dans `poly.vertical_parts` et ajouté à lui-même via `add` ; `poly[i]` indexe aussi directement le i-ème bloc. L’exemple découpe en trois blocs 0.37 / 0.13 / 0.50, puis attache un `Brace` + une étiquette de valeur au premier et au dernier bloc.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   #la boîte d'espace d'échantillonnage
        poly.divide_vertically(   #"divide_vertically" : découpe verticalement selon une liste de probabilités
            p_list=np.array([0.37, 0.13, 0.5]),   #paramètre "p_list" : part de chaque bloc (complète automatiquement le reste lorsque la somme est inférieure à 1)
            colors=[BLACK, WHITE, GRAY],   #paramètre "colors" : jeu de couleurs (un dégradé est appliqué automatiquement)
            vect=RIGHT)   #paramètre "vect" : direction du découpage
        poly.add_title("Sample space")   #"add_title" : titre au-dessus de la boîte
        win.play(Create(poly), run_time=1.5)   #dessine la boîte et les blocs découpés
        win.play(Wait(1.0))   #attend 1.7s

        b0 = Brace(poly.vertical_parts[0], LEFT)   #attache une accolade à gauche du bloc 0
        t0 = b0.get_text("0.37")   #"get_text" : l'étiquette à côté de l'accolade
        b2 = Brace(poly.vertical_parts[2], RIGHT)   #en attache une à droite du bloc le plus à droite
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.9)   #les deux étiquettes apparaissent l'une après l'autre
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.9)
        win.play(Wait(1.6))   #attend 1.6s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code :

- `divide_vertically` divise la largeur selon les ratios de `p_list` ; `colors` ne contient que 3 entrées → une couleur par bloc (avec plus de 3 blocs, il interpole avec `color_gradient`).
- `add_title` écrit un titre au-dessus de la boîte avec `Tex` (s’il est trop large, il est automatiquement réduit à la largeur de la boîte).
- Les accolades sont des `Brace` standard attachées à gauche / à droite de `vertical_parts[i]`, et `get_text` fournit la ligne d’étiquette à côté d’elles.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> Remarque :
>
> - `add_title` utilise `Tex(title)` en interne, donc **ne mettez pas de `_` dans le titre** (indice en mode mathématique, lève `Missing $ inserted`) ; pour obtenir un tiret bas, échappez-le ou utilisez plutôt `Text`.
> - Tant que la somme de `p_list` est ≤1, `complete_p_list` comble automatiquement le manque dans le dernier bloc.

## Exemple 2 : `divide_horizontally` + remplissage automatique du manque

`divide_horizontally` est la version horizontale de la même logique ; le résultat est stocké dans `grid.horizontal_parts`. L’exemple ne fournit que `[0.4, 0.25]` ; le 0.35 restant est complété automatiquement comme troisième bloc.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   #un espace d'échantillonnage plus plat
        grid.divide_horizontally(   #"divide_horizontally" : découpe horizontalement selon une liste de probabilités
            p_list=[0.4, 0.25],   #seulement deux blocs = 0.65 ; le 0.35 restant est complété comme troisième bloc par complete_p_list
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   #paramètre "vect" : direction du découpage
        grid.add_title("horizontal division")   #le titre indique la méthode de découpage (ne pas mettre de `_` dans le Tex)
        win.play(Create(grid), run_time=1.5)   #dessine les trois blocs
        win.play(Wait(1.0))   #attend 1.7s

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   #une accolade à gauche de chaque ligne
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.9)   #les trois accolades apparaissent ensemble
        win.play(*[FadeIn(t) for t in texts], run_time=0.9)   #les trois étiquettes apparaissent ensemble
        win.play(Wait(1.6))   #attend 1.6s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : après un découpage horizontal, `horizontal_parts` sont disposés de haut en bas ; `colors=[GREEN_E, BLUE_E]` ne fournit que deux couleurs → les trois blocs sont colorés avec un dégradé. `complete_p_list` complète la partie sous 1 à la fin, donc l’étiquette du troisième bloc est le `0.35` calculé automatiquement.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> Remarque :
>
> - `horizontal_parts[i]` est un **mobject de sous-bloc**, donc vous pouvez lui appliquer un `Brace`, le colorer ou l’animer directement.
> - `parts.braces` et `parts.labels` ne sont écrits que lorsque vous passez par ces quatre assistants (défectueux dans la 0.21).

Voir aussi : [Diagramme en barres BarChart](08-Diagramme-en-barres-BarChart.md) · [Conteneurs et regroupement](../04-Formes-et-texte/06-Conteneurs-VGroup-et-regroupement.md) · [Opérations booléennes](../04-Formes-et-texte/05-Opérations-booléennes.md)