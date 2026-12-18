# Styles de VMobject (2) : opacité, reflet et gestion des chemins

Dans la continuité de [Styles de VMobject (1)](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md) : les méthodes de style `VMobject` restantes — opacité, dégradés de reflet, lissage/rognage des chemins, styles d’extrémité, etc. Chaque méthode a droit à un exemple, et chaque exemple modifie une seule fois tous les **paramètres renseignables** de cette méthode.

## Paramètres

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `opacity` | `float` | requis | 0 à 1. **Accepte** tout nombre de 0 à 1 ; il modifie le remplissage et le contour en même temps (l’exemple compare 0.25 / 0.6 / 1.0) |
| `family` | `bool` | `True` | s’il faut aussi modifier les sous-objets. Avec `True`, le conteneur et ses sous-objets diminuent tous ; avec `False`, seul le conteneur lui-même change et les sous-objets conservent leur propre opacité (l’exemple compare les deux côte à côte) |

#### Exemple : trois niveaux d’opacité + les deux valeurs de `family`

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— trois niveaux d’opacité : 0.25 / 0.6 / 1.0 (1.0 si vous ne l’appelez pas) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # le paramètre "opacity" : remplissage et contour changent ensemble
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # dessine un par un + légende

        # —— family : sur le même VGroup, True modifie aussi les sous-objets, False ne modifie que le conteneur ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # le paramètre "family=True" : le conteneur et les sous-objets diminuent ensemble
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # les deux sous-objets s’estompent

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # le paramètre "family=False" : seul le conteneur change
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # les sous-objets conservent leur propre 0.9
        win.play(Wait(1.6))   # attend pour comparer les deux groupes
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 2 : set_sheen / set_sheen_direction —— le dégradé de reflet =======
```

Ce que fait ce code : les trois carrés de la première rangée reçoivent `opacity` 0.25 / 0.6 / 1.0 : plus on va vers la droite, plus ils sont opaques.

Les deux `VGroup` en dessous (un carré + un cercle) utilisent tous deux 0.3, et la seule différence est `family` : à gauche, `True` estompe aussi les sous-objets ; à droite, `False` ne modifie que le conteneur lui-même, et les deux sous-objets conservent leur propre 0.9, ils paraissent donc encore opaques.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> Remarque : `set_opacity` modifie le remplissage et le contour **en même temps**, ce qui le distingue de `set_fill(BLUE, 0.3)`. Sur un objet feuille, `family` ne produit aucune différence visible ; seul un conteneur (`VGroup`/`Text`) permet de distinguer les deux valeurs.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `factor` | `float` | requis | intensité du reflet. 0 le désactive (retour à une couleur unie) ; 0.2 à 1.5 est la plage courante ; l’exemple utilise 0.0 / 0.6 / 1.5 |
| `direction` | `array-like \| None` | `None` | direction du dégradé ; lorsqu’elle est omise, la méthode réutilise le `sheen_direction` existant de l’objet ; l’exemple utilise `UP` / `RIGHT` une fois chacun |
| `family` | `bool` | `True` | s’il faut l’appliquer aux sous-objets |
| `set_sheen_direction(direction, family=True)` | méthode | — | change uniquement la direction, en réutilisant le dernier `factor` pour l’intensité (l’exemple appelle d’abord `set_sheen(1.0, UP)` puis change la direction en `DOWN`) |

#### Exemple : trois niveaux d’intensité + deux directions + changement de direction seul

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— trois niveaux de factor ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # les paramètres "factor / direction=UP"
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 le désactive / 0.6 / 1.5

        # —— direction passée à RIGHT, le reflet va donc de gauche à droite ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # le paramètre "direction=RIGHT"
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction : change seulement la direction, en réutilisant le dernier factor pour l’intensité ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # utilise d’abord UP
        sq3.set_sheen_direction(DOWN)   # puis change seulement la direction (family vaut True par défaut)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # attend pour voir la direction du dégradé
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 3 : make_smooth —— transformer une polyligne en courbe lisse ======
```

Ce que fait ce code : les trois carrés bleus du haut ne diffèrent que par `factor` — 0 donne une couleur unie, 0.6 présente un léger reflet, et 1.5 vire presque à un dégradé du blanc vers le bleu.

Les deux du bas montrent la direction seule : le carré turquoise avec `direction=RIGHT` devient un dégradé de gauche à droite ; le carré violet appelle d’abord `set_sheen(1.0, UP)` puis inverse la direction avec `set_sheen_direction(DOWN)`, sans repasser l’intensité.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> Remarque : le reflet est un dégradé du **remplissage** ; le contour n’y participe pas. `direction` donne l’orientation du dégradé (la zone claire se trouve à l’extrémité **opposée**), donc `UP` donne l’impression de « clair en haut, sombre vers le bas ». Des couleurs de dégradé personnalisées à plusieurs arrêts peuvent aussi être dessinées (le moteur prend le premier et le dernier arrêt et exécute un dégradé linéaire natif).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

Aucun paramètre ; appelez-la directement sur un objet. Elle transforme les points d’angle du chemin courant en ancres lisses (équivalent à `change_anchor_mode("smooth")`), pour « transformer une polyligne en courbe ».

#### Exemple : la même polyligne, intacte et lissée, côte à côte

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # les sommets de la polyligne
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # intacte (avec des coins)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # la copie à lisser
        smoothed.make_smooth()   # transforme les points d’angle en ancres lisses : la polyligne devient une courbe
        raw.shift(DOWN * 1.4)   # au-dessus : intacte
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # regarde d’abord la polyligne
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # puis le même chemin après lissage
        win.play(Wait(1.6))   # attend pour comparer
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 4 : make_jagged —— retransformer une courbe lisse en polyligne ===
```

Ce que fait ce code : le même ensemble de sommets est dessiné deux fois — le gris conserve ses coins et le vert appelle `make_smooth()`. Les deux chemins sont dessinés l’un après l’autre, et le vert se bombe en arcs à chaque coin d’origine : c’est bien « transformer une polyligne en courbe » ; le nombre et la position des sommets restent inchangés, seul le mode d’ancrage diffère.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> Remarque : `make_smooth()` modifie l’objet **sur place** (elle renvoie `self`, donc elle est enchaînable) ; pour conserver la polyligne d’origine, faites `poly.copy().make_smooth()`.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

Aucun paramètre. L’inverse de `make_smooth()` : elle retransforme les ancres lisses en coins (équivalent à `change_anchor_mode("jagged")`).

#### Exemple : le même cercle, intact et dans sa « version polyligne »

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # un cercle est lisse au départ
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # retransforme les ancres lisses en coins : le cercle devient un polygone
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # regarde d’abord le cercle
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # puis le « cercle polyligne » de même rayon
        win.play(Wait(1.6))   # attend pour comparer
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 5 : pointwise_become_partial —— rogner une portion le long d’un chemin ===
```

Ce que fait ce code : deux cercles de même rayon ; après que celui de droite a appelé `make_jagged()`, son contour devient un polygone (le nombre de points est inchangé et les segments ne s’enchaînent plus de façon lisse), ce qui montre immédiatement qu’elle change le mode d’ancrage sur le même ensemble de points plutôt que de reconstruire réellement un polygone.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> Remarque : après `make_jagged`, l’objet reste un VMobject et reste remplissable, seul son contour n’est plus une courbe ; pour restaurer la courbe, rappelez `make_smooth()`.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | requis | l’objet source (son chemin est lu) |
| `a` | `float` | requis | ratio de début 0 à 1 (le long du chemin) |
| `b` | `float` | requis | ratio de fin 0 à 1 ; `[0, 1]` correspond au chemin entier |

#### Exemple : quatre quarts de chemin + le chemin entier

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— le même cercle, en rognant une portion [a, b] à la fois, quatre fois ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # les paramètres "a / b"
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # l’objet source
            part = Circle(radius=0.9)   # l’objet qui reçoit le résultat rogné
            part.pointwise_become_partial(src, a, b)   # les paramètres "vmobject / a / b"
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # quatre arcs d’un quart

        # —— [0, 1] correspond au chemin entier (même longueur que l’objet source) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1 : le chemin entier
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # attend pour voir le résultat
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 6 : get_stroke_width —— lire la largeur de contour actuelle =======
```

Ce que fait ce code : un cercle de même rayon sert de source, et quatre « objets récepteurs » appellent chacun `pointwise_become_partial(src, a, b)`, de sorte que chacun ne reçoit qu’un arc d’un quart, avec son propre `[a, b]` en légende. Le dernier, `[0, 1]`, reçoit le chemin entier, avec une longueur d’arc identique à celle de l’objet source — c’est la méthode sous-jacente aux effets de type « révéler seulement une portion » comme `ShowPassingFlash`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> Remarque : `a > b` ne lève pas d’erreur, mais ce que vous obtenez est un chemin inversé (vide / à l’envers) ; `a == b` dégénère en un point. Lors d’un véritable effet de balayage, on garde généralement `b - a` fixe et on fait glisser cette fenêtre le long du chemin.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` lit la largeur de contour actuelle ; `True` lit la largeur de contour d’arrière-plan (0 si elle n’a jamais été définie) |

Renvoie un `float`.

#### Exemple : lire la largeur de contour → la modifier → la relire

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # la largeur de contour initiale est 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # la valeur lue est 4.0

        ln.set_stroke(width=14)   # change la largeur de contour
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # la ligne s’épaissit
        win.play(FadeIn(info), run_time=0.8)   # la valeur lue devient 14.0

        # —— background=True : lit la « largeur de contour d’arrière-plan » (0 par défaut, et 0 si elle n’a jamais été définie) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # le paramètre "background=True"
        win.play(Wait(1.6))   # attend pour voir les valeurs lues
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 7 : set_cap_style —— les trois styles d’extrémité de ligne ============
```

Ce que fait ce code : d’abord une ligne est dessinée avec `stroke_width=4` et la valeur lue par `get_stroke_width()` est placée en légende (4.0) ; ensuite `set_stroke(width=14)` épaissit la ligne et la même lecture devient 14.0 ; la dernière ligne affiche la lecture avec `background=True` — c’est le canal « contour d’arrière-plan », que cet objet n’a jamais défini, donc la valeur est 0.0.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> Remarque : la valeur lue est exactement celle que vous avez donnée à la construction / dans `set_stroke` (elle ne change pas avec `scale()`) ; si vous l’utilisez pour compenser la largeur de contour, vous devez vous-même la multiplier par le facteur d’échelle.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | requis | style d’extrémité de ligne. Les valeurs acceptées sont `CapStyleType.ROUND` (arrondi) / `BUTT` (plat, s’arrêtant exactement à l’extrémité) / `SQUARE` (carré, dépassant d’une demi-largeur de contour à chaque extrémité) / `AUTO` (suit la valeur par défaut du contour) |

#### Exemple : trois styles d’extrémité, visibles seulement sur une ligne épaisse

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        from manim import CapStyleType   # l’énumération des trois styles d’extrémité
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # le paramètre "cap_style"
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # seule une ligne épaisse rend les extrémités visibles
            ln.set_cap_style(style)   # le paramètre "cap_style=CapStyleType.%s" % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # les trois extrémités apparaissent tour à tour
        win.play(Wait(1.6))   # attend pour comparer
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 8 : change_anchor_mode —— les deux modes, smooth / jagged ======
```

Ce que fait ce code : trois lignes de même longueur et même épaisseur (`stroke_width=40`) reçoivent `ROUND` / `BUTT` / `SQUARE` de haut en bas : l’extrémité arrondie forme un demi-cercle aux deux bouts, l’extrémité plate s’arrête exactement au point final, et l’extrémité carrée dépasse d’une demi-largeur de contour de chaque côté (elle paraît donc la plus longue). Avec une ligne fine, ces trois styles sont presque indiscernables ; une ligne épaisse est donc nécessaire pour les mettre en évidence.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> Remarque : c’est une propriété de **contour** et elle n’affecte que les deux extrémités d’un chemin ouvert ; un chemin fermé (un cercle, un rectangle) n’a pas d’extrémités, donc la définir ne produit aucune différence visible.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mode` | `str` | requis | n’accepte que les deux valeurs `"smooth"` (lissé) et `"jagged"` (anguleux), qui sont exactement l’interrupteur sous-jacent de `make_smooth`/`make_jagged` |

#### Exemple : le même ensemble de sommets en mode lissé et en mode anguleux

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # le paramètre "mode="smooth""
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # le paramètre "mode="jagged""
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # le mode lissé
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # le mode anguleux
        win.play(Wait(1.6))   # attend pour comparer
        win.close()   # ferme la fenêtre RTM


# ===== Exemple 9 : apply_function —— déformation personnalisée et point de référence ===
```

Ce que fait ce code : le même ensemble de sommets est dessiné deux fois, une fois avec `change_anchor_mode("smooth")` et une fois avec `"jagged"`, les deux modes l’un au-dessus de l’autre — le vert est courbé aux coins et l’orange présente des coins marqués ; `make_smooth()` / `make_jagged()` ne sont que des enveloppes autour de ces deux valeurs.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> Remarque : `mode` n’accepte que les deux chaînes `"smooth"`/`"jagged"` (le `"corners"` écrit dans les premiers documents est erroné et lève `ValueError`).

### `VMobject.apply_function` (`about_point` / `about_edge` n’ont aucun effet en amont)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `callable` | requis | une fonction qui prend un point et renvoie un nouveau point ; **accepte** toute transformation point par point (l’exemple en donne quatre : une onde, une mise à l’échelle, une mise à l’échelle + translation, et une compression de y uniquement) |
| `about_point` | `array-like \| None` | `None` | **ne comptez pas dessus** : la méthode `apply_function` de ManimCE 0.21 ne lit pas ce paramètre — le passer ou non donne exactement le même résultat (lors des tests, les quatre variantes finissent centrées au même endroit), alors que RTM effectue la transformation autour du point de référence, donc **les deux moteurs dessinent différemment**, ce qui explique que l’exemple ne le démontre pas |
| `about_edge` | `array-like \| None` | `None` | identique ci-dessus (également ignoré en amont) |

#### Exemple : quatre transformations point par point

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— distorsion point par point : une onde sinusoïdale qui modifie x ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # le paramètre "function" : modifie x point par point
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # le paramètre "function"
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # le carré est tordu en un bord ondulé

        # —— agrandit le tout : p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # le paramètre "function" : une mise à l’échelle uniforme
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # tout le carré devient plus grand

        # —— mise à l’échelle + translation : p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # le paramètre "function" : met à l’échelle puis décale le tout vers le haut
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # réduit et déplacé vers le haut

        # —— ne change qu’une coordonnée : comprime y ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # le paramètre "function" : comprime uniquement y
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # le carré est comprimé
        win.play(Wait(1.6))   # attend pour comparer
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : chacun des quatre carrés reçoit une `function`.

- L’onde sinusoïdale tord les bords verticaux en une onde ;
- `p * 1.5` agrandit le tout ;
- `p * 0.8 + UP * 0.4` le réduit et le déplace vers le haut ;
- `p * [1, 0.5, 1]` comprime uniquement y de moitié.

Les quatre écrivent les nouvelles coordonnées point par point, si bien que le carré se déforme réellement (il ne s’agit pas d’une translation de l’objet entier), et `function` doit renvoyer trois nombres `[x, y, z]`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> Remarque : `function` reçoit des **coordonnées absolues** (et non des coordonnées relatives au centre de l’objet), donc `p * 1.5` éloigne l’objet de l’origine — pour le mettre à l’échelle sur place, vous devez écrire vous-même `center + (p - center) * 1.5` (calculez d’abord `center` et stockez-le dans une variable).

---

Voir aussi : [Styles de VMobject (1)](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md) · [Formes de base](01-Formes-de-base-1-arcs-cercles-et-points.md) · [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md)