# Mise à l’échelle, rotation et étirement (avancé)

Ajuster à une taille cible et appliquer des transformations personnalisées point par point — dimensionnez un mobject selon une métrique telle que « largeur = 7 », ou appliquez votre propre application à chaque sommet. Toutes les méthodes ci-dessous renvoient `self`.

## Paramètres

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `length` | `float` | — | longueur cible |
| `dim` | `int` | — | **uniquement** `0`=largeur, `1`=hauteur, `2`=profondeur |
| `stretch` | `bool` | `False` | `False` met à l’échelle proportionnellement à cette longueur ; `True` étire uniquement cette dimension à cette longueur (déforme) |
| `**kwargs` | `Any` | — | transmis aux méthodes `scale` / `stretch` sous-jacentes (par exemple `about_point=`) |

> **Renvoie** : `self`. C’est le point d’entrée général pour « **la longueur d’une dimension** » — les six méthodes `scale_to_fit_*` / `stretch_to_fit_*` ne sont que du sucre syntaxique autour de celle-ci.

#### Exemple : `rescale_to_fit` proportionnel vs étiré

Un carré de 1×1 voit d’abord sa largeur fixée à 4 (`stretch=False`, proportionnel, donc la hauteur devient 4 elle aussi), puis sa hauteur forcée à 1 (`stretch=True`, la largeur reste à 4).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #un carré 1×1
        self.add(sq)   #ajouter à la scène
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=1.2)   #fixer la largeur à 4.0 : stretch=False, proportionnel
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=1.2)   #forcer la hauteur à 1.0 : écraser uniquement cette dimension
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(1.6))   #attendre 1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : un carré de 1×1 appelle d’abord `rescale_to_fit(4.0, 0)` — `dim=0` signifie une largeur cible de 4, et `stretch=False` donc il se met à l’échelle proportionnellement, transformant le carré en un grand carré de 4×4 (console `4.0 4.0`) ; puis `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` cible la hauteur 1, `stretch=True` écrase uniquement cette dimension, donnant une barre plate de 4×1 (console `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> Remarque : avec `stretch=False` (valeur par défaut), la mise à l’échelle est proportionnelle le long de cette dimension et les deux autres suivent ; `dim=2` (profondeur) n’a aucun effet sur les objets plats et n’est utilisé qu’en 3D. Pour le cas courant « mettre la largeur à 5 », écrire directement `stretch_to_fit_width(5)` ou `scale_to_fit_width(5)` est plus pratique — voir la section suivante.

### scale_to_fit_* / stretch_to_fit_* (six méthodes)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | taille cible |
| `**kwargs` | `Any` | — | transmis (par exemple `about_point=`) |

> **Renvoie** : `self`. **`scale_*` préserve le rapport d’aspect** (équivalent à `rescale_to_fit(..., stretch=False)`), tandis que **`stretch_*` déforme** (ajuste uniquement cette dimension, équivalent à `stretch=True`). `*_depth` est une non-opération sans danger pour les objets 2D.

#### Exemple : `scale_to_fit` vs `stretch_to_fit`

Deux rectangles de 1×1 : celui de gauche utilise `scale_to_fit_*` (proportionnel ; le second appel annule le premier et revient à 1×1), celui de droite utilise `stretch_to_fit_*` (déformation ; termine à 3×1).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #gauche : la paire qui conserve le rapport d’aspect
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #droite : la paire qui déforme
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #ajouter à la scène
        cap = Text("scale_to_fit_width(3.0) -> uniform, height becomes 3", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #left: uniform scale
        self.add(cap)
        win.play(a.animate.scale_to_fit_width(3.0), run_time=1.2)   #uniform: width 3 makes height 3
        win.play(Wait(0.6))   #pause: it is 3×3 now
        cap.become(Text("scale_to_fit_height(1.0) -> uniform, width returns to 1", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        a.scale_to_fit_height(1.0)   #proportionnel : hauteur à 1, la largeur revient aussi à 1
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(Wait(1.0))   #instant methods also need a pause or they look like a jump
        cap.become(Text("stretch_to_fit_width(3.0) -> width only, height unchanged", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=1.2)   #width only, height unchanged
        win.play(Wait(0.6))
        cap.become(Text("stretch_to_fit_height(1.0) -> height only, width stays 3", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        b.stretch_to_fit_height(1.0)   #écraser uniquement la hauteur
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(1.0))
        win.play(Wait(1.6))
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : deux rectangles de 1×1 côte à côte passent par les deux mêmes appels « ajuster à la taille » pour comparaison. Le bleu à gauche utilise `scale_to_fit_*` : fixer la largeur à 3 le rend 3×3 parce que **le rapport d’aspect est préservé**, puis fixer la hauteur à 1 ramène l’ensemble à 1×1 ; le rouge à droite utilise `stretch_to_fit_*` : fixer la largeur à 3 étire uniquement la largeur (une barre plate de 3×1), et fixer la hauteur à 1 le laisse tel quel. La console affiche `1.0 1.0` et `3.0 1.0` — l’un préserve le rapport, l’autre préserve une seule dimension.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> Remarque : les **noms des deux familles diffèrent d’une seule lettre**, et une faute de frappe déforme votre objet : utilisez `scale_to_fit_*` pour conserver la forme, `stretch_to_fit_*` pour contrôler précisément une dimension. `*_depth` est sans danger pour les objets 2D (`length_over_dim(2)` vaut 0, donc pas de division par zéro — une non-opération testée).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | transmis à `rotate` (par exemple `about_point=`) |

> **Renvoie** : `self`. Équivalent à `rotate(TAU / 14, RIGHT + UP, **kwargs)` — une rotation de 360°/14 ≈ 25,7° autour de l’axe diagonal, l’« angle d’affichage naturel » des objets 3D.

#### Exemple : pose avec `pose_at_angle`

Un triangle est posé à 25,7° autour de l’axe diagonal (sa boîte englobante rétrécit après la projection oblique) ; le triangle gris à droite reste en place comme référence.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #le triangle à poser
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #la référence non posée
        self.add(tri, flat)   #ajouter à la scène
        print("before pose: width =", round(tri.width, 2))   #largeur avant la pose
        win.play(tri.animate.pose_at_angle(), run_time=1.3)   #équivalent à rotate(TAU/14, RIGHT + UP)
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #plus petite après la projection oblique
        win.play(Wait(1.6))   #attendre 1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le triangle jaune joue `pose_at_angle()` — une rotation de 25,7° autour de l’axe diagonal `RIGHT + UP`, qui bascule l’objet et se traduit sur un canevas 2D par un écrasement oblique ; la console affiche une largeur qui passe de 2,08 à 1,98. Le triangle gris à droite reste tel quel pour comparaison, et la différence entre les deux contours à l’écran correspond exactement à cet angle.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> Remarque : le nom est un peu trompeur — il ne « rend bien que sous un point de vue 3D ». Sur un canevas 2D, il ne fait qu’écraser l’objet obliquement ; son véritable objectif est de donner un angle par défaut aux objets 3D tels que les cubes et les sphères. L’axe est `RIGHT + UP` (la diagonale en haut à droite) et l’angle est fixé à `TAU / 14` ; pour changer l’angle, utilisez directement `rotate`.

### apply_function / apply_matrix / apply_complex_function (et les deux variantes de position)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | callable | — | une application point à point `f(point) -> point` (`apply_matrix` prend une matrice ; `apply_complex_function` traite `(x, y)` comme un nombre complexe) |
| `about_point` | point ou `None` (mot-clé) | `None` | point de référence de la transformation ; s’il est omis, il vaut **l’origine** par défaut. Dans ManimCE 0.21 standard, `VMobject.apply_function` / `apply_complex_function` **l’ignorent silencieusement** (bug amont) ; dans un processus RTM, il **est pris en compte** (la copie embarquée le transmet, avec un correctif d’exécution dans `homotopy.py` — voir la remarque). Les exemples déforment tous autour de l’origine afin de se comparer image par image avec CE non corrigé |
| `about_edge` | vecteur ou `None` (mot-clé) | `None` | bord de référence de la transformation |

> **Renvoie** : `self`. Les trois premières agissent sur **chaque sommet** (une véritable déformation) ; les deux dernières déplacent seulement les **centres** (`apply_function_to_position` déplace le centre du mobject lui-même, `apply_function_to_submobject_positions` déplace le centre de chaque sous-objet) et ne changent pas la forme.

#### Exemple : cinq transformations point par point / de position

Trois cercles démontrent, tour à tour, un cisaillement point par point (`apply_function`), un cisaillement matriciel (`apply_matrix`) et une application complexe (`apply_complex_function`) — **tous déforment autour de l’origine** puis sont déplacés ; les deux points du bas démontrent les deux variantes de position qui ne déplacent que le centre.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #premier cercle : déformer d’abord à l’origine
        self.add(c1)   #ajouter à la scène
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=1.2)   #application point par point : y monte avec x = un cisaillement
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.9)   #après déformation, le déplacer en haut à gauche
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #deuxième cercle : également à l’origine d’abord
        self.add(c2)   #ajouter à la scène
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=1.2)   #transformation linéaire : cisaillement
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.9)   #après déformation, le déplacer en haut au centre
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #troisième cercle : également à l’origine d’abord
        self.add(c3)   #ajouter à la scène
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=1.2)   #application complexe : le cercle devient une forme de haricot
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.9)   #après déformation, le déplacer en haut à droite
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #un point dont seul le centre se déplace
        self.add(d1)   #ajouter à la scène
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=1.0)   #déplacer uniquement son propre centre
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #deux sous-objets
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #ajouter à la scène
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=1.0)   #décaler le centre de chaque sous-objet de sa propre quantité
        win.play(Wait(1.6))   #attendre 1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : les trois cercles **se déforment d’abord à l’origine, puis sont déplacés** — l’`apply_function` du cercle bleu élève l’ordonnée y de chaque point de sa valeur x (le cercle se décale en cisaillement), l’`apply_matrix` du cercle rouge cisaille avec une matrice 3×3 (le même décalage, écrit plus mathématiquement), et l’`apply_complex_function` du cercle vert traite `(x, y)` comme un nombre complexe et applique l’application `0.5·e^{z}` (le cercle devient une forme de haricot) ; chacun est ensuite placé en haut à gauche / en haut au centre / en haut à droite par un seul `move_to`. Dans la rangée du bas, l’`apply_function_to_position` du point jaune ne translate que son propre centre (un point n’a pas de forme à déformer), et la paire de points sarcelle utilise `apply_function_to_submobject_positions` pour déplacer le centre de chaque sous-objet de 0,8 vers le haut tout en conservant l’espacement.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> Remarque : **bug amont dans ManimCE 0.21 standard ; corrigé côté RTM**.
>
> L’implémentation de `VMobject.apply_function` abandonne `about_point` / `about_edge` (elle appelle seulement `super.apply_function(function)` en interne), donc **dans CE standard**, `apply_function` et `apply_complex_function` sur des objets vectoriels tels que `Circle` / `Square` / `Text` **ne prennent pas effet même si vous passez `about_point`** — ils utilisent toujours l’origine (dans les tests, l’objet est complètement éjecté) ; `apply_matrix` et `apply_points_function_about_point` ne sont pas affectés et respectent normalement le point de référence.
>
> **Dans un processus RTM, ce n’est pas le cas** : la copie embarquée `real_time_manim/manim/mobject/types/vectorized_mobject.py` transmet déjà le point de référence à `super`, et le correctif d’exécution idempotent dans `animations/homotopy.py` corrige aussi le cas où **un manim externe a été importé en premier**, donc sous RTM `apply_function(about_point=)` est pris en compte. Les exemples conservent le contournement « **déplacer l’objet à l’origine, puis le déformer** » uniquement pour se comparer image par image avec CE non corrigé.
>
> Les deux fonctions de « position » changent le centre **instantanément** ; vous n’obtenez une transition qu’en combinaison avec `.animate`. Elles ne changent pas la forme — pour changer la forme, utilisez les trois premières.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | callable | — | une fonction qui traite un **tableau de points** en bloc : `f(points) -> points`, où `points` a pour forme `(N, 3)` |
| `about_point` | point ou `None` | `None` | point de référence de la transformation |
| `about_edge` | vecteur ou `None` | `None` | bord de référence de la transformation |

> **Renvoie** : `self`. En interne, elle procède en trois étapes — « translater vers le point de référence → appliquer `func` → translater en retour » — et constitue la **base commune** de presque toutes les transformations géométriques telles que `scale` / `rotate` / `stretch`. Au quotidien, `scale` / `rotate` suffisent ; ne la touchez directement que lorsque vous devez modifier tout un bloc de points d’un coup.

#### Exemple : traiter un tableau de points en bloc

Une ligne horizontale multiplie d’abord son tableau de points par 1,6 autour de son propre centre (mise à l’échelle de l’ensemble), puis translate l’ensemble de 1,4 vers le bas.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #un segment horizontal
        ln.shift(UP * 1.5)
        self.add(ln)   #ajouter à la scène
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=1.2)   #traiter les points en bloc : mise à l’échelle de 1.6 autour du centre
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=1.2)   #translation en bloc : décaler l’ensemble vers le bas
        win.play(Wait(1.6))   #attendre 1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : une ligne horizontale appelle d’abord `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` — en multipliant le **tableau de points entier** (forme `(N, 3)`) par 1,6 ; comme le point de référence est le centre de la ligne elle-même, l’effet est une mise à l’échelle proportionnelle autour de ce centre. Le second appel passe `lambda pts: pts + [0, -1.4, 0]` pour décaler tout le bloc de points de 1,4 vers le bas (la translation est insensible au point de référence). `func` reçoit le tableau entier d’un coup, calculant tous les points en une seule passe — plus rapide qu’une boucle point par point sur `f(point)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> Remarque : `func` prend et renvoie un tableau `(N, 3)` et **doit renvoyer la même forme** ; changer le nombre de points perturbe le rendu. Sa différence avec `apply_function` est « tout le bloc de points d’un coup » vs « un rappel par point » — la première est plus fluide pour la mise à l’échelle/translation d’un objet entier, la seconde pour calculer à partir de la position de chaque point. Pour une « transformation personnalisée », préférez d’abord les méthodes toutes prêtes `scale` / `stretch`.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `count` | `int` | — | nombre de fois où la séquence de sommets est répétée (`repeat` uniquement) |

> **Renvoie** : `self`. `repeat(n)` copie la séquence de sommets n fois telle quelle — **l’apparence est inchangée** tandis que le nombre de points double, ce qui peut rendre certaines animations de transition plus fluides ; `reverse_points()` échange le début et la fin du chemin (en général l’apparence reste elle aussi inchangée, mais `get_start` / `point_from_proportion` s’inversent tous). Les deux agissent sur tout l’arbre de la famille.

#### Exemple : `reverse_points` inverse la direction, `repeat` double le nombre de points

Un arc ouvert : un point rouge marque le point à 25 % du chemin, et après `reverse_points()` il saute à l’autre extrémité de l’arc, la direction s’inversant ; puis `repeat(2)` fait passer le nombre de points de 32 à 64.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Circle, Triangle, Line, Dot, Arc, VGroup, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, GREY, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, TAU, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #un arc ouvert : début et fin clairement distincts
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #un marqueur à 25 % du chemin
        self.add(arc, mark)   #ajouter à la scène
        arc.reverse_points()   #inverser la direction du chemin : début et fin s’échangent (l’apparence de l’arc est inchangée)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=1.0)   #le point à 25 % saute à l’autre extrémité avec la direction
        print("points before repeat =", len(arc.points))   #le nombre de points après l’inversion
        arc.repeat(2)   #répéter la séquence de sommets deux fois : l’apparence est inchangée
        print("points after repeat =", len(arc.points))   #doublé
        win.play(Wait(1.6))   #attendre 1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : sur un arc jaune de 252°, le point rouge marque la position « à 25 % depuis le début » (en haut à droite de l’arc). `reverse_points()` échange le début et la fin du chemin — la forme de l’arc ne change pas du tout, mais « 25 % » se compte désormais depuis le **nouveau début** (l’ancienne fin), donc le point rouge saute en bas à gauche de l’arc : preuve visuelle du changement de direction. Ensuite `repeat(2)` recolle la séquence de sommets telle quelle, l’arc reste identique, et la console affiche le nombre de points passant de 32 à 64.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> Remarque : `repeat` / `reverse_points` modifient la **séquence de points**, pas l’apparence ; ne vous attendez donc pas à ce que l’image change (les exemples le vérifient en affichant le nombre de points et la position du point). Après une inversion, `get_start()` / `get_end()` s’échangent, et `point_from_proportion` / `proportion_from_point`, qui dépendent de la direction du chemin, calculent tous selon la nouvelle direction ; après `repeat`, la signification de la proportion passée à `point_from_proportion` change aussi (le chemin est désormais doublé), alors n’oubliez pas de ne plus utiliser les anciennes proportions comme ancres.

---

Voir aussi : [Mise à l’échelle, rotation et étirement](04-Mise-à-l-échelle-rotation-et-étirement.md) | [Mesure](03-Mesure-lire-les-tailles-et-les-positions.md)