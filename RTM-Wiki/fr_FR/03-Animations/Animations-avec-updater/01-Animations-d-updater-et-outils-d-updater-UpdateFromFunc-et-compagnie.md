# Animations d'updater et outils d'updater : UpdateFromFunc et compagnie

Les trois classes d'animation pilotent l'état des objets pendant la lecture au moyen d'un callback par image.

Elles proviennent du fichier `animation/updaters/update.py` de manim — elles ne figurent pas dans la liste d'exports `vulkan_bind` de RTM, mais les hooks de rendu de RTM prennent le relais comme d'habitude. Rendu et vérifié ; les deux moteurs s'alignent image par image.

Pour les fonctions utilitaires d'updater 12.1 et les objets qui changent automatiquement, voir [01b-Fonctions-utilitaires-d-updater-et-objets-à-changement-automatique-12.1-changing.py](01b-Fonctions-utilitaires-d-updater-et-objets-à-changement-automatique-12.1-changing.py.md).

## Paramètres

### `UpdateFromFunc`

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Pendant la lecture, il **appelle `update_function(mobject)` à chaque image** pour piloter l'état de l'objet ; adapté au cas où « l'état d'un objet dépend d'un autre objet en mouvement » (par exemple, une ligne qui relie toujours deux points mobiles).

Son `rate_func` n'est pas transmis à la fonction ; ce qu'elle fait relève de la fonction elle-même. **Hérite de** `UpdateFromFunc(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet piloté |
| `update_function` | `Callable[[Mobject], Any]` | — | appelée à chaque image ; l'argument est ce mobject |
| `suspend_mobject_updating` | `bool` | `False` | faut-il suspendre son propre updater (**garder `False`** pour qu'il puisse coexister avec cette animation) |
| `**kwargs` | … | — | paramètres `Animation` courants (`run_time` doit être fourni explicitement, sinon il cesse d'appeler après 1 seconde) |

> **Renvoie** : une instance de `UpdateFromFunc`.

Démarrage rapide :

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc`

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Identique au précédent, mais le callback reçoit un **argument de progression** supplémentaire : `update_function(mobject, rate_func(alpha))`. `alpha` progresse de façon monotone de 0 à 1, adapté pour « interpoler vers un état selon la progression ». **Hérite de** `UpdateFromAlphaFunc(UpdateFromFunc)` — **il n'a pas de `__init__` propre** ; il ne redéfinit que la manière dont l'interpolation est effectuée.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet piloté |
| `update_function` | `Callable[[Mobject, float], Any]` | — | le deuxième argument est la progression après `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | faut-il suspendre l'updater intégré |
| `**kwargs` | … | — | paramètres `Animation` courants |

> **Renvoie** : une instance de `UpdateFromAlphaFunc`.

Démarrage rapide :

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo`

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

Pendant la lecture, il conserve inchangé le **déplacement relatif initial** entre `mobject` et `tracked_mobject` : lorsque le second se déplace, le premier suit. Pas de docstring ; reconstitué à partir du code source. **Hérite de** `MaintainPositionRelativeTo(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet suiveur |
| `tracked_mobject` | `Mobject` | — | l'objet suivi |
| `**kwargs` | … | — | paramètres `Animation` courants |

> **Renvoie** : une instance de `MaintainPositionRelativeTo`.

Démarrage rapide :

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### Exemple : UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo élément par élément

Le clip final de cette page illustre un segment pour chacun, dans l'ordre UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo, avec chaque paramètre étiqueté à l'écran.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # le titre n'utilise que de l'ASCII : le fallback de police bi-moteur est plus stable
        win.play(Write(title), run_time=1.5)

        # —— Étape 1 : UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # paramètres mobject=dot + pilote label à chaque image
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # paramètre mobject ✓
                lambda l: l.next_to(dot, UP),        # paramètre update_function ✓ (appelée à chaque image)
                suspend_mobject_updating=False,      # paramètre suspend_mobject_updating=False ✓
                run_time=3.7,                        # paramètre **kwargs: run_time=2.4 ✓ (doit être fourni explicitement)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— Étape 2 : UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # paramètre mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # paramètre update_function ✓ (reçoit un argument de progression supplémentaire)
                suspend_mobject_updating=False,       # paramètre suspend_mobject_updating=False ✓
                run_time=3.2,                         # paramètre **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— Étape 3 : MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # paramètres mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # paramètre mobject (le suiveur) ✓
                a,                                   # paramètre tracked_mobject (celui qui est suivi) ✓
                run_time=3.4,                        # paramètre **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : les trois segments sont des « callbacks par image ».

- Segment 1 : un point rouge parcourt 7 unités de gauche à droite, et `UpdateFromFunc` fait réexécuter `next_to(dot, UP)` par l'étiquette « hi » à chaque image afin qu'elle reste collée au point — le callback ne reçoit que l'objet ; ce qu'il fait dépend de lui.
- Segment 2 : un carré vert utilise `UpdateFromAlphaFunc` pour faire passer son remplissage au rouge selon la progression `a` (`opacity=a` effectue un fondu d'opacité de transparent à opaque).
- Segment 3 : un point vert se déplace, et un point violet le suit avec `MaintainPositionRelativeTo`, en conservant le déplacement relatif initial.

Les trois callbacks utilisent `suspend_mobject_updating=False`, en coexistant avec les updaters intégrés des objets.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> Remarque :
>
> - Le `run_time` de `UpdateFromFunc` **doit être fourni explicitement**. Sinon, la valeur par défaut interne de 1 seconde arrête l'appel du callback et votre objet se fige à mi-parcours.
> - Gardez `suspend_mobject_updating` à `False`. Passer `True` suspend aussi l'updater propre à l'objet, ce qui casse le « pilotage par image ».
> - Le callback de `UpdateFromAlphaFunc` reçoit un argument de progression supplémentaire (déjà traité par `rate_func`) ; une signature incorrecte lève une exception dès la première image.

Voir aussi : [Fonctions utilitaires d'updater et objets à changement automatique](01b-Fonctions-utilitaires-d-updater-et-objets-à-changement-automatique-12.1-changing.py.md) · [Updaters (méthodes de Mobject)](../../02-Mobject/08-Updaters-méthodes-sur-Mobject.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-des-nombres-animables.md)