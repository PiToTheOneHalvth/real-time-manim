# Fonctions utilitaires 3D (three_d_utils)

`mobject/three_d/three_d_utils.py` est un ensemble de fonctions utilitaires au niveau du module qui extraient les coordonnées du coin de départ/d'arrivée d'un `VMobject`, ses points de départ/d'arrivée de dégradé, ainsi que la normale unitaire en tout point d'ancrage ; toutes sont importables directement via `from manim import ...`.

Ces fonctions n'ont de sens que pour une **face 3D unique** (un seul `VMobject`) : passer une coque `VGroup` telle que `Cube` ou `Sphere` dégénère (les coins retombent sur `ORIGIN`, les normales sur `UP`), il faut donc d'abord prendre une sous-face comme `cube[i]`, puis l'interroger.

## Coins de départ/d'arrivée et points de départ/d'arrivée du dégradé

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

Quatre fonctions d'interrogation de coin/extrémité : les coordonnées du coin de départ (index de `points` toujours 0) et du coin d'arrivée (index `((len(points)-1)//6)*3`), cet index lui-même, et les points de départ/d'arrivée du dégradé (qui sont égaux aux coins de départ/d'arrivée, pour les dégradés `set_stroke`/`set_fill`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | requis | la face vectorielle 3D à interroger (une seule face, pas une coque `VGroup`) |

> **Retours** : les fonctions qui renvoient des coordonnées renvoient un `Point3D` (`np.ndarray`) ; `get_3d_vmob_end_corner_index` renvoie un index `int` ; pour un `vmob` vide, les fonctions de coin renvoient `ORIGIN`. Il existe aussi `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`, qui renvoie toujours 0 — voir « Non démontré » à la fin de la page.

#### Exemple : coins de départ/d'arrivée et marqueurs de normales

Prend une face d'un cube translucide, marque son coin de départ (sphère rouge) et son coin d'arrivée (sphère jaune), et affiche les extrémités du dégradé ainsi que les normales de départ/d'arrivée dans la console.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, il faut donc d'abord le brancher sur la fenêtre
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # épingler le titre à l'écran
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # cube translucide
        face = cube[0]   # prendre une face (un seul VMobject ; ces fonctions n'ont de sens que pour elle)
        p0 = get_3d_vmob_start_corner(face)   # coordonnées du coin de départ (l'index est toujours 0)
        p1 = get_3d_vmob_end_corner(face)   # coordonnées du coin d'arrivée
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # points de départ/d'arrivée du dégradé = coins de départ/d'arrivée
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # normale unitaire au coin de départ
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # normale unitaire au coin d'arrivée
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # afficher les résultats des requêtes dans la console
        print("gradient:", g0, g1)   # les points de départ/d'arrivée du dégradé ne sont que les coins de départ/d'arrivée
        print("normals:", n0, n1)   # normales unitaires aux coins de départ/d'arrivée
        d0 = Dot3D(p0, radius=0.09, color=RED)   # une sphère rouge marque le coin de départ
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # une sphère jaune marque le coin d'arrivée
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # flèche de normale au coin de départ
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # flèche de normale au coin d'arrivée
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir les marqueurs
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s puis fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il construit un cube translucide, en prend la première face avec `cube[0]` (un seul `VMobject`), récupère le coin de départ `p0`, le coin d'arrivée `p1`, les points de départ/d'arrivée du dégradé et les normales unitaires de départ/d'arrivée, puis les affiche dans la console.

À l'écran, une sphère rouge marque le coin de départ et une sphère jaune le coin d'arrivée, et une flèche verte est tracée depuis chaque coin le long de sa normale. Une orbite de 90° montre que les deux flèches de normale pointent toujours perpendiculairement hors de la face — le sens intuitif d'une « normale locale à la face ».

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> Remarque :
>
> - Dans la sortie console, `end idx: 6` — l'index du coin d'arrivée est calculé sur le tableau `points` (`((len-1)//6)*3`), et non sur un numéro de face/sommet ; ne l'utilisez donc pas comme `faces[6]`.
> - Les deux coordonnées renvoyées par les points de départ/d'arrivée du dégradé sont exactement les coins de départ/d'arrivée (`g0 == p0`) ; c'est une entrée de commodité préparée pour des interfaces du type « dégradé le long de la direction départ→arrivée ».

## Requêtes de normale unitaire

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

Récupère la normale unitaire à n'importe quelle position via un index d'ancrage ; les deux fonctions d'enrobage pour le départ et l'arrivée équivalent à passer toujours 0 / l'index du coin d'arrivée. La normale provient de la normale d'ombrage 3D de la face à cet endroit, et retombe sur `UP` lorsque `vmob` est vide.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | requis | la face 3D unique à interroger |
| `point_index` | `int` | requis (uniquement pour `get_3d_vmob_unit_normal`) | l'index de l'ancrage dans le tableau `points` |

> **Retours** : `Vector3D` (un vecteur direction unitaire, `np.ndarray`).

#### Exemple : `get_3d_vmob_unit_normal` à un indice d'ancrage

Prend les ancrages de départ / milieu / arrivée d'une face latérale de cube et trace à chacun une flèche verte de normale perpendiculaire à la face.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, il faut donc d'abord le brancher sur la fenêtre
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # épingler le titre à l'écran
        face = Cube(side_length=2)[1]   # utiliser une autre face (une face latérale) pour échantillonner plusieurs ancrages
        end_idx = get_3d_vmob_end_corner_index(face)   # index du coin d'arrivée dans points
        idxs = [0, end_idx // 2, end_idx]   # les trois ancrages : départ / milieu / arrivée
        arrows = VGroup()
        for i in idxs:   # tracer une flèche de normale à chaque ancrage
            p = face.points[i]   # coordonnées de l'ancrage
            n = get_3d_vmob_unit_normal(face, i)   # récupérer la normale unitaire via l'index d'ancrage
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # insérer les trois indices dans l'étiquette
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir les trois flèches de normale
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s puis fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il ne prend qu'une seule face latérale du cube (sans le cube entier), utilise `get_3d_vmob_end_corner_index` pour calculer l'index du coin d'arrivée, puis prend les ancrages de départ / milieu / arrivée, récupère la normale unitaire à chacun et trace une flèche verte, les trois indices étant affichés dans l'étiquette. Les trois flèches sont toutes perpendiculaires au même plan et pointent dans la même direction ; une orbite de 90° sur le côté confirme qu'elles sont bien « attachées à la face » et tournent avec elle.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> Remarque :
>
> - L'index utilisé pour `face.points[i]` et le `point_index` de `get_3d_vmob_unit_normal` sont le même index dans le tableau `points` ; des indices hors limites ou impairs (points de contrôle de Bézier) peuvent donner une normale géométriquement dénuée de sens.
> - Sur une face plane, les normales de départ/milieu/arrivée sont presque identiques (la normale d'un plan est constante) ; pour voir la normale varier, il faut une face de surface courbe.

Non démontré :

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — elle renvoie toujours `0`, sans paramètre à faire varier et sans image qui change ; même sur la console, ce n'est qu'un seul 0, une vidéo ne se justifie donc pas.
- Ce groupe de fonctions relève du pur calcul (on lui donne un `VMobject`, elle renvoie un `ndarray`) ; les sphères rouge/jaune et les flèches vertes de l'image sont le résultat dessiné de leurs valeurs de retour — les fonctions elles-mêmes ne participent pas au rendu.
- Les appeler directement sur une coque `VGroup` comme un `Cube` ou une `Sphere` entière dégénère : un `VGroup` n'a pas de `points` propres, donc les coins retombent sur `ORIGIN` et les normales sur `UP` — il faut d'abord prendre une face unique comme `cube[i]`, comme le font les exemples.

---

Voir aussi : [Polyèdres](03-Polyèdres-la-famille-Polyhedron-et-les-enveloppes-convexes.md) · [Surfaces](02-Surfaces-3D-Surface-Sphere-Torus.md)