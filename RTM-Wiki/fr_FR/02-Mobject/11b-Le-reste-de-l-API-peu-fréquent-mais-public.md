# Le reste de l’API : peu fréquent mais public

Pour finir, quelques détails : export bitmap, réordonnancement des submobjects, opérations sur toute la famille et prise de points le long d’un chemin. Les trois groupes rendables ont chacun une vidéo d’exemple ; les deux qui **ne peuvent pas être rendus** ont leur raison indiquée dans la section, sans emplacement vidéo vide.

## Paramètres

### get_image / show / save_image — ne peuvent pas être rendus

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `camera` | `Camera` ou `None` | `None` | caméra personnalisée |
| `name` | `str` ou `None` | `None` | nom de fichier (sans extension) ; par défaut, le nom de l’objet |

> **Renvoie** : `get_image` renvoie une `Image` PIL ; `show` ouvre une visionneuse d’images ; `save_image(name)` enregistre dans `name.png` sous le `video_dir` courant. Comme prévu dans la doc, ces méthodes servent au débogage « à quoi ressemble réellement cette chose ».

**Pourquoi il n’y a pas de vidéo** : dans l’implémentation de manim 0.21, ces trois méthodes référencent `Camera` en interne **sans l’importer** (bug en amont), donc les appeler directement lève `NameError: name 'Camera' is not defined` — RTM et le moteur standard **plantent de la même façon** lors des tests, il n’y a aucune image à rendre, cette section n’a donc pas de vidéo.

Contournement : pour un bitmap, utilisez directement la sortie du pipeline de rendu (une image enregistrée par RTM / une image sauvegardée par `manim` avec `-s`), ou dessinez vous-même à partir du tableau de points.

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (identique sur les deux moteurs)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | calcule la clé de tri à partir d’un point (`sort`) |
| `submob_func` | callable ou `None` | `None` | calcule la clé de tri directement depuis un submobject, **prioritaire** |
| `recursive` | `bool` | `False` | faut-il récurser dans les submobjects |

> **Renvoie** : l’objet lui-même. Cela réordonne la liste `submobjects`, ce qui affecte directement l’ordre de dessin et l’ordre utilisé par `arrange` : `sort` trie par défaut selon x du centre, `shuffle` mélange aléatoirement, `invert` inverse.

#### Exemple : quatre réordonnancements d’affilée

Cinq carrés colorés dispersés : `sort` (par position) → `invert` (inversion) → `shuffle` avec graine (aléatoire) → `sort(submob_func=...)` (par nom de couleur), avec `arrange` montrant le nouvel ordre après chaque étape.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinq couleurs
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # cinq positions dispersées distinctes
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # on les disperse d’abord
        self.add(v)   # ajoute à la scène
        win.play(Wait(0.9))   # pause pour voir les positions dispersées initiales
        v.sort()   #sort : réordonne la liste de gauche à droite selon x du centre actuel
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # les aligne dans l’ordre de la liste : couleurs ordonnées par position
        v.invert(recursive=False)   #invert : inverse l’ordre de la liste
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # l’ordre est entièrement inversé
        random.seed(7)   # fixe la graine aléatoire pour la reproductibilité
        v.shuffle(recursive=False)   #shuffle : mélange aléatoirement
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # ordre aléatoire
        v.sort(submob_func=lambda m: str(m.color))   #submob_func est prioritaire : trie par nom de couleur
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # noms de couleurs de A à Z
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : cinq carrés colorés sont d’abord dispersés sur la grille, puis l’ordre de la liste change quatre fois d’affilée.

- `sort()` réordonne la liste selon le **x du centre** actuel, donc après `arrange`, les couleurs de gauche à droite correspondent aux positions de gauche à droite.
- `invert()` retourne toute la liste ; après un nouvel alignement, l’ordre est mis en miroir.
- `shuffle()` mélange aléatoirement (l’exemple fixe d’abord la séquence aléatoire avec `random.seed(7)`, afin que deux moteurs / deux exécutions donnent le même résultat).
- Enfin, `sort(submob_func=lambda m: str(m.color))` utilise la clé de submobject **prioritaire** — tri par nom de couleur alphabétique en BLUE→GREEN→PURPLE→RED→YELLOW.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> Remarque : les trois méthodes changent l’**ordre de la liste** (ce qui affecte à la fois l’ordre de dessin et `arrange`) et ne touchent jamais aux coordonnées ; `shuffle` sans graine donne un résultat différent à chaque fois.
>
> `recursive=True` réordonne aussi les listes à l’intérieur des submobjects.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | appelée une fois pour chaque descendant **avec des points** |

> **Renvoie** : l’objet lui-même. Elle appelle `func` sur lui-même et sur chaque descendant avec des points, ce qui est plus pratique que d’écrire une boucle.

#### Exemple : restyler en masse

Trois carrés et deux cercles restylent chacun leurs contours en masse avec une seule ligne `apply_to_family` — trois lignes de moins qu’une boucle `for m in ...`.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # trois carrés
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # ajoute à la scène
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # appelée une fois pour chaque membre avec des points
        win.play(FadeIn(v), run_time=0.9)   # les carrés aux contours épais apparaissent en fondu
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # deux cercles
        self.add(g)   # ajoute à la scène
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # fonctionne aussi pour les cercles
        win.play(FadeIn(g), run_time=0.9)   # les cercles aux contours épais rouges apparaissent en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : une rangée de trois carrés reçoit des contours épaissis d’un coup avec `apply_to_family(lambda m: m.set_stroke(width=6))` ; les deux cercles en dessous reçoivent aussi des contours épais rouges depuis une seule ligne. Le callback est **envoyé uniquement aux membres avec des points** (les conteneurs eux-mêmes ne le reçoivent pas), ce qui équivaut à la boucle écrite à la main `for m in v.family_members_with_points(): f(m)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> Remarque : le callback reçoit **chaque membre de la famille qui a des points** — y compris lui-même (lorsqu’il a des points). Elle ne renvoie pas un nouvel objet ; elle modifie l’état sur place.
>
> Pour des « changements en masse à chaque image », utilisez plutôt un updater.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | nombre de segments en lesquels découper (uniquement `get_pieces`) |
| `alpha` | `float` | — | proportion du chemin 0~1 (uniquement `point_from_proportion`) |
| `point` | point | — | point cible à inverser pour retrouver une proportion (uniquement `proportion_from_point`) |

> **Renvoie** : `get_start` / `get_end` renvoient le **premier / dernier sommet** ; `point_from_proportion` / `proportion_from_point` sont les points d’entrée généraux pour « prendre un point le long d’une courbe », et la **classe de base lève `NotImplementedError`**, tandis que `Line` / `Arc` / `VMobject` et consorts les implémentent ; `get_pieces(n)` découpe l’objet en un groupe de n segments. Les premières méthodes sans argument renvoient `np.ndarray` / `tuple`.

#### Exemple : prendre des points le long d’une ligne et découper des segments

Premier et dernier sommets de la ligne, un point rouge à 25 %, `get_pieces(4)` découpé en quatre segments colorés en dégradé ; sur le cercle, on prend le point à 25 % et on l’inverse pour retrouver une proportion avec `proportion_from_point` (`0.25`).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # un segment de droite
        self.add(line)   # ajoute à la scène
        print("get_start =", line.get_start().round(2))   # premier sommet
        print("get_end =", line.get_end().round(2))   # dernier sommet
        p = line.point_from_proportion(0.25)   # 25 % le long du chemin
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # le marque avec un point
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # découpé en 4 segments
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # ajoute à la scène
        win.play(FadeIn(pieces), run_time=1.0)   # les quatre segments en dégradé apparaissent
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # cercle : prendre un point sur une courbe est plus intuitif
        self.add(c)   # ajoute à la scène
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # inverse pour retrouver une proportion
        win.play(FadeIn(c), run_time=0.9)   # le cercle apparaît en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : les `get_start` / `get_end` de la ligne jaune affichent les coordonnées du premier et du dernier sommet ; `point_from_proportion(0.25)` prend le point à 25 % le long du chemin et le marque avec un point rouge (un quart du chemin depuis la gauche de la ligne) ; `get_pieces(4)` découpe la ligne en quatre segments, les colore en dégradé et les fait apparaître en fondu — les quatre segments ont tous des couleurs différentes.

Le cercle en bas à droite montre comment prendre un point sur une courbe et l’**inverser** : `point_from_proportion(0.25)` prend un point et `proportion_from_point(q)` retrouve exactement la proportion `0.25`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> Remarque : `get_start` / `get_end` lèvent une exception sur les objets sans points (un `Group` vide) ; vérifiez d’abord `has_points()`.
>
> `point_from_proportion` prend le point selon la **longueur d’arc cumulée**, ce qui correspond à l’intuition pour des chemins uniformes comme `Line` / `Arc` / `Circle` ; `proportion_from_point` exige que le point se trouve **réellement sur le chemin** (sur un `Circle`, il renvoie 0.25 tel que mesuré, mais même légèrement à côté, il lève `ValueError: does not lie on this curve`).

### Fabriques de classes de base du moteur de rendu dans mobject/utils.py — aucun visuel

```python
def get_mobject_class() -> type           # classe de base Mobject du moteur de rendu actuel
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (aucun paramètre) | — | — | renvoie la classe de base correspondante pour le moteur de rendu actuel |

**Pourquoi il n’y a pas de vidéo** : ces trois fonctions renvoient des **objets de classe** (`Mobject` / `VMobject` / `PMobject`) et ne produisent aucune image par elles-mêmes ; elles ne servent qu’à l’affichage. Elles existent pour le code de Manim lui-même et les auteurs de plugins, et **les scripts d’animation ordinaires n’ont ni besoin de les appeler ni intérêt à le faire** :

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

Voir aussi : [Mesure](03-Mesure-lire-les-tailles-et-les-positions.md) | [Cadre d’écran et bannières](11-Cadres-d-écran-et-bannière-de-marque.md)