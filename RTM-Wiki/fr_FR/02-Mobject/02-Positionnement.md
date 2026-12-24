# Positionnement

Placez un objet où vous le souhaitez dans l’image : translation, alignement, accrochage à un bord, accrochage à un coin. Toutes les méthodes ci-dessous renvoient `self` et peuvent être enchaînées.

## Paramètres

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / tuple de coordonnées | — | vecteur(s) de déplacement. **Accepte** des combinaisons de constantes vectorielles telles que `RIGHT * 2`, `UP + LEFT` ; **en accepte plusieurs**, additionnés en interne en un seul déplacement |

> **Renvoie** : `self`. Agit sur lui-même et tous ses enfants (ce qui bouge réellement est l’ensemble des sommets de `family_members_with_points()`). C’est la méthode de placement la plus fondamentale ; `next_to` / `to_edge` et les autres finissent par s’appuyer dessus.

#### Exemple : `shift` avec un vecteur et avec plusieurs

Le carré se déplace d’abord vers la droite selon un vecteur, puis reçoit deux vecteurs d’un coup (additionnés en interne pour un déplacement de 4 vers la gauche et de 1,2 vers le haut), et enfin est translaté d’un cran instantanément sans `animate`.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # carré bleu
        self.add(sq)   # l’ajoute à la scène
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   # translation selon un vecteur : 2 vers la droite
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=1.2)   # plusieurs vecteurs : additionnés en interne, déplacement de 4 à gauche et 1,2 vers le haut
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # sans "animate", le déplacement est instantané : 2,4 vers le bas + 1,2 vers la droite
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un carré bleu glisse d’abord en douceur vers la droite selon `RIGHT * 2` ; ensuite, `shift(UP * 1.2, LEFT * 4.0)` transmet deux vecteurs d’un coup et les additionne en interne (équivalent à `LEFT * 4 + UP * 1.2`) avant de déplacer ; la dernière étape n’a pas de `.animate`, c’est une translation directe instantanée. Chaque étape repart de là où la précédente s’est arrêtée — `shift` est un mouvement relatif, donc les appels répétés s’accumulent.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> Remarque : `shift` est une quantité **relative** : `shift(RIGHT * 2)` signifie « 2 de plus vers la droite », et non « vers x=2 » ; pour des coordonnées absolues, utilisez `move_to` ou `set_x` / `set_y`. Plusieurs arguments vectoriels équivalent à un seul vecteur `a + b` ; choisissez la forme la plus lisible.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point_or_mobject` | coordonnées de point / `Mobject` | — | point cible. **Accepte** des coordonnées telles que `[2, 1, 0]`, `RIGHT * 2`, ou un autre objet (utilise son point critique) |
| `aligned_edge` | vecteur | `ORIGIN` | quel point critique **propre** s’aligne : `ORIGIN`=centre, `UR`=coin supérieur droit, `UP`=milieu du bord supérieur, … |
| `coor_mask` | vecteur | `[1, 1, 1]` | seuls les axes dont le masque vaut 1 prennent effet. **Accepte** des valeurs telles que `np.array([1, 0, 0])` (alignement sur x uniquement) |

> **Renvoie** : `self`. L’entrée générale pour « aligner sur quelque chose » : déplacer le point critique de self situé à `aligned_edge` vers le point cible, puis filtrer avec `coor_mask` les axes que vous ne voulez pas déplacer.

#### Exemple : trois façons d’aligner avec `move_to`

Le carré vise un point cible en haut à gauche : d’abord le centrage par défaut de centre à centre, puis l’alignement de son coin supérieur droit sur un point cible en haut à droite, et enfin `coor_mask` pour n’aligner que x pendant que y reste en place.

```python
import numpy as np
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        dot = Dot(color=YELLOW, radius=0.12)   # point cible
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # place le point cible en haut à gauche
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # le carré à déplacer
        self.add(dot, sq)   # ajoute les deux à la scène
        win.play(sq.animate.move_to(dot), run_time=1.2)   # centrage par défaut de centre à centre
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=1.2)   # aligne son propre coin supérieur droit sur le point cible
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=1.2)   # aligne x uniquement, y reste en place
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un petit point jaune est placé en haut à gauche de l’image comme cible, et le carré rouge se déplace en trois étapes. Le premier, `move_to(dot)`, n’ajoute rien, donc le **centre** du carré va au point cible ; le deuxième, `aligned_edge=UR`, aligne le **coin supérieur droit** du carré sur un point cible en haut à droite, de sorte que le carré se trouve en bas à gauche du point cible ; le troisième, `coor_mask=np.array([1, 0, 0])`, masque l’axe y, donc bien que le point cible soit plus bas, le carré ne se déplace que selon x et conserve sa hauteur.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> Remarque : `aligned_edge` utilise le point critique **propre** (`UR` = placer son propre coin supérieur droit sur la cible), et ce n’est que lorsqu’un `Mobject` est passé que le point critique de l’autre objet est utilisé. `coor_mask` est un masque multiplicateur par axe ; `[1, 0, 0]` signifie « x uniquement », pratique pour des effets du type « x suit, y reste en place ».

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / coordonnées de point | — | la référence. **Accepte** un autre objet ou un point |
| `direction` | vecteur | `RIGHT` | de quel côté de la référence se placer. **Accepte** `UP` / `DOWN` / `LEFT` / `RIGHT` et les directions diagonales |
| `buff` | `float` | `0.25` | l’écart entre les deux |
| `aligned_edge` | vecteur | `ORIGIN` | quel point critique propre utiliser pour l’accroche. Les points mis en correspondance sont « le point critique `aligned_edge+direction` de la référence » contre « le point critique `aligned_edge-direction` propre » — par exemple `aligned_edge=DOWN` + `direction=RIGHT` place son coin inférieur gauche contre le coin inférieur droit de la référence (bords inférieurs alignés) |
| `submobject_to_align` | `Mobject` ou `None` | `None` | désigne l’un de **ses propres** enfants avec lequel s’aligner ; le parent est translaté dans son ensemble |
| `index_of_submobject_to_align` | `int` ou `None` | `None` | s’aligner sur « son i-ème enfant » par index ; lorsque la référence est un `Mobject`, son i-ème enfant est **aussi** pris comme cible |
| `coor_mask` | vecteur | `[1, 1, 1]` | seuls les axes dont le masque vaut 1 prennent effet |

> **Renvoie** : `self`. La méthode la plus courante pour les étiquettes et la mise en page : en interne, elle calcule le déplacement comme « point critique de la référence - point critique propre + buff×direction » et le confie à `shift`.

#### Exemple : direction, écart et alignement avec `next_to`

Un carré bleu est au centre, et chaque côté illustre un type d’alignement : le voisin de droite reçoit `buff=0.3` (centré verticalement), le voisin du haut `direction=UP` (centré horizontalement), et un autre voisin de droite utilise `aligned_edge=DOWN` pour montrer l’alignement sur le bord inférieur. Le groupe de gauche utilise `submobject_to_align` pour s’accrocher par son deuxième enfant ; le bas illustre `index_of_submobject_to_align`, en prenant un enfant des deux côtés au même index.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # la référence
        self.add(box)   # l’ajoute à la scène
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff : centré verticalement à droite
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP : centré horizontalement au-dessus
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN : bords inférieurs alignés, pas de centrage vertical
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # deux petits carrés formant un groupe
        duo.arrange(DOWN, buff=0.2)   # les empile verticalement
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # s’accroche par son propre deuxième enfant
        self.add(right, up, low, duo)   # ajoute les quatre voisins à la scène
        win.play(FadeIn(right), FadeIn(up), run_time=1.0)   # fait apparaître les voisins de droite et du haut
        win.play(FadeIn(low), FadeIn(duo), run_time=1.0)   # fait apparaître celui aligné en bas et le groupe de gauche
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # groupe de référence : deux enfants
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # le place en bas
        self.add(ref)   # l’ajoute à la scène
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # marqueur en deux parties
        tag.arrange(RIGHT, buff=0.1)   # les aligne en ligne
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # self et la référence s’alignent tous deux sur leur 2e enfant
        self.add(tag)   # l’ajoute à la scène
        win.play(FadeIn(ref), FadeIn(tag), run_time=1.0)   # fait apparaître le groupe de référence et le marqueur
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un carré bleu est placé au centre comme référence, et les paramètres de `next_to` sont illustrés tout autour.

- Le carré rouge à droite ne reçoit que `direction` et `buff`, et est centré verticalement avec la référence.
- Le carré vert au-dessus a `direction=UP` et est centré horizontalement.
- Le carré orange s’accroche aussi à droite mais reçoit `aligned_edge=DOWN`, donc son **bord inférieur** est aligné avec la référence au lieu d’être centré verticalement.
- Le groupe de gauche de deux petits carrés utilise `submobject_to_align=duo[1]`, en s’accrochant par son **deuxième enfant**, et tout le groupe se décale à gauche avec lui.

Le groupe de référence en bas a deux enfants, et `index_of_submobject_to_align=1` fait que le groupe marqueur et la référence prennent tous deux leur 2e enfant pour la correspondance, de sorte que le marqueur jaune et blanc se place juste au-dessus de la moitié droite du groupe de référence.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> Remarque :
>
> - `aligned_edge` n’est pas aussi simple que « quel coin de self s’accroche » — les points réellement mis en correspondance sont `aligned_edge+direction` de la référence et `aligned_edge-direction` de self, donc la direction entre en jeu ; déroulez cette formule avant de l’écrire, sinon le résultat est faux.
> - `submobject_to_align` est prioritaire sur `index_of_submobject_to_align`.
> - `index_of_submobject_to_align` utilise le **même index** sur self et sur la référence, donc des nombres d’enfants différents choisissent facilement le mauvais emplacement.
> - `buff` est l’écart le long de `direction` ; lorsque la direction est diagonale, l’écart est aussi mesuré le long de la diagonale.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `edge` | vecteur | `LEFT` | **seuls** `UP` / `DOWN` / `LEFT` / `RIGHT` sont acceptés |
| `corner` | vecteur | `DL` | **seuls** `UL` / `UR` / `DL` / `DR` sont acceptés |
| `buff` | `float` | `0.5` | marge par rapport au bord/coin |

> **Renvoie** : `self`. `to_edge` ne modifie que la coordonnée de l’axe du bord, en laissant l’autre axe intact (en interne, c’est `align_on_border`, voir [02b-Positionnement-avancé](02b-Positionnement-avancé.md)).

#### Exemple : accrochage aux bords et aux coins avec `to_edge` / `to_corner`

Quatre petits carrés s’accrochent aux bords supérieur, inférieur et gauche ainsi qu’au coin supérieur droit ; celui qui s’accroche à gauche est d’abord remonté de 1,2, pour vérifier que sa coordonnée y n’est pas modifiée.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("to_edge / to_corner", font_size=26, color=YELLOW)
        title.to_corner(UL, buff=0.15)   # top-left title, clear of the top square and frame
        win.play(Write(title), run_time=1.0)
        frame = ScreenRectangle(height=6.8, color=GREY)   # un repère pour le bord de l’image
        self.add(frame)   # l’ajoute à la scène
        top = Square(color=RED, side_length=0.9)   # le carré sur le bord supérieur
        bottom = Square(color=BLUE, side_length=0.9)   # le carré sur le bord inférieur
        side = Square(color=GREEN, side_length=0.9)   # le carré sur le bord gauche
        corner = Square(color=YELLOW, side_length=0.9)   # le carré au coin supérieur droit
        top.to_edge(UP, buff=0.3)   # s’accroche au bord supérieur, marge 0,3
        bottom.to_edge(DOWN, buff=0.3)   # s’accroche au bord inférieur
        side.shift(UP * 1.2)   # le remonte un peu d’abord
        side.to_edge(LEFT, buff=0.3)   # s’accroche au bord gauche : la coordonnée y n’est pas affectée
        corner.to_corner(UR, buff=0.5)   # s’accroche au coin supérieur droit, marge 0,5
        l_top = Text("top: to_edge(UP, buff=0.3)", font_size=20, color=RED).next_to(top, DOWN, buff=0.2)
        l_bottom = Text("bottom: to_edge(DOWN, buff=0.3)", font_size=20, color=BLUE).next_to(bottom, UP, buff=0.2)
        l_side = Text("left: to_edge(LEFT, buff=0.3)", font_size=20, color=GREEN).next_to(side, RIGHT, buff=0.25)
        l_corner = Text("top-right: to_corner(UR, buff=0.5)", font_size=20, color=YELLOW).next_to(corner, LEFT, buff=0.25)
        self.add(top, bottom, side, corner)   # les ajoute tous à la scène
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner),
                 FadeIn(l_top), FadeIn(l_bottom), FadeIn(l_side), FadeIn(l_corner), run_time=1.2)   # fade in the four squares with their labels
        win.play(Wait(2.2))
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un titre `to_edge / to_corner` en haut à gauche (taille de police 26, au-dessus de l’image pour ne jamais franchir le bord) est d’abord écrit, puis un `ScreenRectangle` gris suggère le bord de l’image (ce à quoi les carrés s’accrochent réellement est le bord de toute l’image, pas cette boîte), et les quatre petits carrés prennent leur place — rouge sur le bord supérieur, bleu sur le bord inférieur, vert sur le bord gauche, jaune au coin supérieur droit, chacun avec son appel écrit juste à côté (`to_edge(UP/DOWN/LEFT, buff=0.3)`, `to_corner(UR, buff=0.5)`) pour que vous n’ayez pas à deviner ce que démontrent les quatre blocs colorés ; le vert est **d’abord remonté de 1,2** puis passe par `to_edge(LEFT)`, et l’on voit qu’il conserve sa hauteur après l’accrochage à gauche, ce qui prouve que `to_edge` ne déplace que l’axe du bord.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> Remarque : l’accrochage aux bords se réfère à l’**image** (largeur/hauteur de l’image dans `config`), et non à un viseur tel que `self.camera.frame` — lorsqu’une MovingCamera pousse le cadrage, les objets accrochés aux bords sont épinglés à l’écran en coordonnées monde et peuvent sortir de l’image lorsque la caméra bouge. Pour un effet « épinglé à l’écran », il faut les attacher au frame de la caméra (voir [01-MovingCameraScene-panoramique-et-zoom-de-la-caméra](../01-Scènes-et-caméras/Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md)).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (`center` ne prend aucun argument) | — | — | déplace le centre vers l’origine `(0, 0, 0)` |
| `mobject_or_point` | `Mobject` / coordonnées de point | — | cible de l’alignement |
| `direction` | vecteur | `ORIGIN` | seuls les axes des **composantes non nulles** de cette direction sont ajustés : `UP`/`DOWN` alignent y, `LEFT`/`RIGHT` alignent x, `ORIGIN` fait coïncider entièrement |

> **Renvoie** : `self`. `align_to` signifie « aligné le long de la direction donnée » : `mob1.align_to(mob2, UP)` rend leurs bords supérieurs alignés, en ne déplaçant que l’axe y.

#### Exemple : recentrage avec `center` et mise à ras avec `align_to`

Le carré bleu revient du coin supérieur gauche vers l’origine ; le carré jaune vient à ras du bord supérieur du grand carré rouge via `align_to(big, UP)`, en gardant sa coordonnée x inchangée.

```python
from real_time_manim import (
    Scene, Square, Dot, VGroup, ScreenRectangle, Text,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, TEAL, WHITE, GREY,
    UP, DOWN, LEFT, RIGHT, UL, UR, DL, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # carré bleu
        sq.shift(LEFT * 3.2 + UP * 1.4)   # le déplace d’abord en haut à gauche
        self.add(sq)   # l’ajoute à la scène
        win.play(sq.animate.center(), run_time=1.2)   # center : retour à l’origine (0, 0, 0)
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # le grand carré de référence
        big.shift(RIGHT * 3.2)   # le place à droite
        small = Square(color=YELLOW, side_length=1.0)   # le petit carré à aligner
        small.shift(RIGHT * 3.2 + UP * 1.8)   # le place d’abord un peu plus haut
        self.add(big, small)   # les ajoute à la scène
        win.play(small.animate.align_to(big, UP), run_time=1.2)   # align_to : bords supérieurs à ras, x non déplacé
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il déplace d’abord le carré bleu en haut à gauche, puis joue `center()` pour le renvoyer au milieu de l’image — où qu’il soit, `center` le remet à zéro en une étape. Le grand carré rouge et le petit carré jaune à droite partent de hauteurs différentes, et `align_to(big, UP)` ajuste seulement le y du petit carré pour qu’il soit à ras du bord supérieur du grand carré, en laissant x totalement intact ; c’est la différence entre `align_to` et `move_to` : il ne déplace que les axes non nuls dans `direction`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> Remarque : `center()` signifie **le milieu de l’image**, et non « son propre centre » — le centre propre d’un objet est toujours son propre centre et n’a pas besoin d’être déplacé. Pour aligner plusieurs axes avec `align_to`, passez une direction diagonale ; par exemple, `align_to(other, UR)` met à ras à la fois x et y au coin supérieur droit.

---

Voir aussi : [Positionnement (avancé)](02b-Positionnement-avancé.md) · [Mesure](03-Mesure-lire-les-tailles-et-les-positions.md)