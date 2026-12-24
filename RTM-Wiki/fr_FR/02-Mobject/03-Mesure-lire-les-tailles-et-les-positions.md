# Mesure : lire les tailles et les positions

Lire les tailles de la boîte englobante et les coordonnées des différents points critiques — la base du placement, de l'alignement et de l'écriture d'updaters. Ce sont toutes des requêtes en lecture seule (sauf les trois propriétés telles que `width`), et elles ne modifient aucun état de l'objet.

## Paramètres

### width / height / depth (propriétés, lecture/écriture)

```python
mob.width / mob.height / mob.depth -> float
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (lecture) | `float` | — | renvoie la largeur / hauteur / profondeur de la boîte englobante ; `depth` vaut `0` pour un objet plat |
| (affectation) | `float` | — | l'affectation est équivalente à `scale_to_fit_width(...)` etc. — une mise à l'échelle **uniforme** vers la taille cible ; l'instruction ne renvoie rien |

> **Retourne** : la lecture donne un `float`. Pour « la largeur devient x sans déformation », utilisez `stretch_to_fit_width` (voir [04b-Mise-à-l-échelle-rotation-et-étirement-avancé](04b-Mise-à-l-échelle-rotation-et-étirement-avancé.md)).

#### Exemple : lecture et affectation

Un rectangle 4×2 : d'abord les trois tailles sont affichées, puis `width` reçoit 2.0 (la hauteur est mise à l'échelle uniformément à 1.0), puis `height` reçoit 3.0 (la largeur est mise à l'échelle uniformément à 6.0).

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # un rectangle 4×2
        self.add(rect)   # l'ajoute à la scène
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=1.2)   # affecter "width" = une mise à l'échelle uniforme
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0 : la hauteur est aussi mise à l'échelle uniformément
        win.play(rect.animate.set(height=3.0), run_time=1.2)   # affecter "height" : mise à l'échelle uniforme vers le haut
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(1.6))   # pause de 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un rectangle 4×2 apparaît à l'écran, affichant d'abord `width=4.0 height=2.0 depth=0.0` ; jouer `set(width=2.0)` porte la largeur à 2 — notez que la hauteur est mise à l'échelle **uniformément** à 1.0, donc le rapport d'aspect est inchangé ; puis jouer `set(height=3.0)` fait croître la largeur jusqu'à 6.0 en même temps. Les deux lignes de console sont la preuve que « l'affectation est une mise à l'échelle uniforme ».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> Remarque : affecter une propriété est une mise à l'échelle **uniforme** (elle passe par `scale_to_fit_*` en interne) ; pour élargir uniquement, sans changer la hauteur, utilisez `stretch_to_fit_width` ou `stretch`. Les lectures donnent toujours la taille de la boîte englobante — `Text` mesure aussi l'espace entre les lignes, donc faites attention pour une mise en page serrée.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right même forme
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (tous ne prennent aucun argument) | — | — | — |

> **Retourne** : `np.ndarray`, de forme `(3,)`. Les coordonnées du centre de la boîte englobante et des quatre milieux d'arêtes respectivement ; à associer à `next_to(..., UP, buff=0)` pour un ajustement sans espace.

#### Exemple : marquer le centre et les quatre milieux d'arêtes

Un carré de 2,4 par 2,4 ; cinq points rouges marquent `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`, et les coordonnées sont également affichées.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # un carré de 2,4 par 2,4
        self.add(sq)   # l'ajoute à la scène
        marks = VGroup()   # marqueurs des points critiques
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # le centre et les quatre milieux d'arêtes
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # place un point rouge sur le point critique
            print(name, "=", p.round(2))   # affiche la coordonnée pour vérifier
        self.add(marks)   # ajoute les marqueurs à la scène
        win.play(FadeIn(marks), run_time=1.0)   # fait apparaître en fondu les cinq points rouges
        win.play(Wait(1.6))   # pause de 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un point rouge est placé sur chacun des cinq points critiques du carré de 2,4 par 2,4 — le milieu, le milieu de l'arête supérieure, le milieu de l'arête inférieure, le milieu de l'arête gauche et le milieu de l'arête droite — ainsi la position renvoyée par chaque méthode est évidente au premier coup d'œil ; la console affiche aussi les coordonnées (par ex. `top = [0. 1.2 0.]`), confirmant le cadre.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> Remarque : ce sont les milieux d'arêtes de la **boîte englobante**, pas des points sur le contour de la forme — pour un cercle `get_top()` est le point de tangence tout en haut, ce qui convient, mais pour une ligne inclinée `get_left()` est le milieu gauche de la boîte plutôt que l'extrémité gauche de la ligne (utilisez `get_start` / `get_end` pour les extrémités, voir [11b-Le-reste-de-l-API-peu-fréquent-mais-public](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z même forme
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `direction` | vector | `ORIGIN` (requis pour `get_corner` etc.) | les **signes** des composantes sélectionnent le point critique (une composante nulle prend la valeur médiane), par ex. `UR`=coin supérieur droit, `DOWN`=milieu de l'arête inférieure |
| `dim` | `int` | — | **uniquement** `0`=x, `1`=y, `2`=z (`get_coord` seulement) |

> **Retourne** : `get_x` / `get_y` / `get_z` / `get_coord` renvoient un `float` ; les trois dernières renvoient un `np.ndarray`. `get_corner` / `get_edge_center` sont des alias sémantiques de `get_critical_point` (même implémentation) ; `get_coord` est la version générale de `get_x` / `get_y` / `get_z`. Les lectures à composante unique telles que `get_x()` sont les plus courantes lors de l'écriture d'updaters.

#### Exemple : lire des coordonnées uniques et des coins

Un carré déplacé de 1,5 vers la droite : il affiche `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord`, puis place des points rouges sur `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)`.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # un carré déplacé de 1,5 vers la droite
        self.add(sq)   # l'ajoute à la scène
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # le x du coin UR
        marks = VGroup()   # marqueurs des points critiques
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # coin / milieu d'arête / point critique général
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # place un point rouge sur le point critique
            print(name, "=", p.round(2))   # affiche la coordonnée pour vérifier
        self.add(marks)   # ajoute les marqueurs à la scène
        win.play(FadeIn(marks), run_time=1.0)   # fait apparaître en fondu les points rouges
        win.play(Wait(1.6))   # pause de 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un carré de côté 2 est déplacé de 1,5 vers la droite, donc son centre est à x=1.5 et son arête gauche à x=0.5 — `get_x()` sans argument lit le centre, `get_x(direction=LEFT)` lit l'arête gauche, exactement la version en lecture de `set_x(..., direction=...)`. Ensuite trois points rouges se posent sur le coin supérieur droit, le milieu de l'arête inférieure et le milieu de l'arête gauche, avec `get_corner` / `get_edge_center` / `get_critical_point` chacun à sa place ; `get_coord(0, UR)` est équivalent à `get_x(UR)`, affiché pour vérifier.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> Remarque : `direction` ne regarde que le signe, pas la magnitude ; `UR` et `UP + RIGHT` sont la même chose ; `get_critical_point` est la version générale sous-jacente, et `get_corner` / `get_edge_center` ne sont que des alias faciles à mémoriser sans différence de performance. `get_z` vaut toujours 0 pour les objets plats et n'est utile que dans une scène 3D.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `dim` | `int` | — | **uniquement** `0` largeur, `1` hauteur, `2` profondeur |

> **Retourne** : `length_over_dim` renvoie la longueur selon cette dimension (l'implémentation sous-jacente de `width` / `height`), et `0` pour un objet vide ; `get_all_points` renvoie un tableau de forme `(N, 3)` — les sommets de self et de **tous les descendants** concaténés en profondeur d'abord, possiblement avec des doublons.

#### Exemple : longueurs de dimension et nuage de points

Un cercle de rayon 1,2 : il affiche les trois longueurs de dimension (2,4 / 2,4 / 0,0), puis place un petit point rouge de rayon `0.07` sur chacun des 32 sommets de `get_all_points()` (environ 19 px de diamètre en 1080p, il n’est plus trop petit pour être vu) — la distribution des points de contrôle de Bézier est évidente.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        circ = Circle(radius=1.2, color=YELLOW)   # un cercle de rayon 1,2
        self.add(circ)   # l'ajoute à la scène
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # tous les sommets de self et de chaque descendant
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.07).move_to(p) for p in pts])   # un petit point rouge sur chaque sommet
        self.add(cloud)   # ajoute le nuage de points à la scène
        cap = VGroup(
            Text("length_over_dim = 2.40 / 2.40 / 0 (width / height / depth)", font_size=24, color=GREY_B),
            Text("red dots = get_all_points() Bézier control points; handles lie off the circle", font_size=24, color=GREY_B),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).to_edge(DOWN)   #spell out the measured values and why the red dots miss the circle
        self.add(cap)
        win.play(FadeIn(cloud), FadeIn(cap), run_time=1.2)   #fade in the point cloud: Bézier control points
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : pour un cercle de rayon 1,2, `length_over_dim` sur les trois dimensions donne largeur 2,4, hauteur 2,4, profondeur 0,0 (un objet plat) ; `get_all_points()` extrait les 32 points de contrôle de Bézier du cercle (forme `(32, 3)`), et un point rouge de rayon 0,07 est placé sur chacun — à l'écran on voit clairement les ancres se poser sur le cercle tandis que les poignées se situent légèrement à l'extérieur, ce qui est le sens réel de « sommets ».

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> Remarque : `get_all_points` concatène les sommets de **tout l'arbre généalogique** (enfants inclus), donc N devient grand quand les objets sont profondément imbriqués ; si vous voulez seulement mesurer la taille, utilisez `width` / `length_over_dim` plutôt que de calculer une boîte englobante à partir du tableau. Les points de contrôle ≠ les points sur le contour ; pour obtenir une position sur une courbe, utilisez `point_from_proportion` (voir [11b-Le-reste-de-l-API-peu-fréquent-mais-public](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md)).

### Centre de masse, la famille des points de bord, et statistiques de bas niveau

```python
def get_center_of_mass() -> Point3D   # moyenne des sommets
def get_midpoint() -> Point3D          # point à 50% du chemin
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # centre de la face OUT / IN en 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `direction` | vector | — | `get_boundary_point` seulement : le sommet le plus éloigné selon la direction |
| `array_attr` | `str` | — | chaîne de nom d'attribut, par ex. `"points"`, concaténant ce tableau sur l'arbre généalogique |
| `points` | tableau de points ou `None` | `None` | l'ensemble de points à utiliser ; `None` utilise ses propres points |
| `dim` | `int` | `0` | dimension |
| `key` | `int` | `0` | `1` max, `-1` min, `0` médiane |
| `reduce_func` | callable | — | fonction de réduction, par ex. `max` |

> **Retourne** : les premières renvoient un `np.ndarray` (`get_midpoint` équivaut à `point_from_proportion(0.5)`) ; `get_points_defining_boundary` vaut par défaut la même chose que `get_all_points` sur la classe de base, tandis que la famille `VMobject` ne prend que les points d'échantillonnage du contour (un cercle mesure 16 contre 32 au total) ; `get_extremum_along_dim` / `reduce_across_dimension` renvoient un `float` (`None` pour un objet vide). **La plupart des utilisateurs n'ont jamais besoin de les appeler directement** (`get_top` / `length_over_dim` les enveloppent déjà).

#### Exemple : centre de masse, points de bord et statistiques

Un cercle de rayon 1,4 : cinq points rouges marquent la moyenne des sommets, le milieu du chemin, le point le plus éloigné dans la direction UR, le zénith et le point de référence de tri ; puis les valeurs de `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary` sont affichées sur la console.

```python
from real_time_manim import (
    Scene, VGroup, Square, Rectangle, Circle, Dot,
    BLUE, GREEN, GREY_B, YELLOW, RED, UR, DOWN, LEFT, RIGHT, FadeIn, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        c = Circle(radius=1.4, color=BLUE)   # un cercle de rayon 1,4
        self.add(c)   # l'ajoute à la scène
        marks = VGroup()   # marqueurs des points critiques
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # centre de masse et la famille des points de bord (le zénith d'un objet plat se pose sur le centre)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # place un point rouge sur le point critique
            print(name, "=", p.round(2))   # affiche la coordonnée pour vérifier
        self.add(marks)   # ajoute les marqueurs à la scène
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # x le plus à droite / à gauche
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # réduit max sur x
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # concaténation des sommets de la famille
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # points d'échantillonnage du contour
        win.play(FadeIn(marks), run_time=1.0)   # fait apparaître en fondu les points rouges
        win.play(Wait(1.6))   # pause de 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : cinq points rouges sont posés sur un cercle de rayon 1,4 — `get_center_of_mass` (la moyenne des sommets, se posant sur le centre du cercle), `get_midpoint` (le point à 50% du chemin, se posant sur la **circonférence**, différent du précédent !), `get_boundary_point(UR)` (le sommet le plus éloigné dans la direction UR), `get_zenith` (un objet plat n'a pas d'épaisseur en z, donc il se pose sur le centre) et `get_z_index_reference_point` (le point de référence de tri, également le centre). La console affiche ensuite quatre statistiques de bas niveau : le x le plus à droite/à gauche, le max réduit sur x, la forme de concaténation familiale du tableau `points` (32, 3), et la forme des points d'échantillonnage du contour (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> Remarque :
>
> - `get_center_of_mass` est la **moyenne des sommets** et `get_midpoint` est le **milieu du chemin** ; pour un cercle, l'un est au centre et l'autre sur la circonférence, ne les confondez pas.
> - `get_zenith` / `get_nadir` n'ont de sens que pour les objets 3D.
> - `get_extremum_along_dim` / `reduce_across_dimension` sont ce qui sous-tend des méthodes telles que `get_top` ; ils renvoient `None` plutôt que 0 pour un objet vide, donc protégez-vous contre les objets vides avant de les utiliser dans des calculs.

---

Voir aussi : [Positionnement](02-Positionnement.md) · [Updaters](08-Updaters-méthodes-sur-Mobject.md)