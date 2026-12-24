# AnimationGroup et les ratios de décalage : LaggedStart / LaggedStartMap

La première moitié du chapitre « 8. Composer des animations » du manuel : l'outil de composition de base qui joue plusieurs animations comme une seule, ainsi que ses deux variantes en flux décalé.

`AnimationGroup` utilise l'implémentation propre à RTM. `LaggedStart` / `LaggedStartMap` ne figurent pas dans la liste d'exports propre à RTM ; ils utilisent les classes natives de manim rendues via la timeline de RTM, et les effets de décalage en flux comme d'animation par lots se sont révélés identiques.

## Paramètres

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

Hérite de `AnimationGroup(Animation)`, source `animation/composition.py`. Il joue plusieurs animations **comme une seule animation** : avec `run_time=None`, la durée totale vaut automatiquement le temps de fin maximal de la timeline disposée par `lag_ratio` ; si `run_time` est fourni, l'ensemble est étiré/compressé jusqu'à cette durée. `lag_ratio` décide **à quelle fraction de l'animation précédente la suivante démarre** (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

Les enfants peuvent être n'importe quelle animation ou un constructeur `.animate`, et les `AnimationGroup` peuvent être **imbriqués**.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animations enfants (les listes/générateurs sont aplatis automatiquement ; chacun passe par `prepare_animation`). **Ce qui peut être passé** : n'importe quelle animation et un constructeur `.animate` |
| `group` | `Group \| None` | `None` | spécifie manuellement le conteneur de tout le groupe ; par défaut, les mobjects de toutes les animations enfants non-introducer sont rassemblés dans un seul `Group`. Accepté avec la sémantique CE (les mobjects du conteneur sont rassemblés dans le groupe et renvoyés par `get_all_mobjects()`) |
| `run_time` | `float \| None` | `None` | durée totale ; `None` = calculée automatiquement à partir de la timeline des enfants. Le passage au constructeur est désormais pris en charge : lorsqu'il est non-`None`, la timeline des enfants est étirée/compressée dans son ensemble avec la sémantique CE ; l'assignation d'attribut `ag.run_time = 1.8` fonctionne toujours (l'exemple l'utilise) |
| `rate_func` | `Callable` | `linear` | fonction de taux **au niveau du groupe** (appliquée à toute la timeline ; les animations enfants conservent leur propre `rate_func`). **Ce qui peut être passé** : `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` tout démarre ensemble ; `0.5` la suivante démarre quand la précédente est à moitié terminée ; `1` entièrement en succession |
| `**kwargs` | `Any` | — | paramètres communs d'`Animation` (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …) ; `synchronize_with_wall_clock` n'est pas pris en charge et est **explicitement rejeté** : `True` lève une `ValueError` |

> **Renvoie** : une `Animation` (à passer à `play`).

Conseils de composition (même section du manuel) :

- passer `run_time=1.5` au niveau de `play` aplatit uniformément plusieurs animations ;
- `lag_ratio=0.3` produit un effet de « démarrage à tour de rôle » ;
- en cas d'imbrication, le niveau externe façonne le grand rythme et le niveau interne les petits mouvements ;
- un `lag_ratio=1` externe signifie « le groupe précédent se termine complètement avant que le suivant ne se joue ».

#### Exemple : trois constructeurs .animate démarrent à tour de rôle, tout l'axe étiré à 1,8 seconde

Un carré rouge, un cercle bleu et un triangle vert reçoivent chacun un `.animate.shift` rassemblé dans un `AnimationGroup` ; `lag_ratio=0.5` fait démarrer les trois actions à tour de rôle ; l'assignation d'attribut `ag.run_time = 1.8` étire toute la timeline à 1,8 seconde.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #étiquettes de signature
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #carré rouge
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #cercle bleu
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #triangle vert
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #les étiquettes et les formes apparaissent en fondu
        ag = AnimationGroup(                                      #paramètre "*animations" (3 constructeurs .animate)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #paramètre "lag_ratio" (rouge → bleu → vert démarrent à tour de rôle)
            rate_func=linear,                                     #paramètre "rate_func" (au niveau du groupe)
        )
        ag.run_time = 1.8                                         #paramètre "run_time" (l'assignation d'attribut étire tout l'axe à 1,8s)
        win.play(ag)   #les trois actions démarrent à tour de rôle
        win.play(Wait(1.6))   #pause pour voir le résultat
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : le carré rouge bouge en premier, le cercle bleu ne démarre qu'une fois le carré rouge à moitié terminé, et le triangle vert attend un tour de plus — `lag_ratio=0.5` signifie « la suivante démarre quand la précédente est à 50 % ».

Une fois les trois actions rassemblées dans un seul `play`, l'assignation d'attribut `ag.run_time = 1.8` étire toute la timeline à 1,8 seconde.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> Remarque : `lag_ratio` est « **à quelle fraction de l'animation précédente** la suivante démarre », et non un intervalle en secondes.
>
> - `0.5` = à moitié terminée
> - `1` = entièrement en succession
> - `0` = tout ensemble
>
> Le passage de `run_time` au constructeur comme l'assignation d'attribut `ag.run_time = 1.8` fonctionnent tous les deux.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

Hérite de `LaggedStart(AnimationGroup)`, source `animation/composition.py`. C'est une version de commodité de `AnimationGroup` : `lag_ratio` vaut **0.05** par défaut, c'est-à-dire « la suivante démarre après que la précédente a joué 5 % », utilisé pour créer un **décalage en flux**. La sémantique est exactement la même que celle d'`AnimationGroup` ; seul le défaut est décalé plutôt que simultané.

L'exemple utilise le `LaggedStart` natif de manim rendu via la timeline de RTM ; le décalage fonctionne normalement.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animations enfants, comme dans `AnimationGroup`. **Ce qui peut être passé** : p. ex. `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | ratio de décalage (différent du `0` d'`AnimationGroup`). **Ce qui peut être passé** : 0~1 |
| `**kwargs` | `Any` | — | identiques à `AnimationGroup` : `group`, `run_time=None`, `rate_func=linear` et les paramètres communs d'`Animation` |

> **Renvoie** : une `Animation` (à passer à `play`).

#### Exemple : 5 points colorés apparaissent en fondu avec un décalage en flux

Cinq `FadeIn` de couleurs différentes sont passés à `LaggedStart`, avec le ratio de décalage relevé à 0.3 ; les points apparaissent en fondu l'un après l'autre comme un flux.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #étiquettes de signature
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #couleurs des 5 voies
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 points colorés
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #les étiquettes apparaissent en fondu
        win.play(LaggedStart(                                    #paramètre "*animations" (5 FadeIn de couleurs différentes)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #paramètre "lag_ratio" (décalage en flux)
            run_time=2.5,                                        #paramètre "run_time"
        ))
        win.play(Wait(1.6))   #pause pour voir le résultat
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : la seule différence avec `AnimationGroup` est le défaut — `LaggedStart` fixe `lag_ratio` à 0.05 par défaut, et ici il est relevé à 0.3. Les cinq points apparaissent en fondu l'un après l'autre comme un flux, et `run_time=1.6` contrôle la durée totale du groupe.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> Remarque : `LaggedStart` / `LaggedStartMap` ne figurent pas dans la liste d'exports propre à RTM des 39 classes. L'exemple (voir le bloc de code) peut simplement faire `from real_time_manim import LaggedStart` ; ce que vous obtenez est la **version ManimCE intégrée** (le niveau supérieur = `from manim import *`, donc `from manim import LaggedStart` désigne la même classe). La timeline le pilote comme d'habitude, image par image identique à CE.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

Hérite de `LaggedStartMap(LaggedStart)`, source `animation/composition.py`. Pour **chaque sous-mobject** de `mobject`, il construit un `animation_class` et les joue de façon décalée — la manière la plus courte d'« appliquer une animation à toute une famille par classe ». `arg_creator(submob)` transforme un sous-mobject en la liste d'arguments de cette animation ; lorsqu'il n'est pas fourni, le sous-mobject lui-même est passé par défaut.

L'exemple utilise également la classe native de manim et a été rendu pour de vrai.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | la classe d'animation à instancier en masse. **Ce qui peut être passé** : `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | le conteneur parcouru, **sous-mobject** par sous-mobject |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (tuple d'arguments de l'animation)` ; avec `None`, `submob` est passé comme unique argument. **Ce qui peut être passé** : p. ex. `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | durée totale du groupe |
| `lag_ratio` | `float` | `0.05` | ratio de décalage (s'il est repassé dans `**kwargs` il est retiré ; ce paramètre l'emporte) |
| `**kwargs` | `Any` | — | paramètres passés à **chaque** instance d'`animation_class` (p. ex. `rate_func=there_and_back`) |

> **Renvoie** : une `Animation` (à passer à `play`).

#### Exemple : arg_creator teinte chaque lettre en jaune tour à tour, puis les rétablit

`arg_creator` transforme chaque lettre de « manim » en `ApplyMethod(set_color)` ; chaque lettre est teintée en jaune puis, via `there_and_back`, revient à sa propre couleur.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #étiquettes de signature
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #le mot teinté lettre par lettre
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #les étiquettes et le mot apparaissent en fondu
        win.play(LaggedStartMap(                                 #paramètres "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #paramètre "arg_creator" (submob -> tuple d'arguments)
            lag_ratio=0.15,                                      #paramètre "lag_ratio"
            run_time=3.2,                                        #paramètre "run_time"
            rate_func=there_and_back,                            #paramètre "**kwargs" (transmis à chaque animation enfant)
        ))
        win.play(Wait(1.6))   #pause pour voir le résultat
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : pas besoin d'écrire à la main 5 `ApplyMethod` — `LaggedStartMap` parcourt chaque lettre de « manim » et `arg_creator` transforme un sous-mobject en arguments d'animation (ici, en le teintant en jaune). `there_and_back` est transmis à chaque animation enfant via `**kwargs`, de sorte qu'une lettre revient à sa couleur d'origine après avoir été teintée.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> Remarque : les `**kwargs` de `LaggedStartMap` sont transmis à **chaque animation enfant** (comme `rate_func=there_and_back` ici), et non aux paramètres de niveau groupe ; lorsque `arg_creator` n'est pas fourni, le sous-mobject lui-même est utilisé comme unique argument.

---

Voir aussi : [Succession](02-Succession-lecture-séquentielle.md) · [Entrées spéciales](../Mouvement-et-rotation/03-Entrées-spéciales-Broadcast.md) · [paramètres de play et wait](../Commun/02-Paramètres-de-Scene.play-wait-pause-wait_until.md)