# Autres transformations pilotées par fonction (centre / complexe / matrice)

Les entrées avancées de la famille pilotée par fonction : le repositionnement en déplaçant uniquement le point central, une application conforme par une fonction complexe, et une transformation linéaire par une matrice.

## Paramètres

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

Applique une fonction `center -> center` au **point central** uniquement, puis fais un `move_to` de l'objet entier vers le résultat — utile pour les animations qui « repositionnent selon une règle » sans changer la forme.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (requis) | centre -> nouveau centre |
| `mobject` | `Mobject` | — (requis) | l'objet en cours de transformation |
| `**kwargs` | … | — | inclut `run_time=3.0` et les paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance de `ApplyPointwiseFunctionToCenter` (sous-classe de `ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

Applique la fonction complexe `z -> f(z)` à chaque point de l'objet (appelle en interne `mobject.apply_complex_function`) ; utile pour les applications conformes comme `exp`, la rotation et la mise à l'échelle. Elle définit aussi automatiquement l'arc du chemin de rotation à partir de `log(f(1)).imag`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (requis) | une application du plan complexe vers le plan complexe |
| `mobject` | `Mobject` | — (requis) | l'objet en cours de transformation |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance de `ApplyComplexFunction` (sous-classe de `ApplyComplexFunction(ApplyMethod)` ← `Transform`).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

Applique une matrice de transformation linéaire à l'objet (`2x2` ou `3x3` ; les `2x2` sont complétées en `3x3` automatiquement, les autres tailles lèvent `ValueError("Matrix has bad dimensions")`) ; utile pour le cisaillement, l'étirement et le miroir. La formule est `p' = (p - about_point) @ matrix.T + about_point`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (requis) | une matrice de transformation linéaire 2x2 ou 3x3 |
| `mobject` | `Mobject` | — (requis) | l'objet en cours de transformation |
| `about_point` | `np.ndarray` | `ORIGIN` | l'origine de la transformation |
| `**kwargs` | … | — | inclut `run_time=3.0` et les paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance de `ApplyMatrix` (sous-classe de `ApplyMatrix(ApplyPointwiseFunction)`).

## Exemples

#### Exemple : ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

Exemple propre à cette page (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`) : un segment par classe, avec `run_time` toujours passé explicitement :

- repositionnement du centre : `lambda c: c + UP * 2.2`, la forme reste en place.
- une application conforme par une fonction complexe : `lambda z: np.exp(z)`.
- une matrice de cisaillement 2x2 : `[[1, 1], [0, 2 / 3]]` plus l'ancre non par défaut `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
    ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter,
)
# Les trois classes ci-dessous ne figurent pas dans la liste d'export de RTM ; importez-les depuis real_time_manim avec le ManimCE fourni ; testées et fonctionnelles
# (le __init__ d'ApplyPointwiseFunctionToCenter est corrigé par real_time_manim.compat au moment de l'import)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ApplyPointwiseFunctionToCenter : seul le point central change, la forme reste en place ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(d), run_time=0.9)
        win.play(                                   # le centre est repositionné par la règle donnée
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=2.0),   # param run_time ✓ (défaut 3.0)
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=1.0)

        # --- 2. ApplyComplexFunction : une application conforme par une fonction complexe (relativement à ORIGIN) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # paramètres function + mobject ✓
                                      run_time=2.4), run_time=2.4)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ApplyMatrix : une transformation linéaire 2x2 autour d'une ancre personnalisée ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # param matrix ✓ (2x2 est complétée en 3x3 automatiquement)
                        about_point=DOWN * 2.6,      # param about_point ✓ (ORIGIN non par défaut)
                        run_time=2.3),               # param run_time ✓ (défaut 3.0)
            run_time=2.3,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # param win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02b_More_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02b-More-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : trois segments, chacun avec un type de transformation « pilotée par fonction ».

- (1) le centre du point jaune est repositionné par la règle `c + UP * 2.2` — le point lui-même n'est ni mis à l'échelle ni déformé, il se translate simplement vers le haut dans son ensemble.
- (2) le carré vert subit une application conforme `exp(z)` relativement à ORIGIN : les bords droits se courbent en arcs et l'ensemble s'étale vers le haut et vers la droite.
- (3) le texte `Hello` est transformé par la matrice de cisaillement `[[1, 1], [0, 2/3]]` — cisaillé horizontalement vers la droite, compressé verticalement — avec l'ancre au bas de l'image (`about_point=DOWN * 2.6`), de sorte que le texte se cisaille autour de son bas plutôt qu'autour de son centre.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> Remarque : aucune de ces trois classes ne figure dans la liste d'export de RTM ; importez-les simplement depuis `real_time_manim`.
>
> **`ApplyPointwiseFunctionToCenter` a un bug amont dans son constructeur dans ManimCE 0.21** (`super().__init__` ne transmet pas `mobject`, si bien que l'utiliser directement lève une `TypeError`) ; RTM le corrige automatiquement lorsque `real_time_manim.compat` est importé — c'est pourquoi le commentaire de l'exemple dit « corrigé par real_time_manim.compat au moment de l'import ».
>
> `ApplyMatrix` n'accepte que 2x2 / 3x3 ; toute autre taille lève `ValueError("Matrix has bad dimensions")`.

Non démontré : aucun — chaque paramètre visible des trois classes de cette page est montré explicitement.

Voir aussi : [Transformations pilotées par méthode et par fonction](02-Transformations-pilotées-par-méthode-et-fonction.md) · [Transform de base](01-Cœur-de-transformation-transformer-A-en-B.md) · [Sauvegarde d'état / style sur place](03-Enregistrement-de-l-état-style-sur-place-Restore-ScaleInPlace.md)