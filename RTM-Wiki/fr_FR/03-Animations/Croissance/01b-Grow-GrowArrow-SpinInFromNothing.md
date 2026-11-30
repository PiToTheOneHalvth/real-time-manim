# Grow : GrowArrow / SpinInFromNothing

Les deux spécialisations de la famille Grow : `GrowArrow` fait grandir une flèche de son début vers sa pointe, et `SpinInFromNothing` fait grandir un objet pendant qu'il tourne.

## Paramètres

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

La flèche **grandit de son début vers sa pointe** ; c'est la manière standard de faire apparaître des flèches et des vecteurs. L'état initial effectue `scale(0)` et `move_to(arrow.get_start)`, pris en charge par les canaux `_grow_scale` / `_grow_point` du moteur de rendu, de sorte que la pointe grandit toujours vers la direction cible. Hérite de `GrowArrow(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (requis) | l'objet flèche qui apparaît |
| `point_color` | `ParsableManimColor \| None` | `None` | couleur de départ ; `None` conserve la couleur propre à l'objet. **accepte** n'importe quelle couleur |
| `**kwargs` | `Any` | — | paramètres communs de `Animation` (`run_time=1.0`, `rate_func`…). N'est pas une sous-classe de `Transform`, donc `path_arc`/`path_func` sont avalés et ne font rien |

> **Renvoie** : une instance de `GrowArrow`.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

Grandit **depuis le centre en tournant** : l'implémentation de RTM écrit `_grow_rot = angle * alpha` dans le moteur de rendu et ne passe pas par une fonction de chemin. `angle` est la rotation supplémentaire totale pendant la croissance (`2*PI` = un tour complet). Hérite de `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (la chaîne native RTM).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet qui apparaît |
| `angle` | `float` | `PI / 2` | rotation supplémentaire totale pendant la croissance. **accepte** toute valeur en radians (`2*PI` un tour complet, `PI/2` seulement 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | couleur de départ ; `None` conserve la couleur propre à l'objet |
| `**kwargs` | `Any` | — | paramètres communs de `Animation`. La version native RTM **ne possède pas un tel paramètre `path_func`** (la rotation est effectuée par le canal `_grow_rot`, pas par interpolation de chemin), donc passer `path_func=` est simplement avalé par `**kwargs` et ne fait rien |

> **Renvoie** : une instance de `SpinInFromNothing`.

#### Exemple : une flèche qui grandit depuis son début / une apparition en rotation à deux angles

`GrowArrow` (`point_color=RED`, la flèche grandit de son début vers sa pointe) et `SpinInFromNothing` (`angle=2*PI` un tour complet supplémentaire + `point_color=BLUE`, mis en contraste avec la petite rotation à l'angle par défaut `angle=PI/2`).

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètre w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow : la flèche grandit de son début vers sa pointe ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # paramètre arrow
                      point_color=RED,              # paramètre point_color=RED (rougeâtre au début, redevient doré en grandissant)
                      run_time=1.7),                # paramètre **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing : grandit en tournant (angle différent de la valeur par défaut : un tour complet supplémentaire) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # paramètre mobject
                star,
                angle=2 * PI,                       # paramètre angle=2*PI (un tour complet supplémentaire pendant la croissance)
                point_color=BLUE,                   # paramètre point_color=BLUE
                run_time=1.9),                      # paramètre **kwargs(run_time)
            run_time=1.9,
        )
        # contraste : la petite rotation à l'angle par défaut PI/2
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # paramètre mobject
                ci,
                angle=PI / 2,                       # paramètre angle=PI/2 (= la valeur par défaut, seulement 90°)
                run_time=1.5),                      # paramètre **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : trois segments successifs.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` fait grandir la flèche dorée de son début à gauche vers sa pointe à droite, avec une touche de rouge au départ.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` fait grandir l'étoile violette pendant qu'elle effectue un tour complet supplémentaire, en partant d'une teinte bleutée.
- (3) Le groupe de contrôle `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` utilise l'angle par défaut et ne tourne que de 90° ; la différence du nombre de tours saute aux yeux.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> Remarque :
>
> - `angle` affecte seulement « combien elle tourne pendant la croissance » et non la pose finale (l'état final est toujours l'angle propre à l'objet).
> - Pour personnaliser le **chemin d'entrée** (arriver en suivant une courbe, etc.), notez que les `SpinInFromNothing` / `GrowArrow` propres à RTM **n'ont pas de `path_func`** (ce ne sont pas des sous-classes de `Transform`, donc il est avalé) ; utilisez plutôt `Transform(path_func=...)` ou `MoveAlongPath`.

Non illustré :

- `point_color=None` : pas de clip séparé (la valeur par défaut = conserve la couleur propre à l'objet).
- Un chemin `path_func` personnalisé : le `SpinInFromNothing` propre à RTM **ne possède pas un tel paramètre** (la rotation est effectuée par `_grow_rot`, pas par interpolation de chemin), donc le passer ne fait rien ; seule la version CE utilise `spiral_path(angle)` pour occuper `path_func`.

L'ancienne formulation dans la docstring des exemples suit la lignée CE ; le tableau des paramètres de cette page fait foi.

---

Voir aussi : [La famille Grow (Point / Center / Edge)](01-Grow-la-famille-Grow-depuis-un-point-un-centre-un-bord.md) · [Emphase et clignotement](../Mise-en-valeur-et-points-forts/01-Indicate-et-Flash-Indicate-Flash-Blink.md) · [Cœur de Transform](../Transformations/01-Cœur-de-transformation-transformer-A-en-B.md)