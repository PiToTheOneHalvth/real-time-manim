# Grow : la famille Grow (depuis un point / un centre / un bord)

Dans l’implémentation native RTM, toute la famille hérite de `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`, avec une signification commune : **croître depuis une taille nulle à un point donné**, en définissant éventuellement la couleur de départ sur `point_color`. Les trois membres ne diffèrent que par « l’endroit d’où elles croissent » : un point donné, le centre propre de l’objet, ou un bord de la boîte englobante.

## Paramètres

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

L’objet apparaît en étant mis à l’échelle depuis **un point donné** jusqu’à sa taille complète (l’état initial effectue `scale(0)` sur l’objet et `move_to(point)`) ; il s’agit de la forme générique de la famille, et `point` peut être une coordonnée ou un mobject.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l’objet qui apparaît |
| `point` | `Point3DLike` | — (requis) | l’origine de la croissance. **accepte** un tableau de coordonnées (par ex. `ORIGIN`) ou un mobject (son centre est pris) |
| `point_color` | `ParsableManimColor \| None` | `None` | couleur de départ ; `None` conserve la couleur propre de l’objet (aucune différence avec le fait de ne pas le passer). **accepte** n’importe quelle couleur |
| `**kwargs` | `Any` | — | paramètres communs à `Animation` (`run_time=1.0`, `rate_func`…). La famille Grow native RTM n’est **pas une sous-classe de `Transform`** : `path_arc` / `path_func` transmis sont absorbés par `**kwargs` et **ne font absolument rien** — pour personnaliser le chemin d’entrée, utilisez plutôt `Transform` ou `MoveAlongPath` (voir [Cœur de Transform](../Transformations/01-Cœur-de-transformation-transformer-A-en-B.md)) |

> **Renvoie** : une instance de `GrowFromPoint`.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

Croît depuis le **centre propre** de l’objet ; l’une des animations d’entrée les plus utilisées (elle paraît plus solide que `FadeIn`). `point` est fourni automatiquement à partir du centre.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l’objet qui apparaît |
| `point_color` | `ParsableManimColor \| None` | `None` | couleur de départ ; `None` conserve la couleur propre de l’objet |
| `**kwargs` | `Any` | — | identique à `GrowFromPoint` (`point` est fourni automatiquement à partir du centre) |

> **Renvoie** : une instance de `GrowFromCenter`.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

Croît à partir d’**un bord** de la boîte englobante de l’objet (le point critique dans la direction `edge`) ; pratique pour les diagrammes à barres et les étiquettes qui se déploient depuis un bord.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l’objet qui apparaît |
| `edge` | `Vector3DLike` | — (requis) | la direction du bord depuis laquelle croître. **accepte** des vecteurs de direction tels que `DOWN`/`RIGHT`/`UR` |
| `point_color` | `ParsableManimColor \| None` | `None` | couleur de départ ; `None` conserve la couleur propre de l’objet |
| `**kwargs` | `Any` | — | identique à `GrowFromPoint` |

> **Renvoie** : une instance de `GrowFromEdge`.

#### Exemple : trois origines de croissance, Point / Centre / Bord

`GrowFromPoint` (deux origines : la coordonnée `point=ORIGIN` et `point=un autre mobject` / `point_color=RED` et `BLUE`), `GrowFromCenter` (`point_color=GREEN`) et `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`).

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètre w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowFromPoint : croît depuis un point donné (point peut être une coordonnée ou un mobject) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=1.3)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.4)
        win.play(
            GrowFromPoint(                          # paramètre mobject=sq
                sq,
                ORIGIN,                              # paramètre point=ORIGIN (une coordonnée comme origine)
                point_color=RED,                     # paramètre point_color=RED (l'origine est rouge)
                run_time=1.3,                        # paramètre **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(
            GrowFromPoint(                          # paramètre mobject=tri
                tri,
                anchor,                              # paramètre point=un autre mobject (son centre est pris)
                point_color=BLUE,                    # paramètre point_color=BLUE
                run_time=1.3,                        # paramètre **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=0.5)

        # --- 2. GrowFromCenter : croît depuis le centre propre de l'objet ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=1.3)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            GrowFromCenter(                         # paramètre mobject
                ci,                                 # (point est fourni automatiquement à partir de son propre centre)
                point_color=GREEN,                  # paramètre point_color=GREEN
                run_time=1.3,                       # paramètre **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=0.5)

        # --- 3. GrowFromEdge : croît à partir d'un bord de la boîte englobante ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(
            GrowFromEdge(                           # paramètre mobject
                rect,
                RIGHT,                              # paramètre edge=RIGHT (croît à partir du bord droit)
                point_color=ORANGE,                 # paramètre point_color=ORANGE
                run_time=1.3,                       # paramètre **kwargs(run_time)
            ),
            run_time=1.3,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(l3, rect)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : trois segments successifs.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` fait croître le carré bleu depuis le centre de l’image (une coordonnée comme origine) avec un dégradé rouge ; puis `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` fait croître le triangle rouge depuis le point gris `anchor` (un mobject comme origine, son centre est pris).
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` fait croître le cercle vert depuis son propre centre.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` fait croître la barre orange à partir du bord droit de sa boîte englobante.

Entre les segments, l’étiquette et l’objet s’estompent ensemble, ce qui garde l’image propre.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> Remarque :
>
> - `point_color=None` (la valeur par défaut) est exactement équivalent à ne pas le passer, les deux conservant la couleur propre de l’objet ; si vous voulez l’effet « origine recolorée », donnez une couleur explicite.
> - Lorsque `point` est un mobject, son **centre** est pris ; ne passez donc pas un mobject qui n’a pas encore été positionné.

---

Voir aussi : [Flèches et croissance avec rotation](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Mise en évidence et clignotement](../Mise-en-valeur-et-points-forts/01-Indicate-et-Flash-Indicate-Flash-Blink.md) · [Cœur de Transform](../Transformations/01-Cœur-de-transformation-transformer-A-en-B.md)