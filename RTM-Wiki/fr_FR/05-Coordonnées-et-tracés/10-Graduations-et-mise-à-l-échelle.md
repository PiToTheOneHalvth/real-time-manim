# Graduations et mise à l’échelle

RTM utilise le moteur de rendu de repli vectoriel générique (vérifié par un rendu réel le 2026-10-11 ; le repli dessine correctement). Le paramètre `scaling=` accepte une sous-classe de `_ScaleBase` et détermine la mise en correspondance non linéaire des graduations de la droite numérique.

## LogBase

`LogBase(base=10, custom_labels=True)`

Un objet d’échelle logarithmique ; passez-le à `NumberLine(scaling=...)` ou à `Axes(y_axis_config={"scaling": LogBase(...)})` pour transformer le pas linéaire en graduations par décade `base**k` et générer des étiquettes LaTeX de la forme `10^2`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `base` | `float` | `10` | base du logarithme |
| `custom_labels` | `bool` | `True` | indique s’il faut utiliser des étiquettes personnalisées de la forme `10^k` (`False` affiche des nombres ordinaires) |

Trois méthodes principales (toutes appelées automatiquement par le système et appelables manuellement) :

| Méthode | Signature | Description |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value` : transforme un « exposant » en valeur réelle |
| `inverse_function` | `(value) -> float` | valeur réelle → exposant ; **`value <= 0` lève `ValueError`** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | génère des étiquettes `10^k` |

## LinearBase

`LinearBase(scale_factor=1.0)`

L’échelle linéaire par défaut (`function = scale_factor * value`) ; c’est le `scaling` par défaut de chaque axe. Vous ne devez le passer explicitement que lorsque vous voulez multiplier toutes les graduations par un facteur.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | pente ; mêmes méthodes que `LogBase` (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (point d’extension de mise à l’échelle personnalisée)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # doit être redéfinie
    def inverse_function(self, value) -> float    # doit être redéfinie
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # redéfinition facultative
```

Malgré le tiret bas initial, il s’agit d’un **point d’extension public** : tout paramètre `scaling=` accepte ses sous-classes (le manuel n’inclut pas `SqrtBase` ; pour des échelles racine carrée / carré, créez vous-même une sous-classe).

- `function` : valeur → la « position logique » sur l’axe (`NumberLine` fait passer toute la `x_range` par cette fonction en interne).
- `inverse_function` : l’inverse de `function` ; `n2p`/`p2c` l’utilisent pour retrouver la valeur réelle.
- `get_custom_labels(val_range)` : renvoie des étiquettes en correspondance biunivoque avec `val_range` ; utilisé uniquement avec `custom_labels=True`.

## Exemple 1 : basculer l’axe y de `Axes` en `LogBase`

Ceci est la version réellement rendue de l’`Example` de la page : `Axes` passe **uniquement l’axe y** en échelle logarithmique et `plot` une courbe `y=x²`. La même courbe monte rapidement sur un axe y linéaire, tandis que sur un axe y logarithmique elle est écrasée en une courbe qui monte doucement.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   #plage de données des deux axes
                  axis_config={"include_numbers": True},   #les deux axes portent des nombres de graduation
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   #paramètre « scaling » : passe l’axe y en échelle logarithmique
        graph = ax.plot(lambda x: x**2,   #trace y=x^2 : sur un axe y logarithmique, la courbe est « écrasée » en une courbe montante
                        x_range=[0.001, 10, 0.01],   #x_min doit être > 0 (inverse_function de LogBase lève ValueError pour ≤0)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #place la légende sous le titre
        win.play(Create(ax), FadeIn(lab), run_time=1.5)   #les axes et la légende apparaissent ensemble
        win.play(Create(graph), run_time=1.5)   #trace la courbe
        win.play(Wait(1.6))   #attend 1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code :

- `scaling=` est un paramètre de l’objet axe (transmissible via `axis_config` / `x_axis_config` / `y_axis_config`) ; `LogBase(custom_labels=True)` transforme le pas linéaire en graduations par décade `base**k` et génère des étiquettes de la forme `10^2`.
- Chaque x de `plot` passe d’abord par `function` pour obtenir sa position sur l’axe.
- Remarque : `LogBase.inverse_function(value<=0)` lève `ValueError: log(0) is undefined`, donc la **borne inférieure de `plot` / `x_range` doit être > 0**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **N’utilisez pas `LogBase` directement sur `NumberLine`** :
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` plante (`x_range` inclut 0, ce qui équivaut à prendre le logarithme de 0).
> - Même avec `x_range=[1, 6, 1]`, manim place les graduations en dehors de la ligne (mesuré à `length=9`, les graduations tombent à x≈-6.3…-4.9 et `include_numbers` génère 0 étiquette).
> - Pour démontrer une échelle logarithmique, utilisez `Axes(y_axis_config={"scaling": LogBase(...)})` ; c’est la voie qui fonctionne.

## Exemple 2 : `LinearBase` multipliant toutes les graduations par un facteur

`LinearBase(scale_factor)` n’est que `function(v) = scale_factor * v` ; sans argument, il vaut `1.0`, c’est-à-dire l’échelle par défaut de tous les axes. L’exemple empile deux `NumberLine`, passe `1.5` à la seconde, et l’espacement des graduations change globalement.

```python
from real_time_manim import (
    Axes, BLUE, Create, DecimalNumber, DOWN, FadeIn, GREY_B, LEFT, LinearBase,
    LogBase, NumberLine, Scene, Text, UP, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        base = NumberLine(x_range=[0, 6, 1], length=9,   #échelle par défaut : LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   #paramètre « scale_factor » : multiplie toutes les graduations par 1.5
                          scaling=LinearBase(scale_factor=1.5)).shift(DOWN * 0.9)
        wide.add_numbers(num_decimal_places=1)   #tick values are 1.5 / 3 / 4.5...; labels need one decimal
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=1.5)   #les deux droites numériques apparaissent ensemble
        win.play(Wait(1.6))   #attend 1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : la position d’une graduation d’un `NumberLine` = `scaling.function(value)` projetée sur l’axe ; ainsi `scale_factor=1.5` écarte chaque graduation de 1,5× (le point 0 reste en place) tandis que les valeurs des étiquettes restent identiques — visuellement, les « graduations sont étirées ».

`inverse_function` en est l’inverse ; `n2p` / `p2c` l’utilisent pour retrouver la valeur réelle.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> Les deux droites numériques utilisent **la même `x_range` avec seulement `scaling` modifié** : lorsque `scale_factor ≠ 1`, les graduations ne remplissent plus toute la ligne (manim ne renormalise pas automatiquement) ; c’est le comportement amont, identique dans les deux moteurs.
>
> Pour personnaliser l’échelle (par exemple un axe racine carrée / carré), créez une sous-classe de `_ScaleBase` et redéfinissez `function` / `inverse_function` (éventuellement `get_custom_labels`).

Voir aussi : [Droite numérique NumberLine](01-Droite-numérique-NumberLine.md) · [Système de coordonnées bidimensionnel](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Grilles et plan complexe](04-Grilles-et-plan-complexe-NumberPlane-ComplexPlane.md)