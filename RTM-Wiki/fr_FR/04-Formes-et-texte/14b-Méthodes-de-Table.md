# Méthodes de Table

Les quatre méthodes d’instance de [Tableaux](14-Tableaux.md) : ajouter un bloc de surlignage à une cellule, extraire une cellule, récupérer un bloc d’arrière-plan « déjà surligné » et l’animation d’entrée arrangée propre à la table. Un exemple par méthode.

> **La position `pos` est `(row, column)`, indexée à partir de 1** : `(1, 1)` est la cellule en haut à gauche — contrairement à l’indexation Python (qui commence à 0), les quatre méthodes utilisent ce même système de coordonnées.

## Paramètres

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la position de la cellule `(row, column)`, indexée à partir de 1 ; l’exemple en ajoute un en `(1, 2)` et un en `(2, 1)` |
| `color` | `ManimColor` | `YELLOW` | couleur du bloc de surlignage ; l’exemple utilise `YELLOW` / `BLUE` |
| `**kwargs` | `Any` | — | transmis au bloc d’arrière-plan (`BackgroundRectangle`) ; l’exemple utilise `fill_opacity=0.4` |

Ajoute un **surlignage d’arrière-plan** à la table sur place et renvoie la table elle-même (ce qui permet de l’enchaîner) ; le bloc de surlignage se transforme ensuite avec la table.

#### Exemple : deux cellules, deux couleurs, ajout de `fill_opacity`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos se repère avec (row, column) (indexé à partir de 1), color est la couleur du bloc de surlignage ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # les paramètres "pos / color"
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs est transmis au bloc d’arrière-plan (par ex. fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # le paramètre "**kwargs"
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : get_cell / get_highlighted_cell —— extraire une cellule =====
```

Ce que fait ce code : il place d’abord une table 2×2, puis `add_highlighted_cell((1, 2), color=YELLOW)` surligne la cellule en haut à droite. Ensuite, `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` surligne la cellule en bas à gauche et la rend semi-transparente — `**kwargs` arrive directement sur le bloc d’arrière-plan.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> Remarque : le bloc de surlignage est un **sous-objet de la table**, donc un `scale`/`shift`/`set_row_colors` ultérieur sur la table le déplace avec elle ; l’appeler de façon répétée sur la même cellule empile un nouveau bloc d’arrière-plan (il ne remplace pas l’ancien).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la position de la cellule `(row, column)`, indexée à partir de 1 ; l’exemple utilise `(1, 2)` |
| `**kwargs` | `Any` | — | transmis au `Polygon` renvoyé (par ex. `color=`, `fill_opacity=`) |

Renvoie le **polygone** de la cellule (`Polygon`), que l’on peut colorer ou animer indépendamment — pratique pour « surligner uniquement le contour/remplissage de cette cellule ».

#### Exemple : extraire une cellule et la colorer indépendamment

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell : récupérer le polygone de la cellule et modifier son style indépendamment ——
        cell = t.get_cell((1, 2))   # le paramètre "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell : récupérer directement le bloc d’arrière-plan « déjà surligné » ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # les paramètres "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : create —— l’animation d’entrée arrangée de la table ========
```

Ce que fait ce code : il construit une table 2×2, `cell = t.get_cell((1, 2))` extrait le polygone de la cellule en haut à droite, et `cell.animate.set_fill(RED, 0.45)` peint uniquement cette cellule en rouge. Ensuite, `get_highlighted_cell((2, 2), TEAL)` récupère directement le bloc d’arrière-plan de la cellule en bas à droite et le fait apparaître en fondu.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Remarque : `get_cell` renvoie le **polygone de la cellule** (avec un contour visible), ce qui n’est pas la même chose que le **rectangle d’arrière-plan** de `get_highlighted_cell` ; pour « une cellule avec une couleur d’arrière-plan », ce dernier est plus simple (il gère pour vous les `buff`/`fill_opacity` de `BackgroundRectangle`).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | la position de la cellule `(row, column)`, indexée à partir de 1 ; l’exemple utilise `(2, 2)` |
| `color` | `ManimColor` | `YELLOW` | couleur du bloc d’arrière-plan ; l’exemple utilise `TEAL` |
| `**kwargs` | `Any` | — | transmis à `BackgroundRectangle` (par ex. `fill_opacity=`, `buff=`) |

Renvoie un objet **rectangle d’arrière-plan** (il ne s’ajoute pas lui-même à la table ; faites-le avec `FadeIn`/`add`), pratique lorsque vous voulez d’abord le récupérer et décider quand l’afficher.

#### Exemple : récupérer le bloc d’arrière-plan et le faire apparaître en fondu

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell : récupérer le polygone de la cellule et modifier son style indépendamment ——
        cell = t.get_cell((1, 2))   # le paramètre "pos"
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell : récupérer directement le bloc d’arrière-plan « déjà surligné » ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # les paramètres "pos / color"
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : create —— l’animation d’entrée arrangée de la table ========
```

Ce que fait ce code : la seconde moitié de la même scène que l’entrée précédente — `hl = t.get_highlighted_cell((2, 2), color=TEAL)` récupère le bloc d’arrière-plan de la cellule en bas à droite, puis `win.play(FadeIn(hl))` le fait apparaître. Comme ce qu’il renvoie est un mobject ordinaire, vous pouvez aussi d’abord faire `hl.set_opacity(0)` et l’animer ensuite.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> Remarque : l’objet renvoyé n’est **pas** ajouté automatiquement à la table — pour que le surlignage se transforme avec la table, faites `t.add(hl)` ; pour l’afficher seulement temporairement, utilisez directement `FadeIn`.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | le taux de décalage entre les groupes (lignes / étiquettes / cellules) ; le `0.15` de l’exemple les fait apparaître presque simultanément |
| `line_animation` | `class` | `Create` | l’animation d’entrée des lignes de la grille ; l’exemple la remplace par `Write` |
| `label_animation` | `class` | `Write` | l’animation d’entrée des étiquettes de ligne et de colonne |
| `element_animation` | `class` | `Create` | l’animation d’entrée du contenu des cellules |
| `entry_animation` | `class` | `FadeIn` | l’animation pour les entrées de cellules entières |
| `**kwargs` | `Any` | — | transmis au `AnimationGroup` interne (par ex. `run_time=`) |

Renvoie un **`AnimationGroup`** à passer directement à `win.play(...)` — il donne davantage une impression de superposition « d’abord les lignes, puis l’écriture » que `Create(table)`.

#### Exemple : le `create()` par défaut et `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— create() par défaut : lignes Create, étiquettes Write, éléments Create, entrées FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation peuvent être remplacés ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # les paramètres "lag_ratio / line_animation"
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la première table est simplement `win.play(t1.create())`, montrant l’ordre par défaut « lignes → étiquettes → cellules ». La seconde table passe à `t2.create(lag_ratio=0.15, line_animation=Write)` — avec un `lag_ratio` réduit, les groupes démarrent presque en même temps, et les lignes prennent le rendu écrit de `Write` ; le contraste entre les deux est très net.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> Remarque : `create()` renvoie un **groupe d’animations**, pas la table elle-même — l’objet table doit toujours être construit d’abord (ne faites pas `add` de la table à la scène avant `win.play`, sinon elle apparaîtra deux fois).

---

Voir aussi : [Tableaux](14-Tableaux.md) · [Matrices](13-Matrices.md) · [Texte](08-Texte.md)