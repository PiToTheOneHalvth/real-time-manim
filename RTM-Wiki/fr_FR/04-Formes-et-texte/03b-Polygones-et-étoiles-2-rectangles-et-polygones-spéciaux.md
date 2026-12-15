# Polygones et étoiles (2) : rectangles et polygones spéciaux

Suite de [Polygones et étoiles (1)](03-Polygones-et-étoiles-1-la-famille-Polygram.md) : la famille des rectangles, les coins arrondis, les découpes et les enveloppes convexes. Chaque exemple modifie une fois chacun des **paramètres renseignables** de la fonction, enchaînés dans une seule vidéo pour comparaison.

## Paramètres

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | couleur. **Accepte** n'importe quelle couleur (`BLUE`, `"#33AADD"`, (r,g,b)) ; le premier rectangle de l'exemple la modifie |
| `height` | `float` | `2.0` | hauteur. **Accepte** tout nombre positif ; le deuxième rectangle de l'exemple utilise `height=1.6` |
| `width` | `float` | `4.0` | largeur. **Accepte** tout nombre positif ; le deuxième rectangle de l'exemple utilise `width=2.4` |
| `grid_xstep` | `float \| None` | `None` | **ne pas modifier** : le renseigner accroche un groupe de sous-objets de lignes de grille à l'intérieur du rectangle (`submobjects` gagne une couche, et ensuite `set_color` / `MoveToTarget` / `Create` se comportent tous différemment d'un rectangle pur). Une façon plus contrôlable d'obtenir un « rectangle avec une grille » est `VGroup(rectangle, hand-drawn lines)` ; le troisième rectangle de l'exemple le renseigne uniquement pour démontrer l'effet |
| `grid_ystep` | `float \| None` | `None` | **ne pas modifier** : idem ci-dessus |
| `mark_paths_closed` | `bool` | `True` | **ne pas modifier** : indicateur de chemin fermé ; le modifier affecte le test de remplissage |
| `close_new_points` | `bool` | `True` | **ne pas modifier** : indique si les nouveaux points se ferment automatiquement |

#### Exemple : modification de la couleur / de la largeur et de la hauteur / ajout d'une grille interne

Trois rectangles côte à côte : le 4×2 par défaut, des `width` / `height` explicites, et une grille interne avec `grid_xstep` / `grid_ystep`. Les valeurs des paramètres sont imprimées sur chaque légende.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— 4x2 par défaut ——
        r1 = Rectangle(color=BLUE)   # le paramètre color : WHITE par défaut
        r1.move_to([-4.4, 1.4, 0])   # width=4.0 / height=2.0 par défaut
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=1.2)   # dessiner le rectangle par défaut + légende

        # —— width / height donnés explicitement ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # les paramètres « width / height »
        r2.move_to([0, 1.4, 0])   # étroit et court
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=1.2)   # dessiner la taille personnalisée + légende

        # —— grid_xstep / grid_ystep : dessiner une grille à l'intérieur du rectangle ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # les paramètres « grid_xstep / grid_ystep »
        r3.move_to([4.4, 1.4, 0])   # l'intérieur est découpé en petites cellules
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=1.2)   # dessiner le rectangle quadrillé + légende
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : Square —— side_length est lisible et modifiable ============
```

Ce que fait ce code : les trois rectangles sont dessinés avec `Create`, chacun avec une ligne de légende indiquant ses valeurs de paramètres. Le premier n'utilise que `color` (la taille prend le 4×2 par défaut) ; le deuxième modifie explicitement `width` / `height` à 2,4/1,6, ce qui montre d'un coup d'œil que « la largeur et la hauteur sont exactement ces deux nombres » ; le troisième fournit à la fois `grid_xstep=0.8` et `grid_ystep=0.6`, de sorte que le rectangle gagne une couche supplémentaire de sous-objets de grille à l'intérieur (c'est aussi pourquoi le tableau dit de ne pas les modifier). `mark_paths_closed` / `close_new_points` restent à leurs valeurs par défaut.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> Remarque : `width` / `height` ne sont que la taille au moment de la construction ; pour modifier ensuite la taille, utilisez `scale()` / `stretch()` ; seul `grid_*step` accroche des sous-objets à l'intérieur du rectangle, et `get_vertices()`, `Create` et `set_color` agissent tous aussi sur ces lignes de grille.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | longueur du côté. Tout nombre positif peut être passé à la construction ; **c'est aussi un attribut lisible et modifiable** — écrire `sq.side_length = 2.6` après la construction redimensionne la forme à la nouvelle longueur de côté sur place (via `scale()`, sans reconstruire l'objet). L'exemple démontre les deux |

#### Exemple : passer `side_length` à la construction / modifier `side_length` ensuite

L'un utilise la valeur par défaut 2,0, un autre reçoit 1,2 à la construction, et le troisième écrit directement `side_length = 2.6` après son dessin.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # side_length=2.0 par défaut
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=1.2)   # dessiner le carré par défaut + légende

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # le paramètre « side_length »
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=1.2)   # dessiner le petit carré + légende

        # —— side_length est un attribut lisible et modifiable : l'assigner modifie la forme sur place ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=1.2)   # dessiner d'abord à la taille par défaut
        sq3.side_length = 2.6   # 2.0 par défaut ; l'assignation modifie immédiatement la forme (sans reconstruction)
        win.play(Wait(1.6))   # maintenir après l'assignation pour que le changement soit visible
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : RoundedRectangle —— rayon des coins (unique / quatre différents) ==
```

Ce que fait ce code : les deux premiers carrés ne diffèrent que par `side_length` (la valeur par défaut 2,0 et 1,2), et côte à côte, on voit que la longueur du côté est exactement ce nombre unique. Le troisième est d'abord dessiné à la taille par défaut, puis après le dessin, `sq3.side_length = 2.6` est écrit — dans la vidéo, il grandit sur place, car le setter effectue en interne `scale()` de `value / current side length`. Ainsi, les deux voies, « la donner à la construction » et « la modifier ensuite », sont clairement visibles dans une seule vidéo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> Remarque : `side_length` lit la **distance réelle entre deux points voisins**, qui reste correcte après une rotation 3D ; l'écrire équivaut à `scale(new value / old value)`, donc le remplissage et la largeur de contour sont aussi mis à l'échelle proportionnellement.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | rayon des coins. **Accepte** un nombre unique (les quatre coins ont le même rayon) ou une liste de longueur 4 (dans l'ordre haut-gauche → haut-droit → bas-droit → bas-gauche, un par coin) ; l'exemple démontre les deux |
| `width` / `height` | `float` | `4.0` / `2.0` | hérités de `Rectangle` ; l'exemple donne explicitement 3,4×1,6 |

#### Exemple : un rayon unique / un rayon différent par coin

En haut, `corner_radius=0.5` (les quatre coins identiques), en bas, `corner_radius=[0.05, 0.35, 0.65, 1.0]` (de plus en plus arrondi du haut-gauche au bas-gauche).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # le paramètre « corner_radius=0.5 »
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=1.2)   # les quatre coins ont le même rayon + légende

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # le paramètre « corner_radius=[quatre valeurs] »
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=1.2)   # un rayon différent à chaque coin + légende
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : Cutout —— percer des trous dans une forme principale ==============
```

Ce que fait ce code : deux rectangles arrondis de mêmes dimensions 3,4×1,6, dont la seule différence est la façon d'écrire `corner_radius`. En haut, une seule valeur 0,5 est donnée, donc les quatre coins sont arrondis avec le même rayon ; en bas, une liste de quatre éléments est donnée et les coins vont de 0,05 à 1,0, de plus en plus arrondis, ce qui montre d'un coup d'œil que l'ordre de la liste est haut-gauche → haut-droit → bas-droit → bas-gauche.

Les coins arrondis sont de vrais arcs (construits par tessellation de Bézier, pas des chanfreins) ; l'écriture `Rectangle(..., corner_radius=0.3)` est également convertie en cette classe.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> Remarque : lorsque le rayon est supérieur à la moitié de la largeur / à la moitié de la hauteur, les arcs de deux coins voisins empiètent l'un sur l'autre et la forme dégénère en « capsule » ; pour bien voir la différence entre les quatre coins, agrandissez `width` / `height` et réessayez.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | requis | la forme principale. **Accepte** n'importe quel `VMobject` ; l'exemple passe un rectangle rempli |
| `*mobjects` | `VMobject...` | requis | les formes à découper ; **accepte** n'importe quel nombre d'entre elles ; l'exemple découpe un trou rond + un trou triangulaire |

#### Exemple : un trou rond + un trou triangulaire

Le rectangle principal est d'abord dessiné, puis remplacé par `Cutout(main, Circle, Triangle)` — chacune des trois formes conserve sa propre couleur / son propre contour (les trous ne reçoivent qu'un contour).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # la forme principale (avec remplissage)
        # les paramètres « main_shape / *mobjects » : chaque forme qui suit est découpée dans la forme principale
        hole1 = Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0])   #circle to cut out
        hole2 = Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0])   # cut a round hole
        cut = Cutout(main, hole1.copy(), hole2.copy())   # and cut a triangular hole
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=1.0)   #draw the main shape first
        win.play(FadeIn(hole1), FadeIn(hole2), run_time=1.0)   #then show the two outlines to cut out
        win.play(FadeOut(hole1), FadeOut(hole2), FadeIn(cut),   #the subtraction moment: outlines vanish, holes remain
                 FadeIn(cap), run_time=1.5)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : ConvexHull —— l'enveloppe convexe d'une famille de points =======
```

Ce que fait ce code : le rectangle principal rempli est d'abord dessiné, puis la deuxième étape `Create(cut)` remplace par `Cutout(main, circle, triangle)` — `main_shape` est la forme principale, et chaque forme qui suit est fusionnée dans le même remplissage comme un **sous-chemin inversé**. Dans la vidéo, on voit qu'après le remplacement, l'intérieur du rectangle gagne deux ensembles de contours, pour le cercle et le triangle ; le nombre de `*mobjects` est illimité, et l'exemple en donne deux.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> Remarque : le fait qu'un trou soit « évidé » est décidé uniquement par la règle de remplissage, et non par « l'endroit où la forme est placée » — lorsque les formes des trous ne reçoivent qu'un contour (`fill_opacity=0`), le remplissage de la forme principale recouvre l'intérieur des trous et tout ressemble à « un cercle a été dessiné » ; pour que les trous montrent réellement l'arrière-plan, activez aussi `fill_opacity` des trous, ou basculez l'ensemble vers `Difference` (voir [Opérations booléennes](05-Opérations-booléennes.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*points` | `array-like...` | requis | l'ensemble de points d'entrée. **Accepte** n'importe quel nombre de points (listes, tableaux et `Dot`s peuvent tous être mélangés) ; l'ordre des points n'a pas d'importance, et les points intérieurs sont éliminés |
| `tolerance` | `float` | `1e-05` | **ne pas modifier** : la tolérance du test de colinéarité ; l'augmenter peut traiter des points presque colinéaires comme une seule arête |

#### Exemple : l'enveloppe convexe de sept points dispersés

D'abord, les sept points sont dessinés comme des points jaunes, puis le polygone convexe minimal issu de `ConvexHull(*pts)` (vert, semi-transparent) est superposé.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # sept points irréguliers
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # dessiner d'abord les points
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # les paramètres « *points / tolerance »
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=1.0)   # les points dispersés
        win.play(FadeIn(hull), FadeIn(cap), run_time=1.5)   # l'enveloppe convexe + légende
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `pts` contient sept points dispersés irréguliers ; `FadeIn(dots)` dessine d'abord les points, puis `FadeIn(hull)` superpose `ConvexHull(*pts)` — le polygone vert englobe exactement tous les points : les cinq points extérieurs deviennent des sommets et les deux points du milieu sont ignorés à l'intérieur. L'ordre de l'ensemble de points n'a pas d'importance, et `tolerance` reste à sa valeur par défaut.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> Remarque : donnez au moins 3 points, moins dégénère en segment de droite / point ; `tolerance` est la tolérance de colinéarité, donc n'y touchez pas sauf si le nombre de points est énorme et que vous avez vérifié à la main.

---

Voir aussi : [Polygones et étoiles (1)](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Opérations booléennes](05-Opérations-booléennes.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)