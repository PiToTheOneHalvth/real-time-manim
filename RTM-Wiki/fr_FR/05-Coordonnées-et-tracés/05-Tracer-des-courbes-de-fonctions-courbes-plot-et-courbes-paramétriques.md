# Tracer des courbes de fonctions (courbes plot et courbes paramétriques)

Comment tracer les deux types de courbe, `y = f(x)` et les équations paramétriques : `ax.plot` échantillonne et trace sur un système de coordonnées (il prend en charge `discontinuities` pour déclarer les points de discontinuité), `FunctionGraph` trace directement sans système de coordonnées, et `plot_parametric_curve` trace des courbes paramétriques telles que les figures de Lissajous. Les aires/rectangles de Riemann se trouvent dans [Aires et rectangles de Riemann](06-Aires-et-rectangles-de-Riemann.md), et les étiquettes de tracé dans 05b/05c.

> Remarque : le code source n’a **aucun** alias provenant d’anciens tutoriels tels que `ax.get_graph(...)` ou `plot_area` ; le seul point d’entrée est `ax.plot(...)`.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

Il échantillonne le long de `x_range` et convertit en points écran via `coords_to_point`, renvoyant un `ParametricFunction`. `**kwargs` est transmis à `ParametricFunction` ; les plus courants sont les 5 dernières lignes du tableau ci-dessous.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | requis | par ex. `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = tout l’axe des x | `[x_min, x_max]` ou `[x_min, x_max, x_step]` ; `x_step` est le **pas d’échantillonnage** (et non une graduation), plus il est petit, plus la courbe est lisse et lente |
| `use_vectorized` | `bool` | `False` | à mettre à `True` lorsque la fonction accepte une entrée tableau, gain de vitesse important |
| `colorscale` | séquence de couleurs / séquence `(color, pivot)` \| `None` | `None` | coloration en dégradé selon la valeur de y ; **doit être passé avec `x_range`**, sinon une `TypeError` est levée |
| `colorscale_axis` | `int` | `1` | l’axe suivi par le dégradé : `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | couleur de la courbe (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | valeurs x des points de discontinuité, par ex. `[-2, 2]` ; sans elles, une ligne verticale relie de part et d’autre |
| `dt` | `float` | `1e-8` | tolérance autour d’une discontinuité, généralement écrite `0.1` |
| `use_smoothing` | `bool` | `True` | faut-il lisser (le désactiver est plus fidèle lorsqu’il y a peu de points ou que la fonction est très raide) |
| `stroke_width` | `float` | hérité | épaisseur du trait |

> **Renvoie** : un `ParametricFunction` ; `graph.underlying_function` (la fonction d’origine), `graph.t_min`/`graph.t_max` (l’intervalle d’échantillonnage, utilisé par `get_area` et fonctions associées).

#### Exemple : déclarer les discontinuités avec `discontinuities`/`dt`

La même fonction avec une asymptote verticale est tracée deux fois : la version rouge sans discontinuités déclarées est « reliée » par une ligne verticale en `-2` et `2` (la mauvaise façon), tandis que la version verte avec `discontinuities=[-2, 2], dt=0.1` se coupe aux discontinuités (la bonne façon).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # système de coordonnées avec grille
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # asymptotes verticales en -2 et 2 ; borner d’abord y à ±60 : près des pôles, les flottants produisent des valeurs énormes de l’ordre de 1e14 impossibles à tracer
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), run_time=1.3)   # tracer la grille de coordonnées
        win.play(FadeIn(lab), run_time=0.8)   # l’étiquette récapitulative apparaît en fondu

        bad = ax.plot(f, color=RED)   # aucun point de discontinuité déclaré : en -2 et 2, une ligne verticale les « relie »
        win.play(Create(bad), run_time=1.7)   # voir d’abord la mauvaise façon
        win.play(FadeOut(bad), run_time=0.9)   # retirer la mauvaise façon

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # paramètres « discontinuities »/« dt » : déclarer les points de discontinuité et la tolérance
                       color=GREEN, use_smoothing=False)   # paramètre « use_smoothing » : désactiver le lissage sur les portions raides est plus fidèle
        win.play(Create(good), run_time=2.0)   # voir maintenant la bonne façon
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il trace d’abord la version rouge « sans points de discontinuité déclarés » — les échantillons sont positifs d’un côté de l’asymptote et négatifs de l’autre, et une ligne droite les relie en une ligne verticale traversant la fenêtre, ce qui est la façon erronée classique. Après que `FadeOut` l’a retirée, la version verte est tracée : `discontinuities=[-2, 2]` déclare les deux points de discontinuité et `dt=0.1` donne la tolérance de saut, de sorte que la courbe se coupe réellement aux discontinuités ; en plus, `use_smoothing=False` sur les portions raides empêche le lissage de Bézier d’arrondir l’angle vif.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> Remarque :
>
> - **une fonction avec asymptote doit avoir une borne supérieure sur ses valeurs y** (le `max(-60, min(60, ...))` de l’exemple) — près d’un pôle, les flottants produisent des valeurs énormes de l’ordre de `1e14`, et les tracer directement échoue toujours.
> - la valeur par défaut `dt` de `1e-8` est trop petite ; en pratique, écrivez `0.1`.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

Il trace `y = f(x)` directement sans système de coordonnées (par défaut sur toute la largeur de l’écran), ce qui convient aux scènes sans axes, comme « comparer deux fonctions ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | requis | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | intervalle d’échantillonnage (le troisième élément est le pas) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | couleur de la courbe |
| `**kwargs` | — | — | transmis à `ParametricFunction` (`discontinuities`, `use_smoothing`…) |

#### Exemple : comparaison cosinus vs sinus

Aucun système de coordonnées n’est créé ; deux `FunctionGraph` sont superposés directement : le bleu `cos(3t)` et le vert `sin(3t)`, visiblement déphasés d’une demi-cellule de grille.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # courbe de cosinus
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # courbe de sinus
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative de la méthode
        win.play(Create(g1), run_time=1.6)   # tracer la courbe de cosinus
        win.play(Create(g2), run_time=1.6)   # tracer la courbe de sinus (déphasée d’une demi-cellule de grille)
        win.play(FadeIn(lab), run_time=0.9)   # l’étiquette récapitulative apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `FunctionGraph` n’a pas besoin de système de coordonnées — donnez-lui une fonction de `t` vers `y` et il trace la ligne ; `x_range=[-4, 4]` limite l’intervalle d’échantillonnage (sans cela, toute la largeur de l’écran est utilisée). Les deux lignes sont `Create` l’une après l’autre dans des couleurs différentes, et le déphasage d’une demi-cellule est évident au premier coup d’œil.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> Remarque : le `x_range` de `FunctionGraph` est un **intervalle d’échantillonnage**, pas des coordonnées de données (il ne connaît pas du tout de système de coordonnées) ; pour les graduations et une grille, utilisez plutôt `ax.plot`.

## ParametricFunction (tableau uniquement)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

La classe sous-jacente des courbes paramétriques : `function(t) -> (x, y, z)`. Elle peut tracer seule des courbes paramétriques telles que les figures de Lissajous, et c’est aussi ce que renvoie `Axes.plot`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | requis | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` ou `(t_min, t_max, step)` ; un pas manquant est rempli par `0.01` |
| `scaling` | `_ScaleBase` | `LinearBase()` | mise à l’échelle du paramètre (un axe logarithmique hérite automatiquement de la mise à l’échelle de l’axe) |
| `dt` | `float` | `1e-8` | tolérance de discontinuité |
| `discontinuities` | `Iterable[float] \| None` | `None` | points de discontinuité sur le paramètre t |
| `use_smoothing` | `bool` | `True` | faut-il lisser |
| `use_vectorized` | `bool` | `False` | faut-il transmettre le tableau t complet à la fonction (forme de sortie `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | transmis à `VMobject` (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

Trace une courbe paramétrique dans un système de coordonnées : la fonction renvoie des **coordonnées de données** et `c2p` est appliqué en interne ; utilisez-la pour des équations paramétriques telles que les cardioïdes et les figures de Lissajous.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | requis | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | la fonction prend-elle en charge la vectorisation |
| `**kwargs` | — | — | transmis à `ParametricFunction` ; **`t_range` est aussi transmis ici** (par ex. `t_range=[0, 2*PI]`) |

#### Exemple : tracer une courbe de Lissajous à partir d’une équation paramétrique avec `t_range`

Dans un système de coordonnées cadré en carré, `np.array([sin(3t), sin(4t), 0])` trace une courbe de Lissajous, avec `t_range=[0, TAU]` transmis via `**kwargs`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # cadrage carré, pour que la figure de Lissajous ne soit pas déformée
        curve = ax.plot_parametric_curve(   # « plot_parametric_curve » : tracer une courbe à partir d’une équation paramétrique
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # le paramètre « t_range » est transmis via **kwargs
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # étiquette récapitulative des paramètres
        win.play(Create(ax), run_time=1.2)   # tracer le système de coordonnées
        win.play(Create(curve), run_time=2.3)   # tracer la courbe de Lissajous
        win.play(FadeIn(lab), run_time=0.9)   # l’étiquette récapitulative apparaît en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `x_length=y_length=6` combiné à l’intervalle `[-2,2]²` rend les échelles x et y égales, ce qui est la clé pour ne pas déformer la figure de Lissajous. La fonction renvoie des **coordonnées de données** `np.array([sin(3t), sin(4t), 0])`, et `plot_parametric_curve` applique `c2p` en interne ; `t_range=[0, TAU]` passe par `**kwargs` et est transmis à `ParametricFunction`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> Remarque :
>
> - la fonction de `plot_parametric_curve` renvoie des **coordonnées de données** (un `np.array` à trois éléments), contrairement à `ParametricFunction`, qui renvoie directement des coordonnées de scène.
> - n’écrivez pas `t_range` dans les paramètres de la fonction ; transmettez-le via `**kwargs`.

---

Voir aussi : [Systèmes de coordonnées 2D](02-Système-de-coordonnées-bidimensionnel-Axes.md) · [Étiquettes de tracé et lignes auxiliaires](05b-Étiquettes-de-courbes-et-lignes-auxiliaires.md) · [Dérivées, primitives et tangentes](05c-Dérivées-primitives-et-tangentes.md) · [Aires et rectangles de Riemann](06-Aires-et-rectangles-de-Riemann.md)