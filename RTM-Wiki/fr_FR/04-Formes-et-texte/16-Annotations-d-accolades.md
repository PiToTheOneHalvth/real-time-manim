# Annotations d'accolades

La famille d'annotations « dessiner une accolade à côté d'un objet + une légende » : définie dans `mobject/svg/brace.py` ; l'entrée du manuel est `BraceText` (il n'existe pas de `BraceWithText`). Un exemple par classe, et chaque exemple modifie une fois chacun des **paramètres renseignables** de cette classe.

> **Les kwargs de `get_text` / `get_tex` vont uniquement à `put_at_tip`** : dans `Brace.get_text(*text, **kwargs)`, les `**kwargs` sont tous transmis à `put_at_tip(mob, **kwargs)` (ce qui aboutit à `mob.next_to(..., **kwargs)`), donc `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` lèvent `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'`.
> La taille de police/la couleur doivent être définies **après avoir récupéré l'objet** : `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)` ; seuls les paramètres de `next_to` tels que `buff` et `aligned_edge` peuvent être passés directement.

## Paramètres

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | requis | l'objet annoté (l'accolade prend automatiquement sa position et sa longueur) |
| `direction` | `array-like` | `DOWN` | l'orientation de l'accolade ; l'exemple dessine les quatre directions `DOWN`/`UP`/`LEFT`/`RIGHT` |
| `buff` | `float` | `0.2` | espacement par rapport à l'objet ; l'exemple compare `0.9` à la valeur par défaut |
| `sharpness` | `float` | `2` | netteté de l'angle ; l'exemple utilise `6` (pointe plus nette, transition plus raide) |
| `stroke_width` | `float` | `0` | largeur du contour ; l'exemple utilise `2` |
| `fill_opacity` | `float` | `1.0` | opacité du remplissage ; l'exemple utilise `0.5` |
| `background_stroke_width` | `float` | `0` | largeur du contour d'arrière-plan ; l'exemple utilise `10` (un anneau extérieur plus épais) |
| `background_stroke_color` | `ManimColor` | `BLACK` | couleur du contour d'arrière-plan ; l'exemple utilise `RED` |

Méthodes : `get_text(*text, **kwargs)` (place un `Tex` à la pointe et le renvoie), `get_tex(*tex, **kwargs)` (la même chose mais avec `MathTex`), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (les coordonnées de la pointe), `get_direction()` (le vecteur d'orientation).

#### Exemple : les quatre directions / `buff` + `sharpness` / contour et remplissage / cinq méthodes

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— direction : de quel côté de l'objet se trouve l'accolade ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # le paramètre "direction"
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # les paramètres "mobject / direction"
            lbl = br.get_text(name, buff=0.06)   # la méthode "get_text" : les kwargs vont uniquement à put_at_tip (c.-à-d. le buff de next_to)
            lbl.scale(0.55).set_color(GREY_B)   # la taille de police/la couleur d'un Tex doivent être définies après coup (get_text ne prend pas ces kwargs)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # les quatre directions apparaissent l'une après l'autre
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness : espacement par rapport à l'objet, netteté de l'angle ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # les paramètres "buff / sharpness"
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # la méthode "get_text"
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # les paramètres "stroke_width / fill_opacity / background_*"
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # la méthode "get_text" (Tex est en mode math : ne pas mettre de tirets bas dans la chaîne)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— méthodes : get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # la méthode "get_tex" : passer à une étiquette MathTex
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # la méthode "get_tip()" : obtenir les coordonnées de la pointe
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # la méthode "get_direction()" : obtenir le vecteur d'orientation
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # l'étiquette de pointe et l'étiquette get_tex partagent une position ; retirer d'abord l'ancienne
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # la méthode "put_at_tip(mob)" : placer l'objet à la pointe
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : BraceText —— accolade + texte ordinaire en une étape ==========
```

Ce que fait ce code : quatre sections.

- La première section dessine une accolade sur le même carré pour chacune des quatre `direction`, et écrit le nom de la direction sur chaque accolade avec `get_text`.
- La deuxième monte `buff` à 0.9 et `sharpness` à 6 ; l'accolade est clairement plus éloignée et la pointe est plus nette.
- La troisième ajoute une accolade à une ligne horizontale et modifie en même temps `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) et `background_stroke_color` (RED).
- La dernière section démontre les méthodes : `get_tex` pour une étiquette de formule, `get_tip()` pour récupérer les coordonnées de la pointe et dessiner un point jaune, `get_direction()` pour afficher le vecteur d'orientation comme lecture, et `put_at_tip()` pour placer un autre objet à la pointe.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> Remarque : lorsque `sharpness` est trop petit (par ex. 1), la pointe devient émoussée et ressemble à un arc ; `background_stroke_*` dessine une bordure épaisse sur l'anneau **extérieur** de l'accolade (`stroke_width` est l'anneau intérieur), donc les deux couches peuvent être de couleurs différentes.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `obj` | `Mobject` | requis | l'objet annoté |
| `text` | `str \| Mobject` | requis | le texte de l'annotation |
| `label_constructor` | `class` | `Text` | la classe de rendu du texte ; l'exemple la bascule vers `MathTex` pour comparaison (`MathTex` passe par LaTeX, donc les formules sont plus nettes) |
| `brace_direction` | `array-like` | `DOWN` | l'orientation de l'accolade ; l'exemple utilise `RIGHT` / `UP` |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | taille de police de l'étiquette ; l'exemple utilise `24` / `60` |
| `buff` | `float` | `0.2` | espacement entre l'accolade et l'objet ; l'exemple utilise `0.7` |
| `brace_config` | `dict \| None` | `None` | le style transmis au `Brace` interne ; l'exemple utilise `{"color": ORANGE}` |

C'est la version `Text` de `BraceLabel` : elle construit « accolade + texte ordinaire » en une seule fois, avec le texte automatiquement placé juste à l'extérieur de la pointe.

#### Exemple : par défaut / passage à `MathTex` / direction + espacement + style / une grande police

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— par défaut : label_constructor=Text, l'accolade en dessous ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # les paramètres "obj / text"
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # le texte est automatiquement placé juste à l'extérieur de la pointe

        # —— label_constructor : basculer l'étiquette vers MathTex ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # le paramètre "label_constructor"
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config : direction, espacement, style d'accolade ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # les paramètres "brace_direction / buff / brace_config"
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— l'accolade au-dessus, avec une police plus grande ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # le paramètre "font_size"
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : BraceLabel —— étiquette MathTex par défaut + quatre méthodes =======
```

Ce que fait ce code : quatre carrés avec chacun un `BraceText`.

- Le premier est celui par défaut : une étiquette `Text`, accolade en dessous.
- Le deuxième bascule `label_constructor` vers `MathTex` et lui donne `a^2`.
- Le troisième passe à `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`.
- Le quatrième monte `font_size` à 60 et oriente l'accolade vers le haut.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> Remarque : les `**kwargs` de `BraceText` sont transmis à `BraceLabel`, donc tous les paramètres de `BraceLabel` (`brace_direction`, `font_size`, `buff`, `brace_config`) sont disponibles ici.

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `obj` | `Mobject` | requis | l'objet annoté |
| `text` | `str \| Mobject` | requis | le contenu de l'étiquette (la chaîne passe par LaTeX, donc par défaut les formules peuvent être écrites directement) |
| `brace_direction` | `array-like` | `DOWN` | l'orientation de l'accolade ; l'exemple utilise `LEFT` |
| `label_constructor` | `class` | `MathTex` | la classe de rendu de l'étiquette (`BraceText` n'est que celle-ci basculée vers `Text`) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | taille de police de l'étiquette ; l'exemple utilise `30` |
| `buff` | `float` | `0.2` | espacement |
| `brace_config` | `dict \| None` | `None` | style de l'accolade ; l'exemple utilise `{"color": TEAL}` |

Méthodes : `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (un groupe d'animations qui fait entrer l'accolade et l'étiquette ensemble), `change_label(*text)` (changer uniquement l'étiquette), `change_brace_label(obj, *text)` (changer l'objet + l'étiquette), `shift_brace(obj)` (rattacher l'accolade à l'objet).

#### Exemple : par défaut / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— par défaut : label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # les paramètres "obj / text"
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # la méthode "creation_anim"

        # —— change_label : remplacer le texte de l'étiquette ——
        old_label = bl.label   # l'animation d'entrée ajoute l'ancienne étiquette à la scène séparément : la retirer aussi lors du changement d'étiquette
        bl.change_label(r"\sqrt{2}")   # la méthode "change_label(*text)"
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace : déplacer l'accolade de l'autre côté (le texte suit) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # les paramètres "brace_direction / font_size / brace_config"
        bl.shift_brace(sq)   # la méthode "shift_brace(obj)" : rattacher à l'objet
        win.play(GrowFromCenter(bl2), run_time=0.6)   # une de plus à gauche pour comparaison

        # —— change_brace_label : changer l'objet + l'étiquette ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # la méthode "change_brace_label(obj, *text)"
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : BraceBetweenPoints —— marquer la distance entre deux points
```

Ce que fait ce code : il donne à un carré un `BraceLabel` par défaut (une étiquette `MathTex` `2 \times 2`) et le fait entrer directement avec `creation_anim()`, puis démontre trois méthodes à tour de rôle.

- `change_label(r"\sqrt{2}")` remplace le texte.
- Une autre instance pointant vers la gauche avec une accolade turquoise est construite pour comparaison, et entre-temps `shift_brace(sq)` est appelé une fois pour démontrer le « rattachement à l'objet ».
- Enfin l'instance d'étiquette est déplacée sur un autre carré vert avec `change_brace_label(sq2, "moved")`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> Remarque : `change_label` / `change_brace_label` / `shift_brace` **modifient tous l'objet immédiatement** (ce ne sont pas des animations) ; pour voir le processus, enchaîner avec `win.play(bl.creation_anim())` ou faire `Write`/`Transform` sur `bl.label` séparément.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point_1` | `array-like` | requis | point d'extrémité 1 |
| `point_2` | `array-like` | requis | point d'extrémité 2 |
| `direction` | `array-like` | `ORIGIN` | orientation (avec `ORIGIN`, elle prend automatiquement la direction perpendiculaire à la ligne de connexion) ; l'exemple utilise `DOWN` / `UP` / `LEFT` |

Il ne dépend pas d'un Mobject et dessine une accolade directement entre deux points, utile pour annoter « la distance entre deux points / un intervalle » ; il peut de même être étiqueté avec `get_text` / `get_tex`.

#### Exemple : horizontal `DOWN`/`UP` + une étiquette de formule + vertical `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— direction=DOWN : en dessous de deux points horizontaux ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # les paramètres "point_1 / point_2 / direction"
        lbl = bb.get_text("distance")   # la méthode "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP : au-dessus de la même paire de points ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # le paramètre basculé vers UP
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex : utiliser une formule comme étiquette ; le même objet peut simplement recevoir une étiquette ——
        lbl2 = bb2.get_tex(r"\Delta x")   # la méthode "get_tex"
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— deux points verticaux + une direction LEFT ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : ArcBrace —— une accolade courbe ===============================
```

Ce que fait ce code : il dessine des accolades entre deux points bleus à gauche et à droite, une fois pour chacune des trois directions.

- D'abord en dessous (`direction=DOWN`), étiquetée avec `get_text("distance")`.
- Puis une au-dessus de la même paire de points (`direction=UP`), en passant à `get_tex(r"\Delta x")`.
- Enfin une à gauche de deux points disposés verticalement avec `direction=LEFT`, étiquetée `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> Remarque : lorsque `direction` vaut `ORIGIN` (la valeur par défaut), l'accolade trouve elle-même la direction « perpendiculaire à la ligne de connexion » ; mais lorsque la ligne elle-même est inclinée, le résultat peut être moins intuitif que de spécifier la direction, donc pour les lignes inclinées il vaut mieux donner explicitement `UP`/`DOWN`.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | l'arc annoté ; avec `None`, il utilise le **cercle unité** (la dernière section de l'exemple le démontre) |
| `direction` | `array-like` | `RIGHT` | l'orientation de l'accolade (l'extérieur/l'intérieur de l'arc) ; l'exemple utilise `RIGHT` / `LEFT` |

Une accolade courbe dessinée le long d'un arc, utilisée pour annoter un angle/un segment d'arc ; elle peut de même être étiquetée avec `get_text`.

#### Exemple : les deux directions `RIGHT`/`LEFT` + un arc personnalisé + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.5)   # écrire le titre

        # —— ajouter une accolade à un arc : direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # les paramètres "arc / direction"
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT : bascule de l'autre côté de l'arc ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # le paramètre basculé vers LEFT
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— avec son propre arc : un arc plus grand + une étiquette ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # la méthode "get_text"
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None : le cercle unité par défaut ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # le paramètre "arc=None"
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois blocs.

- Une accolade est ajoutée à un arc de 90° à gauche (`direction=RIGHT`), puis une autre avec `direction=LEFT` est ajoutée sur le même arc pour comparaison.
- À droite, un autre arc de 90° est dessiné avec une accolade, et l'angle est étiqueté avec `get_text("90 deg")`.
- Enfin, rien n'est passé à `arc`, ce qui donne une accolade épousant le cercle unité, étiquetée `arc=None (unit circle)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> Remarque : le rayon de l'accolade de `ArcBrace` suit l'arc, donc plus l'arc est court, plus l'accolade est plate ; lors de l'annotation d'un angle, on place généralement `direction` à l'extérieur de l'arc (la valeur par défaut `RIGHT` est celle vers l'extérieur).

---

Voir aussi : [Angles et encadrés d'appel](04-Angles-et-encadrés-d-annotation-1-angles-et-boîtes-de-surbrillance.md) · [Annotations étiquetées](04b-Angles-et-boîtes-d-appel-2-annotations-étiquetées.md) · [Images et SVG](15-Images-et-SVG.md)