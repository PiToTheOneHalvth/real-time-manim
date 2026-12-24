# Matrices

Affiche une liste 2D sous forme de matrice avec crochets (`mobject/matrix.py`) : les crochets sont rendus avec LaTeX et les éléments avec `MathTex` par défaut. Un exemple par fonction, et l'exemple `Matrix` parcourt **tous ses paramètres de constructeur**.

> **`font_size` n'est pas un paramètre de matrice** : `Matrix(..., font_size=40)` lève `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` (`**kwargs` arrive jusqu'à `Mobject.__init__`).
> Pour ajuster la taille de police des éléments, utilisez `element_to_mobject_config={"font_size": …}`.
> Lorsque les éléments sont des **nombres**, ne remplacez pas `element_to_mobject` par `Text`/`MathTex` (ils attendent des chaînes, et `Text(1.2)` lève `AttributeError: 'int' object has no attribute 'find'`) ; utilisez `DecimalNumber`/`Integer` pour les éléments numériques.

## Paramètres

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | requis | données 2D ; les éléments sont fournis sous forme de chaînes (rendus avec `MathTex` par défaut) ou de nombres |
| `v_buff` | `float` | `0.8` | espacement des lignes ; le `1.6` de l'exemple les écarte pour la comparaison |
| `h_buff` | `float` | `1.3` | espacement des colonnes ; l'exemple utilise `2.6` |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | espacement **horizontal** entre les crochets et le contenu ; l'exemple utilise `0.8` |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | espacement **vertical** entre les crochets et le contenu ; l'exemple utilise `0.7` |
| `add_background_rectangles_to_entries` | `bool` | `False` | ajoute un bloc de fond derrière **chaque élément** |
| `include_background_rectangle` | `bool` | `False` | ajoute un fond derrière **toute la matrice** |
| `element_to_mobject` | `class`/`callable` | `MathTex` | classe de rendu des éléments ; lorsque les éléments de la matrice sont des **nombres**, utilisez une classe qui accepte les nombres (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | configuration transmise à la classe de rendu des éléments (par ex. `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | coin d'alignement d'un élément dans sa cellule ; l'exemple compare `UL` au `DR` par défaut |
| `left_bracket` | `str` | `"["` | forme du crochet gauche ; l'exemple le remplace par `"("` et `r"\langle"` |
| `right_bracket` | `str` | `"]"` | forme du crochet droit ; associé à `r"\rangle"` |
| `stretch_brackets` | `bool` | `True` | si les crochets s'étirent avec la hauteur de la matrice ; avec `False`, les crochets d'une matrice haute et étroite ne grandissent plus |
| `bracket_config` | `dict` | `{}` | configuration du style des crochets ; l'exemple utilise `{"color": ORANGE}` |

Méthodes : `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` renvoient les structures correspondantes ; `set_row_colors(*colors)` / `set_column_colors(*colors)` colorent par ligne/colonne ; `add_background_to_entries()` ajoute un fond à chaque cellule ensuite.

#### Exemple : parcours des douze paramètres de constructeur + trois méthodes

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        stage = VGroup()   # matrice + légende de l'étape précédente : effacer avant l'étape suivante pour éviter tout chevauchement
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.7)
            stage = grp

        # —— paramètres par défaut : une matrice d'entiers 2x2 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff : espacement des lignes et des colonnes ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff : espacement entre les crochets et le contenu ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket : changer la forme des crochets ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False : les crochets ne s'étirent plus avec la hauteur (visible sur une matrice haute et étroite) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config : changer la classe de rendu des éléments ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner : changer le coin d'alignement dans la cellule (visible quand les éléments ont des tailles différentes) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config : changer uniquement le style des crochets ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— méthodes : set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.7)   # effacer d'abord la comparaison de l'étape précédente
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=1.0)
        m.set_column_colors(RED, BLUE)   # la méthode "set_column_colors(*colors)"
        win.play(Write(m), run_time=0.8)
        win.play(FadeOut(m), run_time=0.7)
        m2.set_row_colors(GREEN, PURPLE)   # la méthode "set_row_colors(*colors)"
        m2.add_background_to_entries()   # la méthode "add_background_to_entries()"
        win.play(Write(m2), run_time=1.0)   # couleurs de lignes + un bloc de fond par cellule
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.8)   # les méthodes "get_entries / get_rows / get_columns / get_brackets"
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : DecimalMatrix —— une matrice décimale ========================
```

Ce que fait ce code : il reprend la même matrice 2×2 section par section.

- D'abord l'apparence par défaut, puis un à la fois : `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (parenthèses rondes, crochets angulaires), `stretch_brackets`, les deux types de bloc de fond, `element_to_mobject`, `element_alignment_corner` et `bracket_config` ; chaque section a une ligne de légende de paramètre en dessous.
- La dernière section illustre les méthodes : `set_column_colors` colore par colonne, `set_row_colors` colore par ligne, `add_background_to_entries()` ajoute un fond ensuite, puis les longueurs de `get_entries/get_rows/get_columns/get_brackets` sont affichées sur une ligne de mesures.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> Remarque : `**kwargs` arrive jusqu'à `Mobject.__init__`, donc une clé comme `font_size`, qui « semble devoir exister », lève en réalité `TypeError`. Les crochets sont dessinés par LaTeX — `stretch_brackets=False` empêche seulement l'étirement, la forme passe toujours par LaTeX — donc le style des crochets peut aussi être coloré avec `bracket_config`.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | requis | données numériques (nombres flottants) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | classe de rendu des éléments. Vous **pouvez** mettre `DecimalNumber` (la valeur par défaut) ou une autre classe qui accepte les nombres (comme `Integer`) ; ne mettez pas `Text`/`MathTex` — `Text(1.2)` lève `AttributeError` |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | configuration des éléments ; l'exemple fait 1 / 3 / 0 décimales une fois chacune |

#### Exemple : 1 décimale / 3 décimales / 0 décimale + passage au rendu `Integer`

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— par défaut : element_to_mobject=DecimalNumber, num_decimal_places=1 dans la configuration ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)   # 1 décimale par défaut

        # —— element_to_mobject_config : passer à 3 décimales ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # conserver 3 décimales

        # —— element_to_mobject_config : 0 décimale = affichage arrondi ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(LEFT * 2.6 + DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=1.2)   # 0 décimale = affichage arrondi

        # —— element_to_mobject : changer toute la classe (passer au rendu Integer, les éléments deviennent des entiers) ——
        # ne remplacez pas par Text/MathTex : ils attendent des chaînes, alors que les éléments de DecimalMatrix sont des flottants,
        # donc Text(1.2) lève immédiatement AttributeError (mesuré).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(RIGHT * 2.6 + DOWN * 1.8)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=1.2)   # passer au rendu Integer (supprime les décimales)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : IntegerMatrix —— une matrice d'entiers =======================
```

Ce que fait ce code : les quatre matrices décimales diffèrent seulement par `num_decimal_places` dans `element_to_mobject_config` ou par `element_to_mobject` — la rangée du haut montre 1 décimale (la valeur par défaut) et 3 décimales (en gardant plus de décimales), et celle du bas compare côte à côte 0 décimale (affichage arrondi) et `element_to_mobject=Integer` (passage au rendu entier) ; les deux sont visibles en même temps au lieu d'être redessinées au même endroit, ce qui permet de voir directement qu'elles s'affichent identiquement.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> Remarque : `element_to_mobject_config` est un **remplacement complet**, pas une fusion avec les valeurs par défaut, donc lors du changement du nombre de décimales, il est plus sûr d'y écrire aussi `font_size` (ce que fait l'exemple).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | requis | données numériques |
| `element_to_mobject` | `class`/`callable` | `Integer` | classe de rendu des éléments ; l'exemple la remplace par `DecimalNumber` pour composer les éléments en décimaux (`Text`/`MathTex` lèvent une erreur sur des éléments numériques) |
| Autres | — | — | les mêmes que `Matrix` (l'exemple utilise `v_buff` / `h_buff`) |

#### Exemple : défaut / passage à `DecimalNumber` / espacement des lignes et des colonnes

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— par défaut : element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=1.2)

        # —— element_to_mobject : passer au rendu DecimalNumber (éléments composés en décimaux) ——
        # ne remplacez pas par Text/MathTex : ils attendent des chaînes, alors que les éléments de la matrice sont des nombres, donc Text(1)
        # lève AttributeError (mesuré identiquement sur les deux moteurs).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=1.2)

        # —— les paramètres restants sont les mêmes que Matrix : v_buff / h_buff fonctionnent aussi ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : MobjectMatrix —— les éléments sont des Mobjects quelconques =====
```

Ce que fait ce code : à gauche, le rendu par défaut (entiers) et à droite, `element_to_mobject` est remplacé par `DecimalNumber` avec `num_decimal_places=1`, donc les éléments gagnent des points décimaux ; la troisième matrice 2×3 change `v_buff`/`h_buff`, ce qui prouve que les paramètres restants sont entièrement partagés avec `Matrix`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> Remarque : la classe de rendu par défaut de `IntegerMatrix` est `Integer` (le choix le plus naturel pour des éléments entiers) ; pour afficher des décimales, n'utilisez pas `IntegerMatrix`, utilisez directement `DecimalMatrix`.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | requis | chaque cellule est un **Mobject prêt à l'emploi** (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | la fonction identité (`lambda m: m`) | fonction de conversion des éléments ; l'exemple donne `lambda m: m.copy().scale(0.5)` pour tout réduire de moitié |
| Autres | — | — | les mêmes que `Matrix` (l'exemple utilise `v_buff` / `h_buff`) |

#### Exemple : placement d'objets prêts à l'emploi / réduction avec une fonction de conversion

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— le element_to_mobject par défaut est la fonction identité : placer directement des objets prêts à l'emploi ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=1.6)

        # —— element_to_mobject : lui donner une fonction de conversion (ici elle réduit tout de moitié) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # le paramètre "element_to_mobject"
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=1.6)
        win.play(Wait(1.6))   # maintenir pour comparer les deux groupes
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : get_det_text —— un titre de déterminant ======================
```

Ce que fait ce code : le groupe du haut place directement quatre objets prêts à l'emploi comme éléments de matrice, en ne passant que l'espacement. Les éléments du groupe du bas sont d'abord agrandis, puis passés à `element_to_mobject=lambda m: m.copy().scale(0.5)` ; à l'écran, les deux groupes ont la même taille — ce qui montre que ce paramètre est « la fonction de conversion de l'objet de chaque cellule », et peut servir à mettre à l'échelle, recolorer ou copier uniformément.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> Remarque : dans la fonction de conversion, appelez `m.copy()` avant de modifier ; modifier directement l'objet passé modifie aussi celui que détient l'appelant.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | requis | un objet matrice déjà construit (utilisé pour lire le signe et la taille) |
| `determinant` | `int \| str \| None` | `None` | la valeur du déterminant ; avec `None`, écrit seulement `det(...)`, et si fourni, écrit `det(A) = value` |
| `background_rect` | `bool` | `False` | s'il faut ajouter un rectangle de fond à ce texte |
| `initial_scale_factor` | `float` | `2` | échelle initiale (l'exemple compare 1.0 / 1.4) |

#### Exemple : det seul / avec une valeur / fond et agrandi

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=1.0)   # placer d'abord la matrice

        # —— determinant=None : écrit seulement det(...) ——
        d0 = get_det_text(m, initial_scale_factor=1.0)   # the "matrix / initial_scale_factor" parameters
        cap0 = Text("get_det_text(m, determinant=None): brackets only", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(Write(d0), FadeIn(cap0), run_time=1.4)   #the matrix sits inside the parens: det( [1 2; 3 4] )

        # —— determinant reçoit une valeur : écrit det(A) = value ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0)   # the "determinant" parameter
        cap1 = Text("determinant=-2: appends = -2 on the right", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d0), FadeOut(cap0), run_time=0.4)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)

        # —— background_rect=True : ajoute un fond noir à ce texte ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4)   # the "background_rect / initial_scale_factor" parameters
        cap2 = Text("background_rect=True, initial_scale_factor=1.4: shaded det, larger", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d1), FadeOut(cap1), run_time=0.4)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # larger text with a background
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 6 : matrix_to_tex_string —— conversion en chaîne LaTeX =====
```

Ce que fait ce code : après avoir placé une matrice 2×2, `get_det_text` est appelé trois fois — le premier ne passe pas de `determinant` (seulement `det(...)`), le deuxième donne `-2` (écrivant `det(A) = -2`), et le troisième donne à la fois `background_rect=True` et un `initial_scale_factor` plus grand, de sorte que le texte obtient un fond et une taille de police plus grande.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> Remarque : il renvoie un `VGroup` (le texte + un bloc de fond optionnel), il peut donc être positionné directement avec `next_to(matrix, DOWN)` et peut aussi recevoir `FadeIn`/`Transform` comme un tout.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | requis | données 2D ; renvoie une chaîne LaTeX de tableau nu **sans crochets** |

#### Exemple : conversion de deux tailles de tableau en chaînes LaTeX et rendu avec `MathTex`

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— un seul paramètre : les données 2D ; renvoie une str (un tableau nu, sans crochets) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # le paramètre "matrix"
            rendered = MathTex(s, font_size=56).move_to([0, 1.0 - i * 2.1, 0])
            cap = Text("MathTex(matrix_to_tex_string(%d x %d))" % data.shape,
                       font_size=22, color=GREY_B).next_to(rendered, DOWN, buff=0.35)
            win.play(Write(rendered), FadeIn(cap), run_time=1.2)   # render the returned LaTeX with MathTex
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 7 : matrix_to_mobject —— conversion en objet MathTex ======
```

Ce que fait ce code : les tableaux 2×2 et 2×3 sont chacun convertis en chaîne LaTeX `s = matrix_to_tex_string(data)`, puis passés à `MathTex(s)` pour s'afficher comme matrice à l'écran (la légende indique la taille du tableau et la chaîne d'appels) — c'est la fonction de bas niveau à utiliser lorsque vous « voulez assembler du LaTeX vous-même », au-delà de `MathTex(..., tex_to_color_map=...)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> Remarque : la chaîne renvoyée n'a **pas de crochets** (ce n'est pas un objet matrice) ; si vous voulez des crochets, écrivez vous-même `\left[` / `\right]`, ou utilisez simplement `Matrix`.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | requis | données 2D ; renvoie un `MathTex` qui peut aller directement à l'écran (là encore sans crochets) |

#### Exemple : conversion d'un tableau d'entiers et d'un tableau de décimaux en objets

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— encore une fois le seul paramètre est les données 2D ; renvoie un MathTex qui peut aller directement à l'écran / recevoir une animation ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # le paramètre "matrix"
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=1.3)   # composition du tableau nu (sans crochets)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=1.3)   # les décimaux sont aussi composés
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux tableaux deviennent chacun un objet `MathTex` et sont affichés avec `Write` — celui d'entiers s'affiche tel quel et celui de décimaux est composé par LaTeX ; comme ce sont des `MathTex` ordinaires, vous pouvez continuer avec `set_color_by_tex`, `Transform`, etc.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> Remarque : la seule différence avec `matrix_to_tex_string` est que l'on obtient une chaîne ou un objet prêt à l'emploi ; aucun des deux n'inclut de crochets, donc utilisez `Matrix` si vous voulez des crochets.

---

Voir aussi : [LaTeX](09-LaTeX.md) · [Nombres et variables](12-Nombres-et-variables.md) · [Tableaux](14-Tableaux.md)