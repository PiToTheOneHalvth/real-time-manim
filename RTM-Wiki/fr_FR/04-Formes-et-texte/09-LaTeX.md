# LaTeX

Cette section couvre les trois classes de composition `Tex` / `MathTex` / `SingleStringMathTex` : mélanger du texte courant avec des formules, des formules pures (avec des parties séparables) et la formule à chaîne unique la plus légère. Chaque classe est accompagnée d’un exemple.

> **RTM et ManimCE passent tous deux par LaTeX** : `Tex` / `MathTex` nécessitent une distribution LaTeX utilisable sur la machine ; si vous ne souhaitez pas installer LaTeX, utilisez [Typst](10-Typst.md) (`Typst` / `TypstMath`, ou écrivez simplement `MathTex` et laissez RTM l’acheminer automatiquement).
>
> **Le premier rendu attend le compilateur** : avec un cache froid, une compilation LaTeX peut rester bloquée 1 à 2 secondes ; avec une fenêtre visible, RTM affiche un petit message « compilation de la formule » (voir [Démarrage rapide](../00-Premiers-pas/02-Démarrage-rapide.md)) ; il ne s’agit pas d’un blocage.

## Paramètres

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | requis | mélange de texte courant et de formules ; les formules vont entre `$...$`, par ex. `r"The area is $A = \pi r^2$."` de l’exemple |
| `font_size` | `float` | `48` | taille de police ; l’exemple utilise 40 / 48 / 36 |
| `color` | `ManimColor \| None` | `None` | couleur globale (le texte courant et les formules changent ensemble) ; l’exemple utilise `TEAL` |
| `tex_environment` | `str` | `"document"` | environnement LaTeX externe ; l’exemple le remplace par `"align*"` (un environnement mathématique) |

#### Exemple : taille de police / couleur / changement d’environnement

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut : écrire des formules dans $...$ au sein du texte courant ; font_size contrôle la taille globale ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # les paramètres "*tex_strings / font_size"
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color : la couleur globale (le texte courant et les formules changent ensemble) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # le paramètre "color"
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment : passer à un environnement mathématique (document par défaut) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # le paramètre "tex_environment"
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : MathTex —— formules pures avec parties séparables ===========
```

Ce que fait ce code :

- Le premier est un texte courant mixte (`$A = \pi r^2$` est une formule en ligne, taille de police 40).
- Le deuxième ne contient qu’une seule formule, colorée entièrement en `TEAL`.
- Le troisième remplace `tex_environment` par `"align*"` pour voir comment le même contenu se présente dans un environnement mathématique.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> Remarque : sous `tex_environment="document"`, **ne pas** utiliser `\\` pour couper les lignes manuellement (la compilation échoue, comportement identique sur les deux moteurs lors des tests) ; pour obtenir un saut de ligne, découpez en plusieurs objets `Tex` ou passez à un environnement tel que `align*`/`gather*`.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | requis | chaque argument positionnel est une partie ; `{{ }}` divise ensuite une partie en plusieurs (voir [Méthodes de parties](09b-Méthodes-de-parties-de-MathTex-listes-et-titres.md)) |
| `font_size` | `float` | `48` | taille de police ; l’exemple utilise 48 / 44 |
| `color` | `ManimColor \| None` | `None` | couleur globale ; l’exemple utilise `ORANGE` |

#### Exemple : une chaîne de formule complète / colorer des parties explicites / style global

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— par défaut : chaque argument positionnel est une partie ; une chaîne unique peut contenir plusieurs $...$ ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # le paramètre "*tex_strings"
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— parties explicites : chaque partie est une unité propre, pratique pour en colorer une plus tard ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # le découpage de parties "{{ }}"
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size : le style global ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # les paramètres "color / font_size"
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : SingleStringMathTex —— une chaîne de formule unique ===========
```

Ce que fait ce code : le premier écrit directement une chaîne de formule complète ; le deuxième utilise `{{ }}` pour diviser `x^2+y^2=z^2` en cinq parties et colore les parties `x`/`y`/`z` en rouge, vert et bleu ; le troisième est une intégrale définie, avec `color=ORANGE` et une taille de police 44.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> Remarque : dans `MathTex`, vous n’écrivez pas `$` à nouveau (il est déjà en mode mathématique) ; pour récupérer par partie, découpez explicitement, car `{{ }}` dans une chaîne unique ne sépare que la première partie (comportement identique sur les deux moteurs lors des tests).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `tex_string` | `str` | requis | prend **une seule** chaîne et ne divise pas les parties ; c’est la feuille de glyphe de `Text` / `MathTex` |
| `font_size` | `float` | `48` | taille de police ; l’exemple utilise 44 / 64 |
| `color` | `ManimColor \| None` | `None` | couleur globale ; l’exemple utilise `TEAL` |

#### Exemple : une somme / colorer la chaîne entière / agrandir la taille de police

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— ne prend qu’une seule chaîne : pas de découpage en parties, l’objet formule le plus léger ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # le paramètre "tex_string"
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— différence avec MathTex : il n’a qu’une seule partie, donc vous ne pouvez pas récupérer par partie ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— changez encore font_size pour voir la mise à l’échelle ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code :

- Le premier est une formule de somme (taille 44).
- Le deuxième colore la chaîne entière en `TEAL`.
- Le troisième porte `font_size` à 64 pour voir la mise à l’échelle proportionnelle — tous les trois sont une seule partie sans sous-parties à diviser.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> Remarque : `SingleStringMathTex` est le plus léger des trois (une seule couche de feuilles de glyphes) et convient aux cas où une formule doit seulement être affichée, sans être divisée en parties ; pour colorer par terme, utilisez `MathTex` et découpez explicitement.

---

Voir aussi : [Sous-chaînes et listes](09b-Méthodes-de-parties-de-MathTex-listes-et-titres.md) · [Typst](10-Typst.md) · [Text](08-Texte.md)