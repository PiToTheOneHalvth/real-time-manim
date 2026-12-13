# ZoomedScene (scène de zoom en picture-in-picture)

Une scène de zoom en picture-in-picture : une sous-classe de `MovingCameraScene` avec une « caméra de zoom » intégrée (`self.zoomed_camera`, elle-même une `MovingCamera`) et une petite fenêtre qui affiche le résultat zoomé (`self.zoomed_display`) ; `setup()` crée automatiquement les deux objets.

Une fois le zoom activé, la petite fenêtre continue d'afficher ce que capture la caméra de zoom — placez le cadre de vue sur une petite cible et cette cible grandit dans la fenêtre. Dans les tests RTM, toute la chaîne picture-in-picture fonctionne (y compris l'animation d'entrée `animate=True` et le séquencement manuel).

## Paramètres

### classe ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | classe de la caméra principale. **Déconseillé** de la modifier : l'enregistrement de la petite fenêtre dans la caméra principale repose sur `add_image_mobject_from_camera` de `MultiCamera` |
| `zoomed_display_height` | `float` | `3` | hauteur de la fenêtre de zoom (espace écran, sans relation proportionnelle avec l'image principale) ; **accepte** tout nombre positif |
| `zoomed_display_width` | `float` | `3` | largeur de la fenêtre de zoom ; **accepte** tout nombre positif, l'exemple 2 utilise `4` |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | coordonnée du centre de la petite fenêtre ; lorsque `None` (valeur par défaut), elle est positionnée par `corner`, laissez normalement vide |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | dans quel coin se trouve la petite fenêtre ; **accepte** `UP + RIGHT` (en haut à droite, défaut), `DOWN + LEFT` (en bas à gauche) et d'autres combinaisons de directions |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | écart entre la petite fenêtre et le coin ; **accepte** des nombres positifs, l'exemple 2 utilise `0.3` |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | configuration de la caméra de zoom (cadre de vue), laissez normalement telle quelle |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | configuration de l'`ImageMobject` de l'image de la petite fenêtre, laissez normalement vide |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | position initiale du cadre de vue de zoom (détermine ce qui est zoomé juste après l'activation) ; vous pouvez la modifier, mais les exemples le déplacent sur place avec `frame.move_to()` |
| `zoom_factor` | `float` | `0.15` | l'inverse du facteur de zoom : taille du cadre de vue = petite fenêtre × `zoom_factor`, donc **plus il est petit, plus le zoom est grand** ; **accepte** `0.05` ~ `0.5`, les exemples comparent `0.15` et `0.08` |
| `image_frame_stroke_width` | `float` | `3` | largeur de contour de la bordure blanche de la petite fenêtre ; **accepte** `0` (pas de bordure) ~ `6` |
| `zoom_activated` | `bool` | `False` | **déconseillé de le définir à la main** : géré par `activate_zooming()` ; le définir manuellement à `True` ne fait que sauter l'étape d'enregistrement et échoue d'emblée |
| `**kwargs` | `Any` | — | transmis à `MovingCameraScene.__init__` (le cadre de vue, etc., voir [MovingCameraScene](01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md)) |

> **Retour** : aucun (construit une instance).

#### Exemple : modification des paramètres du constructeur

La même scène et le même ensemble d'animations, avec seulement quatre paramètres du constructeur modifiés : le réglage par défaut (`0.15`, `3×3`, en haut à droite) et un réglage plus accentué (`0.08`, `4×2.5`, en bas à gauche).

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomBase(ZoomedScene):
    LABEL = ""   # subclasses fill in this clip's title text
    KW = {}      # subclasses fill in the constructor parameters to pass to ZoomedScene.__init__

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # pass the keys in "KW" to ZoomedScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene (it is too small to read here)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the current constructor parameters
        self.add(cap)   # add it to the scene (in a 2D scene text is pinned to the screen by default)
        self.activate_zooming(animate=False)   # switch zooming on: the small window appears instantly, no animation
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # move the target right, out of the view frame
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # the view frame follows it
        win.play(Wait(0.4))   # pause 0.4s and finish
        win.close()   # close the RTM window


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # the default step: frame at 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # the harsher step: frame at 8% = about 12x zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

Ce que fait ce code : chaque clip place une cible trop petite pour être lue (petit texte + deux petits points), `activate_zooming(animate=False)` fait apparaître la petite fenêtre instantanément, puis le cadre de vue de zoom se `move_to` sur la cible — la petite fenêtre affiche immédiatement l'image zoomée. Ensuite la cible sort vers la droite du cadre de vue (la fenêtre devient vide), et le cadre de vue `animate.move_to` la suit pour se réaligner.

La seule différence entre les deux clips réside dans les paramètres du constructeur : le premier est le réglage par défaut `0.15` / `3×3` / en haut à droite, le second est `0.08` / `4×2.5` / en bas à gauche à ras à `0.3`, environ 12x de zoom.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> Remarque : `zoom_factor` est « le cadre de vue par rapport à la petite fenêtre », donc **plus il est petit, plus le zoom est grand** (`0.15` ≈ 6,7x, `0.08` ≈ 12,5x), et non « zoom 0,15x ».
>
> Le cadre de vue `self.zoomed_camera.frame` n'est que le cadre de vue de `MovingCamera` ; `.animate.move_to(...)` dessus fait suivre la cible par la loupe (laisser d'abord la cible sortir puis faire rattraper le cadre est la preuve que le cadre de vue se déplace).
>
> La largeur et la hauteur de la petite fenêtre n'ont aucune relation proportionnelle avec l'image principale, alors mettez ce que vous voulez ; changer de coin ne fait que modifier `zoomed_display_corner`.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

Active le zoom : il enregistre la petite fenêtre dans la caméra principale, la place sur la couche de premier plan et définit `zoom_activated` à `True`. Ce n'est qu'après cela que `self.zoomed_camera.frame` est « le cadre de vue de la loupe », et le fait de l'`animate`-r choisit où zoomer.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False` : la petite fenêtre apparaît en une seule image ; `True` : elle joue d'abord « la caméra avance » puis « la petite fenêtre surgit » en deux animations d'entrée (en interne `self.play`, donc sous RTM réglez d'abord `self.play = win.play`) |

> **Retour** : aucun.

#### Exemple : modification de `activate_zooming(animate)`

La même scène avec seulement le paramètre `animate` modifié, exécutée en deux clips : apparition instantanée vs. avec animations d'entrée.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # subclasses change it to True to see the small window's entrance animation
    LABEL = ""        # subclasses fill in this clip's title text

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # both classes share the same zoom_factor and compare only animate

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # with animate=True, activate_zooming calls self.play internally, so wire it to the window first
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the value of animate
        self.add(cap)   # add it to the scene
        self.activate_zooming(animate=self.ANIMATE)   # False = the small window appears instantly; True = push the camera in first, then pop the window out
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # the small window appears directly
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # play the entrance animations
    LABEL = "activate_zooming(animate=True)"
```

Ce que fait ce code : la classe de base fixe `zoom_factor` à `0.15` et laisse seulement les sous-classes basculer `ANIMATE`. Dans le premier clip `animate=False` : la petite fenêtre apparaît en une seule image et le cadre de vue se place directement sur la cible et commence à zoomer ; dans le second `animate=True` : il joue d'abord « la caméra avance » (le cadre de vue se réduit de plein écran à la taille de zoom), puis « la petite fenêtre surgit » (la fenêtre se déploie depuis le coin), et ce n'est qu'après la fin des animations qu'elle s'aligne sur la cible.

Les deux clips se terminent sur la même image ; la seule différence est la manière dont la petite fenêtre fait son entrée.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> Remarque : avec `animate=True`, `activate_zooming` joue deux animations à la suite, donc sous RTM vous devez d'abord écrire `self.play = win.play`, sinon les animations ne seront pas jouées.
>
> Avant `activate_zooming`, la petite fenêtre n'est pas encore enregistrée dans la caméra principale et n'est pas visible du tout dans l'image, donc `frame.move_to(target)` doit venir **après**. Les deux sous-classes ne diffèrent que par un seul booléen, vous pouvez donc basculer `ANIMATE` et les relancer côte à côte.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

Ils renvoient respectivement l'animation « la caméra avance », l'animation « la petite fenêtre surgit » et le rapport de zoom actuel ; lorsque vous voulez séquencer vous-même l'entrée, utilisez ce trio au lieu de `activate_zooming(animate=True)`.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | durée de l'animation d'avance (`get_zoom_in_animation` uniquement, l'exemple utilise `1.2`) |
| `**kwargs` | `Any` | — | transmis à `ApplyMethod` (les deux méthodes d'animation l'acceptent, par ex. `run_time=0.8`) |

> **Retour** : les deux méthodes d'animation renvoient `ApplyMethod` (transmettez-la à `win.play` pour la jouer) ; `get_zoom_factor` renvoie le rapport de zoom `float` (sans paramètres), mesuré comme `= hauteur du cadre de vue ÷ hauteur de la petite fenêtre`, correspondant au paramètre du constructeur `zoom_factor`.

#### Exemple : fabrication manuelle de `get_zoom_in_animation`

Faites à la main les trois étapes internes à `activate_zooming(animate=True)`, en contrôlant entièrement le rythme, et affichez `get_zoom_factor()` à la fin.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # the default 0.15 step

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # all the animations sequenced by hand below go through win.play
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene

        # do the three steps of activate_zooming(animate=True) by hand, pacing them yourself:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) register the small window into the main camera
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "camera pushes in": the view frame shrinks from full screen to the zoom size
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "small window pops out": it unfolds from the window's position
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # put the view frame and the small window on top

        ratio = self.get_zoom_factor()   # zoom ratio = zoom view-frame height / small-window height
        print("get_zoom_factor() =", ratio)   # print the zoom ratio to the console
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # show a copy at the top as well
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # add it to the scene
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window
```

Ce que fait ce code : il décompose `activate_zooming(animate=True)` et le reconstruit lui-même — (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` enregistre la petite fenêtre dans la caméra principale (c'est la première chose que fait `activate_zooming` en interne), (2) il joue `get_zoom_in_animation(run_time=1.2)` pour que le cadre de vue se réduise de plein écran à la taille de zoom, (3) il joue `get_zoomed_display_pop_out_animation(run_time=0.8)` pour que la petite fenêtre surgisse du coin, puis `add_foreground_mobjects` place le cadre de vue et la petite fenêtre sur la couche supérieure.

Ensuite `get_zoom_factor()` affiche le rapport de zoom à la fois dans la console et en haut de l'écran, et enfin il s'aligne sur la cible pour montrer le résultat zoomé.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> Remarque : l'ordre des trois étapes ne peut pas être mélangé — la petite fenêtre doit être enregistrée avant que les deux animations ne soient jouées, et enfin `add_foreground_mobjects(...)` place le cadre de vue et la petite fenêtre sur la couche supérieure, sinon le contenu de la scène recouvre la petite fenêtre.
>
> `get_zoom_in_animation` a pour défaut `run_time=2` ; lors d'un séquencement manuel, passez votre propre valeur pour correspondre au rythme.
>
> `get_zoom_factor()` renvoie, selon les mesures, `0.15`, exactement la valeur du paramètre du constructeur `zoom_factor` (hauteur du cadre de vue ÷ hauteur de la petite fenêtre).

---

Voir aussi : [MovingCameraScene](01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md), [MovingCamera](../Caméras/02-MovingCamera-la-caméra-mobile.md), [Bases de Scene](../Scènes/01-Bases-de-la-scène.md)