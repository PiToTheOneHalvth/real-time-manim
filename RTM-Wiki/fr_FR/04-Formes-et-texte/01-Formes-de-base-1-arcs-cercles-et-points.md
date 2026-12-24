# Formes de base (1) : arcs, cercles et points

Cette section couvre la série de formes la plus élémentaire en géométrie : la famille des arcs (`Arc` / `ArcBetweenPoints` / `TangentialArc`), la flèche courbe entre deux points, ainsi que les cercles et les points remplis.

Ces classes sont toutes définies dans `mobject/geometry/arc.py`, avec la chaîne d’héritage `Arc → TipableVMobject → VMobject`. Elles peuvent donc recevoir une pointe de flèche d’emblée (voir [Pointes de flèche](02b-Lignes-et-flèches-2-la-classe-de-base-des-embouts-et-sept-formes-de-pointe-de-flèche.md)), et elles acceptent aussi les styles de remplissage et de contour (voir [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)).

Les trois exemples de cette page ont été rendus et vérifiés dans RTM.

## Paramètres

### Arc, ArcBetweenPoints (dans `01-Basic-Shapes-arc.mp4`), TangentialArc (dans `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | rayon de l’arc, tout nombre positif ; dans `ArcBetweenPoints`, il vaut `None` par défaut (dérivé de `angle`) |
| `start_angle` | `float` | `0` | (`Arc`) angle de départ (radians) : 0 correspond à l’horizontale vers la droite, le sens antihoraire est positif |
| `angle` | `float` | `TAU/4` (90°) | angle de balayage (radians) : une valeur négative va dans le sens horaire ; `ArcBetweenPoints` / `TangentialArc` l’utilisent pour contrôler la direction et l’ampleur de la courbure |
| `num_components` | `int` | `9` | (`Arc`) nombre de segments de l’arc, plus il est grand, plus l’arc est lisse ; **ne pas modifier**, la valeur par défaut suffit déjà |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) coordonnées du centre |
| `start` / `end` | `Point3DLike` | requis | (`ArcBetweenPoints`) coordonnées des deux extrémités de l’arc |
| `line1` / `line2` | `Line` | requis | (`TangentialArc`) les deux **objets `Line`** qui participent à l’intersection (celle-ci est calculée en interne pour fixer le centre de l’arc), et non des vecteurs directeurs |
| `radius` | `float` | requis | (`TangentialArc`) rayon de l’arc de raccordement, **aucun défaut, vous devez le fournir** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) choisissez l’une des valeurs `(±1, ±1)`, ce qui sélectionne le coin dans l’un des quatre quadrants de l’intersection |

> **Retourne** : un objet arc (une sous-classe de `Arc`). Méthodes en lecture seule courantes : `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (l’angle de balayage réel).

#### Exemple : trois arcs à la suite

Dessiner trois classes d’arc dans une même vidéo :

- `Arc` utilise `arc_center` pour fixer directement le centre, décrit un demi-cercle supérieur et marque la position du centre avec un point.
- `ArcBetweenPoints` utilise une paire de valeurs `angle` positives / négatives pour montrer « dans quel sens il se courbe ».
- `TangentialArc` dessine d’abord deux lignes pointillées qui se croisent, puis construit un arc de raccordement à l’intersection.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Arc : radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # rayon 1,2, balayage de 180° dans le sens antihoraire depuis l’horizontale vers la droite
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # point du centre = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # étiquette de l’arc
        l1.next_to(arc, DOWN, buff=0.3)   # le placer juste sous l’arc
        win.play(Create(arc), FadeIn(cdot), run_time=1.5)   # dessiner l’arc et marquer le centre d’un point
        win.play(FadeIn(l1), run_time=0.8)   # faire apparaître l’étiquette

        # —— ArcBetweenPoints : angle contrôle la direction et l’ampleur de la courbure ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # angle positif (sens antihoraire) : descend en formant une vallée
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # angle négatif (sens horaire) : remonte en formant une colline
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=1.3)   # arc à angle positif + étiquette du haut
        win.play(Create(ab2), FadeIn(ld), run_time=1.3)   # arc à angle négatif + étiquette du bas

        # —— TangentialArc : arc de raccordement pour deux lignes qui se croisent (corner choisit le quadrant) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # ligne horizontale qui participe à l’intersection
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # ligne verticale qui participe à l’intersection
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # arc de raccordement à l’intersection
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # le placer sous la ligne pointillée horizontale pour qu’il ne chevauche pas les lignes auxiliaires
        win.play(Create(ln1), Create(ln2), run_time=1.2)   # dessiner d’abord les deux lignes auxiliaires
        win.play(Create(ta), FadeIn(lt), run_time=1.3)   # puis l’arc de raccordement + l’étiquette
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il dessine trois types d’arc l’un après l’autre dans l’image.

- À gauche, `Arc` reçoit le centre `arc_center=[-4.6, -1.0, 0]`, un rayon de 1,2 et un balayage de `PI`, ce qui dessine un demi-cercle supérieur et marque le centre en jaune.
- Au milieu, deux `ArcBetweenPoints` partagent leurs extrémités tandis que `angle` est positif pour l’un et négatif pour l’autre : l’angle positif parcourt le sens antihoraire depuis le départ, donnant une « vallée » haute aux deux extrémités et basse au milieu ; l’angle négatif parcourt le sens horaire, donnant une « colline » haute au milieu et basse aux extrémités.
- À droite, deux lignes pointillées grises qui se croisent sont d’abord dessinées, puis `TangentialArc` construit un arc de raccordement de rayon 0,9 à l’intersection.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> Remarque :
>
> - `TangentialArc` prend deux **objets `Line`** (il calcule l’intersection en interne pour fixer le centre de l’arc) ; ne lui passez pas de vecteurs directeurs. Son `radius` n’a pas de valeur par défaut, et l’oublier provoque immédiatement une `TypeError`.
> - Pour dessiner un `Arc` ailleurs, `arc_center=` est plus intuitif que de le dessiner puis de le décaler avec `shift`.
> - La règle de courbure pour `ArcBetweenPoints` : avec les deux extrémités à la même hauteur et en regardant de gauche à droite, un `angle` positif parcourt le sens antihoraire et donne une « vallée en dessous », tandis qu’un `angle` négatif parcourt le sens horaire et donne une « colline au-dessus ».

### CurvedArrow (dans `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (dans `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | requis | départ / arrivée de la flèche courbe |
| `angle` | `float` | `TAU/4` | (hérité de `ArcBetweenPoints`) angle de courbure : positif = courbure dans le sens antihoraire, négatif = courbure dans l’autre sens |
| `radius` | `float \| None` | `None` | (hérité) rayon explicite ; `None` le dérive de `angle` |
| `**kwargs` | — | — | tout le reste est transmis à l’arc et à la pointe : `color`, `stroke_width`, … ; pour modifier la forme de la pointe, voir [Pointes de flèche](02b-Lignes-et-flèches-2-la-classe-de-base-des-embouts-et-sept-formes-de-pointe-de-flèche.md) |

> **Retourne** : un objet arc avec une pointe de flèche. `CurvedDoubleArrow` possède une pointe aux deux extrémités et est sinon exactement identique à `CurvedArrow`.

#### Exemple : flèches courbes à une tête et à deux têtes

Trois flèches courbes côte à côte : la courbure par défaut (`angle` positif, descendant en formant une vallée), un `angle` négatif courbant dans l’autre sens (remontant en formant une colline), et une `CurvedDoubleArrow` avec une pointe aux deux extrémités.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # angle par défaut = TAU/4 : descend en formant une vallée
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # placer l’étiquette au-dessus de la flèche
        win.play(Create(ca1), FadeIn(l1), run_time=1.5)   # dessiner la flèche courbe à courbure par défaut

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # angle négatif : la courbure s’inverse (remonte en formant une colline)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # placer l’étiquette en dessous (la courbe est haute au milieu, basse aux extrémités)
        win.play(Create(ca2), FadeIn(l2), run_time=1.5)   # dessiner la flèche courbe à courbure inversée

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # une pointe aux deux extrémités
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # placer l’étiquette à l’intérieur de la vallée (côté concave, pour qu’elle reste à l’écran)
        win.play(Create(cda), FadeIn(l3), run_time=1.5)   # dessiner la flèche courbe à deux têtes
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : trois flèches courbes sont disposées de haut en bas.

- La première utilise les valeurs par défaut (`angle=TAU/4`, parcours dans le sens antihoraire), descendant en formant une « vallée » entre les deux extrémités.
- La deuxième passe `angle=-TAU/4` : mêmes extrémités, mais la courbure s’inverse et remonte en formant une « colline ».
- La troisième, `CurvedDoubleArrow`, a la même forme que la première mais avec une pointe de flèche supplémentaire à chaque extrémité pour signifier une « relation bidirectionnelle » ; son étiquette se trouve du côté concave de la vallée.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> Remarque : pour une flèche droite, utilisez `Arrow` (voir [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md)) ; `CurvedArrow` est la version « avec courbure », et la courbure est déterminée uniquement par le signe et l’ampleur de `angle`. Pour rendre la courbure plus évidente, augmentez `angle` (par exemple `PI`), ou passez directement `radius`.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (traité comme `1.0`) | (`Circle`) rayon ; tout nombre positif |
| `color` | `ManimColor` | `RED` | (`Circle`) couleur de contour — notez que la valeur par défaut est **rouge** et qu’il n’y a **aucun remplissage** par défaut |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) centre du point |
| `radius` | `float` | `0.08` | (`Dot`) rayon ; `0.12` ~ `0.2` est courant pour les annotations |
| `stroke_width` | `float` | `0` | (`Dot`) largeur de contour ; aucun contour par défaut |
| `fill_opacity` | `float` | `1.0` | (`Dot`) opacité de remplissage ; `<1` donne un point semi-transparent |
| `color` | `ManimColor` | `WHITE` | (`Dot`) couleur de remplissage |

> **Retourne** : un objet cercle / point. Méthodes courantes de `Circle` : `surround(mobject)` (le redimensionne jusqu’à englober n’importe quel objet), `point_at_angle(angle)` (prend un point sur le cercle), `Circle.from_three_points(p1, p2, p3)` (le cercle passant par trois points).

#### Exemple : `surround` et sélection d’un point sur un cercle, le cercle rouge par défaut et trois points

À gauche, un petit cercle appelle `animate.surround(sq, buffer_factor=1.4)` et englobe le carré sans le serrer (la valeur par défaut 1,2 le serre davantage ; 1,4 laisse un espace net), et un point jaune est placé à 45° sur le cercle ; au milieu, un `Circle()` nu montre « rayon 1, contour rouge » par défaut ; à droite, trois `Dot` illustrent le style par défaut, un point redimensionné et recoloré, et un point semi-transparent.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Circle.surround() : redimensionner un cercle jusqu’à englober n’importe quel objet ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # le carré à englober
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # le cercle ne l’englobe pas au départ
        l1 = VGroup(
            Text("Circle.surround(sq,", font_size=22, color=GREY_B),
            Text("buffer_factor=1.4)", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(sq, DOWN, buff=1.0)   # two label lines below the circle, clear of the ring and left edge
        self.add(sq)   # ajouter d’abord le carré à la scène de manière statique
        win.play(FadeIn(cir), run_time=1.0)   # voir d’abord le petit cercle qui n’englobe rien
        win.play(cir.animate.surround(sq, buffer_factor=1.4), run_time=1.5)   # the circle moves and scales until it just encloses the square (1.2x margin)
        win.play(FadeIn(l1), run_time=0.8)   # faire apparaître l’étiquette
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # prendre un point à 45° sur le cercle
        win.play(FadeIn(pdot), run_time=0.8)   # marquer ce point sur le cercle

        # —— Valeurs par défaut de Circle : radius=None signifie 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # par défaut : rayon 1, contour rouge
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # placer l’étiquette sous le cercle rouge
        win.play(Create(red_c), FadeIn(l2), run_time=1.3)   # dessiner le cercle rouge par défaut

        # —— Dot : point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # par défaut : rayon 0,08, rempli en blanc
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # un point orange plus grand
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # un point sarcelle semi-transparent
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # placer l’étiquette sous le point du milieu (à l’écart de l’étiquette du cercle rouge)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=1.0)   # faire apparaître les trois points ensemble
        win.play(FadeIn(l3), run_time=0.8)   # faire apparaître l’étiquette
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : l’image est divisée en trois blocs de gauche à droite.

- À gauche, le carré entre d’abord, un petit cercle qui « n’englobe rien » apparaît par le haut, puis `surround(sq, buffer_factor=1.4)` déplace et redimensionne le cercle jusqu’à ce qu’il englobe le carré sans le serrer (la valeur par défaut `buffer_factor=1.2` le serre davantage, tandis que 1,4 laisse un espace net entre les coins du carré et le cercle) ; `point_at_angle(45°)` place ensuite un point jaune sur la circonférence.
- Le `Circle()` du milieu ne passe aucun argument, montrant l’apparence par défaut « rayon 1, contour rouge, sans remplissage ».
- À droite, trois points vont de gauche à droite : le point blanc par défaut, un point orange plus grand et recoloré, et un point sarcelle semi-transparent.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> Remarque :
>
> - `Circle.surround` prend `buffer_factor` (par défaut `1.2` ; plus grand laisse plus d'espace, comme `1.4` dans l'exemple), et non `buff` ; il englobe l'objet lui-même, pas son étiquette de légende.
> - `Circle` n’a **aucun remplissage** par défaut, seulement un contour ; pour un cercle rempli, appelez vous-même `.set_fill(colour, opacity)`.
> - La couleur par défaut de `Circle` est **rouge**, ne la confondez donc pas avec « blanc par défaut ».
> - Le rayon par défaut de `Dot` n’est que de 0,08, minuscule sur une image 1080p ; pour les extrémités et les annotations de nœuds, partez de `radius=0.12`.

---

Voir aussi : [Formes de base avancées](01b-Formes-de-base-2-points-d-annotation-secteurs-annulaires-et-courbes-libres.md) · [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md) · [Polygones et étoiles](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Styles de VMobject](07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md)