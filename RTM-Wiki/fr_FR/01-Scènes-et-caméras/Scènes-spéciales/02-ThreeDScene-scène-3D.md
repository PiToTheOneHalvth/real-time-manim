# ThreeDScene (scène 3D)

Une scène de contrôle de vue 3D : elle fait passer `Scene` sur une `ThreeDCamera`, et vous permet de changer la vue (`phi` / `theta` / `gamma`), le zoom (`zoom`) et le centre de l'image à tout moment, ainsi que la rotation ambiante, l'oscillation d'illusion 3D, la famille fixed qui épingle les objets à l'écran, et la sous-classe enrichie `SpecialThreeDScene`. Les angles sont toujours en **radians** (`70 * DEGREES` vaut 70°).

Sous RTM, tout cela se rend et est vérifié comme fonctionnel ; notez que les deux paramètres de constructeur de « vue » sont simplement stockés et ne prennent pas effet d'eux-mêmes (voir exemple 1).

## Paramètres

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | classe de caméra. **Vous pouvez passer** : `ThreeDCamera` (par défaut) ; **déconseillé** de la remplacer — tous les `phi`/`theta`/`gamma`/`zoom` ci-dessous s'appuient sur les propriétés de `ThreeDCamera` |
| `ambient_camera_rotation` | `dict \| None` | `None` | **stocké mais inutilisé** : de la forme `{"theta": 0.15}` ; en amont il est seulement accroché à `self.ambient_camera_rotation`, rien dans toute la bibliothèque ne le lit, et à l'essai l'image ne bouge pas ; pour tourner, appelez `begin_ambient_camera_rotation()` dans `construct` (exemple 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **stocké, utilisé seulement plus tard** : il est de même stocké d'abord, et n'est lu et appliqué que lorsque `set_to_default_angled_camera_orientation()` est appelée (exemple 1) ; pour fixer un angle directement, utilisez `set_camera_orientation` |
| `**kwargs` | `Any` | — | transmis à `Scene.__init__` (`random_seed` et ainsi de suite, voir [Bases de Scene](../Scènes/01-Bases-de-la-scène.md)) |

> **Retour** : aucun (construit une instance).

La méthode associée (le seul endroit qui lit `default_angled_camera_orientation_kwargs`) :

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

Elle transmet à `set_camera_orientation` le dictionnaire de vue inclinée stocké (`kwargs` peut le surcharger sur place, par exemple `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) ; **retour** : aucun.

#### Exemple : modifier les paramètres du constructeur

Sans rien passer, la vue de départ est en fait **de face** (`phi=0°`, `theta=0°` ; l'angle oblique classique n'apparaît pas de lui-même). Les deux paramètres de constructeur de vue sont stockés mais inutilisés — `default_angled_camera_orientation_kwargs` attend `set_to_default_angled_camera_orientation()` avant de s'appliquer, et en amont personne ne lit simplement `ambient_camera_rotation`.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes de la scène appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cube bleu comme référence
        cap = Text("", font_size=30, color=YELLOW)   # texte de légende du haut (contenu échangé plus tard)
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran pour qu'il fasse face au spectateur quelle que soit la rotation de la vue
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, cube, cap)   # ajoute les axes, le cube et le titre à la scène
        say(cap, "default phi=0° theta=0°")   # rien de passé : le départ est la vue de face
        win.play(FadeIn(cube), run_time=0.5)   # fait apparaître le cube en fondu
        win.play(Wait(1.4))   # pause de 1,4 s pour voir la vue par défaut
        self.set_to_default_angled_camera_orientation()   # applique la vue inclinée par défaut stockée {phi:70°, theta:-135°}
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # saute à la vue oblique classique de manim
        win.close()   # ferme la fenêtre RTM


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # le paramètre de constructeur est seulement stocké dans self.default_angled_camera_orientation_kwargs ; personne ne l'utilise de lui-même
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes de la scène appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cube bleu comme référence
        cap = Text("", font_size=30, color=YELLOW)   # texte de légende du haut (contenu échangé plus tard)
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, cube, cap)   # ajoute les axes, le cube et le titre à la scène
        say(cap, "ctor kwarg stored ... view unchanged")   # un paramètre de constructeur a été passé, mais personne ne le lit
        win.play(FadeIn(cube), run_time=0.5)   # fait apparaître le cube en fondu
        win.play(Wait(1.4))   # toujours la vue de face : passer le paramètre seul n'a aucun effet
        self.set_to_default_angled_camera_orientation()   # seule l'appel de cette méthode le lit et l'applique
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # cette fois il saute au phi=60° theta=-45° personnalisé
        win.close()   # ferme la fenêtre RTM


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # ce paramètre de constructeur est de même seulement stocké dans self.ambient_camera_rotation ; personne dans la bibliothèque ne le lit (en amont c'est ainsi)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes de la scène appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cube bleu comme référence
        cap = Text("", font_size=30, color=YELLOW)   # texte de légende du haut (contenu échangé plus tard)
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, cube, cap)   # ajoute les axes, le cube et le titre à la scène
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # fixe d'abord une vue oblique pour pouvoir distinguer si elle tourne
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # fait apparaître le cube en fondu
        win.play(Wait(1.5))   # l'image ne bouge pas : personne ne lit ce paramètre
        self.begin_ambient_camera_rotation(rate=0.15)   # la rotation ambiante ne fonctionne que par la méthode
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # maintenant elle commence à tourner
        self.stop_ambient_camera_rotation()   # arrête
        win.play(Wait(0.3))   # pause de 0,3 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : trois clips à la suite, tous consacrés aux paramètres du constructeur.

- Le premier ne passe rien, démarre de face, puis appelle `set_to_default_angled_camera_orientation()` pour sauter à la vue oblique classique stockée (70° / -135°).
- Le second passe un `{phi: 60°, theta: -45°}` personnalisé à la construction, et l'image **ne bouge toujours pas** (le paramètre seul est inutilisé) jusqu'à ce que la même méthode soit appelée, qui saute à l'angle personnalisé.
- Le troisième passe `ambient_camera_rotation={"theta": 0.15}` et l'image ne bouge pas, puis bascule sur l'appel à `begin_ambient_camera_rotation()` et elle commence à tourner — un contrôle qui prouve que les deux paramètres sont « stockés mais inutilisés ».

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> Remarque : le fait que les paramètres du constructeur ne prennent pas effet est le comportement existant de `manim` 0.21 en amont ; le rendu en ligne de commande et RTM sont exactement identiques, ce n'est donc pas un problème de RTM.
>
> À l'usage quotidien, le moyen le plus direct de fixer une vue oblique est `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` dans `construct` ; l'intérêt de `default_angled_camera_orientation_kwargs` est de « prérégler une fois et y revenir à tout moment ».
>
> Le paramètre `ambient_camera_rotation` peut être ignoré d'emblée ; la bonne voie pour la rotation ambiante est `begin_ambient_camera_rotation()` de l'exemple 3.

### set_camera_orientation / move_camera

`set_camera_orientation` fixe la vue **instantanément** (pas d'animation, un saut d'une image) ; `move_camera` déplace **avec animation** (elle appelle `self.play(...)` en interne, donc sous RTM vous devez d'abord écrire `self.play = win.play`). Les paramètres ont le même sens dans les deux, et tout paramètre passé à `None` reste inchangé.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (inchangé) | angle polaire (radians) : `0` = vue de dessus depuis l'avant, `70 * DEGREES` ≈ la vue oblique classique ; **accepte** toute valeur en radians |
| `theta` | `float \| None` | `None` (inchangé) | azimut (radians) : de combien tourner autour de l'axe vertical, la valeur classique est `-135 * DEGREES` |
| `gamma` | `float \| None` | `None` (inchangé) | angle de roulis (radians) : l'image « penche la tête » autour de l'axe de vue ; **déconseillé** de le rendre grand, sinon le texte se retourne |
| `zoom` | `float \| None` | `None` (inchangé, c'est-à-dire `1.0`) | facteur de zoom : `>1` zoome avant, `<1` zoome arrière ; **accepte** couramment `0.5` ~ `3`, trop grand et il ne reste que du noir |
| `focal_distance` | `float \| None` | `None` (inchangé) | distance focale (force de la perspective), normalement à laisser vide, ne l'ajustez qu'avec `zoom` |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (centre de l'image) | déplace le centre de l'image vers un objet ou une coordonnée ; **accepte** un mobject ou `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | `move_camera` uniquement : autres animations jouées **en même temps** que le mouvement de caméra |
| `**kwargs` | `Any` | — | `move_camera` uniquement : transmis à `self.play` (par ex. `run_time=1.2`) ; `set_camera_orientation` n'a pas d'animation, donc le passer ne fait rien |

> **Retour** : aucun.

#### Exemple : modifier `set_camera_orientation` / `move_camera`

`set_camera_orientation` y arrive en une étape et `move_camera` glisse en douceur ; un seul exemple parcourt cinq points d'entrée — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — et réinitialise tout à la fin.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cube bleu comme référence
        cap = Text("", font_size=30, color=YELLOW)   # texte de légende du haut (contenu échangé plus tard)
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, cube, cap)   # ajoute les trois objets à la scène

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # saute instantanément à une nouvelle vue, sans animation
        win.play(Wait(0.8))   # pause de 0,8 s pour voir le résultat

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # anime l'orbite vers le nouveau phi/theta
        win.play(Wait(0.3))   # pause de 0,3 s

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # fait rouler l'image de 25° autour de l'axe de vue
        win.play(Wait(0.3))   # pause de 0,3 s

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # zoome avant à 1,8x
        win.play(Wait(0.3))   # pause de 0,3 s

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # déplace le centre de l'image sur le cube
        win.play(Wait(0.6))   # pause de 0,6 s

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # réinitialise phi/theta/gamma/zoom en une étape
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # pause de 0,5 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il utilise d'abord `set_camera_orientation` pour sauter en une image à une vue de dessus `phi=30°`, puis `move_camera` pour glisser vers `70°/-45°`, et ensuite la même `move_camera` démontre tour à tour trois paramètres « locaux » : `gamma` fait rouler l'image de 25°, `zoom=1.8` zoome avant, et `frame_center=cube` déplace le centre de l'image sur le cube (les deux premiers ne bougent pas le centre, celui-ci ne change pas le zoom).

Enfin un `set_camera_orientation` réinitialise `phi`/`theta`/`gamma`/`zoom`/`frame_center` d'un seul coup, et la caméra revient à la vue oblique classique complète.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> Remarque : `set_camera_orientation` n'a pas d'animation (un saut d'une image) ; pour une transition fluide, utilisez `move_camera`. `move_camera` appelle `self.play` en interne, donc sous RTM vous devez d'abord écrire `self.play = win.play`, sinon la caméra ne bougera pas. Les angles sont tous en radians, donc `25 * DEGREES` vaut 25°.
>
> Lors de la réinitialisation, n'oubliez pas `frame_center=ORIGIN` — avec `phi/theta` seuls, le centre de l'image que vous avez déplacé plus tôt reste où il était.
>
> Aussi : le **paramètre de constructeur** `zoom` a toujours fonctionné, mais à l'exécution `move_camera(zoom=…)` / `set_zoom` n'a réellement pris effet dans RTM que le 2026-10-17 (avant cela `camera_state` lisait `camera.zoom`, un attribut mort écrit une seule fois de `ThreeDCamera`, tandis que l'animation pilotait `zoom_tracker` / `get_zoom`), donc le zoom avant `zoom=1.8` de ce clip n'avait alors aucun effet ; cette entrée est postérieure au correctif.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

La rotation ambiante tourne régulièrement autour d'un axe (une valeur négative l'inverse), et la rotation n'avance que « pendant la lecture », donc la coupler à `Wait` donne la transition orbitale familière ; la rotation d'illusion 3D oscille légèrement autour de la vue courante pour créer une sensation de profondeur.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (rotation d'illusion `1`) | radians parcourus par seconde / vitesse d'oscillation ; **accepte** tout nombre réel, l'exemple utilise `0.15`, `0.2` ; une valeur négative l'inverse |
| `about` | `str` | `"theta"` | l'axe autour duquel tourner : un de `"theta"` (orbite autour de l'axe vertical), `"phi"` (tangage), `"gamma"` (roulis) |
| `origin_phi` | `float \| None` | `None` (prend la valeur courante) | l'angle polaire autour duquel oscille l'illusion, normalement à laisser vide |
| `origin_theta` | `float \| None` | `None` (prend la valeur courante) | l'azimut autour duquel oscille l'illusion, normalement à laisser vide |

> **Retour** : aucun (le `about` de `stop_*` et celui de `begin_*` doivent aller par paires).

#### Exemple : modifier la rotation ambiante / l'illusion 3D

La rotation ambiante tourne régulièrement autour d'un axe, et pendant qu'elle tourne l'image doit être « en lecture » (sous RTM, cela signifie pendant `win.play(Wait(...))`) ; l'illusion 3D oscille légèrement autour de la vue courante.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende du haut sans consommer de temps d'animation
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes de la scène appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.5).set_color(BLUE)   # un cube bleu comme référence
        cap = Text("", font_size=30, color=YELLOW)   # texte de légende du haut (contenu échangé plus tard)
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, cube, cap)   # ajoute les trois objets à la scène
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # fixe d'abord une vue oblique

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # orbite régulièrement autour de l'axe vertical, 0,15 radian par seconde
        win.play(Wait(1.6))   # continue d'attendre pendant qu'elle tourne, pour que l'image continue de tourner
        self.stop_ambient_camera_rotation()   # arrête (about doit correspondre à celui passé à begin)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # bascule sur une rotation autour de la direction de l'angle polaire
        win.play(Wait(1.6))   # continue d'attendre pendant qu'elle tourne
        self.stop_ambient_camera_rotation(about="phi")   # arrête

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # oscille légèrement autour de la vue courante pour une sensation de profondeur
        win.play(Wait(1.6))   # continue d'attendre pendant qu'elle oscille
        self.stop_3dillusion_camera_rotation()   # arrête
        win.play(Wait(0.3))   # pause de 0,3 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il fixe d'abord la caméra sur une vue oblique, puis démarre trois segments de rotation : le premier orbite régulièrement autour de l'axe vertical (`about="theta"`) pendant 1,6 seconde et s'arrête ; le second bascule sur `about="phi"` et tourne dans la direction du tangage pendant encore 1,6 seconde, et `stop` reçoit le même `about` ; le troisième démarre la rotation d'illusion 3D (`rate=1`), l'image oscille légèrement autour de la vue courante pour donner une sensation de profondeur, et enfin elle s'arrête et termine.

Tout du long, le titre du haut reste face au spectateur parce qu'il est épinglé à l'écran.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> Remarque : le `about` de `stop_*` doit correspondre à celui passé à `begin_*` (`theta` et `phi` arrêtent chacun le leur ; passez le mauvais et cela ne s'arrêtera pas).
>
> La rotation n'avance que « pendant la lecture », ce qui sous RTM signifie qu'elle tourne pendant les attentes comme `win.play(Wait(1.6))` — ne basculez pas sur une forme qui n'entre pas dans la boucle de lecture. Le paramètre de constructeur `ambient_camera_rotation` n'a pas cet effet (voir exemple 1) ; pour tourner, vous devez appeler la méthode.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` « épingle » un objet à l'écran (la position et l'orientation sont toutes deux verrouillées, il ne bouge donc pas quelle que soit la rotation de la caméra — pratique pour les titres et les formules dans une scène 3D) ; `add_fixed_orientation_mobjects` ne verrouille que l'**orientation** (le texte fait toujours face à la caméra, mais sa position reste dans l'espace 3D et il se décale avec la perspective de la caméra) ; `remove_*` libère le verrou correspondant.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | les objets à épingler (ou libérer) ; plusieurs peuvent être passés à la fois |
| `**kwargs` | `Any` | — | `add_fixed_orientation_mobjects` uniquement : `use_static_center_func: bool`, `center_func: Callable`, qui contrôlent l'algorithme du point central du verrou d'orientation, normalement à laisser vide |

> **Retour** : aucun.

#### Exemple : modifier `add_fixed_in_frame_mobjects`

Deux objets dans la même scène : le titre utilise `fixed_in_frame` (position et orientation toutes deux verrouillées) et l'étiquette utilise `fixed_orientation` (orientation seule) ; après une orbite, elles sont libérées et redeviennent aussitôt des objets 3D ordinaires.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = ThreeDAxes()   # axes 3D par défaut
        cube = Cube(side_length=1.2).set_color(BLUE)   # un cube bleu comme référence
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # titre démontrant l'épinglage à l'écran
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # étiquette démontrant le verrou d'orientation
        tag.next_to(cube, UP)   # place l'étiquette au-dessus du cube dans l'espace 3D
        self.add_fixed_in_frame_mobjects(title)   # titre : position et orientation toutes deux verrouillées à l'écran
        title.to_edge(UP)   # déplace le titre en haut de l'image
        self.add_fixed_orientation_mobjects(tag)   # étiquette : orientation seule verrouillée, position toujours dans l'espace 3D
        self.add(axes, cube, tag)   # ajoute les axes, le cube et l'étiquette à la scène (le titre est déjà épinglé)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # fixe une vue oblique
        win.play(Wait(0.8))   # pause de 0,8 s pour voir la position des deux objets

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # orbite de 90° : le titre ne bouge pas, l'étiquette se déplace avec le cube dans l'image
        win.play(Wait(0.4))   # pause de 0,4 s

        self.remove_fixed_in_frame_mobjects(title)   # libère l'épinglage à l'écran
        self.remove_fixed_orientation_mobjects(tag)   # libère le verrou d'orientation
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # orbite encore : les deux objets redeviennent des objets 3D ordinaires et s'inclinent avec la vue
        win.play(Wait(0.4))   # pause de 0,4 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il fixe d'abord une vue oblique pour voir l'état initial des deux objets — le titre jaune collé en haut de l'écran, l'étiquette verte suspendue au-dessus du cube dans l'espace 3D.

La première `move_camera` orbite de 90° : le titre ne bouge pas (il est épinglé), tandis que l'étiquette se décale dans l'image avec le cube (car sa position reste dans l'espace 3D). Puis les deux verrous sont libérés, et à la seconde orbite les deux deviennent des objets 3D ordinaires et s'inclinent avec la vue, se retournant ensemble vers l'arrière.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> Remarque : `add_fixed_in_frame_mobjects` ajoute l'objet **directement à la scène**, il n'y a donc pas besoin de refaire `self.add(...)` (c'est pourquoi le titre n'apparaît pas parmi les arguments de `self.add` dans l'exemple) ; `remove_*` ne fait que libérer le verrou, et l'objet reste dans la scène.
>
> Pour un texte qui doit « toujours faire face à la caméra mais tout de même être poussé par la perspective » (comme une étiquette collée à un objet), utilisez `fixed_orientation` ; pour quelque chose de complètement immobile (titres, légendes), utilisez `fixed_in_frame`.

### class SpecialThreeDScene

Une `ThreeDScene` enrichie : l'ombrage et la projection exponentielle sont activés par défaut, et elle apporte ses propres paramètres par défaut pour un jeu d'axes 3D et une sphère.

Méthodes associées : `get_axes()` construit des axes 3D, `get_sphere(**kwargs)` construit une sphère, `get_default_camera_position()` renvoie le dictionnaire de vue par défaut, et `set_camera_to_default_position()` remet la caméra sur la vue oblique par défaut.

> `manim` 0.21 en amont a **trois bugs** dans cette sous-classe (elle lit `self.renderer` pendant la construction, le `three_d_axes_config` par défaut contient le `tick_frequency` supprimé, et `get_axes` utilise le `axis.tick_marks` supprimé) ; l'hériter telle quelle plante aussi en rendu en ligne de commande.
>
> L'exemple donne trois contournements ; copiez-les et le rendu fonctionne.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | coupe les axes au rayon de la sphère (au lieu de les prolonger indéfiniment) ; **accepte** `False` pour laisser les axes traverser la sphère |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | ombrage + projection exponentielle ; normalement à laisser tel quel |
| `three_d_axes_config` | `dict` | voir la source | les paramètres de `get_axes()` ; le défaut en amont contient le `tick_frequency` défunt, donc l'exemple substitue son propre `AXIS_CFG` |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | les paramètres par défaut de `get_sphere()`, que `get_sphere(**kwargs)` peut surcharger sur place |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | la vue oblique par défaut propre à la sous-classe (notez que c'est `-110°`, et non le `-135°` stocké par `ThreeDScene`) |
| `low_quality_config` | `dict` | voir la source | **pas la peine de s'en occuper** : c'est la configuration de surcharge que ManimCE prévoit pour le palier `-ql` ; RTM n'a pas de palier, donc ce champ n'est pas lu |
| `**kwargs` | `Any` | — | transmis à `ThreeDScene.__init__` |

> **Retour** : aucun (construit une instance).

#### Exemple : modifier `SpecialThreeDScene`

`SpecialThreeDScene` apporte des axes coupés, une sphère translucide et sa propre vue par défaut ; les trois contournements correspondent aux trois bugs en amont et sont écrits dans les commentaires.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# bug 2 de manim 0.21 en amont : le tick_frequency du three_d_axes_config par défaut
# n'existe plus dans le NumberLine de 0.21, donc le passer tel quel lève une TypeError ; supprimez cette entrée
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # bug 1 de manim 0.21 en amont : SpecialThreeDScene lit self.renderer
        # avant super().__init__(), donc glissez un remplaçant qui ne porte que camera_config
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # remplace la config d'axes par défaut qui porte tick_frequency

    def get_axes(self):
        # bug 3 de manim 0.21 en amont : NumberLine n'a plus d'attribut tick_marks,
        # donc utilisez get_tick_marks() à la place ; le reste est mot pour mot celui de la source de manim
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        axes = self.get_axes()   # construits à partir de three_d_axes_config ; les axes sont coupés au rayon de la sphère
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config par défaut radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # titre du haut
        self.add_fixed_in_frame_mobjects(cap)   # épingle le titre à l'écran
        cap.to_edge(UP)   # déplace le titre en haut de l'image
        self.add(axes, sphere, cap)   # ajoute les axes, la sphère et le titre à la scène
        self.set_camera_to_default_position()   # revient à default_angled_camera_position (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # affiche la vue par défaut dans la console
        win.play(Wait(0.8))   # pause de 0,8 s pour voir la vue oblique par défaut
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # orbite pour montrer la sensation de profondeur
        win.play(Wait(0.4))   # pause de 0,4 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il masque d'abord les bugs en amont avec trois contournements (un remplaçant `renderer`, la suppression de `tick_frequency`, la surcharge de `get_axes`), puis construit les axes « coupés au rayon de la sphère » et la sphère translucide à partir de la config, et épingle le titre.

`set_camera_to_default_position()` revient à la vue oblique par défaut propre à cette sous-classe (la console affiche aussi le contenu de `get_default_camera_position()`), et après une pause de 0,8 seconde `move_camera` orbite une fois pour montrer la sensation de profondeur.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> Remarque : les trois contournements sont requis (le remplaçant `self.renderer`, la suppression de `tick_frequency`, `get_tick_marks()`) ; il en manque un et cela plante, donc copiez-les tels quels — ce ne sont pas des correctifs propres à RTM, et le rendu en ligne de commande simple en a besoin aussi.
>
> La vue par défaut de `SpecialThreeDScene` est `phi=70° theta=-110°`, ce qui n'est pas la même chose que le `-135°` stocké dans le constructeur de `ThreeDScene`, donc ne les mélangez pas.
>
> `low_quality_config` est prévu pour le palier basse qualité `-ql` de ManimCE ; RTM n'a pas de palier, donc ce champ n'est jamais lu.

---

Voir aussi : [ThreeDCamera](../Caméras/03-ThreeDCamera-la-caméra-3D.md), [MovingCameraScene](01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md), [Bases de Scene](../Scènes/01-Bases-de-la-scène.md)
