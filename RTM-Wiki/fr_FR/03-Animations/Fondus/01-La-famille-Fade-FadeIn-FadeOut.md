# La famille Fade : FadeIn / FadeOut

Les animations d'entrée et de disparition les plus couramment utilisées : `FadeIn` effectue un fondu d'entrée depuis « entièrement transparent + décalage/échelle (facultatif) » vers l'état normal, `FadeOut` effectue un fondu de sortie en sens inverse et se retire automatiquement de la scène ; `shift` / `target_position` / `scale` se combinent en un effet composé de déplacement, de mise à l'échelle et d'opacité.

## Paramètres

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Dans la source, `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (implémentation propre à RTM, `real_time_manim/animations/fade_in.py`). La ligne ci-dessus est la **signature fusionnée réellement utilisable**, identique dans les deux versions.

Hérite de `FadeIn(Animation)`. Les trois paramètres optionnels gèrent chacun un aspect :

- `shift` détermine la direction ;
- `target_position` détermine la position de départ ;
- `scale` détermine la taille de départ.

Du côté RTM, `introducer` n'est **pas fixé** (`False` par défaut ; passer explicitement `True` prend effet et est sans danger).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obligatoire) | un ou plusieurs (plus de 1 est encapsulé dans un `Group`). Passer au moins un : la version CE lève `ValueError("At least one mobject must be passed.")`, tandis que la version propre à RTM ne renvoie pas d'erreur sur un `mobjects` vide et n'a simplement aucun objet à animer |
| `shift` | `np.ndarray \| None` | `None` | le vecteur de déplacement lors du fondu d'entrée (entre depuis `-shift`). **accepte** `UP`/`DOWN`/`LEFT`/`RIGHT`/n'importe quel vecteur ; lorsque vaut `None` et qu'aucun `target_position` n'est fourni, il vaut `ORIGIN` (simple changement d'opacité) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | la position de départ du fondu d'entrée. **accepte** des coordonnées ou un mobject (prend son **centre** et calcule automatiquement `shift = target_position - mobject.get_center()`) |
| `scale` | `float` | `1` | le facteur d'échelle de départ : effectue un fondu d'entrée en passant de `scale` fois la taille à la taille d'origine. **accepte** tout nombre positif. Depuis le 2026-10-16, il prend aussi effet sur les **VMobjects feuilles** (`Circle`/`Square`/`Dot`) (auparavant, il ne fonctionnait que sur les conteneurs avec sous-mobjects et les feuilles étaient silencieusement ignorées) |
| `introducer` | `bool` | `False` | **non fixé** du côté RTM et peut être passé (`False` par défaut) |
| autres | — | — | paramètres communs d'`Animation` (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). Le `FadeIn` propre à RTM **n'est pas une sous-classe de `Transform`** et n'a pas de paramètres `path_arc` / `path_func` (les passer les fait avaler par `**kwargs` et rester sans effet) |

> **Renvoie** : une instance de `FadeIn`.

#### Exemple : les trois styles d'entrée shift / scale / target_position

Le carré `FadeIn(sq, shift=DOWN, scale=0.5, ...)` revient à sa place en grandissant depuis le bas à demi-taille, et le cercle `FadeIn(ci, target_position=ORIGIN, ...)` arrive en dérivant depuis le centre de l'image.

La même ligne nomme aussi un à un les paramètres communs d'`Animation` `run_time` / `lag_ratio` / `name`, etc., et place les deux `FadeIn` dans un même `win.play` pour qu'ils se terminent ensemble.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # objet de démonstration « sq »
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # objet de démonstration « ci »
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu par le bas
        win.play(
            FadeIn(sq,                               # l'un des « *mobjects »
                   shift=DOWN,                       # paramètre « shift » : entre par le bas
                   scale=0.5,                        # paramètre « scale » : reprend sa taille pleine depuis une demi-taille
                   run_time=1.8,                     # paramètre « run_time »
                   lag_ratio=0.0,                    # paramètre « lag_ratio »
                   name="FadeIn(Square)",            # paramètre « name »
                   suspend_mobject_updating=True,    # paramètre « suspend_mobject_updating »
                   reverse_rate_function=False,      # paramètre « reverse_rate_function »
                   use_override=True),               # paramètre « use_override »
            FadeIn(ci,                               # le second des « *mobjects » (une autre instance)
                   target_position=ORIGIN,           # paramètre « target_position » : arrive en dérivant depuis le centre
                   run_time=1.8),                    # paramètre « run_time »
            run_time=1.8, rate_func=smooth,          # « rate_func » au niveau du play
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : l'étiquette expose d'abord l'appel complet, puis les deux objets apparaissent en fondu séparément.

- Le carré « grandit » pour revenir à sa place depuis le bas à demi-taille — `shift` donne la direction, `scale` la taille de départ.
- Le cercle arrive en dérivant depuis le centre de l'image `ORIGIN` — `target_position` donne le point de départ.

Entre parenthèses, `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` sont tous des paramètres communs d'`Animation` ; voir [Cycle de vie et paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) pour une explication ligne par ligne. À la fin du fondu d'entrée, les objets restent dans la scène sans modification.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Comme pour `FadeIn` : le `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` propre à RTM, les trois paramètres optionnels étant pris en charge par la classe parente `_Fade`. La ligne ci-dessus est la **signature fusionnée réellement utilisable**, identique dans les deux versions.

Hérite de `FadeOut(Animation)`. L'objet **disparaît en fondu** jusqu'à s'effacer, et est automatiquement retiré de la scène à la fin.

`remover=True` est une **valeur fixe** dans la version propre à RTM : elle appelle d'abord `super.__init__` puis écrase `self.remover = True`, si bien que passer `remover=False` est ignoré.

Quelque chose comme `shift=UP*2` peut produire un effet de « dérive », et `target_position=other` peut faire disparaître un objet en fondu vers un autre objet.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obligatoire) | un ou plusieurs (plus de 1 est encapsulé dans un `Group`). Passer au moins un : la version CE lève `ValueError`, tandis que la version propre à RTM ne renvoie pas d'erreur mais n'a aucun objet à animer |
| `shift` | `np.ndarray \| None` | `None` | le vecteur de déplacement lors du fondu de sortie (dérive dans cette direction). **accepte** la même chose que `FadeIn` ; lorsque vaut `None` et qu'aucun `target_position` n'est fourni, il vaut `ORIGIN` (fondu de sortie sur place) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | la position de fin du fondu de sortie. **accepte** des coordonnées ou un mobject (prend le centre et calcule `shift` automatiquement) |
| `scale` | `float` | `1` | le facteur d'échelle de fin : rétrécit jusqu'à `scale` fois pendant le fondu de sortie. **accepte** tout nombre positif. Depuis le 2026-10-16, il prend aussi effet sur les **VMobjects feuilles** (comme pour `FadeIn`) |
| autres | — | — | comme pour `FadeIn` : paramètres communs d'`Animation` (`introducer` vaut `False` par défaut et peut être passé, `remover` est **fixé à `True`**). La version propre à RTM possède une méthode interne supplémentaire `_park_opacity(mob, value)` (elle dépose l'opacité de l'animation sur le nœud visité par le parcours de peinture, si bien que seules les sous-classes avec des wrappers détachés doivent la redéfinir), un paramètre non public |

> **Renvoie** : une instance de `FadeOut`.

#### Exemple : dérive par shift / rétrécissement par scale / disparition par target_position

Le carré et le cercle laissés par le segment précédent sont d'abord placés statiquement dans la scène, puis démontrés avec deux `FadeOut` :

- `FadeOut(sq, shift=UP, ...)` fait dériver le carré vers le haut ;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` fait rétrécir le cercle à 30 % pendant qu'il disparaît en fondu vers le centre.

L'étiquette de remplacement est aussi changée pour une nouvelle au moyen d'un `FadeOut`.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # l'étiquette de signature laissée par le segment précédent
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # l'objet « sq » à faire disparaître en fondu
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # l'objet « ci » à faire disparaître en fondu
        self.add(lab1, sq, ci)   # placer d'abord statiquement les objets de démonstration dans la scène (la vedette de cet exemple est « FadeOut »)
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # l'étiquette de remplacement (au même emplacement que lab1)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # l'ancienne étiquette disparaît en fondu et la nouvelle prend sa place
        win.play(
            FadeOut(sq,                              # l'un des « *mobjects »
                    shift=UP,                        # paramètre « shift » : dérive vers le haut
                    run_time=1.7,                    # paramètre « run_time »
                    lag_ratio=0.0),                  # paramètre « lag_ratio »
            FadeOut(ci,                              # le second des « *mobjects »
                    scale=0.3,                       # paramètre « scale » : rétrécit à 0,3 fois pendant le fondu de sortie
                    target_position=ORIGIN,          # paramètre « target_position » : disparaît en fondu vers le centre
                    run_time=1.7,                    # paramètre « run_time »
                    name="FadeOut(Circle)"),         # paramètre « name »
            run_time=1.7, rate_func=linear,          # « rate_func » au niveau du play
        )
        win.play(FadeOut(l3), run_time=0.9)   # l'étiquette disparaît aussi en fondu
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le « résultat » du segment précédent est placé directement dans la scène avec `self.add` (la vedette de ce segment est le fondu de sortie, il n'est donc pas nécessaire de rejouer l'entrée), et un `FadeOut(lab1)` au début remplace l'ancienne étiquette par une nouvelle.

Ensuite, le carré `shift=UP` dérive vers le haut et le cercle `scale=0.3` rétrécit à 30 % et `target_position=ORIGIN` disparaît en fondu vers le centre.

Lorsque `FadeOut` se termine, il retire automatiquement l'objet de la scène (`remover=True`), si bien qu'après la disparition de l'étiquette à la fin, l'image se ferme proprement.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### « Changement de page » à la manière du manuel : `AnimationGroup` un pour un

L'idiome classique de changement de page du manuel : un `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` fait sortir l'ancien objet vers le haut tandis que les nouveaux objets entrent depuis le bas en même temps (voir [AnimationGroup et ratios de décalage](../Composition/01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap.md) pour les paramètres propres à `AnimationGroup` et plus d'utilisation).

`AnimationGroup` importé depuis le niveau supérieur de `real_time_manim` fonctionne normalement sous RTM, et l'exemple l'utilise. La **version propre à RTM** faisait auparavant de cette combinaison un « sortie comme d'habitude, mais l'entrée manque » ; elle a été corrigée le 2026-10-16 et les deux versions fonctionnent désormais (voir la remarque ci-dessous).

#### Exemple : un élément sort, un autre entre

Un carré rouge est d'abord dessiné avec `Create`, puis un `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` le remplace par un « cercle jaune + triangle vert ».

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature de la combinaison
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # le carré rouge « x » à remplacer
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # objet d'entrée un : empilé à la position d'origine de « x »
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # objet d'entrée deux
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu par le bas
        win.play(Create(x), run_time=1.3)   # dessiner d'abord le carré à remplacer
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # sortie : dérive vers le haut
                FadeIn(ya, yb, shift=UP),            # entrée : les nouveaux objets apparaissent en fondu par le bas
                lag_ratio=0.0,                       # paramètre « lag_ratio » : montée et descente ensemble
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `AnimationGroup` place la « sortie » et l'« entrée » dans le même `win.play`, et `lag_ratio=0.0` fait que les deux moitiés se déroulent ensemble — dans la vidéo, tandis que le carré rouge s'éloigne vers le haut, le cercle jaune et le triangle vert apparaissent en fondu par le bas à la position d'origine de « x », visuellement comme une ancienne carte remplacée par de nouvelles cartes.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> Remarque :
>
> - `introducer`/`remover` de `FadeIn`/`FadeOut` **dans la version CE** sont des valeurs de constructeur fixes, donc ne les passez pas explicitement (cela provoque une `TypeError`) ; la version propre à RTM accepte `FadeIn(introducer=...)`.
> - `FadeTransform` / `FadeTransformPieces` appartiennent au chapitre « transformations » et ne figurent pas sur cette page.

Non démontrable :

- `introducer` : le `FadeIn` propre à RTM **ne le fixe pas** et il peut être passé (`False` par défaut) ; seule la version CE le fixe à `True` et le passer provoque une `TypeError` ; il n'y a aucune différence visuelle entre les deux versions. Le `remover` de `FadeOut` est fixé à `True` des deux côtés, aucune différence.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene` : les `FadeIn`/`FadeOut` propres à RTM ne sont pas des sous-classes de `Transform` et n'ont aucun de ces paramètres (les passer les fait avaler et cela n'est pas visible dans un pur fondu d'entrée/sortie).
- `*mobjects` vide : la version CE lève `ValueError`, la version propre à RTM ne renvoie pas d'erreur, et aucune des deux n'a d'image visible.

---

Voir aussi : [Cycle de vie et paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) · [Create et la famille de dessin](../Création-et-suppression/01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Suppression inverse](../Création-et-suppression/02-Suppression-inversée-Uncreate-Unwrite-Add.md)