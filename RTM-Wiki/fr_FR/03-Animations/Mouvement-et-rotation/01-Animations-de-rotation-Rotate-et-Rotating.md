# Animations de rotation : Rotate et Rotating

La section « 7.1 Rotation » du manuel comporte deux classes : `Rotate` fait tourner un objet de `angle` **en une seule fois** (la version native RTM effectue une vraie rotation image par image lorsqu'un pivot explicite ou un axe non-z est fourni) ; `Rotating` est une rotation continue qui « tourne réellement image par image ».

Les deux classes sont vérifiées comme rendables (`Rotate`/`Rotating` passent par l'implémentation native RTM), et les trois exemples disposent chacun de leur propre clip.

## Paramètres

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

Hérite de `Rotate(Animation)` (implémentation native RTM, `real_time_manim/animations/rotate.py` ; **n'est pas** une sous-classe de `Transform`). Elle fait tourner l'objet de `angle` radians **en une seule fois** (par défaut `PI`).

RTM utilise la **cuisson image par image** — lorsqu'un `about_point`/`about_edge` explicite (ou un axe non-z) est fourni, chaque image applique une vraie rotation de l'ensemble de points / une orbite autour du pivot, et l'état final coïncide point par point avec CE ; lorsqu'elle ne tourne qu'autour du centre propre de l'objet avec l'axe parallèle à z, elle se rabat sur le canal de dessin scalaire du moteur de rendu (le moins coûteux).

Lorsque `about_point` n'est pas fourni, le centre de l'objet est utilisé ; `about_edge` permet à un bord de la boîte englobante de servir de centre de rotation (par exemple `about_edge=UP`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet en cours de rotation |
| `angle` | `float` | `PI` | angle de rotation (radians). **accepte** des valeurs en radians telles que `PI`, `2*PI/3`, `90 * DEGREES` |
| `axis` | `Vector3DLike` | `OUT` | axe de rotation (en 2D, il s'agit de l'axe z). Déjà câblé (terminé le 2026-10-16, test `tests/test_gap_transform_motion.py`) : avec l'axe parallèle à ±z, elle utilise le canal de dessin scalaire et inverse l'angle selon le signe de l'axe (`axis=IN` tourne dans l'autre sens, ce qui auparavant ne faisait absolument rien) ; les autres axes passent par une rotation 3D de Rodrigues image par image (en 2D cela se manifeste comme une compression en perspective, en 3D comme une rotation complète). **Note d'usage** : `axis` est fondamentalement un paramètre 3D, donc le modifier en 2D n'a généralement aucun effet visible (parallèle à z, cela équivaut à un miroir/inversement) |
| `about_point` | `Point3DLike \| None` | `None` | centre de rotation ; `None` utilise `mobject.get_center()` ; **accepte** un point de coordonnées |
| `about_edge` | `Vector3DLike \| None` | `None` | lorsque `about_point` vaut `None`, un bord de la boîte englobante peut remplacer le centre (par exemple `UP`). Déjà câblé (terminé le 2026-10-16) : priorité `about_point` > `about_edge` (prend `get_critical_point(about_edge)`) > si aucun n'est fourni, le centre propre par défaut est conservé |
| `**kwargs` | `Any` | — | paramètres communs d'`Animation` (`run_time`, `rate_func`…). Le `Rotate` natif RTM n'est pas une sous-classe de `Transform`, donc les deux kwargs `path_arc`/`path_func` sont toujours absorbés sans effet sur `Rotate` — un chemin en arc nécessite de passer par `Transform` (voir [Transform Core](../Transformations/01-Cœur-de-transformation-transformer-A-en-B.md)) |

> **Retourne** : `Animation` (à passer à `play` pour la jouer).

#### Exemple : rotation de 120° autour d'un point fixe orange

Le point orange est le centre de rotation ; le carré bleu orbite autour de lui de 120° ; `rate_func=smooth` adoucit l'entrée et la sortie.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # centre de rotation
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # carré bleu
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # fait apparaître l'étiquette et les formes en fondu
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # paramètre "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # paramètre "run_time / rate_func"
        win.play(Wait(1.6))   # maintient pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le `Rotate` natif RTM, lorsqu'on lui donne un `about_point` explicite, **effectue une vraie rotation image par image** — chaque point du carré bleu orbite autour du point orange de 120° ; ce n'est que lorsque `about_point` n'est pas fourni qu'il se rabat sur une rotation autour du centre propre de l'objet.

Le virage de 120° dure 1,6 seconde, et `rate_func=smooth` adoucit l'entrée et la sortie.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> Remarque :
>
> - `Rotate` tourne vers un **état final interpolé** ; mais la version native RTM, lorsqu'on lui donne un `about_point`/`about_edge` explicite (comme dans l'exemple), **effectue la vraie rotation/orbite image par image**, si bien que l'état final coïncide point par point avec CE. Ce n'est que lorsqu'elle tourne autour de son propre centre avec l'axe parallèle à z qu'elle utilise le canal scalaire du moteur de rendu.
> - `axis`/`about_edge` sont déjà câblés côté RTM (indiqué dans le tableau des paramètres, test `tests/test_gap_transform_motion.py`). En 2D, `axis` n'a d'effet visible que lorsqu'il est parallèle à ±z (`axis=IN` tourne dans l'autre sens) ; pour une rotation continue qui « tourne réellement à chaque image », voir les deux exemples `Rotating` ci-dessous.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

Hérite de `Rotating(Animation)` (**pas** une sous-classe de `Rotate`, ni de `Transform`), depuis `real_time_manim/animations/rotating.py`. Il s'agit d'une animation de **rotation continue** : à chaque image elle réinitialise l'objet à son état de départ, puis le fait tourner de `rate_func(alpha)*angle` (avec un `about_point`/`about_edge` explicite ou un axe non-z, elle effectue une vraie rotation 3D / centrée sur le pivot image par image).

Ainsi elle « tourne réellement » et ne se déforme pas par interpolation. Par défaut, elle effectue un tour complet en 5 secondes à vitesse constante, ce qui convient aux engrenages, aux aiguilles d'horloge et aux objets 3D.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet en cours de rotation |
| `angle` | `float` | `TAU` | angle de rotation total (radians). **accepte** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | la valeur par défaut de la signature native RTM est **`None`** (sémantiquement équivalent à `OUT` : `_is_3d_axis()` traite `None` comme un axe non-3D, et `interpolate` le gère comme `OUT`) ; **la signature ManimCE indique `OUT` par défaut** — les deux se comportent identiquement, seule l'orthographe du défaut diffère. **accepte** `OUT` (sens direct) et `IN` (rotation inverse dans une image 2D) |
| `about_point` | `Point3DLike \| None` | `None` | centre de rotation ; `None` utilise le centre de l'objet. Fournir une valeur explicite effectue une vraie orbite image par image |
| `about_edge` | `Vector3DLike \| None` | `None` | lorsque `about_point` vaut `None`, un bord de la boîte englobante sert de pivot (par exemple `UP` = le bord supérieur comme charnière) |
| `run_time` | `float` | `5` | durée totale (secondes) |
| `rate_func` | `Callable` | `linear` | fonction de progression. **accepte** `linear` (vitesse constante), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | paramètres communs d'`Animation`. N'étant pas une sous-classe de `Transform`, `path_arc`/`path_func` sont absorbés sans effet |

> **Retourne** : `Animation` (à passer à `play` pour la jouer).

#### Exemple : axis=IN inverse la rotation dans une image 2D

Une flèche dorée tourne continuellement de 180° avec `Rotating`, et `axis=IN` inverse le sens de rotation dans l'image 2D.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # flèche dorée
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # fait apparaître l'étiquette et la flèche en fondu
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # paramètre "angle / axis=IN" (rotation inverse dans l'image 2D)
                          run_time=2.3, rate_func=linear))       # paramètre "run_time / rate_func"
        win.play(Wait(1.6))   # maintient pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `Rotating` réinitialise l'objet à son état de départ à chaque image, puis le fait tourner de `rate_func(alpha)*angle`, si bien qu'elle « tourne réellement » et ne se déforme pas par interpolation ; `linear` correspond à une vitesse constante. Avec le même `angle=180*DEGREES`, passer `axis` de la valeur par défaut `OUT` à `IN` inverse le sens de rotation dans l'image 2D.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### Exemple : about_edge bascule de 90° avec le bord supérieur comme charnière

Un triangle bleu-vert bascule de 90° autour de son bord supérieur comme charnière.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # triangle bleu-vert
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # fait apparaître l'étiquette et le triangle en fondu
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # paramètre "about_edge=UP" (le bord supérieur comme charnière)
                          run_time=2.5, rate_func=rush_into))       # paramètre "run_time / rate_func"
        win.play(Wait(1.6))   # maintient pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `about_edge=UP`, `about_point` n'étant pas fourni, utilise le bord supérieur de la boîte englobante comme pivot — le triangle bascule comme une charnière suspendue à son bord supérieur ; `rate_func=rush_into` est lent d'abord puis rapide, se terminant net.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

Non démontré : les `axis` / `about_edge` de `Rotate` — déjà câblés (terminé le 2026-10-16, le test `tests/test_gap_transform_motion.py` couvre la rotation inverse `axis=IN`, la priorité du pivot `about_edge` et le chemin 3D de Rodrigues non-z), mais cette page n'a pas encore de clip dédié. Les paramètres homonymes de `Rotating` sont démontrés par les deux exemples ci-dessus.

---

Voir aussi : [Along Path and Homotopy](02-Se-déplacer-le-long-d-un-chemin-et-homotopie-MoveAlongPath-Homotopy.md) · [Wait, Rate and Speed](../Attente-et-cadence/01-Attente-cadence-et-vitesse-Wait-ChangeSpeed-Animation.md) · [Scaling, Rotation and Stretching (Mobject methods)](../../02-Mobject/04-Mise-à-l-échelle-rotation-et-étirement.md)