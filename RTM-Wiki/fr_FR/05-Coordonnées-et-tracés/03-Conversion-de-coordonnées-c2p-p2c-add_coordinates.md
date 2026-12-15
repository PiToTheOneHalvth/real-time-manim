# Conversion de coordonnées (c2p / p2c / @ / add_coordinates)

Le sujet **le plus propice aux erreurs** dans les systèmes de coordonnées : coordonnées de données ⇄ coordonnées écran. Placer n’importe quel élément (`Dot`, `Text`, `next_to`, `move_to`) repose sur cet ensemble de conversions, et calculer l’échelle à la main est une source d’erreurs.

## La sémantique de x_range et x_length

| Forme | Signification |
| --- | --- |
| `x_range=[a, b, s]` | **plage de données** `[x_min, x_max]` et **pas de graduation** `s` ; le pas décide seulement du nombre de graduations/étiquettes dessinées, il ne change pas l’échelle |
| `x_length=L` | la **longueur physique** de l’axe à l’écran (unités Manim) |
| échelle | `x_length / (b - a)`, le nombre d’unités Manim par unité de données |
| valeurs par défaut | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6` ; `NumberPlane()` → `x_length=None` (1 unité de données = 1 unité Manim) |
| tuple à deux éléments | `x_range=[0, 5]` est équivalent à `[0, 5, 1]` |
| plage sans 0 | déplace automatiquement 0 (ou l’extrémité la plus proche) vers le centre, et `c2p` calcule toujours à partir des coordonnées de données |

## coords_to_point / c2p (données → écran)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

Alias `c2p(*coords)`, et il peut aussi s’écrire `ax @ (x, y)`. La seule manière correcte de placer n’importe quel élément.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | requis | point unique `ax.c2p(1, 2)` / `ax.c2p([1, 2])` ; lot `ax.c2p([x0,x1,...], [y0,y1,...])` ; ajouter un troisième argument pour la 3D |

> **Renvoie** : un `np.ndarray` dont la forme correspond à l’entrée (un point unique est une coordonnée de scène `(3,)`).

## point_to_coords / p2c (écran → données)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

L’inverse de `c2p`, souvent utilisé pour déterminer « quel est ce point sur le graphe ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | requis | un point de scène ; vous pouvez aussi passer une liste de points `[RIGHT, [0,1,0]]` |

> **Renvoie** : un `np.ndarray` (par ex. `[4.0, 7.0]`) ; passer une liste de points renvoie un tableau 2D.

## Référence rapide de syntaxe (l’opérateur @, tableau uniquement)

```python
ax.c2p(2, 1.5)          # recommandé
ax @ (2, 1.5)           # même chose (__matmul__)
ax.p2c(point)           # inverse, recommandé
[1.0, 0.5, 0.0] @ ax    # inverse ; seul un list/tuple simple est autorisé,
                        # np.ndarray est capturé par numpy d'abord et lève une erreur -- utilisez p2c
NumberLine() @ 3        # version droite numérique : valeur -> point (c.-à-d. n2p)
```

Version polaire : `CoordinateSystem.polar_to_point(radius, azimuth)` (alias `pr2pt`), `point_to_polar(point)` (alias `pt2pr`) ; en interne, ce sont les transformations trigonométriques de `c2p`/`p2c`, voir [Coordonnées polaires et 3D](07-Coordonnées-polaires-et-3D.md) pour plus de détails.

#### Exemple : conversion `c2p`/`p2c`/`@`/par lots

Cet exemple illustre trois ensembles d’utilisation :

- le point vert est placé via `c2p`, et le résultat de la relecture `p2c` est affiché à côté.
- le point jaune illustre la forme `@` et utilise un `assert` pour une auto-vérification aller-retour.
- trois points bleus illustrent « passer deux tableaux pour convertir un lot en une fois ».

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # système de coordonnées sans flèches
        ax.add_coordinates()   # numéros de graduation
        labels = ax.get_axis_labels("x", "y")   # noms des axes
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # étiquette de description de la méthode
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # le système de coordonnées et les étiquettes apparaissent ensemble

        p = ax.c2p(2, 1.5)   # "c2p" : coordonnées de données -> coordonnées écran, la seule manière correcte de placer des éléments
        dot = Dot(p, color=GREEN)   # un point vert au résultat de c2p
        coords = ax.p2c(p)   # "p2c" : coordonnées écran -> coordonnées de données (l'inverse de c2p)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # affiche le résultat de la relecture à l'écran
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # le point vert et le texte de relecture apparaissent en fondu
        win.play(Wait(1.2))   # pause de 0,6 s pour voir le résultat de la relecture

        q = ax @ (1, -2)   # la forme "@" : équivalent à ax.c2p(1, -2)
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # auto-vérification aller-retour : p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # un point jaune au résultat de @
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # le point jaune et l'étiquette apparaissent en fondu

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # conversion par lots : passer deux tableaux de même longueur pour calculer 3 points en une fois
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # trois points bleus placés sur la diagonale
        win.play(FadeIn(dots3), run_time=0.9)   # les trois points bleus apparaissent en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le point vert est positionné par `ax.c2p(2, 1.5)` — quelle que soit l’échelle du système de coordonnées, `c2p` donne la coordonnée écran correcte. `ax.p2c(p)` inverse ensuite la coordonnée écran en `(2.0, 1.5)` et l’affiche, prouvant que les deux sont inverses. Le point jaune est placé avec `ax @ (1, -2)`, et `assert np.allclose(ax.p2c(q), [1, -2])` effectue une auto-vérification aller-retour. Enfin `ax.c2p([-3, 0, 3], [-2, 0, 2])` passe deux tableaux de même longueur et convertit les trois points de la diagonale en une seule fois — bien plus rapide qu’une boucle lors du placement d’un lot de points.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> Remarque :
>
> - La forme inverse `@` (`point @ ax`) n’accepte qu’un `list`/`tuple` simple — un `np.ndarray` est capturé par numpy et interprété comme une multiplication matricielle, ce qui lève une erreur ; utilisez toujours `p2c` pour le sens inverse.
> - La valeur de retour de `c2p` est un `np.ndarray` ; ne vous attendez pas à ce que ce soit un mobject `Point`.

## add_coordinates en détail (tableau uniquement)

Référence rapide de syntaxe pour `CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` (pour tous les détails des paramètres et des exemples, voir [02-Système-de-coordonnées-bidimensionnel-Axes](02-Système-de-coordonnées-bidimensionnel-Axes.md)) :

| Forme | Effet |
| --- | --- |
| `ax.add_coordinates()` | chaque axe utilise les numéros de graduation par défaut |
| `ax.add_coordinates(None, [0, 0.5, 1])` | l’axe x conserve sa valeur par défaut, l’axe y n’affiche que les valeurs données |
| `ax.add_coordinates(range(0, 9, 2), None)` | modifie uniquement l’axe x, l’axe y n’est pas touché |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | mappage par dictionnaire : valeur → étiquette arbitraire (une `str` devient automatiquement `MathTex`) |
| `ax.add_coordinates(..., font_size=24)` | les `**kwargs` sont transmis à `add_numbers`/`add_labels` |

Forme à trois axes (`ThreeDAxes`) : `ax.add_coordinates(x_labels, None, z_labels)` ; récupérez les étiquettes avec `ax.coordinate_labels`.

---

Voir aussi : [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Méthodes de la droite numérique](01b-Méthodes-de-la-droite-numérique-conversion-étiquettes-et-graduations.md) · [Coordonnées polaires et 3D](07-Coordonnées-polaires-et-3D.md)