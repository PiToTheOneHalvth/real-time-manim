# Typst

RTM dispose d'un chemin de rendu **Typst** intégré : composez des formules et du texte sans installer LaTeX. Les trois exemples sont `Typst` (composition de tout un bloc de contenu), `TypstMath` (écriture d'une seule expression mathématique) et le **routage automatique** de `MathTex` (écrivez du LaTeX comme d'habitude et il est converti en composition Typst en interne).

> **Spécifique à RTM** : `Typst` / `TypstMath` sont des classes de composition RTM ; ManimCE 0.21 n'a **pas** `TypstMath`, donc les trois exemples de cette section sont **des rendus RTM uniquement** (il n'y a pas d'équivalent ManimCE).
>
> **Le premier rendu attend le compilateur** : avec un cache froid, une compilation Typst (ou LaTeX en repli) prend de quelques centaines de millisecondes à une ou deux secondes ; avec une fenêtre visible, RTM affiche un petit message « compilation de la formule » (voir [Démarrage rapide](../00-Premiers-pas/02-Démarrage-rapide.md)) ; ce n'est pas un blocage.

## Paramètres

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `typst_code` | `str` | requis | la source Typst ; les maths vont à l'intérieur de `$...$` (par ex. `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | taille de police ; l'exemple utilise 40 / 36 |
| `typst_preamble` | `str` | `""` | **définitions ajoutées en tête** de la source (`#set`, `#let`, etc.) ; l'exemple s'en sert pour définir la taille du texte |
| `color` | `ManimColor \| None` | `None` | couleur globale ; l'exemple utilise `TEAL` |
| `stroke_width` | `float \| None` | `None` | largeur de contour ; l'exemple utilise `1` |
| `font_paths` | `list \| None` | `None` | répertoires de polices supplémentaires (pour les polices personnalisées) |
| `track_baselines` | `bool` | `False` | s'il faut composer sur les lignes de base (utile pour le texte multiligne) |
| `should_center` | `bool` | `True` | s'il faut centrer le résultat à l'origine ; `False` dans l'exemple conserve la position d'origine |
| `height` | `float \| None` | `None` | mise à l'échelle à une hauteur donnée (une alternative à `font_size`) |

#### Exemple : taille de police / couleur et contour / préambule / non centré + hauteur

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrit le titre

        # —— défaut : font_size=48, centré ; syntaxe Typst ($...$ contient les maths) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # les paramètres "typst_code / font_size"
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width : couleur globale et contour ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # les paramètres "color / stroke_width"
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble : ajoute des définitions en tête du bloc entier (ici on définit une couleur) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # le paramètre "typst_preamble"
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height : non centré, mis à l'échelle par la hauteur ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # les paramètres "should_center / height"
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # maintient l'affichage pour voir le résultat
        win.close()   # ferme la fenêtre RTM

# ===== Exemple 2 : TypstMath —— écrire seulement une expression mathématique =============
```

Ce que fait ce code : quatre objets `Typst`, chacun démontrant un groupe de paramètres.

- Le premier est le texte Typst le plus simple (`$pi r^2$` est une formule).
- Le deuxième ajoute `color=TEAL` et `stroke_width=1`.
- Le troisième utilise `typst_preamble` pour écrire d'abord `#set text(size: 12pt)`, ce qui rend effectif le `#text(fill: hot)[hot]` du corps.
- En haut à droite, `should_center=False` et `height=1.2` sont définis, il ne montre donc que le résultat mis à l'échelle sans revenir à l'origine.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> Remarque : les maths Typst sont entourées de `$...$` (contrairement au `$` de LaTeX, qui doit être écrit par paires dans la chaîne), et les éléments comme les couleurs définies avec `#let` doivent aller dans `typst_preamble` ou en tête du corps ; lorsque `height` et `font_size` sont tous deux donnés, `height` l'emporte.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `math_expression` | `str` | requis | écrit uniquement l'expression mathématique (elle est entourée de `$ ... $` en interne) ; l'exemple utilise `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` |
| `**kwargs` | `Any` | — | transmis à `Typst` (`font_size` / `color` / `stroke_width` …) ; l'exemple donne `color=ORANGE` |

#### Exemple : somme / intégrale / matrice / racine carrée

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrit le titre

        # —— défaut : écrit l'expression directement (elle est entourée automatiquement de $ ... $) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # le paramètre "math_expression"
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— les paramètres restants sont transmis à Typst : color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # le paramètre "**kwargs (color)"
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— fractions / racines carrées / matrices ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # maintient l'affichage pour voir le résultat
        win.close()   # ferme la fenêtre RTM

# ===== Exemple 3 : routage automatique —— MathTex passe par Typst sous RTM =
```

Ce que fait ce code :

- En haut se trouve la formule de somme (taille par défaut 44).
- Au milieu se trouve une intégrale définie avec `color=ORANGE` (paramètres transmis).
- Sur la ligne du bas, `mat(1, 2; 3, 4)` à gauche compose une matrice et `sqrt(2) approx 1.414` à droite, illustrant la syntaxe des fonctions mathématiques de Typst (`mat` / `sqrt` / `integral` / `approx`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> Remarque : la syntaxe mathématique de Typst diffère de LaTeX (`sqrt(x)` plutôt que `\sqrt{x}`, les fractions sous la forme `a/b`, les matrices sous la forme `mat(...)`) ; à l'intérieur de `TypstMath`, **n'écrivez pas** `$` vous-même, sinon vous obtenez deux niveaux imbriqués.

### Routage automatique : `MathTex` écrit du LaTeX comme d'habitude

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # sous RTM, il est converti en composition Typst en interne
```

| Élément | Description |
| --- | --- |
| `MathTex` | s'écrit de la même manière que LaTeX (`\frac`, `\sqrt`…), et RTM **le convertit en Typst** en interne, aucune installation de LaTeX n'est donc nécessaire en local |
| Interface des parties | la colorisation / récupération des parties de `MathTex` (`set_color_by_tex`, `get_part_by_tex`, etc.) fonctionne comme d'habitude ; voir [Méthodes de parties](09b-Méthodes-de-parties-de-MathTex-listes-et-titres.md) |
| Équivalent `TypstMath` | la même formule écrite en syntaxe Typst (`a/b + sqrt(x)`), avec la même forme et la même position |

#### Exemple : `MathTex` / `TypstMath` côte à côte sur la même formule / colorisation des parties

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrit le titre

        # —— MathTex écrit du LaTeX comme d'habitude ; RTM le convertit en composition Typst en interne (aucun LaTeX local nécessaire) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # le paramètre "MathTex (automatic routing)"
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— la même formule écrite avec TypstMath, même forme et même position ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— la colorisation des parties de MathTex et les autres interfaces fonctionnent toujours comme d'habitude ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # maintient l'affichage pour voir le résultat
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : en haut, `MathTex(r"\frac{a}{b} + \sqrt{x}")` écrit du LaTeX ; en bas, `TypstMath("a/b + sqrt(x)")` écrit la même expression, et les deux composent presque à l'identique — la syntaxe LaTeX est donc convertie en Typst sous RTM ; enfin `MathTex(r"E = mc^2")` avec `mt2[0].set_color(YELLOW)` colore une partie, montrant que l'interface des parties fonctionne toujours.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> Remarque : le routage automatique fonctionne pour les **commandes LaTeX courantes**, mais quelques rares macros (un `\newcommand` personnalisé, des macros complexes de type `tikz`) n'ont pas d'équivalent ; quand quelque chose ne se compose pas, passez à `TypstMath` et écrivez directement la syntaxe Typst.

---

Voir aussi : [LaTeX](09-LaTeX.md) · [Text](08-Texte.md) · [Méthodes de parties](09b-Méthodes-de-parties-de-MathTex-listes-et-titres.md)