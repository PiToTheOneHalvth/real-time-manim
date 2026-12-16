# Fonctions utilitaires d'updater et objets à changement automatique : 12.1 + changing.py

Cette page couvre deux choses : les fonctions utilitaires d'updater 12.1 (fonctions au niveau du module, pas des classes d'animation), et les objets qui changent automatiquement au fil du temps (`changing.py`).

Les premières renvoient un **mobject avec un updater attaché** ; les seconds sont des **Mobject qui portent leur propre updater (pas une Animation)**. Les deux s'utilisent de la même manière : appeler d'abord, puis `self.add(...)` ; pas besoin de `play`.

Tout est rendu et vérifié (`override_animation` est câblé mais n'a pas de différence visible au niveau des paramètres ; voir la fin de la page). Pour les classes d'animation, voir [01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie](01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md).

## Paramètres

### Fonctions utilitaires d'updater 12.1 (fonctions au niveau du module, pas des classes d'animation)

**Objectif** : des moyens pratiques d'attacher un updater à un objet. **Retourne** : le mobject qui a reçu l'updater (il suffit de `self.add(...)`).

| Fonction (source `mobject_update_utils.py`) | Signature | Objectif |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | **régénère** l'objet à chaque image avec `func()` (`mob.become(func())`) ; le coupler à `ValueTracker` pour dessiner « une tangente / un cercle auxiliaire qui change avec un paramètre » est l'usage classique |
| `always` | `always(method, *args, **kwargs) -> Mobject` | appelle `method(*args, **kwargs)` à chaque image (`method` doit être une méthode liée d'un mobject), par ex. `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | identique à `always`, mais les arguments sont des **fonctions génératrices** réévaluées à chaque image, par ex. `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | décale de `rate` unités le long de `direction` par seconde à vitesse constante |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | fait tourner de `rate` radians par seconde (`**kwargs` sont passés à `rotate`, par ex. `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | transforme n'importe quelle animation **en un updater sur ce mobject** : pas de `play` ; il avance automatiquement avec le temps de la scène ; `delay` est le délai en secondes |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, une boucle infinie |
| `override_animation` | `override_animation(animation_class) -> decorator` | décore une méthode d'une sous-classe de `Mobject` pour qu'une classe d'animation donnée soit **surchargée** sur ce mobject (source `animation/animation.py`). Désormais câblé : `Animation.__new__` de RTM consulte le registre de surcharge, `animation_override_for` prend en charge le repli sur un nom identique entre espaces de noms, `use_override=False` conserve la classe d'origine, et cela fonctionne dans les deux sens ; aucune différence visible au niveau des paramètres, donc ce n'est pas démontré |

Démarrage rapide :

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # pas de play ; écrit automatiquement avec le temps
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**Enregistre le chemin tracé par une fonction de point et le dessine sous forme de ligne** : à chaque image, il appelle `traced_point_func()` (une fonction sans argument, généralement `dot.get_center`) et ajoute le nouveau point à lui-même. Lorsque `dissipating_time` est fourni, la trace **se dissipe segment par segment** après ce nombre de secondes, produisant un effet de traînée. **Hérite** de `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | une fonction sans argument renvoyant le point suivi (par ex. `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | largeur du trait de la trace |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | couleur de la trace |
| `dissipating_time` | `float \| None` | `None` | durée de dissipation ; `None` = conservé indéfiniment |
| `**kwargs` | … | — | autres paramètres de `VMobject` (`stroke_opacity=[0,1]` donne une traînée translucide, `fill_opacity`, …) |

> **Retourne** : une instance de `TracedPath` (c'est un `VMobject` ; il suffit de `self.add(...)`).

Démarrage rapide :

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

Enveloppe un objet dans une **bordure qui change sans cesse de couleur et se dessine dans les deux sens**, en boucle automatiquement ; pratique pour garder un texte continuellement accrocheur. La bordure est constituée de deux copies de contour, une qui « se dessine » et une qui « s'efface ». **Hérite** de `AnimatedBoundary(VGroup)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | l'objet autour duquel la bordure est dessinée |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | séquence de couleurs utilisée cycliquement |
| `max_stroke_width` | `float` | `3` | largeur de contour maximale |
| `cycle_rate` | `float` | `0.5` | multiplicateur de vitesse du cycle |
| `back_and_forth` | `bool` | `True` | `True` dessine dans les deux sens, `False` cycle dans un seul sens |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | rate function pour le dessin / l'effacement |
| `**kwargs` | … | — | paramètres de `VGroup` |

> **Retourne** : une instance d'`AnimatedBoundary` (un `VGroup` ; il suffit de `self.add(...)`).

Démarrage rapide :

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### Exemple : utilitaires 12.1 / TracedPath / AnimatedBoundary point par point

Le clip final de cette page illustre un segment pour chacun, dans l'ordre always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary, avec chaque paramètre étiqueté à l'écran.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # param win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   #le titre utilise uniquement de l'ASCII : le repli de police à deux moteurs est plus stable
        win.play(Write(title), run_time=1.5)

        # —— Étape 1 : always_redraw(func) —— régénère l'objet à partir de func() à chaque image ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # param func : régénéré à chaque image ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Étape 2 : always / f_always —— appelle une méthode liée à chaque image / réévalue les arguments à chaque image ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # param method(*args) : arguments fixes, appelée à chaque image ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # param method(*fonctions génératrices) : réévaluée à chaque image ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Étape 3 : always_shift / always_rotate —— pas de play, change automatiquement avec le temps ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # param direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # param rate=PI ✓ (défaut 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Étape 4 : turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # param animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # param cycle=False / delay=0.3 ✓
        cycle_animation(                                    # param animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # l'animation elle-même n'est pas jouée ; l'updater avance avec le temps
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Étape 5 : TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— enregistre le chemin d'un point et le dessine sous forme de ligne ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # param traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # param stroke_width=5 ✓ (défaut 2)
            stroke_color=YELLOW,                            # param stroke_color=YELLOW ✓ (défaut WHITE)
            dissipating_time=0.6,                           # param dissipating_time=0.6 ✓ (la traînée se dissipe)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Étape 6 : AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # param vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # param colors ✓ (défaut [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # param max_stroke_width=4 ✓ (défaut 3)
            cycle_rate=3,                                   # param cycle_rate=3 ✓ (défaut 0.5)
            back_and_forth=True,                            # param back_and_forth=True ✓ (dessine dans les deux sens)
            draw_rate_func=smooth,                          # param draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # param fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

« Ce que fait ce code » : six segments de « ça bouge sans play ».

- Segment 1 : `always_redraw` régénère un point bleu à chaque image à partir de l'angle du `ValueTracker` ; poussez `alpha` de 0 à π et vous voyez le point parcourir un arc.
- Segment 2 : `always` fait exécuter à un carré orange `next_to(the red dot, DOWN)` à chaque image ; `f_always` fait coller l'étiquette au point rouge en utilisant un `dot2.get_center` **réévalué**. Le point rouge se déplace de 5 unités vers la droite.
- Segment 3 : `always_shift` + `always_rotate` font monter et tourner un triangle en même temps ; vous faites seulement `Wait(1.5)` et le temps avance tout seul.
- Segment 4 : `turn_animation_into_updater(Write(...))` écrit automatiquement "Welcome" après un délai de 0,3 s, et `cycle_animation(ApplyWave(...))` boucle une vague à l'infini ; pendant `Wait(2.0)`, seuls les updaters bougent.
- Segment 5 : `TracedPath` dessine la trajectoire du point de départ du cercle en rotation sous forme de traînée jaune (`dissipating_time=0.6` ; elle se dissipe au fur et à mesure du dessin).
- Segment 6 : `AnimatedBoundary` enveloppe "So shiny!" dans une bordure qui va et vient et cycle en rouge/vert/bleu.

Chaque segment se termine par `clear_updaters()` avant de nettoyer la scène, afin qu'un updater ne survive pas jusqu'au segment suivant.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> Remarque :
>
> - Ces objets « à changement automatique » ne bougent que parce que **le temps de la scène avance**. Dans RTM, vous avez besoin de `win.play(Wait(...))` (ou d'un autre play) pour laisser le temps s'écouler ; un simple `self.add` et une attente ne font rien.
> - `turn_animation_into_updater` / `cycle_animation` sont désormais reliés aux propres classes d'animation de RTM (pilotage normalisé `t = origin + alpha*run_time`, retiré à la fin ; les animations manim passent toujours par leurs fonctions d'origine), et les deux sources peuvent être fournies ; les exemples de cette page restent avec les classes natives de manim (la démo n'a pas été re-rendue).
> - la `method` de `always`/`f_always` doit être une **méthode liée** d'un mobject.
> - N'oubliez pas `clear_updaters()` avant de changer de segment, sinon l'objet continue d'être entraîné par l'ancien updater.

Voir aussi : [Animations d'updater](01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md) · [Updaters (méthodes de Mobject)](../../02-Mobject/08-Updaters-méthodes-sur-Mobject.md) · [Fonctions utilitaires d'updater (Mobject)](../../02-Mobject/08b-Utilitaires-d-updater-niveau-module.md)