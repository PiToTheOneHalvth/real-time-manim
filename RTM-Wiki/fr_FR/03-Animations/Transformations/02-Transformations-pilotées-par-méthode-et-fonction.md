# Transformations pilotées par méthode et fonction

Au lieu d'écrire une cible à la main, vous transformez directement « appeler une méthode / fonction » en animation : elle copie l'objet, exécute l'appel sur la copie, puis interpole l'original vers celle-ci. Une étape de moins que `Transform` (« configurer d'abord la cible »).

## Paramètres

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

Transforme « appeler une méthode de mobject » en animation : en interne, il copie l'objet, exécute `method(*args)` sur la copie pour obtenir la cible, puis interpole l'original vers celle-ci. **Vous devez passer une méthode liée, et la méthode doit renvoyer un mobject** ; écrire `sq.shift(RIGHT)` (déjà appelé) lève `ValueError`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `method` | `Callable` (une méthode liée) | — (requis) | p. ex. `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | tout type | — | arguments positionnels transmis à la méthode ; **le dernier emplacement peut contenir un dict**, qui est traité comme les arguments nommés de la méthode |
| `**kwargs` | … | — | transmis à `Transform`/`Animation` (`run_time`, `rate_func`, `path_arc`…) |

> **Renvoie** : une instance de `ApplyMethod` (sous-classe de `ApplyMethod(Transform)`).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

Transforme toute **fonction pure** `mobject copy -> mobject` en animation (plus de liberté qu'avec `ApplyMethod`) ; si la valeur de retour n'est pas un `Mobject`, cela lève `TypeError`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (requis) | prend une copie du mobject et renvoie un nouveau mobject |
| `mobject` | `Mobject` | — (requis) | l'objet en cours de transformation |
| `**kwargs` | … | — | paramètres courants de `Transform`/`Animation` |

> **Renvoie** : une instance de `ApplyFunction` (sous-classe de `ApplyFunction(Transform)`).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

Applique une fonction `point -> point` à **chaque point** (appelle en interne `mobject.apply_function`), pour déformer / courber des formes.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (requis) | coordonnée -> coordonnée |
| `mobject` | `Mobject` | — (requis) | l'objet en cours de transformation |
| `run_time` | `float` | `3.0` | durée (constante `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | paramètres courants de `Transform`/`Animation` |

> **Renvoie** : une instance de `ApplyPointwiseFunction` (sous-classe de `ApplyPointwiseFunction(ApplyMethod)` ← `Transform`).

## Exemples

#### Exemple : ApplyMethod / ApplyFunction / ApplyPointwiseFunction

L'exemple propre à cette page (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) couvre quatre usages :

- `ApplyMethod`, deux segments : une méthode liée + un argument positionnel + transmission de `run_time` / `path_arc` / `rate_func` ; un dict dans le dernier emplacement de `*args` comme argument nommé de la méthode `{'about_edge': UP}`.
- `ApplyPointwiseFunction`, un segment : déformation point par point en une onde, `run_time=1.5` remplaçant la valeur par défaut 3.0.
- `ApplyFunction`, un segment : une fonction pure, copie -> nouvel objet.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    ApplyFunction, ApplyMethod, ApplyPointwiseFunction,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction ne figurent pas dans la liste d'export de RTM ;
# importez-les depuis real_time_manim (= la version native ManimCE fournie) ; testé et win.play les joue correctement
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod : une méthode liée + un argument positionnel + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.8, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(m), run_time=1.0)
        win.play(                                   # « appeler une méthode » transformé en animation
            ApplyMethod(m.shift, RIGHT * 4.5,       # paramètres method + *args ✓ (méthode liée + argument positionnel)
                        run_time=1.8,               # paramètre run_time ✓
                        path_arc=0.6,               # paramètre path_arc ✓ (**kwargs transmis à Transform)
                        rate_func=smooth),          # paramètre rate_func ✓
            run_time=1.8,
        )
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. ApplyMethod : un dict dans le dernier emplacement de *args est traité comme les arguments nommés de la méthode ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(                                   # mise à l'échelle avec le bord supérieur fixe (about_edge=UP ne s'applique qu'à la copie)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.7),
            run_time=1.7,
        )
        win.play(FadeOut(lab2), run_time=1.0)

        # --- 3. ApplyPointwiseFunction : chaque point suit son propre chemin ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(                                   # chaque point se décale horizontalement selon sa propre coordonnée y -> le carré se transforme en onde
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=2.4),    # paramètre run_time ✓ (défaut 3.0)
            run_time=2.4,
        )
        win.play(FadeOut(lab3), run_time=1.0)

        # --- 4. ApplyFunction : toute fonction pure (copie -> nouvel objet) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(                                   # fonction pure : prend la copie et renvoie un nouvel objet
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.8),
            run_time=1.8,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02_Method_and_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Method-and-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : le même carré bleu est « transformé en une autre forme » de quatre manières différentes.

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` le translate vers la droite le long d'un arc de 0,6 radian.
- (2) puis `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` le redimensionne avec le bord supérieur fixe (le dernier dict est transmis tel quel à `scale`).
- (3) `ApplyPointwiseFunction` décale chaque point horizontalement selon sa propre coordonnée y, transformant le carré en onde.
- (4) enfin, la fonction pure d'`ApplyFunction` redimensionne la copie à 0,6× et la rend verte.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> Remarque : `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` ne figurent **pas dans la liste d'export de RTM** ; importez-les directement depuis `real_time_manim`, et `win.play(...)` les joue sans problème lors des tests.
>
> - n'écrivez pas l'argument de `ApplyMethod` sous la forme `sq.shift(RIGHT)` — il s'agit d'une valeur de retour déjà appelée, et non d'une méthode liée, ce qui lève `ValueError` ; `m.shift` (sans parenthèses) est la bonne forme.
> - la valeur par défaut de `run_time` pour `ApplyPointwiseFunction` est 3,0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`), nettement plus longue que celle des autres animations ; l'exemple la remplace explicitement par 1,5.

Voir aussi : [Transform de base](01-Cœur-de-transformation-transformer-A-en-B.md) · [Autres transformations pilotées par fonction](02b-Autres-transformations-pilotées-par-fonction-centre-complexe-matrice.md) · [Sauvegarde de l'état / style sur place](03-Enregistrement-de-l-état-style-sur-place-Restore-ScaleInPlace.md)