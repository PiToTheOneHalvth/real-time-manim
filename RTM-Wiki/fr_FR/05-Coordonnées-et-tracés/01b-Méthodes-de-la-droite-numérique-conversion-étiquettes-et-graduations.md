# Méthodes de la droite numérique (conversion, étiquettes et graduations)

Toutes les méthodes couramment utilisées sur `NumberLine` en dehors de ses paramètres de constructeur sont rassemblées ici :

- Conversion bidirectionnelle valeur ⇄ point de la scène : `n2p` / `p2n`
- Nombres suspendus et étiquettes arbitraires après coup : `add_numbers` / `add_labels`
- Ajout de graduations et recolorisation en une seule fois : `add_ticks` / `get_tick_marks`
- Rotation autour d'une valeur : `rotate_about_number`

## Méthodes

### n2p / p2n (valeur ⇄ point de la scène)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # alias n2p
def point_to_number(point: Point3DLike) -> float:                # alias p2n
```

La conversion bidirectionnelle « valeur ↔ coordonnée de scène » sur une droite numérique, et la seule façon correcte de placer un élément (`Dot`, `Text`, `next_to`) ; une droite numérique mise à l'échelle (`LogBase`) passe d'abord par `scaling.inverse_function`. La forme `number_line @ value` est également prise en charge.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | requis | la valeur sur la droite numérique ; vous pouvez passer un tableau pour en convertir plusieurs d'un coup |
| `point` | `Point3DLike` | requis | point de coordonnée de scène `[x, y, z]` ; vous pouvez aussi passer un tableau de points |

> **Retourne** : `n2p` → un point de scène `np.ndarray` ; `p2n` → `float` (une entrée tableau renvoie un `np.ndarray`).

#### Exemple : conversion bidirectionnelle avec `n2p`/`p2n`/`@`

Le point rouge se place d'abord via `n2p(1.5)` (une étiquette rouge `n2p(1.5)` au-dessus de lui pointe vers le point avec une flèche, tandis que la lecture en bas affiche `p2n(red point) = 1.50`) ; il se déplace ensuite vers `n2p(-1.5)`, l'étiquette passe à `n2p(-1.5)`, et la lecture du bas devient `p2n(red point) = -1.50` avec une légende indiquant « point -> valeur (inverse de n2p) ». Le point jaune illustre `line @ 3 == n2p(3)`, là aussi avec une étiquette-flèche et une légende en bas. La lecture fixe en bas et les légendes d'étape rendent directement lisible chaque correspondance « valeur ⇄ point ».

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10).shift(UP * 0.5)   # half-unit-step number line with room below for captions
        line.add_numbers(x_values=[-2, 0, 2])   # n'étiqueter que -2/0/2
        legend = Text("n2p: value -> point      p2n: point -> value", font_size=24,
                      color=GREY_B).next_to(title, DOWN, buff=0.3)   # both directions explained
        win.play(Create(line), FadeIn(legend), run_time=1.5)   # draw the number line and the two-way legend
        step = Text("n2p(1.5): value 1.5 -> red dot on the line", font_size=24,
                    color=YELLOW).to_edge(DOWN, buff=1.45)
        readout = Text("p2n(red point) = %.2f" % line.p2n(line.n2p(1.5)),
                       font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        red = Dot(line.n2p(1.5), color=RED, radius=0.1)   # "n2p": value 1.5 -> scene point
        tag1 = Text("n2p(1.5)", font_size=24, color=RED).next_to(red, UP, buff=1.05)
        arrow1 = Arrow(tag1.get_bottom(), red.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)   # arrow points at the red dot
        callout1 = VGroup(tag1, arrow1)
        win.play(FadeIn(red), FadeIn(callout1), FadeIn(step), FadeIn(readout), run_time=0.9)
        win.play(Wait(1.4))   # hold 1.4s to read the n2p result and the p2n read-back
        dest = Dot(line.n2p(-1.5))
        tag2 = Text("n2p(-1.5)", font_size=24, color=RED).next_to(dest, UP, buff=1.05)
        arrow2 = Arrow(tag2.get_bottom(), dest.get_top() + UP * 0.06, buff=0.05,
                       color=RED, stroke_width=4, tip_length=0.18)
        callout2 = VGroup(tag2, arrow2)
        step_move = Text("n2p(-1.5): value -1.5 -> red dot moves", font_size=24,
                         color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_move)
        win.play(FadeOut(callout1), FadeOut(readout),
                 red.animate.move_to(line.n2p(-1.5)), run_time=1.7)   # move the red dot to -1.5
        readout2 = Text("p2n(red point) = %.2f" % line.p2n(red.get_center()),
                        font_size=28, color=GREEN).next_to(step, UP, buff=0.35)
        step_inv = Text("p2n(red point) = %.2f: point -> value (inverse of n2p)"
                        % line.p2n(red.get_center()), font_size=24,
                        color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_inv)
        win.play(FadeIn(callout2), FadeIn(readout2), run_time=0.8)   # new callout and read-out
        win.play(Wait(1.4))   # hold 1.4s to see the read-back result -1.50
        yel = Dot(line @ 3, color=YELLOW, radius=0.1)   # the "@" form: equivalent to n2p(3)
        tag3 = Text("line @ 3 == n2p(3)", font_size=24, color=YELLOW)
        tag3.next_to(yel, UP, buff=1.0)
        arrow3 = Arrow(tag3.get_bottom(), yel.get_top() + UP * 0.06, buff=0.05,
                       color=YELLOW, stroke_width=4, tip_length=0.18)
        step_at = Text("line @ 3 == n2p(3): value 3 -> yellow dot", font_size=24,
                       color=YELLOW).to_edge(DOWN, buff=1.45)
        step.become(step_at)
        win.play(FadeIn(yel), FadeIn(tag3), FadeIn(arrow3), run_time=0.9)


        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le point rouge naît à `n2p(1.5)` (le point de scène de la valeur 1.5), et la lecture verte en bas affiche immédiatement `1.50` via `p2n(red.get_center())` ; après le déplacement du point rouge vers `n2p(-1.5)`, la lecture devient `-1.50`, en notant que `p2n` reconvertit un point de scène en valeur — les deux méthodes sont inverses l'une de l'autre. Le point jaune utilise `line @ 3` pour se placer à la valeur 3, avec l'étiquette-flèche et la légende expliquant que cela équivaut à `n2p(3)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> Remarque : `number_line @ value` n'accepte qu'une valeur scalaire ; dans l'autre sens, `point @ number_line` ne peut prendre qu'un `list`/`tuple` simple — un `np.ndarray` est intercepté par numpy et interprété comme une multiplication matricielle, ce qui lève une erreur ; pour être sûr, utilisez `p2c`/`p2n`.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` accroche des étiquettes `DecimalNumber` aux valeurs données ; avec `x_values=None`, elle utilise toutes les valeurs de graduation de `get_tick_range()`, et après leur création elles sont accessibles via `self.numbers`. `add_labels` place des étiquettes arbitraires aux positions données à l'aide d'un dict `{valeur: étiquette}` (`Axes.add_coordinates(dict)` l'appelle en interne), et le groupe d'étiquettes est stocké dans `self.labels`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | valeurs à étiqueter ; toutes les graduations par défaut |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | valeurs à exclure |
| `dict_values` | `dict[float, str \| float \| VMobject]` | requis | par ex. `{1: "Monday"}` ; une `str` est transmise à `label_constructor` |
| `direction` | `Point3DLike \| None` | `label_direction` | direction de placement des étiquettes par rapport à la droite numérique |
| `buff` | `float \| None` | `line_to_number_buff` | distance à la droite numérique |
| `font_size` | `float \| None` | `font_size` | taille de police (l'étiquette doit posséder un attribut `font_size`, sinon une `AttributeError` est levée) |
| `label_constructor` | `type \| None` | le `label_constructor` de la droite numérique | classe utilisée pour rendre les étiquettes `str` |
| `**kwargs` | — | — | `add_numbers` les transmet à `get_number_mobject` (par ex. `num_decimal_places`) |

> **Retourne** : `Self` (chaînable).

#### Exemple : `add_numbers` avec des valeurs explicites + `add_labels` arbitraire

Sur la même droite numérique à pas de 0,5 : `add_numbers([-2,0,2], num_decimal_places=1)` n'étiquette que trois valeurs avec une décimale, et `add_labels({0:"start", 3:"end"}, direction=UP)` place deux étiquettes textuelles au-dessus de l'axe.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # droite numérique à pas de 0,5
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers" : n'étiqueter que les valeurs données, avec une décimale
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels" : remplacer les valeurs par des étiquettes textuelles arbitraires
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # étiquette de description de la méthode
        win.play(Create(line), run_time=1.5)   # dessiner la droite numérique
        win.play(FadeIn(lab), run_time=0.9)   # l'étiquette apparaît en fondu
        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la droite numérique possède des graduations tous les 0,5, mais `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` n'accroche des nombres qu'à -2.0, 0.0 et 2.0. Les positions des nombres n'ont pas besoin de correspondre une à une aux graduations ; `num_decimal_places` est transmis au générateur de nombres via `**kwargs`.

`add_labels({0: "start", 3: "end"}, direction=UP)` place ensuite deux textes personnalisés **au-dessus** de l'axe, les clés du dict décidant de la position et ses valeurs étant exactement le contenu affiché.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> Remarque :
>
> - `add_labels` rend les valeurs `str` avec `MathTex` par défaut (italique mathématique) ; pour un rendu droit, passez un objet `Text` comme valeur ou changez pour `label_constructor=Text`.
> - `font_size` exige que l'objet étiquette possède un attribut du même nom ; `Text`/`MathTex`/`DecimalNumber` en ont tous un, alors qu'un `VMobject` nu n'en a pas et lève `AttributeError`.

### Graduations et rotation : get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # compute the array of tick values from x_range
def add_ticks(self) -> None                             # draw the ticks from x_range
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # the full tick group
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # how many Manim units 1 value unit is
def get_unit_vector(self) -> Vector3D                   # the directed step per unit
```

`get_tick_range()` tient compte de `exclude_origin_tick` et de `scaling`, et constitue le calcul interne de `include_numbers`/`add_ticks`. `get_tick(x)` construit une graduation unique, et `get_tick_marks()` récupère tout le groupe de graduations afin que vous puissiez le recolorer ou l'animer d'un seul coup. `rotate_about_number` fait tourner tout l'axe autour du point correspondant à une valeur (`ThreeDAxes` l'utilise aussi pour placer l'axe z).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` / `number` | `float` | requis | la valeur à laquelle se trouve la graduation / la valeur au centre de la rotation |
| `size` | `float \| None` | `tick_size` | facteur d'échelle d'une graduation unique (seulement `get_tick`) |
| `angle` | `float` | requis | angle de rotation (radians) |
| `axis` | `Vector3D` | `OUT` | axe de rotation |

> **Retourne** : voir la signature ; `rotate_about_number` renvoie `Self` (chaînable).

#### Exemple : `add_ticks`/`get_tick_marks` pour ajouter et recolorer les graduations, `rotate` autour de zéro

On construit d'abord une droite numérique sans graduations, puis `add_ticks()` les complète après coup, `get_tick_marks()` récupère toutes les graduations et les colore toutes en jaune, ensuite la valeur `get_unit_size()` est affichée et tout l'axe est tourné de 0.5 radian autour de la valeur 0.

```python
from real_time_manim import (
    Scene, NumberLine, Dot, Text, VGroup, Arrow,
    YELLOW, RED, BLUE, GREEN, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False).shift(UP * 0.5)   # no ticks at first; lift it to leave room to rotate
        line.add_ticks()   # "add_ticks" : compléter les graduations après coup à partir de x_range
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks" : récupérer toutes les graduations et les recolorer d'un coup
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B)   # method description label
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size" : la longueur à l'écran d'une unité de valeur
                    font_size=26, color=GREEN)
        labels = VGroup(lab1, lab2).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.85)   # fixed at the bottom, clear of the rotating line
        win.play(Create(line), run_time=1.5)   # dessiner la droite numérique (y compris les graduations jaunes ajoutées)
        win.play(FadeIn(labels), run_time=0.9)   # the two label lines fade in
        win.play(Wait(0.9))   # pause pour observer la couleur des graduations
        win.play(line.animate(run_time=1.7).rotate(0.5, about_point=line.n2p(0)))   # faire tourner tout l'axe autour du point de la valeur 0
        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `include_ticks=False` construit un axe nu, `add_ticks()` remet les graduations après coup à partir de `x_range`, et `get_tick_marks()` les récupère toutes d'un coup et les colore en jaune (`get_tick(2.0)` peut également construire ou modifier une graduation unique). Le bas de l'écran affiche `get_unit_size()` — ici `length=6` sur une étendue de 4, soit exactement 1.5 unité Manim par unité de valeur. Enfin `rotate(0.5, about_point=line.n2p(0))` fait tourner tout l'axe autour du point de scène de la valeur 0, avec le même effet que `rotate_about_number(0, 0.5)`. L'axe est surélevé et les deux lignes de légende sont fixées en bas, de sorte que l'arc balayé par l'extrémité gauche ne recouvre jamais les légendes.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### Mobjects de nombres : get_number_mobject / get_number_mobjects / get_labels (tableau uniquement)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

Génère un mobject de nombre positionné **sans l'ajouter** immédiatement à la droite numérique, ce qui est pratique pour animer un nombre isolé ; `get_labels()` est équivalent à `get_number_mobjects()` sans argument.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `x` | `float` | requis | la valeur pour laquelle générer une étiquette |
| `direction` | `Vector3D \| None` | `label_direction` | direction de placement |
| `buff` | `float \| None` | `line_to_number_buff` | distance à l'axe |
| `font_size` | `float \| None` | `font_size` | taille de police |
| `label_constructor` | `type \| None` | le réglage de la droite numérique | classe de constructeur de texte |
| `**number_config` | — | — | fusionnés dans `decimal_number_config`, par ex. `num_decimal_places=2` |

---

Voir aussi : [Droite numérique NumberLine](01-Droite-numérique-NumberLine.md) · [Conversion de coordonnées](03-Conversion-de-coordonnées-c2p-p2c-add_coordinates.md) · [Graduations et mise à l'échelle](10-Graduations-et-mise-à-l-échelle.md)