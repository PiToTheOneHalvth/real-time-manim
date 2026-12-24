# Bases de la scène

Un script RTM = une classe qui hérite de `Scene` + une méthode `construct()` redéfinie. `setup()` s'exécute en premier, pour préparer les objets partagés ; `construct()` s'exécute ensuite, et toute votre animation se place ici.

RTM pilote ce processus directement depuis le module record — il ne passe ni par la ligne de commande `manim`, ni par `Scene.render`.

## Paramètres

### class Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **ne pas passer** : RTM prend en charge la fenêtre et l'enregistrement lui-même, donc un renderer personnalisé n'a pas de sens |
| `camera_class` | `type[Camera]` | `Camera` | la classe de caméra utilisée par cette scène. **accepte** toute sous-classe de `Camera` ; les scènes spéciales la remplacent automatiquement (par ex. [MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md) utilise `MovingCamera`) ; vous ne la passez normalement pas à la main |
| `always_update_mobjects` | `bool` | `False` | **déconseillé de modifier** : cela n'affecte que la décision de RTM concernant un « Wait statique » (figer ou avancer le comptage des images) ; la sortie mesurée ne montre aucune différence |
| `random_seed` | `int \| None` | `None` (prend `config.seed`) | graine aléatoire ; codez un nombre en dur pour la reproductibilité. **accepte** tout entier ; l'image change avec la graine (voir l'exemple) |
| `skip_animations` | `bool` | `False` | **déconseillé de modifier** : RTM n'emprunte pas le chemin de skip de manim, `animate` s'exécute comme d'habitude ; la sortie mesurée ne montre aucune différence |

> **Retour** : aucun (construit une instance). **Ne** redéfinissez **pas** imprudemment `__init__` dans votre propre scène : ne le redéfinissez que lorsque vous devez passer des paramètres de constructeur (comme `random_seed`), et transmettez `super().__init__(...)` ; mettez toute autre préparation dans `setup()`.

#### Exemple : les paramètres du constructeur `Scene.__init__`

Parmi les cinq paramètres, seul `random_seed` est directement visible : changez juste ce nombre dans la même scène et la disposition des couleurs des cinq carrés change. Les valeurs courantes de `camera_class` / `always_update_mobjects` / `skip_animations` sont aussi affichées à l'écran.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #graine aléatoire : passez-la à 7 et relancez ; l'ordre des couleurs des cinq carrés change

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #passe « random_seed » à Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #trois lignes d'étiquettes : affichent à l'écran les valeurs courantes des paramètres du constructeur
        order = [0, 1, 2, 3, 4]   #prépare une liste d'indices 0..4
        random.shuffle(order)   #mélange ; le résultat n'est déterminé que par « random_seed »
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #cinq couleurs
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #crée les carrés dans l'ordre des indices mélangés
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #dispose de gauche à droite en une rangée ; ordre des couleurs = ordre du mélange
        self.add(info, row)   #ajoute les étiquettes et cette rangée de carrés à la scène
        win.play(FadeIn(row), run_time=1.0)   #fait apparaître toute la rangée en fondu
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il redéfinit `__init__` pour passer `SEED` au `random_seed` de `Scene.__init__` ; puis dans `construct` il utilise la séquence aléatoire déterminée par cette graine pour mélanger `[0, 1, 2, 3, 4]` et fait apparaître en fondu une rangée de cinq carrés colorés dans l'ordre mélangé. Le haut de l'écran affiche les valeurs courantes de `random_seed`, `camera_class` et des deux autres paramètres booléens.

La scène entière n'a pas d'autre source d'aléatoire, donc l'ordre des couleurs de cette rangée est entièrement décidé par le seul nombre `random_seed` — la première moitié de la vidéo est `SEED = 1` (vert, jaune, blanc, bleu, rouge) et la seconde moitié est `SEED = 7` (blanc, bleu, jaune, rouge, vert).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> Remarque : `random.seed` / `np.random.seed` sont déjà initialisés dans `Scene.__init__`, et tout appel aléatoire ultérieur dans votre code consomme cette graine ; pour obtenir exactement le même résultat à chaque exécution, codez `SEED` en dur.
>
> La valeur par défaut est `camera_class=Camera`, soit la `Camera` affichée à l'écran ; pour une caméra spéciale comme `MovingCamera`, voir [MovingCamera](../Caméras/02-MovingCamera-la-caméra-mobile.md).

### Cycle de vie de la scène : `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| Méthode | Quand elle s'exécute | RTM l'appelle ? | Description |
| --- | --- | --- | --- |
| `setup()` | avant `construct()` | oui | aucun paramètre, aucune valeur de retour. Placez ici la préparation des objets partagés (carrés, graphiques, réglage de la caméra) ; c'est aussi ce qui initialise les sous-classes telles que `MovingCameraScene` et `ZoomedScene` |
| `construct()` | après `setup()` | oui | aucun paramètre, aucune valeur de retour. Tout votre code d'animation va ici : placez les choses à l'écran avec `add(...)`, jouez les animations avec `win.play(...)`, retirez-les avec `remove(...)` |
| `tear_down()` | au moment où la scène se termine | oui | aucun paramètre, aucune valeur de retour. manim l'appelle à la fin de `Scene.render()` ; RTM l'appelle depuis le cycle de vie du record (`scene_lifecycle` dans `real_time_manim/record.py`) dans un try/finally, garantissant qu'elle s'exécute **une fois** tant sur le chemin normal que sur celui d'exception, et elle se contente d'exécuter votre hook sans déclencher le second nettoyage de l'écrivain de fichier (vérifié par le pytest `tests/test_gap_wait_timeline.py`). Vous pouvez aussi placer le nettoyage de fin à la fin de `construct()` (même après `win.close()`) |

#### Exemple : squelette de script (setup → construct)

Le carré préparé dans `setup` est dessiné dans `construct`, ce qui prouve que `setup` s'exécute bien en premier ; le print dans `tear_down` apparaît quand la scène se termine.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup s'exécute avant construct ; utilisez-le pour préparer les objets partagés

    def tear_down(self):
        print("tear_down ran")   #(RTM appelle aussi ceci depuis le 2026-10-16 : le try/finally du cycle de vie du record garantit une exécution)

    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = MathTex(r"\text{setup} \to \text{construct}", font_size=40, color=YELLOW).to_edge(UP)   #on-screen title (Typst math typesetting)
        self.add(title)   #ajoute le titre à la scène
        win.play(Create(self.square), run_time=1.5)   #dessine le carré préparé dans setup()
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : `setup()` crée un carré bleu et le conserve sur `self.square` ; `construct()` ouvre une fenêtre RTM, place une ligne de titre en haut, puis dessine ce carré avec `Create` et enfin attend 1,6 seconde pour terminer.

Que le carré puisse être dessiné prouve que `setup()` s'exécute avant `construct()`. `tear_down()` s'exécute quand la scène se termine et affiche `tear_down ran` dans la console — lancez-la une fois pour vérifier.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> Remarque : `MLWindow(w, h)` utilise la taille que vous passez ; une combinaison valide mais non testée imprime une ligne d'indication, et une taille hors limites lève `OutputFormatError`.
>
> Placez dans `setup()` toute préparation partagée par plusieurs scènes — RTM a ajouté un appel de cycle de vie dédié pour cela, et le viseur `self.camera.frame` de `MovingCameraScene` est créé dans `setup()`.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | quand vaut `True`, ouvre la visionneuse de fichiers après le rendu |

Renvoie un `bool` (`True` signifie que la scène doit être relancée).

**RTM ne passe pas par `Scene.render`** : le module record (`fast_record_scene` / `record_scene`) pilote directement la scène en `setup` → `construct` et prend en charge l'enregistrement, donc la finalisation dans `render` (le `finish` de l'écrivain de fichier, « ouvrir la visionneuse de fichiers ») n'a jamais lieu — `tear_down` est désormais appelée par le cycle de vie du record à la finalisation (voir la section précédente). Aucune vidéo n'est produite ; pour obtenir une sortie, utilisez `fast_record_scene(...)` de [Méthodes d'enregistrement](../../00-Premiers-pas/03-Méthodes-d-enregistrement.md).

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| Attribut | Type | Défaut | Description |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | une instance de `camera_class` | un attribut directement lisible : l'objet caméra de la scène courante. Pan/zoom/inclinaison revient juste à changer son état (par ex. `self.camera.frame`) ; voir [Camera](../Caméras/01-Caméra-la-caméra-de-base-Cairo.md) |
| `self.time` | `float` | s'accumule avec les images émises | **utilisable** : chaque image dessinée ajoute le `dt` de cette image (conforme à la sémantique `add_frame` de manim ; une image non dessinée n'ajoute rien). Pour savoir « combien de secondes se sont écoulées » lisez-la directement, ou accumulez `run_time` vous-même |

#### Exemple : lire `Scene.time` image par image

Le carré se déplace et le temps passe pendant que l'étiquette s'actualise à chaque image — preuve directe que `self.time` s'accumule avec les images émises.

```python
from real_time_manim import (
    Scene,
    Square, Text, MathTex, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        sq = Square(color=GREEN).shift(DOWN)   #un carré qui bouge, prouvant que le temps passe réellement
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #étiquette affichant self.time

        def show_time(m):   #actualise « self.time » dans l'étiquette à chaque image
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #updater au niveau du mobject : RTM le pilote à chaque image
        self.add(sq, label)   #ajoute le carré et l'étiquette à la scène
        win.play(sq.animate.shift(RIGHT * 4), run_time=1.5, rate_func=linear)   #le carré se déplace vers la droite à vitesse constante
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il attache à l'étiquette un updater au niveau du mobject qui actualise `self.time` en texte à chaque image ; pendant ce temps le carré se déplace vers la droite à vitesse constante pendant 0,8 seconde, donc le temps s'écoule et l'étiquette grimpe avec lui.

`self.time` lit l'horloge cumulative du renderer : chaque image dessinée par la Timeline ajoute un `dt` d'une image à `renderer.time` (les images non dessinées ne comptent pas), la même sémantique que `add_frame` de manim.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> Remarque : lorsque vous avez besoin de savoir « à quelle seconde nous sommes maintenant », lisez `self.time` directement (elle s'accumule une fois par image dessinée, et n'avance pas quand une image n'est pas dessinée) ; pour l'afficher à l'écran, actualisez un `Text` avec un updater comme dans l'exemple, ou utilisez un `ValueTracker` pour transformer le temps en valeur visible.
>
> `self.camera` est pleinement utilisable : c'est un objet caméra ordinaire, et des opérations comme changer `frame` ou `set(width=...)` sont toutes reconnues par RTM.

---

Voir aussi : [Afficher du contenu](02-Afficher-du-contenu-add-remove-et-ordre-z.md) · [Jouer et attendre](03-Lecture-et-attente-la-famille-play-wait.md) · [Démarrage rapide](../../00-Premiers-pas/02-Démarrage-rapide.md) · [Méthodes d'enregistrement](../../00-Premiers-pas/03-Méthodes-d-enregistrement.md)
