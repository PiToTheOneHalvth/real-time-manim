# Utilitaires de vecteurs et de géométrie (1) : space_ops

`utils/space_ops.py` fournit des utilitaires de géométrie pour la rotation de vecteurs, les angles, la normalisation, les centroïdes, l’échange de nombres complexes, etc. ; tous disponibles via `from manim import ...`. RTM réutilise directement l’implémentation de manim, avec un calcul numpy identique bit à bit.

Les trois exemples de cette page montrent la rotation d’un vecteur autour d’un axe, l’angle et le centroïde, ainsi que l’aire par la formule du lacet avec des sommets de polygone régulier ; tous ont été rendus dans RTM. Les fonctions restantes figurent dans le tableau récapitulatif de la seconde moitié de la page.

## Pièges de nommage (à lire en premier)

La source **ne contient pas** les noms suivants, courants dans d’autres forks/tutoriels Manim — ne les appelez pas directement :

| Peut apparaître dans les tutoriels | Forme correcte dans cette version (0.21.0) |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | à combiner vous-même : `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`) ; `Line.get_unit_vector()` est une méthode 2D de `Line` |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — faire tourner un vecteur autour d’un axe

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

Fait tourner un vecteur de `angle` radians autour de `axis`, en renvoyant un nouveau vecteur (l’original est inchangé) ; l’outil le plus courant pour « calculer une nouvelle position par angle », par ex. `rotate_vector(RIGHT, TAU/8)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | required | vecteur à faire tourner (la 2D complète automatiquement z=0 ; >3 dimensions lève `ValueError`) |
| `angle` | `float` | required | angle de rotation (radians, sens antihoraire positif) |
| `axis` | `Vector3DLike` | `OUT` | axe de rotation |

> **Retourne** : `Vector3D` (`np.ndarray`).

#### Exemple : le même vecteur tourné de 45° et 90°

En partant de `RIGHT`, une flèche grise est dessinée ; `rotate_vector(RIGHT, PI / 4)` donne une flèche jaune à 45° et `rotate_vector(RIGHT, PI / 2)` une flèche verte à 90° (arrivant exactement sur `UP`), avec deux arcs marquant les angles de rotation.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #origine des coordonnées
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #vecteur de base : RIGHT lui-même
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #dessiner d'abord la flèche de base

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #tourner de 45° dans le sens antihoraire autour de l'axe par défaut OUT
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #arc de 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #le résultat de la rotation de 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #tourner de 90° : RIGHT devient exactement UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #arc de 0 → 90° (un balayage plus grand)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #le résultat de la rotation de 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #note du bas : le vecteur d'origine est inchangé
        win.play(FadeIn(note), run_time=0.8)   #la note apparaît en fondu
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : la flèche grise `RIGHT` est le vecteur non tourné, la jaune est le résultat à 45° et la verte le résultat à 90° (`RIGHT` tourné de 90° devient exactement `UP`, pointant droit vers le haut). Les deux arcs ont des rayons différents et ne se chevauchent pas, ce qui montre clairement que `angle` est mesuré dans le sens antihoraire autour de l’axe `OUT` normal à l’écran ; après rotation, le `RIGHT` d’origine est intact — la fonction renvoie un **nouveau** vecteur.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> Remarque :
>
> - `angle` est en **radians**, pas en degrés (`45°` vaut `PI / 4` ou `45 * DEGREES`).
> - Pour tourner « autour d’un axe quelconque », passez le troisième argument `axis` ; en 3D, vous utiliserez le plus souvent `X_AXIS` / `Y_AXIS`.
> - Pour la forme matricielle, utilisez `rotation_matrix(angle, axis)`.

## Angle, angle polaire et centre : `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| Signature | Signification |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | angle entre deux vecteurs, **toujours dans `[0, π]`** (formule de demi-angle avec arctan2, numériquement stable) |
| `angle_of_vector(vector) -> float` | angle polaire du vecteur projeté sur le plan xy (`atan2`, `(-π, π]`) ; accepte aussi un ensemble de points `(2, n)` et renvoie un tableau d’angles par point |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | moyenne arithmétique des points (centroïde à poids égaux) |
| `midpoint(point1, point2)` | milieu de deux points (raccourci pour `center_of_mass([p1, p2])`) |

#### Exemple : angle entre deux vecteurs et centroïde d’un quadrilatère irrégulier

À droite, deux vecteurs rouge et bleu sont dessinés et `angle_between_vectors` mesure l’angle entre eux, marqué par un arc (la valeur est affichée à côté) ; en bas à gauche, quatre points sont reliés dans l’ordre pour former un quadrilatère irrégulier, `center_of_mass` place un point de centroïde doré, et le `midpoint` du bord inférieur place un point médian vert.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        a = Vector([2.6, 0.9, 0], color=RED)   #vecteur 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #vecteur 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #angle entre les deux vecteurs, toujours dans [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #leurs angles polaires, utilisés pour placer l'arc
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #arc entre les deux flèches
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #valeur de l'angle
        win.play(Create(a), FadeIn(la), run_time=1.0)   #dessiner d'abord v1
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #dessiner ensuite v2
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #mesurer l'angle

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #quatre points en bas à gauche (un quadrilatère irrégulier)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #relier les points dans l'ordre pour former un quadrilatère
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #quatre sommets
        com = center_of_mass(pts)   #centroïde = moyenne arithmétique des points
        star = Dot(com, radius=0.12, color=GOLD)   #point de centroïde
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #milieu du bord inférieur
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #le quadrilatère irrégulier
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #marqueur de centroïde
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #marqueur de milieu
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #la note du bas apparaît en fondu
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : une fois les deux vecteurs de droite dessinés, `angle_between_vectors` donne une valeur en radians (`0.808 rad` à l’écran, l’étiquette étant déplacée dans l’espace entre les vecteurs pour ne plus recouvrir l’arc, le vecteur `v1` ni les étiquettes), et les angles de début et de fin de l’arc sont placés à l’aide de `angle_of_vector` pour mesurer l’angle polaire de chaque vecteur — l’angle reste dans `[0, π]`, donc l’ordre n’a pas d’importance. Les quatre points rouges en bas à gauche forment un quadrilatère irrégulier ; le `center_of_mass` doré tombe au « centre de gravité » (la moyenne arithmétique des quatre points, étiquette dans l’espace à gauche du quadrilatère) et le `midpoint` vert se place exactement au milieu du bord inférieur (étiquette déplacée à l’extérieur, sous la forme) — le centroïde fonctionne aussi pour les formes irrégulières.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> Remarque :
>
> - Ces fonctions prennent toutes des **tableaux numpy** — pour un mobject comme `Vector`, appelez d’abord `.get_end()` pour obtenir les coordonnées.
> - `angle_of_vector` ne considère que le plan xy (la composante z est ignorée) ; pour un angle 3D, utilisez toujours `angle_between_vectors`.

## Polygones : `regular_vertices` / `shoelace` / `shoelace_direction`

| Signature | Signification |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | génère `n` sommets régulièrement espacés sur un cercle de rayon `radius`, en renvoyant `(tableau des sommets, angle de départ)` ; quand `start_angle=None`, un `n` pair commence à 0 et un `n` impair à 90° |
| `shoelace(x_y) -> float` | formule du lacet pour l’aire **signée** ; doit recevoir un `np.array`, et l’implémentation est `np.trapezoid(y, x)` — elle **n’ajoute pas automatiquement l’arête de fermeture**, donc pour un polygone fermé, ajoutez vous-même le premier point à la fin |
| `shoelace_direction(x_y) -> str` | indique si l’enroulement est `"CW"` ou `"CCW"` (convention amont : aire positive → `"CW"`) |

#### Exemple : aire d’un pentagone régulier et d’un carré dans le sens horaire

À gauche, `regular_vertices(5, radius=1.4, start_angle=PI / 2)` récupère les sommets du pentagone et les relie ; après avoir fermé manuellement la boucle, `shoelace` donne l’aire signée (`-4.660` affiché) et `shoelace_direction` donne `CCW`. À droite, un carré ordonné dans le sens horaire « bas-gauche → haut-gauche → haut-droit → bas-droit » donne `4.0` et `CW` de la même manière — inversez l’ordre des sommets et le signe de l’aire s’inverse avec lui.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #sommets d'un pentagone régulier de rayon 1,4 + angle de départ
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #moitié gauche : pentagone régulier
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #points sur les cinq sommets
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #titre de la figure de gauche
        area = shoelace(np.array(list(verts) + [verts[0]]))   #formule du lacet : aire signée (fournir np.array, ajouter le premier point pour fermer)
        dire = shoelace_direction(np.array(verts))   #sens d'enroulement : "CW" ou "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #valeur de l'aire
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #direction
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #le pentagone entier apparaît
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #les lignes d'aire et de direction

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #moitié droite : un carré ordonné dans le sens horaire
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(bas-gauche → haut-gauche → haut-droit → bas-droit)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #titre de la figure de droite
        sarea = shoelace(np.array(sq + [sq[0]]))   #ordre horaire + premier point fermé → l'aire signée est positive
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #le carré dans le sens horaire
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #son aire et sa direction
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #note du bas : doit être fermé, doit être np.array
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : à gauche, `regular_vertices` produit les cinq sommets du pentagone ; après les avoir reliés, ajouter à nouveau le premier point permet à `shoelace` de calculer l’aire complète (`-4.660`, exactement l’opposé de `½·n·r²·sin(2π/n)`). À droite, le carré reçoit délibérément ses sommets dans l’ordre horaire, si bien que l’aire devient le `4.0` positif et que `shoelace_direction` indique `CW`. Ensemble, les deux exemples donnent la conclusion : la **valeur absolue** de l’aire est la taille du polygone et le **signe** est décidé par le sens d’enroulement. Les lignes d'aire et de direction des deux colonnes sont alignées sur une ligne de base commune plus bas, et la note du bas reste dans une marge de sécurité, de sorte que les deux lignes `shoelace_direction` et la note ne se chevauchent plus.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> Remarque : les deux pièges sont rencontrés dans l’exemple.
>
> - Passer une `list` Python simple à `shoelace` lève `TypeError` (il faut un `np.array`), et elle **ne ferme pas automatiquement** (le premier point doit être ajouté manuellement à la fin, sinon la contribution de la dernière arête manque).
> - `shoelace_direction` ne regarde que le signe, donc peu importe que le point de fermeture soit fourni.

## Autres fonctions de `space_ops` (tableau récapitulatif)

Y compris les matrices de rotation, l’alignement sur l’axe Z, l’échange de nombres complexes et les outils peu fréquents (les paramètres et valeurs par défaut sont intégrés dans les signatures et descriptions) :

| Signature | Signification |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | matrice de rotation 3×3 autour d’un axe quelconque (utilise `Rotation.from_rotvec` de scipy) ; `homogeneous=True` renvoie une forme homogène 4×4, `axis` est d’abord normalisé |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | renvoie une matrice SO(3) `M` telle que `M @ [0,0,1] = normalize(vector)` ; oriente n’importe où les faces/cercles/cônes « par défaut sur Z », utilisée dans `Cube.generate_points` pour placer ses 6 faces |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | normalise en un vecteur unitaire ; pour un vecteur nul, renvoie `fall_back` (par défaut, tout à zéro) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | fait tourner `start_vect` de `TAU/n` à chaque fois pour obtenir `n` directions régulièrement espacées (par défaut 4 = haut, droite, bas, gauche) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | complexe → point 3D : `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | point 3D → complexe (deux premières composantes uniquement) |
| `complex_func_to_R3_func(complex_func) -> Callable` | enveloppe une fonction complexe dans une fonction 3D directement utilisable par `ParametricFunction`/`Surface` (pratique pour tracer `e^z`, `z²`) |
| `norm_squared(v) -> float` | carré de la longueur du vecteur (sans racine carrée) |
| `cross(v1, v2) -> Vector3D` | produit vectoriel 3D (`np.cross` écrit à la main) |
| `rotation_about_z(angle) -> np.ndarray` | matrice de rotation 3×3 autour de Z |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | transposée (rotation inverse) d’une matrice de rotation |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | quaternion → matrice de rotation |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | quaternion → matrice de rotation transposée |
| `normalize_along_axis(array, axis) -> np.ndarray` | normalisation sur place le long d’un axe donné |
| `quaternion_mult(*quats)` | produit de Hamilton de quaternions ; sans argument, renvoie l’identité `[1,0,0,0]` |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | angle + axe → quaternion |
| `angle_axis_from_quaternion(quaternion)` | quaternion → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | conjugué de quaternion (opposé de la partie imaginaire) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | normale unitaire au plan défini par deux vecteurs ; `DOWN` en cas de dégénérescence |
| `line_intersection(line1, line2) -> np.ndarray` | intersection de deux droites du **plan xy** (chacune définie par deux points) ; des droites parallèles ou une composante z lèvent une exception |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | points les plus proches de deux droites de l’espace (ou demi-droites) ; prend en charge les tableaux par lots |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | les deux extrémités de la médiatrice d’une ligne définie par deux points (la normale peut être spécifiée) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` azimut, `phi` polaire) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | nombre d’enroulement d’un polygone autour de l’origine (1 = contient l’origine) |
| `cross2d(a, b)` | produit vectoriel/déterminant 2D ; prend en charge les lots `(n,2)` |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | génère une matrice en bande de 0/1 (1 près de la diagonale) |
| `earclip_triangulation(verts, ring_ends) -> list` | indices de triangulation par découpe d’oreilles pour des polygones avec trous (algorithme interne, pour les remplissages/maillages) |

Non illustré : `rotation_matrix` / `rotation_about_z` / `z_to_vector` / la famille des quaternions / `normalize` / `norm_squared` / `cross` / `cross2d` et autres fonctions matricielles purement numpy — leur sortie est constituée de nombres ou de tableaux, correspondant bit à bit à l’exemple de rotation et au tableau trigonométrique, sans visuel autonome.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — visuellement identiques à « deux droites, un point d’intersection », avec des valeurs lues directement dans les coordonnées.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — échanges de systèmes de coordonnées ; visuellement équivalents à « le point reste en place ».

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — algorithmes internes ou outils peu fréquents sans sémantique visuelle autonome.

---

Voir aussi : [Utilitaires de chemins et de séquences](04b-Chemins-de-transformation-et-utilitaires-de-séquences-paths-simple_functions-iterables.md) | [Directions et constantes](03-Directions-et-constantes-mathématiques.md)