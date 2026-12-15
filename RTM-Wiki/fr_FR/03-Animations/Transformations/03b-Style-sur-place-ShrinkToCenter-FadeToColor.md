# Style sur place : ShrinkToCenter / FadeToColor

Deux wrappers d'animation « style sur place » : `ShrinkToCenter`, qui réduit un objet vers son centre jusqu'à ce qu'il disparaisse, et `FadeToColor`, qui fait passer la couleur en fondu vers une couleur donnée.

## Paramètres

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

Réduit l'objet à 0 (il s'effondre vers le centre jusqu'à disparaître). **Remarque** : ce n'est pas un suppresseur — quand l'animation se termine, l'objet est toujours dans la scène (simplement invisible) ; pour le supprimer réellement, appelez `self.remove(m)` ensuite, ou passez à `FadeOut` / `Uncreate`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet qui est réduit |
| `**kwargs` | … | — | fixe en interne `scale_factor=0` ; les autres sont les paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance `ShrinkToCenter` (sous-classe de `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

**Fait passer** la couleur de l'objet en fondu vers la couleur donnée (équivalent à `ApplyMethod(m.set_color, color)`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet dont la couleur est modifiée |
| `color` | `str \| ManimColor` | — (requis) | la couleur cible |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Retourne** : une instance `FadeToColor` (sous-classe de `FadeToColor(ApplyMethod)` ← `Transform`).

## Exemples

#### Exemple : ShrinkToCenter / FadeToColor

Exemple propre à la page (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`) : après que `ShrinkToCenter` a effondré l'objet vers le centre, une ligne `self.remove(word)` suit immédiatement (ce qui montre que ce n'est pas un suppresseur) ; `FadeToColor` fait passer le même texte en fondu vers deux couleurs cibles différentes (blanc → rouge → jaune).

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor ne figurent pas dans la liste d'export de RTM ; importez-les depuis real_time_manim avec le ManimCE fourni ; testé et fonctionnel
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter : réduire à 0, en s'effondrant vers le centre ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # paramètre ShrinkToCenter ✓
        self.remove(word)      # remarque : ShrinkToCenter n'est pas un suppresseur ; une fois terminé, l'objet est toujours dans la scène (simplement invisible)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor : faire passer la couleur en fondu vers une couleur donnée (avec deux couleurs cibles différentes) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # paramètre color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # paramètre color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # paramètre win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Ce que fait ce code : le premier segment écrit `Bye`, puis joue `ShrinkToCenter` — le texte est réduit à 0 autour de son propre centre et disparaît ; la ligne `self.remove(word)` qui suit illustre le fait que « ce n'est pas un suppresseur » : sans cette ligne, l'objet resterait dans la scène en occupant de la place.

Le second segment prend `Hello World!` et le fait passer en fondu vers le rouge avec `FadeToColor`, puis vers le jaune — dans les deux cas il s'agit de transitions de couleur fluides (et non d'un changement de couleur instantané), la couleur cible étant écrite directement dans l'argument.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> Remarque : quand `ShrinkToCenter` se termine, l'objet est **toujours dans la scène** (`points` réduits à 0, invisible). Si vous voulez ensuite l'animer ou faire disparaître toute la scène en fondu, pensez à appeler `self.remove` d'abord, ou passez à un vrai suppresseur (`FadeOut` / `Uncreate`).
>
> Aucune de ces deux classes ne figure dans la liste d'export de RTM ; importez-les simplement depuis `real_time_manim`.

Non démontré : aucun — chaque paramètre visible des deux classes de cette page est montré explicitement.

Voir aussi : [Sauvegarde d'état / mise à l'échelle sur place](03-Enregistrement-de-l-état-style-sur-place-Restore-ScaleInPlace.md) · [Transformations de fondu sortant / entrant](05-Transformations-par-fondu-de-sortie-fondu-d-entrée.md) · [Transform de base](01-Cœur-de-transformation-transformer-A-en-B.md)