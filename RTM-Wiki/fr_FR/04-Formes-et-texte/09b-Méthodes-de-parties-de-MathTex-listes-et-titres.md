# Méthodes de parties de MathTex, listes et titres

Dans la continuité de [LaTeX](09-LaTeX.md) : les méthodes de coloration / récupération / opacité des parties de formule, ainsi que la liste à puces LaTeX et le titre d’en-tête de page. Un exemple par méthode, chacun modifiant une fois chaque **paramètre renseignable** de cette méthode.

> **Comment les parties sont découpées** : le marqueur `{{ }}` ne prend effet **qu’à l’intérieur d’un seul argument chaîne** ; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` se découpe en réalité en seulement deux parties, `x` et `^2+{{y}}^2={{z}}^2` (cohérent sur les deux moteurs lors des tests). Pour colorer ou récupérer par partie, écrivez chaque partie comme un **argument séparé** : `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. Chaque exemple ci-dessous utilise cette dernière forme.

## Paramètres

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `tex` | `str` | requis | le texte de la partie (doit être **exactement égal** au `tex_string` de cette partie, p. ex. `"x"`) ; l’exemple colore `x`/`y`/`z` tour à tour |
| `color` | `ManimColor` | requis | la couleur cible ; une même partie peut être colorée différemment dans différentes formules (la dernière formule de l’exemple enchaîne `x→ORANGE`, `z→PURPLE` deux fois) |

#### Exemple : colorer x / y / z tour à tour + enchaîner deux fois

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— la même formule, chacune des trois colorée une fois (une paire "tex / color" chaque fois) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # les paramètres "tex / color"
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # les paramètres "tex = texte de la partie / color = couleur cible"
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colorer x en rouge, y en vert, z en bleu tour à tour

        # —— une partie peut être colorée différemment dans différentes formules ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # le même "x", cette fois en orange
        eq2.set_color_by_tex("z", PURPLE)   # une fois de plus, en violet
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # enchaîné deux fois
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : set_color_by_tex_to_color_map —— colorer plusieurs parties en une fois
```

Ce que fait ce code : le même ensemble de formules est dessiné trois fois, chacune colorant exactement une partie (`x` en rouge, `y` en vert, `z` en bleu), la légende indiquant le `tex` utilisé cette fois-là. La dernière formule appelle `set_color_by_tex` deux fois de suite sur **le même objet**, en passant `x` en orange et `z` en violet tandis que `y` reste blanc — elle recolore donc sur place et peut être enchaînée.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> Remarque : `tex` doit être **exactement égal** au `tex_string` de la partie (pas de correspondance par sous-chaîne ni de tolérance aux différences d’espacement) ; la coloration ne change que la couleur, pas la géométrie, elle n’affecte donc pas les recherches de `get_part_by_tex`.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | requis | un dictionnaire partie → couleur, colorant plusieurs parties en une fois ; équivalent à appeler `set_color_by_tex` à plusieurs reprises. Il peut aussi être fourni comme argument de construction `MathTex(..., tex_to_color_map={...})` (l’exemple montre les deux) |

#### Exemple : la forme méthode + la forme argument de construction

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— forme méthode : passer un dictionnaire en une fois ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # le paramètre "texs_to_color_map"
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # colorer trois parties en une fois

        # —— forme argument de construction : totalement équivalent, il suffit de l’écrire dans MathTex(...) ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # le paramètre "tex_to_color_map"
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # coloré au moment de sa construction
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : get_part_by_tex —— récupérer une partie =====================
```

Ce que fait ce code : la formule ci-dessus passe `{"x": RED, "y": GREEN, "z": BLUE}` sous forme de méthode, colorant trois parties en une fois ; celle du dessous écrit le même dictionnaire dans l’argument de construction `tex_to_color_map=`, avec exactement le même effet — la seule différence est qu’il est fourni à la construction de l’objet ou après coup.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> Remarque : les parties nommées dans le dictionnaire qui n’existent pas dans la formule sont **ignorées silencieusement** (aucune erreur), donc une clé mal orthographiée ne plantera pas mais ne colorera rien non plus — jeter un coup d’œil à l’image ensuite est la vérification la plus sûre.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `tex` | `str` | requis | le texte de la partie ; **renvoie `None` lorsque rien ne correspond** (elle ne provoque pas d’erreur — un `AttributeError` n’apparaît que lorsque `part.width` est utilisé ensuite, de façon cohérente sur les deux moteurs lors des tests) |

Renvoie le sous-objet de la partie correspondante.

#### Exemple : récupérer une partie pour l’encadrer / la déplacer seule

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— le sous-objet récupéré peut être animé seul (ici encadré) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # le paramètre "tex = texte de la partie"
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # encadrer uniquement le "y"
        win.play(Write(eq), run_time=1.2)   # écrire d’abord la formule
        win.play(Create(box), run_time=1.0)   # encadrer la partie récupérée

        # —— la partie récupérée peut aussi être déplacée seule ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # soulever le "b" seul
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : set_opacity_by_tex —— mettre une partie en avant, atténuer le reste =========
```

Ce que fait ce code : la première formule récupère la partie `y` et construit une boîte jaune à partir de sa largeur et de sa hauteur pour l’ajuster exactement ; la seconde récupère la partie `b` et utilise `.animate.shift(UP * 1.2)` pour la soulever **seule** — les deux montrent que ce que l’on obtient est un véritable sous-objet que l’on peut mesurer et animer séparément.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> Remarque : ce qui est renvoyé est **le sous-objet lui-même dans la scène** (pas une copie), donc le transformer modifie directement la formule à l’écran ; lorsque rien ne correspond, vous obtenez `None`, vérifiez donc la nullité avant de l’utiliser.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `tex` | `str` | requis | la partie dont il faut définir l’opacité |
| `opacity` | `float` | `0.5` | l’opacité de cette partie ; l’exemple utilise d’abord la valeur par défaut 0.5, puis donne explicitement `1.0` |
| `remaining_opacity` | `float \| None` | `None` | l’opacité des parties restantes ; omettez-la pour « ne changer que celle-ci », renseignez-la pour « mettre une partie en avant et atténuer les autres » (l’exemple utilise `0.25` / `0.3`) |

#### Exemple : la valeur par défaut / mise en avant explicite / changement du focus

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— opacity vaut 0.5 par défaut ; sans remaining_opacity rien d’autre ne bouge ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # seulement le paramètre "tex" : opacity=0.5 par défaut
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity explicite + remaining_opacity : le focus en clair, le reste plus sombre ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # les paramètres "opacity / remaining_opacity"
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— deux appels sur la même formule : mettre en avant différentes parties tour à tour ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : MathTexPart —— itérer sur les parties et lire tex_string =====
```

Ce que fait ce code :

- Celle de gauche ne donne que `tex="y"`, donc `y` passe à l’opacité par défaut 0.5 et le reste ne bouge pas.
- Celle de droite donne à la fois `opacity=1.0` et `remaining_opacity=0.25`, donc `y` est le plus lumineux et tout le reste est atténué (« mise en avant du focus »).
- Celle du dessous répète le même usage sur une autre formule.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> Remarque : `remaining_opacity` et `opacity` sont **deux valeurs indépendantes** — omettez la première et les autres parties restent telles quelles ; renseignez-la et elles changent ; des appels successifs écrasent les valeurs définies sur ces parties la fois précédente.

### `MathTexPart`

```python
# non construite directement : classe interne représentant une seule partie après le découpage par MathTex
```

| Membre | Type | Description |
| --- | --- | --- |
| `.tex_string` | `str` | le texte LaTeX de cette partie, utilisable pour la correspondance / l’affichage |
| (non construite directement) | — | les instances sont générées à l’intérieur de `MathTex` ; vous les rencontrez en itérant sur `MathTex.submobjects` ou `.family_members_with_points()` |

#### Exemple : itérer sur les parties et lister le `tex_string` de chacune

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— itérer sur les sous-objets : chaque MathTexPart porte son propre .tex_string ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # écrire d’abord la formule

        labels = VGroup()   # afficher tour à tour le tex_string de chaque partie ci-dessous
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # l’attribut "tex_string"
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # lister les textes des parties un par un
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 6 : BulletedList —— une liste à puces =========================
```

Ce que fait ce code : il itère un par un sur les `submobjects` de la formule, lit le `tex_string` de chaque `MathTexPart` et les dispose en liste d’étiquettes en dessous — à l’écran, vous voyez des paires comme `0: x`, `1: ^2`, `2: +`… et c’est ce texte que les méthodes ci-dessus utilisent pour faire correspondre les parties.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> Remarque : l’**ordre des `submobjects` est l’ordre d’écriture de LaTeX** (y compris les parties non alphabétiques comme `^2` et `+`), comptez donc dans cet ordre pour les recherches basées sur l’indice.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*items` | `str...` | requis | une chaîne par élément ; l’exemple utilise trois / trois éléments |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | espacement entre les éléments ; l’exemple le resserre à `0.6 ×` pour comparaison |
| `dot_scale_factor` | `float` | `2` | échelle du point de puce ; l’exemple l’agrandit à 4 |
| `tex_environment` | `str \| None` | `None` | **ne pas changer** : l’environnement LaTeX externe ; en général, laissez simplement la valeur par défaut (le modifier échange l’environnement de composition de toute la liste) |
| `fade_all_but(index_or_string, opacity=0.5)` | méthode | — | seuls les **indices** sont pris en charge : passer une chaîne lève `Exception: Could not locate part by provided tex string '…'` (le `tex_string` d’un élément de `BulletedList` comporte un saut de ligne final `\\`, donc ni le texte brut ni `\item x` ne correspond ; **cohérent sur les deux moteurs**). L’exemple n’utilise que des indices |

#### Exemple : espacement par défaut / espacement resserré + point agrandi / `fade_all_but` changeant le focus

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # titre de page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— buff à sa valeur par défaut, dot_scale_factor à sa valeur par défaut 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # le paramètre "*items"
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # espacement et taille de point par défaut

        # —— buff resserré + dot_scale_factor agrandi ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # le paramètre "buff" : espacement des éléments
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # le paramètre "dot_scale_factor" : agrandissement du point
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but : atténuer tous les éléments sauf un, par "index" ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # le paramètre "index_or_string=1" : seul l’élément 1 reste tel quel
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # passer le paramètre à 2 : atténuer maintenant les éléments 0 et 1
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 7 : Title —— le titre d’en-tête de page et son soulignement ==========
```

Ce que fait ce code :

- À gauche se trouve une liste avec les paramètres par défaut.
- À droite, `buff` est resserré à 0.6× et `dot_scale_factor` agrandi à 4, donc les éléments sont plus serrés et les points plus gros.
- Celle du dessous illustre les deux indices de `fade_all_but` — d’abord `1` (seul `beta` reste clair), puis `2` (`alpha` et `beta` sont atténués, ne laissant que `gamma`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> Remarque : `fade_all_but` ne change que les éléments **atténués** vers l’`opacity` donnée ; les éléments atténués auparavant et ne faisant pas partie du « reste » de cet appel **ne sont pas restaurés automatiquement** (après le deuxième appel de l’exemple, `beta` reste atténué) ; pour les restaurer un par un, appelez vous-même `set_opacity` sur chaque élément.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | requis | le texte du titre ; il peut être découpé en plusieurs parties (pour pouvoir les colorer séparément) ; l’exemple donne quatre variantes avec une seule partie |
| `include_underline` | `bool` | `True` | faut-il dessiner le soulignement ; `False` signifie que le trait n’est pas dessiné du tout |
| `match_underline_width_to_text` | `bool` | `False` | largeur du soulignement : `False` couvre la largeur de l’écran, `True` correspond à la largeur du texte |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | l’écart entre le soulignement et le texte ; l’exemple utilise `0.55` pour un écart visiblement plus large |

#### Exemple : quatre combinaisons (par défaut / bande à la largeur du texte / sans soulignement / écart large)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"

        # —— par défaut : vient avec un soulignement aussi large que l’écran ——
        t1 = Title("Chapter 1")   # le paramètre "*text_parts"
        win.play(Write(t1), run_time=1.2)   # le soulignement par défaut couvre la largeur de l’écran
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text : le soulignement n’est aussi large que le texte ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # le paramètre "match_underline_width_to_text=True"
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False : aucun soulignement ——
        t3 = Title("Chapter 3", include_underline=False)   # le paramètre "include_underline=False"
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff : l’écart entre le soulignement et le texte ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # le paramètre "underline_buff=0.55" (MED_SMALL_BUFF par défaut)
        win.play(Write(t4), run_time=1.5)   # le soulignement se trouve visiblement plus loin du texte
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre titres apparaissent tour à tour et disparaissent en fondu.

- Le premier ne passe rien, donc le soulignement couvre la largeur de l’écran.
- Le deuxième utilise `match_underline_width_to_text=True`, donc le soulignement correspond à la largeur du texte.
- Le troisième utilise `include_underline=False`, donc il n’y a pas de soulignement.
- Le quatrième porte `underline_buff` à 0.55, ce qui élargit visiblement l’écart avec le texte.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> Remarque : par défaut, `Title` colle au **bord supérieur** de l’écran et couvre toute la largeur, il fonctionne donc comme un en-tête de page ; plusieurs parties de texte (`Title("A", "B")`) sont jointes en une seule ligne et peuvent être colorées séparément.

---

Voir aussi : [LaTeX](09-LaTeX.md) · [Text](08-Texte.md) · [Accolades](16-Annotations-d-accolades.md)