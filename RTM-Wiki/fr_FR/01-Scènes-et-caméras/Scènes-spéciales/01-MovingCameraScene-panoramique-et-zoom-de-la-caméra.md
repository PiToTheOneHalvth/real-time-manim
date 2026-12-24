# MovingCameraScene (panoramique et zoom de la caméra)

Une scène dont la caméra peut se déplacer : le frame de vue `self.camera.frame` est un `ScreenRectangle`, et l’animer effectue un panoramique et un zoom sur la vue. Tant que `frame` se déplace, toute la scène est considérée comme « en mouvement » et est redessinée image par image.

## Paramètres

### classe MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | classe de caméra. **Vous pouvez passer** : `MovingCamera` (défaut), `MultiCamera` (elle possède aussi un `frame`, plus une caméra de zoom supplémentaire), toute autre sous-classe de `Camera` ; **déconseillé** : `Camera` — elle n’a pas de `frame`, et tout le panoramique et le zoom cessent de fonctionner |
| `**kwargs` | `Any` | — | transmis à `Scene.__init__` ; **seuls les quatre mots-clés ci-dessous** peuvent être passés (`camera_class` est déjà occupé par le paramètre du même nom sur la ligne ci-dessus), tout autre élément lève `TypeError` |

> **Retourne** : rien (construit une instance).

Les quatre mots-clés que `**kwargs` accepte :

| Mot-clé | Type / Défaut | Valeurs acceptées | Vaut-il la peine de le changer ? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (prend `config.seed`) | tout entier | vous pouvez le changer ; codez en dur un nombre pour la reproductibilité ; les différences d’images se trouvent dans l’exemple ci-dessous |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **pas la peine de le changer** : RTM pilote les updaters à chaque image, et les deux valeurs produisent un rendu identique lors des tests |
| `skip_animations` | `bool` / `False` | `True`, `False` | **pas la peine de le changer** : RTM n’emprunte pas le chemin d’omission de manim, `animate` s’exécute normalement, et les images sont identiques lors des tests |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | normalement laisser vide | **pas la peine de le changer** : RTM gère la fenêtre et l’enregistrement lui-même ; un renderer personnalisé n’a pas été essayé, donc ne prenez pas ce risque |

#### Exemple : changer `camera_class`

Le frame de vue `self.camera.frame` n’existe que lorsque `camera_class` vaut `MovingCamera` (le défaut) ; passez à un `Camera` simple et `frame` disparaît, donc tout le panoramique et le zoom cessent de fonctionner.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # classe de caméra : remplacez-la par "Camera" et relancez, le frame de vue disparaît

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # passer "camera_class" à Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # carré bleu à gauche du frame
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # carré rouge à droite du frame
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # ligne 1 : nom de la classe de caméra actuelle
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # ligne 2 : y a-t-il un frame de vue
        ).arrange(DOWN, buff=0.08)   # empiler les deux lignes verticalement
        head.move_to(left)   # placer les deux lignes dans le carré gauche ; elles grossissent aussi quand la caméra zoome
        self.add(left, right, head)   # ajouter les trois objets à la scène
        win.play(FadeIn(left), run_time=0.9)   # faire apparaître le carré gauche en fondu
        if hasattr(self.camera, "frame"):   # seul "MovingCamera" a "frame" ; un "Camera" simple n’entre jamais dans cette branche
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # réduire le frame à 4 et le déplacer à gauche = zoom avant
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # agrandir le frame à 14 et le recentrer = zoom arrière
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il ouvre d’abord une fenêtre RTM et y lie la scène courante, puis place un carré de chaque côté du frame et dispose deux lignes de texte — « quelle caméra est utilisée » et « cette caméra a-t-elle un frame de vue » — dans le carré gauche.

Pendant la lecture, il fait apparaître le carré gauche en fondu, puis vérifie si `self.camera` possède un `frame` : si oui, il réduit le frame à 4 et le déplace vers le carré gauche (zoom avant), puis l’agrandit à 14 et le recentre (zoom arrière) ; sinon, il ne fait rien et attend simplement 0,5 s. Changez donc `CAM` en `Camera`, relancez, et le panoramique et le zoom ne se produisent jamais, tandis que les deux lignes passent de `frame=True` à `frame=False`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> **Remarque** : `MLWindow(w, h)` produit exactement la taille demandée ; une combinaison valide mais non testée imprime une ligne d’indication, et une taille hors limites lève `OutputFormatError`.
>
> Les deux étiquettes se trouvent **à l’intérieur** du carré (coordonnées monde), donc elles grossissent avec lui lorsque la caméra zoome — ce qui est exactement la preuve que « la caméra se déplace vraiment ».
>
> De plus, après être passé à `Camera`, `self.camera.frame` n’existe pas, et l’exemple se rabat sur la branche `hasattr` — si votre propre code écrit directement `self.camera.frame`, cela lève `AttributeError`.

#### Exemple : changer `**kwargs`

`**kwargs` est transmis tel quel à `Scene.__init__`. `random_seed` change la séquence aléatoire, ce qui est directement visible ; lors des tests, `always_update_mobjects` / `skip_animations` ne changent pas les images de RTM (voir le tableau `**kwargs` au début de cette section).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # graine aléatoire : remplacez-la par 7 et relancez, l’ordre des couleurs de la rangée de carrés change

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # transmettre "random_seed" à Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # afficher la graine actuelle en haut de l’écran
        order = [0, 1, 2, 3, 4]   # préparer une liste d’indices 0~4
        random.shuffle(order)   # mélanger ; le résultat est décidé par le paramètre de constructeur "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # cinq couleurs
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # afficher l’ordre dans la console pour comparaison
        win.play(FadeIn(g), run_time=1.0)   # faire apparaître toute la rangée en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il mélange `[0, 1, 2, 3, 4]` avec la séquence aléatoire décidée par `random_seed`, puis fait apparaître en fondu cinq carrés colorés disposés de gauche à droite dans l’ordre mélangé, tandis que la graine actuelle s’affiche en haut de l’écran et que le résultat du mélange est aussi affiché dans la console.

La scène n’a pas d’autre source d’aléatoire, donc l’ordre des couleurs de la rangée est entièrement décidé par le seul nombre `random_seed`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> **Remarque** : `random_seed` n’affecte que les nombres aléatoires, pas l’animation elle-même ; codez `SEED` en dur si vous voulez que chaque exécution donne un résultat identique, et un autre entier donne un autre arrangement. De plus, `Square` est en contour seul par défaut, sans remplissage ; pour un carré plein, ajoutez vous-même `.set_fill(color, 0.6)`.

Avec seulement ce nombre changé dans la même scène, les deux vidéos diffèrent pixel par pixel — tandis que changer uniquement les autres paramètres (comme `always_update_mobjects`, `skip_animations`) fait produire à RTM deux images identiques octet pour octet :

| `**kwargs` | Mesure RTM |
| --- | --- |
| `random_seed` | les images changent avec la graine (tableau ci-dessus) |
| `always_update_mobjects` | aucune différence : RTM pilote les updaters à chaque image, contrairement au « un Wait immobile fige tout » de manim |
| `skip_animations` | aucune différence : RTM n’emprunte pas le chemin d’omission de manim, `animate` s’exécute normalement |

### self.camera.frame (le frame de vue)

**Ce qu’il fait** : le mobject de frame de vue de la caméra (`ScreenRectangle`). Appeler `save_state()` / `animate.set(width=...)` / `Restore(...)` dessus effectue un panoramique et un zoom sur la vue ; il est fourni par `MovingCamera` et n’a pas de paramètre de constructeur propre.

Les propriétés que vous pouvez lire et écrire directement sont ci-dessous (les modifier avec `.animate` produit un mouvement de caméra) :

| Paramètre | Type | Défaut | Valeurs acceptées | Vaut-il la peine de le changer ? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | tout nombre positif, couramment `2` ~ `14` | vous pouvez le changer (le zoom, c’est exactement cela) ; ne le rendez pas si petit qu’aucun objet ne tienne, sinon tout l’écran devient noir |
| `height` | `float` | `8.0` | tout nombre positif | **pas la peine de le définir directement** : `width` / `height` sont verrouillés en 16:9, changez l’un et l’autre suit automatiquement (`width=4` → `height=2.25`) |
| position (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (centre du frame) | toutes coordonnées | vous pouvez le changer (le panoramique, c’est exactement cela) ; notez que `center()` est une méthode et ne peut pas recevoir d’affectation |

**Retourne** : la propriété elle-même est un `ScreenRectangle` ; vous pouvez lire et écrire sa position et sa taille (défaut `height=8.0`, `width=14.222`).

#### Exemple : `self.camera.frame`

`set(width=...)` ne change que le zoom et `move_to(...)` ne change que le centre — les deux tâches sont clairement séparées ; `save_state()` + `Restore(...)` ramène la caméra à la vue complète initiale.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # largeur du frame de vue : mettez 2.0 pour un pas plus rapproché, 14.0 pour la vue complète

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # la cible de gauche
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # la cible de droite
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # afficher la largeur actuelle du frame de vue

        def pin(m):   # garder l’étiquette en bas du frame de vue et la mettre à l’échelle avec la largeur du frame, pour que sa taille à l’écran ne change jamais
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # épingler l’étiquette de largeur en bas du frame de vue
        self.add(a, b, t)   # ajouter les trois objets à la scène
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # hauteur par défaut 8.0, largeur 14.222
        self.camera.frame.save_state()   # mémoriser l’état actuel (vue complète) pour que Restore puisse le restaurer plus tard
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # changer seulement la largeur = zoom uniquement, le centre du frame ne bouge pas
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # changer seulement le centre = panoramique uniquement, le zoom ne change pas
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # la largeur est toujours la valeur définie ci-dessus, le centre s’est déplacé vers a
        win.play(Restore(self.camera.frame), run_time=1.5)   # retour à la vue complète depuis save_state
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place d’abord un carré de chaque côté et une étiquette de largeur qui suit la caméra en bas, et affiche la taille initiale du frame de vue (`height=8.0`, `width=14.222`), puis `save_state()` mémorise la vue complète.

Ensuite, il effectue trois étapes dans l’ordre — changer seulement `width` (le centre du frame ne bouge pas, seul le zoom change), changer seulement `move_to` (le zoom ne change pas, seul le panoramique change), et `Restore` pour revenir d’un coup à la vue complète d’origine, puis attend 0,5 s et termine. La console affiche la taille avant et après le zoom, où l’on voit que la largeur devient `WIDTH` et que la hauteur suit automatiquement en 16:9.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> **Remarque** : le frame de vue est en 16:9, donc `set(width=...)` calcule `height` pour vous (`width=4` → `height=2.25`) ; par conséquent, ne changez **pas** `height` vous-même, sinon le rapport d’aspect se casse.
>
> Ne zoomez pas trop fort non plus — lorsque `width` est si petit qu’aucun objet ne tient, tout l’écran est noir ; l’exemple place les deux carrés à `±1.5` précisément pour qu’il reste quelque chose dans le frame à `width=2.0`.
>
> L’étiquette de largeur est épinglée en bas du frame de vue et mise à l’échelle avec la largeur du frame, donc elle semble toujours de la même taille à l’écran, quel que soit le zoom.

Les trois largeurs de frame de vue produisent trois images visiblement différentes ; dans chaque clip, `move_to(a)` ne déplace que le centre et `Restore` réinitialise à la fois le zoom et le centre.

---

Voir aussi : [MovingCamera](../Caméras/02-MovingCamera-la-caméra-mobile.md), [ZoomedScene](03-ZoomedScene-scène-de-zoom-en-picture-in-picture.md), [Bases des scènes](../Scènes/01-Bases-de-la-scène.md)
