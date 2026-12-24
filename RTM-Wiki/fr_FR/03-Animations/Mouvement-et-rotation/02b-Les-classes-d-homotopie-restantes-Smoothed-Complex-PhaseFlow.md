# Les classes d'homotopie restantes : Smoothed / Complex / PhaseFlow

Les trois classes de la section « 7.3 Homotopy » du manuel autres que `Homotopy` : un remappage ponctuel lissé, un pilotage par fonction complexe et un champ de vecteurs qui accumule le déplacement.

Les trois classes ont été vérifiées comme rendables (signatures copiées du manuel, source `animation/movement.py`), et les trois exemples disposent chacun de leur propre clip. `SmoothedVectorizedHomotopy` nécessite un contournement de bug amont en rendu classique en ligne de commande (voir l'exemple et la remarque).

## Paramètres

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Hérite de `SmoothedVectorizedHomotopy(Homotopy)` (**aucun `__init__` propre**, la signature est entièrement héritée de `Homotopy`), depuis `animation/movement.py` (pas de docstring ; organisé à partir de la source). S'utilise comme `Homotopy`, mais appelle `make_smooth()` sur le résultat à chaque image pour garder la courbe lisse (valable uniquement pour `VMobject`, sinon un `assert` échoue).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | prend en entrée les anciennes coordonnées et le temps, produit les nouvelles coordonnées (identique à `Homotopy`). **accepte** toute fonction à quatre arguments |
| `mobject` | `Mobject` | — | l'objet en cours de déformation, **doit être un `VMobject`** (un objet vectoriel) |
| `run_time` | `float` | `3` | durée (secondes) |
| `apply_function_kwargs` | `dict \| None` | `None` | paramètres transmis à `Mobject.apply_function`. Corrigé (2026-10-16, test `tests/test_gap_transform_motion.py`) : la cause réelle était que `VMobject.apply_function` en amont déclarait `about_point` / `about_edge` sans les transmettre à la classe parente (vrai sur toute la période 0.19-0.21), et RTM le corrige par une modification d'une ligne dans la copie embarquée, plus un correctif d'exécution idempotent (qui prend aussi effet pour un manim externe déjà importé) |
| `**kwargs` | `Any` | — | paramètres communs à `Animation` (`rate_func`…) |

> **Renvoie** : `Animation` (à passer à `play` pour la lancer).

#### Exemple : un cercle écrasé puis étiré en douceur

Un cercle bleu est transformé point par point par `squash(x, y, z, t)` : il s'étire selon x et s'écrase selon y à mesure que `t` avance, et son contour reste lisse tout du long.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # cercle bleu
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # faire apparaître l'étiquette et le cercle

        def squash(x, y, z, t):   # paramètre "homotopy" : étirer x, écraser y
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `squash(x, y, z, t)` transforme chaque point en `(x*(1+0.9t), y*(1-0.45t))` — sur 1,8 seconde, le cercle bleu s'étire latéralement jusqu'à 1,9 fois sa taille tout en étant écrasé à la moitié de sa hauteur.

`SmoothedVectorizedHomotopy` appelle `make_smooth()` sur le résultat à chaque image, de sorte que le contour reste une courbe lisse pendant l'étirement et ne développe jamais de coins.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> Remarque : dans manim 0.21 en amont, `SmoothedVectorizedHomotopy.interpolate_submobject` utilise `VMobject` sans l'importer, donc avec un manim classique la première interpolation lève `NameError` ; ajouter `movement.VMobject = VMobject` corrige cela (le `compat.py` de RTM embarque déjà ce correctif, et l'exemple se rend correctement).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

Hérite de `ComplexHomotopy(Homotopy)`, depuis `animation/movement.py`. Il décrit la déformation à l'aide d'une fonction complexe `C × [0,1] -> C` : en interne, il traite `(x, y)` comme le nombre complexe `z`, calcule `complex_homotopy(complex(x, y), t)` puis prend les parties réelle et imaginaire (la coordonnée `z` est inchangée).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | prend en entrée un nombre complexe et le temps, produit un nouveau nombre complexe. **accepte** par ex. `lambda z, t: z * np.exp(1j * t * PI / 2)` (une rotation dans le plan complexe) |
| `mobject` | `Mobject` | — | l'objet en cours de déformation |
| `**kwargs` | `Any` | — | les paramètres `run_time=3`, `apply_function_kwargs` de `Homotopy`, et les paramètres communs à `Animation` |

> **Renvoie** : `Animation` (à passer à `play` pour la lancer).

#### Exemple : la multiplication par e^(i*t*PI/2) le fait tourner de 90° sur place dans le plan complexe

Chaque point du carré rouge est traité comme un nombre complexe ; après multiplication par le facteur de rotation, il tourne de 90° sur place.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # carré rouge
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # faire apparaître l'étiquette et le carré
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # paramètre "complex_homotopy" (rotation dans le plan complexe)
                                 run_time=2.9))
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : `lambda z, t: z * np.exp(1j * t * np.pi / 2)` revient à « multiplier un nombre complexe par un nombre de module 1 dont l'argument croît de 0 à PI/2 avec `t` », ce qui équivaut géométriquement à faire tourner chaque point de 90° dans le sens antihoraire autour de l'origine.

En 1,8 seconde, le carré rouge effectue sa rotation de 90° sur place, et la coordonnée `z` (perpendiculaire à la page) n'est pas affectée.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

Hérite de `PhaseFlow(Animation)`, depuis `animation/movement.py` (pas de docstring ; organisé à partir de la source). Il **accumule le déplacement image par image** le long du champ de vecteurs `function(point) -> velocity` (déplacement par image `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), ce qui fait se déplacer une forme le long du flot de phase.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | le champ de vecteurs : prend en entrée un point, produit une vitesse. **accepte** par ex. `lambda p: np.array([-p[1], p[0], 0])` (un champ tournant autour de l'origine) |
| `mobject` | `Mobject` | — | l'objet poussé |
| `virtual_time` | `float` | `1` | multiplicateur de déplacement |
| `suspend_mobject_updating` | `bool` | `False` | s'il faut suspendre les updaters (dans une scène sans updater, `True`/`False` donnent le même résultat) |
| `rate_func` | `Callable` | `linear` | fonction de progression |
| `**kwargs` | `Any` | — | paramètres communs à `Animation` |

> **Renvoie** : `Animation` (à passer à `play` pour la lancer).

#### Exemple : un point poussé par un champ de vecteurs pour tracer un arc autour d'un centre

Un point gris est poussé par un champ de vecteurs tournant pour tracer un arc autour d'un point central en bas à gauche.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # le point poussé par le champ de vecteurs
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # le centre de rotation du champ de vecteurs
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # faire apparaître l'étiquette et les points
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # paramètre "function" (le champ de vecteurs)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # paramètre "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le champ de vecteurs `lambda p: [-p[1]-1.3, p[0], 0]` est le champ de « rotation dans le sens antihoraire autour du point `(-1.3, 0)` » — `PhaseFlow` intègre un petit pas à la vitesse courante à chaque image, et le point gris est poussé pour tracer un arc autour du point central gris en dessous.

`virtual_time=1.2` est le multiplicateur de pas (plus grand = plus rapide), et `rate_func=linear` maintient toute l'exécution à un rythme constant.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

Non démontré :

- `apply_function_kwargs` de `SmoothedVectorizedHomotopy` — corrigé et utilisable (2026-10-16, test `tests/test_gap_transform_motion.py`) ; avec la valeur par défaut `None`, l'image correspond à l'ancienne version, donc cette page n'a pas de clip séparé pour ce point.
- `suspend_mobject_updating` de `PhaseFlow` — pas de vidéo : dans une scène sans updaters, passer `True`/`False` donne exactement le même résultat (`PhaseFlow` n'a aucun paramètre `apply_function_kwargs`, voir sa ligne `**kwargs`).

---

Voir aussi : [Le long d'un chemin et Homotopy](02-Se-déplacer-le-long-d-un-chemin-et-homotopie-MoveAlongPath-Homotopy.md) · [Animations de rotation](01-Animations-de-rotation-Rotate-et-Rotating.md)