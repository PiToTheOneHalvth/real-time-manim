# Copie, dérivation et état

Cette section traite de la copie d’objets, de la transformation d’un objet en un autre, de l’enregistrement et de la restauration de l’état, ainsi que des interfaces d’interpolation et d’alignement derrière `Transform`.

Parmi ces méthodes, à part `copy` (qui renvoie un nouvel objet) et `generate_target` (qui renvoie `self.target`), toutes renvoient self et peuvent être chaînées.

## Paramètres

### copy

```python
def copy() -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (aucun paramètre) | — | — | une copie profonde (y compris tous les submobjects et styles) |

> **Retourne** : un nouvel objet indépendant. La nouvelle copie **n’apparaît pas automatiquement dans la scène** — ajoutez-la à la main avec `self.add(...)` ou passez-la à une animation ; les modifications ultérieures de l’original n’affectent pas la copie.

#### Exemple : une copie profonde rend les deux objets indépendants

Un carré bleu est copié en un jumeau rouge, puis l’original devient vert — le jumeau reste rouge, ce qui prouve que les deux sont totalement indépendants.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #l'original
        self.add(sq)   #ajouter à la scène
        twin = sq.copy()   #copie profonde : une copie indépendante qui n'entre pas automatiquement dans la scène
        twin.set_color(RED).shift(RIGHT * 2.0)   #recolorer la copie et l'éloigner : indépendante de l'original
        self.add(twin)   #ajouter la copie à la scène
        win.play(FadeIn(twin), run_time=1.0)   #faire apparaître la copie en fondu
        win.play(sq.animate.set_color(GREEN), run_time=1.0)   #recolorer l'original : la copie ne bouge pas du tout
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le carré bleu à gauche commence par `copy()` un jumeau, qui est immédiatement recoloré en rouge et déplacé vers la droite avant d’entrer dans la scène (`copy` lui-même n’entre pas dans la scène).

Ensuite, l’**original** joue une animation de passage au vert — la copie à droite ne bouge pas du tout et reste rouge. C’est ce que signifie « copie profonde » : les sommets, les couleurs et les submobjects sont tous indépendants, donc modifier l’un n’affecte jamais l’autre.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> Remarque : `copy` est une copie **profonde**, donc la copie clone aussi les éventuels updaters ; pensez donc à `clear_updaters` avant de l’utiliser.
>
> Pour « deux copies identiques qui changent en synchronisation », utilisez une référence / `VGroup` ; n’utilisez `copy` que lorsque vous avez besoin de modifications indépendantes.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | forme cible |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | conserver **sa propre** hauteur/largeur/profondeur (mise à l’échelle proportionnelle de la cible) |
| `match_center` | `bool` | `False` | conserver sa propre position centrale (sinon il prend aussi la position de la cible) |
| `stretch` | `bool` | `False` | ignore les trois `match_*` et **étire la cible selon chacune des trois dimensions** jusqu’à sa propre hauteur/largeur/profondeur (déforme) |

> **Retourne** : self. `become` change la forme **instantanément** — l’appeler directement ne produit aucune transition ; c’est seulement avec `.animate` que vous obtenez une animation.

#### Exemple : position et `stretch` de `become`

Un cercle commence par `become` directement le rectangle à droite (forme et position sont toutes deux transférées) ; ensuite, il `become` le petit cercle à gauche avec `match_center=True, stretch=True` — le petit cercle est étiré en une ellipse de 3.0×1.4 tandis que la position reste inchangée.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #cercle
        self.add(circ)   #ajouter à la scène
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #le rectangle cible est à droite
        win.play(circ.animate.become(rect), run_time=1.2)   #la forme et la position deviennent toutes deux celles de la cible
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3.0, il s'est déplacé vers la droite
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #le petit cercle cible est à gauche
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=1.0)   #stretch étire la cible jusqu'à ses propres 3.0×1.4 (petit cercle → ellipse), match_center maintient la position en place
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3.0 1.4, position inchangée
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le premier `become(rect)` du cercle orange — les sommets et la couleur sont tous remplacés par ceux du rectangle violet à droite, et même la **position** est transférée (console `width=3.0`, le centre s’est déplacé vers la droite).

Le second appel combine `match_center=True, stretch=True` : `stretch` étire le petit cercle cible en une ellipse selon **ses propres dimensions actuelles 3.0×1.4**, tandis que `match_center` fixe la position sur place — ainsi, le petit cercle cible à gauche devient une ellipse sarcelle située en haut à droite.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> Remarque : avec `stretch=True`, **les trois dimensions** sont étirées pour correspondre aux siennes, et les trois `match_*` n’ont plus d’effet (dans le code source, la branche `stretch` les écrase purement et simplement) ; sans `stretch`, `match_*` met la cible à l’échelle **proportionnellement**.
>
> Appeler `become` directement produit un saut instantané ; pour une transition, écrivez `animate.become(...)` ou `Transform`.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (aucun des deux ne prend de paramètre) | — | — | le premier enregistre position/taille/couleur/structure dans `self.saved_state` ; le second restaure avec `become(saved_state)` |

> **Retourne** : self. Appeler `restore` sans sauvegarde préalable lève une erreur ; vous pouvez appeler `save_state` plusieurs fois pour écraser l’instantané.

#### Exemple : enregistrer et restaurer

Le carré en haut à gauche commence par `save_state`, puis est agrandi, devient vert et est déplacé vers la droite, et `animate.restore()` le ramène entièrement à l’état enregistré.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #carré bleu
        self.add(sq)   #ajouter à la scène
        sq.save_state()   #enregistrer position/taille/couleur/structure dans saved_state
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=1.3)   #agrandir, passer au vert, déplacer vers la droite
        win.play(sq.animate.restore(), run_time=1.2)   #restaurer l'état au moment de l'enregistrement
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le carré bleu à gauche commence par `save_state()` l’ensemble — « position, taille, couleur, structure des sommets » ; puis, en une seule fois, il est agrandi de 1,8×, devient vert et est déplacé de 3 vers la droite (trois modifications empilées sur la même chaîne `animate`) ; enfin, `sq.animate.restore()` joue l’animation de restauration — taille, couleur et position reviennent toutes à l’instant de l’enregistrement. C’est le schéma standard « sortir s’amuser, puis rentrer à la maison en un clic ».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> Remarque : `save_state` est un **instantané par référence** (sémantique de `become`), donc les changements structurels sont aussi restaurés ; `restore()` sans instantané lève directement une erreur, ne tentez donc pas le coup dans une branche conditionnelle. Plusieurs appels à `save_state` écrasent l’ancien instantané ; pour plusieurs emplacements, conservez vous-même plusieurs copies.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` utilise `deepcopy` ; la valeur par défaut utilise `copy()` |

> **Retourne** : l’instantané `self.target` lui-même (pas self !). Combinez-le avec une animation `MoveToTarget` pour « transformer l’objet en lui » — l’état cible peut changer n’importe quoi : position, taille, couleur, submobjects.

#### Exemple : `generate_target` + `MoveToTarget`

Un carré jaune génère un instantané cible ; l’instantané est déplacé vers la droite, agrandi et recoloré, et `MoveToTarget` joue l’animation de l’objet se transformant en lui.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #carré jaune
        self.add(sq)   #ajouter à la scène
        sq.generate_target(use_deepcopy=False)   #générer l'instantané self.target (l'objet lui-même ne disparaît pas)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #agencer la forme cible sur l'instantané
        win.play(MoveToTarget(sq), run_time=1.3)   #animer l'objet vers la forme cible
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : après `generate_target()`, le carré jaune contient un instantané `self.target` supplémentaire (l’objet lui-même est toujours à l’écran) ; effectuez toutes les modifications souhaitées directement sur l’**instantané** — déplacez-le de 3 vers la droite, agrandissez-le de 1,6×, recolorez-le en sarcelle ; enfin, `MoveToTarget(sq)` joue l’animation de l’objet « passant vers l’état cible ». C’est plus intuitif que `Transform(object, copy)` : l’état cible n’est qu’un instantané que vous modifiez librement.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> Remarque : `generate_target` renvoie `self.target`, pas self (l’affecter directement remplacerait votre objet), faites donc attention aux écritures chaînées. `use_deepcopy=True` va plus loin (y compris les attributs immuables) ; le `copy()` par défaut suffit généralement.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | état de départ / état final |
| `alpha` | `float` | — | 0 = départ, 1 = fin |
| `*args` / `**kwargs` | `Any` | — | transmis à l’original manim interne ; `path_func` (`straight_path()`, la famille `arc_path`) fonctionne toujours |

> **Retourne** : self. La couche sous `Transform` : elle transforme l’objet **instantanément** en l’état interpolé des deux états à `alpha`. RTM renomme la méthode d’origine en `original_interpolate` dans `compat.py` et l’enveloppe : en cas de nombres de points différents, `align_points` est désormais appelé **automatiquement** (le comportement d’arc `path_func` de l’original reste inchangé).

#### Exemple : prendre un état interpolé à la main

Un carré vert conserve une copie de chacun de ses états de départ et final ; `interpolate(s1, s2, 0.5)` prend instantanément l’état intermédiaire, puis `become(s2)` permet de comparer avec l’état final.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=GREEN, side_length=1.2)   #carré vert
        self.add(sq)   #ajouter à la scène
        win.play(Wait(0.9))   #voir l'état de départ
        s1 = sq.copy()   #état de départ
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #état final
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #prendre directement l'état interpolé à alpha=0.5 (instantanément)
        win.play(Wait(1.0))   #voir l'état intermédiaire
        win.play(sq.animate.become(s2), run_time=0.9)   #puis animer vers l'état final pour comparaison
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le carré vert au centre du canevas marque d’abord une pause de 0,9 s (le départ), puis deux `copy` définissent les états de départ et final (déplacé de 2,5 vers la droite, agrandi de 1,5×, pivoté de 45°) ; `interpolate(s1, s2, 0.5, straight_path())` le place **instantanément** exactement à mi-chemin — position/taille/angle tous pile au point milieu, puis marque une pause de 1,0 s ; enfin, `animate.become(s2)` l’anime jusqu’à l’état final, ce qui rend facile à comparer la différence de position entre l’« état intermédiaire » et l’« état final ».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> Remarque :
>
> - `interpolate` est une fonction **instantanée** (elle aboutit en une seule image) ; pour une transition continue, confiez-la à `Transform` / `MoveToTarget`, qui l’appellent une fois par image.
> - Un nombre de points différent entre les trois lève une erreur — appelez `align_points` avant d’interpoler entre formes différentes (voir ci-dessous).
> - `alpha` peut dépasser 0–1 (extrapolation), mais cela est généralement déconseillé.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l’objet de référence |
| `dim` | `int` | — | `match_dim_size` uniquement : `0` largeur, `1` hauteur, `2` profondeur |
| `**kwargs` | `Any` | — | transmis à `rescale_to_fit`, par exemple `stretch=True` |

> **Retourne** : self. Par défaut, il met à l’échelle **proportionnellement** pour atteindre la même taille que la référence (`match_width` modifie largeur et hauteur ensemble) ; `stretch=True` n’ajuste que cette dimension.

#### Exemple : correspondance proportionnelle ou étirée

Un rectangle gris sert de règle : le `match_width` du carré bleu met à l’échelle proportionnellement pour obtenir la même largeur (la hauteur suit jusqu’à 2,6) ; le `match_dim_size(ref, 1, stretch=True)` du carré rouge n’écrase que la hauteur pour correspondre.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #le rectangle de référence
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #la comparaison proportionnelle
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #la comparaison étirée
        self.add(ref, m1, m2)   #ajouter à la scène
        win.play(m1.animate.match_width(ref), run_time=1.0)   #mettre à l'échelle proportionnellement à la largeur de la référence
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=1.0)   #match_dim_size : dim=1, n'écraser que cette dimension
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   #match_depth : une opération sans effet sûre pour les objets plats (toutes les longueurs de dimension valent 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #inchangé
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : un rectangle gris (2,6×1,0) sert de règle.

- Le `match_width(ref)` du carré bleu met à l’échelle **proportionnellement** jusqu’à une largeur de 2,6, donc la hauteur devient 2,6 elle aussi (console `2.6 2.6`).
- Le `match_dim_size(ref, 1, stretch=True)` du carré rouge — `dim=1` signifie hauteur et `stretch=True` n’écrase que cette dimension, transformant le carré de 1,8 en une barre plate de 1,8×1,0.
- Enfin, `match_depth` est une opération sans effet sûre pour les objets plats (la largeur reste inchangée).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> Remarque : cette famille est la version « utiliser un autre objet comme règle » de `rescale_to_fit` — `match_width` équivaut à `rescale_to_fit(reference.width, 0)`. `match_width` / `match_height` sont proportionnels par défaut ; pour forcer une seule dimension, vous devez passer explicitement `stretch=True`.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l’objet de référence |
| `dim` | `int` | — | `match_coord` uniquement : `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | quel point clé de lui-même utiliser pour l’alignement (`DOWN` = aligner le bord inférieur) |
| `copy_submobjects` | `bool` | `True` | un paramètre conservé pour la compatibilité de signature |

> **Retourne** : self. `match_coord` fixe la coordonnée de son propre point clé le long d’une dimension sur celle de la référence (`match_x` et ses homologues sont du sucre syntaxique pour cela) ; `match_points` **copie purement et simplement les sommets** (la forme et la taille prennent toutes deux celles de la référence) ; `align_points` aligne seulement le **nombre de sommets** (un prérequis de l’interpolation de `Transform`) sans modifier l’apparence visible.

#### Exemple : correspondance de coordonnées, copie de sommets et alignement du nombre de points

Un cercle gris sert de référence : le `match_x` du carré bleu (aligner x), le `match_coord(ref, 1, direction=DOWN)` du carré rouge (aligner le bord inférieur) ; le `match_points(ref)` du petit cercle le transforme en un cercle identique à la référence, puis `align_points` affiche les nombres de points des deux.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, TEAL, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, FadeIn, MoveToTarget, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #le cercle de référence
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #la comparaison d'alignement en x
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #la comparaison d'alignement du bord en y
        self.add(ref, m1, m2)   #ajouter à la scène
        win.play(m1.animate.match_x(ref), run_time=1.0)   #match_x : aligner x sur le centre de la référence
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=1.0)   #match_coord : dim=1, aligner sur le bord inférieur
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x est identique
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #le cercle à remodeler
        win.play(FadeIn(mp), mp.animate.match_points(ref), run_time=1.0)   #fade in first, then copy the points -- don't let it pop in
        print("after match_points width =", round(mp.width, 2))   #1.6, identique à la référence
        mp.align_points(ref)   #align_points : aligner les nombres de sommets (un prérequis de l'interpolation)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #les deux identiques
        win.play(Wait(1.6))   #attendre 1.6s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le cercle gris en haut à droite sert de référence.

- Le `match_x(ref)` du carré bleu déplace uniquement x pour correspondre au centre du cercle (y ne bouge pas).
- Le `match_coord(ref, 1, direction=DOWN)` du carré rouge aligne y en utilisant le point clé `DOWN` — son **bord inférieur** s’aligne sur le bord inférieur du cercle (la console affiche les x/y des deux centres pour vérification).
- Le petit cercle en haut à gauche n’a que la moitié du rayon de la référence, et `match_points(ref)` copie en bloc le **tableau de sommets** de la référence, si bien que le petit cercle devient instantanément un cercle identique à la référence (largeur 1.6).
- `align_points(ref)` aligne les nombres de sommets des deux côtés, en affichant 32 points chacun — exactement ce que fait `Transform` avant d’interpoler entre formes différentes.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> Remarque :
>
> - `match_coord` aligne la coordonnée d’**une seule dimension**, pas toute la position.
> - `match_points` copie **tous les sommets** (tout ce qui est en dehors de la structure de couleur), donc un cercle prend exactement le cercle de l’autre.
> - `align_points` garantit seulement des nombres de points identiques ; l’apparence peut faire apparaître brièvement un décalage de remplissage entre les deux, il n’est donc généralement utilisé que comme étape préalable aux animations.

---

Voir aussi : [Syntaxe de animate](07-La-syntaxe-.animate.md) | [Updaters](08-Updaters-méthodes-sur-Mobject.md)