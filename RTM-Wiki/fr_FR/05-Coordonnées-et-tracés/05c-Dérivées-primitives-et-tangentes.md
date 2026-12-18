# Dérivées, primitives et tangentes

Cette section couvre la conversion de coordonnées sur une courbe et le trio du calcul différentiel et intégral :

- `input_to_graph_point` / `input_to_graph_coords` transforment une valeur x en un point de l'écran / des coordonnées de données sur la courbe ;
- `plot_derivative_graph` dérive numériquement et trace `f'` ;
- `plot_antiderivative_graph` intègre numériquement et trace `F` ;
- `slope_of_tangent` / `angle_of_tangent` donnent la pente et l'angle de la tangente en un point quelconque.

Les courbes implicites et les groupes de sécantes se trouvent dans [Étiquettes de tracé et lignes auxiliaires](05b-Étiquettes-de-courbes-et-lignes-auxiliaires.md).

> Remarque : ce sont toutes des méthodes **numériques** — la dérivée utilise les différences finies et la primitive la règle du trapèze ; il n'y a pas de dérivation symbolique. Le paramètre `graph` doit être la valeur de retour de `ax.plot`, car les méthodes lisent sa fonction d'échantillonnage en interne.

## Axes.input_to_graph_point (alias i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

Elle renvoie le **point de l'écran** (coordonnées de la scène) en x sur la courbe ; couramment utilisée pour placer un `Dot` ou calculer des distances.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | la valeur x en entrée |
| `graph` | `ParametricFunction \| VMobject` | requis | la valeur de retour de `ax.plot` |

#### Exemple : prendre des points sur une courbe avec `i2gp` / `i2gc`

On trace `y=x²` sur un `NumberPlane` avec une grille :

- `input_to_graph_point(x=1.6)` obtient le point de l'écran et place un point jaune et une étiquette ;
- `input_to_graph_coords(x=2.0)` obtient les coordonnées de données, les relit et affiche `(2.0, 4.0)`.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # système de coordonnées avec une grille
                         background_line_style={"stroke_opacity": 0.4})   # atténue les lignes de la grille pour qu'elles ne volent pas la vedette
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # la parabole y=x²
        lab = MathTex(r"\mathrm{i2gp}(x)\to\text{screen point}\;\; \mathrm{i2gc}(x)\to\text{data coords}",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des méthodes
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   #axes and label arrive together
        win.play(Create(curve), run_time=1.5)   #draw the parabola
        x0 = 1.6   #x=1.6: at PI y≈9.87 is outside y_range, the dot would float off-frame
        pos = ax.input_to_graph_point(x=x0, graph=curve)   #"input_to_graph_point" (alias i2gp): the screen point at x

        dot = Dot(pos, color=YELLOW)   # une fois le point de l'écran en main, place directement un Dot
        tag = MathTex(r"\mathrm{i2gp}(%.1f)" % x0, font_size=32, color=YELLOW).next_to(dot, UR, buff=0.2)
        slope = 2 * x0   #derivative of f(x)=x², used to draw this tangent
        tan = Line(ax.c2p(x0 - 0.7, x0**2 - 0.7 * slope),
                   ax.c2p(x0 + 0.7, x0**2 + 0.7 * slope),
                   color=TEAL)   #tangent line at that point
        win.play(FadeIn(dot), FadeIn(tag), Create(tan), run_time=0.9)   #dot, label and tangent fade in

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (alias i2gc) : les coordonnées de données en x
        tag2 = MathTex(r"\mathrm{i2gc}(2.0)=(%.1f,\, %.1f)" % tuple(coords),   # affiche les coordonnées de données relues
                       font_size=32, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.9)   # les coordonnées de données relues apparaissent en fondu
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code :

- `i2gp(1.6)` « épingle un point » directement sur la courbe — en interne, il prend la valeur échantillonnée de la courbe en `PI` et la passe par `c2p` pour obtenir les coordonnées de l'écran ; la valeur de retour peut être donnée à `Dot` / `next_to`.
- `i2gc(2.0)` fait l'inverse, en reconvertissant le point de l'écran en **coordonnées de données** `(2, 4)` ; l'exemple le formate avec `%.1f` et l'affiche à côté du point, vérifiant `2²=4`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> Remarque : `i2gp` renvoie des coordonnées de scène (on peut faire `Dot(pos)` directement) et `i2gc` renvoie des coordonnées de données (un tuple `(x, y)`) ; ne confondez pas les deux.

## Axes.input_to_graph_coords (alias i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

Elle renvoie les **coordonnées de données** `(x, y)` en x sur la courbe (pas un point de l'écran), pour relire les vraies valeurs sur la courbe.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | la valeur x en entrée |
| `graph` | `ParametricFunction` | requis | la valeur de retour de `ax.plot` |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

Elle dérive la courbe numériquement et renvoie la courbe dérivée (dans le même cadrage que la courbe d'origine).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la courbe dérivée |
| `color` | `ParsableManimColor` | `GREEN` | couleur de la courbe dérivée |
| `**kwargs` | — | — | transmis à `ParametricFunction` |

#### Exemple : courbes dérivée et primitive

Trois lignes sont tracées dans le même système de coordonnées :

- la fonction d'origine `x²` (violet) ;
- la dérivée numérique `2x` (vert, une droite passant par l'origine) ;
- la primitive numérique `x³/3` (orange, la règle du trapèze intégrant de 0 à x, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # cadrage qui englobe les trois courbes
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # la courbe d'origine y=x²
        lab = MathTex(r"f=x^2\ \ \ f'=2x\ \ \ F=x^3\text{/}3\ \ \ y_{\mathrm{intercept}}=0",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # étiquette récapitulative des méthodes
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(c1), run_time=1.3)   # trace la courbe d'origine

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph" : dérivation numérique, trace 2x
        win.play(Create(c2), run_time=1.3)   # trace la dérivée (une droite passant par l'origine)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph" : la règle du trapèze intégrant de 0 à x
                                           color=ORANGE)   # paramètre "y_intercept" : la constante d'intégration (l'ordonnée à l'origine)
        win.play(Create(c3), run_time=1.6)   # trace la primitive x³/3
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code :

- `plot_derivative_graph(c1)` effectue une différence centrée `(f(x+h)-f(x-h))/2h` sur les points d'échantillonnage de `c1` ; la dérivée de `x²` est exactement la droite passant par l'origine, `2x`.
- `plot_antiderivative_graph(c1, y_intercept=0)` intègre de 0 à chaque x avec la règle du trapèze. `y_intercept` est la constante d'intégration — changez-la en `0.5` et toute la ligne orange se décale de 0,5 vers le haut en parallèle.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> Remarque :
>
> - la dérivée et la primitive sont toutes deux des résultats **numériques**, il y a donc des erreurs là où la courbe est raide ou discontinue.
> - l'intégration de `plot_antiderivative_graph` commence toujours au minimum des x ; `y_intercept` ne fait que la décaler verticalement.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

Elle intègre la courbe numériquement avec la règle du trapèze et renvoie la courbe primitive.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | requis | la courbe intégrée |
| `y_intercept` | `float` | `0` | la constante d'intégration (l'ordonnée à l'origine) |
| `samples` | `int` | `50` | nombre d'échantillons d'intégration ; plus il est grand, plus c'est précis et plus c'est lent |
| `use_vectorized` | `bool` | `False` | mettre à `True` pour accélérer lorsque la fonction accepte une entrée tableau |
| `**kwargs` | — | — | transmis à `ParametricFunction` |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

Elle renvoie la pente de la tangente en x sur la courbe (une différence numérique), qui peut être donnée directement à `Line` pour tracer la tangente.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | le x du point de tangence |
| `graph` | `ParametricFunction` | requis | la courbe cible |
| `**kwargs` | — | — | transmis à la différence sous-jacente (par ex. `dx`) |

#### Exemple : une tangente dynamique avec `slope_of_tangent` + `angle_of_tangent`

Trois tangentes sont tracées en x=-2/0/2 sur la parabole douce `f=0.25x²+1` :

- `slope_of_tangent` donne la pente, les deux extrémités sont extrapolées avec une demi-longueur de 1,6, et elles sont jointes en un segment de tangente vert ;
- la lecture de `angle_of_tangent` (en radians) est affichée à côté du point de tangence avec la pente.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, MathTex, Text, VGroup, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, TEAL, UP, DOWN, LEFT, RIGHT, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # cadrage de la parabole douce
        f = lambda x: 0.25 * x**2 + 1   # une parabole plus douce, pour que les tangentes ne soient pas trop raides
        curve = ax.plot(f, color=PURPLE_B)   # la courbe d'origine
        lab = VGroup(
            Text("slope_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x) +", font_size=32, color=GREY_B),
            Text("angle_of_tangent", font_size=24, color=GREY_B),
            MathTex("(x)", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.08).to_edge(DOWN)   # étiquette récapitulative des méthodes
        win.play(Create(ax), FadeIn(lab), run_time=1.2)   # le système de coordonnées et l'étiquette entrent ensemble
        win.play(Create(curve), run_time=1.5)   # trace la courbe

        readouts = VGroup()
        for i, x0 in enumerate((-2, 0, 2)):   # draw a tangent at three positions
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent" : la pente de la tangente, numériquement
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent" : l'angle entre la tangente et l'axe des x (radians)
            p = ax.c2p(x0, f(x0))   # le point de tangence
            half = 1.6   # la moitié de la longueur de la tangente (unités de données)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # extrapole les deux extrémités à partir de la pente
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # le segment de tangente
            tag = MathTex(r"x=%+d,\ \mathrm{slope}=%.1f,\ \mathrm{ang}=%.2f\ \mathrm{rad}" % (x0, s, ang),   # show the slope and the angle together
                          font_size=26, color=GREY_B)
            readouts.add(tag)
            readouts.arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(UR, buff=0.35).shift(DOWN * 0.9)   #readouts in the free right column, clear of the curve
            win.play(Create(tline), FadeIn(tag), run_time=1.0)   # la tangente et l'affichage entrent
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le segment de tangente est **construit à la main**. Une fois que `slope_of_tangent` a donné la pente `s`, le code extrapole à gauche et à droite depuis le point de tangence de `half=1.6` en coordonnées de données (`y = f(x0) + s·Δx`), puis convertit en points de l'écran avec `c2p` et les joint en une `Line` ; `angle_of_tangent` renvoie des radians (`atan(s)`) et est intégré au texte d'affichage avec la pente.

En x=0 la pente est 0 et la tangente est horizontale ; en x=±2 les deux sont symétriques et opposées.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> Remarque :
>
> - `slope_of_tangent` renvoie la **pente en données** (dy/dx) ; on peut l'utiliser directement pour extrapoler des coordonnées de données, mais ne l'utilisez pas comme une pente à l'écran (elle est faussée quand les échelles x/y diffèrent).
> - `angle_of_tangent` est en radians.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

Elle renvoie l'angle (en radians) entre la tangente à la courbe en x et l'axe des x, `atan(slope_of_tangent(x))`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | le x du point de tangence |
| `graph` | `ParametricFunction` | requis | la courbe cible |
| `dx` | `float` | `1e-8` | pas de la différence |

---

Voir aussi : [Graphes de fonctions](05-Tracer-des-courbes-de-fonctions-courbes-plot-et-courbes-paramétriques.md) · [Étiquettes de tracé et lignes auxiliaires](05b-Étiquettes-de-courbes-et-lignes-auxiliaires.md) · [Aires et rectangles de Riemann](06-Aires-et-rectangles-de-Riemann.md)