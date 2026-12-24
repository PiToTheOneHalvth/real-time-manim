# Create et la famille de dessin : Create / Write / DrawBorderThenFill / ShowPartial

Cette section couvre les classes classées sous « dessiner contour par contour » : elles tracent toutes le chemin vectoriel et font apparaître un objet à partir de rien.

- `Create` : l'animation de dessin la plus standard.
- `Write` : l'animation d'entrée la plus couramment utilisée.
- `DrawBorderThenFill` : adaptée aux formes qui ont un remplissage.
- `ShowPartial` : leur classe de base abstraite commune.

## Paramètres

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

Hérite de `Create(Animation)` (implémentation propre à RTM, `real_time_manim/animations/create.py` ; **pas** une sous-classe de `ShowPartial`). Elle dessine progressivement **du début à la fin** le long du chemin vectoriel — l'animation de « dessin » la plus standard. La version RTM ne fait **aucune vérification de type** ; le `lag_ratio=1.0` par défaut fait se terminer plusieurs sous-contours **l'un après l'autre**.

> **Mise à jour du 2026-10-17 · import** : la signature de cette page décrit le `Create` **propre à RTM**, qui doit être importé avec `from real_time_manim.vulkan_bind import Create` (ou `real_time_manim.animations`).
>
> Le code de l'exemple importe depuis le **niveau supérieur** de `real_time_manim`, il obtient donc la **version intégrée de ManimCE 0.21** :
>
> - `Create(ShowPartial)`
> - `introducer` est fixé à `True`
> - les objets non vectoriels lèvent `TypeError`
>
> Les deux versions partagent le même nom, les mêmes paramètres et le même usage ; les exemples ne dépendent pas de cette différence.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(requis) | l'objet à dessiner. **accepte** tout `VMobject` : `Square`/`Circle`/`Text`/`MathTex`/`Arrow`… ; la version propre à RTM ne fait aucune vérification de type, donc un simple `Mobject` se construit aussi (l'image avance toujours contour par contour) |
| `run_time` | `float` | `1.0` | secondes nécessaires pour terminer le dessin ; **accepte** tout nombre positif |
| `lag_ratio` | `float` | `1.0` | ratio de décalage des sous-contours ; **accepte** `0`~`1`, `1.0` = dessiner l'un après l'autre, `0` = tous les contours grandissent en même temps |
| `introducer` | `bool` | `False` | ajoute l'objet à la scène avant la lecture. Le `Create` propre à RTM **ne fixe pas** ce paramètre (il passe par la valeur par défaut `False` d'`Animation` ; passer explicitement `True` prend effet). L'exemple passe explicitement `True`, donc les deux versions sont équivalentes |
| rest | — | — | hérite de `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` d'`Animation` (voir [Cycle de vie et paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md)) |

> **Retourne** : une instance de `Create`.

#### Exemple : tous les paramètres communs, lettres dessinées l'une après l'autre par lag_ratio

Un seul Text reçoit l'ensemble des paramètres communs d'`Animation` : `lag_ratio=0.3` fait que les lettres apparaissent en décalé l'une après l'autre, et les autres sont nommés un par un.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature "Create" sur deux lignes
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # les lettres dessinées contour par contour
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(
            Create(obj1,                               # paramètre "mobject"
                   lag_ratio=0.3,                      # paramètre "lag_ratio" : les lettres sont dessinées l'une après l'autre
                   introducer=True,                    # paramètre "introducer"
                   run_time=2.1,                       # paramètre "run_time"
                   rate_func=smooth,                   # paramètre "rate_func"
                   remover=False,                      # paramètre "remover" : conservé après le dessin
                   name="Create(Text)",                # paramètre "name"
                   suspend_mobject_updating=True,      # paramètre "suspend_mobject_updating"
                   reverse_rate_function=False,        # paramètre "reverse_rate_function"
                   use_override=True),                 # paramètre "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il passe l'ensemble des paramètres communs d'`Animation` à `Create` d'un seul coup ; observez particulièrement `lag_ratio=0.3`.

- `lag_ratio=0.3` : chaque lettre du Text est dessinée avec un décalage de 30 % à tour de rôle (la valeur par défaut `1.0` correspond à l'une après l'autre, et `0` fait grandir tous les contours en même temps).
- `rate_func=smooth` : la fin est adoucie.
- `remover=False` : les lettres restent à l'écran après avoir été dessinées.
- `introducer=True` : l'objet n'a pas besoin d'être ajouté manuellement à la scène avant la lecture.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

Hérite de `Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`. Elle simule « l'écriture manuscrite / le dessin à la main » : elle trace d'abord le contour, puis remplit, en apparaissant contour par contour — l'animation d'entrée la plus couramment utilisée ; `Text`, `Tex`, `MathTex` et tout `VMobject` fonctionnent.

Le taux par défaut est `linear`. `run_time` et `lag_ratio` valent tous deux `None` par défaut et sont choisis automatiquement selon la complexité de l'objet (`run_time=1` quand `length < 15`, sinon `2` ; `lag_ratio = min(4/length, 0.2)`) ; passez-les explicitement et vos valeurs l'emportent. `reverse=True` la transforme en « écriture à l'envers » et définit automatiquement `remover=True`, `introducer=False`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(requis) | l'objet à écrire |
| `rate_func` | `Callable` | `linear` | **déconseillé de modifier** : la vitesse constante est ce qui correspond à l'intuition de l'écriture manuscrite |
| `reverse` | `bool` | `False` | `True` écrit dans l'ordre inverse et passe par défaut à `remover=True` (supprimé une fois écrit) |
| `run_time` | `float \| None` | `None` | **accepte** tout nombre positif ; s'il n'est pas passé, il est choisi à partir de la longueur comme `1` ou `2` |
| `lag_ratio` | `float \| None` | `None` | **accepte** `0`~`1` ; s'il n'est pas passé, il vaut `min(4/max(1,length), 0.2)` |
| rest | — | — | paramètres communs d'`Animation` + `stroke_width=2`/`stroke_color=None` de `DrawBorderThenFill` |

> **Retourne** : une instance de `Write`.

#### Exemple : écriture manuscrite linéaire à vitesse constante écrasant les run_time / lag_ratio automatiques

« Hello Manim » est écrit avec `Write`, avec `run_time=1.5` / `lag_ratio=0.2` qui écrasent la valeur par défaut basée sur la longueur.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature "Write" sur deux lignes
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # le texte en cours d'écriture
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(
            Write(obj2,                                # paramètre "vmobject"
                  rate_func=linear,                    # paramètre "rate_func" : écriture manuscrite à vitesse constante
                  reverse=False,                       # paramètre "reverse" : écrire dans l'ordre direct
                  run_time=2.4,                        # paramètre "run_time" : écrase la valeur automatique
                  lag_ratio=0.2,                       # paramètre "lag_ratio" : écrase la valeur automatique
                  stroke_width=2,                      # paramètre "stroke_width"
                  stroke_color=None),                  # paramètre "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` trace d'abord le contour, puis remplit, en écrivant « Hello Manim » contour par contour. Seule la vitesse constante de `linear` ressemble à une écriture manuscrite ; passer explicitement `run_time` / `lag_ratio` écrase la logique par défaut basée sur la longueur (voir la remarque).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> Remarque : lorsque `run_time` / `lag_ratio` ne sont pas passés, `Write` les choisit à partir du nombre de lettres (`length<15` → `run_time=1`, sinon `2` ; `lag_ratio=min(4/max(1,length), 0.2)`) — passez-les explicitement pour contrôler précisément ; l'exemple fait exactement cela.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

Hérite de `DrawBorderThenFill(Animation)` (implémentation propre à RTM). C'est une **animation en deux étapes qui dessine d'abord le contour, puis montre le remplissage**, et elle est aussi le parent direct de `Write` ; mais elle n'a pas de logique automatique de `lag_ratio` et ne subdivise pas contour par contour, elle convient donc pour faire apparaître d'un seul bloc une « forme avec un remplissage ». La version propre à RTM ne fait **aucune vérification de type**.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(requis) | l'objet vectoriel animé ; la version propre à RTM ne fait aucune vérification de type |
| `run_time` | `float` | `2` | durée totale (partagée par les deux étapes). **accepte** tout nombre positif |
| `rate_func` | `Callable` | `double_smooth` | chacune des deux étapes reçoit une passe de lissage, ce qui donne la sensation « pause, puis remplissage » ; **déconseillé de modifier** |
| `stroke_width` | `float` | `2` | épaisseur du contour dans la première étape. **accepte** tout nombre positif |
| `stroke_color` | `str \| None` | `None` | couleur du contour ; quand `None`, elle prend la couleur de contour de l'objet (ou sa couleur de remplissage s'il n'y a pas de contour) |
| `introducer` | `bool` | `True` | ajoute à la scène avant la lecture (la version propre à RTM en fait un paramètre explicite, par défaut `True`, et `False` peut être passé) |
| rest | — | — | paramètres communs d'`Animation` |

> **Retourne** : une instance de `DrawBorderThenFill`.

#### Exemple : un contour bleu stroke_width=6 + remplissage saccadé par double_smooth

Un carré plein orange passe par les deux étapes : un contour épais est d'abord tracé avec `stroke_width=6`, `stroke_color=BLUE`, puis il marque une pause avant de se remplir d'orange.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature sur trois lignes
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # le carré orange rempli
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(
            DrawBorderThenFill(                        # paramètre "vmobject"
                obj3,
                run_time=2.9,                          # paramètre "run_time"
                rate_func=double_smooth,               # paramètre "rate_func" : une passe de lissage par étape
                stroke_width=6,                        # paramètre "stroke_width" : un contour plus épais
                stroke_color=BLUE,                     # paramètre "stroke_color" : un contour bleu
                introducer=True),                      # paramètre "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux étapes — `DrawBorderThenFill` trace d'abord le contour du carré avec une ligne bleue de `stroke_width=6` (`stroke_color=BLUE`), `double_smooth` le fait marquer une pause entre les deux étapes, puis le remplissage orange arrive. Contrairement à `Write`, elle ne subdivise pas contour par contour ; tout le contour apparaît d'un seul coup.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (classe de base abstraite, déconseillé de l'utiliser directement)

```python
ShowPartial(mobject, **kwargs)
```

Hérite de `ShowPartial(Animation)` (**c'est une classe ManimCE** : `ShowPartial` ne figure pas dans la liste des exports des 39 animations propres à RTM, elle provient donc du ManimCE intégré importé depuis le niveau supérieur de `real_time_manim`).

C'est une **classe de base abstraite**, et dans CE elle est le parent des animations qui « ne montrent qu'une partie du contour à chaque image » (`Create`, `ShowPassingFlash`). À la construction, elle vérifie si l'objet possède une méthode `pointwise_become_partial` et lève `TypeError` sinon.

L'instancier directement produit `NotImplementedError("Please use Create or ShowPassingFlash")` lors de la lecture, donc **les utilisateurs ne doivent pas l'utiliser directement** ; elle est listée ici uniquement pour expliquer la chaîne d'héritage côté CE.

Les `Create` / `ShowPassingFlash` **propres** à RTM ne sont **pas** ses sous-classes (chacune hérite directement d'`Animation`). Sous RTM, elle peut en fait être jouée en la passant directement : `real_time_manim/compat.py` corrige `_get_bounds`, en effectuant le rendu avec des bornes de style Create.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(requis) | l'objet animé |
| rest | — | — | paramètres communs d'`Animation` (cette classe n'a pas de paramètre supplémentaire) |

> **Retourne** : une instance de `ShowPartial` (**ne la jouez pas directement**, utilisez `Create` / `ShowPassingFlash`).

#### Exemple : la classe de base abstraite jouée directement, un cercle dessiné le long de son chemin

`ShowPartial(obj4, run_time=1.3, introducer=True)` est construit et joué une fois pour voir l'effet « dessiner une partie » qu'elle partage avec `Create` (jouable sous RTM grâce au correctif de compatibilité).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # le cercle dessiné image par image
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        win.play(
            ShowPartial(obj4,                          # paramètre "mobject"
                        run_time=2.1,                  # paramètre "run_time"
                        introducer=True),              # paramètre "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la classe de base abstraite `ShowPartial(obj4, run_time=1.3)` est jouée directement — un cercle vert est dessiné le long de son chemin du point de départ au point d'arrivée, de la même famille que `Create` ; son intérêt est d'être le parent de `Create` / `ShowPassingFlash`, donc le code normal ne doit pas l'utiliser directement.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

Voir aussi : [Cycle de vie et paramètres communs](../Commun/01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) · [Suppression inverse](02-Suppression-inversée-Uncreate-Unwrite-Add.md) · [Révéler des sous-ensembles](03-Révéler-les-sous-objets-un-par-un-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)