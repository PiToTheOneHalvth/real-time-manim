# Mise à l'échelle, rotation et étirement

Mettez un objet à l'échelle de façon uniforme, faites-le tourner, retournez-le par effet miroir et étirez-le selon une seule dimension. Toutes les méthodes ci-dessous renvoient `self` et peuvent être chaînées.

## Paramètres

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | facteur de mise à l'échelle. **Accepte** `0<\|a\|<1` pour réduire, `>1` pour agrandir, et une **valeur négative retourne** l'objet |
| `about_point` | point ou `None` (mot-clé) | `None` | point autour duquel mettre à l'échelle ; `None` utilise son propre centre |
| `about_edge` | vecteur ou `None` (mot-clé) | `None` | bord autour duquel mettre à l'échelle (par ex. `DOWN` maintient le bord inférieur fixe) |

> **Renvoie** : `self`. `about_point` / `about_edge` **doivent être passés par mot-clé** ; lorsque les deux sont fournis, `about_point` l'emporte.

#### Exemple : trois pivots pour `scale`

Le carré bleu est d'abord agrandi 1,6× autour de son propre centre, puis réduit autour d'un point rouge (le point reste en place), et enfin agrandi autour du bord inférieur (le bord inférieur reste fixe).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # carré bleu
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # marqueur du pivot de mise à l'échelle
        self.add(sq, anchor)   # les ajoute à la scène
        win.play(sq.animate.scale(1.6), run_time=1.2)   # par défaut, met à l'échelle autour de son propre centre
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=1.2)   # met à l'échelle autour du point rouge : la position du point reste inchangée
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=1.2)   # met à l'échelle autour du bord inférieur : le bord inférieur reste fixe
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le carré bleu est mis à l'échelle en trois étapes, et le point rouge sert de repère visuel pour le « pivot ».

- La première étape n'ajoute aucun argument et agrandit 1,6× autour de **son propre centre**.
- La deuxième, `about_point=RIGHT * 2.5`, réduit 0,6× autour du point rouge — le point ne bouge jamais et le carré se contracte vers lui.
- La troisième, `about_edge=DOWN`, agrandit 1,8× autour du bord inférieur ; le bord inférieur reste donc fixé et le carré grandit vers le haut.

La différence entre les trois pivots est évidente à l'écran.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> Remarque : un `scale_factor` négatif fait « mise à l'échelle + retournement », ce qui revient à mettre à l'échelle dans la direction négative ; en général, `flip` est plus direct si vous voulez un retournement. `scale` est une transformation purement géométrique, donc la largeur de contour **n'augmente pas** avec elle (pour mettre aussi à l'échelle la largeur de ligne, utilisez quelque chose comme `scale_stroke` ou ajustez `stroke_width` ensuite).

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `angle` | `float` | — | radians. **Accepte** `PI / 2`, `90 * DEGREES` (les deux sont équivalents) |
| `axis` | vecteur | `OUT` | direction de l'axe de rotation ; une rotation 2D dans le plan utilise la valeur par défaut `OUT`, et vous ne changez l'axe que pour une **rotation 3D** |
| `about_point` | point ou `None` (mot-clé) | `None` | point autour duquel effectuer la rotation ; `None` utilise son propre centre |
| `about_edge` | vecteur ou `None` (mot-clé) | `None` | bord autour duquel effectuer la rotation |
| `**kwargs` | `Any` | — | le `Mobject.rotate` de base ignore ces mots-clés ; mais les classes réelles telles que `Square`/`Circle` passent par `VMobject.rotate`, qui **n'a pas de paramètre `**kwargs`**, donc un kwarg supplémentaire lève immédiatement `TypeError` |

> **Renvoie** : `self`. `rotate_about_origin(angle, axis)` est équivalent à `rotate(angle, axis, about_point=ORIGIN)` — une rotation autour de l'**origine de la scène** plutôt que de son propre centre.

#### Exemple : la différence entre `rotate` et l'animation `Rotate`

Le rectangle tourne d'abord de 90° avec `animate.rotate` (notez qu'il s'agit d'une interpolation, pas d'une rotation continue), puis tourne de 60° autour d'un point donné, puis tourne de 180° de façon continue avec l'animation `Rotate`, et enfin tourne de 90° autour de l'origine avec `rotate_about_origin`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # un rectangle : facile à voir quand il tourne
        self.add(rect)   # l'ajoute à la scène
        win.play(rect.animate.rotate(90 * DEGREES), run_time=1.2)   # tourne de 90° autour de son propre centre (radians = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=1.2)   # tourne autour d'un point donné
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=1.5)   # "animate.rotate" ne fait qu'interpoler ; pour une rotation continue, utilisez l'animation Rotate
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=1.2)   # tourne autour de l'origine de la scène (0, 0, 0)
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le rectangle vert passe par quatre étapes.

- `animate.rotate(90°)` tourne autour de son propre centre (ce que vous voyez à l'écran est une interpolation « en fondu », avec les images intermédiaires écrasées, et non une rotation pendant le mouvement !).
- `about_point=LEFT * 2` le fait tourner de 60° autour du point situé à gauche, balayant un éventail.
- `Rotate(rect, angle=180°)` est une **classe d'animation**, et il tourne continûment d'un demi-tour à l'écran.
- Enfin, `rotate_about_origin(90°)` le fait pivoter de 90° autour de l'origine au milieu de l'image.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> Remarque : `.animate.rotate(...)` ne fait qu'**interpoler vers l'état tourné** (une transition linéaire point par point, avec des images intermédiaires qui se contractent), il ne tourne pas continûment d'un angle ; pour une vraie rotation, utilisez les classes d'animation `Rotate` / `Rotating`. `axis` est un paramètre 3D, et le changer en 2D n'a généralement aucun effet visible (une exception est 180° autour de l'axe `RIGHT`, qui équivaut à un miroir haut-bas, voir `flip`).

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `axis` | vecteur | `UP` | axe de symétrie (rotation de 180° autour de celui-ci). `UP` (axe vertical) = miroir **gauche-droite**, `RIGHT` (axe horizontal) = miroir **haut-bas** — contre-intuitif |
| `about_point` | point ou `None` (mot-clé) | `None` | pivot du miroir ; `None` utilise son propre centre |
| `about_edge` | vecteur ou `None` (mot-clé) | `None` | bord pivot du miroir |

> **Renvoie** : `self`. L'implémentation est simplement `rotate(PI, axis, ...)` — une rotation de 180° autour de `axis`, donc `axis` est l'**axe de rotation**, et non « le bord à retourner ».

#### Exemple : la direction des deux axes de `flip`

Une ligne haute à droite et basse à gauche : `axis=UP` la retourne en haute à gauche/basse à droite (un miroir gauche-droite), puis `axis=RIGHT, about_point=RIGHT * 2` la retourne en haute à droite/basse à gauche (un miroir haut-bas autour d'un pivot à droite).

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # une ligne haute à droite et basse à gauche : un miroir est facile à voir
        self.add(s)   # l'ajoute à la scène
        win.play(s.animate.flip(axis=UP), run_time=1.2)   # tourne de 180° autour de l'axe vertical = un miroir gauche-droite
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=1.2)   # tourne de 180° autour de l'axe horizontal = un miroir haut-bas, pivot à droite
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : une ligne jaune haute à droite et basse à gauche sert de « flèche » — `flip(axis=UP)` la retourne de 180° autour de l'axe vertical et la ligne devient haute à gauche/basse à droite (**gauche-droite** échangés) ; puis `flip(axis=RIGHT, about_point=RIGHT * 2)` la retourne de 180° autour de l'axe horizontal avec le pivot à droite, donc la ligne revient en haute à droite/basse à gauche, mais toute la ligne est décalée vers la droite parce que le pivot est à droite. Les deux étapes rendent évident que « axis est l'axe de rotation ».

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> Remarque : `axis=UP` est un miroir **gauche-droite** et `axis=RIGHT` est un miroir **haut-bas** — ne le lisez pas comme « le bord vers lequel pointe `axis` est celui qui se retourne » ; c'est l'axe de rotation (tourner d'un demi-tour autour d'un axe vertical échange naturellement la gauche et la droite). Pour donner un reflet à un texte (le retourner verticalement), utilisez `flip(axis=RIGHT)`.

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `factor` | `float` | — | facteur d'étirement dans cette direction (ne préserve pas le rapport d'aspect) |
| `dim` | `int` | — | **uniquement** `0`=x, `1`=y, `2`=z |
| `about_point` | point ou `None` (mot-clé) | `None` | point de référence ; `None` utilise son propre centre |
| `about_edge` | vecteur ou `None` (mot-clé) | `None` | bord de référence |
| `point` | point | — | `stretch_about_point` uniquement : le point qui reste fixe (forme en argument positionnel) |

> **Renvoie** : `self`. `stretch_about_point(factor, dim, point)` est la forme en argument positionnel de `stretch(factor, dim, about_point=point)`. C'est ce qui sous-tend des méthodes telles que `stretch_to_fit_width`.

#### Exemple : étirement selon une seule dimension avec `stretch`

Le carré violet est d'abord étiré de 2,2× horizontalement, puis écrasé de moitié verticalement autour de l'origine, et enfin étiré vers la droite avec `stretch_about_point`, en gardant l'extrémité gauche fixe.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Line, Arrow, Dot,
    BLUE, GREEN, YELLOW, PURPLE, RED,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DEGREES, PI, FadeIn, Rotate,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # carré violet
        self.add(sq)   # l'ajoute à la scène
        win.play(sq.animate.stretch(2.2, 0), run_time=1.2)   # étire horizontalement uniquement : dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=1.2)   # écrasement selon dim=1, autour de l'origine
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=1.2)   # étire vers la droite, extrémité gauche fixe
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le carré violet est étiré une dimension à la fois — `stretch(2.2, 0)` l'agrandit de 2,2× en x uniquement (il devient une barre plate) ; `stretch(0.5, 1, about_point=ORIGIN)` l'écrase de moitié en y, avec l'**origine** comme pivot (le bord inférieur du carré remonte) ; `stretch_about_point(1.8, 0, sq.get_left())` utilise le bord gauche comme point fixe et étire vers la droite, fixant l'extrémité gauche du carré sur place. Une seule dimension bouge pendant tout le processus et l'autre reste parfaitement immobile — c'est la différence essentielle avec `scale`.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> Remarque : `stretch` **ne préserve pas le rapport d'aspect**, contrairement à `scale` ; pour des ajustements à une taille cible tels que « la largeur devient 5 », utilisez `stretch_to_fit_width` / `scale_to_fit_width` (voir [04b — Mise à l'échelle, rotation et étirement (avancé)](04b-Mise-à-l-échelle-rotation-et-étirement-avancé.md)). `dim` est un axe absolu (`0`/`1`/`2`), donc étirer un objet tourné tire toujours selon l'axe des coordonnées du monde et le déforme.

---

Voir aussi : [Mise à l'échelle, rotation et étirement (avancé)](04b-Mise-à-l-échelle-rotation-et-étirement-avancé.md) · [Positionnement](02-Positionnement.md)