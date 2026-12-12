# ThreeDCamera (la caméra 3D)

La caméra 3D : la vue est stockée dans cinq `ValueTracker`s (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`), vous pouvez donc à la fois `set`/`get` l'ensemble et animer directement les trackers ; l'éclairage, l'ombrage et le mode de projection relèvent aussi de sa responsabilité.

La vue est normalement définie via `set_camera_orientation` / `move_camera` de `ThreeDScene` (voir [ThreeDScene](../Scènes-spéciales/02-ThreeDScene-scène-3D.md)), et cette page couvre les paramètres du constructeur et les méthodes **propres** à la caméra.

## Paramètres

### class ThreeDCamera (paramètres du constructeur)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | longueur focale ; **accepte** tout nombre positif, une valeur plus grande aplatit la perspective ; utiliser `set_focal_distance` à l'exécution |
| `shading_factor` | `float` | `0.2` | force de l'ombrage clair/sombre ; **ne pas passer** : en 0.21 il est stocké mais inutilisé (rien dans le code ne le lit), donc aucune valeur ne change l'image |
| `default_distance` | `float` | `5.0` | distance par défaut ; **ne pas passer** : comme ci-dessus, stocké mais inutilisé |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | position de la source de lumière ; **accepte** toutes coordonnées — déplacez-la du côté opposé et les faces claires/sombres du cube s'inversent (segment 2 de l'exemple) |
| `should_apply_shading` | `bool` | `True` | indique s'il faut ombrer les objets 3D ; **accepte** `True`/`False`, et modifier l'attribut à l'exécution fonctionne aussi (segment 3 de l'exemple) |
| `exponential_projection` | `bool` | `False` | utiliser la projection exponentielle pour réduire la distorsion à distance ; **accepte** `True`/`False` (voir la section project pour l'exemple) |
| `phi` | `float` | `0` | angle polaire initial (angle avec l'axe Z, en radians) ; **accepte** des radians (effectif tel que passé dans le constructeur, segment 1 de l'exemple) |
| `theta` | `float` | `-90 * DEGREES` | azimut initial (autour de l'axe Z, en radians) ; comme ci-dessus |
| `gamma` | `float` | `0` | angle de roulis initial (en radians) ; comme ci-dessus |
| `zoom` | `float` | `1` | facteur de zoom initial ; comme ci-dessus |
| `**kwargs` | `Any` | — | transmis à `Camera.__init__` (voir [Camera](01-Caméra-la-caméra-de-base-Cairo.md)) |

**Retours** : aucun (construit une instance).

Comment faire passer les paramètres du constructeur : `camera_class` de `Scene` ne prend qu'une **classe**, et le moteur de rendu construit la caméra avec un appel `camera_class()` sans argument — pour faire passer les paramètres du constructeur, vous devez utiliser `functools.partial(ThreeDCamera, ...)` ou une sous-classe qui remplace les valeurs par défaut (les exemples utilisent `partial`).

Notez aussi la distinction : le paramètre « orientation de caméra inclinée par défaut » dans le constructeur de `ThreeDScene` (`default_angled_camera_orientation_kwargs`) est **stocké mais inutilisé** (les deux moteurs rendent une vue de face, voir la page [ThreeDScene](../Scènes-spéciales/02-ThreeDScene-scène-3D.md)), donc ne le confondez pas avec les `phi`/`theta` propres à `ThreeDCamera`.

#### Exemple : class ThreeDCamera (paramètres du constructeur)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #« camera_class » ne prend qu'une classe (le moteur de rendu l'appelle sans argument pour construire la caméra),
        #les paramètres du constructeur doivent être enveloppés dans functools.partial pour passer
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #légende en haut
        self.camera.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran pour qu'il ne tourne pas avec la caméra
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cube, cap)   #ajoute les axes, le cube et le titre à la scène
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu : la vue est déjà inclinée
        win.play(Wait(1.2))   #attendre 1,2 s : la vue initiale issue des paramètres du constructeur prend effet directement
        win.close()   #fermer la fenêtre RTM


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #passer aussi « light_source_start_point » au constructeur avec partial : la lumière bascule en haut à droite devant
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #légende en haut
        self.camera.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cube, cap)   #ajoute les axes, le cube et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue sur l'angle du segment précédent, pour ne comparer que l'éclairage
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu : ses faces claires/sombres sont opposées à celles du segment précédent
        win.play(Wait(1.0))   #attendre 1,0 s
        win.close()   #fermer la fenêtre RTM


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #légende en haut
        self.camera.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cube, cap)   #ajoute les axes, le cube et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu : les faces ont des luminosités différentes
        win.play(Wait(0.7))   #attendre 0,7 s
        self.camera.should_apply_shading = False   #désactive l'ombrage : toutes les faces deviennent de la même couleur
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #remplace le texte de la légende en conséquence
        win.play(Wait(1.0))   #attendre 1,0 s pour voir la couleur uniforme
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : trois segments contrastés.

- le segment 1 utilise uniquement le paramètre de constructeur `partial(ThreeDCamera, phi=70°, theta=-60°)` pour définir une vue inclinée — avec **aucun** appel à `set_camera_orientation`, l'image est inclinée dès le départ, ce qui prouve que les paramètres de constructeur de vue de `ThreeDCamera` fonctionnent réellement.
- le segment 2 inverse la source de lumière de « bas-gauche-derrière » par défaut vers « haut-droite-devant » (`9*UP + 7*RIGHT + 10*OUT`), rétablit la vue au même angle avec un appel explicite, et ne compare que l'éclairage : les faces claires/sombres du cube s'inversent entièrement.
- le segment 3 illustre `should_apply_shading` : la première moitié a des faces de luminosité différente (ombrage activé), et après l'avoir désactivé en cours de route, toutes les faces deviennent du même bleu (couleur uniforme).

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> Remarque :
>
> - une conclusion vérifiée par extraction d'images : les paramètres de constructeur `phi`/`theta`/`gamma`/`zoom` propres à `ThreeDCamera` **prennent bien effet** sous RTM et ManimCE (segment 1) ; ce qui est réellement « stocké mais inutilisé » est `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` du côté de `ThreeDScene`.
> - malgré cela, dans l'usage quotidien, il reste préférable d'appeler explicitement `self.set_camera_orientation(...)` dans `construct` — cela ne dépend pas de la chaîne de constructeurs et c'est le plus direct et le plus facile à modifier.
> - `shading_factor`/`default_distance` sont des paramètres morts en 0.21, donc ne vous embêtez pas à les régler.
> - `MLWindow(w, h)` produit exactement la taille demandée ; une combinaison valide mais non testée imprime une ligne d’indication.

### Paramètres de vue de ThreeDCamera (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| Paramètre / Retour | Type | Description |
| --- | --- | --- |
| `value` (les cinq `set_*`) | `float` | **accepte** tout nombre : `set_phi`/`set_theta`/`set_gamma` en radians (souvent avec `DEGREES`), `set_zoom` un multiplicateur, `set_focal_distance` une unité de longueur ; tous prennent effet **immédiatement** (sans animation) |
| les cinq `get_*` | `float` | relisent la vue actuelle, renvoient un `float` |
| `get_value_trackers()` | `list[ValueTracker]` | renvoie les 5 trackers `[phi, theta, focal_distance, gamma, zoom]` ; `animate` sur un tracker est un changement de vue animé |

#### Exemple : get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #légende en haut
        cam.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #relevés des cinq paramètres de vue
        cam.add_fixed_in_frame_mobjects(info)   #épingle aussi les relevés à l'écran
        self.add(axes, cube, cap, info)   #ajoute les axes, le cube, le titre et les relevés à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu
        cam.set_focal_distance(18.0)   #change la longueur focale : prend effet immédiatement
        cam.set_zoom(1.15)   #change le zoom : prend effet immédiatement
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #actualise les relevés
        win.play(Wait(1.2))   #attendre 1,2 s pour voir l'image zoomée
        win.close()   #fermer la fenêtre RTM


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #légende en haut
        cam.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cube, cap)   #ajoute les axes, le cube et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        trackers = cam.get_value_trackers()   #5 ValueTrackers : phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #anime le tracker theta : la caméra orbite
        win.play(Wait(0.6))   #attendre 0,6 s et terminer
        win.close()   #fermer la fenêtre RTM


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   #un cube bleu comme référence
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #légende en haut
        cam.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cube, cap)   #ajoute les axes, le cube et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        win.play(FadeIn(cube), run_time=0.5)   #le cube apparaît en fondu
        cam.set_phi(0.6)   #change l'angle polaire : prend effet immédiatement, une vue de dessus plus rase
        cam.set_gamma(0.25)   #change l'angle de roulis : prend effet immédiatement, l'image roule autour de l'axe de vue
        win.play(Wait(1.2))   #attendre 1,2 s pour voir la vue après le saut
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : chaque segment illustre un type d'utilisation.

- le segment 1 lit les cinq paramètres de vue à l'écran ; les deux lignes `set_focal_distance(18.0)` + `set_zoom(1.15)` **rapprochent immédiatement** l'image — les relevés s'actualisent en même temps pour donner `zoom=1.15 focal=18.0`.
- le segment 2 joue avec les trackers : `get_value_trackers()` renvoie les 5 `ValueTracker`s dans l'ordre `[phi, theta, focal_distance, gamma, zoom]` ; animer l'indice 1, le tracker theta, fait orbiter doucement la caméra autour de la scène.
- le segment 3 illustre un saut instantané de vue : `set_phi(0.6)` fait regarder la caméra plus rasante vers le bas et `set_gamma(0.25)` fait rouler l'image autour de l'axe de vue ; les deux lignes prennent effet en une seule étape, sans animation de transition.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> Remarque :
>
> - tous les `set_*` sont des sauts instantanés ; pour une transition douce, soit animez un tracker (segment 2), soit utilisez `move_camera` de `ThreeDScene` (voir la page [ThreeDScene](../Scènes-spéciales/02-ThreeDScene-scène-3D.md)).
> - un tracker est un `ValueTracker` ordinaire et peut aussi entrer dans un `AnimationGroup` et être joué avec d'autres animations.
> - les angles sont toujours en radians — que vous écriviez `0.6` à la main ou `70 * DEGREES`, les deux sont des valeurs en radians.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | les objets à fixer (ou à libérer) |
| `use_static_center_func` | `bool` | `False` | uniquement `add_fixed_orientation_mobjects` : épingle le centre de rotation au centre au moment de l'appel (économise un calcul `get_center` par image) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | uniquement `add_fixed_orientation_mobjects` : un centre de rotation personnalisé pour le verrouillage d'orientation |

**Retours** : aucune ne renvoie quoi que ce soit. `add_fixed_in_frame_mobjects` **épingle l'objet à l'écran** (la position et l'orientation sont verrouillées, et il ne bouge pas quel que soit le mouvement de la caméra ; pratique pour les titres et formules dans une scène 3D) ; `add_fixed_orientation_mobjects` ne verrouille que l'**orientation** (l'objet reste dans l'espace 3D et suit la perspective, mais il ne se retourne pas entièrement comme un objet 3D ordinaire) ; `remove_*` annule l'opération.

#### Exemple : add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #move_camera appelle self.play en interne, donc liez-le d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        cube = Cube(side_length=1.2).set_color(BLUE)   #un cube bleu comme référence
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #un titre démontrant l'épinglage à l'écran
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #une étiquette démontrant le verrouillage d'orientation
        tag.next_to(cube, UP)   #place l'étiquette dans l'espace 3D au-dessus du cube
        cam.add_fixed_in_frame_mobjects(title)   #titre : position et orientation verrouillées à l'écran
        title.to_edge(UP)   #déplace le titre en haut de l'image
        cam.add_fixed_orientation_mobjects(tag)   #étiquette : seule l'orientation est verrouillée, la position reste dans l'espace 3D
        self.add(axes, cube, tag, title)   #ajoute les quatre objets à la scène : les add_fixed_* de la caméra ne font qu'enregistrer le mode de dessin, ils n'ajoutent pas pour vous
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #définit explicitement la vue
        win.play(Wait(0.8))   #attendre 0,8 s pour voir les positions des deux objets
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #orbite de 90° : le titre ne bouge pas, l'étiquette se déplace avec le cube à travers l'image
        win.play(Wait(0.4))   #attendre 0,4 s
        cam.remove_fixed_in_frame_mobjects(title)   #annule l'épinglage à l'écran
        cam.remove_fixed_orientation_mobjects(tag)   #annule le verrouillage d'orientation
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #orbite encore une fois : les deux objets deviennent des objets 3D ordinaires
        win.play(Wait(0.4))   #attendre 0,4 s et terminer
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : il place une étiquette verte dans l'espace 3D au-dessus du cube et épingle un titre jaune en haut de l'écran, puis `move_camera` effectue une orbite de 90° : le titre ne bouge pas, et l'étiquette se déplace avec le cube à travers l'image tout en conservant son orientation sans basculer.

Ensuite, `remove_fixed_*` libère les deux verrouillages et une nouvelle orbite a lieu — cette fois, les deux textes deviennent des objets 3D ordinaires et s'inclinent avec la vue. La différence entre verrouillé et non verrouillé est évidente.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> Remarque :
>
> - **les `add_fixed_*` de la caméra ne font qu'enregistrer le mode de dessin ; ils n'ajoutent pas l'objet à la scène pour vous** — oubliez `self.add` et il n'apparaîtra pas du tout (c'est pourquoi l'exemple place aussi délibérément le titre dans `self.add`) ; `ThreeDScene` possède aussi des méthodes de scène portant le même nom, et cette version ajoute pour vous au passage, alors choisissez l'une des deux entrées.
> - la position d'un objet verrouillé en orientation reste dans l'espace 3D, et l'inclinaison due à la perspective le fait paraître légèrement penché ; c'est normal.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | le(s) point(s) 3D à projeter (une coordonnée unique ou un tableau de coordonnées) |

**Retours** : des coordonnées écran projetées selon la **vue actuelle** (un tableau `[x, y, z]` ; `project_points` renvoie une ligne par point). Souvent utilisé pour convertir une position 3D en coordonnées écran pour des annotations.

#### Exemple : project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #légende en haut
        cam.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, cap)   #ajoute les axes et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        p1 = cam.project_point(ORIGIN)   #la coordonnée projetée de l'origine
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #les coordonnées projetées des trois points
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #affiche le résultat de la projection à l'écran
        cam.add_fixed_in_frame_mobjects(info)   #épingle les relevés à l'écran
        self.add(info)   #ajoute les relevés à la scène
        win.play(Wait(1.2))   #attendre 1,2 s pour voir les valeurs de projection
        win.close()   #fermer la fenêtre RTM


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #une méthode de scène appelle self.play en interne, donc liez-la d'abord à la fenêtre
        cam = self.camera   #ThreeDCamera intégrée à ThreeDScene
        axes = ThreeDAxes()   #les axes 3D par défaut
        near = Cube(side_length=1.2).set_color(BLUE)   #le cube proche
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #le cube éloigné
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #légende en haut
        cam.add_fixed_in_frame_mobjects(cap)   #épingle le titre à l'écran
        cap.to_edge(UP)   #déplace le titre en haut de l'image
        self.add(axes, near, far, cap)   #ajoute les axes, les deux cubes et le titre à la scène
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #définit explicitement la vue
        cam.set_focal_distance(6.0)   #rapproche la longueur focale : perspective plus forte, pour que la différence entre les deux projections soit visible
        win.play(FadeIn(near, far), run_time=0.5)   #les deux cubes apparaissent en fondu
        win.play(Wait(0.8))   #attendre 0,8 s pour voir la projection ordinaire
        cam.exponential_projection = True   #passe à la projection exponentielle : les objets éloignés ne sont plus sur-agrandis
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #remplace le texte de la légende en conséquence
        win.play(Wait(1.0))   #attendre 1,0 s pour comparer
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le segment 1 projette l'origine et les deux vecteurs unitaires `RIGHT` et `UP` en coordonnées écran et les affiche — notez que la projection est calculée pour la **vue actuelle**, elle n'a donc de sens qu'une fois la vue inclinée mise en place.

Le segment 2 ramène la longueur focale à 6.0 pour renforcer la perspective ; la première moitié utilise la projection ordinaire (perspective linéaire, où le cube vert éloigné est exagérément agrandi), et à mi-parcours `exponential_projection` passe à `True` et l'objet éloigné rétrécit immédiatement à une taille normale — c'est la différence entre les deux formules de projection.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> Remarque :
>
> - `project_*` renvoie des coordonnées selon la matrice de projection actuelle, et les valeurs changent dès que la vue tourne — les relevés et l'image sont toujours alignés.
> - `exponential_projection` prend effet dès qu'il est assigné à l'exécution, et plus la longueur focale est petite (plus la perspective est forte), plus la différence entre les deux projections est évidente ; la projection linéaire par défaut suffit, et la projection exponentielle ne vaut la peine d'être envisagée que pour des scènes profondes ultra-larges.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | les objets à capturer |
| `**kwargs` | `Any` | — | transmis à `get_mobjects_to_display` |

**Retours** : aucun. Sémantique amont : rafraîchit d'abord la matrice de rotation pour la vue actuelle, puis « projette » les objets dans le tableau de pixels de la caméra.

**Pas de vidéo** : c'est le point d'entrée du pipeline de capture de pixels de Cairo ; RTM utilise le rendu vectoriel Vulkan et n'a pas de tableau de pixels dans lequel projeter, comme pour la famille `capture_*` de la page [Camera](01-Caméra-la-caméra-de-base-Cairo.md).

Parmi les autres méthodes peu fréquentes, `get_rotation_matrix` (la matrice de rotation 3×3 actuelle) et `project_*` ci-dessus sont des calculs purs et toujours disponibles ; voir les sections correspondantes pour `add_fixed_*`.

---

Voir aussi : [ThreeDScene](../Scènes-spéciales/02-ThreeDScene-scène-3D.md), [Camera](01-Caméra-la-caméra-de-base-Cairo.md), [MovingCamera](02-MovingCamera-la-caméra-mobile.md), [Notions de base de Scene](../Scènes/01-Bases-de-la-scène.md)
