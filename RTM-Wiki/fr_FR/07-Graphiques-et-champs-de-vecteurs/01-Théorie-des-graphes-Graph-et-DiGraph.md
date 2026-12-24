# Théorie des graphes : Graph et DiGraph

`Graph` (non orienté) et `DiGraph` (orienté) sont tous deux des objets graphe « sommets + arêtes » : en interne, networkx stocke la topologie, et chaque arête porte son propre updater afin de suivre ses sommets — ce qui signifie que vous pouvez continuer à déplacer les sommets après le dessin. RTM n'a pas de moteur de rendu dédié aux graphes ; il passe par le rendu générique de secours par vecteurs. Lors des tests, le dessin trait par trait de `Create`, les étiquettes, les pointes de flèche et l'animation de disposition fonctionnent tous (voir les exemples ci-dessous).

## Graph — non orienté

### classe Graph (rendu générique de secours par vecteurs RTM)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Les sommets peuvent être n'importe quel objet hachable et les arêtes sont des tuples `(u, v)` (l'ordre n'a pas d'importance dans un graphe non orienté) ; chaque arête porte un updater, donc les arêtes suivent automatiquement lorsque les sommets se déplacent.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | requis | liste des noms de sommets ; **peut contenir** n'importe quelle valeur hachable (nombres, chaînes, tout convient) ; un nom de sommet dupliqué lève `ValueError` |
| `edges` | `Sequence[tuple]` | requis | liste d'arêtes, chaque élément `(u, v)` ; l'ordre est sans importance |
| `labels` | `bool \| dict` | `False` | les étiquettes `True` utilisent `MathTex(vertex name)` (**nécessite LaTeX/Typst**) ; vous pouvez aussi passer `{vertex: label_mobject}`, qui **doit couvrir chaque sommet** — s'il en manque un, `LabeledDot` plante sur l'étiquette manquante (comportement amont) |
| `label_fill_color` | `str` | `BLACK` | couleur des étiquettes, uniquement lorsque `labels=True` ; avec les sommets `Dot` blancs par défaut, `BLACK` reste le plus lisible |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | nom de disposition / dict de coordonnées écrit à la main / fonction de disposition personnalisée ; voir l'aide-mémoire ci-dessous |
| `layout_scale` | `float \| tuple` | `2` | les coordonnées de la disposition automatique tombent dans `[-scale, scale]` ; la forme tuple `(sx, sy)` met à l'échelle par axe |
| `layout_config` | `dict \| None` | `None` | arguments nommés transmis à l'algorithme de disposition ; **les clés doivent être acceptées par cette fonction de disposition** (`{"seed": ...}` n'est consommé que par les dispositions aléatoires comme `spring`/`random` ; le passer à `circular`/`kamada_kawai` lève `TypeError`) |
| `vertex_type` | `type[Mobject]` | `Dot` | classe mobject des sommets ; automatiquement remplacée par `LabeledDot` lorsque des étiquettes sont présentes |
| `vertex_config` | `dict \| None` | `None` | double usage : un dict de **paramètres communs** (par ex. `{"radius": 0.16, "color": YELLOW}`), ou une surcharge par sommet `{vertex: kwargs}` ; les deux peuvent être mélangés (les clés qui sont des noms de sommets agissent comme des surcharges par sommet) |
| `vertex_mobjects` | `dict \| None` | `None` | spécifie directement quel mobject existant chaque sommet utilise (priorité maximale) |
| `edge_type` | `type[Mobject]` | `Line` | classe d'arête ; **doit être une sous-classe de `Line`** (sinon l'updater casse) ; `DoubleArrow` fonctionne d'après les tests, `CurvedArrow` n'est pas une sous-classe de `Line` et lève `TypeError` |
| `partitions` | `Sequence[Sequence] \| None` | `None` | sommets des colonnes pour `layout="partite"` ; les sommets non listés dans une colonne obtiennent leur propre colonne à l'extrême droite |
| `root_vertex` | `Hashable \| None` | `None` | sommet racine pour `layout="tree"` |
| `edge_config` | `dict \| None` | `None` | même double usage que `vertex_config` : paramètres communs d'arêtes / surcharge par arête `{(u,v): kwargs}` (les deux orientations de la clé sont acceptées sur un graphe non orienté) |

**Retourne** : une instance de `Graph` (un `VMobject`, directement utilisable avec `Create`/`add`).

#### Exemple : personnaliser vertex_config / edge_config par élément

`vertex_config` / `edge_config` sont tous deux des dicts à double usage de « paramètres communs + surcharges par élément » : les clés communes s'appliquent à chaque sommet/arête, tandis que les entrées ayant pour clé un nom de sommet ou un tuple d'arête `(u, v)` ne surchargent que celui-ci.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # résumé des paramètres en deux lignes
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu par le bas
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # cinq sommets
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # six arêtes
            layout="circular", layout_scale=2.4,               # disposition circulaire, légèrement agrandie
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # style commun des sommets
                           3: {"color": RED, "radius": 0.26}}, # sommet 3 surchargé individuellement
            edge_config={"stroke_width": 5, "color": BLUE,     # style commun des arêtes
                         (1, 3): {"stroke_width": 10,          # cette arête surchargée individuellement
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il construit un graphe en anneau à cinq sommets et six arêtes — chaque sommet est un point jaune de rayon 0.16 (le sommet 3 est surchargé en un point rouge plus grand), chaque arête est une ligne bleue de largeur 5 (l'arête `(1, 3)` est surchargée en une ligne orange de largeur 10). `labels` reçoit `{vertex: MathTex(..., font_size=20)}` pour de petites étiquettes numériques noires personnalisées, afin que les chiffres tiennent nettement à l'intérieur des sommets au lieu de brouiller leurs bords ; `g.move_to(DOWN * 0.75)` décale tout le graphe vers le bas, à l'écart des deux lignes d'en-tête. `Create` dessine tout le graphe trait par trait.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> Remarque :
>
> - Les entrées de « surcharge par élément » de `vertex_config`/`edge_config` sont des **remplacements complets, pas des fusions** — écrire `{color: RED}` pour un sommet signifie que le `radius` commun ne s'y applique plus.
> - `labels=True` utilise par défaut de grands chiffres `MathTex`, qui peuvent recouvrir les arêtes ou entrer en collision avec les légendes lorsque les sommets sont petits ; passez `labels={vertex: MathTex(..., font_size=20)}` comme dans l'exemple pour de petites étiquettes, gardez un texte noir sur des points clairs, et ne réglez pas la couleur de l'étiquette sur celle des sommets.

### layout — dispositions (aide-mémoire des 12 valeurs)

`layout` décide de la façon dont les sommets sont placés ; la plupart des valeurs sont l'algorithme de disposition homonyme de networkx, et `layout_config` transmet les arguments nommés de cet algorithme.

| valeur de `layout` | forme | `layout_config` typique | testé |
| --- | --- | --- | --- |
| `"spring"` (par défaut) | Fruchterman-Reingold force-directed, répartition équilibrée | `{"k":..., "seed":...}` (accepte `seed`) | testé dans un exemple |
| `"circular"` | sommets placés régulièrement sur un cercle | - (n'accepte pas `seed`) | testé dans un exemple |
| `"partite"` | découpage en colonnes verticales selon `partitions` (courant pour les couches de réseaux de neurones) | nécessite le `partitions` du constructeur | testé dans un exemple |
| `"kamada_kawai"` | préserve autant que possible les distances données du graphe | `{"dist": {u:{v:d}}}` | construction testée OK, pas de clip séparé |
| `"planar"` | disposition planaire, croisements d'arêtes minimaux (lève une erreur sur les graphes non planaires) | - | idem ci-dessus |
| `"random"` | dispersion aléatoire | `{"seed": 0}` (accepte `seed`) | idem ci-dessus |
| `"shell"` | couches concentriques | `{"nlist": [[...], [...]]}` | idem ci-dessus |
| `"spectral"` | projection par vecteurs propres du laplacien du graphe | - | idem ci-dessus |
| `"spiral"` | spirale | - | idem ci-dessus |
| `"tree"` | arbre en couches | nécessite `root_vertex`, optionnel `{"vertex_spacing", "orientation": "down"}` | idem ci-dessus |
| `{vertex: [x,y,z]}` | dict de coordonnées écrit à la main | - | idem ci-dessus |
| `callable` | fonction de disposition personnalisée, signature `(nx_graph, scale=2, **kwargs) -> dict` | transmettez des paramètres personnalisés via `layout_config` | idem ci-dessus |

#### Exemple : comparaison de trois dispositions

Le même graphe en changeant uniquement `layout` : `"circular"` un anneau, `"spring"` force-directed (avec `layout_config={"seed": 7}` fixant le résultat aléatoire pour que les deux moteurs concordent image par image), `"partite"` découpé en deux colonnes selon `partitions`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # nom de la disposition : passer à "spring" pour la répartition force-directed, "partite" est montré dans la variante ci-dessous
    PARTITIONS = None     # colonnes pour la disposition "partite" ; laisser None pour les autres dispositions
    CONFIG = {}           # « layout_config » : arguments nommés de l'algorithme de disposition (par ex. la graine aléatoire de spring)

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # nom de la disposition actuelle
        lab.next_to(title, DOWN, buff=0.35)   # placer l'étiquette juste sous le titre
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu par le bas
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # sommets : n'importe quelle valeur hachable
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # arêtes : tuples (u, v)
            layout=self.LAYOUT,                                        # paramètre « layout »
            layout_config=self.CONFIG,                                 # paramètre « layout_config »
            partitions=self.PARTITIONS,                                # paramètre « partitions »
            labels=True,                                               # paramètre « labels »
            label_fill_color=BLACK,                                    # paramètre « label_fill_color »
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le même graphe à six sommets et sept arêtes, dessiné trois fois en changeant uniquement le paramètre `layout` :

- `"circular"` : les sommets sont répartis uniformément sur un cercle (la corde 1→4 traverse le centre).
- `"spring"` : répartition aléatoire force-directed (graine 7 fixée pour la reproductibilité).
- `"partite"` : dispose `[[1,2,3],[4,5,6]]` en colonnes gauche et droite avec des arêtes entre elles.

Les trois séquences sont concaténées en une seule vidéo.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> Remarque : les dispositions aléatoires comme `"spring"` / `"random"` **doivent avoir une `seed` fixée dans `layout_config`**, sinon les coordonnées diffèrent à chaque exécution ; les dispositions déterministes comme `"circular"` / `"kamada_kawai"` n'acceptent pas `seed`, et le passer lève `TypeError`.

## DiGraph — orienté

### classe DiGraph (rendu générique de secours par vecteurs RTM, updater de pointe de flèche fonctionnel)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Graphe orienté : `(u, v)` signifie une flèche de `u` vers `v`, et les arêtes reçoivent `add_tip()` automatiquement à la construction. Les paramètres du constructeur sont identiques à ceux de `Graph`, avec seulement deux différences : les arêtes portent leurs propres pointes (l'ordre des sommets est significatif) et l'updater d'arête repositionne la pointe à chaque image pour éviter la déformation.

**Retourne** : une instance de `DiGraph`.

La seule particularité de `DiGraph` est `tip_config` dans `edge_config` :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (pointe par défaut) | configuration de la pointe ; les clés incluent `tip_shape` (classe de forme de pointe), `tip_length` (longueur), `tip_width` (largeur) ; définissable au niveau commun, ou écrite dans le dict d'une arête spécifique pour surcharger par arête |

#### Exemple : taille de pointe avec tip_config

Le même graphe orienté rendu deux fois : la pointe par défaut contre une pointe agrandie d'un cran avec `tip_config={"tip_length": 0.3, "tip_width": 0.26}`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # config de pointe : None utilise la taille par défaut, {...} agrandit la pointe d'un cran

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # afficher la config de pointe actuelle
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu par le bas
        d = DiGraph(
            [1, 2, 3, 4],                               # sommets
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # arêtes orientées : u pointe vers v
            layout="circular", layout_scale=2.2,        # disposition circulaire
            labels=True,                                # paramètre « labels »
            label_fill_color=BLACK,                     # paramètre « label_fill_color »
            edge_config={"color": BLUE_E, "stroke_width": 5,   # style commun des arêtes
                         "tip_config": self.TIP or {}},        # paramètre « tip_config »
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : un graphe orienté en anneau à quatre sommets ; ses cinq arêtes orientées (dont `3→4→1` et le croisement `1→3`) sont toutes des lignes bleu foncé de largeur 5, avec les pointes contrôlées par `tip_config`. Deux séquences pour comparaison : la première utilise la pointe par défaut, la seconde agrandit `tip_length`/`tip_width` à 0.3/0.26 afin que les pointes soient nettement plus grosses.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> Remarque :
>
> - L'updater d'arête de DiGraph fait `pop_tips()` puis `add_tip()` à chaque image pour repositionner les pointes — ainsi les pointes ne sont pas déformées lorsque vous déplacez des sommets ou changez la disposition, ce qui explique aussi pourquoi il coûte une couche de plus que Graph.
> - Pour dessiner un « graphe non orienté avec des doubles flèches », utilisez simplement `Graph(..., edge_type=DoubleArrow)` (`CurvedArrow` n'est pas une sous-classe de `Line` et lève `TypeError`).

## from_networkx — construction à partir d'un graphe networkx

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # méthode de classe
```

Transforme un graphe networkx existant directement en `Graph`/`DiGraph` (`Graph.from_networkx` donne un graphe non orienté, `DiGraph.from_networkx` en donne un orienté) ; les `**kwargs` (`layout`, `labels`, `vertex_config`, …) sont exactement les mêmes que ceux du constructeur.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | requis | un objet graphe networkx existant |
| `**kwargs` | — | — | transmis au constructeur `Graph`/`DiGraph` ; les clés acceptées correspondent à la table des paramètres du constructeur |

**Retourne** : déterminé par la classe sur laquelle il est appelé (`Graph.from_networkx` → `Graph`).

#### Exemple : importer un graphe roue avec from_networkx

`nx.wheel_graph(7)` est le graphe roue intégré de networkx (le centre 0 relié à l'anneau extérieur 1–6) ; il est converti directement en graphe manim et réparti avec une disposition spring dotée d'une graine.

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # résumé des paramètres
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu par le bas
        nxg = nx.wheel_graph(7)   # graphe roue networkx : centre 0 plus anneau extérieur 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # le graphe networkx existant
            layout="spring", layout_config={"seed": 5},          # nom de la disposition et graine aléatoire
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # style commun des sommets
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il construit d'abord un graphe roue à 7 sommets et 12 arêtes avec networkx (un point central plus un anneau extérieur de six points), puis le convertit en graphe manim en une étape avec `Graph.from_networkx(...)` : disposition spring (graine 5 fixant le résultat), petits sommets verts, petites étiquettes numériques noires pour 0–6 ; `g.move_to(DOWN * 0.65)` décale tout le graphe vers le bas pour que les chiffres ne serrent ni les sommets voisins ni l'en-tête. `Create` le dessine trait par trait.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> Remarque : `from_networkx` n'est que du sucre syntaxique ; il finit par passer par le constructeur `Graph(...)`/`DiGraph(...)` — chaque piège de la table des paramètres du constructeur (graine de disposition, le dict `labels` devant couvrir tous les sommets, etc.) s'y applique de la même manière.

---

Voir aussi : [Édition et disposition des graphes](01b-Édition-de-graphes-et-transformations-de-disposition.md) · [Champs de vecteurs et lignes de courant](02-Champs-de-vecteurs-ArrowVectorField-et-VectorField.md) · [StreamLines](02b-StreamLines.md)