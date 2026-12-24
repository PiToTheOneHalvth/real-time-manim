# Lecture et attente : la famille play / wait

Le cœur du pilotage des animations. Dans RTM, on écrit toujours la lecture comme `win.play(...)`, et les attentes s'écrivent de préférence comme `win.play(Wait(...))`. Les formes manim `self.wait` / `self.pause` / `self.wait_until` fonctionnent aussi, mais il faut d'abord relier `self.play` à `win.play`.

## Paramètres

### `Scene.play` (forme RTM : `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | les animations à jouer ; plusieurs sont autorisées (**jouées en parallèle**, la durée totale est le plus grand `run_time`) ; les constructeurs `.animate...` sont résolus automatiquement |
| `subcaption` | `str \| None` | `None` | texte du sous-titre : le sous-titre de ce play est enregistré à partir de « horloge de début du play + `subcaption_offset` » ; à la fin de l'enregistrement, un `.srt` du même nom est écrit à côté du mp4 de sortie automatiquement (voir [Sous-titres et son](04-Sections-sous-titres-et-son.md)) |
| `subcaption_duration` | `float \| None` | `None` | combien de temps le sous-titre s'affiche (secondes) ; omis = durée réelle de ce play |
| `subcaption_offset` | `float` | `0` | décalage de début (secondes) : horloge du sous-titre = heure de début du play + ce décalage |
| `**kwargs` | `Any` | — | seuls deux sont reconnus : `run_time=secondes` (remplace la durée de chaque animation de ce play), `rate_func=fonction` (remplace la courbe de progression) ; les autres mots-clés affichent un avertissement au lieu d'être ignorés silencieusement |

> **Retour** : aucun. Dans RTM, la méthode de fenêtre est `win.play(...)` ; si votre méthode de scène appelle en interne `self.play` (par ex. `move_camera`, la lecture interne de `Write`), écrivez d'abord `self.play = win.play` pour la relier.

#### Exemple : parallélisme / run_time / rate_func / `.animate` de `win.play`

Mettre deux animations dans un même `play` les rend parallèles ; `rate_func=linear` est une vitesse constante, et si on l'omet, la valeur par défaut est douce (lente aux deux extrémités, rapide au milieu).

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #animation duration: change it to 1.2 to see a half-speed version

    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim scene named "self" to the RTM window named "win"
        a = Circle(color=RED).shift(LEFT * 2.5)   #the circle on the left
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #the square on the right
        self.add(a, b)   #put both objects on screen
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #several animations in one play = played in parallel
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #".animate" builder + linear rate
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #default smooth rate: slow at both ends, fast in the middle
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #Write writing animation
        win.play(Wait(0.4))   #wait 0.4s
        win.close()   #close the RTM window
```

Ce que fait ce code : il fait d'abord `FadeIn` du cercle et du carré en même temps (deux animations dans un même `play` = parallèle, la durée totale est `RUN_TIME`) ; puis utilise `.animate` pour déplacer le cercle vers la droite à vitesse constante et le ramener avec la courbe de progression douce par défaut — même déplacement, courbes de progression différentes ; enfin `Write` écrit une ligne de texte et attend 0.4 seconde pour terminer.

Augmentez `RUN_TIME` et les quatre segments d'animation ralentissent ensemble.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> Remarque : `run_time` / `rate_func` sont les paramètres communs de ce play et remplacent le réglage propre de **chaque** animation ; pour donner à deux animations des durées différentes, séparez-les en deux appels `win.play`. Pour les courbes `rate_func` disponibles, voir [Fonctions de progression](../../08-Utilitaires/02-Rate-functions.md).

### Attendre : `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# RTM's Wait (imported from real_time_manim.vulkan_bind), same params as manim's Wait
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# the manim wait forms (all become one playback internally, so wire self.play = win.play first)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | durée d'attente (secondes) ; doit être > 0, écrire 0 ou une valeur négative lève directement `ValueError` comme manim (voir `validate_run_time`). Préférez `win.play(Wait(0.5))` (le `Wait` de RTM) ; `self.wait(0.5)` est équivalent |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | évaluée à chaque image : la fonction de condition est appelée une fois après chaque image dessinée, et si elle est vraie, l'attente se termine plus tôt (même timing de vérification que manim). Remarque : elle ne prend effet que pendant la lecture en avant (`play` / `wait`) ; l'extraction d'images en accès aléatoire (`FrameServer`) rend toujours la durée complète. Quand la fonction de condition lève une exception, l'attente se termine proprement au lieu de faire planter tout le play. Elle est mutuellement exclusive avec `frozen_frame=True` ; passer les deux lève `ValueError` (la même erreur que manim) |
| `frozen_frame` | `bool \| None` | `None` | contrôle si l'image est « figée » ou « pas à pas » pendant l'attente : `True` = aucun updater n'est piloté pendant toute l'attente et l'image est figée (`self.pause` est exactement cela) ; `False` = les updaters de la scène sont toujours pilotés image par image ; `None` (défaut) décide automatiquement — figée quand il n'y a ni updater, ni fonction de mise à jour au niveau de la scène, ni `stop_condition`, sinon pas à pas. Les mêmes règles que manim |
| `max_time` | `float` | `60` | `wait_until` uniquement : borne supérieure de la durée d'attente ; si `stop_condition` devient vraie plus tôt, elle s'arrête avant cette limite |

#### Exemple : quatre façons d'attendre

`win.play(Wait(...))`, `self.wait` et `self.pause` se comportent à l'identique (image figée, durée honnête). La condition de `self.wait_until` est évaluée à chaque image et se termine plus tôt dès qu'elle est vraie — `lambda: True` est vraie après la première image, donc l'attente ne rend qu'une seule image supplémentaire.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #wait form: four flavors, see the subclasses below

    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   #self.wait / self.pause / self.wait_until all call self.play internally, so wire it up first
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #show the current form at the top of the screen
        sq = Square(color=BLUE).shift(DOWN)   #a static square, to make it clear the picture really doesn't move during the wait
        self.add(tag, sq)   #add the label and the square to the scene
        win.play(FadeIn(sq), run_time=0.3)   #fade in for 0.8s first
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #RTM form: win.play(Wait(seconds))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #manim form: forwarded through self.play, waits 1.0s
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #a pause that freezes the picture, waits 0.8s
        else:
            self.wait_until(lambda: True, max_time=0.3)   #conditional wait; the condition is true after the first frame, so the wait ends immediately
        win.close()   #close the RTM window






```

Ce que fait ce code : le haut de l'écran montre quelle forme d'attente est utilisée, le carré apparaît en fondu pendant 0.3 seconde, puis l'une des quatre attentes est choisie par `FLAVOR`, durant laquelle l'image est complètement figée.

Les quatre segments vidéo sont, dans l'ordre :

- `win.play(Wait(0.5))` (48 images = 18 images de fondu + 30 images d'attente)
- `self.wait(0.5)` (48 images)
- `self.pause(0.3)` (36 images)
- `self.wait_until(lambda: True, max_time=0.3)` (19 images = 18 images de fondu + 1 image d'attente)

La condition du dernier segment est évaluée à chaque image et est vraie après la première image, donc l'attente se termine alors qu'il reste encore une bonne partie de `max_time` — c'est exactement l'usage « attendre jusqu'à une certaine condition ».

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> Remarque : trois pièges.
>
> - ① `self.wait` / `self.pause` / `self.wait_until` appellent tous `self.play` en interne ; oubliez `self.play = win.play` et ils empruntent le propre chemin de rendu de manim, si bien que l'image n'apparaîtra pas dans la fenêtre RTM.
> - ② Dans la famille des attentes, seul `win.play(Wait(...))` utilise le `Wait` de RTM ; `self.wait` et compagnie utilisent le `Wait` de manim, qui porte un `Mobject` vide et pousse un objet vide dans `scene.mobjects` à chaque attente (aucun effet sur l'image, mais `len(self.mobjects)` en compte davantage).
> - ③ `stop_condition` n'est évaluée image par image que pendant la lecture en avant : l'extraction d'images en accès aléatoire (`FrameServer` / `render_at`) rend toujours la durée complète, donc ne l'utilisez pas comme synchronisation d'événements compatible avec l'accès aléatoire.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | une fonction de mise à jour au niveau de la scène appelée à chaque image avec l'intervalle d'image `dt` ; elle s'exécute après tous les updaters au niveau mobject (même ordre que manim). `remove_updater` la retire de la liste, et elle cesse immédiatement de s'exécuter |

Les updaters au niveau mobject (`mobject.add_updater`) sont eux aussi pilotés à chaque image, voir [Updaters](../../02-Mobject/08-Updaters-méthodes-sur-Mobject.md) ; les deux formes peuvent être mélangées.

#### Exemple : updater au niveau de la scène vs au niveau mobject

Dans une même `wait`, le carré bleu (updater au niveau mobject) et le carré rouge (updater au niveau de la scène) montent ensemble avec leurs étiquettes ; après retrait des updaters, les carrés et les étiquettes s'arrêtent dans la deuxième `wait`.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   #a scene method calls self.play internally, so wire it up first
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #a square driven by a mobject-level updater
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #a square driven by a scene-level updater
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #scene level: RTM drives it every frame
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #register the function on the scene
        win.play(Wait(0.5))   #attendre 0,5 s : le carré bleu et son étiquette montent, le carré rouge et son étiquette aussi
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #close the RTM window
```

Ce que fait ce code : il place un carré de chaque côté ; celui de gauche a un updater au niveau mobject (`shift(UP * 1.8 * dt)`, 1,8 unité par seconde), et celui de droite enregistre la même logique sur la scène avec `self.add_updater`.

Pendant la première attente de 0.5 seconde, les deux carrés et leurs étiquettes montent de 0,9 unité en synchronisation — la vitesse est multipliée par `dt`, donc indépendante de la cadence d'images ; les deux types d'updater sont pilotés par RTM à chaque image, et celui au niveau de la scène s'exécute après celui au niveau mobject (conformément à manim). Après retrait de l'updater de scène, de celui du carré et de celui de l'étiquette de gauche, les deux carrés et les deux étiquettes restent immobiles pendant la deuxième attente — l'étiquette de gauche ne continue plus à dériver après l'arrêt de son carré.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> Remarque : la signature de la fonction d'un updater au niveau mobject est à votre convenance : `func()`, `func(m)`, `func(m, dt)` fonctionnent tous (répartis selon le nombre de paramètres) ; les enfants imbriqués dans un `VGroup` sont eux aussi pilotés un par un.
>
> Un updater au niveau de la scène prend toujours un paramètre `dt`, et modifier d'autres objets à l'intérieur de l'updater fonctionne aussi très bien.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `run_time` | `float` | — | la durée à valider (secondes) ; doit être positive, sinon une `ValueError` est levée |
| `method` | `Callable` | — | la méthode affichée dans le message d'erreur (par ex. `self.play`) |
| `parameter_name` | `str` | `"run_time"` | le nom du paramètre affiché dans le message d'erreur |

Retourne le `float` validé (une durée plus courte qu'une image fait l'objet d'un avertissement et est ramenée à une image).

`win.play` **l'appelle** désormais pour vous : écrire `run_time` à 0 ou une valeur négative lève directement `ValueError` (l'erreur conviviale de manim), une durée plus courte qu'une image fait l'objet d'un avertissement et est ramenée à une image ; `wait` / `wait_until` passent aussi par `play` et sont protégées de la même manière. Vous pouvez également l'appeler manuellement quand vous écrivez votre propre classe d'animation qui a besoin de valider une durée ; pas de vidéo.

---

Voir aussi : [Bases de la scène](01-Bases-de-la-scène.md) · [Sous-titres et son](04-Sections-sous-titres-et-son.md) · [Paramètres de play et wait](../../03-Animations/Commun/02-Paramètres-de-Scene.play-wait-pause-wait_until.md) · [Updaters](../../02-Mobject/08-Updaters-méthodes-sur-Mobject.md) · [Méthodes d'enregistrement](../../00-Premiers-pas/03-Méthodes-d-enregistrement.md)
