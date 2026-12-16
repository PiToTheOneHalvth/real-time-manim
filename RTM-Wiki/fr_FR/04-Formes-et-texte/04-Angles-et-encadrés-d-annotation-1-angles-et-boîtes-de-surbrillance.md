# Angles et encadrés d’annotation (1) : angles et boîtes de surbrillance

`Angle`/`RightAngle` se trouvent dans `line.py`, les classes d’encadrés d’annotation dans `shape_matchers.py`. Chaque exemple modifie une fois chacun des **paramètres remplissables** de la fonction, enchaînés dans une même vidéo pour comparaison.

## Paramètres

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `line1` | `Line` | requis | le premier côté. **Accepte** tout `Line`/`Arrow` (dans l’exemple, les deux côtés partent du même point) |
| `line2` | `Line` | requis | le second côté. Un objet ne peut servir qu’à marquer un seul angle ; pour en marquer deux, passez deux copies |
| `radius` | `float \| None` | `None` | rayon de l’arc de marquage. **Accepte** tout nombre positif ; lorsqu’il est omis, il est déduit des deux côtés (l’exemple utilise 0.45 à 1.5 sur trois cas) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | choisit l’un des quatre quadrants : `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)` ; l’exemple dessine les quatre |
| `other_angle` | `bool` | `False` | dessine l’autre côté (l’angle rentrant). L’exemple donne le grand arc rouge pour `True` |
| `dot` | `bool` | `False` | ajoute un point à l’intérieur de l’arc (pour indiquer la « taille de l’angle ») |
| `dot_radius` | `float \| None` | `None` | rayon du point ; lorsqu’il est omis, il vaut 1/10 du rayon de l’arc |
| `dot_distance` | `float` | `0.55` | position relative du point : 0 au sommet, 1 sur l’arc |
| `dot_color` | `ManimColor` | `WHITE` | couleur du point (l’exemple utilise un point jaune) |
| `elbow` | `bool` | `False` | utilise un coude à angle droit au lieu d’un arc (le moyen le plus simple de dessiner un angle droit) |
| `get_value(degrees=False)` | méthode | — | **ne pas utiliser** : bug amont de ManimCE 0.21 — `Angle` n’a pas d’attribut `angle_value`, donc les deux moteurs plantent. Pour lire l’angle, utilisez la différence des `get_angle()` des deux côtés (c’est exactement ce que fait le dernier bloc de l’exemple) |

#### Exemple : rayon / quatre quadrants / angle rentrant / point / coude à angle droit

Quatre valeurs de `quadrant` sur une ligne, puis `other_angle=True`, la famille `dot`, et `elbow=True` tour à tour, chaque cellule avec une légende de paramètre.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— quatre valeurs de quadrant : le même angle, l'arc de marquage dessiné dans un quadrant différent ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # le paramètre "quadrant"
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # le paramètre "line1"
            l2 = Line(ORIGIN, LEFT * 0.9 + UP * 1.3)   # the "line2" parameter
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # les paramètres "radius / quadrant"
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.9, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=1.0)   # dessiner les angles un par un + légendes de quadrant

        # —— other_angle (l'angle rentrant) + la famille dot : ajouter un point dans l'arc et changer son rayon/position/couleur ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # le paramètre "other_angle=True"
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.9, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # angle rentrant + légende

        l1b = Line(ORIGIN, RIGHT * 1.6)   # une autre copie du second côté (un objet ne peut marquer qu'un seul angle)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # les paramètres "dot / dot_radius / dot_distance / dot_color"
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.9, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # avec un point + légende

        # —— elbow=True : utiliser un coude à angle droit au lieu d'un arc ; get_value() lit la valeur de l'angle ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # le paramètre "elbow=True"
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() est cassé en amont dans ManimCE 0.21 (Angle n'a pas d'attribut angle_value,
        # les deux moteurs plantent), donc ici nous lisons la même valeur à partir de la différence des angles de direction des deux côtés
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # la différence des deux angles de direction = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=1.2)   # coude + lecture de l'angle
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : Angle.from_three_points —— un angle à partir de trois points ======
```

Ce que fait ce code : la première ligne est quatre groupes avec les mêmes deux côtés, en changeant seulement `quadrant`, donc les arcs de marquage des quatre quadrants apparaissent l’un après l’autre — un coup d’œil montre que ce paramètre choisit « de quel côté l’arc est dessiné ». Ensuite :

- `other_angle=True` dessine l’angle rentrant rouge de l’autre côté ;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` placent un point dans l’arc dont la position, la taille et la couleur sont toutes réglables ;
- enfin, `elbow=True` remplace l’arc par un coude à angle droit et affiche `90.0` à partir de la différence des angles de direction des deux côtés sur la légende (`get_value()` lui-même est cassé en amont, voir le tableau des paramètres).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> Remarque : lorsque `radius` est omis, il est déduit des deux côtés ; avec des côtés très courts, l’arc de marquage colle au sommet, donc passez-le explicitement si vous voulez une taille fixe ; `quadrant` et `other_angle` sont deux choses différentes — le premier choisit le quadrant, le second choisit « le côté de l’angle supplémentaire », et les utiliser ensemble couvre toutes les façons de dessiner les quatre directions.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | requis | point extrémité du premier côté (pas le sommet) |
| `B` | `Point3DLike` | requis | le **sommet** : l’angle est marqué en B, et les deux côtés sont B→A et B→C |
| `C` | `Point3DLike` | requis | point extrémité du second côté |
| `**kwargs` | — | — | les paramètres restants sont les mêmes que pour `Angle` (l’exemple donne `radius=0.7, color=GOLD`) |

#### Exemple : marquer un angle à partir de trois points

Trois points blancs placent A/B/C à l’écran et l’angle est marqué au point central B — vous n’avez pas besoin de dessiner une `Line` d’abord.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # le paramètre "A" : point de départ
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # le paramètre "B" : sommet
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # le paramètre "C" : point d'extrémité
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # marquer les trois sommets avec de petits points
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # un angle à partir de trois points (B est le sommet)
        names = VGroup(
            Text("A", font_size=24, color=WHITE).next_to(dots[0], DOWN, buff=0.2),
            Text("B", font_size=24, color=GOLD).next_to(dots[1], DOWN, buff=0.2),
            Text("C", font_size=24, color=WHITE).next_to(dots[2], UP, buff=0.2),
        )   #label A / B / C: B is the vertex
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), FadeIn(names), run_time=0.9)   # show the dots first
        win.play(Create(ang), FadeIn(cap), run_time=1.3)   # puis dessiner l'angle
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : RightAngle —— longueur et couleur du marquage d'angle droit =====
```

Ce que fait ce code : `a`/`b`/`c` sont trois coordonnées écran ; d’abord `FadeIn(dots)` dessine les trois points (pour vérifier les positions), puis `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — notez que **l’angle est marqué au point central B**, les deux côtés étant B→A et B→C. `**kwargs` est exactement le même que pour `Angle`, donc le rayon, la couleur, `dot` et autres fonctionnent toujours.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> Remarque : l’ordre des trois points est A (un point d’un côté) → B (le sommet) → C (un point de l’autre côté), donc placez le sommet au milieu ; inversez l’ordre et l’angle est marqué à un autre point, ce que l’image montre immédiatement.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `line1` | `Line` | requis | le premier côté |
| `line2` | `Line` | requis | le second côté |
| `length` | `float \| None` | `None` | côté du petit carré d’angle. **Accepte** tout nombre positif ; lorsqu’il est omis, il est déduit des deux côtés (l’exemple utilise 0.25 / 0.6 / omis) |
| `**kwargs` | — | — | paramètres courants comme la couleur (l’exemple utilise rouge/vert/bleu) |

#### Exemple : un petit carré d’angle de 0.25 / 0.6 / par défaut

Trois angles droits identiques en changeant seulement `length` et la couleur : `0.25`, `0.6`, et sans le passer (automatique).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— length donné explicitement à 0.25 / 0.6, avec des couleurs différentes ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # le paramètre "length=0.25"
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=1.0)   # petit marquage d'angle droit + légende

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # le paramètre "length=0.6"
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=1.0)   # grand marquage d'angle droit + légende

        # —— length omis : déduit des deux côtés ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # ne pas passer length (None par défaut)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=1.0)   # longueur automatique + légende
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : SurroundingRectangle —— couleur / buff / rayon d'angle ======
```

Ce que fait ce code : trois angles droits côte à côte ; `length` passe de 0.25 à 0.6 puis omis, et le petit carré d’angle grandit avec le paramètre et prend finalement une taille déduite des deux côtés ; les couleurs sont rouge/vert/bleu, pour confirmer que `**kwargs` fonctionne aussi comme d’habitude. C’est un raccourci pour `Angle(..., elbow=True)`, et dessiner un angle droit ainsi demande moins de travail que d’ajuster à la main le rayon de l’arc.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> Remarque : `length` est la **longueur de côté** des deux petits bords du carré d’angle (pas un rayon) ; trop grande, elle dépasse la longueur des deux côtés eux-mêmes, et l’on dirait alors qu’elle « enveloppe » l’angle ; lorsque les deux côtés sont particulièrement courts, passez une valeur explicite plus petite.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | requis | les objets à encadrer ; **accepte** n’importe quel nombre ; avec plusieurs objets, il prend la **boîte englobante globale** (l’exemple en donne un et deux une fois chacun) |
| `color` | `ManimColor` | `PURE_YELLOW` | couleur du cadre (l’exemple utilise rouge/bleu-vert une fois chacun) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | distance à l’objet ; vous pouvez aussi passer une paire `(horizontal, vertical)` |
| `corner_radius` | `float` | `0.0` | rayon des coins ; 0 signifie coins vifs |

#### Exemple : un objet unique / un grand buff avec coins arrondis / deux objets

De gauche à droite : le cadre par défaut, `buff=0.45` plus coins arrondis, et « encadrer deux objets ensemble » (la boîte englobante globale).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— un seul objet : jaune vif par défaut, buff 0.1, pas de coins arrondis ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # le paramètre "*mobjects" avec un seul objet
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)   # dessiner d'abord l'objet encadré
        win.play(Create(f1), FadeIn(cap), run_time=1.0)   # puis ajouter le cadre par défaut + légende

        # —— un buff plus grand + coins arrondis + une autre couleur ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # les paramètres "color / buff / corner_radius"
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(f2), FadeIn(cap2), run_time=1.0)   # un cadre large et arrondi + légende

        # —— plusieurs objets : prendre la boîte englobante globale ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # le paramètre "*mobjects" avec deux objets : la boîte englobante globale
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.9)
        win.play(Create(f3), FadeIn(cap3), run_time=1.0)   # boîte englobante globale + légende
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : BackgroundRectangle —— arrière-plan / contour / opacité / buff ===
```

Ce que fait ce code : trois cadres apparaissent tour à tour.

- Le premier ne passe rien et obtient le jaune vif par défaut, buff 0.1, coins vifs.
- Le second monte `buff` à 0.45, règle `corner_radius` à 0.25 et passe au rouge, donc le cadre est nettement plus éloigné de l’objet et a des coins arrondis.
- Le troisième passe deux objets à la fois (un triangle + un point) et le cadre englobe les deux — quel que soit le nombre d’objets que `*mobjects` collecte, c’est la boîte englobante globale qu’il utilise.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> Remarque : `buff` peut aussi être une paire `(horizontal, vertical)` pour régler les deux directions séparément ; le cadre ne dessine qu’un contour (pas de remplissage), donc le superposer à un objet ne bloque pas le contenu — si vous voulez vraiment bloquer, associez-le à `z_index` ou passez à `BackgroundRectangle`.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | requis | les objets à mettre en arrière-plan ; plusieurs sont autorisés (mis en arrière-plan comme une seule boîte englobante) |
| `color` | `ManimColor \| None` | `None` (traité comme noir) | couleur d’arrière-plan ; lorsqu’elle est omise, c’est un arrière-plan noir, utile pour améliorer la lisibilité sur une image sombre |
| `stroke_width` | `float` | `0` | largeur du contour du bloc d’arrière-plan ; 0 signifie pas de contour |
| `stroke_opacity` | `float` | `0` | opacité du contour |
| `fill_opacity` | `float` | `0.75` | opacité du remplissage ; 0.75 = 25 % de l’arrière-plan transparaît |
| `buff` | `float \| tuple[float, float]` | `0` | de combien il est plus grand que l’objet |

#### Exemple : l’arrière-plan noir par défaut / un teinté avec contour / un buff plus grand

Trois arrière-plans : celui par défaut (75 % noir), un violet avec un contour semi-transparent, et un bleu-vert avec un `buff` plus grand, un anneau plus grand que le texte.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— par défaut : un arrière-plan noir opaque à 75 % sous un texte blanc ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # valeurs de paramètres par défaut : color=None (traité comme noir), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.9)   # poser d'abord l'arrière-plan
        win.play(FadeIn(t1), run_time=0.9)   # puis ajouter le texte

        # —— changer la couleur + ajouter un contour + régler l'opacité ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # les paramètres "color / stroke_width / stroke_opacity / fill_opacity"
        win.play(FadeIn(b2), run_time=0.9)
        win.play(FadeIn(t2), run_time=0.9)

        # —— un buff plus grand : l'arrière-plan est un anneau plus grand que le texte ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # le paramètre "buff=0.35"
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.9)
        win.play(FadeIn(t3), run_time=0.9)   # l'arrière-plan est un anneau plus grand que le texte
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 6 : Cross / Underline —— deux façons de marquer une négation ====================
```

Ce que fait ce code : chaque bloc est « d’abord `FadeIn` le bloc d’arrière-plan, puis `FadeIn` le texte », et cet ordre est l’ordre d’empilement.

- Le premier ne passe rien : un arrière-plan noir opaque à 75 % (pas forcément visible sur une image sombre, mais évident dès que vous passez à une couleur plus claire ou ajoutez un contour).
- Le second passe au violet, ajoute un contour de 4 px et baisse le remplissage à 0.5.
- Le troisième règle `buff` à 0.35, donc le bloc d’arrière-plan est un anneau plus grand que le texte de tous les côtés.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> Remarque : l’arrière-plan est un **mobject indépendant**, donc pour couvrir quelque chose déjà présent dans la scène, vous devez le faire trier plus tard (ordre d’`add` ou `z_index`) ; le `color=None` par défaut est traité comme noir et est presque invisible sur un fond purement noir — ce qui est exactement son usage « améliorer la lisibilité » sur une image sombre.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | l’objet à barrer : la position et la taille de la croix le suivent ; lorsqu’il est omis, vous obtenez une croix de taille par défaut |
| `Cross.stroke_color` | `ManimColor` | `RED` | couleur de la croix |
| `Cross.stroke_width` | `float` | `6.0` | largeur du contour |
| `Cross.scale_factor` | `float` | `1.0` | échelle relative à l’objet barré |
| `Underline.mobject` | `Mobject` | requis | l’objet à souligner : la longueur de la ligne égale automatiquement sa largeur |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | distance verticale à l’objet |

#### Exemple : couleur / largeur / échelle de la croix + deux buffs de soulignement

Deux croix à gauche (par défaut vs une jaune épaisse mise à l’échelle 1.4x), deux soulignements à droite (collé au texte vs éloigné de lui).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Cross : la position et la taille sont décidées par l'objet barré ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # le paramètre "mobject=sq" : la croix se place sur le carré et sa taille suit le carré
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.9)
        win.play(Create(x1), FadeIn(cap1), run_time=1.0)

        # —— une autre couleur / largeur / échelle ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # les paramètres "stroke_color / stroke_width / scale_factor"
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.9)
        win.play(Create(x2), FadeIn(cap2), run_time=1.0)

        # —— Underline : donner seulement la largeur et le buff (la longueur suit la largeur de l'objet) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # le paramètre "buff=0.08"
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.9)
        win.play(Create(u1), FadeIn(cap3), run_time=1.0)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # le paramètre "buff=0.5" : plus éloigné du texte
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.9)
        win.play(Create(u2), FadeIn(cap4), run_time=1.0)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la croix de `Cross(sq)` remplit automatiquement le carré ; la seconde croix passe au jaune avec une largeur de contour 14 et `scale_factor=1.4`, nettement plus grande et plus épaisse que le cercle. `Underline` ne prend que l’objet et `buff` — la longueur de la ligne égale toujours la largeur de l’objet, donc `buff=0.08` colle au texte et `buff=0.5` s’en éloigne ; côte à côte, les deux rendent le paramètre buff évident au premier coup d’œil.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> Remarque : le `scale_factor` de `Cross` est relatif à la taille de l’**objet barré**, pas une longueur absolue ; pour changer la couleur/largeur de `Underline`, passez simplement par `**kwargs` (`color=`, `stroke_width=`) et laissez la longueur tranquille.

---

Voir aussi : [Angles et encadrés d’annotation (2)](04b-Angles-et-boîtes-d-appel-2-annotations-étiquetées.md) · [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)