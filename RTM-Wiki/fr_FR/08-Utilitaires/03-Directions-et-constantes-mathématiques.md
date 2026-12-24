# Directions et constantes mathématiques

Les constantes se trouvent dans `constants.py` et sont toutes accessibles via `from manim import ...` ; les tableaux ci-dessous couvrent les 64 noms exportés. Les constantes de direction sont des `numpy.ndarray`, vous pouvez donc les additionner et les multiplier par des scalaires directement (`2 * UP + 3 * RIGHT`).

RTM réutilise directement le module de constantes de manim ; les valeurs sont identiques au bit près à celles d'amont.

Les deux exemples — construction des directions et division du cercle — ont été rendus dans RTM ; les constantes de valeur pure comme les tailles, la qualité et les graisses de police n'ont pas de visuel autonome et sont regroupées dans les tableaux de la seconde moitié de la page.

## Vecteurs de direction et d'axe (14)

| Constante | Valeur | Signification |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | origine |
| `UP` | `[0, 1, 0]` | +Y une unité |
| `DOWN` | `[0, -1, 0]` | −Y une unité |
| `RIGHT` | `[1, 0, 0]` | +X une unité |
| `LEFT` | `[-1, 0, 0]` | −X une unité |
| `IN` | `[0, 0, -1]` | −Z une unité (**dans l'écran**) |
| `OUT` | `[0, 0, 1]` | +Z une unité (**hors de l'écran**, axe par défaut en 3D) |
| `X_AXIS` | `[1, 0, 0]` | vecteur de base X |
| `Y_AXIS` | `[0, 1, 0]` | vecteur de base Y |
| `Z_AXIS` | `[0, 0, 1]` | vecteur de base Z |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | diagonale supérieure gauche |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | diagonale supérieure droite |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | diagonale inférieure gauche |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | diagonale inférieure droite |

#### Exemple : huit directions et construction des diagonales

Un point marque l'origine ; les quatre flèches cardinales sont tracées droite → haut → gauche → bas à tour de rôle, puis les quatre flèches diagonales apparaissent en fondu toutes à la fois ; la remarque en bas explique comment les diagonales sont construites et la signification sur l'axe Z de `IN` / `OUT`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   # origine ORIGIN
        win.play(FadeIn(origin), run_time=0.8)   # affiche d'abord l'origine
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN + LEFT, buff=0.25)   #nudge down-left: all four arrows start here
        win.play(FadeIn(lab0), run_time=0.7)   # étiquette de l'origine

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   # quatre directions cardinales
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   # dessine les flèches droite → haut → gauche → bas à tour de rôle
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   # flèche de direction d'une unité de long
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   # écrit le nom de la constante à l'extérieur de la flèche
            win.play(Create(ar), run_time=1.0)   # dessine la flèche
            win.play(FadeIn(lb), run_time=0.7)   # ajoute ensuite son nom

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   # quatre directions diagonales
        dgrp = VGroup()
        for nm, d in diags:   # diagonale = somme de deux directions cardinales, toutes à la fois
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=1.0)   # tout le groupe de flèches diagonales apparaît en fondu
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   # remarque sur la construction des diagonales et l'axe Z
        win.play(FadeIn(note), run_time=0.8)   # la remarque apparaît en fondu
        win.play(Wait(1.6))   # attend 1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il place un point blanc à l'origine étiqueté « ORIGIN », puis trace une flèche deux fois plus longue vers droite → haut → gauche → bas chacune, avec le nom de la constante, dans une couleur assortie, à l'extérieur de la flèche ; les quatre diagonales (`UR` / `UL` / `DL` / `DR`) sont regroupées et apparaissent en fondu toutes à la fois, et la remarque en bas explique « diagonale = somme de deux directions cardinales » et que `IN` / `OUT` courent le long de l'axe Z.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> Remarque : les constantes de direction sont des `numpy.ndarray` **sans** alias en dehors de `IN` / `OUT` — `IN = [0, 0, -1]` pointe dans l'écran, `OUT = [0, 0, 1]` hors de l'écran ; vous pouvez aussi simplement écrire `UP + RIGHT` pour une diagonale, car `UR` n'en est que l'alias prêt à l'emploi.

## Constantes mathématiques `PI` / `TAU` / `DEGREES` et `compass_directions`

| Constante | Valeur | Signification |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | circonférence/rayon (radians pour un tour complet) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | facteur degré→radian : `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` fait tourner `start_vect` de `TAU / n` ` n ` fois et renvoie `n` vecteurs de direction régulièrement répartis sur un cercle (`dot[0]` est la direction de départ) ; utilisez-la pour les boussoles, les divisions et les flèches d'angle égal.

#### Exemple : division d'un cercle en 8 et trois longueurs d'arc

La moitié gauche utilise `compass_directions(8, start_vect=RIGHT)` pour placer 8 points de direction régulièrement espacés sur un cercle auxiliaire (le 0e est marqué comme direction de départ) ; la moitié droite superpose trois arcs de même centre — `TAU` (tour complet), `PI` (demi-tour) et `45 * DEGREES` (un arc de 45°) — et liste les trois valeurs en dessous.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        # —— moitié gauche : compass_directions fait tourner start_vect n fois ——
        c = [-3.6, -0.4, 0]   # centre de la figure de gauche
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   # cercle auxiliaire
        pts = compass_directions(8, start_vect=RIGHT)   # part de la droite et tourne de TAU/8 à chaque fois pour 8 directions
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   # l'indice 0 est start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   # titre de la figure de gauche
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   # le point bleu est la direction de départ
        win.play(Create(ring), FadeIn(lab_l), run_time=1.0)   # cercle auxiliaire et titre
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=1.0)   # 8 points de direction régulièrement espacés
        # —— moitié droite : les trois constantes mathématiques TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   # centre de la figure de droite
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   # un tour complet = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   # demi-tour = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   # 45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   # trois lignes de valeurs, mêmes couleurs que les trois arcs
        vals.move_to([3.0, -2.4, 0])   # placées sous la figure de droite
        win.play(Create(full), run_time=1.3)   # dessine d'abord le tour complet
        win.play(Create(half), run_time=1.0)   # superpose ensuite le demi-tour
        win.play(Create(wedge), run_time=0.8)   # enfin l'arc de 45°
        win.play(FadeIn(vals), run_time=1.0)   # les trois lignes de valeurs apparaissent en fondu
        win.play(Wait(1.6))   # attend 1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : à gauche, un cercle auxiliaire est tracé et `compass_directions(8, start_vect=RIGHT)` place 8 points de direction régulièrement espacés, le 0e étant délibérément coloré en bleu pour montrer « c'est la direction de départ ».

À droite, trois arcs d'épaisseurs différentes sont tracés au même centre dans l'ordre « tour complet → demi-tour → 45° », et trois lignes de valeurs de mêmes couleurs en dessous indiquent les tailles réelles de `TAU`, `PI` et `45 * DEGREES` — pour convertir des degrés en radians, il suffit de multiplier par `DEGREES`.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> Remarque :
>
> - `compass_directions` renvoie des **vecteurs de direction** (de longueur 1) ; pour placer des points, il faut encore multiplier soi-même par un rayon (dans l'exemple, `1.6 * p + c`) ; `clockwise=True` tourne dans l'autre sens.
> - `Arc(angle=...)` prend des **radians** — écrivez `45 * DEGREES`, pas `45`.

## Tailles par défaut, marges et timings (19)

| Constante | Valeur | Signification | Constante | Valeur | Signification |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | largeur initiale du canevas (px, interne) | `START_Y` | `20` | hauteur initiale du canevas (px, interne) |
| `DEFAULT_DOT_RADIUS` | `0.08` | rayon par défaut de `Dot` / `Dot3D` | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | rayon de point par défaut plus petit |
| `DEFAULT_DASH_LENGTH` | `0.05` | longueur de segment par défaut de `DashedLine` | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | longueur de pointe de flèche par défaut |
| `SMALL_BUFF` | `0.1` | plus petite unité d'espacement | `MED_SMALL_BUFF` | `0.25` | unité d'espacement petit-moyen |
| `MED_LARGE_BUFF` | `0.5` | unité d'espacement moyen-grand | `LARGE_BUFF` | `1` | grande unité d'espacement |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | marge par défaut mobject→bord de l'image | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | marge par défaut entre deux mobjects |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | durée par défaut (s) pour les animations de type `apply_points_function` | `DEFAULT_WAIT_TIME` | `1.0` | durée par défaut (s) de `self.wait()` |
| `DEFAULT_POINT_DENSITY_2D` | `25` | densité d'échantillonnage des courbes 2D | `DEFAULT_POINT_DENSITY_1D` | `10` | densité d'échantillonnage des courbes 1D |
| `DEFAULT_STROKE_WIDTH` | `4` | largeur de contour par défaut | `DEFAULT_FONT_SIZE` | `48` | taille de police par défaut |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | point de police → facteur d'échelle | | | |

## Qualité de rendu, moteur de rendu et divers (10)

| Constante | Valeur/Type | Signification | Constante | Valeur/Type | Signification |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | table de qualités : `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, no flag)` | `DEFAULT_QUALITY` | `"high_quality"` | qualité par défaut (les options `-ql`/`-qm`/`-qh` la remplacent) |
| `EPILOG` | `str` | texte de crédits de fin de rendu | `CONTEXT_SETTINGS` | `cloup.Context.settings` | paramètres d'affichage du regroupement/contraintes des paramètres CLI |
| `SHIFT_VALUE` | `65505` | code de touche Shift du clavier (pour les raccourcis) | `CTRL_VALUE` | `65507` | code de touche Ctrl du clavier |
| `RESAMPLING_ALGORITHMS` | `dict` | table des noms d'algorithmes de redimensionnement d'image : `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (2D/vecteur par défaut) et `RendererType.OPENGL` ; `config.renderer = "cairo"/"opengl"` le convertit |
| `LineJointType` | `Enum` | style de jonction des polylignes : `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (utilisé via `joint_type=`) | `CapStyleType` | `Enum` | style d'extrémité de ligne : `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (utilisé via `cap_style=`) |

## Graisse/inclinaison du texte (constantes Pango ; à passer à `Text(weight=, slant=)`) (14)

| Constante | Signification | Constante | Signification |
| --- | --- | --- | --- |
| `NORMAL` | normal | `BOLD` | gras |
| `ITALIC` | italique (natif de la police) | `THIN` | extra-fin (100) |
| `OBLIQUE` | oblique | `ULTRALIGHT` | ultra-léger (200) |
| `MEDIUM` | moyen (500) | `LIGHT` | léger (300) |
| `SEMIBOLD` | semi-gras (600) | `SEMILIGHT` | semi-léger (250) |
| `ULTRABOLD` | ultra-gras (800) | `BOOK` | graisse de corps book (400) |
| `HEAVY` | lourd (900) | `ULTRAHEAVY` | ultra-lourd (950) |

## Constantes de messages CLI (4)

| Constante | Signification | Constante | Signification |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — message d'échec de recherche de scène | `CHOOSE_NUMBER_MESSAGE` | message lors du choix interactif d'une scène/d'un paramètre |
| `INVALID_NUMBER_MESSAGE` | message pour un numéro de scène invalide | `NO_SCENE_MESSAGE` | message lorsque le script n'a pas de scènes |

Non démontrés : `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` et les 47 autres constantes de valeur pure ou de texte pur — ce sont tous des valeurs par défaut et des messages qui ne peuvent être « utilisés qu'incidemment » à l'écran et ne peuvent pas montrer de différence par eux-mêmes ; les valeurs proviennent de la même source manim et RTM les réutilise à l'identique, elles sont donc regroupées dans les tableaux ci-dessus. Les parties visibles des constantes de direction et mathématiques sont déjà couvertes par les deux exemples.

---

Voir aussi : [Fonctions de taux (rate functions)](02-Rate-functions.md) | [Utilitaires de vecteurs et de géométrie](04-Utilitaires-de-vecteurs-et-de-géométrie-1-space_ops.md)