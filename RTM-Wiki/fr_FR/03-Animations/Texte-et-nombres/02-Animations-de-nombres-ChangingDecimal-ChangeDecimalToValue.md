# Animations de nombres : ChangingDecimal / ChangeDecimalToValue

Deux classes d'animation qui pilotent la modification de la valeur affichée d'un `DecimalNumber` — l'une tire sa valeur d'une fonction arbitraire, l'autre saute linéairement de la valeur actuelle vers une valeur cible.

## Paramètres

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

Modifie continuellement le nombre affiché par un `DecimalNumber` selon la fonction `f(alpha) -> value` que vous fournissez (à chaque image `set_value(f(rate_func(alpha)))`), ce qui permet toute correspondance temps → valeur. Une entrée qui n'est pas un `DecimalNumber` lève une `TypeError`. **Hérite de** `ChangingDecimal(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | l'objet nombre animé (doit être un `DecimalNumber`) |
| `number_update_func` | `Callable[[float], float]` | — | prend la progression `alpha` et renvoie la valeur à afficher |
| `suspend_mobject_updating` | `bool` | `False` | indique si les updaters doivent être suspendus (par défaut, ils ne sont pas suspendus, ce qui permet de coexister avec un `ValueTracker`) |
| `**kwargs` | … | — | paramètres communs de `Animation` (`run_time`, `rate_func`, …) |

> **Retourne** : une instance de `ChangingDecimal`.

Version en une ligne :

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**Interpole linéairement un `DecimalNumber` de sa valeur actuelle vers une valeur cible** (en interne `lambda a: interpolate(start, target, a)`) ; c'est l'idiome le plus courant pour un « compteur qui saute à X ». **Hérite de** `ChangeDecimalToValue(ChangingDecimal)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | l'objet nombre animé |
| `target_number` | `int` | — | la valeur cible ; la source annote `int`, mais la valeur passe en réalité par `interpolate`, donc passer un float fonctionne tout aussi bien |
| `**kwargs` | … | — | le paramètre `suspend_mobject_updating=False` de `ChangingDecimal` et les paramètres communs de `Animation` (par ex. `run_time=3`) |

> **Retourne** : une instance de `ChangeDecimalToValue`.

Version en une ligne :

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> Astuce : pour **suivre un `ValueTracker`** affichant une valeur sur le **long terme**, un updater est plus approprié : `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — c'est exactement le troisième segment du clip de cette page.
>
> Cette section du manuel ne couvre que les deux classes ci-dessus. RTM exporte aussi `TextDecimalNumber` (déjà pris en charge, `real_time_manim.animations.text`), mais le manuel ne documente pas sa signature ; cette page n'en traite donc pas.

#### Exemple : ChangingDecimal / ChangeDecimalToValue / suivi avec ValueTracker

Le clip de la page illustre ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater dans cet ordre, un segment pour chacun, avec chaque paramètre étiqueté à l'écran.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   # le titre utilise uniquement de l'ASCII : le repli de police reste fiable dans les deux moteurs
        win.play(Write(title), run_time=1.5)

        # —— étape 1 : ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # paramètre decimal_mob ✓ (doit être un DecimalNumber)
                lambda a: 5 * a,                      # paramètre number_update_func ✓ : f(alpha) -> value
                suspend_mobject_updating=False,       # paramètre suspend_mobject_updating=False ✓ (peut coexister avec un ValueTracker)
                run_time=3.7,                         # paramètre **kwargs : run_time=2.4 ✓
                rate_func=linear,                     # paramètre **kwargs : rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— étape 2 : ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # paramètre decimal_mob ✓
                10,                                   # paramètre target_number=10 ✓ (la source annote int ; un float fonctionne tout aussi bien)
                run_time=3.7,                         # paramètre **kwargs : run_time=2.4 ✓
                rate_func=linear,                     # paramètre **kwargs : rate_func=linear ✓
                suspend_mobject_updating=False,       # paramètre **kwargs : hérité de ChangingDecimal ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— étape 3 : l'« astuce » de la page — utiliser ValueTracker + updater pour un suivi sur le long terme ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : les trois segments sont « un nombre qui change ».

- Segment 1 : le `DecimalNumber` bleu utilise `ChangingDecimal` avec `lambda a: 5 * a` pour monter uniformément de 0.00 à 5.00 (`rate_func=linear`, 2.4 s).
- Segment 2 : le nombre rouge utilise `ChangeDecimalToValue` pour sauter directement de la valeur actuelle à 10.00.
- Segment 3 illustre l'idiome de suivi sur le long terme — un `ValueTracker` est poussé de 0 à 7.5 et `num.add_updater(...)` fait lire sa valeur à chaque image au nombre vert (une fois terminé, `clear_updaters()` le délie).

Les deux premiers segments sont des animations « ponctuelles » (one-shot), tandis que le troisième est un « liage » (binding) ; c'est la leçon la plus utile de cette page.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> Remarque :
>
> - `ChangingDecimal`/`ChangeDecimalToValue` n'acceptent qu'un `DecimalNumber` ; leur fournir un autre type lève une `TypeError`.
> - Ce sont des animations **ponctuelles** : une fois terminées, le nombre s'arrête au point final ; ne vous attendez pas à ce qu'il continue de suivre.
> - Pour « un nombre qui suit toujours une quantité quelconque », utilisez l'idiome `add_updater` du troisième segment, et pensez à `clear_updaters()` avant de dissocier ; sinon, des opérations ultérieures comme `FadeOut` seront encore ramenées à l'ancienne valeur par l'updater.

Voir aussi : [Animations avec updater](../Animations-avec-updater/01-Animations-d-updater-et-outils-d-updater-UpdateFromFunc-et-compagnie.md) · [Écrire et effacer](01-Écriture-et-effacement-lettre-par-lettre-AddTextLetterByLetter-et-compagnie.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-des-nombres-animables.md)