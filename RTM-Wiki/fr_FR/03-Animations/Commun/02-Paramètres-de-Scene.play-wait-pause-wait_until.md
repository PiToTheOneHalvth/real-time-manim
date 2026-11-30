# Paramètres de Scene.play / wait / pause / wait_until

Le point d'entrée qui pilote chaque animation. La scène de RTM n'utilise pas le moteur de rendu de manim ; la lecture s'écrit uniformément `win.play(...)`, et pour attendre, la forme recommandée est `win.play(Wait(...))`.

## Paramètres

### `Scene.play` (forme RTM : `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*anims` | `Animation` / constructeur `.animate` | — | peut être **plusieurs objets d'animation** (joués en parallèle, durée totale = le plus grand `run_time`), ou un constructeur `.animate`. **N'accepte pas** une méthode nue (`win.play(sq.shift, RIGHT)` lève un `TypeError`), ni un mobject nu |
| `subcaption` | `str \| None` | `None` | sous-titre au niveau du play : le `win.play` de RTM collecte le texte des sous-titres en mémoire, associé à `subcaption_duration` ; lorsque l'enregistrement se termine, `export_srt()` écrit automatiquement un `.srt` à côté du mp4 (démonstration dans [Sous-titres et son](../../01-Scènes-et-caméras/Scènes/04-Sections-sous-titres-et-son.md)). Appeler directement `Scene.add_subcaption` écrit dans le même stockage et atterrit également dans le `.srt` (revu le 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | combien de secondes chaque sous-titre reste affiché (utilisé avec `subcaption` ; aucune vidéo sur cette page) |
| `subcaption_offset` | `float` | `0` | décalage du sous-titre en secondes par rapport au début de l'animation (idem ci-dessus) |
| `**kwargs` | `Any` | — | les mots-clés qui prennent effet : `run_time=` remplace la durée de **chaque** animation dans ce play, `rate_func=` remplace la courbe de vitesse (setattr sur chaque instance d'animation), et `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (depuis le 2026-10-17 ; le `apply_*` de manim propage l'angle d'arc via `play(...)`). Les autres mots-clés (par exemple `lag_ratio=` au niveau du play) ne sont **pas pris en charge** : ils impriment désormais un avertissement explicite (listant l'élément non reconnu + « RTM does not support this parameter ») au lieu d'être silencieusement absorbés ; écrivez l'échelonnement sur le constructeur de l'animation ou `AnimationGroup` |

> **Retours** : aucun. Point clé : la durée totale d'un `play` = `max(anim.run_time)` ; vous pouvez jouer une liste/générateur d'un coup : `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# animation d'attente de RTM (importée depuis real_time_manim.vulkan_bind) ; mêmes paramètres que le Wait de manim
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | durée d'attente en secondes. **Ce qui peut être passé** : n'importe quel nombre positif ; la forme recommandée est `win.play(Wait(1.2))`, et `Scene.wait(1.2)` est équivalent (en interne, il joue un `Wait`) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | évalué à chaque image : appelé une fois après le dessin de chaque image ; lorsqu'il est vrai, l'attente se termine plus tôt. Mutuellement exclusif avec `frozen_frame=True` ; fournir les deux lève un `ValueError`. Voir [Jouer et attendre (chapitre Scène)](../../01-Scènes-et-caméras/Scènes/03-Lecture-et-attente-la-famille-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = les updaters ne sont pas du tout sollicités pendant l'attente et l'image est figée ; `False` = elle avance image par image comme d'habitude ; `None` (par défaut) décide automatiquement — fige quand il n'y a pas d'updaters, sinon avance |

> **Retours** : aucun.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)` : une pause en image fixe forcée pendant laquelle les updaters ne sont pas sollicités et l'image est figée |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | évalué à chaque image ; lorsque la condition est vraie, l'attente se termine immédiatement (sans atteindre `max_time`). Elle ne prend effet que lors de la lecture en avant ; l'extraction d'images à accès aléatoire rend toujours la durée complète |
| `max_time` | `float` | `60` | la borne supérieure de l'attente ; si `stop_condition` devient vrai plus tôt, elle n'atteint pas cette durée |

> **Retours** : aucun.

#### Exemple : paramètres de parallélisme/remplacement de win.play et Wait

Un `play` joue plusieurs animations ; les `run_time=1.6` / `rate_func=linear` au niveau du play sont appliqués par setattr sur chaque animation à tour de rôle ; puis une liste est déballée avec `win.play(*[FadeIn(m) for m in dots])`. Enfin `win.play(Wait(1.2))` reste immobile pendant 1,2 seconde.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— Étape 1 : un play avec plusieurs animations + run_time / rate_func au niveau du play ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # paramètre *anims : Create
            FadeIn(ci, scale=0.5),               # paramètre *anims : FadeIn(scale)
            run_time=1.6,                        # paramètre **kwargs : run_time (les deux animations étirées à 1,6 s)
            rate_func=linear,                    # paramètre **kwargs : rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— Étape 2 : déballage d'une liste : win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # paramètre *anims (liste/générateur déballé)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— Étape 3 : Wait(duration) : ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # paramètre duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : trois étapes —

- ① un `win.play` exécute `Create(sq)` et `FadeIn(ci, scale=0.5)` en même temps, et les `run_time=1.6, rate_func=linear` au niveau du play étirent les deux animations à 1,6 seconde à vitesse constante (l'effet du setattr sur chacun) ;
- ② un déballage de liste fait apparaître en fondu six points colorés d'un coup (`*anims` accepte un générateur/liste) ;
- ③ un triangle et une étiquette « still for 1.2 seconds » sont placés, et `win.play(Wait(1.2))` attend les 1,2 secondes complètes sans que l'image ne bouge du tout.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> Remarque : parmi les mots-clés de `win.play(...)`, `run_time` / `rate_func` prennent effet, tout comme `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` (depuis le 2026-10-17 ; le `apply_*` de manim les utilise pour transmettre l'angle d'arc). Les autres mots-clés impriment un avertissement explicite « RTM does not support this parameter » (qui n'est plus silencieusement absorbé) — si vous voyez l'avertissement, vérifiez si vous ne l'avez pas écrit par erreur au niveau du play.
>
> Utilisez le `Wait` de `real_time_manim.vulkan_bind`, pas le `Wait` de manim.

> **Mise à jour du 2026-10-16** :
>
> - les trois paramètres `subcaption` au niveau du play sont câblés (collecte en mémoire + `export_srt()`, qui écrit un `.srt` à côté du mp4 lorsque l'enregistrement se termine ; appeler directement `Scene.add_subcaption` écrit dans le même stockage, revu le 2026-10-19) ;
> - les mots-clés non reconnus au niveau du play impriment désormais un avertissement explicite au lieu d'être silencieusement ignorés ;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, une véritable image fixe) et `Scene.wait_until` (la condition est évaluée à chaque image et tronque lorsqu'elle est vraie) sont tous deux implémentés.

Non démontré :

- `subcaption` / `subcaption_duration` / `subcaption_offset` — les trois paramètres au niveau du play sont pris en charge (collecte en mémoire + `export_srt`, qui écrit un `.srt` à côté du mp4 lorsque l'enregistrement se termine), non démontrés ici ; voir [Sous-titres et son](../../01-Scènes-et-caméras/Scènes/04-Sections-sous-titres-et-son.md) ; appeler directement `Scene.add_subcaption` écrit le même stockage (revu le 2026-10-19) ;
- `Scene.pause` / `Scene.wait_until` et les `stop_condition` / `frozen_frame` de `Wait` — pris en charge, non démontrés ici ; voir [Jouer et attendre (chapitre Scène)](../../01-Scènes-et-caméras/Scènes/03-Lecture-et-attente-la-famille-play-wait.md) ;
- `lag_ratio` au niveau du play — pas de vidéo : le `win.play` de RTM remplace les mots-clés `run_time` / `rate_func` (et depuis le 2026-10-17 `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`) ; un passage erroné imprime l'avertissement « RTM does not support this parameter » (qui n'est plus silencieux), et l'échelonnement doit être écrit sur le constructeur de l'animation ou `AnimationGroup`.

---

Voir aussi : [Cycle de vie et paramètres courants](01-Cycle-de-vie-des-animations-et-paramètres-de-constructeur-communs.md) · [Syntaxe `.animate`](03-Syntaxe-de-.animate-et-generate_target-MoveToTarget.md) · [Jouer et attendre (chapitre Scène)](../../01-Scènes-et-caméras/Scènes/03-Lecture-et-attente-la-famille-play-wait.md)