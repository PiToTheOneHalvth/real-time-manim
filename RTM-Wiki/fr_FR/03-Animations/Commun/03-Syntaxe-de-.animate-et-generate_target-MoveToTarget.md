# Syntaxe de `.animate` et generate_target() / MoveToTarget

`Mobject.animate` est le sucre syntaxique pour « modifier une propriété et l'animer » ; le `win.play` de RTM, `AnimationGroup` et `Succession` reconnaissent tous explicitement un constructeur `.animate` et le convertissent automatiquement, et `MoveToTarget` est également pris en charge.

## Paramètres

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # décalage
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # chaînage : plusieurs méthodes forment une seule animation
win.play(sq.animate(run_time=2).rotate(PI / 2))      # les paramètres d'animation se placent juste après .animate(...), passés une seule fois
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` est une propriété qui renvoie `_AnimationBuilder` : en interne, elle appelle d'abord `generate_target()`, enregistre chaque méthode de la chaîne dans une liste, et `win.play` les compose en **une seule** animation.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` (juste après `.animate(...)`) | `Any` | — | **ce qui peut être passé** : les attributs pouvant être passés à `setattr` sur l'objet animation : `run_time`, `rate_func`, `reverse_rate_function`, … **Ne peut être passé qu'une seule fois, avant d'accéder à une quelconque méthode** ; les écrire après une méthode chaînée ou les passer deux fois lève une `ValueError`. `lag_ratio=...` n'est pas abandonné : il est passé à `setattr` sur l'objet animation au moment de la construction — avec des sous-mobjects, il décale par famille et RTM rend normalement ; pour une animation unique sans enfants, le paramètre n'a aucun effet, mais il lève désormais explicitement un `UserWarning` au lieu de rester silencieux |
| appels de méthodes chaînées | — | — | par ex. `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)` : ce ne sont pas des paramètres en soi ; tous sont enregistrés dans la liste et composés en une seule animation par `win.play` |

> **Retour** : `_AnimationBuilder` ; `win.play(...)` le convertit automatiquement en animation.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` est du sucre pour `generate_target()` + `MoveToTarget` ; lorsque **l'état cible nécessite un calcul complexe** (disposer et aligner `target` d'abord, puis jouer), utilisez la forme explicite : `c.generate_target()` copie c dans `c.target`, modifiez `c.target` librement, puis enfin `win.play(MoveToTarget(c))`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet qui se déplace vers son propre `target` ; vous devez d'abord appeler `generate_target()` pour qu'il ait un `target`. Jouer sans cet appel : la version ManimCE lève une `ValueError` à la construction, et la version propre à RTM lève une `AttributeError: 'NoneType' object has no attribute 'copy'` dans `begin()` (le `.target` intégré de `Mobject` vaut `None`) |
| `**kwargs` | `Any` | — | paramètres `Animation` courants (`run_time`, `rate_func`, `lag_ratio`, …), aucun paramètre supplémentaire |

> **Retour** : `generate_target()` ne renvoie rien (il attache la copie à `mobject.target`) ; `MoveToTarget(...)` renvoie une instance d'animation à remettre à `win.play(...)`.

#### Exemple : trois formes de .animate + generate_target / MoveToTarget

L'exemple illustre trois formes de `.animate`, plus la forme explicite `generate_target()` + `MoveToTarget` :

- le `.animate.shift(...)` chaîné ;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (kwargs juste après `.animate(...)`, plusieurs méthodes composées en une seule animation) ;
- le `.animate(rate_func=there_and_back).scale(0.55)` ;
- le `ci.generate_target()` explicite + `MoveToTarget(ci, run_time=1.2)`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Étape 1 : sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # paramètre .animate + méthode chaînée shift
        win.play(Wait(0.2))

        # —— Étape 2 : kwargs juste après .animate(...), plusieurs méthodes chaînées ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # paramètre .animate(run_time=…) (ne peut être passé qu'une fois)
                 .set_color(RED)                                  # méthode chaînée 1
                 .rotate(PI / 5))                                 # méthode chaînée 2 (composées en une seule animation)
        win.play(Wait(0.2))

        # —— Étape 3 : rate_func écrit dans .animate(...) ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # paramètre rate_func (va et revient)
        win.play(Wait(0.2))

        # —— Étape 4 : generate_target() explicite + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # paramètre generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # paramètre MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : quatre étapes —

- ① `sq.animate.shift(RIGHT * 1.6)`, la plus simple des « modifier une propriété et l'animer » ;
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, avec les paramètres d'animation juste après `.animate(...)` et deux autres méthodes chaînées, composées en une seule animation de recoloration + rotation de 1,3 seconde ;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, en écrivant la rate function dans `.animate(...)`, si bien que la mise à l'échelle va « et revient » ;
- ④ `ci.generate_target()` construit une copie cible pour le cercle ; après avoir modifié la couleur/position/taille de `ci.target`, `MoveToTarget(ci, run_time=1.2)` l'y déplace en une seule fois.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> Remarque : un même mobject ne peut avoir qu'un seul `.animate` dans un même `play` ; pour plusieurs étapes, enchaînez-les. `.animate` interpole entre « l'ensemble de points avant la modification ↔ l'ensemble de points après la modification », donc une rotation le long d'un chemin complexe ou par le grand côté parcourt une ligne droite plutôt qu'un arc — pour ces besoins, utilisez `Rotate`, `MoveAlongPath` ou `ValueTracker + updater`. Lorsque l'état cible doit être calculé avant de jouer, `generate_target()` + `MoveToTarget` est plus intuitif.

Non démontré : .animate(lag_ratio=...) — pas de vidéo : la conclusion de l'investigation — le paramètre n'est pas abandonné (il est passé à `setattr` sur l'objet animation au moment de la construction), avec des sous-mobjects il décale par famille et RTM rend normalement ; il n'a aucun effet pour une animation unique sans enfants, mais il lève désormais explicitement un `UserWarning` au lieu de rester silencieux ; `@override_animate` / `@override_animation` — câblés (le `Animation.__new__` consulte le registre des overrides + le repli de même nom `animation_override_for` à travers les espaces de noms, `use_override=False` conserve la classe d'origine, `.animate` passe par le verrou de régression `@override_animate`), toujours non démontré : cela nécessite une sous-classe personnalisée de Mobject.

---

Voir aussi : [Cycle de vie et paramètres courants](01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) · [paramètres de play et wait](02-Paramètres-de-Scene.play-wait-pause-wait_until.md) · [Create et la famille du dessin](../Création-et-suppression/01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md)