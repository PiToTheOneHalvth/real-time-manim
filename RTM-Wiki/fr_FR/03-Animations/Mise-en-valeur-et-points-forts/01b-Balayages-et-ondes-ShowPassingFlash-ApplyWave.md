# Balayages et ondes (ShowPassingFlash, ApplyWave)

Trois animations de type « chenillard / perturbation » : un faisceau qui balaie le long d'un contour, et une ondulation qui traverse un objet.

## Paramètres

### `ShowPassingFlash`

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

Chaque image n'affiche qu'un petit « faisceau glissant » qui balaie le long du contour (au lieu de le dessiner progressivement) ; lorsqu'il se termine, l'objet est traité selon `remover`. Utile pour donner à un contour ou une courbe un effet d'« énergie qui circule ». **Hérite de** `ShowPassingFlash(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (requis) | l'objet vectoriel balayé |
| `time_width` | `float` | `0.1` | la longueur du faisceau en fraction du contour entier (`1` = un contour entier, `2` = deux fois plus long) |
| `run_time` | `float` | `1.0` | la durée |
| `remover` | `bool` | `True` | s'il faut retirer l'objet de la scène lorsqu'elle se termine. Depuis le 2026-10-16 **vous pouvez passer `False` explicitement** (auparavant toujours `True`) : avec `False` l'objet reste dans la scène et son contour complet est restauré |
| `**kwargs` | … | — | paramètres communs d'`Animation` (`rate_func`, `lag_ratio`, …) |

> **Retourne** : une instance de `ShowPassingFlash`.

En une ligne :

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth`

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

Joue `n_segments` `ShowPassingFlash` avec une largeur de contour décroissante et une largeur de faisceau décroissante empilées ensemble, produisant un balayage dont la « queue de comète s'amincit progressivement » (cette classe n'a **pas de docstring** ; ceci est reconstitué à partir du code source). **Hérite de** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (requis) | l'objet vectoriel balayé |
| `n_segments` | `int` | `10` | le nombre de segments |
| `time_width` | `float` | `0.1` | la largeur de faisceau de départ |
| `remover` | `bool` | `True` | s'il faut le retirer lorsqu'il se termine |
| `**kwargs` | … | — | transmis au `ShowPassingFlash` de chaque segment (son `time_width` est d'abord retiré) |

> **Retourne** : une instance de `ShowPassingFlashWithThinningStrokeWidth`.

En une ligne :

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave`

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

Envoie une **ondulation à travers l'objet**, déplaçant périodiquement son ensemble de points le long d'une direction puis le restaurant (la forme finit entièrement récupérée) ; `ripples` contrôle le nombre de crêtes, et `time_width` contrôle la longueur de l'onde par rapport à la largeur de l'objet. **Hérite de** `ApplyWave(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet perturbé |
| `direction` | `Vector3DLike` | `UP` | la direction dans laquelle l'onde pousse les points (elle est normalisée) |
| `amplitude` | `float` | `0.2` | le déplacement maximal |
| `wave_func` | `RateFunction` | `smooth` | la fonction de forme d'une crête unique |
| `time_width` | `float` | `1` | la longueur d'onde en fraction de la largeur de l'objet |
| `ripples` | `int` | `1` | le nombre d'ondulations |
| `run_time` | `float` | `2` | la durée |
| `**kwargs` | … | — | paramètres communs d'`Animation`. L'`ApplyWave` de RTM **n'a pas `apply_function_kwargs`** (ce n'est pas une sous-classe de `Homotopy`, donc ce kwarg est absorbé par `**kwargs` et n'a aucun effet) |

> **Retourne** : une instance d'`ApplyWave`.

En une ligne :

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### Exemple : ShowPassingFlash / queue de comète amincissante / ApplyWave démontrés point par point

Le clip de la page démontre ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave dans cet ordre, un segment chacun, avec chaque paramètre étiqueté à l'écran.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        # —— step 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # parameter mobject ✓
                time_width=0.5,                          # parameter time_width=0.5 ✓ (default 0.1: the beam covers 50% of the whole stroke)
                run_time=2.5,                            # parameter **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # RTM's version defaults remover to True, removing the mobject from the scene when it finishes, so the pentagon is not FadeOut-ed again
        #(since 2026-10-16 remover can be passed False explicitly, leaving the object in the scene).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— step 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # parameter vmobject ✓
                n_segments=12,                           # parameter n_segments=12 ✓ (default 10)
                time_width=0.15,                         # parameter time_width=0.15 ✓ (default 0.1)
                remover=True,                            # parameter remover=True ✓ (the default, passed explicitly)
                run_time=2.9,                            # parameter **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— step 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # parameter mobject ✓
                direction=UP,                            # parameter direction=UP ✓ (explicit: the direction the wave pushes)
                amplitude=0.35,                          # parameter amplitude=0.35 ✓ (default 0.2)
                wave_func=smooth,                        # parameter wave_func=smooth ✓ (the shape of a single crest)
                time_width=1,                            # parameter time_width=1 ✓ (the wave-length fraction)
                ripples=3,                               # parameter ripples=3 ✓ (default 1)
                run_time=3.2,                              # parameter run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : il écrit d'abord le titre, puis démontre trois segments.

- Segment 1 : un pentagone gris foncé ; `ShowPassingFlash` fait balayer un faisceau couvrant 50 % du contour entier, une fois autour de ses arêtes (1,6 s).
- Segment 2 : un anneau bleu ; `ShowPassingFlashWithThinningStrokeWidth` empile 12 balayages avec une largeur de contour décroissante pour donner une « queue de comète qui s'amincit ».
- Segment 3 : le texte jaune « WaveWaveWave » ; `ApplyWave` envoie 3 crêtes à travers lui de bas en haut, et la forme est entièrement restaurée une fois terminé.

Chaque segment vide la scène lorsqu'il se termine ; la fenêtre se ferme à la fin.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> Remarque :
>
> - Le `remover` de `ShowPassingFlash` vaut `True` par défaut (pour la compatibilité ascendante) : lorsqu'il se termine, l'objet **est retiré de la scène** (l'exemple utilise la valeur par défaut, donc le pentagone n'est pas `FadeOut`-é à nouveau) ; avec un `remover=False` explicite, l'objet reste dans la scène et son contour complet est restauré (`_restore_full_stroke`).
> - Le `time_width`/`ripples` d'`ApplyWave` sont tous deux relatifs à la **largeur** de l'objet ; utilisez les mêmes paramètres sur un objet plus large et l'onde est plus plate.

Non démontré : le comportement « restaurer le contour complet » (`remover=False`) de `ShowPassingFlash` après sa fin — il est câblé (le paramètre `remover` a été complété le 2026-10-16, test `tests/test_gap_indication_fade.py`) : avec `remover=True` (la valeur par défaut), `clean_up_from_scene` retire le pentagone de la scène ; l'exemple ne démontre que le balayage lui-même, donc cette page n'a pas encore de vidéo `remover=False`.
Voir aussi : [Indicate and Flash](01-Indicate-et-Flash-Indicate-Flash-Blink.md), [Circumscribe and Focus](02-Circumscribe-et-Focus-Circumscribe-FocusOn-Wiggle.md), [Transform Core](../Transformations/01-Cœur-de-transformation-transformer-A-en-B.md)