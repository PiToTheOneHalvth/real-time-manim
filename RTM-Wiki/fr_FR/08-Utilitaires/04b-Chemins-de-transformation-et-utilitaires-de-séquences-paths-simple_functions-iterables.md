# Chemins de transformation et utilitaires de séquences : paths, simple_functions, iterables

Trois petits modules utilitaires : trajectoires de transformation, petites fonctions mathématiques et gestion de séquences ; tous disponibles via `from manim import ...` sauf indication contraire. RTM réutilise directement l'implémentation de manim — le hook `path_func` de `Transform` et les opérations de séquence numpy sont identiques au bit près. Les deux exemples de cette page démontrent les trois trajectoires de `path_along_arc` et les arêtes fermées de `adjacent_pairs` + les valeurs de trois petites fonctions mathématiques ; tous ont été rendus dans RTM.

## `path_along_arc` — transformation le long d'un arc (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

Pour `Transform(m1, m2, path_func=...)` : fait voyager chaque point le long d'un arc, en tournant de `arc_angle` radians pour atteindre l'extrémité (autour de `axis`). `arc_angle=TAU/2` est un demi-tour, `-TAU/2` l'inverse ; `|arc_angle| < 0.01` dégénère automatiquement en un chemin droit.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `arc_angle` | `float` | requis | angle balayé par chaque point (en radians, peut être négatif) |
| `axis` | `Vector3DLike` | `OUT` | axe de rotation |

> **Retourne** : `PathFuncType` avec la signature `(start_points, end_points, alpha) -> points` ; passez-le directement à `Transform(..., path_func=...)`.

#### Exemple : trois trajectoires de transformation de la même corde

Trois voies ont des points de départ et d'arrivée identiques (la même corde) et partent ensemble : la voie du haut `path_along_arc(-TAU / 2)` bombe au-dessus de la corde, la voie du milieu est un chemin droit par défaut, et la voie du bas `path_along_arc(TAU / 2)` bombe en dessous — l'arc de demi-tour est exactement un demi-cercle dont la corde est le diamètre.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        xs0, xs1 = -1.8, 1.8   #x de début et de fin partagés des trois voies (même longueur de corde)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   #haut : demi-tour en sens inverse (l'arc bombe vers le haut)
            (-0.2, BLUE, "straight (default)", None),   #milieu : chemin droit par défaut
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   #bas : demi-tour en sens direct (l'arc bombe vers le bas)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   #corde (ligne droite de référence, translucide)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   #nom de la voie au-dessus de la ligne
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   #anneau de départ
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   #anneau d'arrivée
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   #point de départ
            target = Dot([xs1, y, 0], radius=0.14, color=c)   #point cible à l'arrivée
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   #positions des voies d'abord
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   #les trois points prennent position
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   #une corde × trois path_funcs démarrant ensemble
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #note du bas
        win.play(FadeIn(note), run_time=0.8)   #la note apparaît en fondu
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

« Ce que fait ce code » : la corde grise translucide de chaque voie est la référence de « distance en ligne droite », et trois points colorés effectuent simultanément un `Transform` vers le même point d'arrivée — seul `path_func` diffère. Les points vert et rouge bombent en demi-cercles de part et d'autre de la corde (`±TAU/2` sont exactement des demi-cercles dont le diamètre est égal à la corde), tandis que le point bleu suit un chemin droit par défaut. Prenez n'importe quelle image à mi-parcours et vous verrez les trois points sur des trajectoires complètement différentes.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> Remarque :
>
> - L'arc de `path_along_arc` est **un arc balayé autour du milieu entre le départ et l'arrivée** ; à `±π`, c'est un demi-cercle dont la corde est le diamètre, et la « hauteur de bombement » de l'arc vaut la moitié de la longueur de la corde — une corde trop longue envoie l'arc hors de l'écran, alors laissez suffisamment de place lors du cadrage.
> - Aux petits angles (`< 0.01`), il dégénère automatiquement en une ligne droite et ne tremblera pas à cause de problèmes numériques.

## Autres fonctions de chemin (`utils/paths.py`)

| Signature | Signification |
| --- | --- |
| `straight_path() -> PathFuncType` | chemin droit (comportement par défaut de `Transform`) |
| `clockwise_path() -> PathFuncType` | demi-cercle dans le sens horaire (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | demi-cercle dans le sens antihoraire (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | chaque point tourne autour de **son propre** centre (pas au niveau supérieur ; nécessite `real_time_manim.manim.utils.paths.path_along_circles`) |
| `spiral_path(angle, axis=OUT)` | chemin en spirale tournant tout en convergeant vers l'extrémité (pas au niveau supérieur ; nécessite `real_time_manim.manim.utils.paths.spiral_path`) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | les angles inférieurs à cette valeur dégénèrent automatiquement en un chemin droit (pas au niveau supérieur) |

## `iterables` — utilitaires de séquences

> Les entrées marquées ⚙ nécessitent `from real_time_manim.manim.utils.iterables import ...` (chemin profond ; les alias de RTM pointent vers le même module embarqué) ; les autres sont disponibles via `from real_time_manim import ...`.

| Signature | Fréquence | Signification |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | conversion intelligente en liste : une chaîne devient `[str]`, un itérable devient `list(...)`, tout le reste devient `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | idem, en tuple |
| `adjacent_pairs(objects)` | 🟡 | paires adjacentes circulaires : `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (courant pour dessiner les arêtes d'un polygone) |
| `adjacent_n_tuples(objects, n)` | ⚪ | tuples circulaires de longueur `n` (généralisation de `adjacent_pairs`) |
| `remove_nones(sequence) -> list` | 🟡 | supprime tous les éléments « falsy » (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | fusion avec dédoublonnage, **en préservant l'ordre de l2** |
| `list_difference_update(l1, l2) -> list` | 🟡 | éléments de `l1` absents de `l2` |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | aplatit plusieurs listes en une seule |
| `remove_list_redundancies(lst) -> list` | 🟡 | dédoublonnage en conservant la **dernière** occurrence (ordonné selon la dernière position) ; remplace `list(set(...))` |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | complète la plus courte en **répétant des éléments précédents** pour égaliser les longueurs |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | idem, mais complété par **cyclage** |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | si tous les éléments sont d'un type donné |
| `stretch_array_to_length(nparray, length)` | ⚪ | rééchantillonne un tableau par indices jusqu'à une longueur cible |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | découpe une séquence en lots contigus de même propriété |
| ⚙ `resize_array(nparray, length)` | ⚪ | complète/tronque de façon cyclique jusqu'à une longueur |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | redimensionne en dupliquant des éléments (en préservant l'ordre) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | redimensionne par interpolation linéaire |
| ⚙ `uniq_chain(*args)` | ⚪ | générateur : produit tous les éléments dédoublonnés dans l'ordre donné |
| ⚙ `hash_obj(obj) -> int` | ⚪ | hachage pour conteneurs mutables (dict/set/list) |

#### Exemple : arêtes fermées de `adjacent_pairs` et trois petites fonctions mathématiques

À gauche, quatre points voient leurs arêtes tracées une à une avec `adjacent_pairs` — notez que la quatrième arête va automatiquement du dernier point **vers le premier**, fermant le quadrilatère ; à droite, trois lignes donnent les valeurs effectives de `choose(5, 2)` (composé comme `\binom{5}{2} = 10`), `clip(3.7, 0, 1)` et `sigmoid(0)`. L'en-tête, les trois lignes mathématiques et la note du bas sont tous composés avec `MathTex` (voie Typst) avec des flèches `\to` au lieu de l'ASCII brut `->`.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   #titre de la page
        win.play(Write(title), run_time=1.0)   #écrit le titre

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   #quatre points à gauche (un quadrilatère irrégulier)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   #titre de la figure de gauche
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #quatre sommets
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   #le titre et les sommets se placent d'abord
        edges = [Line(a, b, color=BLUE, stroke_width=4)   #paires adjacentes : (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   #la dernière paire (4,1) est ajoutée automatiquement, fermant le quadrilatère
        for e in edges:
            win.play(Create(e), run_time=0.8)   #dessine les quatre arêtes une à une (la quatrième revient au départ)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   #trois lignes de valeurs à droite
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   #les trois lignes de valeurs apparaissent en fondu
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   #la note du bas apparaît en fondu
        win.play(Wait(1.6))   #attendre 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

« Ce que fait ce code » : quatre points rouges fournis dans l'ordre à `adjacent_pairs` produisent les quatre paires `(1,2)(2,3)(3,4)(4,1)`. Les quatre arêtes bleues sont dessinées une à une et la dernière **ferme** naturellement la forme — c'est tout l'intérêt des « paires adjacentes circulaires » (tracer le contour d'un polygone quelconque en une seule ligne).

Les trois lignes de droite sont les valeurs effectives de trois petites fonctions mathématiques : binomiale `C(5,2)=10`, bornage `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

La ligne du bas explique que la fonction de dédoublonnage « conserve la dernière occurrence » — le dernier `2` est à la fin, il vient donc après `3`.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> Remarque :
>
> - `adjacent_pairs` renvoie un **itérateur zip**, pas une liste (enveloppez-le dans `list(...)` pour le réitérer ou prendre sa `len`).
> - `remove_list_redundancies` garde la **dernière** occurrence, donc `[1,2,1,3,2]` donne `[1,3,2]`, pas `[1,2,3]` — pour l'ordre de première occurrence, utilisez `dict.fromkeys` vous-même.

## `simple_functions` — petits utilitaires mathématiques (`utils/simple_functions.py`)

| Signature | Fréquence | Signification |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | logistique `1/(1+e^-x)` ; utilisé par le `length_func` par défaut de `ArrowVectorField` pour la saturation ; le côté droit de l'exemple 2 présente déjà `sigmoid(0) = 0.500` |
| `clip(a, min_a, max_a)` | 🟡 | borne `a` dans `[min_a, max_a]` ; fonctionne avec tout objet comparable ; l'exemple 2 présente `clip(3.7, 0, 1) = 1.0` |
| `choose(n, k) -> int` | ⚪ | coefficient binomial `C(n,k)` (avec `lru_cache`) ; l'exemple 2 présente `choose(5, 2) = 10` |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | bissection numérique : trouve `x` dans l'intervalle tel que `function(x) == target`, ou `None` si introuvable |

Non illustrés : `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — les trois premiers groupes sont des fonctions de données pures avec des entrées et sorties de type liste/tuple/nombre, l'écran ne peut donc que reformuler leurs résultats sous forme de texte (l'exemple 2 donne déjà des représentants des mêmes familles).

`clockwise_path` / `counterclockwise_path` sont identiques au bit près à `path_along_arc(±π)` dans l'exemple 1, et `straight_path` correspond au comportement par défaut de la voie du milieu dans l'exemple 1.

---

Voir aussi : [Utilitaires de vecteurs et de géométrie](04-Utilitaires-de-vecteurs-et-de-géométrie-1-space_ops.md) | [Directions et constantes](03-Directions-et-constantes-mathématiques.md)