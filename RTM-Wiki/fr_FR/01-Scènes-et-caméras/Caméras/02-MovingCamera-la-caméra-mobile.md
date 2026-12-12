# MovingCamera (la caméra mobile)

Une caméra qui suit le viseur `frame` : où que soit le `frame` et quelle que soit sa taille, l'image montre cette portion d'espace. Cette page couvre les paramètres de constructeur **propres** à la caméra, ses attributs et `auto_zoom` ; l'animation du viseur pour le panoramique/zoom/inclinaison (`frame.animate`, `Restore`) est traitée sur la page [MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md).

## Paramètres

### classe MovingCamera (paramètres du constructeur)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | le mobject viseur ; **ne le passez pas** : même si vous le faites, `Camera.__init__` le réinitialise à la valeur par défaut — à la fin de la construction il écrit tour à tour `frame_height`/`frame_width`/`frame_center`, ramenant un viseur personnalisé à 8.0×14.222 et le replaçant à l'origine ; mesuré, le passer revient à ne pas le passer (images identiques octet pour octet dans les deux moteurs) |
| `fixed_dimension` | `int` | `0` | quel côté est fixé lors de l'ajustement du frame (0 = dériver la hauteur à partir de la largeur) ; **ne le passez pas** : en 0.21 il est stocké mais inutilisé (le code qui le lit est commenté), donc rien de ce que vous passez ne change l'image |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | couleur du contour du viseur ; affecte le contour propre du viseur : par défaut le frame n'est pas dans la scène et aucun des deux n'est dessiné ; quand vous faites explicitement `self.add(self.camera.frame)` et que le contour est visible, **RTM le dessine désormais aussi** |
| `default_frame_stroke_width` | `int` | `0` | largeur du contour du viseur ; comme ci-dessus (défaut `0` = aucune sortie de pixel, aucun changement sur les rendus existants) |
| `**kwargs` | `Any` | — | transmis à `Camera.__init__` (par ex. `background_color`, voir [Camera](01-Caméra-la-caméra-de-base-Cairo.md)) |

**Retours** : aucun (construit une instance). Attributs courants (tous lisibles/modifiables, voir la section suivante) : `frame_height`, `frame_width`, `frame_center` ; `frame` lui-même est le mobject viseur (panoramique/zoom/inclinaison en le modifiant, voir la page MovingCameraScene).

Pourquoi cette section n'a pas de vidéo : `frame` est ramené à la valeur par défaut par `Camera.__init__` et `fixed_dimension` est stocké mais inutilisé (les deux moteurs pareil) ; les deux paramètres de contour ne dessinent le viseur que si vous `add` explicitement `self.camera.frame` à la scène, et un frame avec la largeur de contour par défaut 0 et un remplissage 0 ne produit aucune sortie de pixel dans l'un ou l'autre moteur, donc rendre un segment avec les valeurs par défaut ne montre aucune différence.

Accessoirement, `camera_class` de `Scene` n'accepte qu'une **classe**, et le moteur de rendu construit la caméra par un appel `camera_class()` sans argument. Pour vraiment passer des paramètres de constructeur, il faut utiliser `functools.partial(MovingCamera, ...)` ou une sous-classe surchargeant les valeurs par défaut — cela ne vaut pas la peine pour ces paramètres.

### MovingCamera.frame_height / frame_width / frame_center (propriétés)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | hauteur actuelle de l'image (unités manim) ; **accepte** tout nombre positif ; l'affecter **conjointement** à `frame_width` dans une paire 16:9 est ce qui donne un zoom proportionnel |
| `frame_width` | `float` | `14.222` | largeur actuelle de l'image ; **accepte** tout nombre positif ; la modifier seule, ou `frame_height` seul, déforme l'image (voir la remarque) |
| `frame_center` | `Point3DLike` ou `Mobject` | `[0, 0, 0]` (centre de l'image) | centre du viseur ; **accepte** toutes coordonnées, ou vous pouvez passer directement un mobject (la caméra s'y déplace) |

**Retours** : le getter renvoie `float` / `Point3D` ; le setter ne renvoie rien (prend effet immédiatement).

#### Exemple : frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #la hauteur d'image que vous voulez voir : mettez-la à 2.0 et relancez pour zoomer 4×

    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        cam = self.camera   #la caméra mobile intégrée à MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #la cible de gauche
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #la cible de droite
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #la hauteur et la largeur du viseur (placées dans l'image : après un zoom avant, une étiquette collée au bord sort de l'écran)
        self.add(a, b, info)   #ajoute les deux carrés et la lecture à la scène
        win.play(FadeIn(a, b), run_time=0.5)   #les deux carrés apparaissent en fondu : à ce stade encore le frame par défaut
        win.play(Wait(0.4))   #pause 0.4s
        cam.frame_height = self.HEIGHT   #change la hauteur
        cam.frame_width = self.HEIGHT * 16 / 9   #change la largeur pour correspondre en 16:9 : seule une affectation par paire donne un zoom proportionnel
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #rafraîchit la lecture
        win.play(Wait(1.0))   #pause 1.0s pour voir l'image zoomée
        win.close()   #ferme la fenêtre RTM


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        cam = self.camera   #la caméra mobile intégrée à MovingCameraScene
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #la cible de gauche
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #la cible de droite
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #centre du viseur
        self.add(a, b, info)   #ajoute les deux carrés et la lecture à la scène
        win.play(FadeIn(a, b), run_time=0.5)   #les deux carrés apparaissent en fondu
        win.play(Wait(0.4))   #pause 0.4s
        cam.frame_center = b   #place le centre du viseur sur le carré rouge (un tableau de coordonnées est aussi accepté)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #rafraîchit la lecture
        win.play(Wait(1.0))   #pause 1.0s : la caméra fait un panoramique vers la droite
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : le premier segment montre d'abord deux carrés espacés de 5 unités au frame par défaut (`8.00 × 14.22`), puis fixe `frame_height` à 4.0 et `frame_width` à 7.11 en 16:9 — affecter les deux est ce qui donne un unique zoom proportionnel propre, l'image devient instantanément un gros plan 2×, et la lecture se rafraîchit en phase.

Le second segment illustre le panoramique : `cam.frame_center = b` déplace tout le centre du viseur sur le carré rouge (cette ligne accepte aussi un tableau de coordonnées, par ex. `cam.frame_center = [4, 0, 0]`), l'image fait un panoramique vers la droite, le carré rouge est centré et le carré bleu sort du champ.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> Remarque :
>
> - `frame_height`/`frame_width` sont deux setters **indépendants** — modifier **l'un** seul étire le viseur hors du 16:9 : CE met à l'échelle chacun des deux axes séparément (déformant l'image), tandis que RTM met à l'échelle proportionnellement par la hauteur et ignore entièrement la largeur, si bien que les deux moteurs diffèrent.
> - pour un zoom proportionnel sûr : affectez la paire en 16:9 (comme dans l'exemple), ou utilisez `frame.animate.set(width=...)` (il se verrouille automatiquement sur 16:9, voir la page MovingCameraScene).
> - placer le texte de lecture dans l'image (`move_to(UP * 1.6)`) est aussi un petit piège : après un zoom avant, un texte collé au bord par `to_edge(UP)` sort directement de l'écran.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

Pointe automatiquement la caméra vers un groupe d'objets et zoome pour les cadrer exactement. Valable uniquement pour du contenu 2D dans le plan XY (il est imprécis si la caméra a été pivotée).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | les objets sur lesquels se concentrer ; un seul mobject ou une liste fonctionnent tous deux |
| `margin` | `float` | `0` | marge supplémentaire du viseur (unités manim) ; tout nombre non négatif ; **ajoutée uniquement du côté « le plus serré »** (la taille est décidée par celui de la largeur/hauteur dont le ratio est le plus grand) |
| `only_mobjects_in_frame` | `bool` | `False` | `True` : ne considérer que les objets **actuellement à l'écran**, et ignorer ceux hors écran |
| `animate` | `bool` | `True` | `True` renvoie un constructeur d'animation jouable (à passer à `win.play`) ; `False` prend effet immédiatement, l'image saute directement là |

**Retours** : quand `animate=True`, un constructeur d'animation jouable ; sinon le viseur mis à jour.

#### Exemple : auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        cam = self.camera   #la caméra mobile intégrée à MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #le carré de gauche
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #le cercle de droite
            Dot(color=YELLOW).shift(DOWN * 2),   #le petit point en dessous
        )   #les trois objets en un seul groupe
        self.add(group)   #ajoute les trois objets à la scène
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #zoome avec une animation pour cadrer exactement les trois objets
        win.play(Wait(0.6))   #pause 0.6s
        win.close()   #ferme la fenêtre RTM


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        cam = self.camera   #la caméra mobile intégrée à MovingCameraScene
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #le carré de gauche
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #le cercle de droite
            Dot(color=YELLOW).shift(DOWN * 2),   #le petit point en dessous
        )   #les trois objets en un seul groupe
        self.add(group)   #ajoute les trois objets à la scène
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False : prend effet immédiatement, l'image saute directement là
        win.play(Wait(1.0))   #pause 1.0s
        win.close()   #ferme la fenêtre RTM


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        cam = self.camera   #la caméra mobile intégrée à MovingCameraScene
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #un carré loin à gauche
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #le cercle de droite
        self.add(sq, circ)   #ajoute le carré et le cercle à la scène
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #zoome d'abord sur le cercle : le carré sort du cadre
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #le carré est hors écran et ignoré : la caméra ne bouge pas
        win.play(Wait(0.5))   #pause 0.5s
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #sans restriction : le carré compte aussi, donc la caméra dézoome
        win.play(Wait(0.5))   #pause 0.5s et on termine
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : la vidéo comporte trois segments successifs.

- le premier réunit trois objets (carré, cercle, petit point) en un seul groupe ; `cam.auto_zoom(group, margin=0.5)` renvoie une animation qui « ajuste le viseur autour d'eux », et la jouer avec `win.play` donne un zoom avant fluide plus une demi-unité de marge.
- le second utilise le même groupe et la même marge mais `animate=False` — aucune animation n'est renvoyée, et l'image saute directement à la vue cible au moment de l'appel.
- le troisième couvre `only_mobjects_in_frame` : il zoome d'abord sur le cercle de droite (poussant le carré de gauche hors du cadre), puis appelle `[cercle, carré]` avec `only_mobjects_in_frame=True` — le carré est hors écran et ignoré, donc la caméra ne bouge pas d'un pouce ; enfin le même appel sans la restriction compte aussi le carré, donc la caméra dézoome pour cadrer les deux.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> Remarque :
>
> - `auto_zoom` renvoie un constructeur d'animation `frame.animate`, et il **doit** être remis à `win.play` pour bouger (avec `animate=False` il se contente de corriger le viseur et renvoie, donc ne l'enveloppez pas dans `play`).
> - `margin` n'est pas ajouté pour moitié à chacun des quatre côtés — il est ajouté entièrement à la taille du côté qui est proportionnellement le plus serré.
> - l'usage typique de `only_mobjects_in_frame=True` est « se concentrer sur ce qui est déjà dans le plan actuel, ne pas secouer la caméra pour atteindre des objets hors écran ».

---

Voir aussi : [Camera](01-Caméra-la-caméra-de-base-Cairo.md), [MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md), [ZoomedScene](../Scènes-spéciales/03-ZoomedScene-scène-de-zoom-en-picture-in-picture.md), [Bases de Scene](../Scènes/01-Bases-de-la-scène.md)