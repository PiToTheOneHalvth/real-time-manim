# Édition de graphes et transformations de disposition

`GenericGraph` propose l'accès par index ainsi qu'un ensemble de méthodes d'ajout/suppression/disposition compatibles avec `.animate`, toutes utilisables via `win.play(g.animate.xxx(...))` pour une animation fluide. RTM n'a pas de moteur de rendu dédié aux graphes ; il passe par le rendu vectoriel générique de repli. Lors des tests, l'indexation des sommets et des arêtes, l'ajout de sommets/arêtes, la suppression de sommets/arêtes et le changement répété de disposition fonctionnent tous (voir les exemples ci-dessous).

## g[k] — indexer un sommet/une arête

### GenericGraph.__getitem__ (rendu vectoriel générique de repli RTM)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[nom du sommet]` récupère le mobject du sommet et `g[(u, v)]` récupère le mobject de l'arête ; c'est la façon la plus courante d'y accéder (associée à `.animate` pour animer un seul sommet ou une seule arête) ; une clé inconnue lève `ValueError`.

| Paramètre | Type | Description |
| --- | --- | --- |
| `k` | `Hashable` | nom du sommet ; récupère le mobject du sommet |
| `k` | `tuple[Hashable, Hashable]` | tuple d'arête `(u, v)` ; récupère le mobject de l'arête |

#### Exemple : getitem récupère un sommet et une arête

Quatre sommets sur un anneau : d'abord `g[2].animate.shift(...)` déplace le sommet 2 (ses arêtes suivent automatiquement), puis `g[(1, 2)].animate.set_stroke(...)` épaissit l'arête (1,2) et la colore en orange.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # étiquette de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4]}
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # quatre sommets sur un anneau
            layout="circular", layout_scale=1.9,             # disposition circulaire
            labels=labels,                                   # numeric vertex labels
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g[2].animate.shift(UP * 0.6 + LEFT), run_time=1.5)   #param "k": move vertex 2; its edges follow
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=1.0)   #param "k": thicken and recolour edge (1,2)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il dessine d'abord le graphe en anneau à quatre sommets trait par trait (petites étiquettes numériques noires, tout le graphe décalé vers le bas de 0,65 pour laisser de la place en haut), puis déplace le sommet 2 d'un court pas vers le haut-gauche (`UP * 0.6 + LEFT`) — les quatre arêtes, chacune portant un updater, suivent automatiquement leurs extrémités tandis que le sommet 2 reste sous l'en-tête.

Ensuite, il épaissit l'arête `(1, 2)` à une largeur de 8 et la colore en orange, montrant que les arêtes peuvent être indexées précisément et animées individuellement.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> Remarque : l'indexation renvoie **le mobject lui-même** (pas une copie), donc tout `.animate` que vous lui appliquez agit directement sur le graphe ; pour le restaurer après une modification, il faut le remettre en état vous-même avec `set_stroke`.

## add_vertices / add_edges — ajouter des sommets et des arêtes

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` fait « pousser » en douceur de nouveaux sommets (`positions=None` les place au centre du graphe, et **en pratique vous voudrez presque toujours fournir `positions`**) ; tout nouveau sommet apparaissant dans `add_edges` est créé automatiquement. Les deux **renvoient** un `Group` des sommets et arêtes ajoutés.

### Paramètres d'ajout/suppression

| Méthode | Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | requis | noms des nouveaux sommets |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}` ; par défaut le centre du graphe |
| add_vertices | labels | `bool \| dict` | `False` | identique au paramètre du constructeur |
| add_vertices | label_fill_color | `str` | `BLACK` | couleur de l'étiquette |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | classe du sommet |
| add_vertices | vertex_config | `dict \| None` | `None` | paramètres du sommet (fusionnés avec les valeurs par défaut du graphe) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | mobjects fournis directement pour les sommets |
| add_edges | *edges | `tuple` | requis | arêtes `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | classe de l'arête |
| add_edges | edge_config | `dict \| None` | `None` | paramètres communs aux arêtes, ou `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | transmis à `add_vertices` (`positions`, `labels`, `vertex_config`, …) |

#### Exemple : add — ajouter des sommets et des arêtes

Le graphe en anneau à trois sommets et deux arêtes fait d'abord pousser une arête reliée au nouveau sommet 4, puis ajoute un sommet isolé 5, et enfin relie 4 et 5.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes dynamiques du graphe rejouent les animations en interne : reliez "self.play" à win.play au préalable
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # étiquette de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # commence avec trois sommets et deux arêtes
            layout="circular", layout_scale=2.0,   # disposition circulaire
            labels=True, label_fill_color=BLACK,   # étiquettes numériques des sommets
        )
        win.play(Create(g), run_time=1.2)   # dessine le graphe initial trait par trait
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # paramètres "*edges" / "positions"
                                     labels=True), run_time=1.5)   # la nouvelle arête pousse en même temps que le nouveau sommet 4
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # paramètre "*vertices"
                                         labels=True), run_time=1.2)   # ajoute uniquement un sommet isolé 5
        win.play(g.animate.add_edges((4, 5)), run_time=1.0)   # relie ensuite les deux nouveaux sommets 4 et 5
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code :

- `add_edges((1, 4), positions=..., labels=True)` mentionne le sommet 4, qui n'est pas encore dans le graphe ; la couche amont le crée conformément à `positions`, de sorte que l'arête et le sommet apparaissent ensemble en douceur.
- `add_vertices(5, ...)` ajoute un unique sommet isolé étiqueté.
- Enfin, `add_edges((4, 5))` relie les deux nouveaux sommets (sans `positions`, un nouveau sommet atterrirait au centre du graphe, mais ici les deux sommets existent déjà, donc cela se contente de tracer le segment).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> Remarque :
>
> - Tous les `**kwargs` de `add_edges` sont transmis à `add_vertices` — écrire `positions`, `labels`, `label_fill_color` à l'intérieur de `add_edges(...)` fonctionne donc tout aussi bien.
> - **Mesuré le 2026-10-17** : les méthodes dynamiques du graphe (add/remove/change_layout) sous `.animate` passent par `override_animate`, qui renvoie un `AnimationGroup`/`Uncreate`/`_MethodAnimation`, joué **directement par `win.play`**, et **n'appellent pas** `self.play` — le `self.play = win.play` de la première ligne de l'exemple est un câblage de précaution (ce qu'il faut vraiment câbler, c'est une méthode de scène comme `move_camera`).

## remove_vertices / remove_edges — supprimer des sommets et des arêtes

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

Supprimer un sommet supprime aussi toutes les arêtes qui y sont reliées ; supprimer une arête conserve les sommets. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` produisent des animations `Uncreate` et **renvoient** un `Group` des mobjects supprimés.

| Méthode | Paramètre | Type | Description |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | sommets à supprimer ; les arêtes incidentes sont supprimées aussi |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | arêtes à supprimer ; les deux sommets extrémités sont conservés |

#### Exemple : remove — supprimer des arêtes et des sommets

Quatre sommets sur un anneau plus une corde `(1, 3)` : d'abord `remove_edges((1, 3))` supprime uniquement la corde (elle disparaît en fondu d'un bloc), puis `remove_vertices(4)` supprime le sommet 4 (ses deux arêtes disparaissent avec lui).

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes dynamiques du graphe rejouent les animations en interne : reliez "self.play" à win.play au préalable
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # étiquette de signature
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # quatre sommets sur un anneau plus une corde
            layout="circular", layout_scale=2.2,   # disposition circulaire
            labels=True, label_fill_color=BLACK,   # étiquettes numériques des sommets
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g.animate.remove_edges((1, 3)), run_time=1.0)   #param "*edges": remove edges, keep vertices
        win.play(g.animate.remove_vertices(4), run_time=1.0)   #param "*vertices": remove vertices and their edges
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le graphe à cinq arêtes perd d'abord la corde croisée `(1, 3)`, laissant les quatre sommets intacts ; puis il supprime le sommet 4, et les arêtes `(3, 4)` et `(4, 1)` qui y sont reliées disparaissent aussi en fondu — ce qui illustre la différence entre « supprimer un sommet se répercute sur ses arêtes » et « supprimer une arête laisse les sommets tranquilles ».

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> Remarque : après une suppression, **la disposition n'est pas recalculée automatiquement** — les sommets restants demeurent où ils sont ; appelez à nouveau `change_layout` pour les réespacer.

## change_layout — nouvelle disposition

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

Applique un `move_to` à chaque sommet vers sa nouvelle position selon la nouvelle disposition ; le plus souvent associé à `.animate` comme transition de « transformation de disposition » ; **renvoie** `self` (chaînable).

### Paramètres

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| layout | identique au constructeur | `"spring"` | nouvelle disposition |
| layout_scale | `float \| tuple` | `2` | nouvelle échelle |
| layout_config | `dict \| None` | `None` | paramètres de l'algorithme de disposition |
| partitions | `list[list] \| None` | `None` | fusionné dans `layout_config["partitions"]` |
| root_vertex | `Hashable \| None` | `None` | fusionné dans `layout_config["root_vertex"]` |

#### Exemple : change_layout transforme la disposition de façon répétée

Un graphe en anneau à cinq sommets enchaîne deux transformations de disposition : une répartition force-directed `"spring"` (graine 7 fixée, centrée sur `[0, -0.85]`), puis un dictionnaire de coordonnées écrit à la main `{1: [-3.2, -0.85, 0], ...}` les alignant horizontalement. De petites étiquettes noires et le décalage vertical `-0.85` dans les dispositions initiale, spring et manuelle gardent tout à l'écart des deux lignes d'en-tête.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # les méthodes dynamiques du graphe rejouent les animations en interne : reliez "self.play" à win.play au préalable
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # étiquette de signature sur deux lignes
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # l'étiquette apparaît en fondu depuis le bas
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # cinq sommets sur un anneau
            layout="circular", layout_scale=2.2,   # disposition circulaire initiale
            layout_config={"center": [0, -0.85]},   # move the layout centre down, clear of the two header lines
            labels=labels,                         # numeric vertex labels
        )
        win.play(Create(g), run_time=1.2)   # dessine tout le graphe trait par trait
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7, "center": [0, -0.85]}),   # parameter "layout"
                 run_time=1.7)   # chaque sommet se déplace vers la nouvelle disposition, les arêtes suivent
        win.play(g.animate.change_layout(
            {1: [-3.2, -0.85, 0], 2: [-1.6, -0.85, 0], 3: [0, -0.85, 0],   # a hand-written coordinate dict is a valid layout too
             4: [1.6, -0.85, 0], 5: [3.2, -0.85, 0]}), run_time=1.7)   # this time line up the five vertices horizontally
        win.play(Wait(1.6))   # attend 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : le graphe en anneau à cinq sommets se transforme d'abord en la disposition force-directed `spring` amorcée par une graine — les sommets se translatent vers leurs nouvelles positions et les updaters d'arêtes maintiennent chaque segment attaché à ses extrémités.

Puis il se transforme en dictionnaire de coordonnées écrit à la main, étirant les cinq points en une ligne horizontale, montrant que `layout` accepte à la fois des noms d'algorithmes et des coordonnées prêtes à l'emploi.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> Remarque :
>
> - `change_layout` accepte exactement les mêmes règles `layout`/`layout_config` que le constructeur — `"spring"`/`"random"` nécessitent une `seed` fixée, les dispositions déterministes comme `"circular"` lèvent un `TypeError` si vous passez `seed` ; et les clés d'un dictionnaire de coordonnées écrit à la main doivent **couvrir tous les sommets du graphe**.
> - Pour que les coordonnées des deux moteurs coïncident image par image, aucune graine de disposition aléatoire ne doit être omise.

## Autres détails de théorie des graphes

| Élément | Description |
| --- | --- |
| `Graph.update_edges(graph)` | le corps de l'updater : réinitialise les extrémités de chaque arête sur les positions courantes de ses deux sommets ; attaché automatiquement par `add_updater`, **ne pas appeler manuellement** |
| `Graph.vertices` / `.edges` / `._layout` | attributs publics : dictionnaire des sommets, dictionnaire des arêtes `{(u,v): mobject}`, coordonnées de la disposition courante |
| repositionnement manuel d'un sommet | `g[v].move_to(...)` le déplace directement et les arêtes suivent ; mais `_layout` n'est pas synchronisé (seul `change_layout` le recalcule entièrement) |
| `LayoutFunction` (Protocol) | une fonction de disposition personnalisée doit être pure `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` et ne doit pas modifier le graphe passé |
| méthodes dynamiques de graphe et RTM | les versions `.animate` de `add_vertices`/`remove_vertices`/`change_layout` sont construites par `_AnimationBuilder` et jouées **directement par `win.play`** ; il a été mesuré qu'elles **ne rappellent pas** `self.play` ; le `self.play = win.play` de la première ligne de l'exemple est un câblage de précaution (seules les méthodes de scène comme `move_camera` en ont vraiment besoin — voir la première ligne des exemples add/remove) |

---

Voir aussi : [Graph et DiGraph](01-Théorie-des-graphes-Graph-et-DiGraph.md) · [Champs de vecteurs et lignes de courant](02-Champs-de-vecteurs-ArrowVectorField-et-VectorField.md) · [StreamLines](02b-StreamLines.md)