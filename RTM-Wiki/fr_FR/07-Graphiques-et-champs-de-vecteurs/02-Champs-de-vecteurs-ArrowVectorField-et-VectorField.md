# Champs de vecteurs : ArrowVectorField et VectorField

Les trois héritent de `VectorField` : donnez-lui un `func(point) -> vector` et il gère la coloration, génère les éléments visibles et pousse les mobjects le long du champ.

La constante de module `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` est la palette par défaut du « dégradé selon la norme » ; elle n'est pas exportée au niveau supérieur, importez-la avec `from manim.mobject.vector_field import ...`.

RTM n'a pas de moteur de rendu dédié aux champs de vecteurs ; il passe par le repli vectoriel générique. Lors des tests, la grille de flèches, une étape RK4, l'écoulement continu via updater et la dérive du groupe de sous-mobjects fonctionnent tous (voir les exemples ci-dessous).

## ArrowVectorField — représenter un champ de vecteurs avec une grille de flèches

### classe ArrowVectorField (rendu générique de repli vectoriel RTM)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

Échantillonne `func` sur une grille régulière et dessine tout un champ de flèches `Vector` ; par défaut, la **couleur des flèches forme un dégradé sur `colors` selon la norme** (si `color` est donné, tout le champ est monochrome), et les longueurs sont compressées avec `length_func` pour éviter qu'elles ne deviennent trop longues. **Renvoie** un `ArrowVectorField` (un `VGroup`, directement ajoutable via `self.add`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | requis | fonction du champ : position → vecteur |
| `color` | `ParsableManimColor \| None` | `None` | si défini, tout le champ est monochrome et la coloration selon la position est désactivée |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | mappage vecteur → scalaire ; par défaut `np.linalg.norm` (norme) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | plage de scalaires associés à la première/dernière couleur du dégradé |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | liste des couleurs du dégradé |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]` ; par défaut l'étendue de l'image, le pas valant par défaut 0.5 |
| `three_dimensions` | `bool` | `False` | échantillonnage 3D ; passe automatiquement à `True` si `z_range` est fourni |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | norme réelle → longueur affichée (compression saturante par défaut) |
| `opacity` | `float` | `1.0` | opacité des flèches |
| `vector_config` | `dict \| None` | `None` | transmis au constructeur `Vector` (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | transmis à `VectorField` |

Autre méthode publique ⚪ : `get_vector(point)` — construit une seule flèche à partir de la fonction du champ et de la coloration (généralement appelée automatiquement).

#### Exemple : paramètres du constructeur d'ArrowVectorField

Le même champ rendu deux fois. Le premier segment utilise la coloration par défaut et la fonction de longueur par défaut, avec un dégradé bleu→vert→jaune→rouge selon la norme ; le second utilise `color=RED` pour une couleur unique, `length_func=lambda x: x/3` pour une longueur linéaire constante, et `vector_config={"stroke_width": 2}` pour des hampes plus fines.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False utilise la coloration et la fonction de longueur par défaut ; True passe à une couleur unique + longueur linéaire

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # affiche les paramètres actuels du constructeur
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # le libellé apparaît en fondu depuis le bas
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # fonction du champ : position -> vecteur
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # paramètre "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # grille d'échantillonnage
                color=RED,                              # paramètre "color" : tout le champ monochrome
                length_func=lambda x: x / 3,            # paramètre "length_func" : longueur linéaire constante
                vector_config={"stroke_width": 2},      # paramètre "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # paramètre "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # grille d'échantillonnage
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # tout le champ de flèches apparaît en fondu
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il construit une fonction de champ position→vecteur avec `sin`/`cos` et échantillonne une flèche par unité sur une grille couvrant `x∈[-4,4]`, `y∈[-2.5,2.5]` ; `vf.shift(DOWN * 0.75)` décale tout le champ vers le bas pour que la rangée supérieure de flèches laisse un espace sous le titre d'en-tête.

Le premier segment utilise le comportement par défaut du constructeur : les flèches forment un dégradé bleu-vert-jaune-rouge selon la norme, avec des longueurs compressées par la sigmoïde.

Le second segment échange trois paramètres à la fois :

- tout le champ est rouge ;
- la longueur devient le `x/3` linéaire, de sorte que les flèches de norme plus élevée sont nettement plus longues ;
- les hampes s'affinent à une largeur de 2.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> Remarque :
>
> - `color` et `colors` / `color_scheme` sont mutuellement exclusifs en pratique : une fois `color` défini, tout le champ est d'une seule couleur ; pour retrouver un dégradé selon la position, laissez `color` à `None`.
> - `length_func` reçoit la **norme normalisée**, et sa valeur de retour est utilisée directement comme longueur de la flèche ; donnez-lui une fonction constante pour dessiner des flèches de longueur égale.

## VectorField — classe de base des champs de vecteurs (ne dessine rien, fournit uniquement les règles de mouvement)

### classe VectorField (rendu générique de repli vectoriel RTM)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

La classe de base partagée par `ArrowVectorField` et `StreamLines` ; elle ne produit aucun élément visible. Elle fournit toute la série de méthodes pour « faire se déplacer un mobject le long du champ » ainsi que le mécanisme de coloration selon la position ; les paramètres sont les mêmes que dans le tableau ci-dessus (aucun paramètre lié à la grille).

### Méthodes publiques

| Signature | Fréquence | Effet |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | pousse `mob` d'un pas le long du champ avec RK4 ; un `dt` plus grand déplace plus loin, un `substeps` plus grand est plus précis ; `pointwise=True` pousse point par point (ce qui déforme) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | renvoie un updater ; passez-le à `mob.add_updater(...)` pour que le mobject continue de s'écouler le long du champ |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | pousse chacun de ses propres sous-mobjects d'un pas |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | attache un updater pour maintenir tous les sous-mobjects en mouvement ; un nouvel appel remplace l'ancien updater |
| `stop_submobject_movement() -> VectorField` | 🟡 | arrête l'updater précédent |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | utilitaire statique : renvoie `lambda p: func(p - shift_vector)`, ce qui translate le domaine de la fonction du champ |
| `scale_func(func, scalar) -> Callable` | 🟡 | utilitaire statique : renvoie `lambda p: func(p * scalar)`, ce qui met à l'échelle le domaine de la fonction du champ |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | convertit les points d'ancrage du champ dans le système de coordonnées donné (**à appeler une seule fois** ; transforme sur place) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | construit une bitmap colorée selon la position (`StreamLines` l'utilise en interne pour la coloration) ; un champ monochrome déclenche une erreur |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | une fonction de dégradé vectorisée « tableau de scalaires → tableau RGBA » (utilisée par le moteur de rendu OpenGL) |

### nudge / get_nudge_updater — poussée d'un pas et écoulement continu

`vf.nudge(dot, dt=1, substeps=20)` pousse le point rouge d'un grand pas le long du champ avec RK4 (**il arrive immédiatement sur place**, sans produire d'animation — associez-lui une annotation `Line` pour rendre le déplacement visible) ; après que `dot.add_updater(vf.get_nudge_updater(speed=1))` l'a basculé vers un updater continu, le point rouge continue de s'écouler le long des lignes de courant.

#### Exemple : une poussée d'un pas et un updater continu

Un champ semi-transparent en arrière-plan ; le point rouge est d'abord poussé vers une nouvelle position avec une étape RK4 (une ligne orange marque le déplacement de cette étape), puis `get_nudge_updater` est attaché pour s'écouler le long du champ pendant 2 secondes, et enfin `clear_updaters` l'arrête.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # libellé de signature sur deux lignes
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # le libellé apparaît en fondu depuis le bas
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # fonction du champ
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # un champ semi-transparent en arrière-plan
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # le champ et le point rouge apparaissent en fondu
        start = dot.get_center().copy()   # mémorise le point de départ
        vf.nudge(dot, dt=1, substeps=20)   # paramètres "dt" / "substeps" : une grande étape RK4 (instantanée, sans animation)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # dessine le déplacement de cette étape
        win.play(Create(step), run_time=0.9)   # le segment orange marque le déplacement d'un pas
        win.play(Wait(0.8))   # attend 0,4.6 s
        dot.add_updater(vf.get_nudge_updater(speed=1))   # paramètre "speed" : passage à un écoulement continu le long du champ
        win.play(Wait(2.0))   # le point rouge s'écoule le long du champ pendant 3.2 secondes
        dot.clear_updaters()   # détache l'updater ; le point s'arrête
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : une grille de flèches avec `opacity=0.4` en arrière-plan, décalée vers le bas avec `y_range=[-3.3, 0.7, 0.8]` pour laisser la place aux trois lignes d'en-tête ; le point rouge est placé à `[1.5, -2.2]`, où les flèches pointent régulièrement vers le haut-gauche, ce qui rend le flux facile à suivre.

`vf.nudge(dot, dt=1, substeps=20)` est **ponctuel** : le point saute le long des flèches directement vers la nouvelle position en haut à gauche, c'est pourquoi un segment orange est dessiné manuellement depuis le point de départ pour marquer le déplacement de cette étape.

Ensuite, `add_updater(vf.get_nudge_updater(speed=1))` bascule en mode continu ; le point rouge continue de suivre les mêmes lignes de courant vers le haut-gauche (dans le sens des flèches et sans jamais sortir de l'image), et un seul appel à `clear_updaters()` le fige.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> Remarque :
>
> - `nudge` lui-même **ne produit aucune animation** (le point se téléporte) ; si vous voulez rendre le processus visible, ajoutez votre propre annotation `Line` ou passez à un updater.
> - Avec `substeps=1`, RK4 dégénère en un seul échantillon ; un `dt` grand dépasse facilement, donc les animations utilisent couramment `dt=1, substeps=20`, une « grande poussée rapide ».
> - Une fois l'updater continu attaché, **le point se déplace tant que l'image continue d'être rendue** — pensez toujours à `clear_updaters()`.

### start_submobject_movement / stop_submobject_movement — dérive du groupe

Appelez `start_submobject_movement(speed=...)` sur un `ArrowVectorField` entier (`StreamLines` se comporte de la même manière) et chacune de ses flèches dérive individuellement le long du champ ; `stop_submobject_movement()` les fige à leurs positions actuelles. L'exemple décale le champ vers le bas et utilise `speed=0.6`, ce qui garde la dérive sous les légendes et dans l'image.

#### Exemple : dérive d'un groupe de sous-mobjects

Une grille de flèches verte un peu plus espacée (`y_range=[-2.6, 0.4, 1.0]`, décalée vers le bas dans son ensemble) : après `start_submobject_movement(speed=0.6)`, toutes les flèches dérivent ensemble le long du champ pendant 2 secondes, puis `stop_submobject_movement()` les fige.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # libellé de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # le libellé apparaît en fondu depuis le bas
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # fonction du champ
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # une grille de flèches verte un peu plus espacée
        win.play(FadeIn(vf), run_time=1.0)   # tout le champ de flèches apparaît en fondu
        vf.start_submobject_movement(speed=0.6)   # paramètre "speed" : toutes les flèches dérivent ensemble le long du champ
        win.play(Wait(2.0))   # dérive pendant 3.2 secondes
        vf.stop_submobject_movement()   # arrête à la position actuelle
        win.play(Wait(2.8))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il élargit le pas de la grille à 1.5 et colore tout le champ en vert, ce qui donne un ensemble clairsemé de flèches. `start_submobject_movement(speed=0.6)` attache un updater d'écoulement le long du champ à **chaque flèche**, si bien qu'en 2 secondes tout le champ dérive à l'unisson comme soufflé par le vent, et un seul appel à `stop_submobject_movement()` les fige toutes.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> Remarque :
>
> - Cette méthode déplace les sous-mobjects propres à l'objet champ (chaque `Vector`) ; elle ne fait **pas** suivre un mobject arbitraire — pour pousser autre chose, utilisez `nudge` / `get_nudge_updater`.
> - Un nouvel appel remplace l'ancien updater ; il ne peut être arrêté qu'avec `stop_submobject_movement()`, et `clear_updaters()` n'a aucun effet sur lui.

---

Voir aussi : [StreamLines](02b-StreamLines.md) · [Graph and DiGraph](01-Théorie-des-graphes-Graph-et-DiGraph.md) · [Édition et disposition des graphes](01b-Édition-de-graphes-et-transformations-de-disposition.md)