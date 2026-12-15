# Conteneurs : VGroup et regroupement

Ces classes sont toutes définies dans `mobject/types/vectorized_mobject.py`. Chacune des cinq classes a droit à un exemple, et chaque exemple modifie une fois tous les **paramètres remplissables** de cette classe.

Parmi elles, `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` n'avaient « pas d'extrait propre » auparavant, et cette fois elles sont couvertes.

> **`VGroup` ne contient que des objets vectoriels** : `VGroup(Circle, ImageMobject("x.png"))` lève `TypeError: Only values of type VMobject can be added as submobjects of ...`. Pour contenir des objets non vectoriels tels que des images avec des formes, utilisez le conteneur généraliste `Group` (il ne restreint pas le type ; voir la comparaison des exemples ci-dessous).
> **`VDict` s'indexe par clé, pas par position** : `vd["c"]` fonctionne, tandis que `vd[2]` lève `KeyError: 2` — c'est un dictionnaire, pas une liste.

## Paramètres

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | peut être vide | les objets vectoriels à empaqueter (peut être vide, et vous pouvez `add` plus tard) ; un non-`VMobject` (tel que `ImageMobject`) lève `TypeError`, auquel cas utilisez `Group` |

Méthodes fréquemment utilisées : `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, l'indexation positionnelle `vg[i]` (`-1` est le dernier), et le style appliqué à tout le groupe (`set_color_by_gradient` et similaires agissent sur tous les submobjects).

#### Exemple : construction / transformation de tout le groupe / `add`+`remove` / coloration par index / dégradé sur tout le groupe

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— construction : empaqueter trois formes ensemble ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # le paramètre "*vmobjects"
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # la méthode "arrange(direction, buff)"
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— transformation de tout le groupe : l'ensemble se déplace d'un bloc ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # décaler tout le groupe vers la droite et l'agrandir

        # —— ajout / retrait : ajouter et retirer des submobjects à tout moment (la légende se met à jour sur place, pas de texte superposé) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # la méthode "add(*vmobjects)"
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # la méthode "remove(*vmobjects)" : retirer le carré
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— indexation et coloration une par une : vg[i] est un submobject ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # indexation positionnelle
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— style sur tout le groupe : agit sur tous les submobjects d'un coup ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : VDict —— le conteneur avec des noms ==========================
```

« Ce que fait ce code » : d'abord le cercle, le carré et le triangle sont empaquetés dans un `VGroup` et alignés horizontalement avec `arrange(RIGHT)`.

- Ensuite, on applique `shift`+`scale` à tout le groupe d'un bloc, ce qui montre qu'« un groupe agit comme un seul élément ».
- Puis `add(Dot)` ajoute un point et `remove(vg[1])` retire le carré, de sorte que le contenu du conteneur peut changer à tout moment.
- Le second groupe est constitué de sept points, colorés en rouge/sarcelle/or via `vg2[0]`, `vg2[3]` et `vg2[-1]` respectivement, et enfin tout le groupe reçoit `set_color_by_gradient` pour montrer l'effet global.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> Remarque : `arrange` **repositionne** tout le groupe, pas seulement l'élément que vous avez ajouté, donc après `add` vous devez généralement refaire un `arrange`. Un style sur tout le groupe ne change que le style, pas les positions relatives.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | les paires clé-valeur initiales : un dictionnaire ou une liste `[("key", mob), ...]` (l'exemple utilise les deux) |
| `show_keys` | `bool` | `False` | afficher ou non chaque clé sous forme de texte à côté de son submobject ; l'exemple compare `True`/`False` |

Méthodes fréquemment utilisées : `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects` ; récupérez les submobjects avec une **clé** (`vd["c"]`) — utiliser un index positionnel lève `KeyError: 2`.

#### Exemple : forme dictionnaire / forme liste / récupération par clé / les trois méthodes d'ajout et de retrait

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— forme dictionnaire + show_keys=True : la clé est affichée à côté de chaque submobject ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # les paramètres "mapping_or_iterable / show_keys"
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— forme liste de paires clé-valeur + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # le paramètre "mapping_or_iterable" recevant un itérable
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— récupération par clé : vd["c"] récupère ce submobject ——
        vd["c"].set_color(YELLOW)   # récupérer un submobject par index/clé
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove : ajouter et retirer à tout moment (attention, c'est par clé, pas par index) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # la méthode "add(mapping)"
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # la méthode "add_key_value_pair(key, value)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # récupération par clé : vd3["s2"]
        vd3.remove("t")   # la méthode "remove(key)"
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects : lister les submobjects et les déplacer tous ensemble ——
        subs = vd3.get_all_submobjects()   # la méthode "get_all_submobjects()"
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : DashedVMobject —— pointillés =================================
```

« Ce que fait ce code » : ce groupe d'exemples montre plusieurs façons d'utiliser `VDict`.

- Le premier utilise le dictionnaire `{"c": circle, "s": square}` avec `show_keys=True`, et la clé de chaque forme apparaît à côté d'elle à l'écran.
- Le second utilise `[("tri", …), ("dot", …)]` avec `show_keys=False`.
- Ensuite, `vd["c"].set_color(YELLOW)` récupère ce submobject par clé et le recolore.
- Enfin, `add({"s2": …})`, `add_key_value_pair("c2", …)` et `remove("t")` illustrent l'ajout et le retrait, et le nombre renvoyé par `get_all_submobjects()` est affiché comme valeur de contrôle.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> Remarque : le texte du nom de clé ajouté par `show_keys=True` est aussi un submobject et est également soumis à `arrange` / `shift` avec le reste, donc rappelez-vous lors de l'animation qu'ils font aussi partie du groupe. `get_all_submobjects()` compte aussi le texte du nom de clé, donc le compte peut être supérieur au « nombre de formes ».

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | requis | l'objet à transformer en pointillés (pas limité aux lignes droites ; les cercles, rectangles et courbes fonctionnent aussi) |
| `num_dashes` | `int` | `15` | nombre de segments de tiret ; l'exemple compare 10 / 40 |
| `dashed_ratio` | `float` | `0.5` | fraction occupée par la partie continue ; `0.1` la transforme en ligne pointillée |
| `dash_offset` | `float` | `0` | décalage de départ (où commencent les tirets sur le chemin) |
| `color` | `ManimColor` | `WHITE` | couleur |
| `equal_lengths` | `bool` | `True` | si les segments ont une longueur égale ; `False` découpe selon la proportion de longueur d'arc (les segments plus longs deviennent plus longs) |

#### Exemple : `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / une autre forme

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— num_dashes : le nombre de segments de tiret (10 contre 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # les paramètres "vmobject / num_dashes"
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio : la fraction continue (0.5 contre 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # le paramètre "dashed_ratio"
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset : le décalage de départ (où commencent les tirets sur le chemin) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # le paramètre "dash_offset", 0 par défaut
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False : les segments sont inégaux (les plus longs suivent toujours la proportion de longueur d'arc) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # le paramètre "equal_lengths"
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— pas limité aux cercles : tout objet vectoriel peut être mis en pointillés ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : VectorizedPoint —— l'ancre invisible ====================
```

« Ce que fait ce code » : le même arc est utilisé pour illustrer plusieurs comparaisons de paramètres à la suite.

- `num_dashes` vaut 10 et 40, pour montrer le nombre de segments de tiret.
- `dashed_ratio` vaut 0.5 et 0.1, et cette dernière valeur donne une ligne pointillée.
- `dash_offset` vaut 0 et 0.5, ce qui décale l'ensemble des tirets le long du chemin.
- `equal_lengths=False` découpe selon la proportion de longueur d'arc, donc les segments plus longs deviennent plus longs.
- Enfin, un rectangle est aussi mis en pointillés, ce qui prouve que cela ne dépend pas du type de forme.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> Remarque : `dashed_ratio` est « la fraction d'un segment qui est continue », donc `num_dashes=20, dashed_ratio=0.5` paraît plus dense. `equal_lengths=False` ne montre aucune différence sur un objet dont les longueurs d'arc sont égales, comme un cercle, et ne devient visible que sur une ellipse ou un chemin courbe.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | la position du point |
| `color` | `ManimColor` | `BLACK` | couleur (noire par défaut, donc presque invisible) |
| `fill_opacity` | `float` | `0` | opacité de remplissage ; l'exemple donne `1.0` pour en faire un petit point visible |
| `stroke_width` | `float` | `0` | largeur de contour ; l'exemple donne `0` (remplissage seul) |
| `artificial_width` | `float` | `0.01` | la **largeur déclarée** (elle affecte `p.width` et les calculs d'alignement, pas la taille réellement dessinée) ; l'exemple utilise `0.8` |
| `artificial_height` | `float` | `0.01` | la hauteur déclarée ; l'exemple utilise `0.5` |

Méthodes : `get_location()`, `set_location(new_loc)`. Il est souvent utilisé comme ancre de positionnement ou référence d'alignement.

#### Exemple : invisible par défaut / gonfler la taille déclarée / devenir un point visible / le déplacer comme ancre

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut : complètement invisible, mais il occupe une très petite « taille déclarée » ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # le paramètre "location"
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height : gonfler la « taille déclarée » ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # les paramètres "artificial_width / artificial_height"
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width : il peut aussi être dessiné comme un petit point visible ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # les paramètres "color / fill_opacity / stroke_width"
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location : le déplacer comme ancre ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # la méthode "set_location(new_loc)"
        win.play(FadeIn(target), run_time=0.9)

        # —— utiliser l'ancre pour positionner un autre objet : déplacer la boîte là où elle se trouve maintenant ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # la méthode "get_location()"
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : CurvesAsSubmobjects —— découpage en segments ============
```

« Ce que fait ce code » :

- Le premier point utilise les paramètres par défaut et rien n'apparaît à l'écran, mais la boîte grise dessinée à partir de ses `p.width`/`p.height` marque sa « taille déclarée » (0.01×0.01).
- Le deuxième point gonfle `artificial_width`/`artificial_height` à 0.8×0.5 et la boîte grise est nettement plus grande — ce qui montre que ces deux paramètres ne changent que la **taille déclarée**, pas le rendu visuel.
- Ce n'est que lorsque le troisième point active `color=RED, fill_opacity=1` qu'il est dessiné comme un petit point visible.
- Enfin, `p.set_location(...)` déplace le premier point en bas à gauche, et `box.animate.move_to(p.get_location())` fait suivre la boîte grise, ce qui illustre « ancre + positionnement par `get_location()` ».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> Remarque : par défaut, il est à la fois invisible et seulement de taille 0.01, donc lorsque vous l'ajoutez à un `VGroup` et que vous faites `arrange`, ne vous attendez pas à ce qu'il crée de l'espacement — pour obtenir de l'espacement, augmentez `artificial_width/height`.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | requis | l'objet à découper ; le nombre de submobjects résultants = son nombre de segments de sous-courbe (l'exemple affiche le nombre de segments) |

Découpe chaque segment de sous-courbe d'un objet à chemin composé en un submobject distinct, ce qui est pratique pour un traitement segment par segment (animation segment par segment, coloration segment par segment).

#### Exemple : découper un cercle + colorer segment par segment + déplacer segment par segment + coloration segment par segment sur une `Star`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— un cercle est constitué de plusieurs segments de courbe de Bézier : une fois découpé, vous pouvez les compter un par un ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # le paramètre "vmobject"
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— coloration segment par segment : chaque segment est un submobject distinct ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— animation segment par segment : écarter légèrement chaque segment, ce qui prouve qu'ils sont indépendants ——

        # —— découper un objet plus complexe : les lignes droites multi-segments d'une `Star` peuvent aussi être colorées segment par segment ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # le paramètre "vmobject"
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— dégradé sur les segments découpés : la coloration segment par segment est plus pratique ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

« Ce que fait ce code » :

- Un cercle est passé à `CurvesAsSubmobjects` et la légende affiche le nombre de segments (les 8 segments de courbe de Bézier d'un cercle).
- Ensuite, `cs[i].set_color(...)` colore chaque segment différemment et `cs[i].shift(...)` écarte légèrement chacun, ce qui prouve qu'ils sont indépendants.
- Le second groupe découpe une `Star` (10 segments droits), la légende affiche le nombre de segments de la même manière, et enfin les segments découpés reçoivent un dégradé sur tout le groupe.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> Remarque : les submobjects découpés **sont toujours les segments de courbe d'origine** (simplement comme des objets séparés), donc les `shift`er tous ensemble les fait se disloquer — ce qui est aussi son utilisation la plus courante (pour « des segments qui s'envolent / une mise en évidence segment par segment »).

---

Voir aussi : [Formes de base](01-Formes-de-base-1-arcs-cercles-et-points.md) · [Polygones et étoiles](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)