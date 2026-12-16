# Cœur de transformation : transformer A en B

Il existe trois façons principales d'interpoler un objet vers un autre :

- le morphisme d'objet complet `Transform`
- la passation `ReplacementTransform`
- le « modifier d'abord la cible, puis jouer » `MoveToTarget`

Pour les façons qui n'écrivent pas de cible à la main, voir [Transformations pilotées par méthode et par fonction](02-Transformations-pilotées-par-méthode-et-fonction.md).

## Paramètres

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

**Interpole** l'ensemble de points de `mobject` vers `target_mobject` (en complétant automatiquement le nombre de points / sous-objets si nécessaire). À la fin, `mobject` reste dans la scène et ressemble déjà à la cible ; `target_mobject` n'est pas ajouté à la scène par défaut.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet source en cours de morphisme (modifié sur place) |
| `target_mobject` | `Mobject` | — (**requis, aucun défaut**) | la cible du morphisme. Le `Transform` propre à RTM **doit être passé explicitement** (il n'y a pas de défaut `=None`) |
| `path_func` | `Callable \| None` | `None` | une fonction de chemin personnalisée `(start_pts, end_pts, alpha) -> pts`, voir `manim.utils.paths` |
| `path_arc` | `float` | `0` | angle d'arc (radians) ; `>0` correspond au sens antihoraire |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | axe de rotation de l'arc (utilisé en 3D) ; lorsque vaut `None`, il est traité en interne comme `[0,0,1]` |
| `path_arc_centers` | `Point3DLike \| None` | `None` | centres des arcs ; lorsqu'ils sont fournis et que `path_func` ne l'est pas, un chemin `path_along_circles` est généré automatiquement |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True` : à la fin, remplace `mobject` par `target_mobject` (la cible reste dans la scène) |
| `**kwargs` | … | — | paramètres communs d'`Animation` (`run_time`, `rate_func`…) |

> **Retourne** : une instance `Transform` (sous-classe de `Transform(Animation)`).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

Le même morphisme que `Transform`, mais avec `replace_mobject_with_target_in_scene` fixé à `True` : **à la fin, l'objet source disparaît et la cible prend la main sur la scène**. Le premier choix pour les démonstrations de formules / le remplacement de concepts.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet source du morphisme |
| `target_mobject` | `Mobject` | — (requis) | la cible du morphisme ; elle reste dans la scène à la fin |
| `**kwargs` | … | — | tous transmis à `Transform` (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — le passer explicitement écrase le défaut `True` — et les paramètres communs d'`Animation`) |

> **Retourne** : une instance `ReplacementTransform` (sous-classe de `ReplacementTransform(Transform)`).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

Transforme `mobject` en `mobject.target` — la copie que vous avez modifiée à la main après `generate_target` ; la syntaxe `.animate` n'en est qu'un raccourci.

**Les deux versions échouent lorsque `target` est absent, mais elles échouent différemment** :

- La version ManimCE lève une `ValueError` lors de la construction.
- La version propre à RTM teste `hasattr(mobject, "target")`, et `Mobject` **possède d'origine un attribut `.target` dont la valeur est `None`**. Si vous n'avez pas appelé `generate_target`, il renvoie `None`, donc la construction ne lève rien — mais `begin` lève `AttributeError: 'NoneType' object has no attribute 'copy'`.

**Appelez `generate_target` avant de jouer** et les deux versions sont stables.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | vous devez d'abord appeler `generate_target()` et définir `mobject.target` |
| `**kwargs` | … | — | transmet les paramètres communs de `Transform` / `Animation` |

> **Retourne** : une instance `MoveToTarget` (sous-classe de `MoveToTarget(Transform)`).

## Exemples

#### Exemple : Transform / ReplacementTransform / MoveToTarget

Exemple propre à la page (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`) : un segment pour chacun du chemin en arc `path_arc` de `Transform` et d'un `path_func` personnalisé, du « la source disparaît, la cible prend la main » de `ReplacementTransform`, et du flux `generate_target()` de `MoveToTarget`. La source et la cible diffèrent par la forme / la position / la couleur, de sorte que vous voyez exactement ce qui change à chaque étape.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform : chaque paramètre documenté est passé explicitement ; source et cible diffèrent par la forme / la position / la couleur ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # interpolation de l'ensemble de points plus un chemin en arc
            Transform(sq, circ,                                     # paramètres mobject / target_mobject ✓
                      path_func=None,                               # paramètre path_func=None ✓ (l'étape suivante le remplace par une fonction personnalisée)
                      path_arc=PI / 2,                              # paramètre path_arc ✓ (non défaut 0 : suit un arc de 90°)
                      path_arc_axis=OUT,                            # paramètre path_arc_axis ✓ (toujours l'axe z en 2D)
                      path_arc_centers=None,                        # paramètre path_arc_centers ✓ (voir « Non démontré »)
                      replace_mobject_with_target_in_scene=False,   # paramètre ✓ (défaut ; à la fin la source reste dans la scène)
                      run_time=2.4),                                # paramètres run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. path_func de Transform : un chemin d'interpolation personnalisé ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # les points interpolés montent en arc le long du chemin personnalisé, puis redescendent
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform : à la fin la source disparaît et la cible prend la main sur la scène ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # placer d'abord l'objet source dans la scène
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget : appeler generate_target() pour définir .target d'abord, puis jouer ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # paramètre mobject.target ✓ (définir d'abord l'état cible)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : quatre segments.

- Le premier segment transforme un carré bleu le long d'un arc de 90° en un cercle vert (`path_arc=PI/2` ; la forme / la position / la couleur changent toutes, et à la fin le carré reste sur place avec la forme du cercle).
- Le second segment remplace la fonction par le `path_func=arc_up` personnalisé : tandis que le carré devient un triangle, chaque point interpolé monte en arc puis redescend.
- Le troisième segment utilise `ReplacementTransform` pour transformer le texte `left` de gauche en texte `right` de droite — la source disparaît simplement et la cible prend la main.
- Le quatrième segment appelle `generate_target()` pour définir l'état cible (décalage de trois unités vers la droite, échelle 1,6x, remplissage vert), puis joue `MoveToTarget` en une seule fois.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> Remarque : dans l'exemple, `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` sont importés depuis `real_time_manim.vulkan_bind` — RTM possède sa propre implémentation de ce groupe de transformations de base ; `FadeIn` / `FadeOut` / `Create` et `Wait` (la version RTM) viennent aussi de `vulkan_bind`, tandis que les classes d'animation ordinaires viennent de `real_time_manim`.
>
> - à la fin de `Transform`, l'objet source est toujours dans la scène, mais il ressemble désormais à la cible.
> - pour obtenir l'effet « remplacement », passez explicitement `replace_mobject_with_target_in_scene=True` ou utilisez simplement `ReplacementTransform` directement.

Voir aussi : [Transformations pilotées par méthode et par fonction](02-Transformations-pilotées-par-méthode-et-fonction.md) · [Transformations d'échange / de copie](04-Transformations-de-permutation-copie.md) · [Transformations de fondu sortant / entrant](05-Transformations-par-fondu-de-sortie-fondu-d-entrée.md)