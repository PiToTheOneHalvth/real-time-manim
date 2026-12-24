# Opérations booléennes

Ces classes sont définies dans `mobject/geometry/boolean_ops.py` ; les entrées comme les sorties sont des `VMobject` — les chemins des formes doivent être fermés et remplissables.

Chacune des quatre fonctions reçoit un exemple, et chacune dessine « formes d’entrée → résultat » côte à côte et modifie le style `**kwargs` une fois en cours de route.

> **Le résultat est un nouvel objet** : les quatre fonctions renvoient un `VMobject` **entièrement nouveau**, c’est-à-dire le contour de l’union / de la différence / de l’intersection / de la différence symétrique. Les objets d’origine que vous passez ne sont pas modifiés — chaque exemple replace les `a`/`b` d’origine à l’écran tels quels, pour comparaison.
>
> Les `**kwargs` de style (`color`, `stroke_width`, `.set_fill(...)` etc.) agissent directement sur la valeur de retour.

## Paramètres

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | required | les formes participant à la fusion (au moins 2) ; l’exemple présente à la fois le cas à 2 formes et celui à 3 formes |
| `**kwargs` | — | — | style transmis au `VMobject` de résultat ; l’exemple utilise `color=GOLD, stroke_width=6` ainsi que `.set_fill(GOLD, 0.85)` |

Union : fusionne plusieurs formes en un seul contour, en ne conservant qu’une seule couche là où elles se chevauchent.

#### Exemple : 2 formes / 3 formes / kwargs de style / les originaux ne sont pas modifiés

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— l'union de deux formes : le chevauchement ne conserve qu'une seule couche de contour ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # le paramètre "*vmobjects"
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=1.2)

        # —— l'union de trois formes : toujours un seul contour ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=1.2)

        # —— kwargs de style : l'union est aussi un VMobject ordinaire ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # le paramètre "**kwargs"
        win.play(FadeIn(src2), run_time=0.9)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.2)

        # —— les originaux ne sont pas modifiés : replacez a / b tels quels, pour comparaison ——
        originals = VGroup(a.copy(), b.copy()).move_to([3.35, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=1.2)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : Difference —— la différence ===============================
```

Ce que fait ce code : quatre blocs de comparaison sont disposés à l’écran.

- En haut à gauche, le cercle et le carré participants sont d’abord disposés (avec un remplissage léger, pour comparaison), et à droite se trouve le résultat de `Union(a, b, color=GREEN)`.
- Ensuite `Union(c, d, e)` est appliqué à trois formes et le résultat ne comporte toujours qu’un seul contour extérieur.
- En bas à gauche, `color=GOLD, stroke_width=6` et `.set_fill(GOLD, 0.85)` sont appliqués tous les deux, ce qui prouve que la valeur de retour est un `VMobject` ordinaire.
- Enfin, les `a`/`b` d’origine sont replacés à l’écran et leurs formes sont totalement inchangées.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> Remarque :
>
> - Les formes participantes doivent être **fermées** ; `Circle`/`Square`/`Polygon` fonctionnent toutes ; avec un objet non fermé comme `Line`, le résultat n’est pas fiable.
> - Le nombre de chemins de contour dans l’union est égal au nombre de « frontières visibles », ce n’est donc pas un simple « empilement » de formes.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `subject` | `VMobject` | required | la forme principale à laquelle on soustrait |
| `clip` | `VMobject` | required | la forme utilisée pour soustraire (la découper de la forme principale) |
| `**kwargs` | — | — | style du résultat ; l’exemple utilise `color=PURPLE, stroke_width=6` |

Difference : soustrait de `subject` la partie qui chevauche `clip`. **La soustraction a une direction**, donc échanger les deux paramètres donne un résultat différent.

#### Exemple : cercle moins carré / carré moins cercle / kwargs de style / découpe d’un trou pour faire un anneau

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— sujet moins clip : le carré croque un morceau du cercle ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # le paramètre "subject / clip"
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=1.3)

        # —— inversé : carré moins cercle (la soustraction a une direction) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=1.3)

        # —— kwargs de style ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # le paramètre "**kwargs"
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=1.3)

        # —— découpe : quand clip est entièrement à l’intérieur de subject, le résultat est un « trou » ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([3.45, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([3.45, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # le cercle intérieur reste vide = un anneau
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : Intersection —— l'intersection ===========================
```

Ce que fait ce code : les quatre exemples reprennent les points clés de la différence.

- Le premier est « le carré croque un morceau du cercle ».
- Le deuxième échange les paramètres (carré moins cercle) et la forme obtenue est clairement différente, ce qui montre que l’ordre compte.
- Le troisième applique `color`/`stroke_width`/`.set_fill`.
- Le quatrième place `clip` entièrement à l’intérieur de `subject`, ce qui perce un trou de la taille du cercle intérieur — et dessine exactement un anneau.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> Remarque :
>
> - `Difference` effectue une seule soustraction booléenne et ne « perce » pas automatiquement un trou en anneau ; l’anneau est le résultat naturel de « le cercle intérieur étant entièrement découpé ».
> - Pour percer plusieurs trous, soustrayez plusieurs fois, ou passez à `Exclusion` pour la différence symétrique.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | required | les formes participant à l’intersection (au moins 2) ; l’exemple en utilise 2 et 3 |
| `**kwargs` | — | — | style du résultat ; l’exemple utilise `color=ORANGE, stroke_width=6` |

Intersection : ne conserve que la région commune où toutes les formes se chevauchent.

#### Exemple : deux cercles / trois cercles / kwargs de style / un résultat vide quand tout est complètement séparé

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— deux formes : ne conserver que la région commune ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # le paramètre "*vmobjects"
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.95, color=TEAL).move_to([1.30, 1.45, 0])
        d = Circle(radius=0.95, color=GREEN).move_to([2.20, 1.45, 0])
        e = Circle(radius=0.95, color=PURPLE).move_to([1.75, 0.66, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8)
        three.scale(1.8).move_to([4.85, 1.25, 0])

        # —— trois formes : la région commune est plus petite ——
        win.play(FadeIn(inputs(c, d, e)), FadeIn(three),   #draw the three input circles too, or only the intersection shows
                 FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.35)), run_time=1.3)

        # —— kwargs de style ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # le paramètre "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=1.3)

        # —— quand il n’y a pas de chevauchement, l’intersection est vide : donnez un petit indice (un résultat vide ne dessine rien) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=1.0)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=1.0)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : Exclusion —— la différence symétrique ====================
```

Ce que fait ce code : les quatre exemples dessinent chacun un cas.

- Les deux cercles de gauche produisent la région en « lentille » au milieu.
- Les trois cercles en haut à droite sont rapprochés et agrandis (rayon plus grand), si bien que l’intersection commune est plus grande ; le résultat est agrandi et placé séparément à droite, avec sa légende en dessous pour que rien ne soit masqué.
- En bas à gauche, on passe à un carré et un cercle et on applique un style.
- En bas à droite, deux cercles sont placés complètement à l’écart ; il n’y a rien dans l’intersection, donc seule une ligne d’explication reste à l’écran — le fait de ne voir aucune nouvelle forme à l’image est donc un **résultat normal**, pas un échec de rendu.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> Remarque :
>
> - Lorsque les formes ne se croisent pas du tout, le résultat est un objet vide : il renvoie toujours un `VMobject`, simplement il n’a aucun point visible.
> - Lors de l’écriture d’une animation, n’attendez pas d’avoir lancé `Create`/`Write` dessus pour découvrir qu’il n’y a « rien » — confirmez d’abord que les deux figures se chevauchent réellement.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `subject` | `VMobject` | required | la forme principale |
| `clip` | `VMobject` | required | la forme avec laquelle prendre la différence symétrique de la forme principale |
| `**kwargs` | — | — | style du résultat ; l’exemple utilise `color=PURPLE, stroke_width=6` |

Différence symétrique (XOR) : conserve les parties de `subject` et de `clip` qui ne se chevauchent **pas**, et découpe le chevauchement.

#### Exemple : cercle et carré / cercle et cercle (deux croissants) / kwargs de style

```python
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def inputs(*shapes):
    """Build the "faint fill + solid stroke" comparison version of the two shapes taking part."""
    return VGroup(*[m.copy().set_fill(opacity=0.12) for m in shapes])

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— cercle et carré : ne conserver que les parties non chevauchantes (découper le chevauchement) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # le paramètre "subject / clip"
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=1.3)
        c = Circle(radius=0.85, color=ORANGE).move_to([1.20, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([1.80, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.9, 1.2, 0])
        cap2 = VGroup(
            Text("Exclusion(circle, circle)", font_size=18, color=GREY_B),
            Text("= two crescents", font_size=18, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(ex2, DOWN, buff=0.25)
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2), FadeIn(cap2), run_time=1.3)

        # —— deux cercles : on obtient deux croissants (XOR) ——

        # —— kwargs de style ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # le paramètre "**kwargs"
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=1.3)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois exemples.

- Le premier prend la différence symétrique d’un cercle et d’un carré, et la région de chevauchement est découpée.
- Le second prend la différence symétrique de deux cercles qui se croisent et donne deux croissants, à gauche et à droite — les cercles d’entrée sont plus proches et le résultat est placé séparément à droite avec de l’espace autour, pour que les deux croissants soient faciles à voir.
- Le troisième applique `color`/`stroke_width`/`.set_fill`, montrant que la valeur de retour est un `VMobject` ordinaire tout comme les trois autres fonctions.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> Remarque : `Exclusion(a, b)` et `Union(a, b)` sont des compléments exacts — l’un ne conserve que les parties non chevauchantes, l’autre ne conserve que le contour de l’union.
>
> Cette paire est souvent utilisée ensemble pour la « mise en évidence par découpe » : dessinez d’abord `Union`, puis superposez `Exclusion`, et visuellement vous obtenez « contour global + intersection découpée ».

---

Voir aussi : [Polygones et étoiles](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Rectangles et polygones spéciaux](03b-Polygones-et-étoiles-2-rectangles-et-polygones-spéciaux.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)