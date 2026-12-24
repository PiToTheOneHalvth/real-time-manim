# Entrées spéciales : Broadcast

La section « 7.4 Special entrances » du manuel ne couvre ici qu'une seule classe, `Broadcast` : elle émet des copies qui se propagent anneau par anneau depuis un point focal, produisant un effet d'onde radar/sonar.

Rendu vérifié — `Broadcast` ne figure pas dans la liste d'export d'animations propre à RTM ; les exemples utilisent le `Broadcast` de manim rendu via la timeline RTM, le patch `_spec.Broadcast` de RTM le faisant fonctionner. Les deux jeux de paramètres ont chacun leur clip.

## Paramètres

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

Hérite de `Broadcast(LaggedStart) ← AnimationGroup`, depuis `animation/specialized.py`. Depuis `focal_point`, elle **émet `n_mobs` copies de la forme qui se propagent anneau par anneau** : chaque copie `Restore` depuis `initial_width` jusqu'à sa taille d'origine, tandis que son opacité passe de `initial_opacity` à `final_opacity`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | la forme diffusée (copiée en interne `n_mobs` fois, l'original n'est pas affecté). **accepte** tout objet vectoriel tel que `Circle`, `Dot` |
| `focal_point` | `Sequence[float]` | `ORIGIN` | le centre d'émission. **accepte** un point de coordonnées — les valeurs par mot-clé comme positionnelles prennent strictement effet (corrigé le 2026-10-16 : un `focal_point=ORIGIN` explicite donne la sémantique du manuel, et la forme positionnelle `Broadcast(mob, ORIGIN, 3)` ne lève plus `TypeError`). Lorsqu'il n'est pas passé, le patch RTM prend encore le centre du mobject (une différence préexistante ; le défaut est laissé tel quel pour que les rendus existants restent inchangés ; les deux exemples le passent explicitement) |
| `n_mobs` | `int` | `5` | nombre de copies |
| `initial_opacity` | `float` | `1` | opacité de départ (0–1) |
| `final_opacity` | `float` | `0` | opacité finale (0–1) |
| `initial_width` | `float` | `0.0` | largeur de départ (`0` part d'un point, `0.2` part d'un petit cercle) |
| `remover` | `bool` | `True` | supprime les copies à la fin |
| `lag_ratio` | `float` | `0.2` | ratio de décalage entre les anneaux (plus il est grand, plus c'est « l'un après l'autre ») |
| `run_time` | `float` | `3` | durée totale |
| `**kwargs` | `Any` | — | transmis à `LaggedStart`/`AnimationGroup` (par ex. `rate_func`) |

> **Retourne** : `Animation` (à passer à `play` pour la jouer). Elle repose sur `LaggedStart` — RTM la rend de même avec la classe propre à manim (voir les mesures dans [Composition](../Composition/01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap.md)).

#### Exemple : une onde radar à 6 anneaux se propageant depuis le point focal vers la transparence

Un anneau teal est copié 6 fois ; les copies grandissent de façon décalée depuis un petit cercle et s'estompent, donnant anneau après anneau une onde qui se propage vers l'extérieur.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # centre d'émission
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # l'anneau diffusé
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # fait apparaître l'étiquette et le point focal
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # paramètre "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # paramètre "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # paramètre "lag_ratio / run_time"
        win.play(Wait(1.6))   # maintient pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il place un grand anneau sur un point focal teal en bas de l'image, et `Broadcast` le copie 6 fois ; chaque copie grandit depuis le petit cercle `initial_width=0.2` jusqu'à sa taille complète, décalée de `lag_ratio=0.3`, tandis que son opacité passe de 1 à 0 — anneau après anneau, une onde radar se propage vers l'extérieur.

`remover=True` efface les copies à la fin, ne laissant que le point focal.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> Remarque : lorsque `focal_point` n'est pas passé, le défaut reste le centre du mobject (une différence préexistante de RTM, laissée telle quelle pour que les rendus existants restent inchangés) ; seule une valeur **explicite** correspond à la sémantique du manuel — et désormais les valeurs par mot-clé comme positionnelles prennent strictement effet (les deux exemples le passent explicitement par mot-clé).

#### Exemple : un jeu comparatif avec un point focal différent, moins d'anneaux et une fin semi-transparente

Le second jeu de paramètres : 4 anneaux, un départ plus large, une fin à 40 % d'opacité, un décalage plus large, et `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # le nouveau centre d'émission
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # un anneau plus petit
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # fait apparaître l'étiquette et le point focal
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # paramètre "n_mobs=4" (moins d'anneaux)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # paramètre "opacity / initial_width" (fin semi-transparente)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # paramètre "lag_ratio / rate_func"
        win.play(Wait(1.6))   # maintient pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le point focal se déplace vers le point gris à gauche de l'image, le rayon de l'anneau devient 1.5, et tout le jeu de paramètres est remplacé :

- seulement 4 anneaux ;
- le départ fait déjà un demi-anneau de large (`initial_width=0.5`) ;
- il s'arrête à 40 % d'opacité à la fin ;
- le décalage est élargi à `lag_ratio=0.5` ;
- `rate_func=smooth`.

Les ondulations sont moins nombreuses, plus lentes et plus « pâles ». Regardés côte à côte, les deux exemples montrent ce que fait chacun des paramètres du tableau ci-dessus pris isolément.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

Non démontré : le `remover` de `Broadcast` — pas de vidéo : ce qui est supprimé à la fin, ce sont les copies internes, indiscernables à l'écran une fois `final_opacity=0`. La section du manuel ne comporte aucune autre entrée.

> **Mise à jour du 2026-10-16** : le défaut de `focal_point` reste le centre du mobject (une différence préexistante de RTM ; le défaut est inchangé pour que les rendus existants restent identiques), mais une valeur explicite prend désormais strictement effet — le mot-clé `focal_point=ORIGIN` donne la sémantique du manuel, et la forme positionnelle `Broadcast(mob, ORIGIN, 3)` ne lève plus d'emblée `TypeError` (elle plantait auparavant).

---

Voir aussi : [AnimationGroup et lag_ratios](../Composition/01-AnimationGroup-et-les-ratios-de-décalage-LaggedStart-LaggedStartMap.md) · [Animations de rotation](01-Animations-de-rotation-Rotate-et-Rotating.md)