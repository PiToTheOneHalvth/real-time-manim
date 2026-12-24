# Droite numérique NumberLine

`NumberLine` est une droite munie de graduations, et c'est l'implémentation sous-jacente de chaque axe de `Axes` / `NumberPlane` / `BarChart`. Vous pouvez aussi l'utiliser seule comme chronologie ou pour animer un point qui se déplace le long d'une droite numérique. Cette page couvre les paramètres du constructeur ; les méthodes (`n2p`, `add_numbers`, `add_labels`, …) sont décrites dans [Méthodes de la droite numérique](01b-Méthodes-de-la-droite-numérique-conversion-étiquettes-et-graduations.md).

## Paramètres

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]` ; un tuple à deux éléments reçoit automatiquement `step=1` ; `step` détermine la densité des graduations / des étiquettes numériques |
| `length` | `float \| None` | `None` | longueur totale de la droite numérique (unités Manim) ; une fois fournie, elle prend le pas sur `unit_size`, qui est recalculé par résolution inverse |
| `unit_size` | `float` | `1` | espacement entre deux graduations entières adjacentes ; prend effet lorsque `length` n'est pas fourni |
| `include_ticks` | `bool` | `True` | faut-il dessiner les graduations |
| `tick_size` | `float` | `0.1` | longueur d'une graduation |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | valeurs dont la graduation doit être allongée, par ex. `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | nombre de fois qu'une graduation allongée est plus longue qu'une graduation ordinaire |
| `exclude_origin_tick` | `bool` | `False` | faut-il supprimer la graduation en 0 (les axes linéaires d'`Axes` mettent ce paramètre à `True` par défaut) |
| `rotation` | `float` | `0` | angle de rotation de toute la droite numérique (radians) |
| `stroke_width` | `float` | `2.0` | largeur du contour |
| `include_tip` | `bool` | `False` | faut-il ajouter une flèche à l'extrémité |
| `tip_width` | `float` | `0.35` | largeur de la flèche |
| `tip_height` | `float` | `0.35` | hauteur de la flèche |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | classe de la pointe de flèche (par ex. `StealthTip`) ; `None` utilise la pointe par défaut |
| `include_numbers` | `bool` | `False` | faut-il afficher les étiquettes numériques dans la direction `label_direction` |
| `font_size` | `float` | `36` | taille de police des nombres / étiquettes |
| `label_direction` | `Point3DLike` | `DOWN` | direction des étiquettes par rapport à la droite numérique |
| `label_constructor` | `type` | `MathTex` | classe de texte des étiquettes (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | mode de mise à l'échelle des graduations ; passez `LogBase()` pour une droite logarithmique (voir [Graduations et mise à l'échelle](10-Graduations-et-mise-à-l-échelle.md)) |
| `line_to_number_buff` | `float` | `0.25` | distance entre les étiquettes et la droite numérique |
| `decimal_number_config` | `dict \| None` | automatique | transmis à `DecimalNumber` ; par défaut, le nombre de décimales est déduit de `step` |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | ne pas étiqueter ces valeurs |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | n'étiqueter que ces valeurs (le fait de le fournir déclenche l'ajout des nombres, sans besoin de `include_numbers=True`) |
| `**kwargs` | — | — | transmis à `Line` (`color`, `stroke_opacity`, …) |

> **Renvoie** : une instance de `NumberLine` (`VMobject`). Attributs couramment utilisés après construction : `numbers` (le groupe des nombres), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> Lorsque `x_range` contient à la fois des valeurs positives et négatives, les graduations sont comptées à partir de 0, et il **n'y a pas nécessairement** de graduation en `min`/`max` (cela dépend de `step`).

#### Exemple : construction de base avec `x_range`/`length`/`include_tip`/`include_numbers`

Les quatre paramètres les plus utilisés en une seule fois : plage de données `[-4,4]`, longueur totale `8`, avec une flèche et avec des nombres ; le point rouge se déplace le long de l'axe grâce à `n2p`.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # paramètre "x_range" : plage de données et pas ; "length" : longueur totale 8
                         include_numbers=True, include_tip=True)   # paramètres "include_numbers"/"include_tip" : étiquettes numériques + flèche à l'extrémité
        dot = Dot(line.n2p(2), color=RED)   # utilise "n2p" pour convertir la valeur 2 en un point de la scène (voir 01b)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # étiquette décrivant les paramètres
        win.play(Create(line), run_time=1.5)   # dessine toute la droite numérique (graduations, nombres, flèche)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # le point rouge et l'étiquette apparaissent en fondu
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # déplace le point rouge le long de l'axe jusqu'à la valeur -3
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # puis jusqu'à la valeur 3.5 (il peut s'arrêter entre deux graduations)
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il dessine d'abord une droite numérique allant de -4 à 4, longue de 8 unités Manim. `x_range` fixe la plage de données et le pas des graduations, `length` fixe la longueur à l'écran, et ensemble ils déterminent l'échelle ; `include_numbers=True` accroche automatiquement les nombres sous l'axe et `include_tip=True` ajoute une flèche à l'extrémité droite.

Ensuite, le point rouge se place sur la valeur 2 via `n2p(2)` puis se déplace successivement vers -3 et 3.5 — `n2p` est le convertisseur « valeur → point de la scène ».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> Remarque :
>
> - Une fois que vous avez fourni `length`, ne vous souciez plus de `unit_size` ; il est recalculé par résolution inverse et écrasé.
> - La flèche est dessinée au-delà de `x_max`, donc ne placez pas le point rouge / l'étiquette exactement sur `x_max`, sinon il chevauchera la flèche.
> - Les nombres de la droite numérique utilisent `MathTex` par défaut : **avec l'extra `real-time-manim[typst]` installé (et `RTM_TYPST=0` non défini), ils sont compilés par le backend Typst, sinon c'est du vrai LaTeX** ; pour un rendu en texte brut, passez `label_constructor=Text`.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

Une droite numérique spécialisée pour l'intervalle `[0, 1]` ; c'est une sous-classe de `NumberLine` et elle dispose de toutes ses méthodes. Le pas par défaut est 0,1 avec une décimale, et les graduations en 0 et en 1 sont allongées — c'est la brique de base des intervalles de probabilité et des diagrammes bayésiens.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | longueur de l'unité (plus longue que celle d'une droite numérique ordinaire, remplissant le cadre) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | positions des graduations allongées |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | format des nombres |
| `**kwargs` | — | — | transmis à `NumberLine` (`x_range` etc. est également transmis et écrasé) |

> **Renvoie** : une instance de `UnitInterval`.

#### Exemple : l'apparence par défaut de `UnitInterval`

Les valeurs par défaut fonctionnent immédiatement : 0~1 remplissant 10 unités, un pas de graduation de 0,1, des étiquettes à une décimale et des graduations allongées aux deux extrémités.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        line = UnitInterval(unit_size=10)   # paramètre "unit_size" : 0~1 remplit 10 unités Manim
        line.add_numbers()   # un pas de 0,1 donne automatiquement des étiquettes à une décimale, et les graduations 0/1 sont allongées
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # étiquette décrivant les paramètres
        win.play(Create(line), run_time=1.5)   # dessine la droite numérique pour [0,1]
        win.play(FadeIn(lab), run_time=0.9)   # l'étiquette apparaît en fondu
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `UnitInterval(unit_size=10)` dessine une droite numérique dédiée à [0,1], et `add_numbers()` accroche un nombre à une décimale sous chaque graduation de 0,1, les graduations en 0 et en 1 étant allongées par défaut au double de leur longueur. Par rapport à l'écriture manuelle de `NumberLine(x_range=[0,1,0.1], ...)`, elle dispose par défaut du couple « graduations d'extrémité allongées + étiquettes décimales ».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> Remarque :
>
> - Le `x_range` de `UnitInterval` peut encore être écrasé via `**kwargs`, mais une fois écrasé ce n'est plus un « intervalle unitaire » et vous feriez aussi bien d'utiliser directement `NumberLine`.
> - Les nombres de l'axe utilisent `MathTex` (**avec l'extra `real-time-manim[typst]` installé et `RTM_TYPST=0` non défini, ils sont compilés par le backend Typst, sinon c'est du vrai LaTeX**) ; une légère différence avec les glyphes LaTeX de CE est normale.

---

Voir aussi : [Méthodes de la droite numérique](01b-Méthodes-de-la-droite-numérique-conversion-étiquettes-et-graduations.md) · [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Graduations et mise à l'échelle](10-Graduations-et-mise-à-l-échelle.md)