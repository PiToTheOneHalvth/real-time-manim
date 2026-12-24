# Lignes et flèches (1) : segments de ligne, lignes pointillées et flèches

Les « lignes » et les « flèches » sont deux types de briques de base : la famille `Line` (lignes droites, lignes courbes, lignes pointillées, tangentes, coudes à angle droit) et la famille `Arrow` (flèches à une ou deux têtes, vecteurs). Ces classes sont toutes définies dans `mobject/geometry/line.py` et acceptent toutes des styles de remplissage et de contour (voir [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)) ; les flèches peuvent aussi changer la forme de leur pointe (voir [Pointes de flèche](02b-Lignes-et-flèches-2-la-classe-de-base-des-embouts-et-sept-formes-de-pointe-de-flèche.md)).

Sur le chemin de rendu :

- `Line` / `DashedLine` / `Arrow` utilisent le chemin natif (classes de base déjà vérifiées au rendu, 2026-10-11) ;
- `TangentLine` (`line.py:413`, une sous-classe de `Line`) utilise `_send_line` natif (`paint.py:996`) ;
- `Vector` / `DoubleArrow` (`line.py:714/819`, sous-classes d'`Arrow`) utilisent `_send_arrow` natif (`paint.py:967` ; `DoubleArrow` dispose aussi d'un `tests/test_double_arrow.py` dédié) ;
- seul `Elbow` (`line.py:465`, descendant direct de `VMobject`) retombe sur le repli générique.

Les quatre ont été rendues et vérifiées avec les deux exemples.

## Paramètres

### Line, DashedLine, TangentLine (dans `02-Lines-and-Arrows-lines.mp4`), Elbow (dans `02-Lines-and-Arrows-lines.mp4`, repli générique)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

Segments de ligne et lignes pointillées (les arguments positionnels de `DashedLine` sont les mêmes que ceux de `Line`) :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | début / fin ; **accepte** des coordonnées, ainsi qu'un `Mobject` (la ligne s'attache automatiquement à l'objet) |
| `buff` | `float` | `0` | retrait aux deux extrémités |
| `path_arc` | `float` | `0` | angle (en radians) qui courbe le segment en arc ; `0` donne une ligne droite, et le signe contrôle le sens de courbure |
| `dash_length` | `float` | `0.05` | (`DashedLine`) longueur de chaque tiret plein |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) la **fraction pleine d'une période « tiret + espace »** : `0.5` rend tirets et espaces égaux, et plus la valeur approche de 1, plus l'aspect est continu |

> **Valeurs de retour de Line / DashedLine** : un objet ligne (`Line` hérite de `VMobject`). Depuis la version 0.21, `DashedLine` n'a que les deux paramètres de tiret ci-dessus — il n'y a pas de `num_dashes=` (ne recopiez pas d'anciennes références : il est soit avalé par `**kwargs`, soit lève une erreur).

Tangentes et angles droits :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | requis | (`TangentLine`) la courbe dont on prend la tangente (tout `VMobject` fonctionne) |
| `alpha` | `float` | requis | (`TangentLine`) rapport de position le long de la courbe ; `0` correspond au début, `1` à la fin, le milieu vaut `0.5` |
| `length` | `float` | `1` | (`TangentLine`) longueur totale du segment tangent |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) pas de différenciation numérique ; **ne pas modifier** |
| `width` | `float` | `0.2` | (`Elbow`) longueur des deux courts segments |
| `angle` | `float` | `0` | (`Elbow`) rotation globale (en radians) ; `PI/2` le fait pivoter de 90° pour changer l'orientation |

> **Valeurs de retour de TangentLine / Elbow** : un objet segment droit.

#### Exemple : droite, courbe, pointillée, ainsi qu'une tangente et un angle droit

La colonne de gauche comporte quatre lignes de haut en bas : la ligne droite par défaut, un arc courbé à partir des mêmes extrémités avec `path_arc=0.6`, et une ligne pointillée sarcelle avec `dash_length=0.15` ; en haut à droite, un arc porte une tangente rouge en son milieu, et en bas à droite, deux `Elbow` sont dessinés avec `angle=0` et `angle=PI/2`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— Line : start et end + path_arc courbe la « ligne droite » ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # path_arc=0 par défaut : droite
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=1.2)   # trace la ligne droite + légende

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # mêmes extrémités, path_arc≠0 le courbe en arc
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=1.2)   # trace l'arc + légende

        # —— DashedLine : dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # tiret 0,15, fraction pleine 0,55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=1.2)   # trace la ligne pointillée + légende

        # —— TangentLine : la tangente à la courbe en alpha ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # place un arc en haut à droite
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # la tangente au milieu de l'arc (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # sous la tangente
        win.play(Create(arc), run_time=1.0)   # trace d'abord l'arc
        win.play(Create(tl), FadeIn(c4), run_time=1.2)   # puis la tangente + légende

        # —— Elbow : un coin à angle droit (angle change la direction) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # orientation d'origine
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # pivoté de 90°
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=1.0)   # les deux coudes apparaissent ensemble
        win.play(FadeIn(c5), run_time=0.8)   # fait apparaître la légende en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : l'image est divisée en trois blocs.

- Les trois lignes de la colonne de gauche partagent une même paire d'extrémités : la première utilise les valeurs par défaut (une ligne droite jaune), la deuxième ajoute seulement `path_arc=0.6` et se courbe en arc orange, et la troisième, un `DashedLine`, trace une ligne pointillée sarcelle avec `dash_length=0.15`.
- En haut à droite, un arc bleu est d'abord tracé, puis une tangente rouge de longueur 2,4 est générée au milieu de l'arc (`alpha=0.5`).
- En bas à droite, deux coudes à angle droit — l'un à l'orientation d'origine et l'autre pivoté de 90° — illustrent directement l'effet de `angle`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> Remarque :
>
> - Lorsque `start` / `end` reçoivent un `Mobject`, la ligne s'attache à l'objet (très courant pour les « lignes de connexion »).
> - Le sens de courbure de `path_arc` est déterminé par le signe — positif et négatif courbent de côtés opposés.
> - L'`alpha` de `TangentLine` est un **rapport de paramètre de courbe**, pas une coordonnée x — lorsque la courbe s'éloigne beaucoup, le « milieu » n'est pas nécessairement le milieu géométrique.
> - `Elbow` ne mesure que 0,2 de long par défaut ; c'est une petite marque d'angle, pas un axe de coordonnées.

### Arrow, Vector (dans `02-Lines-and-Arrows-arrows.mp4`), DoubleArrow (dans `02-Lines-and-Arrows-arrows.mp4`, avec un `tests/test_double_arrow.py` dédié)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) les deux premiers arguments positionnels sont `start` et `end`, c.-à-d. `Arrow(LEFT*2, RIGHT*2)` ; un `Mobject` fonctionne aussi |
| `stroke_width` | `float` | `6` | largeur de ligne (y compris la hampe) |
| `buff` | `float` | `0.25` | retrait aux deux extrémités — notez que le défaut d'`Arrow` est **0.25** (celui de `Line` est 0), donc la pointe s'arrête entièrement à l'intérieur de l'extrémité |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | borne supérieure du rapport longueur de la pointe / longueur de la flèche ; plus la flèche est courte, plus la pointe rétrécit automatiquement, **ne le réglez pas à la main** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | borne supérieure du rapport largeur de contour / longueur de flèche, pour qu'une flèche courte ne se transforme pas en « gros pâté » ; **ne le réglez pas à la main** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) direction / coordonnées de fin pointant depuis l'origine |
| `buff` | `float` | `0` | (`Vector`) retrait de départ ; par défaut, il démarre juste à l'origine |

> **Valeurs de retour** : une ligne avec une pointe de flèche. Méthodes courantes : `Arrow.scale(factor, scale_tips=True)` (indique si la pointe est mise à l'échelle en même temps), `Arrow.get_normal_vector()` ; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` renvoie une étiquette des coordonnées de fin (une `Matrix`). `DoubleArrow` accepte exactement les mêmes paramètres qu'`Arrow`, il a simplement une pointe aux deux extrémités.

#### Exemple : une flèche ordinaire, une flèche courte et épaisse, une à double tête, et une étiquette de coordonnées de vecteur

Quatre groupes de flèches :

- une `Arrow` bleue de longueur ordinaire ;
- une flèche rouge courte et épaisse — les plafonds `max_*_ratio` réduisent la pointe et limitent automatiquement la largeur de contour, de sorte que la tête et le corps restent proportionnés ;
- une `DoubleArrow` violette montrant une ligne de cote ;
- deux `Vector` en dessous, celui de droite étiquetant `(2, 1)` à côté de son extrémité avec `coordinate_label()`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— Arrow : les ratios sont contrôlés automatiquement, une ligne courte ne paraît jamais déséquilibrée vers le haut ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # longueur ordinaire
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=1.3)   # trace la flèche ordinaire + légende

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # courte et épaisse : le ratio de la pointe est plafonné automatiquement
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=1.3)   # trace la flèche courte et épaisse + légende

        # —— DoubleArrow : une pointe aux deux extrémités ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # à double tête (une ligne de cote, déplacée à droite pour faire de la place à l'étiquette de coordonnées)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=1.3)   # trace la flèche à double tête + légende

        # —— Vector : démarre à l'origine + coordinate_label étiquette les coordonnées ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # vecteur directeur (depuis l'« origine » vers la direction)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=1.3)   # trace le vecteur + légende

        v2 = Vector([2, 1, 0], color=TEAL)   # le place à l'origine : coordinate_label arrondit les coordonnées mondiales de l'extrémité
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # étiquette (2, 1) à côté de l'extrémité
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=1.0)   # trace le vecteur
        win.play(FadeIn(lab), FadeIn(c5), run_time=1.0)   # l'étiquette de coordonnées + légende
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : quatre groupes de flèches apparaissent l'un après l'autre.

- La première rangée est une flèche bleue ordinaire (`buff=0` fait que la pointe s'aligne avec l'extrémité).
- La flèche rouge de la deuxième rangée ne mesure que 3,2 de long mais reçoit `stroke_width=14` — les plafonds `max_*_ratio` réduisent la pointe et limitent automatiquement la largeur de contour, de sorte qu'elle reste équilibrée.
- La `DoubleArrow` violette en haut à droite possède une pointe aux deux extrémités et constitue le moyen standard d'annoter une « distance entre deux points ».
- Parmi les deux `Vector` en dessous, le second place une étiquette de coordonnées `(2, 1)` à côté de sa pointe de flèche avec `coordinate_label()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> Remarque :
>
> - Le `buff` d'`Arrow` vaut **0.25** par défaut (celui de `Line` vaut 0) ; pour que la pointe s'appuie exactement sur l'extrémité, écrivez explicitement `buff=0`.
> - Les deux paramètres `max_*_ratio` sont des garde-fous — c'est la seule raison pour laquelle une flèche courte et épaisse n'est pas déformée, donc **ne les réduisez pas**.
> - `Vector` naît à l'origine avec `buff=0` ; pour le déplacer, utilisez `.shift(...)` ; `coordinate_label()` renvoie une `Matrix` ordinaire, vous la placez donc vous-même avec `.next_to(...)` (c'est ce que fait l'exemple).
> - **Piège** : `coordinate_label()` étiquette les **coordonnées mondiales actuelles de l'extrémité** et les arrondit parce que `integer_labels=True` — l'exemple place délibérément le vecteur à l'origine pour que l'extrémité soit exactement `(2,1)` ; si vous faites `.shift(...)` avant d'étiqueter, c'est la coordonnée décalée qui est étiquetée (lors des tests, cette page a une fois étiqueté `(5, -2)` après `shift([2.8,-2.6])`).

---

Voir aussi : [Pointes de flèche](02b-Lignes-et-flèches-2-la-classe-de-base-des-embouts-et-sept-formes-de-pointe-de-flèche.md) · [Angles et boîtes d'appel](04-Angles-et-encadrés-d-annotation-1-angles-et-boîtes-de-surbrillance.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)