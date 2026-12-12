# Construction, conteneurs et add/remove (avancé)

Parcours de l’arbre familial, définition groupée d’attributs et hooks de construction — des API que l’on n’utilise qu’en écrivant des sous-classes personnalisées ou des fonctions utilitaires ; les scripts d’animation ordinaires ont juste besoin de savoir qu’elles existent.

## Paramètres

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | conservé uniquement pour la parité de signature avec la version OpenGL ; toute valeur se comporte de la même manière |
| (les deux autres ne prennent aucun argument) | — | — | — |

> **Retours** : `get_family` renvoie une liste plate de **self + tous les descendants** (en profondeur, sans doublons) ; `family_members_with_points` ne conserve que les objets qui **possèdent réellement des sommets** (les conteneurs eux-mêmes et les groupes vides sont écartés) ; `split` renvoie « self (s’il a des points) + enfants **directs** », la base de l’indexation et de l’itération.

#### Exemple : trois parcours de l’arbre familial

Un `Group` externe contient un `VGroup` de deux carrés, un `Group` vide et un carré autonome : ce que renvoie chacun des trois parcours est évident, et enfin chaque objet de `family_members_with_points` est coloré — seuls les trois vrais carrés sont colorés.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # couche interne : deux carrés
        inner.arrange(RIGHT, buff=0.4)   # aligne la couche interne
        empty = Group()   # conteneur vide : pas un seul sommet
        solo = Square(color=GREEN, side_length=1.0)   # carré autonome
        outer = Group(inner, empty, solo)   # couche externe : le groupe interne, le groupe vide, un carré
        inner.shift(LEFT * 2.2)   # place le groupe interne à gauche (n’utilisez pas arrange : le groupe vide a une largeur nulle et ils se tasseraient)
        solo.shift(RIGHT * 2.2)   # place le carré autonome à droite
        outer.shift(UP * 1.0)   # remonte un peu tout l’arbre
        self.add(outer)   # ajoute tout l’arbre à la scène
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + tous les descendants
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # uniquement ceux qui possèdent des sommets
        print("split =", [type(m).__name__ for m in outer.split()])   # self (s’il a des points) + enfants directs
        for i, m in enumerate(outer.family_members_with_points()):   # les objets sur lesquels shift/scale agissent réellement
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # les colore un par un : seuls les trois carrés sont colorés
        win.play(Wait(0.6))   # pause de 0,6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il construit un arbre d’objets à trois niveaux (`Group` externe → `VGroup` interne de deux carrés + `Group` vide + carré autonome), puis affiche le résultat des trois parcours une fois qu’il est à l’écran :

- `get_family` aplatit tout l’arbre (y compris chaque conteneur lui-même).
- `family_members_with_points` ne laisse que les trois carrés qui possèdent des sommets.
- `split` ne voit qu’un seul niveau.

Enfin, les trois carrés sont colorés en orange, jaune et violet dans l’ordre de `family_members_with_points` — ceux qui changent de couleur à l’écran sont exactement les trois qui « possèdent réellement des données géométriques ».

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> **Remarque** : l’ensemble des objets sur lesquels agissent réellement les transformations géométriques telles que `shift` / `scale` / `rotate` est `family_members_with_points()`, donc les conteneurs vides ne sont pas étirés, et le texte se déplace dans son ensemble tandis que son ensemble de points de glyphes suit. L’argument `recurse` de `get_family` est décoratif (seule la version OpenGL l’utilise) ; n’attendez pas de passer `False` pour n’obtenir qu’un seul niveau.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (toutes ne prennent aucun argument) | — | — | un conteneur vide (un `Group` fraîchement construit) a 0 point ; les objets géométriques comme `Square` possèdent des sommets ; `Text` lui-même a 0 point — ils vivent tous dans ses enfants glyphes |

> **Retours** : `has_points` / `has_no_points` renvoient un `bool`, `get_num_points` renvoie un `int`.

#### Exemple : nombre de points d’un conteneur vide / d’un carré / d’un texte

Le nombre de points de chacun des trois objets est interrogé : le `Group` vide est entièrement « vide », `Square` possède 16 sommets, et `Text` lui-même a 0 point, les points étant répartis dans ses enfants glyphes.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        g = Group()   # conteneur vide
        sq = Square(color=BLUE, side_length=1.6)   # un carré avec des sommets
        txt = Text("points", font_size=36, color=YELLOW)   # texte : les points vivent dans ses enfants glyphes
        sq.shift(LEFT * 3.2)   # place le carré à gauche
        txt.shift(RIGHT * 2.4)   # place le texte à droite
        self.add(sq, txt)   # ajoute les deux objets à la scène
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # tout est « vide »
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # le carré possède des sommets
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # les points sont dans les glyphes
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # fondu d’entrée des deux objets
        win.play(Wait(0.5))   # pause de 0,5 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il interroge le nombre de points du `Group` vide, du `Square` et de `Text("points")` et les affiche dans la console — le groupe vide donne `has_points=False` / `has_no_points=True` / un compte de 0 ; le compte du carré est 16 (points d’échantillonnage de la forme) ; le texte **lui-même** a 0 point, et seul l’enfant glyphe de chaque lettre possède des sommets. Le carré et le texte apparaissent en fondu à l’écran pour vous permettre de faire correspondre les nombres de la console aux objets.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> **Remarque** : pour compter le nombre total de sommets d’un objet complexe, utilisez `get_all_points().shape[0]` (voir [03-Mesure](03-Mesure-lire-les-tailles-et-les-positions.md)) plutôt que d’appeler `get_num_points` directement sur `Text` — ce dernier ne vous dira que 0. Ces trois méthodes sont de simples requêtes et ne changent aucun état.

### set

```python
def set(**kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | any | — | paires « nom d’attribut=valeur », équivalent à écrire `mob.foo = v` une par une ; **accepte** les attributs qui existent réellement sur l’objet, comme `width=`, `color=`, `fill_opacity=` |

> **Retours** : `self`, chaînable. Principalement utilisé avec `.animate` (voir [07-Syntaxe-animate](07-La-syntaxe-.animate.md)) : `win.play(rect.animate.set(width=7))`. Les anciens `mob.get_foo()` / `mob.set_foo(v)` fonctionnent toujours mais émettent un `DeprecationWarning` ; préférez l’accès aux attributs ou `set`.

#### Exemple : `set` avec `.animate`

`rect.animate.set(width=..., color=...)` change plusieurs attributs à la fois et joue une transition ; un `set` sans `animate` change instantanément ; ensuite l’ancien `set_width` déclenche le `DeprecationWarning`.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # un rectangle
        self.add(rect)   # l’ajoute à la scène
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # « set » avec animate : change plusieurs attributs à la fois
        rect.set(fill_opacity=1.0)   # sans « animate », le changement est instantané
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # vérifie en relisant les attributs
        with warnings.catch_warnings(record=True) as w:   # l’ancien get_foo / set_foo émet un avertissement
            warnings.simplefilter("always")
            rect.set_width(4.0)   # style ancien : fonctionne mais émet un DeprecationWarning
            print("legacy warning =", [str(x.message)[:24] for x in w])   # jette un œil au texte de l’avertissement
        win.play(Wait(0.5))   # pause de 0,5 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un rectangle bleu translucide apparaît à l’écran. `rect.animate.set(width=5.0, color=ORANGE)` combine « s’élargir » et « devenir orange » en **une seule** animation de transition ; ensuite `rect.set(fill_opacity=1.0)` sans `animate` est une affectation directe qui prend effet instantanément. La console affiche les valeurs relues de `width` / `color` pour vérifier le changement. Enfin, l’ancien `rect.set_width(4.0)` modifie la largeur une fois, et le texte du `DeprecationWarning` qu’il émet est capturé et affiché.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> **Remarque** : les attributs dans `.animate.set(...)` doivent être interpolables entre l’état initial et l’état final (les nombres et les couleurs conviennent) ; un attribut de type chaîne ne peut que sauter instantanément. `set` ne fait aucun contrôle de validité : un nom d’attribut mal orthographié n’est qu’une affectation dynamique ordinaire — aucune réaction à l’écran et aucune erreur à suivre. Si vous n’êtes pas sûr qu’un attribut existe, exécutez `dir(mob)` pour y jeter un œil.

### set_default (méthode de classe)

```python
def set_default(**kwargs: Any) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | any | — | arguments nommés de `__init__` à remplacer, par ex. `side_length=1.0` |

> **Retours** : `None`. Modifie la valeur par défaut pour les constructions suivantes de **cette classe** ; n’affecte que les objets créés ensuite, jamais les objets existants. Un appel sans argument **restaure les valeurs par défaut d’origine**.

#### Exemple : `set_default` modifie la longueur de côté par défaut

Construit un carré → change la longueur de côté par défaut de `Square` à 1 et sa couleur en jaune → en construit un autre (avec les nouveaux défauts) → appelle sans argument pour restaurer → en construit un dernier ; les trois carrés s’alignent en ligne pour comparaison.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        before = Square()   # carré par défaut : longueur de côté 2, blanc
        Square.set_default(side_length=1.0, color=YELLOW)   # change la longueur de côté par défaut de « Square » à 1 et sa couleur par défaut en jaune
        after = Square()   # le nouvel objet utilise les nouveaux défauts
        Square.set_default()   # appelé sans argument : restaure les valeurs par défaut d’origine
        back = Square()   # en construit un de plus : retour aux valeurs par défaut
        trio = VGroup(before, after, back)   # les trois carrés en un seul groupe
        trio.arrange(RIGHT, buff=0.8)   # les aligne pour que la différence de taille soit évidente
        self.add(trio)   # les ajoute à la scène
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # fondu d’entrée du groupe entier
        win.play(Wait(0.5))   # pause de 0,5 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : un carré blanc est d’abord construit à partir des valeurs par défaut (la longueur de côté par défaut de `Square` est **2**), puis `Square.set_default(side_length=1.0, color=YELLOW)` modifie les valeurs par défaut de construction de `Square`, et le carré construit juste après est un petit carré jaune. Appeler `Square.set_default()` sans argument restaure les valeurs par défaut d’origine d’un coup, et le troisième carré redevient un grand carré blanc. Les trois carrés s’alignent en ligne et apparaissent en fondu, et la console affiche les longueurs de côté `2.0 1.0 2.0` — les objets déjà construits ne sont pas affectés, seuls ceux construits ensuite utilisent les nouvelles valeurs par défaut.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> **Remarque** :
>
> - `set_default` est un **changement global au niveau de la classe** et continue d’affecter tout le code ultérieur ; pensez à le restaurer avec `set_default()` ou à repasser manuellement les anciennes valeurs.
> - Il n’a aucun effet sur les objets existants ; pour modifier des objets existants en masse, utilisez une méthode d’instance comme `set` ou `set_color`.
> - La longueur de côté par défaut de `Square` est 2, pas 1 ; ne disposez pas vos objets en supposant une taille.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | `init_colors` uniquement : s’il faut propager la couleur dans la famille |

> **Retours** : renvoient tous `self`. Ce sont les trois hooks appelés dans l’ordre à l’intérieur du constructeur : vider `points` → générer la forme → initialiser le style à partir de `color`. **Vous n’avez besoin de les surcharger que si vous écrivez une sous-classe `Mobject` personnalisée** ; les scripts ordinaires ne les appellent jamais.

#### Exemple : une sous-classe personnalisée et les trois hooks

Un `WideCircle` personnalisé surcharge `generate_points` pour étirer un cercle en une ellipse large ; un cercle ordinaire de comparaison est manuellement soumis à « vider → régénérer → recolorer », en le regardant disparaître puis réapparaître à l’origine.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # sous-classe personnalisée : modifie la forme dans un hook de construction
    def generate_points(self):   # le constructeur appelle ceci pour générer la forme
        super().generate_points()   # génère d’abord la forme par défaut de « Circle »
        self.stretch(1.6, 0)   # puis l’étire horizontalement en une « ellipse large »


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        wc = WideCircle(radius=0.9, color=GREEN)   # sous-classe personnalisée : étirée après génération
        c = Circle(radius=0.9, color=BLUE)   # un cercle ordinaire pour comparaison
        duo = VGroup(wc, c)   # les deux cercles regroupés
        duo.arrange(DOWN, buff=0.6)   # les empile verticalement
        self.add(duo)   # les ajoute à la scène
        win.play(FadeIn(duo), run_time=0.5)   # fondu d’entrée : l’ellipse large est en haut
        c.reset_points()   # vide tous les sommets : le cercle disparaît
        win.play(Wait(0.5))   # pause de 0,5 s pour le voir disparaître
        c.generate_points()   # régénère la forme : le cercle par défaut réapparaît à l’origine
        c.init_colors()   # réinitialise le style à partir de « color »
        win.play(Wait(0.5))   # pause de 0,5 s pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le `WideCircle` personnalisé surcharge `generate_points`, en générant d’abord le cercle par défaut puis en l’étirant de 1,6× horizontalement, de sorte que l’objet du haut à l’écran est une ellipse large et le cercle ordinaire du bas sert de comparaison. Les trois hooks sont ensuite appelés dans l’ordre sur le cercle ordinaire :

- `reset_points()` vide les sommets (le cercle disparaît sur place).
- `generate_points()` régénère la forme.
- `init_colors()` le recolore à partir de `color`.

Le cercle réapparaît à l’**origine** (`generate_points` génère une forme autour de l’origine et ne se souvient pas de l’ancienne position).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> **Remarque** : `generate_points` ne fonctionne que là où une sous-classe **la surcharge réellement** : `Circle` / `Arc` génèrent leur forme dans un hook, donc la surcharge et le rappel fonctionnent tous deux ; `Square` / `Triangle` / `Polygon` définissent leurs points directement dans `__init__`, et `generate_points` de la classe de base est une opération vide, donc appeler `reset_points()` puis `generate_points()` sur ces objets ne **restaurera pas** la forme (mesuré sur 0.21). De plus, une forme régénérée se trouve à l’origine et sa disposition de sommets peut changer ; pour conserver position et style, ajoutez vous-même `move_to` / `init_colors`.

---

Voir aussi : [Construction et conteneurs](01-Construction-conteneurs-et-ajout-retrait.md) · [Style et couleur](05-Style-et-couleur-niveau-Mobject.md)