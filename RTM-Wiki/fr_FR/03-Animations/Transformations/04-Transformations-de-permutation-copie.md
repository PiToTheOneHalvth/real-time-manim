# Transformations de permutation / copie

Cette page couvre trois types de transformations :

- la transformation « copie », qui laisse l'original intact (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, qui échangent deux objets le long d'un arc
- `CyclicReplace` / `Swap`, qui font tourner plusieurs objets dans les emplacements les uns des autres

## Paramètres

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**Laisse l'original immobile** et amène `target_mobject` à s'aligner d'abord sur la forme de l'original, puis à interpoler vers sa propre forme et sa propre position ; visuellement, cela donne l'impression qu'« une copie évolue à partir de l'original ». Un objet cible qui n'est pas dans la scène est ajouté automatiquement.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet source, **laissé inchangé** |
| `target_mobject` | `Mobject` | — (requis) | l'objet cible ; il est ajouté à la scène et métamorphosé |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance de `TransformFromCopy` (sous-classe de `TransformFromCopy(Transform)`).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

Force les points à se déplacer vers la position cible le long d'un **demi-arc horaire / antihoraire** (angles d'arc par défaut `-π` / `+π`), de sorte que deux objets « s'échangent en contournant » au lieu de se croiser en ligne droite. Les deux prennent exactement les mêmes paramètres ; seul le défaut de `path_arc` diffère.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet source |
| `target_mobject` | `Mobject` | — (requis) | l'objet cible |
| `path_arc` | `float` | Clockwise `-np.pi` / Counterclockwise `+np.pi` | l'angle de l'arc ; modifiable |
| `**kwargs` | … | — | paramètres de `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) et paramètres communs de `Animation` |

> **Retourne** : une instance de la classe correspondante (les deux sont des sous-classes de `Transform`).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

Fait **tourner plusieurs objets à travers les emplacements les uns des autres** : le premier se déplace vers la position du deuxième, le deuxième vers celle du troisième… et le dernier revient à celle du premier, en suivant un arc de 90° par défaut ; avec deux objets, ce n'est qu'un simple « échange ». `Swap` n'a pas de constructeur propre — c'est la même chose sous un nom plus simple.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` ou plusieurs `Mobject` | — (requis) | si un seul `Group` est passé, il est utilisé directement, sinon le code construit `Group(*mobjects)` en interne |
| `path_arc` | `float` | `90 * DEGREES` | l'angle de l'arc suivi par la rotation |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance de la classe correspondante (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## Exemples

#### Exemple : TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

Exemple propre à cette page (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`) :

- `Swap` échange deux lettres en utilisant le `path_arc=180 * DEGREES` non par défaut ;
- `TransformFromCopy` utilise des formules MathTex pour montrer que l'original reste en place ;
- `Clockwise` / `Counterclockwise` échangent deux points le long de demi-arcs ±π ;
- `CyclicReplace` fait tourner trois nombres à travers les emplacements les uns des autres.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# Les cinq classes ci-dessous ne figurent pas dans la liste d'export de RTM ; importez-les depuis real_time_manim avec le ManimCE fourni ; testé et fonctionnel
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Swap : deux objets échangent leurs places le long d'un arc ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=2.0), run_time=2.0)   # paramètres *mobjects / path_arc ✓
        # remarque : dans RTM, les objets ajoutés à la scène avec self.add doivent chacun être FadeOut-és
        #     séparément (un fade de VGroup n'affecte que les membres ajoutés par une animation win.play), donc ici ils sont effacés un par un.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=1.0)

        # --- 2. TransformFromCopy : l'original reste, la cible émerge ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(eq1), run_time=1.2)
        win.play(TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth), run_time=2.0)   # paramètre ✓ (l'original reste)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=1.0)

        # --- 3. ClockwiseTransform : le point échange le long d'un demi-arc horaire ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=2.0), run_time=2.0)   # paramètre path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=1.0)

        # --- 4. CounterclockwiseTransform : échange le long d'un demi-arc antihoraire (sens opposé à (3)) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=2.0), run_time=2.0)   # paramètre ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=1.0)

        # --- 5. CyclicReplace : trois objets tournent dans les emplacements les uns des autres ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.9)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=2.3), run_time=2.3)   # paramètre ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_04_Swapping_and_Copy_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "04-Swapping-and-Copy-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : cinq segments illustrant cinq types de « permutation / copie ».

- (1) `Swap(a, b, path_arc=180°)` fait échanger leurs places à A et B le long d'un demi-arc.
- (2) `TransformFromCopy` « copie » à partir de l'original `x = 1` et en fait émerger `x^2 = 1`, l'original restant en place à gauche.
- (3) (4) deux points volent le long d'un demi-arc horaire / antihoraire vers les positions l'un de l'autre (sens opposés, chemins symétriques).
- (5) `CyclicReplace` envoie 1 -> la position de 2, 2 -> la position de 3 et 3 revient à la position de 1, les trois tournant simultanément le long d'un arc de 90°.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> Remarque : aucune de ces cinq classes ne figure dans la liste d'export de RTM ; importez-les simplement depuis `real_time_manim` — elles fonctionnent parfaitement lors des tests.
>
> L'exemple comporte aussi deux mises en garde côté RTM :
>
> - les objets ajoutés à la scène avec `self.add` doivent **chacun être `FadeOut`-és séparément** (un fade de VGroup n'affecte que les membres ajoutés par une animation `win.play` ; les objets ajoutés directement avec `self.add` ne disparaîtront pas, même si vous les regroupez dans un VGroup).
> - pour inverser le sens de l'arc de `Clockwise` / `CounterclockwiseTransform`, il suffit de changer `path_arc` ; l'exemple passe explicitement les valeurs par défaut documentées ±π pour que l'arc soit visible à l'œil.

Voir aussi : [Transformation de base](01-Cœur-de-transformation-transformer-A-en-B.md) · [Compromis entre copie et fondu traversant, voir la page sur le fondu traversant](05-Transformations-par-fondu-de-sortie-fondu-d-entrée.md) · [La famille Grow](../Croissance/01-Grow-la-famille-Grow-depuis-un-point-un-centre-un-bord.md)