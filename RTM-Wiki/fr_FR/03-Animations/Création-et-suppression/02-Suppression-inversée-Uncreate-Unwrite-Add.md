# Suppression inversée : Uncreate / Unwrite / Add

Cette section couvre les classes classées sous « suppression inversée » :

- `Uncreate` : `Create` joué à l'envers.
- `Unwrite` : simule l'effacement de texte à la main.
- `Add` : la version animée de « mettre dans la scène » — elle n'efface rien, mais comme les deux précédentes elle contrôle l'entrée et la sortie des objets de la scène par une animation, et elle peut être séquencée sur une chronologie.

## Paramètres

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

Hérite de `Uncreate(Create)`. C'est `Create` joué à l'envers : il **efface le long du chemin en sens inverse** un objet déjà dessiné, et retire l'objet de la scène à la fin par défaut. La différence avec `FadeOut` : c'est un « redessin inversé » qui révèle le chemin du contour, alors que `FadeOut` fait disparaître l'opacité de l'ensemble.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(requis) | l'objet vectoriel à effacer |
| `reverse_rate_function` | `bool` | `True` | jouer à l'envers. Depuis le 2026-10-16, la valeur par défaut est la courbe `smooth(1-t)` de CE (ce paramètre peut être passé explicitement) ; ce n'est plus une inversion linéaire |
| `remover` | `bool` | `True` | retirer de la scène une fois terminé ; **déconseillé** de le passer à `False` (après effacement, rester dans la scène n'est généralement pas souhaité) |
| `introducer` | `bool` | `False` | la version RTM **l'accepte** (il passe par la valeur par défaut `False` de `Animation` ; passer explicitement `True` prend effet) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | mêmes valeurs par défaut que `Create` |
| reste | — | — | paramètres communs de `Create`/`Animation` (`rate_func=smooth`, etc.) |

> **Renvoie** : une instance de `Uncreate`.

#### Exemple : dessiner d'abord, puis effacer à rebours le long du chemin

D'abord `Create` dessine un carré bleu, puis les cinq paramètres de `Uncreate` sont nommés un par un pour le jouer à l'envers et l'effacer, en le retirant de la scène une fois terminé.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature « Uncreate » sur deux lignes
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # le carré bleu à dessiner d'abord puis à effacer ensuite
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # dessiner d'abord le carré
        win.play(
            Uncreate(sq,                            # paramètre « mobject »
                     reverse_rate_function=True,    # paramètre « reverse_rate_function » : jouer à l'envers
                     remover=True,                  # paramètre « remover » : retiré de la scène une fois effacé
                     lag_ratio=1.0,                 # paramètre « lag_ratio »
                     run_time=2.0,                  # paramètre « run_time »
                     rate_func=smooth),             # paramètre « rate_func »
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : d'abord `Create(sq, run_time=1.0)` dessine entièrement le carré bleu, puis `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` l'efface à rebours le long du même chemin — à l'écran, il « disparaît trait par trait », et le carré entier quitte la scène une fois effacé. La lecture à l'envers vient de `reverse_rate_function=True` (c'est la valeur par défaut ; elle est nommée une par une ici juste pour que ce soit clair).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

Hérite de `Unwrite(Write) ← DrawBorderThenFill(Animation)`. Il simule l'effacement de texte/formes à la main : l'image passe **de complète → disparue** (`_apply_two_phase` calcule `rate_func(1 - sub_alpha)` à la main).

`reverse` décide seulement **de quelle extrémité effacer** — `True` (défaut) efface d'abord le dernier sous-objet, `False` part du premier sous-objet. `run_time` **vaut explicitement `1.0` par défaut** (la version RTM ne reprend pas le « choisir selon la longueur » de `Write`), et `lag_ratio` est toujours choisi automatiquement comme `min(4/length, 0.2)` lorsqu'il n'est pas passé.

Le `DrawBorderThenFill.interpolate` hérité **lit `reverse_rate_function`** (il inverse d'abord `alpha`, puis le confie au calcul d'inversion ci-dessus), donc passer `True` inverse encore l'image une fois.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(requis) | l'objet à effacer |
| `rate_func` | `Callable` | `linear` | **déconseillé de modifier** : un effacement à vitesse constante correspond mieux à l'intuition d'« effacer à la main » |
| `reverse` | `bool` | `True` | `True` : effacer depuis le dernier sous-objet ; `False` : depuis le premier. Dans la version RTM, `reverse` **n'entraîne plus `remover`** (`remover` est sur la ligne suivante) |
| `run_time` | `float` | `1.0` | **accepte** tout nombre positif. La version RTM **fixe le défaut à `1.0`** et ne choisit pas selon la longueur |
| `lag_ratio` | `float \| None` | `None` (→ automatique) | **accepte** `0`~`1` ; s'il n'est pas passé, vaut `min(4/max(1,length), 0.2)` |
| `remover` | `bool` | `False` | Dans la version RTM, il vaut **toujours `False`** par défaut et **n'est plus lié à `reverse`**. Côté RTM, la progression du contour/sous-objet est mise à 0 pour qu'il devienne invisible, mais `Unwrite` n'a pas de `clean_up_from_scene` propre (la classe de base est `pass`), donc **il n'est pas détaché de la scène une fois terminé** — même passer explicitement `remover=True` ne peut pas le détacher ; seule la valeur de l'attribut change |
| `reverse_rate_function` | `bool` | `False` | il est mesuré qu'il **fonctionne** (le `DrawBorderThenFill.interpolate` hérité inverse d'abord `alpha` avec, puis le confie au calcul d'inversion) : le défaut `False` = effacer de complet à disparu ; passer `True` inverse encore une fois, de sorte que l'image revient à « de rien à complet ». La version RTM utilise `False` par défaut, la version ManimCE `True` (les deux défauts sont opposés) ; l'`unwrite` final de cette page utilise la **version CE importée au niveau supérieur** (voir la remarque « import » ci-dessus), il s'aligne donc image par image avec CE et n'implique pas que les images intermédiaires de la version RTM correspondent aussi image par image |
| reste | — | — | paramètres communs de `Write`/`DrawBorderThenFill`/`Animation` |

> **Renvoie** : une instance de `Unwrite`.

#### Exemple : effacement linéaire à vitesse constante à la main, reverse=False effaçant depuis le début

Écrire d'abord « Goodbye Manim », puis utiliser le `reverse=False` non par défaut pour effacer à la main depuis la première lettre, avec `run_time`/`lag_ratio` qui remplacent explicitement les valeurs automatiques.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature « Unwrite » sur deux lignes
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # le texte à écrire d'abord puis à effacer ensuite
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # écrire d'abord le texte
        win.play(
            Unwrite(txt,                            # paramètre « vmobject »
                    rate_func=linear,               # paramètre « rate_func » : effacement à vitesse constante à la main
                    reverse=False,                  # paramètre « reverse » : non par défaut, effacer depuis le début
                    run_time=2.3,                   # paramètre « run_time »
                    lag_ratio=0.2),                 # paramètre « lag_ratio »
            run_time=2.3,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : d'abord `Write(txt, rate_func=linear, run_time=1.0)` écrit « Goodbye Manim », puis `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` efface à la main ; `reverse=False` est la direction non par défaut — effacer depuis le **premier** sous-objet (le défaut `True` efface depuis le dernier). La version RTM ne le retire **pas** automatiquement de la scène une fois terminé (`remover` vaut toujours `False`, il met seulement la progression à 0), donc le texte reste à l'écran après avoir été effacé.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> Remarque : l'inversion de `Unwrite` est calculée à la main dans la classe comme `rate_func(1-alpha)`. Bien que `reverse_rate_function` ne soit pas un paramètre de `Unwrite` lui-même, la chaîne d'héritage le lit : le défaut `False` efface de complet à disparu, et passer `True` inverse encore une fois (voir le tableau des paramètres). Dans la version RTM, `run_time` **vaut `1.0` par défaut, en dur** et n'est pas choisi selon la longueur ; `lag_ratio` reste automatique lorsqu'il n'est pas passé.
>
> Les `Uncreate` / `Unwrite` / `Create` / `Write` de la démo de cette page sont importés depuis le **niveau supérieur** de `real_time_manim` ; la **version RTM doit utiliser `from real_time_manim.vulkan_bind import`**, et les deux versions ont plusieurs défauts opposés. L'exemple passe explicitement `run_time=1.4, lag_ratio=0.2` et `reverse=False`, donc la direction de l'image est la même.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

Hérite de `Add(Animation)`. C'est la version animée de l'insertion d'un ou plusieurs mobjects **instantanément dans la scène**, équivalente à `Scene.add`, mais comme c'est une animation, elle peut être combinée par `Succession`/`AnimationGroup` et séquencée sur une chronologie. Plusieurs mobjects sont combinés en un seul `Group` ; le `run_time=0.0` par défaut signifie « l'insertion est la fin », et `run_time>0` le transforme en « rester ce temps après l'insertion ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(requis) | un ou plusieurs ; plus d'un est regroupé dans un `Group` en interne |
| `run_time` | `float` | `0.0` | combien de temps rester après l'ajout (l'insertion elle-même est instantanée). **accepte** `0` ou tout nombre positif |
| `introducer` | `bool` | `False` | le `Add` propre à RTM **ne fixe pas** ce paramètre (il passe par la valeur par défaut `False` de `Animation` ; passer explicitement `True` prend effet) |
| reste | — | — | paramètres communs de `Animation` |

> **Renvoie** : une instance de `Add`.

#### Exemple : Add séquencé sur une chronologie Succession, ajout instantané vs maintien d'une demi-seconde

Trois points dans une boîte jaune entrent dans la scène en deux lots : le point vert `run_time=0.0` est ajouté instantanément, et après 0,4 seconde les points rouge et bleu sont regroupés dans un `Group`, ajoutés ensemble et maintenus pendant une demi-seconde — le tout séquencé sur une seule chronologie `Succession`.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # la boîte jaune contenant les points
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # le premier point à ajouter
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # le deuxième point à ajouter
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # ajouté dans le même groupe que « dot_b »
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # dessiner la boîte jaune
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # paramètre « run_time=0.0 » : ajouté instantanément
                Wait(0.9),                          # écart de 0,5.5 s
                Add(dot_b, dot_c, run_time=1.0),    # plus d'un est regroupé dans un Group ; run_time=0.5 maintient pendant une demi-seconde
            ),
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : après le dessin de la boîte jaune, un `Succession` aligne trois étapes — `Add(dot_a, run_time=0.0)` fait entrer le point vert dans la scène instantanément (l'insertion est la fin), `Wait(0.4)` attend 0,4 seconde, et `Add(dot_b, dot_c, run_time=0.5)` regroupe les points rouge et bleu dans un `Group`, les ajoute ensemble et maintient pendant une demi-seconde. Les trois points n'apparaissent que lorsque chacun atteint son propre créneau, ce qui contraste nettement `run_time=0` (instantané) avec `run_time>0` (maintien après ajout).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> Remarque : deux mobjects ou plus sont regroupés par `Add` dans un `Group` et joués comme une seule animation (dans l'exemple, `dot_b` et `dot_c`).
>
> La démo de cette page conserve le style d'import de `Add` / `Succession` depuis `real_time_manim.vulkan_bind`. Le problème d'interopérabilité précédent — « la `Succession` de manim contenant un `Wait` RTM levait `TypeError`, et le `Add` de manim n'était pas enregistré dans la scène » — **a été corrigé** (`window/patches.py` : reliaison de `prepare_animation` dans les modules de composition/scène + pont sémantique `_RtmAnimationAdapter` + reconnaissance du `Add` de manim, test `tests/test_gap_interop.py`), et l'import des deux depuis `manim` fonctionne désormais aussi. Jouer `win.play(Add(x))` directement équivaut à `self.add(x)`, mais peut prendre `run_time`.

---

Voir aussi : [Create et la famille de dessin](01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Révéler des sous-ensembles](03-Révéler-les-sous-objets-un-par-un-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [La famille Fade](../Fondus/01-La-famille-Fade-FadeIn-FadeOut.md)