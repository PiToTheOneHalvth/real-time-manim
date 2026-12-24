# Utilitaires d'updater (niveau module)

Fonctions de commodité de niveau module fournies par `manim.animation.updaters` : redessiner en une ligne, translation/rotation régulière et transformation d'une animation en updater.

## Paramètres

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | callable sans paramètre | — | une fonction fabrique renvoyant un nouveau `Mobject` |

> **Renvoie** : le `Mobject` avec son updater déjà attaché (c'est-à-dire le premier résultat de `func()`) ; il suffit de l'ajouter avec `self.add(...)`. La manière standard de faire piloter par un `ValueTracker` « une forme qui dépend de la valeur courante » — à chaque image, la fabrique est réexécutée et son résultat est `become`.

#### Exemple : un point sur une piste

Un `ValueTracker` se déplace le long d'une piste et `always_redraw` redessine un point à partir de la valeur courante à chaque image — la position du point suit le nombre en temps réel.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        alpha = ValueTracker(0.0)   # tracker de valeur
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   # un morceau de piste
        self.add(track)   # ajouter à la scène
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   # redessiner le point à partir de la valeur courante à chaque image
        self.add(bead)   # ajouter à la scène (la valeur de retour est l'objet avec son updater attaché)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   # piloter le tracker : le point se déplace régulièrement le long de la piste
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la piste grise va de `x=-3` à `x=+3` ; pendant que le `ValueTracker` s'anime de 0 à 6, `always_redraw(lambda: Dot(...))` construit un tout nouveau point **à chaque image** — sa position est calculée à partir de `alpha.get_value()` et `become` sur l'ancien point.

L'effet est un point rouge glissant régulièrement le long de la piste : le nombre change et la forme est toujours calculée et dessinée sur-le-champ. C'est la posture standard pour « une forme qui dépend d'une valeur changeante ».

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> Remarque : la fonction fabrique doit renvoyer un **nouvel objet** et s'exécute à chaque image — n'y mettez donc pas de travail lourd (comme construire un `Text` à chaque fois).
>
> L'objet renvoyé par `always_redraw` peut aussi être utilisé directement dans une animation `play` (comme `TransformFromCopy`) ; en interne, ce n'est que `add_updater` + `become`.

### always / f_always (fonctions de niveau module)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `method` | méthode liée | — | doit être une méthode d'une instance de `Mobject`, sinon l'assertion échoue |
| `*args` | quelconque | — | paramètres fixes, évalués une fois au moment de l'attachement (`always` uniquement) |
| `*arg_generators` | callables sans paramètre | — | générateurs d'arguments appelés une fois par image puis transmis à la méthode cible (`f_always` uniquement) |

> **Renvoie** : le `Mobject` auquel appartient la méthode. Même nom que la propriété `Mobject.always` mais **une chose différente** ; les paramètres de `always` sont évalués une fois au moment de l'attachement tandis que ceux de `f_always` sont évalués à chaque image — la seule différence entre les deux.

#### Exemple : une étiquette de suivi par ligne

`always(tag.next_to, sq, UP, ...)` maintient l'étiquette jaune en permanence au-dessus du carré ; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` utilise des générateurs d'arguments pour maintenir l'étiquette verte en dessous.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   # carré bleu
        self.add(sq)   # ajouter à la scène
        tag = Text("always", font_size=24, color=YELLOW)   # l'étiquette du haut
        always(tag.next_to, sq, UP, buff=0.3)   # always : paramètres évalués une fois au moment de l'attachement (la référence continue de fonctionner)
        self.add(tag)   # ajouter à la scène
        tag2 = Text("f_always", font_size=24, color=GREEN)   # l'étiquette du bas
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   # f_always : les générateurs d'arguments sont réévalués à chaque image
        self.add(tag2)   # ajouter à la scène
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   # les deux étiquettes, une au-dessus et une en dessous, suivent tout du long
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : l'étiquette jaune au-dessus du carré bleu est attachée avec `always(tag.next_to, sq, UP, buff=0.3)` — le paramètre `sq` est une référence, donc l'évaluer une fois au moment de l'attachement suffit (sa position est relue à chaque exécution).

L'étiquette verte en dessous utilise `f_always`, avec la référence écrite sous la forme `lambda: sq` et la direction sous la forme `lambda: DOWN`, chacune appelée une fois par image avant d'être transmise.

Pendant les 0,8 s où le carré se déplace vers la droite, les deux étiquettes suivent au-dessus et en dessous tout du long — les deux fonctionnent au quotidien, mais lorsque vous avez besoin d'« une référence / direction différente à chaque image », seul `f_always` peut le faire.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> Remarque :
>
> - Ce que prend `always` doit être une **méthode liée** (`tag.next_to`, pas `Tag.next_to`) ; un passage incorrect fait lever `AssertionError` par `assert_is_mobject_method`.
> - Les paramètres conservent la valeur du moment de l'attachement — utilisez `f_always` pour les valeurs qui changent.
> - Elle et la propriété `Mobject.always` (voir [Updaters](08-Updaters-méthodes-sur-Mobject.md)) sont deux implémentations distinctes au comportement presque identique.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet déplacé / tourné |
| `direction` | vecteur | `RIGHT` | la direction de la translation (elle est normalisée, donc la norme n'a pas d'importance) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | la distance parcourue par seconde / l'angle tourné par seconde |
| `**kwargs` | `Any` | — | `always_rotate` uniquement : transmis à `Mobject.rotate` (par exemple `about_point=`) |

> **Renvoie** : cet objet. Chacun attache un updater temporel — l'objet se déplace/tourne régulièrement **sans le savoir**, n'est pas joué via `play`, et avance avec le temps de la scène ; arrêtez-le avec `clear_updaters()`. L'exemple illustre aussi `assert_is_mobject_method` (un utilitaire de vérification d'argument qui confirme que ce qui est passé est une méthode liée de `Mobject` ; il renvoie `None`).

#### Exemple : déplacement et rotation en même temps

Un triangle vert attache à la fois `always_shift` (déplacement vers la droite de 1 par seconde) et `always_rotate` (90° par seconde), se déplace et tourne en même temps pendant 1,2 s, et `clear_updaters()` arrête les deux ensemble.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   # triangle vert
        self.add(tri)   # ajouter à la scène
        assert_is_mobject_method(tri.shift)   # utilitaire de vérification d'argument : confirmer qu'il s'agit d'une méthode liée sur un Mobject (renvoie None)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   # translation régulière vers la droite : 1,0 unité par seconde
        always_rotate(tri, rate=PI / 2)   # auto-rotation régulière : 90° par seconde
        win.play(Wait(2.0))   # déplacement et rotation en même temps
        tri.clear_updaters()   # arrêter les deux updaters ensemble
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le triangle vert plein attache `always_shift(direction=RIGHT, rate=1.0)` et `always_rotate(rate=PI / 2)` — deux updaters temporels **indépendants** le pilotent en même temps, donc pendant le `Wait` de 1,2 seconde, il glisse de 1,2 unité vers la droite tout en tournant dans le sens horaire d'environ 108°.

Aucun `play`, aucune classe d'animation — tout est piloté par la boucle de rendu à chaque image ; `clear_updaters()` arrête les deux. `assert_is_mobject_method(tri.shift)` illustre la vérification d'argument que ces fonctions utilisent en interne (elle renvoie `None`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> Remarque : plusieurs appels `always_*` se cumulent (chacun est son propre updater) ; `always_rotate` tourne autour de son propre centre par défaut — ajoutez `about_point=` pour tourner autour d'un autre point.
>
> Pour « avancer un moment, s'arrêter un moment », vous devez attacher/effacer les updaters vous-même, ou passer à une animation `animate`.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | l'animation à transformer en updater (**elle ne passe pas par `play`**) |
| `cycle` | `bool` | `False` | s'il faut boucler indéfiniment (`cycle_animation` est un raccourci pour `cycle=True`) |
| `delay` | `float` | `0` | le nombre de secondes de délai avant son démarrage |

> **Renvoie** : le `Mobject` auquel appartient l'animation. Elle ne passe pas par `play` et avance automatiquement avec le temps de la scène, en retirant son updater lorsqu'elle se termine (avec `cycle=True`, elle continue indéfiniment jusqu'à ce que vous la stoppiez à la main avec `clear_updaters()`).

#### Exemple : un tour complet vs. rotation sans fin

Le bloc de gauche, `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)`, s'arrête de lui-même après un tour complet ; celui de droite, `cycle_animation(...)`, continue de tourner jusqu'à ce qu'il soit arrêté à la main.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   # gauche : se termine après un tour complet
        self.add(sq)   # ajouter à la scène
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   # transformer l'animation en updater : elle avance avec le temps de la scène
        win.play(Wait(1.6))   # le regarder effectuer un tour complet tout seul
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   # droite : boucle indéfiniment
        self.add(sq2)   # ajouter à la scène
        cycle_animation(Rotate(sq2, angle=TAU))   # raccourci pour cycle=True : il continue de tourner indéfiniment
        win.play(Wait(1.6))   # le regarder continuer de tourner
        sq2.clear_updaters()   # l'arrêter
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les deux carrés reçoivent chacun une forme de « transformer une animation en updater ».

L'animation `Rotate` du bloc de gauche n'est **pas** passée à `play` ; à la place, `turn_animation_into_updater(...)` la transforme en updater — elle tourne toute seule avec le temps de la scène et se termine automatiquement après un tour complet (`TAU`). Le bloc de droite utilise `cycle_animation(...)` (c'est-à-dire `cycle=True`) pour boucler indéfiniment, donc pendant les mêmes 0,9 s, elle tourne autant qu'elle peut, et `clear_updaters()` finit par l'arrêter à la main.

Pratique pour des effets comme « continuer à tourner/clignoter en arrière-plan » que vous ne voulez pas voir occuper `play`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> Remarque : une fois l'objet d'animation passé, **ne le `play`ez pas vous-même** (cela le piloterait deux fois) ; une animation avec `cycle=True` doit être arrêtée à la main.
>
> `delay=` décale le démarrage de plusieurs updaters d'animation.

---

Voir aussi : [Updaters](08-Updaters-méthodes-sur-Mobject.md) | [Animations d'updater](09-Classes-d-animation-updater-jouées-directement-par-Scene.play.md) | [ValueTracker](10-ValueTracker-des-nombres-animables.md)