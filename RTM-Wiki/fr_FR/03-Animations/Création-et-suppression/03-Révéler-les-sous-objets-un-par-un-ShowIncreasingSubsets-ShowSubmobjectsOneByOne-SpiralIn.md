# Révéler les sous-objets un par un : ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

Cette section couvre les trois classes classées sous « révéler les sous-objets un par un » ; elles agissent toutes sur chaque sous-objet d'un conteneur :

- `ShowIncreasingSubsets` : fait surgir les sous-objets les uns après les autres, et les précédents restent affichés.
- `ShowSubmobjectsOneByOne` : n'en montre qu'un à la fois.
- `SpiralIn` : les fait arriver en suivant une trajectoire en spirale.

## Paramètres

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

Hérite de `ShowIncreasingSubsets(Animation)`. Elle révèle les sous-objets **un après l'autre en rythme, et ceux déjà révélés restent à l'écran** (l'opacité saute de 0 à 1, donc ils « surgissent » plutôt que d'apparaître en fondu).

**Remarque** : à la construction, elle met immédiatement tous les sous-objets à `set_opacity(0)`, donc soit faites `self.add(group)` d'abord puis construisez-la, soit assurez-vous qu'elle n'entre dans la scène qu'au moment du `play`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(requis) | le conteneur révélé un par un (`VGroup`, etc.) |
| `suspend_mobject_updating` | `bool` | `False` | **déconseillé de modifier** : par défaut l'updater n'est pas suspendu (l'opacité est contrôlée de l'extérieur) |
| `int_func` | `Callable` | `np.floor` | la fonction qui arrondit la progression continue en un « nombre révélé ». **accepte** `np.floor`/`np.ceil`/un callable personnalisé |
| `reverse_rate_function` | `bool` | `False` | `True` fait se rassembler en sens inverse (de tout révélé à la disparition un par un) |
| reste | — | — | paramètres communs d'`Animation` (`lag_ratio` est remplacé par `int_func` dans cette classe) |

> **Renvoie** : une instance de `ShowIncreasingSubsets`.

#### Exemple : quatre formes surgissent en rythme, les précédentes restent

Une rangée de quatre formes est d'abord ajoutée à la scène avec `self.add`, puis les cinq paramètres sont nommés un à un — `int_func=np.floor` arrondit la progression en un « nombre révélé », et les formes surgissent l'une après l'autre et restent toutes à l'écran.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature sur deux lignes
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # les quatre formes révélées une à une
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu par le bas
        self.add(g1)   # les sous-objets sont mis à set_opacity(0) à la construction, donc on ajoute d'abord à la scène
        win.play(
            ShowIncreasingSubsets(                  # paramètre « group »
                g1,
                suspend_mobject_updating=False,     # paramètre « suspend_mobject_updating »
                int_func=np.floor,                  # paramètre « int_func » : arrondit le nombre révélé
                reverse_rate_function=False,        # paramètre « reverse_rate_function »
                run_time=3.2,                       # paramètre « run_time »
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : les quatre formes sont disposées en une rangée, `self.add(g1)` les place d'abord dans la scène (construire `ShowIncreasingSubsets` a déjà mis les sous-objets à `set_opacity(0)`), puis `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` se joue en rythme. `int_func=np.floor` arrondit la progression continue en un « nombre révélé » ; les formes surgissent l'une après l'autre et celles qui ont surgi plus tôt restent toutes à l'écran.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> Remarque : `ShowIncreasingSubsets` met tous les sous-objets à `set_opacity(0)` à la construction — la ligne `self.add(g1)` de l'exemple est là pour « ajouter d'abord à la scène, puis jouer l'animation » ; omettez cette ligne et les objets sont invisibles lorsqu'ils entrent à l'écran.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

Hérite de `ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`. C'est l'opposé de `ShowIncreasingSubsets` — **elle n'en montre qu'un** sous-objet à la fois et masque automatiquement les précédents (« clignotent tour à tour »). À la construction, elle enveloppe l'itérable transmis dans un `Group`. Cette classe ne figure pas sur la liste d'exports de RTM ; elle provient du ManimCE embarqué importé depuis `real_time_manim` et il a été mesuré qu'elle se joue.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(requis) | un conteneur itérable de sous-objets (converti en `Group` en interne) |
| `int_func` | `Callable` | `np.ceil` | la fonction d'arrondi de la progression. **accepte** les mêmes valeurs que ci-dessus |
| reste | — | — | hérite de `ShowIncreasingSubsets` les paramètres `suspend_mobject_updating=False`, `reverse_rate_function=False` ainsi que les paramètres communs d'`Animation` |

> **Renvoie** : une instance de `ShowSubmobjectsOneByOne`.

#### Exemple : un seul s'allume à la fois, quatre formes clignotent tour à tour

Le même lot de formes est basculé sur `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` — `int_func=np.ceil` est exactement l'opposé du précédent ; un seul s'allume à la fois et les précédents sont masqués automatiquement. Là encore, ajoutez d'abord avec `self.add`, puis jouez.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # les quatre formes clignotant tour à tour
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu par le bas
        self.add(g2)   # mis à 0 à la construction, donc on ajoute d'abord à la scène
        win.play(
            ShowSubmobjectsOneByOne(                # paramètre « group »
                g2,
                int_func=np.ceil,                   # paramètre « int_func » : la fonction d'arrondi
                run_time=3.2,                       # paramètre « run_time »
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le même lot de formes est basculé sur `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`. `int_func=np.ceil` arrondit la progression en « lequel doit être allumé à cet instant » ; un seul sous-objet s'allume à la fois et les précédents sont masqués automatiquement, si bien que les quatre formes clignotent tour à tour. Elle hérite de `ShowIncreasingSubsets` et met de même les sous-objets à 0 à la construction, donc `self.add(g2)` est également nécessaire au préalable.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> Remarque : `ShowSubmobjectsOneByOne` ne figure pas sur la liste d'exports de RTM ; importez-la depuis `real_time_manim` (voir le bloc de code), et il a été mesuré qu'elle se joue ; changez `int_func` pour un autre callable et la règle d'arrondi change avec lui.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

Hérite de `SpiralIn(Animation)`. **Chaque sous-objet** de `shapes` arrive à sa place en suivant une **trajectoire en spirale** depuis « une position agrandie `scale_factor` fois autour du centre du groupe entier », en apparaissant en fondu pendant les premiers `fade_in_fraction` de la progression ; idéal comme entrée originale pour un groupe de formes.

**Piège** : le constructeur **déplace immédiatement les sous-objets** (il les place au point de départ de la spirale), donc ne faites pas `self.add(shapes)` à l'avance. La démo de cette page importe depuis le niveau supérieur de `real_time_manim`, si bien qu'elle entre dans la scène comme introducer au moment du play.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(requis) | le conteneur animé ; **chaque sous-objet arrive séparément** |
| `scale_factor` | `float` | `8` | combien de fois la position de départ est dilatée vers l'extérieur par rapport au centre du groupe entier. **accepte** tout nombre positif (plus grand = arrive de plus loin) |
| `fade_in_fraction` | `float` | `0.3` | quelle part de la progression sert à l'apparition en fondu. **accepte** `0`~`1` |
| `introducer` | `bool` | `False` | la version propre à RTM **l'accepte** (elle passe par le `False` par défaut d'`Animation` ; le transmettre explicitement à `True` prend effet) |
| reste | — | — | paramètres communs d'`Animation` |

> **Renvoie** : une instance de `SpiralIn`.

#### Exemple : quatre formes arrivent en suivant une trajectoire en spirale

Dans les `samples`, `scale_factor=6` est non par défaut (défaut 8), et `fade_in_fraction=0.3` fait apparaître en fondu pendant les 30 % initiaux ; ce segment ne fait **pas** de `self.add` au préalable.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature sur deux lignes
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # les quatre formes arrivant en spirale
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu par le bas
        # ne pas ajouter à l'avance : SpiralIn déplace les sous-objets au départ de la spirale à la construction et entre dans la scène comme introducer
        win.play(
            SpiralIn(g3,                            # paramètre « shapes »
                     scale_factor=6,                # paramètre « scale_factor » : non par défaut, 8
                     fade_in_fraction=0.3,          # paramètre « fade_in_fraction »
                     run_time=2.9),                 # paramètre « run_time »
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` amène chacune des quatre formes à sa place en suivant une trajectoire en spirale depuis une position « dilatée 6 fois autour du centre du groupe entier », en apparaissant en fondu pendant les premiers 30 % de la progression. Notez que ce segment ne fait pas de `self.add` au préalable — `SpiralIn` déplace les sous-objets au départ de la spirale à la construction, ce qui lui permet d'entrer dans la scène comme introducer au moment du play.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> Remarque : `SpiralIn` est l'opposé des deux premières — ne faites **pas** de `self.add` au préalable (à la construction elle déplace les sous-objets au départ de la spirale ; les ajouter tôt afficherait directement cette position de départ à l'écran).

Non démontrable :

- `introducer` : la `SpiralIn` propre à RTM **l'accepte** ; `ShowIncreasingSubsets` n'a pas ce paramètre, et les deux versions sont d'accord.
- la vérification du type de mobject : la version propre à RTM n'effectue aucune vérification de type.

---

Voir aussi : [Create et la famille du dessin](01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Retrait inversé](02-Suppression-inversée-Uncreate-Unwrite-Add.md) · [Cycle de vie et paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md)