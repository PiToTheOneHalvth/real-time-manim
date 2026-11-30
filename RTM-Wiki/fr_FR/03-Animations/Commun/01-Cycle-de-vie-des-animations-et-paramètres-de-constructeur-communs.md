# Cycle de vie des animations et paramètres de constructeur communs

Chaque classe d'animation (`Create`/`FadeIn`/…) hérite du cycle de vie en quatre phases de `Animation` et partage un ensemble de paramètres de constructeur communs ; `win.play(...)` de RTM accepte ces arguments nommés. Comprendre ces deux points répond de lui-même à bien des « pourquoi ».

## Paramètres

### `Animation` (classe de base des animations : cycle de vie + paramètres de constructeur communs)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

Chaque objet d'animation traverse quatre phases dans un seul `win.play(...)` ; **vous n'avez pas besoin de les redéfinir**, mais les comprendre explique beaucoup de « pourquoi » :

| Phase | Quand | Ce qu'elle fait |
| --- | --- | --- |
| `begin()` | initialisation unique avant la lecture | enregistre `starting_mobject = mobject.copy()`, construit la cible et suspend l'updater si nécessaire (lorsque `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | appelée une fois par image, `alpha` 0 → 1 | l'interpolation proprement dite ; `rate_func` et `lag_ratio` prennent tous deux effet ici (`get_sub_alpha()` calcule la progression propre à chaque sous-mobject) |
| `finish()` | à la fin de la lecture | force `interpolate(1)` et restaure l'updater |
| `_setup_scene()` / `clean_up_from_scene(scene)` | avant le début / après la fin | ajoute le mobject de l'**introducer** à la scène avant de commencer ; retire le mobject du **remover** de la scène après la fin |

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | l'objet animé ; **ce qui peut être passé** : n'importe quel `Mobject`. Avec `None`, un `Mobject` vide est utilisé (on en passe normalement un pour tout sauf `Wait`/`Add`) |
| `run_time` | `float` | `1.0` | durée totale de l'animation (secondes). **Ce qui peut être passé** : tout nombre positif. **Les classes propres à RTM ne valident pas à la construction** (la valeur est stockée directement ; une valeur négative/0 ne lève pas d'erreur) ; la **version ManimCE** lève `ValueError("The run_time of Animation cannot be negative...")` à la construction (`0` ne lève pas d'erreur). Le repli de RTM se trouve dans `win.play` : il lève `ValueError` pour **un play entier dont le `run_time` total est `<= 0`** (`window/play.py:_validate_play_run_time`, en correspondance avec le `Scene.validate_run_time` de CE), et une valeur positive inférieure à une image est portée à une image avec un avertissement |
| `lag_ratio` | `float` | `0.0` | ratio de décalage des sous-mobjects : la progression du sous-mobject `i` = `rate_func` appliquée à `alpha*full_length - i*lag_ratio`, où `full_length = (n-1)*lag_ratio + 1` ; cela ne change pas la durée totale, seulement sa répartition entre les `n` sous-mobjects |
| `rate_func` | `Callable` | `smooth` | rate function, qui décide de la correspondance « progression ↔ temps ». **Ce qui peut être passé** : `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (voir [Rate functions](../../08-Utilitaires/02-Rate-functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` inverse la rate function (une sensation de « rembobinage »). **Déconseillé** en tant que `remover`/`introducer` : cela ne change pas ces deux indicateurs |
| `name` | `str \| None` | `None` | le nom affiché dans le journal de rendu, par défaut `<class name>(<Mobject name>)`. **Déconseillé de le modifier** : il n'affecte que le journal, l'image reste inchangée |
| `remover` | `bool` | `False` | `True` retire le mobject de la scène à la fin de la lecture |
| `introducer` | `bool` | `False` | `True` ajoute le mobject à la scène avant la lecture |
| `suspend_mobject_updating` | `bool` | `True` | suspend l'updater propre du mobject pendant l'animation (afin que l'updater n'écrase pas l'interpolation). **Déconseillé de le modifier** : avec un mobject sans updater, les deux valeurs donnent une image identique |
| `use_override` | `bool` | `True` | s'il faut utiliser la version surchargée si le type du mobject a surchargé cette classe d'animation avec `override_animation`. Le mécanisme de surcharge est câblé (`Animation.__new__` consulte le registre des surcharges, `animation_override_for` prend en charge le repli par nom identique entre espaces de noms, et `False` conserve la classe d'animation d'origine). **Déconseillé de le modifier** : vous n'en aurez pas besoin au quotidien |

> **Retourne** : une instance `Animation` ; passez-la directement à `win.play(...)`.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | les valeurs par défaut à remplacer en bloc (par ex. `run_time=2, rate_func=linear`) ; **ce qui peut être passé** : tout paramètre de constructeur du tableau ci-dessus. Cela s'applique globalement et il est **déconseillé** de le modifier dans du code de bibliothèque ; l'appeler sans argument `set_default()` restaure les valeurs par défaut d'origine |

> **Retourne** : rien (il modifie sur place les valeurs par défaut du constructeur de cette classe d'animation).

### `set_rate_func` (méthode chaînable)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | la nouvelle rate function (par ex. `linear`). Elle renvoie `self`, donc le chaînage continue |

> **Retourne** : `self` (elle modifie `rate_func` sur place et se renvoie elle-même). Les méthodes chaînables telles que `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` sont toutes implémentées sur l'`Animation` propre à RTM (test `tests/test_gap_wait_timeline.py`).

#### Exemple : les paramètres de constructeur communs d'Animation un par un

Il passe les paramètres de constructeur explicitement un par un : `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, ainsi que les valeurs par défaut en bloc de `set_default` et la méthode chaînable `set_rate_func`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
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
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w / h / hidden
        win.scene = self                          # paramètre win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— signature à l'écran : les paramètres de constructeur partagés par toutes les animations ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=0.5)

        # —— Étape 1 : run_time + rate_func ——
        l1 = Text("Create(sq, run_time=1.4, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(Create(sq, run_time=1.4, rate_func=linear))    # paramètres run_time / rate_func

        # —— Étape 2 : lag_ratio : Write décalé glyphe par glyphe ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=1.6)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(Write(txt, lag_ratio=0.5, run_time=1.6))       # paramètre lag_ratio (glyphes écrits un par un)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.3)

        # —— Étape 3 : introducer / remover : les deux hooks du cycle de vie pour l'entrée/sortie de scène ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=0.9))   # paramètre introducer
        win.play(Wait(0.3))
        win.play(FadeOut(sq2, remover=True, run_time=0.9))               # paramètre remover

        # —— Étape 4 : reverse_rate_function : rembobinage ——
        win.play(FadeOut(l3), run_time=0.3)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=1.2, rate_func=linear))        # paramètre reverse_rate_function (rembobine de PI/2 à 0)
        win.play(FadeOut(l4), run_time=0.3)

        # —— Étape 5 : valeurs par défaut en bloc de set_default + méthode chaînable set_rate_func ——
        l5 = Text("Rotate.set_default(run_time=1.2, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 1.2s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        Rotate.set_default(run_time=1.2, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # paramètres run_time=1.2 / rate_func=linear (depuis les valeurs par défaut)
        Rotate.set_default()                                    # appelée sans arguments pour restaurer les valeurs par défaut
        rot = Rotate(ci, -PI / 2, run_time=0.8)
        rot.set_rate_func(linear)                               # méthode set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : il commence par écrire le titre et toute la signature `Animation(...)`, puis démontre en cinq étapes —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — une durée non par défaut plus une vitesse constante ;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — décalé glyphe par glyphe, écrit caractère par caractère ;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — parcourt les deux hooks d'entrée et de sortie de scène ;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — tourne en revenant depuis le point final ;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` fait que le `Rotate(ci, PI/2)` ultérieur s'exécute linéairement pendant 1,2 seconde sans aucun argument ; à la fin `set_default()` restaure les valeurs par défaut et `set_rate_func(linear)` modifie la rate function à la main pour comparaison.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> Remarque :
>
> - `FadeOut` fixe `remover=True` en interne (le passer ou non ne change rien).
> - L'`introducer` de `FadeIn` n'est **pas fixé** dans RTM : il vaut `False` par défaut, et un `introducer=True` explicite est accepté. Pour démontrer « introducer/remover sur n'importe quelle animation », le passer à `Create` / une animation personnalisée est plus fiable.
> - `set_default` est un interrupteur global au niveau de la classe ; pensez à le restaurer après usage.

Non démontrés :

- `name` — n'affecte que le repr/le journal de rendu, l'image reste inchangée ;
- `suspend_mobject_updating` — pas de vidéo : avec un mobject sans updater, True/False donnent une image identique ;
- `use_override` — le mécanisme de surcharge est câblé (registre `override_animation` + repli par nom identique entre espaces de noms de `animation_override_for`, `use_override=False` conserve la classe d'origine), toujours non démontré : il nécessite une sous-classe de Mobject personnalisée, et il n'y a pas de différence visible de paramètre ;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — implémentées (test `tests/test_gap_wait_timeline.py`), toujours non démontrées : simple accès aux attributs, aucune différence d'image.

---

Voir aussi : [paramètres de play et de wait](02-Paramètres-de-Scene.play-wait-pause-wait_until.md) · [syntaxe .animate](03-Syntaxe-de-.animate-et-generate_target-MoveToTarget.md) · [La famille Fade](../Fondus/01-La-famille-Fade-FadeIn-FadeOut.md)