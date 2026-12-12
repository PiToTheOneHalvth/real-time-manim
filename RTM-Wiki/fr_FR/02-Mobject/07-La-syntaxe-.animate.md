# La syntaxe .animate

Transformer « n'importe quelle méthode appelée sur un objet » en animation de transition est le schéma le plus courant en aperçu en direct.

## Paramètres

### .animate (propriété)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | les mots-clés situés juste après `.animate(...)` ne sont **pas des paramètres de `Scene.play`** ; ils sont appliqués via `setattr` sur l'objet d'animation après sa construction (`run_time=`, `rate_func=`, `lag_ratio=`…) ; ils **doivent venir juste après `.animate`, avant l'appel de méthode** |

> **Renvoie** : un `_AnimationBuilder`, que `Scene.play` transforme finalement en animation. `mob.set_fill(RED)` modifie instantanément, `mob.animate.set_fill(RED)` joue une animation de transition ; plusieurs méthodes peuvent être chaînées en **une seule** animation.

**Trois pièges courants**

1. Un même objet ne peut apparaître qu'une seule fois dans un seul `play` : écrivez `m.animate.shift(RIGHT).rotate(PI)` plutôt que de le scinder en deux animations.
2. `.animate` est une **interpolation linéaire entre des points**, pas une animation de trajectoire ; pour suivre un chemin ou tourner continuellement d'un angle, utilisez `MoveAlongPath` / `Rotate` / `Rotating`.
3. Pour suivre les changements continus d'un `ValueTracker`, utilisez un updater plutôt que `.animate`.

#### Exemple : décalage, chaînage, paramètres de play et `set`

Un carré rouge effectue un simple décalage, chaîne « mise à l'échelle + rotation » en une animation en deux étapes, puis transmet des paramètres de play via `animate(run_time=..., rate_func=there_and_back)`.

Un rectangle orange illustre `set` avec `animate`.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #carré rouge
        self.add(s)   #ajouter à la scène
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #le plus simple des ".animate" : un décalage
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #chaîné : une animation en deux étapes
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #paramètres de play juste après ".animate"
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #rectangle orange
        self.add(rect)   #ajouter à la scène
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #set avec animate : dimensionner aux dimensions cibles
        win.play(Wait(0.4))   #attendre 0,4 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le carré rouge procède en trois étapes.

- `animate.shift` : l'usage le plus simple, un décalage.
- `animate.scale(1.5).rotate(PI / 6)` : chaîne mise à l'échelle et rotation **ensemble**, afin qu'une seule animation fasse les deux en douceur (la scinder en deux appels play fait d'abord tourner puis met à l'échelle — un rendu complètement différent).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)` : paramètres de play juste après `.animate`, ainsi le carré descend puis revient.

Le rectangle orange à droite illustre `rect.animate.set(width=5.0)` : une animation de transition qui dimensionne vers les **dimensions cibles** (plutôt que selon un facteur).

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> Remarque :
>
> - Les paramètres entre parenthèses de `.animate(...)` **n'acceptent que** des attributs valides pour `setattr` sur l'objet d'animation (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…) ; placez-les en position d'argument de méthode et ils deviennent des arguments de méthode — `animate.shift(2)` et `animate(run_time=2)` sont deux choses totalement différentes.
> - Les méthodes chaînées s'exécutent dans l'ordre, et `run_time` est la durée totale de la **chaîne entière**.
> - `lag_ratio=0.3` n'a aucun effet sur un objet **sans sous-mobjects** ; RTM émet désormais un `UserWarning` pour le dire explicitement au lieu de rester silencieux.

### override_animate (décorateur au niveau du module)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `method` | méthode non liée | — | la méthode en cours de surcharge (définie sur une sous-classe de `Mobject`) |

> **Renvoie** : un décorateur. Il précise, pour une méthode personnalisée, « quelle animation jouer lorsqu'elle est appelée via `.animate` » : la méthode décorée renvoie une `Animation`, et `.animate.method(...)` la joue au lieu de « exécuter directement, puis interpoler ». **Limitation** : la méthode surchargée **ne peut pas** apparaître chaînée avec d'autres méthodes dans le même `.animate`.

#### Exemple : un appel simple vs un appel `.animate`

`PulseSquare` définit une méthode simple `pulse` (met à l'échelle directement, instantanément) et l'associe à une animation `Transform` via `@override_animate(pulse)`.

Le bloc de gauche est appelé directement et grandit instantanément ; le bloc de droite est appelé via `.animate` et grandit en douceur.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #une sous-classe personnalisée : associer une méthode simple à une animation dédiée
    def pulse(self, scale_factor):   #appel simple : mettre à l'échelle directement (instantanément)
        self.scale(scale_factor)

    @override_animate(pulse)   #indiquer à "pulse" quelle animation jouer lors d'un appel ".animate"
    def _pulse_animation(self, scale_factor, anim_args=None):   #les paramètres correspondent à la méthode d'origine, plus anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #forme cible
        return Transform(self, target, **anim_args)   #renvoyer l'animation : transition en douceur


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #gauche : appelé directement
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #droite : appelé via animate
        self.add(ds, ds2)   #ajouter à la scène
        ds.pulse(1.4)   #un appel direct → passe par la méthode simple (grandit instantanément)
        win.play(Wait(0.5))   #voir le changement instantané
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #un appel ".animate" → remplacé par l'animation renvoyée (en douceur)
        win.play(Wait(0.4))   #attendre 0,4 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : `PulseSquare.pulse(1.4)` n'est normalement qu'« un `scale` direct » — le bloc de gauche est appelé directement et grandit en une image.

Sur la même classe, la méthode décorée par `@override_animate(pulse)` définit « quoi jouer lors d'un appel `.animate` » : le `ds2.animate.pulse(1.4)` du bloc de droite la déclenche, elle renvoie un `Transform` (un instantané après mise à l'échelle), et le bloc de droite grandit **en douceur**. Une méthode, deux styles d'appel, deux comportements — c'est tout l'intérêt de la surcharge.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> Remarque :
>
> - La méthode décoratrice (la `_xxx_animation` commençant par un souligné) a une signature composée des paramètres de la méthode d'origine plus `anim_args` (les paramètres de play à l'intérieur de `.animate(...)`) ; sa valeur de retour doit être une `Animation`.
> - La méthode surchargée **ne peut pas** être mélangée avec d'autres méthodes sur la même chaîne `.animate` (cela produit une erreur ou contourne la surcharge).
> - Un appel direct passe toujours par l'implémentation d'origine ; conservez les deux comportements en les distinguant grâce à ce décorateur.

### add_animation_override / animation_override_for (méthodes de classe)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | la classe d'animation remplacée, comme `FadeIn` |
| `override_func` | callable | — | une fonction renvoyant la nouvelle animation, prenant les paramètres du constructeur |

> **Renvoie** : `None` pour la première ; la fonction enregistrée ou `None` pour la seconde. Permet d'enregistrer/d'interroger par programmation « l'implémentation de remplacement d'une classe d'animation pour cette sous-classe » — la couche sous-jacente à `@override_animate`. Elle **ne s'applique qu'à la classe actuelle** (pas aux sous-classes) ; enregistrer deux fois la même classe d'animation lève `MultiAnimationOverrideException`.

#### Exemple : enregistrer FadeIn → FadeOut

Enregistrez « `FadeIn` devient `FadeOut` » pour `FlashSquare` : affichez la recherche dans le registre, et jouer `FadeIn(sq)` effectue en réalité un fondu de sortie — le carré visible disparaît sur place.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #une simple classe porteuse pour le registre
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #enregistrer : FadeIn devient FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #recherche : récupérer la fonction enregistrée
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #jamais enregistré : None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #carré sarcelle
        self.add(sq)   #ajouter à la scène
        win.play(FadeIn(sq), run_time=0.6)   #le code demande FadeIn ; le registre substitue FadeOut (l'objet visible disparaît en fondu sur place)
        win.play(Wait(0.4))   #attendre 0,4 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : trois étapes au total.

- D'abord, enregistrer une règle sur la classe `FlashSquare` — « quand cette classe rencontre `FadeIn`, substituer une fonction qui renvoie `FadeOut` ».
- `animation_override_for(FadeIn)` recherche la fonction qui vient d'être enregistrée, tandis que `animation_override_for(Transform)` ne trouve rien et renvoie `None`.
- Ensuite, un carré sarcelle **déjà à l'écran** est joué avec `win.play(FadeIn(sq))` — le registre prend effet, `FadeOut` s'exécute réellement, et le carré disparaît en fondu sur place.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> Remarque : l'enregistrement est **au niveau de la classe** et **ne se transmet pas aux sous-classes** ; enregistrer deux fois la même classe d'animation lève `MultiAnimationOverrideException` (supprimez l'ancien enregistrement avant de le modifier).
>
> Cette API est de plus bas niveau que `@override_animate` — elle remplace **par classe d'animation**, tandis que `@override_animate` remplace **par méthode** ; privilégiez ce dernier pour les animations personnalisées courantes.

---

Voir aussi : [Copie, dérivation et état](06-Copie-dérivation-et-état.md) | [Animations avec updater](09-Classes-d-animation-updater-jouées-directement-par-Scene.play.md)