# Transformations par fondu de sortie / fondu d'entrée

La transformation « on remplace tout » où la source disparaît en fondu et la cible apparaît en fondu — pratique lorsque les formes diffèrent beaucoup et qu'un `Transform` produirait un rendu brouillon. Cette page couvre aussi `TransformAnimations`, qui interpole **deux animations elles-mêmes** l'une dans l'autre.

## Paramètres

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**La source disparaît en fondu pendant que la cible apparaît en fondu**, et la cible est étirée / mise à l'échelle à la taille de la source puis restaurée ; à la fin, la source retrouve sa forme d'origine et est retirée, et la cible rejoint la scène.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | la source (restaurée puis retirée de la scène à la fin) |
| `target_mobject` | `Mobject` | — (requis) | la cible (ajoutée à la scène à la fin) |
| `stretch` | `bool` | `True` | s'il faut étirer la cible à la taille de la source |
| `dim_to_match` | `int` | `1` | utilisé lorsque `stretch=False` : `0/1/2` correspondent à la longueur selon x/y/z respectivement |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Renvoie** : une instance de `FadeTransform` (sous-classe de `FadeTransform(Transform)`).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

Identique à `FadeTransform`, mais il **effectue un fondu croisé submobject par submobject** (les submobjects des deux côtés sont appariés un à un), plutôt que de remplacer l'ensemble — pour les cas où « la structure globale reste, seule chaque pièce est échangée ». À la construction, il appelle d'abord `align_submobjects` pour aligner les nombres des deux côtés.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | la source (restaurée puis retirée de la scène à la fin) |
| `target_mobject` | `Mobject` | — (requis) | la cible (ajoutée à la scène à la fin) |
| `stretch` | `bool` | `True` | s'il faut étirer la cible à la taille de la source |
| `dim_to_match` | `int` | `1` | utilisé lorsque `stretch=False` : `0/1/2` correspondent à la longueur selon x/y/z respectivement |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Renvoie** : une instance de `FadeTransformPieces`. **Depuis le 2026-10-16, le constructeur prend en charge `run_time=`** (`AnimationGroup` a gagné les paramètres `run_time=` / `group=`), donc `run_time` / `rate_func` peuvent aller dans le **constructeur** ou au **niveau du play**. L'exemple de cette page conserve la forme au niveau du play (les clips rendus correspondent à cette version), et les commentaires du code consignent cet historique.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

Interpole **deux animations elles-mêmes** l'une dans l'autre (il exécute `start_anim` et `end_anim` en même temps et transforme les ensembles de points de leurs deux mobjects l'un dans l'autre). La source est marquée `TODO, this may be deprecated` ; lorsque vous avez besoin d'une « transition entre animations », utilisez généralement `AnimationGroup` + `lag_ratio` ou `Succession`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (requis) | l'animation de départ |
| `end_anim` | `Animation` | — (requis) | l'animation de fin |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | une rate function qui resserre la progression au milieu |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | si omis, prend la plus grande des deux durées d'animation |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Renvoie** : une instance de `TransformAnimations` (sous-classe de `TransformAnimations(Transform)`).

## Exemples

#### Exemple : FadeTransform / FadeTransformPieces / TransformAnimations

Exemple propre à la page (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`) :

- deux combinaisons de `FadeTransform` : le défaut `stretch=True` ; et `stretch=False + dim_to_match=0` pour ne faire correspondre que la longueur selon x.
- `FadeTransformPieces` apparie les submobjects pièce par pièce (l'exemple passe `run_time` / `rate_func` au niveau du play — depuis le 2026-10-16, le `run_time=` du constructeur est aussi pris en charge, donc les deux formes sont équivalentes).
- `TransformAnimations` interpole l'une dans l'autre les deux sous-animations natives `MCreate` / `MFadeOut` (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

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
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
    Create as MCreate, FadeOut as MFadeOut, TransformAnimations,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations est une animation native de ManimCE (RTM ne l'a pas réécrite ; elle est exportée avec RTM) ;
# et elle a besoin de sous-animations natives (elle appelle set_run_time / starting_mobject), donc les sous-animations sont aussi importées sous des alias natifs
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. FadeTransform : la source disparaît en fondu pendant que la cible apparaît en fondu (et est étirée à la taille de la source) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # put the source object into the scene first
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # paramètres stretch / dim_to_match ✓
                          run_time=2.0),                               # paramètre run_time ✓
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=1.0)

        # --- 2. FadeTransform : dim_to_match n'a d'effet que lorsque stretch=False (0 = correspondance selon x) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # paramètres stretch=False / dim_to_match=0 ✓
                          run_time=2.0),
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=1.0)

        # --- 3. FadeTransformPieces : les submobjects sont appariés un par un et fondus en croisé ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        # remarque : l'exemple conserve l'ancienne forme - le FadeTransformPieces de RTM est un AnimationGroup,
        #     donc run_time / rate_func vont au niveau du play (depuis le 2026-10-16, le constructeur prend aussi run_time ; les deux fonctionnent).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # paramètres stretch / dim_to_match ✓
                 run_time=2.4,                                                    # paramètre run_time ✓ (niveau play)
                 rate_func=smooth)                                               # paramètre rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=1.0)

        # --- 4. TransformAnimations : les deux animations elles-mêmes s'interpolent l'une dans l'autre ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=2.4,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.2)
        win.play(                                   # les deux animations elles-mêmes s'interpolent l'une dans l'autre
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # paramètres start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # paramètre rate_func ✓ (non par défaut)
                                run_time=2.4),                      # paramètre run_time ✓ (non par défaut)
            run_time=2.4,
        )

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab4)), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_05_Fade_Through_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "05-Fade-Through-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

« Ce que fait ce code » : quatre segments.

- (1) un rectangle bleu effectue un fondu croisé vers un cercle vert — le fondu de sortie de la source et le fondu d'entrée de la cible se produisent en même temps, et la cible est d'abord étirée à la taille de la source puis restaurée (`stretch=True`).
- (2) en passant à `stretch=False + dim_to_match=0`, le triangle cible ne fait correspondre que la longueur selon x et conserve ses propres proportions de hauteur.
- (3) `FadeTransformPieces` échange « carré + cercle » contre « cercle + triangle » pièce par pièce — chaque submobject est apparié et fondu en croisé individuellement plutôt que de remplacer tout le groupe (`run_time` / `rate_func` vont au niveau du `play`, voir les commentaires de l'exemple).
- (4) `TransformAnimations` interpole l'une dans l'autre les animations `Create` et `FadeOut` elles-mêmes : le carré est dessiné pendant qu'il s'efface, la progression étant resserrée au milieu par `squish_rate_func`.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> Remarque : `FadeTransform` / `FadeTransformPieces` sont importés depuis `real_time_manim.vulkan_bind` (implémentation propre à RTM ; le fondu croisé fonctionne bien lors des tests).
>
> `TransformAnimations` est une animation native de ManimCE (RTM ne l'a pas réécrite ; elle est exportée avec `real_time_manim`), et ses sous-animations doivent utiliser la version native (elles ont besoin de `set_run_time` / `starting_mobject`), c'est pourquoi l'exemple importe `MCreate` / `MFadeOut` sous des alias.

Voir aussi : [Transformations de base](01-Cœur-de-transformation-transformer-A-en-B.md) · [Transformations d'échange / de copie](04-Transformations-de-permutation-copie.md) · [Style sur place : ShrinkToCenter / FadeToColor](03b-Style-sur-place-ShrinkToCenter-FadeToColor.md)