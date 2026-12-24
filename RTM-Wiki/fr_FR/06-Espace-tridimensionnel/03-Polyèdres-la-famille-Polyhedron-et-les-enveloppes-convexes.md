# Polyèdres : la famille Polyhedron et les enveloppes convexes

Tous les polyèdres héritent de `Polyhedron` (`VGroup`) : en interne, `.faces` sont les polygones des faces, auxquels s’ajoute un `.graph` dont les sommets sont des `Dot3D` ; les deux sont reliés par un updater — faites glisser `polyhedron.graph[v]` et tout le solide se déforme avec lui.

Cette page couvre le polyèdre personnalisé `Polyhedron`, les quatre solides de Platon `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron`, et l’enveloppe convexe automatique `ConvexHull3D`.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

Un polyèdre convexe défini par une « table de coordonnées de sommets + table d’indices de faces » (l’idée derrière les fichiers OFF) : les sommets de chaque face sont refermés automatiquement du premier au dernier dans l’ordre de la liste.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | requis | liste des coordonnées de sommets ; l’indice est le numéro du sommet |
| `faces_list` | `list[list[int]]` | requis | quels indices de sommets composent chaque face |
| `faces_config` | `dict` | `{}` | paramètres de construction des `Polygon` de face ; `{"fill_opacity": 0.5, "shade_in_3d": True}` est injecté par défaut |
| `graph_config` | `dict` | `{}` | paramètres de construction du `Graph` des sommets ; `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` est injecté par défaut |

> **Retourne** : aucun (construit une instance). Vous pouvez accéder directement à `.faces` (un `VGroup` de faces) et `.graph` (un `Graph`), ainsi qu’à `.layout` et `.edges`.

#### Exemple : variations de `Polyhedron`

Une pyramide à base carrée de 5 sommets écrite à la main (4 faces latérales + 1 base) ; la 3e face latérale est colorée en jaune et le sommet en rouge, puis `graph[4].animate` déplace le sommet — l’updater entraîne la déformation de tout le solide.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # câblage de sécurité : animate est joué directement par win.play (seules les méthodes de scène comme move_camera appellent réellement self.play)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # titre de l’exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l’écran
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 sommets de base + 1 sommet
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 faces latérales + 1 base
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # config des faces : bleu translucide
        )
        pyramid.shift(LEFT * 2)   # décaler l’ensemble vers la gauche pour laisser de la place à la déformation
        pyramid.faces[2].set_color(YELLOW)   # recolorer la 3e face (une face latérale)
        pyramid.graph[4].set_color(RED)   # colorer le sommet apical
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # confirmer la structure dans la console
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la face et le sommet colorés
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # déplacer le sommet : l’updater déforme tout le solide
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il construit d’abord une pyramide à base carrée bleue translucide à partir des tables de sommets et de faces, puis la décale vers la gauche pour laisser de la place à la déformation ; il colore `faces[2]` en jaune et `graph[4]` (le sommet) en rouge, et affiche les nombres de faces et de sommets pour confirmer la structure. Après une pause de 1,5 s en vue oblique, `graph[4].animate.shift(...)` déplace le sommet vers le bas à droite pendant 1,7 s — comme les faces suivent les sommets via l’updater, toute la pyramide s’affaisse en temps réel en un cône oblique.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> Remarque :
>
> - **Testé le 2026-10-17** : une animation `.animate` telle que `graph[4].animate.shift(...)` est construite par `_AnimationBuilder` et jouée directement avec `win.play(builder)` ; elle ne rappelle **pas** `self.play` — le `self.play = win.play` de la première ligne est un câblage de sécurité (ce qui appelle réellement `self.play` est une méthode de scène comme `move_camera`, que cet exemple n’utilise pas).
> - Les indices dans `faces_list` renvoient à l’ordre de `vertex_coords` ; une erreur donne des faces cassées qui s’auto-intersectent.
> - `fill_color` passe par `faces_config` (un paramètre de `Polygon`), et non par le piège `set_color` d’une Surface.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

Les quatre solides de Platon (4 / 8 / 20 / 12 faces), tous des préréglages `Polyhedron` ; ils prennent également en charge l’accès à `.graph` / `.faces` et la déformation des sommets.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | longueur d’arête |
| `**kwargs` | `Any` | — | transmis à `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Exemple : les quatre solides de Platon

Tétraèdre / octaèdre / icosaèdre / dodécaèdre alignés, avec un sommet de l’octaèdre coloré en rouge et une face en jaune, puis une orbite de 90° pour montrer les quatre formes.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc le câbler d’abord à la fenêtre
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # titre de l’exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l’écran
        solids = VGroup(
            Tetrahedron(edge_length=1),      # tétraèdre à 4 faces
            Octahedron(edge_length=1),       # octaèdre à 8 faces
            Icosahedron(edge_length=0.9),    # icosaèdre à 20 faces
            Dodecahedron(edge_length=0.7),   # dodécaèdre à 12 faces
        ).arrange(RIGHT, buff=1.2)   # disposer de gauche à droite sur une ligne
        solids.to_edge(DOWN, buff=1.4)   # abaisser un peu pour laisser de la place au titre
        octa = solids[1]   # prendre l’octaèdre pour illustrer l’accès aux attributs
        octa.graph[0].set_color(RED)   # colorer un sommet (graph est le Graph des sommets)
        octa.faces[2].set_color(YELLOW)   # colorer une face (faces est le VGroup des faces)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir les quatre solides
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il dispose les quatre solides de Platon en ligne le long du bas de l’image avec une longueur d’arête décroissante et ajoute une étiquette au sol ; il prend ensuite le deuxième (l’octaèdre) pour illustrer l’accès à la structure — `graph[0]` est coloré en rouge et `faces[2]` en jaune. Après une pause de 1,5 s en vue oblique, il effectue une orbite de 90°, montrant la forme quasi sphérique de l’icosaèdre et le décalage d’ombrage des grandes faces pentagonales du dodécaèdre pendant la rotation.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> Remarque : à `edge_length` égal, les quatre solides diffèrent beaucoup en taille visuelle (nombres de sommets différents), c’est pourquoi l’exemple le réduit pour les garder équilibrés. `graph` est un `Graph` et `faces` est un `VGroup`, accessible par index entier ; les sommets sont par défaut des `Dot3D` et les arêtes n’ont pas de contour par défaut (`stroke_opacity: 0`), donc la coloration n’apparaît que sur les points et les faces.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

Étant donné un ensemble de points 3D, calcule automatiquement l’enveloppe convexe sous forme de `Polyhedron` (sommets + faces + arêtes entièrement déterminés), pour visualiser la « forme englobée par des points dispersés ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*points` | `Point3D` | requis | les points qui participent à l’enveloppe (arguments positionnels, pas une liste) |
| `tolerance` | `float` | `1e-5` | tolérance numérique de quickhull |
| `**kwargs` | `Any` | — | transmis à `Polyhedron` (`faces_config`, `graph_config`, …) |

#### Exemple : `ConvexHull3D` calcule une enveloppe convexe

6 points dispersés (marqués par de petites sphères rouges), automatiquement englobés dans une enveloppe convexe verte translucide, puis une orbite de 90° pour montrer l’enveloppe.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc le câbler d’abord à la fenêtre
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # titre de l’exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l’écran
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 points 3D
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # calculer automatiquement l’enveloppe convexe sous forme de polyèdre
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # marquer les points d’origine avec de petites sphères rouges
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir l’enveloppe convexe
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il disperse 6 points dans l’espace et les marque avec de petites sphères rouges ; `ConvexHull3D(*pts)` calcule en une étape l’enveloppe qui les englobe tous (vert translucide, avec les points rouges intérieurs visibles), plus une étiquette au sol. Après une pause de 1,5 s en vue oblique, il effectue une orbite de 90°, et de côté on voit l’enveloppe « épouser » les points les plus externes et bomber, tandis que les points intérieurs sont enveloppés derrière les faces translucides.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> Remarque :
>
> - `ConvexHull3D` prend des arguments positionnels (`ConvexHull3D(*pts)`) ; ne passez pas une seule liste.
> - Avec moins de 4 points, ou si tous les points sont coplanaires, aucune enveloppe solide ne peut être calculée et le résultat dégénère ; laissez `tolerance` à sa valeur par défaut, sauf si l’ensemble de points est numériquement mal conditionné.

---

Voir aussi : [Surfaces](02-Surfaces-3D-Surface-Sphere-Torus.md) · [Utilitaires 3D](04-Fonctions-utilitaires-3D-three_d_utils.md)