# Classes d'animation updater (jouées directement par `Scene.play`)

Trois animations updater que vous pouvez transmettre à `Scene.play` : des animations de style callback avec un début et une fin.

## Paramètres

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet piloté (il apparaît dans la scène pendant l'animation) |
| `update_function` | `Callable[[Mobject], Any]` | — | la fonction `f(mob)` qui reçoit `mobject` à chaque image |
| `suspend_mobject_updating` | `bool` | `False` | s'il faut mettre en pause l'updater **existant** de l'objet pendant l'animation |
| `**kwargs` | `Any` | — | transmis à `Animation` (`run_time=`, `rate_func=`, …) |

> **Retourne** : `Animation`. Il appelle de façon répétée `update_function(mobject)` pendant **toute la durée** du `play`. La différence avec `add_updater` : c'est une **animation finie** (elle s'arrête quand `run_time` se termine), tandis qu'un updater reste monté en permanence.

#### Exemple : un affichage qui suit le point

Un point jaune traverse l'écran. Dans le second play, le point revient en arrière et `UpdateFromFunc(lab, follow)` maintient l'étiquette **juste au-dessus du point**, en affichant sa coordonnée x en temps réel — le callback s'arrête dès que l'animation se termine.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # point jaune
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # étiquette d'affichage
        lab.to_edge(UP, buff=0.5)   # place-la d'abord en haut
        self.add(dot, lab)   # ajoute à la scène

        def follow(m):   # appelée à chaque image pendant l'animation : fixe l'étiquette au-dessus du point et affiche la coordonnée x du point
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le point jaune traverse d'abord l'écran tout seul (l'étiquette est encore fixée en haut et ne bouge pas).

Le second `play` exécute deux animations à la fois — le point revient en arrière pendant que `UpdateFromFunc(lab, follow)` appelle `follow` à chaque image pendant **toute la durée de 1,2 seconde**, déplaçant l'étiquette au-dessus du point et écrivant sa coordonnée x (le nombre défile en temps réel).

Dès que `run_time` est écoulé, le callback s'arrête automatiquement et l'étiquette reste là où la dernière image l'a laissée.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> **Remarque** : choisissez l'un des deux avec `add_updater` — pour « suivre pour toujours », utilisez un updater ; pour « suivre uniquement pendant une animation », utilisez `UpdateFromFunc`.
>
> L'objet piloté est ajouté à la scène automatiquement (pas besoin de l'ajouter avec `add` au préalable) ; `suspend_mobject_updating=True` désactive son propre updater pendant le callback pour qu'ils n'entrent pas en conflit.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet piloté |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | la signature est `func(mobject, alpha)`, où `alpha` est la progression 0→1 après `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | s'il faut mettre en pause l'updater existant de l'objet pendant l'animation |
| `**kwargs` | `Any` | — | transmis à `Animation` |

> **Retourne** : `Animation`. Une sous-classe de `UpdateFromFunc` pour des animations personnalisées qui **interpolent exactement selon la progression** — le callback reçoit un `alpha` supplémentaire, ce qui lui permet d'effectuer des transformations **déterministes** telles que des dégradés de couleur et un mappage de position.

#### Exemple : interpolation selon la progression

Un carré bleu se déplace du centre vers la droite en 1 seconde pendant que sa couleur interpole du bleu au rouge selon `alpha` — la progression elle-même provient de l'argument `alpha` et est une valeur définie à chaque image.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # carré bleu
        self.add(sq)   # ajoute à la scène
        start = sq.get_center().copy()   # mémorise le point de départ

        def morph(m, alpha):   # interpole selon la progression : couleur bleu→rouge, déplacement vers la droite
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha passe de 0→1 après rate_func
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : l'`alpha` que reçoit `morph(m, alpha)` du carré est la **progression après `rate_func`** (par défaut ease-in-out, 0→1) — la couleur interpole linéairement via `interpolate_color(BLUE, RED, alpha)` et la position est mise en correspondance linéairement via `start + alpha * RIGHT * 3.0`.

Pendant l'animation d'une seconde, les deux restent strictement synchronisés : à mi-parcours, la couleur est exactement à mi-chemin du violet. C'est la voie la plus courte pour « piloter plusieurs attributs depuis un seul callback ».

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> **Remarque** :
>
> - `alpha` a déjà été transformé par `rate_func` — passez `rate_func=linear` pour une vitesse constante.
> - Ce que fait le callback **doit être une fonction pure d'alpha** (le même alpha donne le même état), sinon la lecture sautera entre les images répétées.
> - Les transformations incrémentales (comme une rotation de 5° par image) doivent utiliser `UpdateFromFunc` + `dt` ou un updater.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet dont la position relative est maintenue |
| `tracked_mobject` | `Mobject` | — | l'objet de référence suivi |
| `**kwargs` | `Any` | — | transmis à `Animation` |

> **Retourne** : `Animation`. Maintient la position de `mobject` par rapport à `tracked_mobject` pendant l'animation (le décalage initial est enregistré et suivi à chaque image).

#### Exemple : un satellite et sa référence

Un petit cercle violet se trouve d'abord au-dessus d'un carré vert ; jouer `MaintainPositionRelativeTo(sat, ref)` en même temps qu'un déplacement du carré vers la droite conserve le décalage, de sorte que le cercle se déplace comme un satellite.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # carré de référence
        sat = Circle(color=PURPLE, radius=0.35)   # satellite
        sat.next_to(ref, UP, buff=0.25)   # l'aligne d'abord au-dessus de la référence : c'est la position relative à conserver
        self.add(ref, sat)   # ajoute à la scène
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # la position relative est conservée : ils se déplacent ensemble
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le cercle violet utilise d'abord `next_to` pour se placer juste au-dessus du carré vert — ce décalage initial est la « position relative » qui est mémorisée.

Dans le même `play`, le carré se déplace de 7 unités vers la droite et `MaintainPositionRelativeTo(sat, ref)` maintient le cercle violet synchronisé avec ce décalage à chaque image, de sorte qu'il ressemble à un satellite volant avec le carré. Quand `run_time` se termine, la liaison est libérée et le cercle reste où il est.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> **Remarque** : la position relative est enregistrée **au démarrage de l'animation** — définissez les positions avant de jouer.
>
> Une fois l'animation terminée, la liaison est libérée automatiquement (ce n'est pas un suivi permanent) ; pour un suivi permanent, utilisez `add_updater(lambda m: m.move_to(ref.get_center() + offset))` ou `always`.

---

Voir aussi : [Updaters](08-Updaters-méthodes-sur-Mobject.md) | [Utilitaires d'updater](08b-Utilitaires-d-updater-niveau-module.md) | [ValueTracker](10-ValueTracker-des-nombres-animables.md)