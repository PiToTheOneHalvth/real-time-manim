# Positionnement (avancé)

Disposition, grilles, encadrement et réglage fin des coordonnées — des outils de placement plus efficaces en masse que `next_to`. Toutes les méthodes ci-dessous renvoient `self`.

## Paramètres

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `direction` | vector | — | direction vers le bord/coin, **ne doit pas nécessairement être un vecteur unitaire**. **Accepte** des directions de bord telles que `UP` / `LEFT` (accrochage à un bord) ou des directions diagonales telles que `UL` / `DR` (accrochage à un coin) |
| `buff` | `float` | `0.5` | marge. Le déplacement réel soustrait `buff * direction`, donc une direction non unitaire met la marge à l'échelle composante par composante |

> **Renvoie** : `self`. Aligne le point critique de sa propre `direction` sur `sign(direction) × (frame_x_radius, frame_y_radius)` — `to_edge` / `to_corner` (voir [02-Positionnement](02-Positionnement.md)) sont deux enveloppes autour de cette méthode.

#### Exemple : `align_on_border` accrochant à un bord et à un coin

Le carré rouge s'accroche au bord supérieur et le carré bleu au coin inférieur droit, tous deux avec une marge de 0,4.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        a = Square(color=RED, side_length=0.9)   # le carré sur le bord supérieur
        b = Square(color=BLUE, side_length=0.9)   # le carré au coin inférieur droit
        a.align_on_border(UP, buff=0.4)   # le point critique s'accroche au bord supérieur, marge 0,4
        b.align_on_border(DR, buff=0.4)   # le point critique s'accroche au coin inférieur droit
        self.add(a, b)   # les ajouter à la scène
        win.play(FadeIn(a), FadeIn(b), run_time=1.2)   # faire apparaître les deux carrés en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux carrés de même taille s'accrochent chacun à leur propre emplacement — le `direction=UP` du carré rouge déplace le milieu de son bord supérieur à 0,4 à l'intérieur du bord supérieur de l'image ; le `direction=DR` du carré bleu accroche son coin inférieur droit à la limite dans la direction inférieure droite. C'est exactement ce que font `to_edge` / `to_corner` en dessous, sauf qu'ici la direction est donnée en une seule fois au lieu d'être répartie entre deux méthodes.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> Remarque : le détail d'implémentation `buff * direction` fait qu'un vecteur non unitaire (comme `UP * 2`) double la marge ; si vous n'utilisez le vecteur de direction que pour son signe, pensez à le normaliser. À l'usage courant, passer directement par `to_edge` / `to_corner` pose moins de problèmes.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | coordonnée cible (valeur absolue, pas un delta) |
| `dim` | `int` | — | **uniquement** `0`=x, `1`=y, `2`=z (`set_coord` uniquement) |
| `direction` | vector | `ORIGIN` | quel point critique vise cette coordonnée : le centre par défaut ; `LEFT` signifie « définir le x du bord gauche à cette valeur » |

> **Renvoie** : `self`. `set_x` / `set_y` / `set_z` sont des `set_coord` avec un `dim` fixé. Un seul axe change et l'autre reste en place ; pratique avec `get_x` lors de l'écriture d'updaters.

#### Exemple : définir les coordonnées axe par axe avec `set_x` / `set_y` / `set_coord`

En trois étapes, le carré règle x à -3, y à 1,5, puis utilise `set_coord` pour régler x à 2,5 ; enfin, `direction=LEFT` ne prend en compte que le bord gauche, et le changement de z est affiché dans la console.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # carré bleu
        self.add(sq)   # l'ajouter à la scène
        win.play(sq.animate.set_x(-3.0), run_time=1.0)   # set_x : x réglé à -3, y inchangé
        win.play(sq.animate.set_y(1.5), run_time=1.0)   # set_y : y réglé à 1,5, x inchangé
        win.play(sq.animate.set_coord(2.5, 0), run_time=1.0)   # set_coord : dim=0, c'est-à-dire x réglé à 2,5
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT : régler le x du bord gauche à 0 (le centre s'arrête à 0,6)
        sq.set_z(0.5)   # set_z : changer la coordonnée z, invisible dans une image 2D
        print("get_z =", sq.get_z())   # vérifier que z est bien devenu 0,5
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les coordonnées d'un carré bleu sont « définies » en trois étapes — `set_x(-3)` ne déplace que x, `set_y(1.5)` ne déplace que y, `set_coord(2.5, 0)` équivaut à `set_x(2.5)` ; ensuite, `set_x(0.0, direction=LEFT)` le modifie pour viser le x du **bord gauche** à 0, si bien que le centre du carré s'arrête à 0,6 au lieu de 0. Enfin, `set_z(0.5)` change l'axe z — invisible dans une image 2D, et la console affiche `get_z` pour vérifier que le changement a bien pris effet.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> Remarque : ce sont des **coordonnées absolues** (`set_x(2)` = x devient 2) ; ne les confondez pas avec le déplacement relatif de `shift`. `direction` permet de viser par bord/coin, pratique pour des dispositions comme « placer le bord gauche sur la ligne guide » ; sans argument, c'est le centre qui est utilisé.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `direction` | vector | `RIGHT` | direction de disposition. **Accepte** `RIGHT` (une ligne), `DOWN` (une colonne), etc. |
| `buff` | `float` | `0.25` | espace entre voisins |
| `center` | `bool` | `True` | s'il faut déplacer tout le groupe vers l'origine ensuite ; passez `False` pour conserver la position |
| `**kwargs` | `Any` | — | transmis à chaque `next_to` (par ex. `aligned_edge=`) |

> **Renvoie** : `self`. Chaque enfant est placé `next_to` le précédent, l'un après l'autre ; le premier choix pour une disposition en masse.

#### Exemple : `arrange` en ligne et en colonne, et `center`

Trois carrés s'alignent d'abord en une ligne centrée, puis s'animent en une colonne (espacement 0,6), et enfin `center=False` les dispose de nouveau en ligne sur place.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # trois carrés
        row.arrange(RIGHT, buff=0.35)   # center=True par défaut : centrer l'ensemble
        self.add(row)   # l'ajouter à la scène
        win.play(FadeIn(row), run_time=1.0)   # faire apparaître la ligne en fondu
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=1.2)   # passer en colonne, espacement 0,6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=1.2)   # center=False : ne pas recentrer
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois carrés s'alignent d'abord en ligne avec les paramètres par défaut (`center=True`, la ligne se déplace au milieu de l'image) ; ensuite, `arrange(DOWN, buff=0.6)` est joué et les trois carrés se rapprochent les uns des autres en passant en colonne ; enfin, `arrange(RIGHT, buff=1.0, center=False)` les dispose de nouveau en ligne — notez qu'avec `center=False`, la ligne ne se recentre **pas** mais s'étale sur place, en restant là où se trouvait la colonne.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> Remarque : `arrange` dispose toujours à partir de l'ordre **actuel** des enfants — pour figer l'ordre, faites d'abord un `sort` ou disposez-les au moment de la construction (voir [11b-API-diverses](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md)). `**kwargs` est transmis au `next_to` de chaque paire adjacente, si bien que `aligned_edge=DOWN` et autres permettent d'aligner toute la ligne par le bord inférieur.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `rows` / `cols` | int or None | `None` | nombre de lignes / colonnes ; n'en donnez qu'un et l'autre est rempli automatiquement, n'en donnez aucun et une disposition quasi carrée est déduite ; lève `ValueError` lorsque `rows*cols` ne peut pas contenir tous les éléments |
| `buff` | `float` or `(row, col)` tuple | `0.25` | espacement des cellules ; la forme tuple permet de préciser séparément l'espacement des lignes et des colonnes |
| `cell_alignment` | vector | `ORIGIN` | alignement d'un élément à l'intérieur de sa cellule |
| `row_alignments` | `str` or `None` | `None` | alignement par ligne : `"u"` haut / `"c"` centre / `"d"` bas |
| `col_alignments` | `str` or `None` | `None` | alignement par colonne : `"l"` gauche / `"c"` centre / `"r"` droite |
| `row_heights` | iterable or `None` | `None` | hauteur par ligne ; `None` utilise l'élément le plus haut de cette ligne |
| `col_widths` | iterable or `None` | `None` | largeur par colonne ; `None` utilise l'élément le plus large de cette colonne |
| `flow_order` | `str` | `"rd"` | ordre de remplissage. **Accepte** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=droite, l=gauche, d=bas, u=haut) |

> **Renvoie** : `self`. Les enfants sont placés dans les cellules de la grille un par un en suivant l'« ordre de remplissage » ; l'ordre des couleurs est l'ordre de remplissage.

#### Exemple : `arrange_in_grid`, grilles et `flow_order`

Six carrés de couleurs différentes s'organisent d'abord en 2×3 (espacement des lignes 0,4, espacement des colonnes 0,8), puis s'animent en 3×2 rempli par colonne — la place de chaque couleur est l'effet de `flow_order`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # six couleurs = l'ordre de remplissage
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # six carrés
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 lignes 3 colonnes, espacement des lignes 0,4, espacement des colonnes 0,8
        self.add(cells)   # les ajouter à la scène
        win.play(FadeIn(cells), run_time=1.2)   # faire apparaître la grille en fondu : rouge, orange, jaune dans la première ligne
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=1.3)   # 3 lignes 2 colonnes, remplissage par colonne
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : six carrés colorés entrent dans le groupe dans l'ordre « rouge, orange, jaune, vert, bleu, violet » ; le premier `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` remplit ligne par ligne avec le `flow_order="rd"` par défaut — rouge, orange, jaune dans la première ligne ; le second s'anime vers `rows=3, cols=2, flow_order="dr"`, colonne par colonne et vers le bas, donc rouge et vert forment une colonne, orange et bleu une autre, jaune et violet une autre. Pour vérifier l'ordre de remplissage, observer où atterrit chaque couleur est le plus clair.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> Remarque :
>
> - `rows*cols` doit pouvoir contenir tous les enfants, sinon cela lève immédiatement `ValueError`.
> - Lorsque les éléments diffèrent en taille, ajustez avec `row_heights` / `col_widths` ou `cell_alignment`, sinon les cellules sont dimensionnées par l'élément le plus grand.
> - Lorsque `buff` est un tuple, il s'agit de « (espacement des lignes, espacement des colonnes) » ; ne le confondez pas avec `(col, row)`.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | la cible à encadrer / à prendre comme référence |
| `dim_to_match` | `int` | `0` | dimension à faire correspondre : `0` largeur, `1` hauteur, `2` profondeur |
| `stretch` | `bool` | `False` | `False` met à l'échelle uniformément pour correspondre ; `True` étire indépendamment la largeur et la hauteur (déforme) |
| `buff` | `float` | `0.25` | marge d'encadrement (`surround` uniquement) |

> **Renvoie** : `self`. `surround` fait que self encadre la cible (même centre, dimensionné sur la cible plus la marge selon `dim_to_match`) ; `replace` fait que self a la même taille et le même centre que la cible (souvent utilisé comme panneau de fond).

#### Exemple : `surround` d'un cadre et `replace` d'un panneau de fond

Un texte est d'abord encadré par un cadre rouge avec `surround`, puis un carré bleu est étiré par `replace` pour devenir un fond translucide de même taille.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        txt = Text("target", font_size=36, color=YELLOW)   # le texte à encadrer
        self.add(txt)   # l'ajouter à la scène
        frame = Rectangle(color=RED)   # un rectangle vide
        frame.surround(txt, buff=0.25)   # surround : encadrer le texte par la largeur, marge 0,25
        self.add(frame)   # l'ajouter à la scène
        win.play(FadeIn(frame), run_time=1.0)   # faire apparaître le cadre en fondu
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # un petit carré
        panel.replace(txt, stretch=True)   # replace : même centre, largeur et hauteur étirées indépendamment pour correspondre au texte
        self.add(panel)   # l'ajouter à la scène
        win.play(FadeIn(panel), run_time=1.0)   # faire apparaître le fond en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : après l'apparition du texte jaune `target` à l'écran, un rectangle rouge vide `surround(txt, buff=0.25)` devient un cadre entourant le texte (correspondance par la largeur, mise à l'échelle uniforme par défaut) ; ensuite, un petit carré bleu `replace(txt, stretch=True)` voit sa largeur et sa hauteur étirées **séparément** pour correspondre à la boîte englobante du texte, les centres coïncidant, et devient un fond translucide derrière le texte. Les deux méthodes « prennent autrui comme règle pour se mesurer ».

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> Remarque :
>
> - Avec `stretch=False` (valeur par défaut), la mise à l'échelle est uniforme, donc encadrer (`surround`) un texte large et plat donne une boîte bien plus haute que le texte ; pour un ajustement serré, utilisez `stretch=True` (la boîte est déformée) ou ajustez avec `dim_to_match=0` plus `buff`.
> - `replace` n'a pas de `buff` ; pour un panneau de fond un peu plus grand, faites d'abord `replace` puis `stretch_to_fit_width(width + 2*buff)`.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start` | point | — | coordonnée de départ cible |
| `end` | point | — | coordonnée d'arrivée cible |

> **Renvoie** : `self`. En interne, elle effectue un trio « mise à l'échelle selon la longueur + rotation selon l'angle inclus + translation » pour fixer **exactement** son début et sa fin sur les deux points. Pour un chemin fermé (début=fin, comme `Circle`), elle se contente de translater vers `start` et émet un avertissement — il n'y a pas de direction à faire correspondre.

#### Exemple : fixer les deux extrémités avec `put_start_and_end_on`

Les deux extrémités d'une ligne horizontale sont fixées exactement sur deux points rouges (mise à l'échelle + rotation + translation en un seul appel).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # au départ : une ligne horizontale de longueur 4
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # départ cible
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # arrivée cible
        self.add(line, p1, p2)   # les ajouter à la scène
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=1.3)   # mise à l'échelle + rotation + translation pour fixer les deux extrémités sur les deux points
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : une ligne bleue horizontale de longueur 4, avec deux points rouges marquant le départ et l'arrivée cibles. `put_start_and_end_on(p1, p2)` fait trois choses en un seul appel : mise à l'échelle uniforme selon « longueur cible / longueur actuelle », rotation autour du début vers la direction cible, puis translation pour que le début arrive sur p1 — à la fin de l'animation, les deux extrémités de la ligne se trouvent exactement sur les deux points rouges.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> Remarque : l'ordre est « mise à l'échelle autour du début → rotation autour du début → translation », ce qui est le plus efficace pour les objets **de type chemin** (`Line`, `Arrow`, `Arc`) ; un chemin fermé comme `Circle` a `get_start()==get_end()`, donc elle ne fait que translater et affiche l'avertissement `put_start_and_end_on has been called on a closed loop` ; pour redimensionner un cercle, utilisez `scale` / `surround`.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | transmis au `to_edge` interne (par ex. `buff=`) ; `is_off_screen` ne prend aucun argument |

> **Renvoie** : `shift_onto_screen` renvoie `self`, `is_off_screen` renvoie `bool`. La première ne ramène que les bords **hors image** (les côtés déjà visibles ne sont pas touchés) ; la seconde vaut `True` uniquement lorsque l'objet est **entièrement** hors image — la moindre partie visible compte comme `False`.

#### Exemple : le ramener à l'écran et vérifier

Le carré est d'abord déplacé loin hors image (`is_off_screen=True`), `shift_onto_screen` le ramène à l'intérieur du bord gauche, et le résultat de la vérification est de nouveau affiché.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=RED, side_length=1.2)   # carré rouge
        sq.shift(LEFT * 12)   # le déplacer loin hors image
        print("is_off_screen =", sq.is_off_screen())   # True : entièrement hors image
        self.add(sq)   # l'ajouter à la scène
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=1.3)   # le ramener à l'écran, marge 0,5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le carré rouge est d'abord projeté hors image par `shift(LEFT * 12)` (à ce moment, `is_off_screen = True` est affiché et rien n'est visible à l'écran) ; jouer `shift_onto_screen(buff=0.5)` le fait glisser de nouveau à l'écran — cette méthode ne déplace que les bords hors limites, donc le carré s'arrête avec une marge de 0,5 par rapport au bord gauche au lieu de sauter au milieu ; une fois ramené, `is_off_screen = False` est de nouveau affiché.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> Remarque :
>
> - `shift_onto_screen` ne garantit pas d'être « centré » ou « entièrement visible » — elle ramène bord par bord **via les milieux des bords**, donc un objet surdimensionné peut encore avoir ses quatre côtés hors image après avoir été ramené.
> - `is_off_screen` repose de même sur les quatre bords de la boîte englobante.
> - Elles se réfèrent elles aussi à l'image (`config`), et non au viseur de la caméra.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | multiplicateur d'espacement : `>1` écarte, `<1` resserre |
| `**kwargs` | `Any` | — | transmis au `scale` interne (par ex. `about_point=` définit le pivot de l'écartement) |

> **Renvoie** : `self`. L'implémentation est « mettre à l'échelle tout le groupe par `factor` + mettre à l'échelle chaque enfant par `1/factor` » : les **positions** des enfants sont agrandies tandis que leurs **tailles** s'annulent, de sorte que seul l'espacement change, pas la taille.

#### Exemple : `space_out_submobjects` pour écarter et resserrer

Trois carrés presque en contact sont d'abord écartés de 1,8× (taille inchangée), puis resserrés de 0,5×.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, Line, Dot, VGroup,
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, TEAL,
    UP, DOWN, LEFT, RIGHT, UL, DR, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # trois carrés
        g.arrange(RIGHT, buff=0.05)   # presque en contact
        self.add(g)   # l'ajouter à la scène
        win.play(g.animate.space_out_submobjects(1.8), run_time=1.2)   # factor>1 : seul l'espacement s'écarte, les carrés ne grandissent pas
        win.play(g.animate.space_out_submobjects(0.5), run_time=1.2)   # factor<1 : resserrer
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois carrés bleus côte à côte jouent d'abord `space_out_submobjects(1.8)` — avec le centre du groupe comme pivot, les **positions** des enfants sont mises à l'échelle 1,8× tandis que leurs **tailles** s'annulent exactement, donc les carrés s'écartent sans grandir ; ensuite, `factor=0.5` les resserre. Pour utiliser un coin comme pivot de l'écartement, passez `about_point=` et il est transmis au `scale` interne.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> Remarque : l'implémentation agrandit d'abord tout le groupe, puis remet chaque enfant à l'échelle inverse, si bien que la **disposition relative** entre les enfants est mise à l'échelle uniformément par `factor` — écarter une ligne agrandit aussi la direction des colonnes ; de plus, la mise à l'échelle propre de l'enfant ne s'annule que si les deux mises à l'échelle utilisent le même pivot, donc surveillez le résultat si vous ajoutez des arguments de mise à l'échelle autres que `about_point`.

---

Voir aussi : [Positionnement](02-Positionnement.md) · [Mise à l'échelle, rotation et étirement](04-Mise-à-l-échelle-rotation-et-étirement.md)