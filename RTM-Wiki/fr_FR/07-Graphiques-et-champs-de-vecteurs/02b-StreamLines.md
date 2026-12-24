# StreamLines

Disperse des « particules de test » sur une grille, intègre leurs trajectoires le long du champ avec la méthode d'Euler et les dessine comme des courbes lisses qui montrent d'un coup d'œil la direction du flux ; les couleurs sont par défaut échantillonnées dans le dégradé selon l'intensité du champ. **La construction simule chaque trace complète**, donc un `virtual_time` plus grand ralentit la construction. RTM n'a pas de renderer dédié aux lignes de courant ; il passe par le rendu générique de repli pour les vecteurs. En test, la création ligne par ligne, le flux continu et l'extinction douce fonctionnent tous (voir les exemples ci-dessous).

## class StreamLines (rendu générique de repli pour vecteurs de RTM)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### Paramètres

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `func` | `Callable` | requis | fonction du champ |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | idem `ArrowVectorField` | idem ci-dessus | liés à la coloration |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | la **zone d'apparition** des particules (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | lignes de courant en 3D |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | amplitude de la perturbation aléatoire par point d'apparition (pour éviter un aspect trop régulier) |
| `n_repeats` | `int` | `1` | combien de particules apparaissent par point d'apparition |
| `dt` | `float` | `0.05` | pas d'intégration ; plus petit = trajectoires plus précises |
| `virtual_time` | `float` | `3` | la « durée » simulée de chaque ligne de courant ; plus grand = lignes plus longues et construction plus lente |
| `max_anchors_per_line` | `int` | `100` | nombre maximal d'ancres par ligne ; l'excédent est décimé (réduit la complexité, pas la longueur) |
| `padding` | `float` | `3` | de combien une particule peut sortir de la boîte d'apparition avant terminaison |
| `stroke_width` | `float` | `1` | largeur de ligne |
| `opacity` | `float` | `1` | opacité |
| `**kwargs` | - | - | transmis à `VectorField` |

**Retourne** un `StreamLines` ; chaque ligne de courant est stockée dans l'attribut `stream_lines`.

### Méthodes d'animation

| Signature | Fréquence | Effet |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | dessine les lignes de courant une par une dans un **ordre aléatoire** ; `run_time` vaut par défaut `virtual_time`, `lag_ratio` vaut par défaut `run_time/2/nombre de lignes` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | démarre l'animation de **flux continu** (attache un updater, aucune valeur de retour) ; `warm_up=True` allume d'abord les lignes une par une, et `time_width` est la proportion de chaque ligne visible à un instant donné |
| `end_animation() -> AnimationGroup` | 🔴 | éteint en douceur l'animation continue (lève `ValueError` si `start_animation` n'a pas été appelée) ; retourne une animation jouable |

#### Exemple : create dessine les lignes une par une dans un ordre aléatoire

Un champ `sx*sin + sy*cos` avec une grille d'apparition `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, pas 0.9, décalée vers le bas dans son ensemble pour rester à l'écart de l'en-tête. Un sarcelle uniforme, une largeur de ligne 4, `padding=0.45`, un plafond de 50 ancres et `virtual_time=3.0` donnent des lignes de courant continues plus longues et plus lisses ; `sl.create(run_time=2.3)` dessine les lignes une par une dans un ordre aléatoire.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # étiquette de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # fonction du champ
        sl = StreamLines(
            func,                                   # paramètre "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # dessine les lignes une par une dans un ordre aléatoire
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : au moment de la construction, la trajectoire complète de chaque ligne de courant est déjà intégrée. `virtual_time=3.0` simule 3 secondes virtuelles pour des trajectoires plus longues, et `max_anchors_per_line=50` garde les arcs lisses (plus d'ancres ralentissent la construction) ; `padding=0.45` permet aux lignes de dépasser un peu de la boîte d'apparition au lieu d'être coupées au bord.

Ensuite `sl.create(run_time=2.3)` dessine ces courbes une par une dans un **ordre aléatoire** — le `lag_ratio` par défaut les répartit automatiquement selon `run_time/2/nombre de lignes`, donnant au segment entier un rythme de croissance échelonné.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> Remarque :
>
> - Le `run_time` de `create()` **vaut par défaut `virtual_time`** — si vous l'omettez, le tracé ressemble à une attente de 3 secondes.
> - Un `virtual_time` plus grand ralentit la construction (toute la trace est intégrée à la création) ; pour de grands champs, commencez par le réduire, ou réduisez `max_anchors_per_line`.

#### Exemple : flux continu avec start_animation / end_animation

Les mêmes lignes de courant sont d'abord dessinées avec `create`, puis `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` attache le flux continu, et après 3.2 secondes `win.play(sl.end_animation(), ...)` l'éteint en douceur.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # étiquette de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # fonction du champ
        sl = StreamLines(
            func,                                   # paramètre "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # dessine d'abord les lignes de courant
        self.add(sl)   # place "sl" lui-même dans la scène : l'updater vit sur lui, et sans add tout le champ est noir
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # paramètres "flow_speed" / "time_width"
        win.play(Wait(3.2))   # le point lumineux continue de circuler le long des lignes pendant 3.2 secondes
        win.play(sl.end_animation(), run_time=1.2)   # éteint en douceur l'animation continue
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `start_animation` **attache directement un updater** (elle n'a pas de valeur de retour et ne peut pas être jouée seule via `play`), il suffit donc de l'appeler avant `win.play(Wait(3.2))`.

Chacun des trois paramètres gère une chose :

- `flow_speed=1.5` décide de la vitesse de déplacement du point lumineux ;
- `time_width=0.5` décide de la fraction de chaque ligne allumée à un instant donné ;
- `warm_up=False` saute le « préchauffage ligne par ligne » et fait circuler le flux immédiatement.

Enfin `end_animation()` retourne une animation jouable qui fait sortir en douceur l'effet continu.

La ligne `self.add(sl)` au milieu ne peut pas être omise : `create` ne place dans la scène que **chaque ligne individuelle** ; le groupe `sl` lui-même n'est pas dans la scène, alors que l'updater vit sur `sl`. Sans cet ajout, `begin()` a déjà réduit les lignes à vide et l'updater ne s'exécute jamais, si bien que l'image est entièrement noire (mesuré à l'identique sur les deux moteurs).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> Remarque :
>
> - `end_animation()` lève `ValueError` quand `start_animation` n'a **jamais été appelée** ; inversement, `start_animation` seule sans extinction se rend aussi correctement (l'image reste simplement dans l'état de flux), mais la paire doit apparaître ensemble pour bien expliquer ce couple d'API.
> - Pendant l'animation continue, les points lumineux continuent de se déplacer à travers `Wait`, donc le contenu de l'image diffère d'une frame à l'autre ; la phase des points lumineux peut légèrement différer entre les deux moteurs — c'est normal.
> - **Le piège le plus mortel est d'oublier `self.add(sl)`** — le symptôme est que tout le champ de lignes de courant disparaît dès que le flux démarre, sans aucune erreur.

---

Voir aussi : [Vector Fields and Streamlines](02-Champs-de-vecteurs-ArrowVectorField-et-VectorField.md) · [Graph and DiGraph](01-Théorie-des-graphes-Graph-et-DiGraph.md) · [Graph Editing and Layout](01b-Édition-de-graphes-et-transformations-de-disposition.md)