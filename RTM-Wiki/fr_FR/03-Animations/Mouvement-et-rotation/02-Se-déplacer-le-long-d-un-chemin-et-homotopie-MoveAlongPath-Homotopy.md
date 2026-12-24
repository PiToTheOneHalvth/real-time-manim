# Se déplacer le long d'un chemin et homotopie (MoveAlongPath / Homotopy)

Les deux classes principales du manuel « 7.2 Move along a path » et « 7.3 Homotopy (pointwise function driven) » : l'une fait avancer un objet proportionnellement le long d'un chemin vectoriel, l'autre remappe toute la forme point par point avec `(x, y, z, t) -> (x', y', z')`.

Les deux classes sont vérifiées comme rendables (elles passent par l'implémentation native RTM), et les deux exemples ont chacun leur propre clip. Les trois autres classes de la même section sont dans [Plus de classes d'homotopie](02b-Les-classes-d-homotopie-restantes-Smoothed-Complex-PhaseFlow.md).

## Paramètres

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

Hérite de `MoveAlongPath(Animation)`, depuis `animation/movement.py`. Elle fait avancer un objet **proportionnellement le long du chemin d'un autre VMobject** (à chaque image elle prend `path.point_from_proportion(rate_func(alpha))` et effectue un `move_to`) ; c'est la réponse standard pour « un point qui trace une trajectoire » et « un objet qui se déplace le long d'une courbe ».

Remarque : elle ne déplace que la position, elle ne change pas l'orientation.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet déplacé |
| `path` | `VMobject` | — | le chemin. **accepte** uniquement les objets vectoriels : `Line`, `Arc`, `Circle`, un `VMobject` personnalisé… |
| `suspend_mobject_updating` | `bool` | `False` | s'il faut suspendre les updaters (garder `False` lorsque le chemin a besoin d'updaters ; avec un chemin qui n'en a aucun, `True`/`False` donnent le même résultat) |
| `**kwargs` | `Any` | — | paramètres communs d'`Animation` (`run_time`, `rate_func`, `lag_ratio`…) |

> **Retourne** : `Animation` (à passer à `play` pour la jouer).

#### Exemple : un point orange fait un tour sur un chemin circulaire dessiné

Un chemin circulaire gris est d'abord dessiné (afin que la trajectoire soit visible), puis un point orange parcourt un tour complet le long de celui-ci à vitesse constante.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # chemin circulaire gris
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # point orange au point de départ
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # fait apparaître l'étiquette et le point
        win.play(Create(path, run_time=1.5, rate_func=linear))   # dessine le chemin (afin que la trajectoire soit visible)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # paramètres "path / run_time / rate_func"
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il utilise d'abord `Create` pour dessiner le chemin circulaire gris lui-même, puis `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` déplace le point orange sur la trajectoire à chaque image en prenant `path.point_from_proportion(alpha)` — seule la position bouge, l'orientation ne change pas. `rate_func=linear` rend le tour complet régulier.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> Remarque :
>
> - `rate_func` décide directement de la courbe de vitesse le long du chemin : `linear` est une vitesse constante, `smooth` est lent aux deux extrémités et rapide au milieu.
> - Changez la forme du chemin et le point suivant échantillonné change avec elle, ce qui explique pourquoi un chemin a du sens en tant que ligne de trajectoire visible.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Hérite de `Homotopy(Animation)`, depuis `animation/movement.py`. Elle **remappe toute la forme point par point** à travers la fonction que vous fournissez, `(x, y, z, t) -> (x', y', z')`, avec `t` allant de 0 à 1.

Elle peut produire des déformations continues de tout le corps telles que « un bloc poussé en vague » ou « de la gelée qui s'écoule ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | reçoit les anciennes coordonnées et le temps, renvoie les nouvelles coordonnées. **accepte** toute fonction à quatre arguments (par ex. `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | l'objet déformé (recalculé à chaque image à partir d'une copie de l'état initial) |
| `run_time` | `float` | `3` | durée (secondes) |
| `apply_function_kwargs` | `dict \| None` | `None` | paramètres transmis à `Mobject.apply_function` (par ex. `about_point` / `about_edge`). Déjà acceptés et transmis (complété le 2026-10-16, test `tests/test_gap_transform_motion.py`) : une clé illégale lève une `TypeError` à la construction ; lorsqu'il n'est pas passé, le comportement est identique bit pour bit à l'ancien |
| `**kwargs` | `Any` | — | paramètres communs d'`Animation` (`rate_func`…) |

> **Retourne** : `Animation` (à passer à `play` pour la jouer).

#### Exemple : un rectangle remappé point par point en bande ondulante

Un rectangle jaune est remappé image par image par `wave(x, y, z, t)` sur 2 secondes pour devenir une bande ondulante.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # rectangle jaune
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # fait apparaître l'étiquette et le rectangle

        def wave(x, y, z, t):   # paramètre "homotopy" : (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # paramètres "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` remappe chaque sommet du rectangle image par image à travers `wave(x, y, z, t)` sur 2 secondes — une sinusoïde qui varie avec `x` et le temps est ajoutée le long de `y`, de sorte que le rectangle devient une bande ondulante qui oscille d'avant en arrière.

`t` va de 0 à 1 et la fonction ne laisse aucun déplacement résiduel, elle revient donc à sa forme d'origine à la fin.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> Remarque : `Homotopy` recalcule chaque image à partir d'une **copie de l'état initial**, ne vous attendez donc pas à ce qu'elle « s'arrête dans un état intermédiaire » à la fin ; pour la version lissée (qui appelle `make_smooth()` à chaque image), voir `SmoothedVectorizedHomotopy` dans [Plus de classes d'homotopie](02b-Les-classes-d-homotopie-restantes-Smoothed-Complex-PhaseFlow.md).

---

Voir aussi : [Animations de rotation](01-Animations-de-rotation-Rotate-et-Rotating.md) · [Plus de classes d'homotopie](02b-Les-classes-d-homotopie-restantes-Smoothed-Complex-PhaseFlow.md) · [Animations d'updater](../Animations-avec-updater/01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md)