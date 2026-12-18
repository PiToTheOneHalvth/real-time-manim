# LinearTransformationScene

Une scène pédagogique avec ses propres grilles (une grille de fond grise plus une grille de premier plan turquoise qui est transformée), des vecteurs de base `î`/`ĵ` et un système d’étiquettes, qui utilise la famille de méthodes `apply_*` pour jouer des animations de transformation matricielle/fonctionnelle ; si vous voulez seulement dessiner des vecteurs sans transformer la grille, utilisez [VectorScene](04-VectorScene.md).

Sous RTM, l’ensemble est vérifié comme fonctionnel (les options du constructeur, les quatre variantes de `apply_*` et les étiquettes de transformation réécrites automatiquement).

## Paramètres

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | faut-il ajouter la grille de fond grise ; désactiver uniquement celle-ci laisse encore **une grille dans l’image** (le plan de premier plan a la sienne), et pour la supprimer complètement, il faut aussi désactiver la ligne suivante (exemple 1, troisième clip) |
| `include_foreground_plane` | `bool` | `True` | faut-il ajouter la grille de premier plan turquoise qui subit la transformation ; si vous la désactivez, `self.plane` vaut `None`, donc `apply_*` ne transforme que les vecteurs de base |
| `background_plane_kwargs` | `dict \| None` | `None` (style intégré de fines lignes grises) | remplacer les paramètres du `NumberPlane` de fond ; normalement laisser vide |
| `foreground_plane_kwargs` | `dict \| None` | `None` (`x/y_range=±frame_width`, `faded_line_ratio=1` intégrés) | remplacer les paramètres du `NumberPlane` de premier plan ; normalement laisser vide |
| `show_coordinates` | `bool` | `False` | la grille de fond affiche les graduations numériques ; **accepte** `True` (exemple 1, deuxième clip) |
| `show_basis_vectors` | `bool` | `True` | faut-il afficher `î`/`ĵ` ; **accepte** `False` pour masquer les vecteurs de base |
| `basis_vector_stroke_width` | `float` | `6` | largeur de contour des vecteurs de base, le même paramètre que dans [VectorScene](04-VectorScene.md) |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | la couleur de `î` ; **accepte** n’importe quelle couleur |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | la couleur de `ĵ` ; **accepte** n’importe quelle couleur |
| `leave_ghost_vectors` | `bool` | `False` | conserver le « fantôme » de l’ancienne position des vecteurs de base après la transformation ; **accepte** `True` (exemple 1, quatrième clip) |
| `**kwargs` | `Any` | — | transmis à `VectorScene.__init__` → `Scene.__init__` (voir [Bases des scènes](../Scènes/01-Bases-de-la-scène.md)) |

> **Retour** : aucun (construit une instance). Les grilles et les vecteurs de base sont ajoutés automatiquement par `setup()` au démarrage de la scène et sont prêts à être utilisés dans `construct`.

#### Exemple : modification des paramètres du constructeur

Quatre clips, chacun modifiant une étape des paramètres du constructeur : la mise en scène par défaut, `show_coordinates=True`, les deux plans désactivés (il ne reste que les vecteurs de base), et `leave_ghost_vectors=True` (avec un cisaillement pour voir le fantôme).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # les sous-classes renseignent les paramètres du constructeur à transmettre à LinearTransformationScene.__init__
    LABEL = ""         # les sous-classes renseignent le texte du titre de ce clip
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # les sous-classes avec True jouent un cisaillement à la fin

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # transmet les clés de "KW" à LinearTransformationScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les appels apply_* utilisent self.play en interne, donc le relier d'abord à la fenêtre
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # le titre du haut montre les paramètres actuels du constructeur
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # l'ajoute à la scène (setup ajoute automatiquement les grilles et les vecteurs de base)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # un cisaillement horizontal : c'est seulement alors que l'option de fantôme est visible
            win.play(Wait(1.6))   # pause de 0,1.6 s pour voir le fantôme
        win.close()   # ferme la fenêtre RTM








```

Ce que fait ce code : la classe de base regroupe les paramètres du constructeur dans un dictionnaire `KW` et les transmet à `LinearTransformationScene.__init__`, et les quatre sous-classes modifient chacune une étape.

- La première ne transmet rien et montre la mise en scène par défaut (grille de fond grise + grille de premier plan turquoise + `î` vert/`ĵ` rouge)
- La deuxième utilise `show_coordinates=True`, et la grille de fond gagne des graduations numériques
- La troisième désactive les deux plans, ne laissant que les deux vecteurs de base dans l’image (le contraste le plus marqué)
- La quatrième utilise `leave_ghost_vectors=True` : après un cisaillement horizontal à la fin, les vecteurs de base laissent un fantôme à leur ancienne position

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> Remarque : **désactiver uniquement le plan de fond laisse encore une grille dans l’image** (le plan de premier plan turquoise a ses propres lignes de grille), et pour la supprimer complètement, il faut désactiver les deux paramètres — c’est pourquoi le troisième clip existe. Le fantôme ne s’applique qu’aux **vecteurs de base** (la grille ne laisse pas de fantôme), et il n’apparaît que lorsqu’« une transformation a lieu », donc une configuration statique ne montre rien. Les nombres de `show_coordinates` sont dessinés sur le plan de fond, donc désactiver ce plan les retire naturellement aussi.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

Les quatre points d’entrée de transformation linéaire, qui agissent tous sur la grille de premier plan, les vecteurs de base et `moving_vectors` (y compris le carré unité) :

- `apply_matrix` applique la matrice M
- `apply_inverse` applique l’inverse de M (annule la transformation)
- `apply_transposed_matrix` prend M et applique en réalité sa transposée
- `apply_inverse_transpose` applique l’inverse de la transposée

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | une matrice 2×2 (une liste convient) ; **accepte** toute matrice inversible ; `apply_inverse` exige que la matrice soit inversible (une matrice singulière lève une erreur) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | comme ci-dessus ; ce que vous passez est la matrice d’origine « avant transposition » — ce qui est réellement appliqué est sa transposée (dans l’exemple, passer `[[1,1],[0,1]]` produit en fait un cisaillement vertical) |
| `**kwargs` | `Any` | — | transmis à `self.play` : `run_time` (l’exemple utilise `1.2`), `path_arc`, etc. `path_arc` est transmis via une propagation **au niveau du play** (c’est ainsi que `apply_transposed_matrix` de manim est écrit) ; avant le 2026-10-17, le `win.play()` de RTM ne transmettait que `run_time`/`rate_func` et l’avalait, ce qui est maintenant corrigé (le setter de `Transform.path_arc` reconstruit `path_func`) |

> **Retour** : aucun (l’animation est jouée via `self.play` en interne, donc sous RTM vous devez d’abord définir `self.play = win.play`).

#### Exemple : modification de la famille apply

Une matrice de cisaillement parcourt quatre étapes : appliquer (cisaillement horizontal) → inverser pour annuler → transposer (ce qui devient un cisaillement vertical) → inverser la transposée pour annuler. Quatre `play` d’affilée, et le sens de déformation de la grille est visible à l’œil.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # chaque apply_* appelle self.play en interne, donc le relier d'abord à la fenêtre
        cap = Text("", font_size=26, color=YELLOW)   # texte de la légende du haut (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(cap)   # l'ajoute à la scène

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # cisaillement horizontal : toute la grille s'incline vers le haut et la droite
        win.play(Wait(1.0))   # pause de 0,7.0 s

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # inverse M et l'applique, annulant l'étape précédente
        win.play(Wait(1.0))   # pause de 0,7.0 s

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # passe M, applique sa transposée (un cisaillement vertical)
        win.play(Wait(1.0))   # pause de 0,7.0 s

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # applique l'inverse de la transposée, retour à la grille d'origine
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il parcourt la boucle complète avec une seule matrice, `[[1, 1], [0, 1]]`.

- (1) `apply_matrix` cisaille la grille horizontalement (incline la direction x)
- (2) `apply_inverse` la ramène à une grille orthogonale par inversion
- (3) `apply_transposed_matrix` applique la transposée, transformant la grille en cisaillement vertical (visiblement différent de (1))
- (4) `apply_inverse_transpose` applique l’inverse de la transposée et revient une nouvelle fois à la grille d’origine

Le « sens d’action » des quatre méthodes peut être comparé successivement sur un même écran.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> Remarque : les paramètres de `apply_transposed_matrix` / `apply_inverse_transpose` sont la **matrice d’origine** (la méthode la transpose en interne), donc ne passez pas une matrice déjà transposée. `apply_inverse` lève directement `LinAlgError` pour une matrice singulière (déterminant 0). `run_time` est transmis à `self.play` et peut être passé aux quatre méthodes.

### apply_nonlinear_transformation / apply_function

Deux points d’entrée non linéaires : le premier subdivise d’abord la grille de premier plan (`prepare_for_nonlinear_transform`) puis applique la fonction (des lignes lisses là où elle se courbe), le second applique la fonction point par point (adapté à un étirement simple).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | la fonction de transformation de point : elle prend `[x, y, z]` et **doit renvoyer trois composantes** `np.array([x', y', z'])` (ne pas omettre `p[2]`) ; **accepte** toute fonction point par point |
| `added_anims` | `list[Animation]` | `[]` | `apply_function` uniquement : autres animations jouées en même temps que la transformation |
| `**kwargs` | `Any` | — | transmis à `self.play` : `run_time` (l’exemple utilise `1.6`), etc. |

> **Retour** : aucun (l’animation est jouée via `self.play` en interne).

#### Exemple : modification des transformations non linéaires

Deux fonctions point par point jouées à la suite : `swirl` (plus on s’éloigne de l’origine, plus la rotation est forte) et `squash` (aplatissement vertical avec `tanh`, ce qui garde la transformation bornée).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # chaque apply_* appelle self.play en interne, donc le relier d'abord à la fenêtre
        cap = Text("", font_size=26, color=YELLOW)   # texte de la légende du haut (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(cap)   # l'ajoute à la scène
        self.add_unit_square(animate=False)   # ajoute un carré unité pour rendre la déformation plus évidente

        def swirl(p):   # rotation selon la distance à l'origine : plus on est loin, plus la rotation est forte
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # tourne de 0,5 radian de plus par unité de rayon
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # aplatit verticalement : plus on s'éloigne de l'axe des x, plus l'écrasement est fort
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh garde la transformation bornée

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # subdivise d'abord le plan, puis applique la fonction
        win.play(Wait(1.2))   # pause de 0,6 s

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # applique la fonction directement à chaque point
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il place d’abord un carré unité à l’écran comme référence, puis (1) `apply_nonlinear_transformation(swirl)` — chaque point tourne de `0.5 × radius` radians autour de l’origine, donc toute la grille tourbillonne et le carré est tordu en bords courbes ; (2) `apply_function(squash)` — la coordonnée y passe par `3·tanh(y/3)`, donc plus on s’éloigne de l’axe des x, plus l’écrasement est fort (les lignes de grille éloignées s’entassent en bandes denses tandis que le centre reste comme avant), et le carré est aplati latéralement.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> Remarque : la signature de la fonction est `p -> np.array([x', y', z'])`, et la valeur de retour **doit avoir trois composantes** (`p[2]` est la composante z ; il suffit de la recopier), en renvoyer deux lève une erreur de forme.
>
> `apply_nonlinear_transformation` subdivise d’abord la grille (lignes plus lisses, images plus lourdes), tandis que `apply_function` procède point par point (adapté aux transformations douces comme `squash`). Les deux agissent en même temps sur la grille de premier plan, les vecteurs de base, le carré unité et `moving_vectors`.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | contenu du titre ; une `str` passe par la composition `Tex` et reçoit automatiquement une barre d’arrière-plan et rejoint la couche de premier plan |
| `scale_factor` | `float` | `1.5` | échelle pour un titre `str` uniquement (ignorée s’il s’agit déjà d’un `Mobject`) ; le titre est fixé avec `to_edge(UP)` en **haut de l’image** et s’impose au contenu du haut (c’est pourquoi le texte de légende de l’exemple 4 va en bas) |
| `animate` | `bool` | `False` | avec `True`, joue `Write` en interne (sous RTM, définissez d’abord `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `get_unit_square` uniquement : couleur du carré |
| `opacity` | `float` | `0.3` | `get_unit_square` uniquement : opacité du remplissage |
| `stroke_width` | `float` | `3` | `get_unit_square` uniquement : largeur du contour |
| `**kwargs` | `Any` | — | `add_unit_square` uniquement : transmis à l’animation (`run_time`, etc.) |

> **Retour** : `add_title` / `add_unit_square` renvoient `Self` (déjà dans la scène et enregistrés comme transformables) ; `get_unit_square` construit seulement un `Rectangle`.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | une liste de coordonnées (comme `[2, 1]`) ou un `Arrow` déjà prêt ; enregistré dans `moving_vectors` afin que `apply_*` le transforme aussi |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `add_vector` uniquement : couleur du vecteur |
| `animate` | `bool` | `False` | `add_vector` uniquement : contrairement à `VectorScene`, **aucune animation n’est jouée par défaut** ; passez `True` pour une entrée en `GrowArrow` (exemple 4) |
| `label` | `MathTex \| str` | — | `add_transformable_label` uniquement : l’étiquette réécrite automatiquement lors d’une transformation (le `w` dans l’exemple) |
| `transformation_name` | `str \| MathTex` | `"L"` | `add_transformable_label` uniquement : le préfixe après la réécriture, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (construit automatiquement `L(...)`) | `add_transformable_label` uniquement : étiquette réécrite entièrement personnalisée |
| `label_scale_factor` | `float` | `0.8` | `add_transformable_label` uniquement : échelle de l’étiquette |
| `**kwargs` | `Any` | — | transmis à `Arrow` / à l’animation / à la création de l’étiquette |

> **Retour** : `add_vector` renvoie un `Arrow` ; `write_vector_coordinates` renvoie une `Matrix` (une matrice colonne, également ajoutée à la couche de premier plan) ; `add_transformable_label` renvoie un `MathTex`.

#### Exemple : modification de la composition

Les méthodes ci-dessus sont enchaînées pour former un cours d’algèbre linéaire complet : titre → carré unité → vecteur → matrice de coordonnées → étiquette réinscriptible → rotation de 90°, le tout relié.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # pour ComposeDemo uniquement : place la légende en bas pour faire de la place à add_title en haut
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # add_title / add_unit_square / add_vector appellent self.play en interne, donc le relier d'abord à la fenêtre
        cap = Text("", font_size=26, color=YELLOW)   # place la légende en bas pour faire de la place au titre en haut
        cap.to_edge(DOWN)   # déplace le titre en bas de l'image
        self.add(cap)   # l'ajoute à la scène

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # le grand titre du haut (reçoit automatiquement une barre d'arrière-plan et rejoint la couche de premier plan)
                       scale_factor=0.9, animate=True)   # avec animate=True, joue Write en interne
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # pause de 0,7 s

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # dessine le carré unité (DrawBorderThenFill)
        win.play(Wait(1.0))   # pause de 0,7.0 s

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # ajoute un vecteur et l'enregistre dans moving_vectors
        win.play(Wait(1.2))   # pause de 0,6 s

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # écrit les coordonnées sous forme de matrice colonne
        win.play(Wait(1.2))   # pause de 0,6 s

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # une étiquette réécrite automatiquement lors d'une transformation
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # pause de 0,6 s

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # rotation de 90° : le carré devient vertical, l'étiquette est réécrite avec la matrice
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : tout le clip démontre « comment un ensemble d’éléments pédagogiques s’enchaîne ».

- (1) `add_title(..., animate=True)` fait apparaître le grand titre en haut avec `Write` (avec une barre d’arrière-plan automatique)
- (2) `add_unit_square(animate=True)` dessine le carré unité
- (3) `add_vector([2, 1], animate=True)` fait pousser le vecteur jaune avec `GrowArrow` et l’enregistre dans `moving_vectors`
- (4) `write_vector_coordinates(v)` écrit la matrice colonne `★[2, 1]` à côté
- (5) `add_transformable_label(v, "w", ...)` ajoute une étiquette réécrite lors de la transformation
- (6) `apply_matrix` effectue une rotation de 90° — le carré devient vertical, le vecteur pointe vers le haut à gauche, l’étiquette `w` est réécrite en `L(w)`, et la matrice de coordonnées reste sur place (la couche de premier plan ne participe pas à la transformation)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> Remarque : `add_title` est fixé en **haut** de l’image, donc cet exemple place son texte de légende en bas (`say_low`) — faites de la place pour le titre de la même manière dans vos propres scènes.
>
> Dans `LinearTransformationScene`, `add_vector` **vaut `animate=False` par défaut** (l’inverse de `True` dans `VectorScene`), donc passez-le explicitement pour une animation d’entrée.
>
> La réécriture de l’étiquette se produit pendant la lecture de `apply_*` (à la fin de la vidéo, `w` → `L(w)`) ; la matrice colonne est sur la couche de premier plan et **ne bouge pas avec la transformation**, ce qui est volontaire (les valeurs de coordonnées sont celles d’avant la transformation).

---

Voir aussi : [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-scène-3D.md), [Bases des scènes](../Scènes/01-Bases-de-la-scène.md)