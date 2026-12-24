# Couleurs (2) : interpolation et outils au niveau du module

Dans la continuité de [Couleurs](01-Couleurs-1-l-objet-ManimColor-et-les-transformations-de-couleurs.md) : l’interpolation entre deux couleurs pour `ManimColor`, un tableau récapitulatif des méthodes par canal, et l’interpolation / la moyenne / la sélection aléatoire de couleurs ainsi qu’une série de fonctions de conversion couleur↔flottant, toutes disponibles via `from manim import ...`. Les deux exemples de cette page ont été rendus en RTM (l’exemple de couleur aléatoire utilise une graine fixe afin que les deux moteurs dessinent les mêmes couleurs).

## Paramètres

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

Interpolation linéaire dans l’espace RGBA : `alpha=0` correspond à self, `alpha=1` à `other` ; les dégradés, la coloration pilotée par les valeurs et les transitions de couleur animées reposent tous dessus.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `other` | `ManimColor` | requis | couleur cible ; toute couleur interprétable convient |
| `alpha` | `float` | requis | position d’interpolation 0-1 ; 0 = self, 1 = cible, linéaire entre les deux |

> **Renvoie** : un nouveau `ManimColor` (l’original est inchangé).

#### Exemple : une bande d’interpolation `RED → BLUE` en neuf étapes

`alpha` est réparti uniformément en 9 pas de 0 à 1 et éclairé bloc par bloc ; le bloc central passe à la forme `interpolate_color(...)` au niveau du module — sa couleur est identique bit à bit à celle d’`interpolate`.

```python
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   # alpha réparti uniformément en 9 pas de 0 à 1
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   # 9 blocs de couleur
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   # disposer en une bande d’interpolation, de gauche à droite
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   # le bloc central passe à la forme fonction ; la couleur est identique bit à bit à interpolate
        lab = MathTex(r"\text{RED.interpolate}(\text{BLUE},\, i/8)", font_size=28, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   # étiqueter l’appel au-dessus de la bande
        l0 = MathTex(r"\alpha = 0\;\; \text{RED}", font_size=28, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #left end = self
        l1 = MathTex(r"\alpha = 1\;\; \text{BLUE}", font_size=28, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #right end = target color
        lm = MathTex(r"\text{interpolate_color}(\text{RED}, \text{BLUE}, 0.5)", font_size=24, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   # le bloc central = le même résultat que la forme fonction
        self.add(lab, l0, l1, lm)   # ajouter d’abord les étiquettes à la scène (les blocs apparaissent un par un ensuite)
        for m in sq:   # faire apparaître bloc par bloc avec alpha croissant pour que le changement de couleur soit visible
            win.play(FadeIn(m), run_time=0.4)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=1.0)   # les trois étiquettes apparaissent
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : neuf blocs s’allument un par un du rouge au bleu à `alpha = 0, 1/8, …, 1` ; le bloc central est volontairement réécrit en `interpolate_color(RED, BLUE, 0.5)` — aucune différence de couleur n’est visible, ce qui prouve que les deux formes donnent le même résultat. L’extrémité gauche est étiquetée `alpha=0` (original) et l’extrémité droite `alpha=1` (cible), montrant l’interpolation progresser d’un cran à la fois. La formule d'interpolation, les étiquettes `α = 0/1` et le nom de la fonction sont tous composés avec `MathTex` (voie Typst) comme texte mathématique.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> Remarque : `interpolate` interpole dans l’espace **RGBA** — lorsque les deux extrémités ont une opacité différente, l’`alpha` intermédiaire varie lui aussi linéairement ; pour ne changer que la couleur et pas l’opacité, associez-la à `opacity(...)`.

### Autres méthodes `ManimColor` fréquemment utilisées (tableau récapitulatif)

Prend en charge les opérateurs `+ - * / // % **`, `~color`, `int()`, `color[i]` et `==` (indexation et comparaison) ; les entrées marquées comme couvertes apparaissent dans les deux exemples ci-dessous.

| Signature | Fréquence | Signification |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 flottants 0-1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 entiers 0-255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 flottants 0-1 (avec alpha) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 entiers 0-255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | tableau RGBA avec un alpha différent |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | idem, sous forme entière |
| `to_integer() -> int` | ⚪ | `0xRRGGBB` entier (supprime alpha) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, chacun 0-1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, chacun 0-1 |
| `invert(with_alpha=False) -> Self` | 🟡 | inversion linéaire par canal (renvoie un nouvel objet) — **montré dans l’exemple 2** |
| `opacity(opacity) -> Self` | 🟡 | remplace uniquement alpha, conserve la couleur — **montré dans l’exemple 2** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | renvoie la plus lisible d’une paire selon la luminance (blanc/noir par défaut) — texte blanc sur fond sombre, texte noir sur fond clair — **montré dans l’exemple 2** |
| `into(class_type) -> Self` | ⚪ | convertit vers une autre classe d’espace colorimétrique (par ex. `HSV`), valeur interne inchangée |
| `gradient(colors, length)` | ⚪ | **lève `NotImplementedError`** — utilisez plutôt `color_gradient` au niveau du module |
| `ManimColorDType` | ⚪ | dtype flottant interne, uniquement pour le travail au niveau numpy |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

Les fonctions de sélection de couleur ont chacune leur rôle :

- `interpolate_color(c1, c2, alpha)` est la forme fonction de `c1.interpolate(c2, alpha)`, pratique pour les `lambda` ;
- `average_color(*colors)` calcule la moyenne par canal pour la couleur moyenne (**ignore alpha** ; opacité du résultat 1.0) ;
- `random_color()` choisit une couleur au hasard dans toute la palette Manim ;
- `random_bright_color()` est une couleur aléatoire mélangée à moitié avec `WHITE` (**coûteux** — ne l’appelez pas en masse dans une boucle).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | requis | les deux extrémités de l’interpolation ; toute couleur interprétable convient |
| `alpha` | `float` | requis | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | requis | couleurs à moyenner (≥1) |

> **Renvoie** : un `ManimColor`.

#### Exemple : fonctions de sélection de couleur et trois méthodes d’instance réunies

Trois lignes, chacune démontrant un groupe :

- La première ligne présente trois fonctions de sélection de couleur (moyenne / aléatoire / aléatoire claire, la partie aléatoire étant fixée par `random.seed(7)`) ;
- La deuxième ligne est `invert()` / `opacity(0.35)` ;
- La troisième ligne montre la couleur de texte que `contrasting()` choisit automatiquement sur des panneaux sombres et clairs.

```python
import random
from real_time_manim import (
    Scene, Square, Rectangle, Text, MathTex, VGroup,
    ManimColor, average_color, interpolate_color, random_bright_color, random_color,
    RED, BLUE, YELLOW, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        random.seed(7)   # fixe la graine aléatoire pour que chaque exécution (sur l’un ou l’autre moteur) tire les mêmes couleurs
        # —— ligne 1 : trois fonctions de sélection de couleur ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   # moyenne / aléatoire / aléatoire claire
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   # trois blocs alignés, espacés pour les étiquettes
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   # nom de la fonction sous chaque bloc
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   # résultat hexadécimal au-dessus de chaque bloc
        # —— ligne 2 : trois méthodes d’instance ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   # original / inversion par canal / échange d’alpha uniquement
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   # trois blocs alignés
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   # nom de la méthode sous chaque bloc
        # —— ligne 3 : contrasting choisit une couleur de texte lisible ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   # panneau de fond sombre
        dtx = MathTex(r"\text{dark bg} \to \text{white text}", font_size=30,
                      color=ManimColor("#333333").contrasting()).move_to(dark)   #picks white text on the dark panel
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   # panneau de fond clair
        ltx = MathTex(r"\text{light bg} \to \text{black text}", font_size=30,
                      color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #picks black text on the light panel
        self.add(gt, gh, mt)   # les étiquettes sont ajoutées en premier
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=1.2)   # blocs et étiquettes de la ligne 1
        win.play(FadeIn(msw), FadeIn(mt), run_time=1.2)   # blocs et étiquettes de la ligne 2
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=1.2)   # panneaux de contraste de la ligne 3
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois lignes, chacune démontrant un groupe.

- Les trois blocs de la première ligne sont la « moyenne rouge-bleu » (un violet rosé), la couleur tirée par `random_color()` et la couleur pâle que `random_bright_color()` obtient en la mélangeant à moitié avec du blanc ; au-dessus de chaque bloc figure son `to_hex()`.
- La deuxième ligne part d’un rouge pur : `invert()` donne le complément cyan-bleu, `opacity(0.35)` donne un rouge translucide (rouge sombre sur le fond noir).
- Les deux panneaux de la troisième ligne sont sombre et clair, et `contrasting()` leur choisit un texte blanc et noir — les légendes sont composées avec `MathTex` comme texte mathématique avec des flèches `\to` (fond sombre → texte blanc, fond clair → texte noir), et non plus de l'ASCII brut `->`.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> Remarque :
>
> - `random_color()` / `random_bright_color()` utilisent l’état aléatoire global de Python, donc **les couleurs diffèrent à chaque exécution** — le `random.seed(7)` au début de l’exemple est là pour que les deux moteurs et chaque rendu tirent les mêmes couleurs ; dans de vrais projets, pensez à contrôler vous-même la graine.
> - `random_bright_color()` est officiellement marquée comme « coûteuse » — ne la placez pas dans une grande boucle.

### Autres outils du module de couleurs

| Signature | Signification |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | toute couleur interprétable → 3 flottants 0-1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 flottants 0-1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 entiers 0-255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 entiers 0-255 |
| `rgb_to_color(rgb) -> ManimColor` | tableau de 3 → couleur |
| `rgba_to_color(rgba) -> ManimColor` | tableau de 4 → couleur |
| `rgb_to_hex(rgb) -> str` | tableau de 3 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 flottants |
| `invert_color(color) -> ManimColor` | forme fonction de `color.invert()` |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | ombrage selon l’orientation de la surface par rapport à la source lumineuse (ombrage 3D personnalisé) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` avec attributs en lecture/écriture `hue/saturation/value` (alias `h/s/v`) ; `RGBA` est un alias de `ManimColor` |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | générateur de couleurs initialisable par graine ; `sample_colors` restreint la palette candidate |

Non illustré : `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — toutes sont des lectures de valeurs / changements de représentation qui renvoient des nombres et ne produisent aucun visuel.

`ManimColor.gradient` — lève toujours `NotImplementedError` ; utilisez plutôt `color_gradient`.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — équivalents bit à bit aux méthodes correspondantes déjà montrées dans les exemples (`RandomColorGenerator(seed=...)` n’est qu’un `random_color()` contrôlable), donc un clip séparé n’apporte aucune information nouvelle.

---

Voir aussi : [Couleurs](01-Couleurs-1-l-objet-ManimColor-et-les-transformations-de-couleurs.md) | [Rate Functions](02-Rate-functions.md)