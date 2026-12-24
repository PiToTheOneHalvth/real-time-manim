# Attente, cadence et vitesse : Wait / ChangeSpeed / Animation

Les classes classées sous « attente et cadence » :

- `Wait` : une attente pure.
- `ChangeSpeed` : attribue un multiplicateur de vitesse à n'importe quelle animation selon un pourcentage de temps.
- `Animation` : la classe de base, instanciée directement comme espace réservé.

Les trois ont été mesurées pour le rendu (`Wait` utilise l'implémentation propre à RTM ; `ChangeSpeed` est raccordé par `window/patches.py` avec `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` (pas dans `compat.py`) ; `Animation` est la classe de base de manim rendue via la chronologie). Une comparaison, dans une même scène, de 8 `rate_func` est également incluse.

## Paramètres

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

Hérite de `Wait(Animation)`. C'est l'animation « ne rien faire » : une attente pure de `run_time` secondes.

`stop_condition` est une fonction sans argument évaluée à chaque image ; renvoyer une valeur vraie la termine plus tôt ; `frozen_frame` contrôle si elle est rendue comme une image fixe (`None` laisse la scène décider automatiquement, tandis que `False` exécute quand même les updaters). Vous n'avez besoin de construire `Wait` explicitement que lorsque vous voulez **le placer sur une chronologie `Succession`/`AnimationGroup`**.

API associée : `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | secondes d'attente |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | la condition de fin évaluée à chaque image ; termine plus tôt lorsqu'elle est vraie ; **le fournir avec `frozen_frame=True` lève `ValueError`** (la même erreur que manim). Le `Wait` propre à RTM le prend aussi en charge, voir [Play et Wait (chapitre Scènes)](../../01-Scènes-et-caméras/Scènes/03-Lecture-et-attente-la-famille-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | s'il faut figer l'image ; `None` décide automatiquement (fige lorsque la scène n'a aucun updater, sinon avance pas à pas) ; pendant `True`, les updaters ne sont jamais pilotés et l'image est figée |
| `rate_func` | `Callable` | `linear` | la fonction de progression pendant l'attente (généralement inutile de la modifier — il n'y a rien d'interpolable à l'écran pendant une attente) |
| `**kwargs` | `Any` | — | paramètres communs de `Animation` |

> **Renvoie** : une `Animation` (à passer à `play`, ou à placer sur une chronologie `Succession`/`AnimationGroup`).

#### Exemple : attente pure de 1,7 seconde avec run_time

Un carré bleu avec `Wait(1.7)` s'arrête simplement pendant 1,7 seconde, entrant et sortant de la scène avec `FadeIn`/`FadeOut` autour de lui.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # libellé de signature
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # le carré bleu pendant l'attente
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # le texte d'indication d'attente
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # le libellé et le carré apparaissent en fondu
        win.play(Wait(1.7))   # paramètre "run_time" : attendre 1.7 seconde sans rien faire
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # tout le groupe disparaît en fondu pour terminer
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : après l'apparition du libellé, `win.play(Wait(1.7))` s'arrête pendant 1,7 seconde — `run_time` est le nombre de secondes d'arrêt, l'image se fige et rien ne se produit, puis tout le groupe disparaît en fondu pour terminer.

Les fondus de 0,9 seconde avant et après l'attente laissent le résultat se stabiliser.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

Hérite de `ChangeSpeed(Animation)`, depuis `animation/speedmodifier.py` ; côté RTM, il est câblé par **`window/patches.py`** (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` fait le pont entre les sous-animations propres à RTM et le `ChangeSpeed` de manim — **pas dans `compat.py`**).

**Ajouter des changements de vitesse à une autre animation** : spécifiez différents multiplicateurs de vitesse aux nœuds donnés en pourcentages de `run_time` (`1` = normal, `0.1` = ralenti, `0` = arrêté), avec des transitions douces entre les nœuds. En interne, il réécrit le `rate_func` des sous-animations et recalcule la durée totale sur la nouvelle chronologie.

Un seul `ChangeSpeed` avec `affects_speed_updaters=True` peut être en cours de lecture à la fois, sinon `AssertionError`.

Méthode statique `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)` : seuls les updaters ajoutés avec elle répondent au changement de vitesse (lorsque la signature de la fonction prend `dt`, le `dt` modifié par la vitesse est fourni).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | l'animation dont on change la vitesse (`AnimationGroup` est traitée par sous-animation et reconstruite telle quelle) |
| `speedinfo` | `dict[float, float]` | — | `{pourcentage de temps : multiplicateur de vitesse}`. **accepte** par ex. `{0.3:1, 0.6:0.1, 1:1}` ; un `0` manquant est rempli avec `1`, un `1` manquant avec le dernier multiplicateur |
| `rate_func` | `Callable \| None` | `None` | remplace la rate function de l'animation encapsulée (`None` utilise la sienne) |
| `affects_speed_updaters` | `bool` | `True` | si les updaters ajoutés avec `ChangeSpeed.add_updater` suivent aussi le changement de vitesse |
| `**kwargs` | `Any` | — | paramètres communs de `Animation` (`run_time` est calculé en interne sur la nouvelle chronologie) |

> **Renvoie** : une `Animation` (à passer à `play`).

#### Exemple : speedinfo par pourcentage, deux points en collision

Deux points en collision exécutent chacun une translation de 1 seconde (`AnimationGroup` les démarre ensemble), encapsulée dans `ChangeSpeed` pour les rythmer selon le pourcentage de progression : vitesse normale pour les 30 premiers %, ralenti à 0,25× au milieu, avance rapide à 2× à la fin.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # libellé de signature sur deux lignes
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # le libellé et les deux points en collision apparaissent en fondu
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # paramètre "speedinfo" : vitesse normale pendant les 30 premiers %, 0,25× au milieu, 2× à la fin
            rate_func=linear,                      # paramètre "rate_func"
            affects_speed_updaters=True))          # paramètre "affects_speed_updaters"
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les points rouge et bleu se déplacent l'un vers l'autre, et `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` les rythme selon le pourcentage de progression — vitesse normale pour les 30 premiers %, passage à un ralenti de 0,25× de 30 % à 50 % (une pause visible), puis avance rapide à 2× au-delà de 50 % jusqu'à la fin.

`rate_func=linear` maintient la vitesse constante dans chaque segment sans lissage.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### Exemple : un updater attaché avec add_updater suit le changement de vitesse

Le déplacement du point jaune n'est pas joué comme une animation mais accumulé par un updater attaché avec `ChangeSpeed.add_updater` en fonction de `dt` ; encapsulé dans `ChangeSpeed(Wait(2.5), ...)`, **même l'updater suit le changement de vitesse** — pendant le segment intermédiaire à 0,15×, le point jaune s'arrête presque.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # libellé de signature sur deux lignes
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # le libellé et la piste apparaissent en fondu
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # paramètre "ChangeSpeed.add_updater" : attacher un updater réactif à la vitesse
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # paramètre "speedinfo" : ralenti à 0,15× au milieu
                             affects_speed_updaters=True))
        m.clear_updaters()   # détacher l'updater
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le déplacement du point jaune est accumulé par l'updater attaché avec `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` en fonction de `dt`, encapsulé dans `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` — glissement à vitesse normale pour les 30 premiers %, quasi-arrêt à 0,15× au milieu, puis retour à la vitesse normale pour terminer.

Après la lecture, `clear_updaters` le détache.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> Remarque :
>
> - Les clés de `ChangeSpeed.speedinfo` sont des **pourcentages de progression** (0~1), pas des secondes.
> - Un seul `affects_speed_updaters=True` peut être en cours de lecture à la fois ; en empiler plusieurs lève `AssertionError`.
> - Pour que votre propre updater réponde au changement de vitesse, il doit être attaché avec `ChangeSpeed.add_updater` ; le `dt` d'un `add_updater` ordinaire n'est pas affecté par le changement de vitesse.

### `Animation` (la classe de base utilisée directement)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

La classe de base de toutes les animations, depuis `animation/animation.py`. Instanciée directement, elle « **occupe `run_time` secondes sans rien changer** » (elle interpole le mobject vers lui-même à chaque image), souvent utilisée comme espace réservé dans `Succession`/`LaggedStartMap`.

C'est aussi le point de départ pour des animations personnalisées : héritez-en et redéfinissez `interpolate_mobject()` pour écrire votre propre animation.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet sur lequel on agit |
| `lag_ratio` | `float` | `0.0` | le ratio de décalage lorsqu'elle est combinée à d'autres animations |
| `run_time` | `float` | `1.0` | durée (secondes) |
| `rate_func` | `Callable` | `smooth` | fonction de progression |
| `reverse_rate_function` | `bool` | `False` | s'il faut inverser la fonction de progression |
| `name` | `str \| None` | `None` | nom de l'animation |
| `remover` | `bool` | `False` | s'il faut retirer de la scène à la fin |
| `suspend_mobject_updating` | `bool` | `True` | s'il faut suspendre l'updater propre au mobject pendant la lecture |
| `introducer` | `bool` | `False` | s'il faut ajouter à la scène avant la lecture |
| `use_override` | `bool` | `True` | s'il faut utiliser la réécriture `override_animation` |

> **Renvoie** : une `Animation`. Une `Animation` nue ne change pas l'image ; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` n'ont aucun effet visible (voir « Non démontrable »).

#### Exemple : espace réservé avec la classe de base pendant 2,0 secondes

Une `Animation` nue occupe 2,0 secondes sans rien changer — le carré vert ne bouge pas du tout, ce qui correspond exactement à son usage comme espace réservé sur une chronologie.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # libellé de signature
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # le carré vert qui reste sur place comme espace réservé
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # le libellé et le carré apparaissent en fondu
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # paramètres "mobject" / "run_time" / "rate_func" : occupe 1,3.2 seconde
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `Animation(sq, run_time=2.0, rate_func=linear)` interpole le carré vert vers lui-même à chaque image — rien ne se passe à l'écran, et la chronologie s'écoule réellement pendant 2,0 secondes.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## Les rate functions en un coup d'œil

`rate_func` est un paramètre commun à toutes les animations (voir [Paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) pour la syntaxe et les valeurs par défaut).

La même animation de translation est comparée aux 8 rate functions les plus couramment utilisées en une fois : les 4 de la famille lissage/impulsion passent d'abord, puis les mêmes points sont réinitialisés et les 4 de la famille aller-retour/dépassement passent.

#### Exemple : la même animation de translation × 8 rate functions

Quatre points colorés exécutent la même animation `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)`, en changeant uniquement `rate_func` : la première série `linear` / `smooth` / `rush_into` / `rush_from`, et après la réinitialisation la seconde série `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # libellé de signature
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # le libellé apparaît en fondu depuis le bas
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # les quatre pistes se mettent en place
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # paramètre "rate_func" ×4 : exécution simultanée pour écarter les positions
        win.play(Wait(0.9))   # pause pour voir le résultat
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # échanger le libellé
        for d in dots1:   # les remettre au départ sans animation : modifier directement les attributs
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # libellé de signature de la deuxième série
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # le libellé de la deuxième série apparaît en fondu
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # paramètre "rate_func" ×4 : aller-retour / décroissance / squish / oscillation
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre points colorés sur quatre pistes exécutent **la même** animation de translation, en changeant uniquement `rate_func` et en démarrant en même temps, de sorte que les positions s'écartent immédiatement :

- `linear` vitesse constante au milieu ;
- `smooth` lent aux deux extrémités ;
- `rush_into` lent au début, rapide à la fin ;
- `rush_from` rapide au début, lent à la fin.

Ensuite, les mêmes points sont remis au départ sans animation et la seconde série s'exécute :

- `there_and_back` revient au départ ;
- `exponential_decay` file d'un coup jusqu'à la fin ;
- `squish_rate_func(linear, .35, .65)` rapide au milieu, lent aux deux extrémités ;
- `wiggle` oscille d'avant en arrière avec un dépassement.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> Remarque :
>
> - `squish_rate_func(linear, 0.35, 0.65)` est l'idiome « l'appel renvoie une fonction » — appelez-la d'abord pour obtenir la fonction encapsulée, puis passez celle-ci.
> - `rate_func` s'adresse aux **animations avec déplacement** ; l'utiliser sur `Wait` n'a aucun effet visible.

---

Voir aussi : [paramètres de play et wait](../Commun/02-Paramètres-de-Scene.play-wait-pause-wait_until.md) · [Succession](../Composition/02-Succession-lecture-séquentielle.md) · [Animations d'updater](../Animations-avec-updater/01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md)