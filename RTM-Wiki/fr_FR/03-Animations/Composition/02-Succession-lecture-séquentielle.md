# Succession : lecture séquentielle

La seconde moitié du chapitre « 8. Composer des animations » du manuel : une composition sérielle dans laquelle une animation se termine avant que la suivante ne joue, avec une seule animation enfant active à la fois. Elle utilise l'implémentation propre à RTM et son rendu est vérifié ; `Wait` peut être utilisé directement comme animation enfant pour laisser un blanc.

## Paramètres

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

Hérite de `Succession(AnimationGroup)`, source `animation/composition.py`. **Une animation se termine avant que la suivante ne joue** (`lag_ratio` est fixé par défaut à `1`, soit 100 % de succession), pour organiser un ordre narratif : wait → add → wait → transform… en rassemblant plusieurs actions en un seul `play`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animations enfants (les listes/générateurs sont aplatis automatiquement ; chacune passe par `prepare_animation`). **Ce que l'on peut passer** : n'importe quelle animation, un constructeur `.animate` et `Wait` |
| `lag_ratio` | `float` | `1` | défaut fixé à 100 % de succession ; le définir en dessous de 1 pour laisser les animations adjacentes se chevaucher. Le `Succession` propre à RTM hérite désormais de l'`AnimationGroup` de RTM, ce paramètre prend donc effet |
| `**kwargs` | `Any` | — | identiques à `AnimationGroup` : `group`, `run_time=None`, `rate_func=linear` et les paramètres courants d'`Animation` ; `run_time` est désormais accepté : lorsqu'il vaut autre chose que `None`, il étire proportionnellement tout l'axe séquentiel (`None` = la somme des `run_time` des animations enfants) |

> **Retourne** : une `Animation` (à passer à `play`).

> `Wait` (déjà pris en charge) peut entrer directement dans la chronologie de `Succession` comme animation enfant pour laisser un blanc entre deux actions ; la classe de base `Animation` peut aussi être instanciée directement comme bouche-trou (voir [Wait, rate et vitesse](../Attente-et-cadence/01-Attente-cadence-et-vitesse-Wait-ChangeSpeed-Animation.md)).
>
> Pour les conclusions mesurées sur `AnimationGroup` et `LaggedStart`/`LaggedStartMap`, voir [01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap](01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap.md).

#### Exemple : move → move → blanc → recoloriage, quatre segments planifiés dans un seul play

Trois carrés sont alignés, et un seul `play` planifie les quatre segments « move → move → blanc `Wait` → recoloriage » dans la chronologie séquentielle.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #étiquettes de signature
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   #carré bleu
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   #carré vert
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   #carré gris
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   #les étiquettes et les carrés apparaissent en fondu
        win.play(Succession(                                      #paramètre "*animations" (4 animations enfants)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            #paramètre "*animations" (Wait utilisé directement comme segment vide)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   #pause pour voir le résultat
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : le carré bleu se déplace vers la position du carré vert (1 seconde), puis le carré vert se déplace vers la position du carré gris (1 seconde), puis `Wait(0.6)` laisse un blanc de 0,6 seconde, et enfin le carré gris devient rouge en 0,8 seconde.

Les quatre segments sont rassemblés dans un seul `play` ; un seul petit segment bouge à la fois, l'ordre est donc parfaitement fiable (à comparer au comportement parallèle/décalé d'`AnimationGroup`). Lorsqu'aucun `run_time` n'est passé au niveau du groupe, la durée totale est la somme des `run_time` des animations enfants.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> Remarque : lorsqu'aucun `run_time` au niveau du groupe n'est donné à `Succession`, la durée totale = la **somme** des `run_time` des animations enfants ; passer `run_time` étire proportionnellement tout l'axe séquentiel. `Wait` peut simplement être passé comme animation enfant. Si vous voulez que les animations enfants se **chevauchent**, réglez `lag_ratio` en dessous de 1, ou passez à `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`.

#### Exemple : rate_func=smooth appliqué à toute la chronologie séquentielle

Deux cercles montent l'un après l'autre ; le `rate_func=smooth` au niveau du groupe s'applique à toute la chronologie séquentielle.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #étiquettes de signature
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   #cercle rouge
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   #cercle bleu
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   #les étiquettes et les cercles apparaissent en fondu
        win.play(Succession(                                      #paramètre "rate_func" (appliqué à toute la chronologie séquentielle)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   #pause pour voir le résultat
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : deux cercles montent l'un après l'autre, et `smooth` agit comme `rate_func` au **niveau du groupe** sur toute la chronologie séquentielle — le début et la fin de l'ensemble s'adoucissent et la jonction au milieu est fluide aussi, au lieu que chaque animation enfant s'adoucisse une fois de son côté.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> Remarque : le `rate_func` au niveau du groupe agit sur **toute la chronologie séquentielle** (adoucissement au début/à la fin, fluidité aux jonctions) ; pour régler le rythme d'une animation enfant, écrivez `rate_func` dans le constructeur de cette animation enfant.

### Différence avec les lag ratios

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| Rythme par défaut | `lag_ratio=1`, entièrement séquentiel | `lag_ratio=0`, entièrement parallèle | `lag_ratio=0.05`, léger décalage |
| À tout instant | une seule animation enfant | toutes / chevauchement selon le ratio | chevauchement majoritaire |
| Usage typique | ordre narratif, explication pas à pas | actions côte à côte, composition d'ensemble | apparition en flux une par une |

Non illustré : `lag_ratio` — pris en charge, non illustré ici ; `run_time` — pris en charge (lorsqu'il vaut autre chose que `None`, il étire proportionnellement tout l'axe séquentiel), non illustré ici (les exemples ne le passent pas, le défaut est donc la somme des `run_time` des animations enfants).

---

Voir aussi : [AnimationGroup et lag ratios](01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap.md) · [Wait, rate et vitesse](../Attente-et-cadence/01-Attente-cadence-et-vitesse-Wait-ChangeSpeed-Animation.md) · [Animations d'updater](../Animations-avec-updater/01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md)