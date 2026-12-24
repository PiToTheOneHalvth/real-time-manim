# Polygones et étoiles (1) : la famille Polygram

Les classes de cette section sont définies dans `mobject/geometry/polygram.py` et héritent toutes de `Polygram` → `VMobject` : polygones tracés à la main, polygones réguliers, étoiles et la méthode polyvalente d’arrondi des coins.

`Polygram` / `Polygon` / `Triangle` utilisent le chemin natif. `Star(Polygon)` (`polygram.py:465`) est aussi un polygone et utilise `_send_polygon` **natif** (`paint.py:1036`), avec une assertion dédiée dans `tests/test_polygram_groups.py:195` (« un `Star` est un groupe de 10 sommets »), et non plus un « repli bézier générique » ; `RegularPolygram` / `RegularPolygon` / `round_corners` sont rendus avec les exemples de cette page.

Les deux exemples de cette page (`polygons` / `stars_round`) ont été rendus le 2026-10-17 et (`frames>4.0` tous à 0).

## Paramètres

### Polygram, Polygon, RegularPolygon (dans les exemples de cette page), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | requis | (`Polygram`) **chaque argument positionnel = un groupe de sommets**, et chaque groupe est lui-même une liste de points : écrivez `Polygram([p1, p2, p3, p4])` ; passer directement des points seuls (`Polygram(p1, p2, ...)`) lève `IndexError` (vérifié) |
| `color` | `ManimColor` | `BLUE` | couleur (bleu par défaut ; les exemples la modifient tous explicitement) |
| `*vertices` | `array-like...` | requis | (`Polygon`) coordonnées des sommets ; après les avoir reliés dans l’ordre, il **se ferme automatiquement** ; `[x, y]` omet z, qui est rempli par 0 |
| `n` | `int` | `6` | (`RegularPolygon`) nombre de côtés ; **accepte** un entier ≥3 |
| `radius` | `float` | `1` | (hérité) rayon du cercle circonscrit, partagé par `RegularPolygon` / `Triangle` |
| `start_angle` | `float \| None` | `None` | (hérité) angle de départ ; `None` le choisit automatiquement selon la forme |

> **Retourne** : un objet polygone fermé. Méthodes courantes : `get_vertices()` renvoie le tableau de tous les sommets (l’exemple 2 l’utilise pour placer les points des sommets) ; pour `round_corners(...)`, voir la deuxième sous-section. `Triangle` ≡ une spécialisation de `RegularPolygon(n=3)` qui vous évite seulement d’écrire `n`.

#### Exemple : un nœud papillon aux sommets mélangés, un quadrilatère irrégulier, un triangle équilatéral et le changement de n

La rangée du haut contient trois formes : `Polygram` entrelace délibérément ses quatre sommets selon « haut-gauche → bas-droite → haut-droite → bas-gauche » et ses arêtes **s’auto-intersectent** pour former un nœud papillon (l’ordre détermine la forme) ; `Polygon` prend quatre sommets dans l’ordre habituel pour un quadrilatère rempli ; `Triangle()` donne un triangle équilatéral. La rangée du bas change seulement `n` sur `RegularPolygon`, en dessinant un ensemble de n=4 / 6 / 8.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Polygram : un groupe de sommets = un argument positionnel, un ordre mélangé peut s’auto-intersecter ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # sommets entrelacés « haut-gauche → bas-droite → haut-droite → bas-gauche »
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # dessiner le nœud papillon + la légende

        # —— Polygon : relie dans l’ordre des sommets, se ferme et peut être rempli ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # un quadrilatère irrégulier à quatre sommets
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # dessiner le quadrilatère + la légende

        # —— Triangle : un triangle équilatéral (la spécialisation n=3) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # triangle équilatéral
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # dessiner le triangle + la légende

        # —— RegularPolygon : la forme change dès que n change ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # dessiner n=4
        win.play(Create(r6), run_time=1.0)   # dessiner n=6
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # dessiner n=8 + la légende
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la rangée du haut contient trois formes côte à côte.

- En haut à gauche se trouve un `Polygram` en nœud papillon — « les mêmes quatre points s’auto-intersectent dès que l’on change l’ordre dans lequel ils sont écrits ».
- Le `Polygon` vert au centre relie quatre points dans l’ordre, le ferme et le remplit.
- `Triangle()` en haut à droite donne immédiatement un triangle équilatéral.

Les trois polygones réguliers de la rangée du bas **ne diffèrent que par `n`** (4 violet / 6 orange / 8 bleu), montrant directement que « la forme change dès que le nombre de côtés change ».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> Remarque :
>
> - Le groupe de sommets de `Polygram` **doit être placé en entier dans un seul argument positionnel** (une liste de listes de points) ; passer directement des points seuls lève `IndexError` — c’est `Polygon` qui prend un argument positionnel par sommet.
> - L’ordre des sommets détermine la façon dont les arêtes sont reliées ; donnez donc les points dans l’ordre qui produit les arêtes souhaitées.
> - `radius` vaut 1 par défaut, ce qui est très petit ; pensez à l’agrandir selon vos besoins lors de la composition.

### RegularPolygram (dans les exemples de cette page), Star (`_send_polygon` natif), Polygram.round_corners (dans les exemples de cette page)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | requis / `5` | nombre total de sommets (coins) ; **accepte** un entier ≥3 |
| `density` | `int` | `2` | densité de connexion — relie une ligne tous les tant de points : `1` = polygone régulier, `2` = une étoile à deux pointes / une armature de pentagramme ; sur `Star`, elle ne s’applique que lorsque `inner_radius=None` |
| `radius` | `float` | `1` | (`RegularPolygram`) rayon du cercle circonscrit |
| `outer_radius` | `float` | `1` | (`Star`) rayon des sommets extérieurs |
| `inner_radius` | `float \| None` | `None` | (`Star`) rayon des sommets intérieurs ; `None` le déduit de `density` (laissez-le à `None` pour des proportions standard) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | angle de départ / rotation ; `Star` vaut `TAU/4` par défaut afin qu’une pointe soit orientée vers le haut |
| `radius` | `float` | `0.5` | (`round_corners`) rayon des coins ; **accepte** 0 ~ la moitié de l’arête la plus courte |
| `evenly_distribute_anchors` | `bool` | `False` | répartit uniformément les ancres ; **ne pas modifier** |
| `components_per_rounded_corner` | `int` | `2` | nombre de segments par coin arrondi ; **ne pas modifier** |

> **Retourne** : un objet étoile / polygone arrondi (`round_corners` renvoie **lui-même** et peut être chaîné — l’exemple l’appelle juste à la fin de la chaîne de construction). `RegularPolygram` est le générateur partagé derrière `RegularPolygon` et `Star` ; `get_vertices()` fonctionne aussi sur eux.

#### Exemple : trois étoiles, le même trapèze avec deux rayons de coins et des points aux sommets

La rangée du haut contient trois étoiles : un pentagramme doré avec un rayon intérieur donné à la main, le pentagramme **filaire** issu de `RegularPolygram(density=2)` (avec ses propres lignes croisées intégrées) et une étoile à sept pointes dont le `inner_radius=None` est laissé à `density=3` pour le déduire. La rangée du bas contient une paire de trapèzes identiques ne changeant que le rayon de `round_corners` (0,15 vs 0,55), et l’hexagone à l’extrême droite place un point jaune à chaque sommet grâce à `get_vertices()`.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Première rangée : trois étoiles ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # un pentagramme avec un rayon intérieur donné à la main
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # dessiner le pentagramme doré + la légende

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # la classe de base du pentagramme : relie un point sur deux (lignes croisées intégrées)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # dessiner le pentagramme filaire + la légende

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # étoile à sept pointes : inner_radius laissé à density pour le déduire
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # dessiner l’étoile à sept pointes + la légende

        # —— Deuxième rangée : trapèzes identiques, ne différant que par le rayon des coins ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # arrondi léger
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # dessiner le trapèze légèrement arrondi + la légende

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # arrondi prononcé
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # dessiner le trapèze fortement arrondi + la légende

        # —— get_vertices() : marquer chaque sommet ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # un hexagone vide
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # placer des points jaunes aux sommets
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # dessiner d’abord l’hexagone
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # les points jaunes aux sommets + la légende
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les trois étoiles de la rangée du haut démontrent chacune une façon de fixer la taille.

- L’étoile dorée reçoit `inner_radius=0.6` à la main (pointes plus acérées).
- Le `RegularPolygram(5, density=2)` turquoise montre le générateur lui-même (une armature filaire dont les cinq arêtes se croisent).
- L’étoile bleue a sept pointes et laisse son rayon intérieur à `density=3` pour le déduire.

Les deux trapèzes de la rangée du bas ont des **formes identiques** et ne diffèrent que par le rayon de `round_corners`, 0,15 arrondissant seulement légèrement et 0,55 arrondissant nettement. L’hexagone à l’extrême droite dessine d’abord la forme vide, puis place un point jaune à chacun des six sommets renvoyés par `get_vertices()`, vérifiant ainsi « nombre de sommets = 6 ».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> Remarque :
>
> - Avec `density=1`, `RegularPolygram` dégénère en polygone régulier (la même forme que `RegularPolygon`).
> - La `density` de `Star` ne prend effet que lorsque `inner_radius=None` — lorsque les deux sont donnés, c’est `inner_radius` qui l’emporte.
> - `round_corners` est une **méthode chaînable** (elle renvoie elle-même) ; un rayon supérieur à la moitié de l’arête la plus courte consume entièrement l’arête et déforme la forme, et le trapèze d’exemple de 1,8 de haut avec 0,55 en est déjà une démonstration proche de la limite.
> - Lorsque `RegularPolygram` / `Star` sont dessinés avec `Create`, le contour suit l’ordre des sommets ; une étoile croisée montre donc un processus d’« enfilage » — c’est normal.

---

Voir aussi : [Rectangles et polygones spéciaux](03b-Polygones-et-étoiles-2-rectangles-et-polygones-spéciaux.md) · [Opérations booléennes](05-Opérations-booléennes.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)