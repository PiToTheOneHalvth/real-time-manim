# Enregistrement de l'état / style sur place (Restore, ScaleInPlace)

La paire `save_state()` + `Restore` pour « tout casser, puis remettre en place », plus `ScaleInPlace`, l'animation de mise à l'échelle sur place dont le sens se lit le plus simplement.

## Paramètres

### Restore

```python
Restore(mobject, **kwargs)
```

Restaure l'objet à **l'état enregistré par le `save_state()` le plus récent** (position, taille, couleur, opacité…), souvent combiné avec `.animate` pour « tout casser, puis remettre en place ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | vous **devez avoir appelé** `mobject.save_state()` au préalable, sinon il restaure l'état par défaut |
| `**kwargs` | … | — | paramètres courants de `Transform`/`Animation` |

> **Retourne** : une instance `Restore` (sous-classe de `Restore(ApplyMethod)` ← `Transform`).

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

Un wrapper d'animation pour la mise à l'échelle sur place (équivalent à `ApplyMethod(m.scale, factor)`) ; son sens se lit plus simplement que `.animate.scale()`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet mis à l'échelle |
| `scale_factor` | `float` | — (requis) | le facteur d'échelle |
| `**kwargs` | … | — | paramètres courants de `Transform`/`Animation` |

> **Retourne** : une instance `ScaleInPlace` (sous-classe de `ScaleInPlace(ApplyMethod)` ← `Transform`).

## Exemples

#### Exemple : Restore / ScaleInPlace

Exemple propre à cette page (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`) : d'abord `sq.save_state()`, puis utilisation de `.animate` pour rendre le carré violet et l'agrandir, et `Restore` avec `run_time` / `rate_func` le remet en place ; `ScaleInPlace` utilise les deux facteurs non par défaut 1.8 / 0.6 pour montrer l'agrandissement et la réduction sur place.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace ne figurent pas dans la liste d'export de RTM ; importez-les depuis real_time_manim avec le ManimCE fourni ; testé et fonctionnel
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate pour tout casser ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # paramètre save_state() ✓ (le prérequis pour Restore)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # paramètre .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore : revenir au save_state() le plus récent ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # paramètre Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace : mise à l'échelle sur place, le facteur se lit simplement ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # paramètre scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # paramètre scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : il construit d'abord un carré bleu et appelle `save_state()` tant qu'il est encore « normal » ; puis utilise `.animate` pour le rendre violet et l'agrandir de 1.8x (la phase de dégradation) ; puis un seul `Restore(sq)` ramène le carré à sa taille, sa couleur et sa position archivées. Le troisième segment utilise `ScaleInPlace` sur un texte vert, d'abord en l'agrandissant de 1.8x puis en le réduisant à 0.6x — le facteur est écrit directement dans l'argument, si bien que vous ne calculez jamais vous-même la taille cible.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> Remarque : `Restore` ramène **le plus récent** instantané de `save_state()` — `save_state()` peut être appelé de nombreuses fois, chacun écrasant le précédent ; si vous oubliez d'appeler `save_state()` et appelez directement `Restore`, il restaure l'état par défaut de l'objet, ce qui donne l'impression que « rien ne s'est passé ».
>
> `Restore` / `ScaleInPlace` ne figurent pas dans la liste d'export de RTM ; importez-les simplement depuis `real_time_manim` — ils fonctionnent parfaitement lors des tests.

Non démontré : aucun — chaque paramètre visible des deux classes de cette page est montré explicitement.

Voir aussi : [Réduction et recoloration](03b-Style-sur-place-ShrinkToCenter-FadeToColor.md) · [Transformations pilotées par méthode et fonction](02-Transformations-pilotées-par-méthode-et-fonction.md) · [Transform de base](01-Cœur-de-transformation-transformer-A-en-B.md)