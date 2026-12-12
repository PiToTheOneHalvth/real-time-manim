# Angles et boîtes d'appel (2) : annotations étiquetées

Les classes de lignes/polygones étiquetés sont définies dans `mobject/geometry/labeled.py` et sont toutes basées sur `Label` (une combinaison à trois couches de « texte + boîte d'arrière-plan + cadre »). Chaque classe possède un exemple, et chaque exemple modifie une fois chacun des **paramètres renseignables** de cette classe.

> **Les dictionnaires de configuration ne prennent effet que lorsque le libellé est une chaîne** : `label_config` / `box_config` / `frame_config` ne sont utilisés que lorsque `label` est un `str` (une chaîne est rendue avec `MathTex`) ; lorsque vous passez directement un objet `Text`/`MathTex` déjà prêt, les trois dictionnaires sont ignorés et le style propre à l'objet l'emporte (le premier bloc de l'exemple le démontre).

## Paramètres

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | requis | contenu du libellé ; une **chaîne** est rendue avec `MathTex` (et c'est seulement alors que les trois dictionnaires ci-dessous prennent effet), ou vous pouvez passer directement un objet déjà prêt |
| `label_config` | `dict \| None` | `None` | configuration transmise au libellé (effective uniquement pour les chaînes ; les défauts sont `color=WHITE`, `font_size=48`), par ex. `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | configuration transmise à la boîte d'arrière-plan, par ex. `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | configuration transmise au cadre, par ex. `{"color": ORANGE, "stroke_width": 6}` |

Renvoie un `VGroup` (cadre + boîte d'arrière-plan + texte, trois couches), que vous pouvez `.scale()` et `.move_to()` dans son ensemble.

#### Exemple : le défaut / chacun des trois dictionnaires modifié une fois / passage d'un objet déjà prêt

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— défaut : texte blanc + la boîte d'arrière-plan par défaut ——
        l1 = Label("x")   # le paramètre "label" : une chaîne est rendue avec MathTex
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config : effectif uniquement pour les libellés sous forme de chaîne (couleur / taille de police) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # le paramètre "label_config"
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config : couleur et opacité de la boîte d'arrière-plan ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # le paramètre "box_config"
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config : couleur et largeur de trait du cadre ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # le paramètre "frame_config"
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— lorsque label n'est pas une chaîne, *_config n'est pas lu : utilisez un mobject déjà prêt comme libellé ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # le paramètre "label" recevant un Mobject : la config est ignorée
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : LabeledLine —— un libellé sur une ligne ===========================
```

Ce que fait ce code : le premier bloc est le style par défaut. Les trois blocs suivants modifient chacun un seul dictionnaire, et la légende sous chacun indique quel paramètre ce bloc modifie :

- `label_config` (texte rouge, taille 72) ;
- `box_config` (un fond semi-transparent sarcelle) ;
- `frame_config` (un cadre orange épais).

Le dernier bloc passe directement un `Text` comme libellé et fournit tout de même `label_config={"color": RED}`, mais le texte à l'écran reste le petit texte jaune propre au `Text` — ce qui montre que le dictionnaire ne prend effet que pour les libellés sous forme de chaîne.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> Remarque : pour restyler un `Text`/`MathTex` déjà prêt, définissez le style sur cet objet (`Text("hi", color=YELLOW)`) et n'attendez pas que `label_config` s'en charge.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | requis | le libellé sur la ligne (une chaîne est rendue avec `MathTex`) |
| `label_position` | `float` | `0.5` | ratio de la position du libellé le long de la ligne (0 début à 1 fin) ; l'exemple compare successivement 0,2 / 0,5 / 0,8 |
| `label_config` | `dict \| None` | `None` | configuration du libellé (effective uniquement pour les libellés sous forme de chaîne) |
| `box_config` | `dict \| None` | `None` | configuration de la boîte d'arrière-plan |
| `frame_config` | `dict \| None` | `None` | configuration du cadre |
| `*args` / `**kwargs` | — | — | **`start`/`end` doivent être écrits comme arguments nommés** (`LabeledLine("3cm", start=..., end=...)`) : les 5 premiers paramètres positionnels de la signature sont occupés par `label` / `label_position` / `label_config` / `box_config` / `frame_config`, donc passer les 2e à 6e paramètres positionnellement les décale tous (cela déclenche un bug amont de manim, signalé dans 98-Feature-List §5.2) |

#### Exemple : trois valeurs de `label_position` + le trio de configuration + un objet déjà prêt comme libellé

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— label_position : ratio de la position du libellé le long de la ligne (0 début à 1 fin) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # le paramètre "label_position"
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # les paramètres "start / end doivent être des arguments nommés"
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # le libellé glisse le long de la ligne

        # —— le trio label_config / box_config / frame_config ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— la même ligne peut aussi recevoir un mobject déjà prêt comme libellé ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : LabeledArrow —— la version flèche ==========================
```

Ce que fait ce code : l'image se divise en un bloc de gauche et un bloc de droite.

- À gauche, trois lignes identiques reçoivent successivement `label_position` 0,2 / 0,5 / 0,8, et le libellé glisse de gauche à droite le long de la ligne.
- À droite, la ligne supérieure fournit ensemble `label_config` / `box_config` / `frame_config` (texte rouge, fond sarcelle, cadre orange).
- La ligne inférieure passe un `Text` comme libellé et règle `label_position` sur 0,35.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> Remarque : avec `label_position=0` / `1`, le libellé se place exactement sur une extrémité (laissez de la place aux extrémités lorsque vous dessinez la ligne) ; les paramètres autres que `start`/`end`, comme la couleur et la largeur de trait, sont toujours transmis à la `Line` sous-jacente comme arguments nommés.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # forwards to LabeledLine / Arrow; signature is the same as LabeledLine
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | identique à `LabeledLine` | exactement le même ensemble de paramètres que `LabeledLine` |
| `start` / `end` | `array-like` | requis | de même, **doivent être des arguments nommés** |
| `**kwargs` | — | — | tout le reste continue d'être transmis à `Arrow` (l'exemple fournit `color=GOLD`) |

#### Exemple : deux valeurs de `label_position` + le trio de configuration

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— le même ensemble de paramètres que LabeledLine, seule la forme est une flèche ——
        for i, pos in enumerate([0.2, 0.6]):   # le paramètre "label_position"
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # la couleur et les autres continuent d'être transmis à Arrow
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— le trio de configuration fonctionne ici aussi ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : LabeledPolygram —— il trouve la position à l'intérieur du polygone ===
```

Ce que fait ce code : les deux flèches dorées du haut ne diffèrent que par `label_position` (0,2 / 0,6) ; celle du bas fournit tout le trio de configuration — texte rouge, fond violet, cadre jaune — ce qui prouve qu'il s'agit de la même interface de configuration que `LabeledLine`, seule la forme est une flèche.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> Remarque : la largeur de la tête de flèche empiète sur la longueur de la ligne, donc à `label_position` identique, le libellé semble légèrement plus avancé que dans la version ligne ; pour un contrôle précis, interprétez `label_position` comme un « ratio », et non comme une échelle en pourcentage.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | requis | **chaque groupe de sommets doit être un anneau complet de sommets** : `LabeledPolygram([v1, v2, v3], label=...)`. Passer les trois points comme trois paramètres positionnels (`LabeledPolygram(v1, v2, v3, ...)`) lève `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` (mesuré identique sur les deux moteurs) ; un anneau ouvert est fermé automatiquement |
| `label` | `str \| Mobject` | requis | le libellé placé au « point le plus interne » du polygone (pôle d'inaccessibilité) |
| `precision` | `float` | `0.01` | précision de l'algorithme PolyLabel, et elle **doit correspondre à l'échelle de la figure** : la valeur par défaut suffit lorsque la figure s'étend sur quelques unités, mais une figure s'étendant sur des dizaines de milliers d'unités nécessite 1 à 10 (l'exemple compare avec 0,5) |
| `label_config` | `dict \| None` | `None` | configuration du libellé |
| `box_config` | `dict \| None` | `None` | configuration de la boîte d'arrière-plan |
| `frame_config` | `dict \| None` | `None` | configuration du cadre |

Il ne place qu'**un seul** libellé : lorsque plusieurs groupes de sommets sont passés ensemble, PolyLabel trouve l'anneau le plus grand en superficie parmi tous et y place le libellé, et non un libellé par anneau.

#### Exemple : un seul anneau / `precision` / deux anneaux / le trio de configuration

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— un groupe de sommets (un anneau fermé) : le libellé se place automatiquement à l'endroit le plus « spacieux » à l'intérieur du polygone ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # le paramètre "*vertex_groups" : chaque groupe est un anneau de sommets
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # le paramètre "label"
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision : la précision de recherche de l'algorithme PolyLabel, qui doit correspondre à l'échelle de la figure ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # le paramètre "precision=0.5"
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— plusieurs groupes de sommets : chaque anneau se ferme tout seul et le libellé se place dans le plus grand ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # premier anneau : le grand triangle
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # second anneau : le petit triangle
                              label="2x", color=ORANGE)   # le paramètre "*vertex_groups" : deux anneaux
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— le trio de configuration du libellé : label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre blocs sont comparés.

- À gauche, un triangle ne reçoit qu'un seul anneau de sommets (le libellé se place automatiquement à l'endroit intérieur le plus spacieux).
- Le carré en haut au centre règle `precision` sur 0,5.
- En haut à droite, **deux anneaux complets** de sommets sont passés ensemble (un grand triangle + un petit triangle) et le libellé se place dans le plus grand.
- Le quatrième triangle, en bas à gauche, fournit tout le trio de configuration — texte rouge, fond sarcelle, cadre orange.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> Remarque : donnez chaque groupe de sommets comme « un anneau » et ne mélangez pas les coordonnées de différents anneaux dans la même liste ; lorsque `precision` est plus grande que l'échelle de la figure, la recherche devient grossière et la position du libellé peut dériver, donc l'indication « la précision correspond à l'échelle » est le choix le plus sûr.

---

Voir aussi : [Angles et boîtes d'appel](04-Angles-et-encadrés-d-annotation-1-angles-et-boîtes-de-surbrillance.md) · [Polygones et étoiles](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Styles VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)