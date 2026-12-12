# Nombres et variables

Les affichages numériques, les compteurs et la composition d'équations « variable = valeur » se trouvent tous dans `mobject/text/numbers.py`. Ils sont souvent pilotés par un `ValueTracker` (un nombre animable, traité dans sa propre section du manuel) avec des mises à jour `set_value()`.

Quatre classes, un exemple chacune ; chaque exemple modifie une fois chacun des **paramètres modifiables** de cette classe.

> **`Integer` et `DecimalNumber` ont les mêmes paramètres avec deux défauts différents** : `Integer` est simplement la version raccourcie avec `num_decimal_places=0`, et tous les autres paramètres sont partagés.
> `show_ellipsis=True` ajoute `...` lorsque « le nombre est tronqué par arrondi » (par exemple `3.14159` avec 2 décimales → `3.14...`).
>
> **Spécifique à RTM : `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — une classe d'affichage équivalente rendue avec `Text`, qui **ne nécessite pas LaTeX**, pour les scènes qui ne dépendent pas de TeX.
> Ce n'est **pas** un remplacement de `DecimalNumber` : elle n'a pas `unit`/`edge_to_fix` ni d'autres paramètres, et ses paramètres de constructeur sont uniquement `number`/`font_size`/`font`/`num_decimal_places`.
> ManimCE 0.21 **ne possède pas** cette classe ; seul RTM la fournit.

## Paramètres

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | valeur initiale (l'exemple utilise `3.14159` / `1234567.89` / `-42`) |
| `num_decimal_places` | `int` | `2` | décimales ; l'exemple essaie 2 / 5 / 0 |
| `mob_class` | `class` | `MathTex` | la classe qui rend le nombre ; l'exemple la remplace par `Text` (sans besoin de LaTeX) |
| `include_sign` | `bool` | `False` | si les nombres positifs affichent aussi un signe `+` |
| `group_with_commas` | `bool` | `True` | séparateurs de milliers (`1,234,567.89`) ; l'exemple compare `True`/`False` |
| `digit_buff_per_font_unit` | `float` | `0.001` | facteur d'espacement des chiffres (évolue avec la taille de police) ; la valeur `0.06` de l'exemple les écarte nettement |
| `show_ellipsis` | `bool` | `False` | ajoute `...` lorsque le nombre est tronqué par arrondi |
| `unit` | `str \| None` | `None` | suffixe d'unité (la chaîne passe par LaTeX, l'exemple utilise `r"\pi"`) |
| `unit_buff_per_font_unit` | `float` | `0` | espacement entre l'unité et le nombre ; l'exemple utilise `0.02` |
| `include_background_rectangle` | `bool` | `False` | un rectangle de fond propre (améliore la lisibilité dans les scènes chargées) |
| `edge_to_fix` | `array-like` | `LEFT` | quel bord reste fixe quand la valeur change (aligné à gauche/à droite, pour que le nombre ne « tremble » pas) |
| `font_size` | `float` | `48` | taille de police |
| `stroke_width` | `float` | `0` | largeur de contour |
| `fill_opacity` | `float` | `1.0` | opacité |

Méthodes : `set_value(number)`, `get_value()`, `increment_value(delta_t=1)` ; `font_size` est un attribut en lecture et en écriture. `digit_to_depth` et `show_tractable_zeros`, qui apparaissent dans certaines références, **n'existent pas** dans la source actuelle.

#### Exemple : parcours des 13 paramètres du constructeur + trois méthodes

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.4)   # écrire le titre
        caps = VGroup()   # toutes les légendes de cette section : elles disparaissent avec les nombres au changement de section, pour éviter tout chevauchement
        def c(text, mob, buff=0.3):
            m = cap(text, mob, buff)
            caps.add(m)
            return m

        # —— 2 décimales par défaut / un num_decimal_places plus long / show_ellipsis suggérant la troncature ——
        d1 = DecimalNumber(3.14159).move_to([-5.2, 2.0, 0])   # le paramètre « number »
        d2 = DecimalNumber(3.14159, num_decimal_places=5).move_to([-2.2, 2.0, 0])   # le paramètre « num_decimal_places »
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True).move_to([1.2, 2.0, 0])   # le paramètre « show_ellipsis »
        win.play(Write(d1), FadeIn(c("default 2 places", d1)), run_time=0.5)
        win.play(Write(d2), FadeIn(c("num_decimal_places=5", d2)), run_time=0.5)
        win.play(Write(d3), FadeIn(c("show_ellipsis=True", d3)), run_time=0.5)

        # —— include_sign / group_with_commas : signe et séparateurs de milliers ——
        d4 = DecimalNumber(3.14, include_sign=True).move_to([-5.2, 0.6, 0])   # le paramètre « include_sign »
        d5 = DecimalNumber(1234567.89, group_with_commas=True).move_to([-2.0, 0.6, 0])   # le paramètre « group_with_commas=True »
        d6 = DecimalNumber(1234567.89, group_with_commas=False).move_to([2.0, 0.6, 0])
        win.play(Write(d4), FadeIn(c("include_sign=True", d4)), run_time=0.5)
        win.play(Write(d5), FadeIn(c("commas=True", d5)), run_time=0.5)
        win.play(Write(d6), FadeIn(c("commas=False", d6)), run_time=0.5)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06,
                           font_size=60).move_to([-5.0, -1.0, 0])   # les paramètres « digit_buff_per_font_unit / font_size »
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02).move_to([-1.6, -1.0, 0])   # les paramètres « unit / unit_buff_per_font_unit »
        win.play(Write(d7), FadeIn(c("digit_buff=0.06", d7)), run_time=0.5)
        win.play(Write(d8), FadeIn(c("unit=pi", d8)), run_time=0.5)

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text).move_to([2.0, -1.0, 0])   # le paramètre « mob_class »
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6,
                            color=ORANGE).move_to([4.6, -1.0, 0])   # les paramètres « include_background_rectangle / stroke_width / fill_opacity »
        win.play(Write(d9), FadeIn(c("mob_class=Text", d9)), run_time=0.5)
        win.play(Write(d10), FadeIn(c("bg rect + stroke + fill", d10)), run_time=0.5)
        win.play(FadeOut(VGroup(d1, d2, d3, d4, d5, d6, d7, d8, d9, d10)), FadeOut(caps), run_time=0.4)

        # —— edge_to_fix : quel bord reste fixe quand la valeur change (le nombre ne « tremble » pas) ——
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-3.2, 1.4, 0])   # le paramètre « edge_to_fix=LEFT »
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([1.6, 1.4, 0]).align_to([1.6, 0, 0], RIGHT)
        win.play(Write(left), Write(right),
                 FadeIn(cap("edge_to_fix=LEFT", left)), FadeIn(cap("edge_to_fix=RIGHT", right)), run_time=0.6)
        left.set_value(100.0)   # la méthode « set_value(number) »
        right.set_value(100.0)
        win.play(Write(left), Write(right), run_time=0.6)   # voir quel bord n'a pas bougé

        # —— get_value / increment_value ——
        n = DecimalNumber(5, num_decimal_places=0, font_size=60).move_to([-1.0, -1.6, 0])
        c7 = cap("get_value()=%s" % n.get_value(), n)
        win.play(FadeIn(n), FadeIn(c7), run_time=0.5)   # la méthode « get_value() »
        n.increment_value(3)   # la méthode « increment_value(delta_t) »
        c7.become(cap("increment_value(3) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        n.increment_value(-1)
        c7.become(cap("increment_value(-1) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : Integer —— un compteur d'entiers =============================
```

Ce que fait ce code : il parcourt les paramètres et méthodes de `DecimalNumber` section par section.

- La moitié supérieure dispose d'abord quatre nombres : les 2 décimales par défaut, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- La ligne suivante active et désactive le séparateur de milliers, puis ajoute `digit_buff_per_font_unit` et `unit`+`unit_buff_per_font_unit`.
- Ensuite un nombre est rendu avec `mob_class=Text`, et un autre reçoit un rectangle de fond ainsi qu'un contour et un remplissage.
- Puis un bloc séparé compare `edge_to_fix=LEFT` à `RIGHT` : les deux passent de `9.99` à `100.0`, et l'on voit que celui aligné à gauche conserve son bord gauche et celui aligné à droite conserve son bord droit.
- Enfin `get_value()` imprime la lecture, et `increment_value(3)` / `increment_value(-1)` font sauter le nombre deux fois de suite.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> Remarque :
>
> - `edge_to_fix` ne produit un effet que lorsque **la valeur s'allonge ou se raccourcit** (`9.99 → 100.0`) ; quand la longueur ne change pas, aucun bord ne bouge.
> - `set_value`/`increment_value` **modifient l'objet immédiatement** ; pour animer le changement, utilisez un `ValueTracker` avec un updater (voir l'exemple suivant).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `number` | `int` | `0` | entier initial |
| `num_decimal_places` | `int` | `0` | décimales (la version entière fixe cette valeur à 0 ; l'exemple le place côte à côte avec `DecimalNumber(5, num_decimal_places=2)`) |
| Autres | — | — | tous les paramètres de `DecimalNumber` (l'exemple utilise `font_size`, `color`, `include_sign`) |

Méthodes : `get_value()` (héritée de `DecimalNumber`).

#### Exemple : défaut / négatif / `include_sign` / comparé à la version décimale / comptage avec `ValueTracker`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.4)   # écrire le titre

        # —— num_decimal_places=0 par défaut : pas de point décimal ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # le paramètre « number »
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # les autres paramètres sont partagés avec DecimalNumber
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=0.5)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=0.5)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=0.5)

        # —— num_decimal_places doit valoir 0 pour la version entière (mettre 2 fait apparaître des décimales) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # le paramètre « num_decimal_places »
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=0.6)

        # —— l'associer à un ValueTracker pour « compter » : set_value dans l'updater ——
        t = ValueTracker(0)   # le nombre animable
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # la méthode « set_value »
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=0.6)
        win.play(t.animate.set_value(100), run_time=2.0)   # le nombre évolue et l'affichage suit
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.4)   # la méthode « get_value() »
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : Variable —— « variable = valeur » ============================
```

Ce que fait ce code : trois blocs démontrés l'un après l'autre.

- D'abord trois valeurs statiques : `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- Puis `Integer(5)` et `DecimalNumber(5, num_decimal_places=2)` côte à côte, montrant que la « version entière » n'a que 0 décimale.
- Enfin un `ValueTracker(0)` relié à `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`, de sorte que `t.animate.set_value(100)` fait monter le compteur de 0 à 100, et à la fin `get_value()` est imprimé comme lecture.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> Remarque : `set_value` attend un nombre ; dans l'updater, il vaut donc mieux arrondir selon ce qui doit être affiché (`int(...)`). L'updater s'exécute à chaque frame, donc ne créez pas de nouveaux objets à l'intérieur, sinon les déchets s'accumulent.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `var` | `int \| float` | requis | valeur initiale de la variable |
| `label` | `str \| Tex \| Text \| MathTex` | requis | nom de la variable ; une chaîne est convertie automatiquement en `MathTex` (l'exemple donne `"v"` et `r"{a}_{i}"`), et un `Text` peut aussi être passé directement |
| `var_type` | `class` | `DecimalNumber` | la classe qui rend la valeur ; l'exemple la remplace par `Integer` |
| `num_decimal_places` | `int` | `2` | décimales ; l'exemple utilise `4` |

Renvoie un objet `Variable` (un `VGroup`) ; les attributs `variable.label` (le libellé), `variable.value` (l'objet valeur) et `variable.tracker` (un `ValueTracker`), et `tracker.animate.set_value(x)` met à jour la valeur affichée.

#### Exemple : défaut / libellé formule + décimales / `var_type=Integer` / mise à jour du `tracker` / les trois attributs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.4)   # écrire le titre

        # —— par défaut : var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.6, 0])   # les paramètres « var / label »
        win.play(Write(v1), FadeIn(cap('Variable(2.5, "v")', v1)), run_time=0.6)

        # —— num_decimal_places + un libellé formule ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.6, 0])   # les paramètres « label (LaTeX) / num_decimal_places »
        win.play(Write(v2), FadeIn(cap("num_decimal_places=4", v2)), run_time=0.6)

        # —— var_type : rendre la valeur avec Integer ; le libellé peut aussi être donné directement en Text ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.6, 0])   # le paramètre « var_type »
        win.play(Write(v3), FadeIn(cap("var_type=Integer", v3)), run_time=0.6)

        # —— tracker : animer la valeur affichée ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=1.2)   # l'attribut « tracker » : un ValueTracker
        win.play(FadeIn(cap("v1.tracker.animate.set_value(8.75)", v1)), run_time=0.5)

        # —— les trois attributs : label / value / tracker ——
        info = VGroup(cap("label=%s" % type(v1.label).__name__, v1, buff=1.0),
                      cap("value=%s" % type(v1.value).__name__, v1, buff=1.5),
                      cap("tracker=%s" % type(v1.tracker).__name__, v1, buff=2.0))
        win.play(FadeIn(info), run_time=0.6)
        win.play(FadeIn(cap("value.get_value()=%s" % v1.value.get_value(), v1, buff=2.5)), run_time=0.5)
        win.play(Wait(0.5))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : TextDecimalNumber —— des nombres sans LaTeX (spécifique à RTM) ==
```

Ce que fait ce code : d'abord trois éléments « variable = valeur » côte à côte.

- `Variable(2.5, "v")` : les 2 décimales par défaut, avec un libellé `MathTex`.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)` : un libellé LaTeX + 4 décimales.
- `Variable(2024, Text("count"), var_type=Integer)` : le libellé est donné directement sous forme de `Text`, et la valeur est rendue comme un entier.

Ensuite `v1.tracker.animate.set_value(8.75)` anime la valeur à l'intérieur de l'équation, et à la fin les types des trois attributs `v1.label` / `v1.value` / `v1.tracker` et `value.get_value()` sont imprimés comme lectures.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> Remarque : ce qu'il faut animer est le **`tracker`** (`v.tracker.animate.set_value(...)`), pas `value` — appeler directement `v.value.set_value(...)` le modifie instantanément sans transition. De plus, la chaîne de libellé de `Variable` passe par LaTeX, donc quelque chose comme `"{a}_{i}"` peut être écrit directement.

### `TextDecimalNumber` spécifique à RTM

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `number` | `float` | `0` | valeur initiale (formatée avec `f"{number:.Nf}"` et transmise à `Text`) |
| `font_size` | `float` | `48` | taille de police (fait partie de la clé de cache) |
| `font` | `str` | `"Times New Roman"` | nom de police (passe par Pango, l'exemple le remplace par `"Arial"`) |
| `num_decimal_places` | `int` | `2` | décimales ; l'exemple fait 2 / 4 / 0 une fois chacun |
| `**kwargs` | — | — | le reste est transmis à `Text` (comme `color`) |

**ManimCE 0.21 ne possède pas cette classe** (elle vit uniquement dans `real_time_manim.animations.text`). C'est une sous-classe de `Text`, et sa méthode `set_value(number)` réutilise les glyphes du cache interne `_value_cache`, donc changer la valeur ne recompose pas le texte.

Comme elle a besoin d'une chaîne, elle **n'accepte que des nombres** ; elle n'a aucun des paramètres `unit`/`edge_to_fix`/`include_sign` de `DecimalNumber`.

#### Exemple : `number` / `num_decimal_places` / `font_size`+`font` / piloté par un `tracker` / classe parente

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.4)   # écrire le titre

        # —— number / num_decimal_places : valeur initiale et décimales ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # le paramètre « number » (2 décimales par défaut)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # le paramètre « num_decimal_places »
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=0.5)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=0.5)

        # —— font_size / font : taille de police et police (les deux rendues avec Text, sans besoin de LaTeX) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # les paramètres « font_size / font »
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=0.5)

        # —— changer la valeur : set_value la change immédiatement, seul un ValueTracker avec un updater anime ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # la méthode « set_value »
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=0.6)
        win.play(tracker.animate.set_value(9.5), run_time=1.6)   # le nombre change en continu

        # —— c'est vraiment un Text : tous les attributs de Text fonctionnent ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([4.4, 1.6, 0])
        win.play(FadeIn(t5), FadeIn(cap("parent = %s" % type(t5).__mro__[1].__name__, t5)), run_time=0.6)
        win.play(FadeIn(cap("accepts only number/font_size/font/num_decimal_places", t5, buff=0.8, size=16)), run_time=0.5)
        win.play(Wait(0.4))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre sections.

- D'abord `TextDecimalNumber(3.14159)` (les 2 décimales par défaut) et `num_decimal_places=4` (deux décimales de plus).
- Ensuite `font_size=72` et `font="Arial"` sont donnés ensemble, montrant que la taille de police et la police peuvent toutes deux être changées et que **LaTeX n'est pas nécessaire**.
- Puis un `ValueTracker(0)` est relié à son `set_value`, faisant évoluer le nombre en continu de 0 à 9.5 (en interne, elle échange des glyphes en cache au lieu de recompiler LaTeX, donc le défilement est très léger).
- Enfin le nom de sa classe parente est imprimé à l'écran, avec le libellé « n'accepte que `number/font_size/font/num_decimal_places` ».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> Remarque : ce n'est **pas** un remplacement de `DecimalNumber` — les chiffres de `DecimalNumber` passent par LaTeX (police mathématique, possibilité d'écrire `unit`, de faire `edge_to_fix`), tandis qu'ici il s'agit d'une composition de texte ordinaire. Pour afficher des nombres dans un environnement sans TeX, elle convient bien ; pour une « saveur mathématique » de nombre, utilisez `DecimalNumber`.

---

Voir aussi : [LaTeX](09-LaTeX.md) · [Text](08-Texte.md) · [Matrices](13-Matrices.md)