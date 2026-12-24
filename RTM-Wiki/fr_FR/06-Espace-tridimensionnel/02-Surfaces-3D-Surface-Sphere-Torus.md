# Surfaces 3D : Surface, Sphere, Torus

`Surface` est le point d'entrée général pour les surfaces paramétriques ; `Sphere` / `Torus` (ainsi que [Cone / Cylinder](01b-Objets-3D-de-base-2-segments-de-droite-flèches-et-solides-de-révolution.md)) sont toutes ses sous-classes. Recolorer chaque sous-classe de `Surface` sur cette page nécessite d'appeler **`.set_color(...)` après la construction** — le paramètre de constructeur `color=` est ignoré en amont et n'a aucun effet (voir la remarque dans chaque section).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

Définissez une surface avec `func(u, v) -> (x, y, z)` ; elle est découpée en `resolution` cellules de damier. Avec des axes, on écrit généralement `lambda u, v: axes.c2p(...)`.

Deux méthodes sont couramment utilisées pour la coloration : `set_fill_by_checkerboard(*colors, opacity=None)` fait alterner les couleurs selon `(u_index + v_index) % n`, et `set_fill_by_value` applique un dégradé selon la valeur d'une coordonnée.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | requis | équation paramétrique renvoyant une coordonnée 3D |
| `u_range` | `tuple[float,float]` | `(0, 1)` | intervalle pour u |
| `v_range` | `tuple[float,float]` | `(0, 1)` | intervalle pour v |
| `resolution` | `int \| Sequence[int]` | `32` | un int définit à la fois u et v ; passer `(u_res, v_res)` les définit séparément ; **déconseillé** de définir une valeur élevée — le nombre de faces croît en `u_res × v_res`, tout comme le temps de rendu |
| `surface_piece_config` | `dict` | `{}` | config supplémentaire pour chaque face |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | couleur de remplissage des faces (écrasée par `checkerboard_colors` ; pour l'utiliser, désactivez d'abord le damier) |
| `fill_opacity` | `float` | `1.0` | opacité |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | couleurs alternées du damier ; passez `False` pour désactiver le damier |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | couleur de contour de chaque face |
| `stroke_width` | `float` | `0.5` | largeur de contour |
| `should_make_jagged` | `bool` | `False` | fait passer les ancres de Bézier de lisses à polyligne (aspect dentelé) |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | facteur d'échelle des ancres d'échantillonnage (à laisser tel quel) |
| `**kwargs` | `Any` | — | transmis à `VGroup` ; `color=` est ignoré ici (voir la remarque) |

#### Exemple : variations de `Surface`

Une surface paramétrique en rampe spirale, avec damier bleu par défaut ; à mi-parcours, `set_fill_by_checkerboard` la recolore sur place en un schéma vert/jaune, puis elle effectue une orbite de 90°.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # épingle le titre à l'écran
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # équation paramétrique d'une rampe spirale
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u effectue un tour complet, v couvre le rayon intérieur/extérieur
                       resolution=(16, 8))   # basse résolution : réduit le temps de rendu tout en gardant les faces lisibles
        self.add(surf)   # ajoute la surface à la scène
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # définit une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir le damier bleu par défaut
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # méthode : recolore le damier sur place
        win.play(Wait(1.2))   # pause de 0,6 s pour voir les nouvelles couleurs
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # anime une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il définit une rampe spirale avec `lambda u, v` — `u` effectue un tour complet en réglant l'azimut tandis que la hauteur augmente en `u * 0.5`, et `v` règle la longueur du segment radial depuis le rayon intérieur 0,3 jusqu'au rayon extérieur 1,8. Avec `resolution=(16, 8)`, elle est découpée en cellules de basse résolution, de sorte que les cellules restent clairement lisibles et le rendu reste rapide.

Elle marque une pause de 1,5 s pour montrer le damier bleu par défaut, puis `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` la recolore sur place en un schéma alterné vert/jaune (en marquant une pause de 1,2 s), et effectue enfin une orbite de 90° pour montrer la forme 3D de la rampe.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> Remarque :
>
> - `resolution` est le premier levier sur le temps de rendu : nombre de faces = `u_res × v_res`, chaque cellule étant un polygone indépendant. Une surface illustrative en `(16, 8)` (128 cellules) suffit à lire la structure ; la valeur par défaut `32` (1024 cellules) est nettement plus lente.
> - **Ne vous appuyez pas** sur `Surface(..., color=...)` pour recolorer : `Mobject.__init__` applique `color=` en premier et les faces du damier sont générées ensuite, donc la couleur est écrasée (comportement amont, identique dans les deux moteurs) ; recolorez avec `set_fill_by_checkerboard(...)` ou `.set_fill(...)`.

### Paramètres de `set_fill_by_value`

Colore la surface selon la valeur d'une coordonnée (un dégradé) ; non illustré dans les exemples (il faut un `ThreeDAxes` pour revenir aux coordonnées de données — usage avancé) :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | requis | utilisé pour ramener les coordonnées des points aux coordonnées de données |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | jeu de couleurs ; la forme avec tuples permet de personnaliser les pivots |
| `axis` | `int` | `2` | axe dont la valeur colore la surface : 0=x, 1=y, 2=z |
| `colors` | (`**kwargs` alias) | - | équivalent à `colorscale` ; vous pouvez n'en passer qu'un des deux |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

Une sphère standard ; modifiez `u_range` (azimut) / `v_range` (angle polaire) pour découper une calotte sphérique, un hémisphère, etc.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | centre |
| `radius` | `float` | `1` | rayon |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | résolution d'échantillonnage ; identique à `Surface`, **déconseillé** de définir une valeur élevée |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | plage d'azimut |
| `v_range` | `tuple[float,float]` | `(0, PI)` | plage d'angle polaire (0 = direction du pôle Nord) ; `v_range=(0, PI/2)` découpe l'hémisphère supérieur |
| `**kwargs` | `Any` | — | transmis à `Surface` ; `color=` n'a aucun effet, recolorez avec `.set_color(...)` (`Dot3D` fait exactement cela en interne) |

#### Exemple : variations de `Sphere`

Une sphère complète vs l'hémisphère supérieur (calotte sphérique) découpé par `v_range=(0, PI/2)`, avec une orbite de 90° pour montrer la frontière de coupe.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # épingle le titre à l'écran
        full = Sphere(radius=1, resolution=(24, 12))   # sphère complète : u effectue un tour complet, v du pôle Nord au pôle Sud
        full.shift(LEFT * 2.5)   # place-la à gauche
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range découpe l'hémisphère supérieur
        half.set_color(RED)   # recolore : le paramètre "color=" d'une sous-classe de Surface n'a aucun effet ; appelez set_color après la construction
        half.shift(RIGHT * 2.5)   # place-la à droite
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définit une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la forme de la calotte sphérique
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anime une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : à gauche, une sphère complète (`v_range` vaut par défaut `(0, PI)`, du pôle Nord au pôle Sud en un seul balayage) ; celle de droite resserre `v_range` à `(0, PI/2)` — l'angle polaire n'atteint que l'équateur, produisant l'hémisphère supérieur rouge (une calotte sphérique) dont le dessous ouvert laisse faiblement voir l'intérieur. Lors de l'orbite de 90°, la frontière de coupe (le cercle de l'équateur) est clairement visible.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> Remarque : le 0 de `v_range` est la direction du **pôle Nord** ; `(0, PI/2)` est l'hémisphère supérieur et `(PI/2, PI)` l'inférieur. `Sphere(..., color=RED)` n'a aucun effet (`color=` est ignoré en amont, identique dans les deux moteurs) — appelez `.set_color(RED)` après la construction, ce que fait exactement `Dot3D` en interne.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

Un anneau/tore en forme de bouée ; `major_radius` est le rayon de l'anneau et `minor_radius` le rayon du tube.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | grand rayon (rayon de l'anneau) |
| `minor_radius` | `float` | `1` | petit rayon (rayon du tube) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | plage d'angle autour de l'anneau (tronquez un segment pour obtenir un « tube courbé ») |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | plage d'angle autour du tube (coupez en deux pour obtenir un demi-tube) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | résolution d'échantillonnage ; identique à `Surface`, **déconseillé** de définir une valeur élevée |
| `**kwargs` | `Any` | — | transmis à `Surface` ; `color=` n'a aucun effet, recolorez avec `.set_color(...)` |

#### Exemple : variations de `Torus`

Un anneau complet vs le demi-tube découpé par `v_range=(0, PI)` (tranché en deux sur la section du tube), avec une orbite de 90° pour montrer la section.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # épingle le titre à l'écran
        full = Torus(major_radius=1.6, minor_radius=0.5)   # anneau complet par défaut : rayon de l'anneau 1,6, rayon du tube 0,5
        full.shift(LEFT * 2.5)   # place-le à gauche
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range découpe la moitié du tube
        half.set_color(GREEN)   # recolore : le paramètre "color=" d'une sous-classe de Surface n'a aucun effet ; appelez set_color après la construction
        half.shift(RIGHT * 2.5)   # place-le à droite
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # définit une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la section du demi-tube
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # anime une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : à gauche, un tore complet réduit (rayon de l'anneau 1,6, rayon du tube 0,5) ; celui de droite utilise `v_range=(0, PI)` pour diviser par deux l'angle autour du tube, ouvrant le tube vert le long de sa section longitudinale afin que la section de paroi du tube soit visible. Une orbite de 90° sur le côté rend la différence entre les deux formes évidente.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> Remarque :
>
> - Pour `Torus`, `u` parcourt l'anneau et `v` le tube : tronquer `u_range` donne un « segment de tube courbé », tronquer `v_range` donne un « tube ouvert » — ne les intervertissez pas.
> - La valeur par défaut `major_radius=3` est plus large que l'image ; réduisez-la à votre scène lorsque vous l'utilisez réellement.
> - Le recolorage est identique à celui de `Sphere` : seul `.set_color(...)` fonctionne.

## Maillage de profondeur : `MeshBatch` (avancé)

Les faces de `Surface` sont peintes dans l'ordre du peintre par défaut. Cet ordre ne permet pas de résoudre une surface qui se croise elle-même ou un bord qui traverse une face. `MeshBatch` envoie plutôt des quads dans le tampon de profondeur du GPU.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # ouvre une fenêtre RTM
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), coordonnées monde
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # soumis à chaque image
        win.play(Wait(0.8))
        win.close()
```

Le quad orange se trouve à `z = 0.6` et le bleu à `z = -0.6` ; le test de profondeur fait que l'orange occulte le bleu. Pour l'utiliser avec une `Surface`, placez les quatre coins de chaque face dans `quads`.

### `MeshBatch`

| Membre | Signification |
| --- | --- |
| `MeshBatch()` | lot vide |
| `append(quads, colors)` | ajoute des quads ; renvoie self |
| `quads` | `(Q, 4, 3)` float, quatre coins en coordonnées monde |
| `colors` | `(Q, 4, 4)` float, RGBA par coin en 0–1 |
| `build_vertices(viewport, width, height)` | appelé par la fenêtre à chaque image ; projette vers NDC + profondeur (rarement appelé à la main) |

Précalculez une `Surface` plate au lieu d'écrire des quads à la main :

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # le maillage porte des couleurs plates
surf.set_stroke(width=0)             # le maillage ne trace pas de contour des faces
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| Membre | Signification |
| --- | --- |
| `MeshBatch.from_surface(surface)` | précalcule chaque face dans un seul lot indexé ; renvoie un nouveau `MeshBatch` |
| `append_indexed(vertices, quads, colors=None)` | sommets uniques `(N, 3)` + indices `(Q, 4)` ; les coins partagés sont projetés une seule fois |
| `mark_geometry_dirty()` | invalide la projection en cache après modification des tableaux privés de sommets |
| `len(mesh)` / `mesh.quad_count` | nombre de quads |

`from_surface` accepte des faces opaques avec un remplissage plat et 3 à 4 coins. Une face ombrée (`shade_in_3d=True`), un remplissage translucide ou un contour visible lève `ValueError` avec l'index de la face fautive ; passez `ignore_strokes=True` pour supprimer délibérément les contours (un avertissement). Le précalcul est un instantané : il ne suit pas les transformations ou changements de couleur ultérieurs de la `Surface` — reconstruisez-le, ou modifiez les tableaux et appelez `mark_geometry_dirty()`.

Le maillage remplace le peintre pour cette surface, donc n'utilisez pas aussi `self.add(surf)`. Pour déplacer ou animer la géométrie, utilisez `MeshMobject` ci-dessous : c'est un mobject de scène, donc `shift`/`rotate`/`.animate` modifient le maillage. Une `Surface` ombrée par défaut utilise `MeshMobject.from_surface(surf, shade=True)`.

### Animer le maillage : `MeshMobject`

Un `MeshBatch` est un instantané : `shift`/`rotate`/`scale` sur la `Surface` précalculée ne l'atteint jamais. `MeshMobject` place le maillage dans la scène en tant que mobject, de sorte que les transformations manim ordinaires (et `.animate`) le modifient et que la fenêtre le soumet à chaque image :

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # aucun win.set_mesh nécessaire
self.play(mesh.animate.shift(RIGHT * 2))
```

| Membre | Signification |
| --- | --- |
| `MeshMobject.from_surface(surface)` | précalcule une `Surface` plate en un mobject de scène |
| `MeshMobject.from_surface(surface, shade=True)` | précalcule aussi l'éclairage des faces `shade_in_3d` |
| `MeshMobject.from_surface(surface, lit=True)` | conserve les couleurs de base et porte les normales pour `win.set_mesh_light` |
| `MeshMobject(vertices, quads, colors=None)` | sommets uniques explicites + indices `(Q, 4)` + RGBA par coin |
| `mesh.quad_count` | nombre de quads |
| `mesh.to_mesh_batch()` | le `MeshBatch` de l'image, actualisé après une transformation |

- Ajoutez le `MeshMobject` à la scène ; n'ajoutez pas aussi la `Surface` précalculée.
- Chaque `MeshMobject` de la scène (même imbriqué dans un `Group`) et un lot explicite `win.set_mesh(...)` sont fusionnés dans l'unique maillage natif de l'image. Le total fusionné reste borné par `MeshBatch.MAX_QUADS`.
- Le maillage est enregistré avant les primitives du peintre, donc les superpositions 2D restent au-dessus ; les autres mobjects 3D sont peints après le maillage indépendamment de la profondeur (voir Limites).
- Un `Transform` entre deux `MeshMobject` qui modifie les couleurs par coin les interpole ; une transformation purement géométrique conserve le cache de projection.
- `shade=True` accepte les faces par défaut avec `shade_in_3d=True` et précalcule l'éclairage des faces de manim à deux arrêts : la lumière globale est lue à la première image avec une caméra 3D, les deux arrêts ombrés sont répartis sur les quatre coins du quad, puis la grille les interpole comme le dégradé par face du peintre. Les transformations appliquées avant cette image (`shift`/`rotate`/`scale`) sont incluses — les tangentes d'ombrage sont reconstruites à partir des coins actuels, ce qui correspond au précalcul de la surface transformée. L'éclairage est actualisé lorsque les sommets du maillage ou la lumière globale changent, de sorte que les transformations ultérieures et les déplacements de lumière suivent aussi ; une transformation uniquement de couleur conserve ses couleurs interpolées, et un simple déplacement de caméra ne refait pas l'ombrage (l'ombrage est indépendant de la caméra). Sans caméra 3D, la face conserve sa couleur de remplissage plate.

Attachez-le à la fenêtre :

| Méthode | Signification |
| --- | --- |
| `win.set_mesh(mesh)` | soumet le maillage de cette image (un `MeshBatch`, un `MeshGroup` ou une liste de lots) ; `None` équivaut à `clear_mesh()` |
| `win.clear_mesh()` | détache le maillage et revient au peintre |
| `MeshGroup(*batches)` | plusieurs lots dessinés comme un seul maillage, dans l'ordre de la liste |

Un `MeshGroup` permet à des parties indépendantes de posséder leur géométrie sans ajouter dans les tableaux les unes des autres :

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # ou win.set_mesh([terrain, markers])
```

L'ordre de la liste est l'ordre de dessin, ce qui compte pour les quads translucides ; les quads opaques sont résolus par pixel par le tampon de profondeur.

### Maillages éclairés (`lit=True`)

Le chemin `shade=True` ci-dessus précalcule l'éclairage de manim dans les couleurs de sommets sur le CPU. Le chemin natif conserve les couleurs de base et envoie les normales des faces au GPU, afin qu'un matériau puisse ajouter un reflet qui suit la caméra :

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| Paramètre | Défaut | Signification |
| --- | --- | --- |
| `direction` | `None` | direction en espace caméra vers la lumière ; `None` suit le `light_source` de la caméra |
| `ambient` | 0.35 | lumière uniforme partout |
| `diffuse` | 0.75 | terme de Lambert |
| `specular` | 0.0 | reflet de Blinn-Phong |
| `shininess` | 32 | exposant du reflet |

Pour une géométrie construite à la main, `MeshBatch(lit=True)` calcule une normale plate par quad ; `append(quads, colors, normals=...)` et `append_indexed(vertices, quads, colors, normals=...)` acceptent des normales explicites (`(N, 3)` par sommet unique pour un ombrage lisse, ou `(Q, 4, 3)` par coin pour des faces plates). Les normales sont en espace monde et tournées vers l'espace caméra lors de la soumission. Le shader retourne une normale vers le spectateur, de sorte que les surfaces ouvertes à deux côtés sont éclairées des deux côtés. `ambient=1, diffuse=0, specular=0` est identique au pixel près au chemin non éclairé ; `shade=True` et `lit=True` ne peuvent pas être combinés sur un même maillage.

### Profondeur par rapport au maillage

Le maillage écrit dans le tampon de profondeur ; les primitives du peintre (vecteurs, texte, images) effectuent un test de profondeur par rapport à lui **sans écrire de profondeur**. Par défaut, le texte et les superpositions 2D restent devant, exactement comme avant. Un vecteur ou une image 3D participe lorsque vous le marquez :

```python
label.set_shade_in_3d(True)     # ou label.shade_in_3d = True
img.set_shade_in_3d(True)
```

Sa profondeur d'unité de peinture (la même clé en espace caméra que manim utilise pour trier le contenu 3D) est mappée sur la plage `[0, 1]` du maillage, de sorte que la partie derrière le maillage est masquée tandis que la partie hors de sa silhouette est encore dessinée. Les unités sans cet indicateur sont mappées à une profondeur 0 et restent au-dessus.

### Limites

- Quads uniquement ; découpez les triangles vous-même, ou utilisez `MeshBatch.from_surface` / `MeshMobject.from_surface` / le chemin automatique `Surface`.
- Par image : `MAX_MESH_VERTS = 524288` sommets — jusqu'à 131072 quads via le chemin de soumission indexé (`MeshBatch.MAX_QUADS`). Dépasser cette limite lève `ValueError` au lieu de rogner le maillage natif ; seuls les tableaux agrandis directement sont tronqués, avec un `RuntimeWarning`.
- Les anciennes versions natives sans `AddMeshIndexed` utilisent le repli étendu à six sommets : 87381 quads.
- Plusieurs lots partagent ce budget unique par image ; `MeshGroup` change la propriété et l'ordre, pas la capacité.
- `append` ajoute ; `win.set_mesh` soumet le lot courant à chaque image et n'empile pas les appels.
- Le maillage est dessiné en premier et la 2D ensuite, de sorte que le texte, les formules et les images restent toujours au-dessus. Un `MeshMobject` ne peint rien lui-même : le peintre l'ignore et la fenêtre contribue avec son lot.
- Les quads translucides qui se chevauchent restent une approximation ; il n'y a pas de tri par pixel.
- Un lot indexé projette chaque sommet unique une fois, puis rassemble quatre sommets de coin par quad (six indices) pour le chemin natif ; la projection et le tampon d'indices sont réutilisés jusqu'à ce que la vue ou la géométrie change (18k quads : ~4,5 ms par reconstruction, ~0,04 ms en cache). Un lot `append` est encore reprojeté à chaque image. Sur une version native sans `AddMeshIndexed`, le repli étendu à six sommets est utilisé à la place.
- Une `Surface` avec des milliers de faces qui reste sur le peintre émet un `RuntimeWarning` pointant vers `MeshBatch.from_surface` (`RTM_AUTO_DEPTH=1` est l'alternative automatique).

### Profondeur automatique (expérimental)

Depuis RTM 2.0.3, une `Surface` éligible peut utiliser le tampon de profondeur sans écrire `MeshBatch` à la main :

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

Éligibilité : une caméra 3D, une `Surface` au niveau supérieur, des faces opaques, `shade_in_3d=False`, une couleur de contour égale au remplissage, et aucune autre géométrie 3D éclairée dans l'image.

Cela corrige l'occultation ; cela ne supprime pas le coût Python de `set_fill` / `set_stroke` par face. Pour de nombreuses faces, mettez plutôt les couleurs à jour en une seule écriture de tableau, ou utilisez `MeshBatch`.

---

Voir aussi : [Objets 3D de base (1)](01-Objets-3D-de-base-1-la-classe-de-base-des-faces-et-Cube.md) · [Polyèdres](03-Polyèdres-la-famille-Polyhedron-et-les-enveloppes-convexes.md)