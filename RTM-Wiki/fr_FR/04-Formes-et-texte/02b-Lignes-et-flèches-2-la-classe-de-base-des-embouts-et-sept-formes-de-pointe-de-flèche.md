# Lignes et flèches (2) : la classe de base des embouts et sept formes de pointe de flèche

Suite de [Lignes et flèches (1)](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md) : `TipableVMobject` est la classe de base de tout objet qui « peut recevoir un embout de flèche » (`Line` / `Arrow` / `Arc` / `Circle` en héritent tous). Cette page couvre d'abord ses trois paramètres de constructeur et les deux méthodes `add_tip` / `get_tip`, puis présente les sept formes d'embout interchangeables (`mobject/geometry/tips.py`).

Les embouts sont des courbes personnalisées et passent par le repli bezier générique — la classe de base des embouts et les sept formes de pointe de flèche ont été vérifiées au rendu (2026-10-11), et les deux exemples de cette page ont été rendus et vérifiés.

## Paramètres

### TipableVMobject : tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | longueur de l'embout (donnée à la construction ; `add_tip(tip_length=)` peut la remplacer) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | vecteur normal du plan dans lequel se trouve l'embout ; **ne pas modifier** |
| `tip_style` | `dict \| None` | `None` | un dict de surcharges de style d'embout, normalement laissé à `None` |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) fournir directement une **instance d'embout prête à l'emploi** — choisir soit ceci, soit `tip_shape` |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) passer la **classe elle-même** (sans parenthèses), par ex. `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) remplacer la longueur d'embout donnée à la construction |
| `tip_width` | `float \| None` | `None` | (`add_tip`) remplacer la largeur de l'embout |
| `at_start` | `bool` | `False` | `True` = installer l'embout à l'extrémité de **départ** (par défaut, il va à l'extrémité opposée) |

> **Renvoie** : `add_tip(...)` renvoie l'objet lui-même (chaînable, fonctionne avec `.animate`) ; `get_tip()` renvoie l'objet embout — noter qu'il ne prend **aucun argument** (ce n'est pas `get_tip(0)`), et avec deux embouts il renvoie celui de l'extrémité opposée ; pour les obtenir tous d'un coup, utilisez `get_tips()` (renvoyés dans l'ordre où ils ont été installés). `TipableVMobject` n'est normalement pas instancié directement ; à la place, vous appelez ses méthodes sur un objet prêt tel que `Line` / `Arc`.

#### Exemple : installer, récupérer et échanger des embouts sur des lignes et des arcs

Cinq lignes :

- le premier est une ligne nue **sans embout** ;
- le deuxième reçoit `tip_length=0.6` à la construction, puis `add_tip()` installe un embout et `get_tip()` le récupère et le colore en jaune (ce qui prouve qu'il a été récupéré) ;
- le troisième installe l'embout à l'extrémité gauche avec `at_start=True` ;
- le quatrième fournit un embout carré prêt à l'emploi avec `tip=` ;
- à droite, un arc reçoit lui aussi un embout à sa queue.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— les lignes n'ont pas d'embout par défaut, add_tip() en installe un sur place ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line n'a pas d'embout par défaut
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=1.2)   # dessiner la ligne nue + la légende

        # —— tip_length est donné à la construction ; get_tip() récupère l'objet embout ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # donner tip_length à la construction
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # la légende est en dessous
        win.play(Create(ln2), run_time=1.0)   # dessiner d'abord la ligne nue
        win.play(ln2.animate.add_tip(), run_time=1.0)   # installer l'embout avec tip_length=0.6
        tip = ln2.get_tip()   # récupérer l'embout qui vient d'être installé (get_tip ne prend aucun argument)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.9)   # colorer l'embout en jaune pour prouver qu'il a été récupéré

        # —— at_start : installer l'embout à l'extrémité de départ ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # le début est à gauche
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.9)   # dessiner d'abord la ligne nue
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=1.0)   # installer l'embout à l'extrémité gauche

        # —— tip= : fournir directement une instance d'embout prête à l'emploi ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # sur le point d'installer un embout carré
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # la légende est en dessous
        win.play(Create(ln4), run_time=0.9)   # dessiner d'abord la ligne nue
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=1.0)   # installer l'instance d'embout carré prête à l'emploi

        # —— tout arc peut aussi recevoir un embout (une pointe de flèche à la queue de l'arc) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # un arc en haut à droite
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=1.0)   # dessiner d'abord l'arc
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=1.0)   # installer un embout à la queue de l'arc + légende
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les quatre premières lignes passent en revue les quatre façons d'utiliser `add_tip`.

- Une ligne nue n'a pas d'embout.
- Un embout d'une longueur de `0.6` fixée à la construction (`get_tip()` le récupère et le colore en jaune, ce qui permet de voir visiblement qu'il « a été récupéré »).
- `at_start=True` installe l'embout à l'autre extrémité.
- `tip=ArrowSquareTip(...)` installe une instance prête à l'emploi.

Le côté droit montre que « les embouts n'appartiennent pas qu'aux lignes » : un `Arc` reçoit un embout à sa queue, avec la légende qui indique `tip_length=0.3`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> Remarque :
>
> - `get_tip()` ne prend **aucun argument** (toute ancienne référence montrant `get_tip(0)` est erronée) ; pour tous les embouts, utilisez `get_tips()`.
> - `tip=` prend une **instance** tandis que `tip_shape=` prend une **classe** — écrivez `tip_shape=ArrowSquareTip` sans parenthèses, et `tip=ArrowSquareTip(length=0.42)` avec.
> - Lorsqu'un `tip_length` de construction et un `add_tip(tip_length=)` apparaissent tous les deux, le second l'emporte.
> - `Line` est nue sans embout par défaut ; `Arrow` est celle qui est livrée avec un embout — n'attendez pas qu'un embout apparaisse tout seul sur une `Line`.

### Les sept formes d'embout : valeurs valides pour tip_shape

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | creux `0` / rempli `1` | si l'embout est rempli ; noter que `StealthTip` est **rempli** par défaut (`1`) |
| `stroke_width` | `float` | creux `3` / rempli `0` | largeur de contour, complémentaire du remplissage |
| `length` | `float` | `0.35` (`0.175` pour `StealthTip`) | longueur de l'embout ; sur les versions remplies, elle est transmise via `**kwargs` (vérifié : `ArrowTriangleFilledTip(length=0.5)` prend effet) |
| `width` | `float` | `0.35` | largeur de l'embout ; seul `ArrowTriangleTip` la liste explicitement, les autres formes ont « longueur égale à largeur » ou la reçoivent via `**kwargs` |
| `start_angle` | `float` | `PI` | orientation de l'embout (radians) ; **ne pas modifier** |

> **Renvoie** : la classe d'embout elle-même (une sous-classe de `ArrowTip` ; `ArrowTip` hérite de `VMobject`). Les sept vont par paires — les versions creuses sont `fill_opacity=0 + stroke_width=3` et les versions remplies sont `fill_opacity=1 + stroke_width=0` ; la seule exception est `StealthTip`, qui n'a pas de version creuse associée, est livrée remplie et est plus courte et plus petite.

#### Exemple : sept embouts comparés ligne par ligne

Sept flèches bleues avec les mêmes paramètres (`buff=0`, `stroke_width=6`), chacune ne changeant que `tip_shape=`, avec les noms de classes listés sur le côté droit. Noter que `tip_shape` prend une **classe** (sans parenthèses) ; `StealthTip` est un embout court et rempli, et les trois groupes `Arrow*Tip` associent chacun une version creuse et une version remplie.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # les noms des sept classes d'embout
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # les sept classes elles-mêmes (passer des classes, pas des instances)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # coordonnées y des sept lignes
        for name, shape, y in zip(names, shapes, ys):   # dessiner ligne par ligne : flèche + nom de classe à droite
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape prend une "classe", sans parenthèses
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=1.0)   # dessiner la flèche + la légende du nom de classe
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les lignes `zip` alignent trois listes — noms de classes, classes et coordonnées y — et bouclent sur sept lignes ; chaque ligne est une flèche bleue avec les mêmes paramètres dont la seule variable est `tip_shape=`, avec le nom de classe épinglé à droite. Elles se comparent d'un coup d'œil : `StealthTip` est rempli et a l'embout le plus court ; les groupes triangle / cercle / carré placent chacun la version creuse (contour fin) au-dessus et la version remplie (pleine) en dessous.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> Remarque : `tip_shape=` prend une **classe, pas une instance** — si vous écrivez `tip_shape=ArrowSquareTip()` (avec parenthèses), vous devez passer à `tip=ArrowSquareTip(...)`. Pour changer l'embout par défaut d'une `Arrow` vers une forme donnée, utilisez simplement `Arrow(..., tip_shape=...)` (c'est exactement ce que fait cet exemple) ; lors de changements de style en masse, stocker `tip_shape` dans une variable et la passer est le plus simple.

---

Voir aussi : [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md) · [Angles et boîtes d'annotation](04-Angles-et-encadrés-d-annotation-1-angles-et-boîtes-de-surbrillance.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)