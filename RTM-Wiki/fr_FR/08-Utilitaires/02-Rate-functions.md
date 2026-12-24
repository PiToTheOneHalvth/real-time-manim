# Rate functions

Une rate function fait correspondre la progression de l'animation `t ∈ [0, 1]` à la progression réelle `f(t)` ; on la passe via `play(..., rate_func=...)` — le même déplacement avec une courbe différente se ressent complètement différemment.

Les fonctions courantes sont exportées au niveau supérieur (`rate_func=smooth`) ; les easings standard `ease_*` ne sont **pas exportés**, il faut donc écrire `rate_func=rate_functions.ease_out_bounce`. Les proches parents comme `smoothstep` / `smootherstep` et la famille `ease_*` passent par le fallback générique, rendu par RTM avec une évaluation point par point (`use_vectorized=False` ; l'implémentation scalaire est tout aussi sûre).

Les trois exemples dessinent respectivement « quatre courbes courantes », « quatre courbes décorées » et « un mouvement × quatre rates » ; tous ont été rendus dans RTM.

> **Mise à jour du 2026-10-17 (comptage unifié)** : dans manim 0.21, le module `manim.utils.rate_functions` **définit 50 noms** = **47 rate functions** (`__all__` en liste 17 explicitement + la famille complète `ease_*` de 30 prise comme attributs du module) + 2 décorateurs (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`) — ce qui correspond aux quatre sections de cette page 12 + 5 + 30 + 3 = 50, élément par élément. `real_time_manim` en exporte **17** au niveau supérieur (12 courantes + 5 spéciales/factory) ; les 30 `ease_*` ainsi que les décorateurs/`Protocol` ne sont pas au niveau supérieur et nécessitent le préfixe `rate_functions.`.

## `rate_func` (le paramètre d'animation de `play`)

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | Peut être : une fonction courante de niveau supérieur (`linear`, `smooth`, `rush_into`, …), un produit de factory (`squish_rate_func(smooth, 0.2, 0.8)`), ou un easing standard `rate_functions.ease_*` ; entrée `t ∈ [0, 1]`, sortie la progression réelle (**peut dépasser 0-1** — sans problème pour un mouvement, mais n'utilisez pas de fonctions à dépassement pour des propriétés de type `set_opacity`) |

#### Exemple : un mouvement × quatre rates

Quatre voies dessinent exactement la même piste de mouvement ; dans une petite boîte à gauche de chaque piste se trouve une vignette de la courbe de rate de cette voie, et quatre points de même couleur partent ensemble — seul `rate_func` diffère, et leurs positions se séparent immédiatement ; le point `there_and_back` revient même au départ à la fin.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        names = ["linear", "smooth", "rush_into", "there_and_back"]   #un rate par voie
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   #début et fin de la piste de mouvement (identiques pour les quatre)
        mx0, mx1 = -5.0, -3.0   #étendue horizontale de la petite boîte de courbe à gauche
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   #coordonnée y de chaque voie
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   #petite boîte creuse comme zone de tracé
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   #nom de la voie à gauche de la boîte de courbe

            def g(u, f=f):   #dessiner la rate function de cette voie dans la boîte (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   #ramener les valeurs hors plage au bord de la boîte
                return y + (v - 0.5) * 0.8   #f=0 → bas de la boîte, f=1 → haut de la boîte

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   #vignette de la courbe de rate de cette voie
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   #piste de mouvement (ligne grise translucide)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   #point de départ, même couleur que la courbe
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   #note du bas
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=1.0)   #les quatre voies et la note se mettent en place
        self.add(*[d for d, _, _ in dots])   #ajouter les quatre points à la scène (tous partent à l'extrémité gauche de la piste)
        win.play(*[d.animate(run_time=2.5, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   #le paramètre "rate_func" : un mouvement × quatre rates partant ensemble
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : les quatre voies ont des pistes, des points de départ et des durées identiques ; la seule variable est la `rate_func` passée à `animate` :

- `linear` parcourt la distance à vitesse constante ;
- `smooth` est lent aux deux extrémités, rapide au milieu ;
- `rush_into` démarre extrêmement lentement et sprinte à la fin ;
- `there_and_back` va jusqu'au bout puis revient au départ.

La courbe de même couleur dans chaque petite boîte est la forme `f(t)` de cette voie ; la position en direct du point correspond à la hauteur de la courbe image par image.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> Remarque :
>
> - `rate_func` attend une fonction **progression→progression**, pas un horodatage d'easing.
> - Des fonctions comme `there_and_back` / `wiggle` reviennent à zéro à la fin de l'animation, ce qui se traduit par un « retour au départ » pour un mouvement ; les utiliser pour piloter des propriétés strictement 0-1 comme `set_fill(opacity=...)` donne un comportement erratique.

## Rate functions courantes (utilisables directement au niveau supérieur) (12)

| Fonction | RTM | Fréquence | Forme de la courbe |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | droite identité `y = t`, vitesse constante |
| `smooth` | — | 🔴 | sigmoïde en S (`inflection=10`), départ et arrivée en douceur — **valeur par défaut de Manim pour la plupart des animations** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, dérivée première nulle aux extrémités, le SmoothStep classique |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, dérivées première et seconde nulles aux extrémités, plus doux que smoothstep |
| `smoothererstep` | — | ⚪ | version lissée au troisième ordre (jusqu'à la dérivée troisième nulle), la forme en S la plus douce |
| `there_and_back` | — | 🔴 | aller-retour : 0→1→0, le plus rapide au point médian, idéal pour « rebond puis réinitialisation » |
| `there_and_back_with_pause` | — | 🟡 | comme ci-dessus mais reste à l'extrémité pendant `pause_ratio=1/3` du temps avant de revenir |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)` : fonce vers la fin instantanément, puis une longue traîne converge ; idéal pour « arriver en fonçant et se poser » |
| `rush_into` | — | 🟡 | courbe accélérée : démarrage très lent, charge brutale jusqu'à la fin (arrêt abrupt) |
| `rush_from` | — | 🟡 | courbe décélérée : démarrage brutal, arrivée en douceur |
| `slow_into` | — | ⚪ | quart de cercle `sqrt(1−(1−t)²)` : part à pleine vitesse, décroît jusqu'à 0 (pas d'ease-in) |
| `double_smooth` | — | ⚪ | un `smooth` sur chaque moitié ; une brève « pause » près du point médian |

#### Exemple : courbes de quatre rate functions courantes

Dans un système de coordonnées avec la progression `t` sur l'axe des x et la progression réelle `f(t)` sur l'axe des y, on dessine une à une les quatre courbes `linear`, `smooth`, `rush_into`, `rush_from`, avec une légende de même couleur à droite — quand `f(t)` est au-dessus de la diagonale, l'animation est en avance, en dessous elle est en retard.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        x0, x1, y0, y1 = -4.25, 2.45, -2.95, 0.45   #zone de tracé : t de gauche à droite, f(t) de bas en haut
        lo, hi = -0.05, 1.05   #plage d'affichage verticale (5 % de marge à chaque extrémité)

        def plot(f, color):   #dessiner une rate function sous forme de courbe : reconvertir x écran en t, puis projeter f(t) dans la zone de tracé
            def g(u):
                t = (u - x0) / (x1 - x0)   #x écran → progression t
                y = f(t)   #progression réelle donnée par la rate function
                if y < lo:
                    y = lo   #ramener les valeurs hors plage (wiggle dans l'exemple 2 dépasse 0-1)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   #convertir en coordonnée y de la scène
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #axe des x : progression t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #axe des y : progression réelle f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nom de l'axe des x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nom de l'axe des y
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   #graduation de l'origine
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #graduation t=1
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   #graduation f(t)=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.9)   #les axes se placent d'abord

        names = ["linear", "smooth", "rush_into", "rush_from"]   #quatre rate functions courantes
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #la i-ème courbe
            lab = Text(nm, font_size=17, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #dessiner chaque courbe l'une après l'autre
            win.play(FadeIn(lab), run_time=0.7)   #puis ajouter son nom
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : il installe d'abord le système de coordonnées « t en abscisse, f(t) en ordonnée », puis dessine une à une les quatre rate functions courantes :

- le `linear` gris est la diagonale (vitesse constante) ;
- le `smooth` bleu est la forme en S, douce aux extrémités et raide au milieu ;
- le `rush_into` vert reste sous la diagonale tout du long (départ lent, rattrape ensuite) ;
- le `rush_from` rouge est l'opposé (départ rapide, fin en traîne).

Les quatre courbes partagent le même wrapper `plot` : la coordonnée x écran est reconvertie en `t`, puis `f(t)` est projeté linéairement dans la zone de tracé. Le système de coordonnées est resserré à `(-4.25..2.45) × (-2.95..0.45)`, et la légende de droite est alignée de manière cohérente avec un espace par rapport aux extrémités des courbes, si bien que la composition entière est centrée et ne touche plus les bords ni ne repose sur les courbes.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> Remarque :
>
> - Les 12 fonctions courantes comme `linear` / `smooth` sont exportées directement au niveau supérieur de `manim` ; `from manim import linear` ou `from manim.utils.rate_functions import linear` fonctionnent tous deux.
> - La famille `smoothstep`, lorsqu'elle n'est pas listée séparément, passe par le fallback générique avec évaluation point par point (`use_vectorized=False`) ; la forme de la courbe est identique, mais elle n'emprunte pas le chemin rapide vectorisé.

## Fonctions spéciales et factories (5)

| Fonction | RTM | Fréquence | Forme de la courbe et usage |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | tire d'abord un peu **en arrière**, puis fonce vers la fin — une sensation d'« anticipation » élastique |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, oscille entre 0 et 1 `wiggles` fois |
| `lingering` | — | ⚪ | linéaire sur `[0, 0.8]`, puis reste immobile sur les 20 % finaux (finition qui s'attarde) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **factory** : n'atteint que `proportion` × le résultat de `func`, toujours « pas tout à fait arrivé » |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **factory** : compresse `func` dans l'intervalle de temps `[a, b]`, en restant à 0 avant et à 1 après |

#### Exemple : courbes de factory / aller-retour / easing standard

Quatre rate functions « décorées » dans le même système de coordonnées :

- `squish_rate_func(smooth, 0.2, 0.8)` compresse la courbe en S dans 0.2-0.8 ;
- `wiggle(t, 3)` oscille trois fois ;
- `lingering` s'attarde à la fin ;
- `rate_functions.ease_out_bounce` est une balle qui rebondit à l'atterrissage.

Ce groupe dépasse 0-1, la plage de l'axe des y est donc élargie à −1.1-1.4.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import rate_functions
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #créer une fenêtre RTM
        win.scene = self   #lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrire le titre

        x0, x1, y0, y1 = -4.85, 1.85, -2.95, 0.45   #zone de tracé
        lo, hi = -1.1, 1.4   #ce groupe dépasse 0-1 (wiggle oscille, ease tire en arrière), on élargit donc la plage

        def ypos(v):   #convertir une valeur f en coordonnée y de la scène (pour les graduations)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   #de même, dessiner une rate function sous forme de courbe
            def g(u):
                t = (u - x0) / (x1 - x0)   #x écran → progression t
                y = f(t)   #progression réelle donnée par la rate function
                if y < lo:
                    y = lo   #ramener aux bornes d'affichage
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #axe des x : progression t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #axe des y : progression réelle f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nom de l'axe des x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nom de l'axe des y
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   #trois graduations de l'axe des y : 1 en haut, 0 au milieu, -1 en bas
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #graduation t=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.9)   #les axes se placent d'abord

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   #quatre rate functions « décorées »
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #la i-ème courbe
            lab = Text(nm, font_size=16, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #dessiner chaque courbe l'une après l'autre
            win.play(FadeIn(lab), run_time=0.7)   #puis ajouter son nom
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #fermer la fenêtre RTM
```

Ce que fait ce code : chacune des quatre courbes est une « décoration ».

- la violette est le produit de la factory `squish_rate_func(smooth, 0.2, 0.8)` — la courbe en S qui couvrait toute la plage est comprimée dans 0.2-0.8 (horizontale aux deux extrémités) ;
- la rouge `wiggle(t, 3)` oscille trois fois entre 0 et 1 ;
- la jaune `lingering` accomplit 80 % puis reste sur place ;
- la turquoise `ease_out_bounce` est le rebond d'atterrissage parmi les easings standard : elle dépasse 1 puis rebondit en arrière.

Ensemble, les quatre montrent qu'une rate function n'a pas besoin d'être un nom prédéfini : on peut en fabriquer une sur place avec une factory, et elle peut même dépasser 0-1. La disposition est également recentrée pour les noms plus longs à droite (`(-4.85..1.85) × (-2.95..0.45)`), les noms étant alignés à gauche avec un espace par rapport aux extrémités des courbes, pour que rien ne chevauche une courbe ni ne sorte de l'écran.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> Remarque :
>
> - `squish_rate_func` est une **factory** — il faut l'appeler (`squish_rate_func(smooth, 0.2, 0.8)` renvoie une nouvelle fonction) ; écrire `rate_func=squish_rate_func` passe la factory elle-même et n'explose qu'à l'exécution.
> - `ease_out_bounce` n'est pas exportée au niveau supérieur ; écrivez le nom complet `rate_functions.ease_out_bounce`.

## Easings standard `rate_functions.ease_*` (30, d'après easings.net)

> 10 familles × 3 variantes (`_in` ease-in / `_out` ease-out / `_in_out` aux deux extrémités), **toutes doivent être préfixées par `rate_functions.`** ; l'exemple 2 met déjà en scène `ease_out_bounce` (rebond d'atterrissage), et le reste de cette famille se dessine exactement de la même manière.

| Famille | Ease-in `ease_in_*` | Ease-out `ease_out_*` | Ease-in-out `ease_in_out_*` | Caractère de la famille |
| --- | --- | --- | --- | --- |
| `_sine` | accélération sinusoïdale à démarrage lent | décélération sinusoïdale en fin | lent aux deux extrémités, rapide au milieu | la plus douce, sans dépassement |
| `_quad` | démarrage en accélération quadratique | décélération quadratique jusqu'à la fin | quadratique, lent aux deux extrémités | sensation d'accélération de base |
| `_cubic` | démarrage cubique (bouge à peine au début) | fin cubique | cubique, lent aux deux extrémités | plus la puissance est élevée, plus le milieu est marqué |
| `_quart` | démarrage quartique | fin quartique | quartique, lent aux deux extrémités | comme ci-dessus, en plus extrême |
| `_quint` | démarrage quintique | fin quintique | quintique, lent aux deux extrémités | le polynôme au démarrage le plus terne des 10 familles |
| `_expo` | exponentielle : ne bouge presque pas pendant les 90 % initiaux | exponentielle : arrive instantanément, puis ajuste finement | presque immobile aux deux extrémités | contraste le plus fort |
| `_circ` | ease-in en arc de cercle | ease-out en arc de cercle | circulaire, lent aux deux extrémités | une sensation nette d'angle droit à la frontière |
| `_back` | tire en arrière, dépasse, puis revient | dépasse la cible, puis rebondit une fois | tire une fois en arrière à chaque extrémité | **comporte un retrait/dépassement** |
| `_elastic` | oscillation d'étirement de ressort au début (peut être négative) | oscillation de rebond de ressort à la fin | oscille aux deux extrémités | oscillation la plus prononcée, peut dépasser [0,1] |
| `_bounce` | rebond inversé (comme un atterrissage rejoué à l'envers) | une balle qui rebondit plusieurs fois à l'atterrissage | rebondit aux deux extrémités | rebonds en escalier |

> Remarque : les valeurs intermédiaires de `_back`, `_elastic` et `_bounce` dépassent `[0, 1]` ; sans problème pour des animations de mouvement, mais ne les utilisez pas pour piloter des propriétés strictement 0-1 comme `set_opacity`.

## Décorateurs et protocole (rarement utilisés, 3)

> Ces 3 noms ne sont **pas** exportés au niveau supérieur de `manim` et nécessitent le préfixe `rate_functions.` ; aucun n'est intégré à RTM (fallback générique).

| Nom | Type | Signification |
| --- | --- | --- |
| `unit_interval(func)` | décorateur | garantit `t<0 → 0`, `t>1 → 1`, en n'appelant l'original qu'à l'intérieur de l'intervalle ; appliqué à toutes les rate functions à « progression normale » |
| `zero(func)` | décorateur | garantit que `t` hors de `[0,1]` renvoie 0 ; utilisé par `there_and_back`, `wiggle` pour la « remise à zéro finale » |
| `RateFunction` | classe Protocol | pour les annotations de type : `def __call__(self, t: float, *args, **kwargs) -> float` |

Non illustrés : `unit_interval` / `zero` / `RateFunction` — les décorateurs enveloppent d'autres fonctions et le Protocol ne sert qu'au typage, un clip séparé serait donc identique image par image à la fonction d'origine (les courbes de l'exemple 1 sont déjà la forme finale après application de `unit_interval`).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` et autres variantes en forme de S, ainsi que les 29 `ease_*` restants — se dessinent exactement comme dans les exemples 1/2 (avec le même `plot`) ; les différences de forme sont dans le tableau ci-dessus.

`running_start` / `not_quite_there` et les autres non listés passent par le fallback générique ; voir le tableau pour leurs formes.

---

Voir aussi : [Couleurs](01-Couleurs-1-l-objet-ManimColor-et-les-transformations-de-couleurs.md) | [Directions et constantes](03-Directions-et-constantes-mathématiques.md)