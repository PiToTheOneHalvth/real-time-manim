# Tableaux

Génère un tableau à lignes à partir d'une liste 2D ; défini dans `mobject/table.py`. Un exemple par classe, et l'exemple `Table` parcourt **tous ses paramètres de constructeur** ; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` étaient auparavant « non filmés séparément » et ont maintenant été ajoutés.

> **La classe de rendu des cellules décide « de ce qui peut être placé »** :
>
> - `Table` utilise par défaut `Paragraph` (texte brut)
> - `MathTable` utilise par défaut `MathTex` (passe par LaTeX)
> - `MobjectTable` utilise par défaut la fonction identité (place directement des objets prêts à l'emploi)
> - `IntegerTable`/`DecimalTable` utilisent par défaut `Integer`/`DecimalNumber` (**nombres**)
>
> Si le type d'un élément ne correspond pas à la classe de rendu, une erreur est levée (un élément numérique passé à `Text`/`MathTex` lève `AttributeError`, le même piège que dans [Matrices](13-Matrices.md)).
>
> **`Table` hérite de `VGroup`** : ainsi toutes les techniques générales de `VGroup` (`arrange`, `scale`, colorier l'ensemble, indexation par indice) fonctionnent ; voir [Méthodes de Table](14b-Méthodes-de-Table.md) pour les trois méthodes propres aux tableaux `get_cell` / `add_highlighted_cell` / `create`.

## Paramètres

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `table` | `list[list]` | requis | contenu 2D (les éléments doivent être acceptables pour `element_to_mobject`) |
| `row_labels` | `list[Mobject] \| None` | `None` | étiquettes de ligne (l'exemple fournit deux `Text`) |
| `col_labels` | `list[Mobject] \| None` | `None` | étiquettes de colonne |
| `top_left_entry` | `Mobject \| None` | `None` | la cellule en haut à gauche ; **utilisable uniquement lorsque les étiquettes de ligne et de colonne sont toutes deux fournies** |
| `v_buff` | `float` | `0.8` | espacement des lignes ; l'exemple utilise `1.6` |
| `h_buff` | `float` | `1.3` | espacement des colonnes ; l'exemple utilise `2.6` |
| `include_outer_lines` | `bool` | `False` | faut-il dessiner les lignes du cadre extérieur ; l'exemple le compare en combinaison avec `include_inner_lines` |
| `include_inner_lines` | `bool` | `True` | faut-il dessiner les lignes de la grille intérieure |
| `add_background_rectangles_to_entries` | `bool` | `False` | ajouter un arrière-plan à **chaque cellule** |
| `entries_background_color` | `ManimColor` | `BLACK` | couleur d'arrière-plan par cellule ; l'exemple utilise `TEAL` |
| `include_background_rectangle` | `bool` | `False` | ajouter un arrière-plan pour **tout le tableau** |
| `background_rectangle_color` | `ManimColor` | `BLACK` | couleur d'arrière-plan de tout le tableau ; l'exemple utilise `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | classe de rendu des cellules ; l'exemple la remplace par `Text` |
| `element_to_mobject_config` | `dict` | `{}` | la configuration transmise à la classe de rendu (par ex. `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | configuration d'arrangement de la grille ; l'exemple utilise `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | style des lignes ; l'exemple utilise `{"stroke_width": 4, "color": YELLOW}` |

Méthodes : `get_rows()` / `get_columns()` / `get_entries()` (renvoient les sous-structures), `get_horizontal_lines()` / `get_vertical_lines()` (renvoient les objets ligne), `set_row_colors(*colors)` / `set_column_colors(*colors)` (colorent par ligne/colonne), `add_background_to_entries(color)` (ajoute un arrière-plan à chaque cellule après coup).

#### Exemple : parcours des 15 paramètres du constructeur + six méthodes

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        stage = VGroup()   # tableau + légende de la section courante : faire d'abord disparaître la section précédente pour éviter tout chevauchement
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— par défaut : seules les lignes de la grille intérieure sont tracées, les cellules sont rendues avec Paragraph ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # le paramètre "table"
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines : cadre extérieur et lignes intérieures ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # les paramètres "include_outer_lines / include_inner_lines"
        show(t2, "outer=True inner=False")

        # —— line_config : style des lignes ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # le paramètre "line_config"
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # le paramètre "row_labels"
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # le paramètre "col_labels"
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # le paramètre "top_left_entry"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # les paramètres "v_buff / h_buff"
                   arrange_in_grid_config={"cell_alignment": UP},   # le paramètre "arrange_in_grid_config"
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— deux types d'arrière-plan : arrière-plan par cellule + arrière-plan de tout le tableau ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # les paramètres "add_background_rectangles_to_entries / entries_background_color"
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # les paramètres "include_background_rectangle / background_rectangle_color"
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.7)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— méthodes : lecture des lignes/colonnes/cellules, coloration des lignes et colonnes, cadre et segments intérieurs, ajout d'un arrière-plan après coup ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # les méthodes "get_rows / get_columns / get_entries"
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # les méthodes "get_horizontal_lines / get_vertical_lines"
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=1.0)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.8)
        t7.set_column_colors(RED, BLUE)   # la méthode "set_column_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # la méthode "set_row_colors(*colors)"
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # la méthode "add_background_to_entries(color)"
        win.play(Write(t7), run_time=1.0)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : MathTable —— un tableau de formules =============================
```

« Ce que fait ce code » : il remplace un paramètre ou un groupe de paramètres à la fois, chaque section avec une ligne de légende.

- Par défaut : uniquement les lignes de la grille intérieure, les cellules passent par `Paragraph`.
- `include_outer_lines=True` + `include_inner_lines=False` : seulement le cadre extérieur.
- `line_config` remplacé par des lignes épaisses jaunes.
- `row_labels`/`col_labels`/`top_left_entry` fournis ensemble.
- `v_buff`/`h_buff` écartés, plus `arrange_in_grid_config={"cell_alignment": UP}`.
- « Arrière-plan par cellule `TEAL` » démontré.
- « Arrière-plan de tout le tableau `GREEN` » démontré.
- La dernière section exécute les méthodes : les compteurs issus de `get_rows/get_columns/get_entries` et `get_horizontal_lines/get_vertical_lines` sont affichés comme relevés, puis `set_column_colors`, `set_row_colors` et `add_background_to_entries(TEAL)` successivement.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> Remarque : `top_left_entry` n'est affiché que lorsque **les deux** ensembles d'étiquettes de ligne et de colonne sont fournis (le tableau doit lui laisser de la place dans le coin en haut à gauche) ; `set_row_colors`/`set_column_colors` sont des « couleurs de pinceau par ligne/colonne », et un appel ultérieur écrase la couleur d'un appel précédent sur les mêmes cellules.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | requis | texte des cellules (passe par le mode mathématique LaTeX, donc `r"\frac{a}{b}"` peut être écrit directement) |
| `element_to_mobject` | `class` | `MathTex` | classe de rendu des cellules ; l'exemple la remplace par `Text` (passage à une composition de texte ordinaire) |
| Autres | — | — | exactement les mêmes que `Table` (l'exemple utilise des étiquettes, `line_config`, `v_buff`/`h_buff`, un arrière-plan par cellule) |

#### Exemple : cellules de formule / passage à `Text` / étiquettes + style de ligne + espacement + arrière-plan

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut : les cellules sont rendues avec MathTex (mode mathématique LaTeX) ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True, fill_opacity=0)   # the "table" parameter
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject : passage à Text (pertinent uniquement pour les cellules lisibles comme du texte) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # le paramètre "element_to_mobject"
                        include_outer_lines=True, fill_opacity=0)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=1.3)

        # —— les paramètres restants sont les mêmes que pour Table : étiquettes, lignes, espacement, arrière-plan ——
        self.clear()   # vider la scène : retirer ensemble le tableau et la légende de la section précédente
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : MobjectTable —— des formes dans les cellules =====================
```

« Ce que fait ce code » : trois blocs.

- À gauche, quatre formules sont rendues avec `MathTex` (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), montrant la composition du mode mathématique LaTeX.
- À droite, `element_to_mobject` est remplacé par `Text`, et le même contenu de cellule est composé comme du texte ordinaire.
- En bas, il s'agit d'une configuration complète : étiquettes de ligne et de colonne + `top_left_entry` tous avec `MathTex`, un `line_config` orange épais, `v_buff`/`h_buff` écartés, et un arrière-plan par cellule `BLUE`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> Remarque : les chaînes des cellules de `MathTable` **doivent être du LaTeX valide** (un underscore non échappé, `%`, etc. échoue à la compilation) ; pour insérer du texte ordinaire, utilisez `Text` ou `element_to_mobject=Text`.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | requis | chaque cellule est un Mobject prêt à l'emploi (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | la fonction identité | fonction de conversion d'élément ; l'exemple fournit `lambda m: m.copy().scale(0.5)` pour réduire uniformément |
| Autres | — | — | les mêmes que `Table` (l'exemple utilise `v_buff`/`h_buff`/`line_config`) |

#### Exemple : placement d'objets prêts à l'emploi / réduction avec une fonction de conversion / mélange de formes et de texte

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— element_to_mobject par défaut est la fonction identité : place directement des objets prêts à l'emploi ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # le paramètre "table"
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=1.6)

        # —— element_to_mobject : une conversion uniforme (ici chaque objet est réduit de moitié) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # le paramètre "element_to_mobject"
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=1.6)

        # —— formes + texte mélangés : une cellule un objet, une cellule du texte ——
        self.clear()   # vider la scène : retirer ensemble le tableau et la légende de la section précédente
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : IntegerTable —— un tableau d'entiers ========================
```

« Ce que fait ce code » : trois blocs.

- À gauche, quatre formes sont placées directement (cercle, carré, point, étoile).
- À droite, les éléments sont d'abord agrandis puis passés à `element_to_mobject=lambda m: m.copy().scale(0.5)` ; à l'écran, les deux groupes ont la même taille, ce qui montre que ce paramètre est « la fonction de conversion de l'objet de chaque cellule ».
- En bas, le texte et les formes sont mélangés dans le même tableau, une cellule contient du texte et une autre une forme.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> Remarque : dans la fonction de conversion, appelez `m.copy()` avant de modifier ; modifier directement l'objet passé modifie aussi celui que détient l'appelant. Les lignes du tableau sont des **objets séparés** et ne sont pas mises à l'échelle avec les cellules.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | requis | données entières |
| `element_to_mobject` | `class` | `Integer` | classe de rendu des cellules ; l'exemple la remplace par `DecimalNumber` (les éléments numériques sont acceptés, avec `num_decimal_places=0`) |
| Autres | — | — | les mêmes que `Table` (l'exemple utilise des étiquettes de ligne et de colonne + `color`) |

#### Exemple : par défaut / passage à `DecimalNumber` / avec étiquettes et couleurs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut : les cellules sont rendues avec Integer ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # le paramètre "table"
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject : passage à DecimalNumber (tout élément numérique est accepté) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # les paramètres "element_to_mobject / config"
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=1.5)

        # —— les paramètres restants sont les mêmes que pour Table : étiquettes de ligne et de colonne + couleur ——
        self.clear()   # vider la scène : retirer ensemble le tableau et la légende de la section précédente
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : DecimalTable —— un tableau de décimaux =========================
```

« Ce que fait ce code » : trois blocs.

- À gauche, un tableau d'entiers 2×3 rendu avec `Integer` par défaut.
- À droite, il est remplacé par `DecimalNumber` avec `element_to_mobject_config={"num_decimal_places": 0}`, visuellement identique à la version entière, ce qui prouve que les deux sont équivalentes.
- En bas, des étiquettes de ligne et de colonne sont ajoutées, `v_buff`/`h_buff` sont écartés, et tout le tableau reçoit `color=TEAL`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> Remarque : ne remplacez pas les éléments numériques par `Text`/`MathTex` (ils attendent des chaînes) ; passez plutôt à une autre classe de nombres ; `color` agit à la fois sur les cellules et sur les lignes de la grille.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | requis | données décimales |
| `element_to_mobject` | `class` | `DecimalNumber` | classe de rendu des cellules ; l'exemple la remplace par `Integer` (affichage arrondi) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | configuration des cellules ; l'exemple utilise 3 décimales et `{"font_size": 40}` |
| Autres | — | — | les mêmes que `Table` |

#### Exemple : 1 décimale par défaut / 3 décimales / passage à `Integer`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # le paramètre "table"
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config : 3 décimales ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # le paramètre "element_to_mobject_config"
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject : passage à Integer (tout élément numérique est accepté ; ici il arrondit) ——
        self.clear()   # vider la scène : retirer ensemble le tableau et la légende de la section précédente
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # le paramètre "element_to_mobject"
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=1.5)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

« Ce que fait ce code » : trois blocs.

- À gauche, la valeur par défaut de 1 décimale.
- À droite, `element_to_mobject_config` est remplacé par `{"num_decimal_places": 3}`, et les données conservent davantage de décimales.
- En bas, `element_to_mobject` est remplacé par `Integer` avec `{"font_size": 40}`, de sorte que les cellules sont arrondies — ce qui montre que cette classe de tableau décide seulement « comment les nombres sont rendus par défaut ».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> Remarque : `element_to_mobject_config` est un **remplacement complet** (pas une fusion avec les valeurs par défaut), donc lorsque vous changez le nombre de décimales, il est plus sûr d'y inclure aussi `font_size` (comme le fait l'exemple).

---

Voir aussi : [Méthodes de Table](14b-Méthodes-de-Table.md) · [Matrices](13-Matrices.md) · [Text](08-Texte.md)