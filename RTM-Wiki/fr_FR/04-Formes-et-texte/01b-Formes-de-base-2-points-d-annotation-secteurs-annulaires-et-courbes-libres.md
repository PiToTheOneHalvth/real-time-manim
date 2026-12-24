# Formes de base (2) : points d'annotation, secteurs annulaires et courbes libres

En reprenant la famille des arcs et des cercles de [Formes de base (1)](01-Formes-de-base-1-arcs-cercles-et-points.md) : cette page couvre trois groupes d'objets — points d'emphase / d'étiquette et ellipses, secteurs annulaires et anneaux de type diagramme circulaire, et courbes de Bézier cubiques dessinées à la main ainsi que des polygones dont les « bords sont des arcs entre les sommets ».

Ceux qui passent par le chemin **natif** :

- `Ellipse` (une sous-classe de `Circle`, classe de base déjà vérifiée au rendu, 2026-10-11) ;
- `AnnotationDot` / `LabeledDot` (sous-classes de `Dot`, `arc.py:826/846` → `_send_dot` natif) ;
- la famille des secteurs annulaires `AnnularSector` / `Sector` / `Annulus` (sous-classes de `Arc` / `Circle` → `_send_arc` natif, avec des fichiers dédiés `tests/test_arc_fill.py` et `tests/test_passing_flash_and_fill.py`).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` sont des descendants directs de `VMobject` et passent par le repli générique, mais ils s'affichent déjà correctement avec les exemples de cette page. Les deux exemples de cette page ont été rendus et vérifiés dans RTM.

## Paramètres

### AnnotationDot (dans `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), LabeledDot (dans `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) rayon — 1,3 fois la valeur par défaut de `Dot` ; **accepte** tout nombre positif |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) largeur de contour ; `0` supprime l'anneau blanc |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) couleur de contour |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) couleur de remplissage ; **accepte** toute chaîne de couleur / `ManimColor` |
| `label` | `str \| MathTex \| Text \| Tex` | requis | (`LabeledDot`) l'étiquette au centre du point ; une chaîne est rendue automatiquement comme `MathTex` (italique mathématique), donc passez directement un objet `Text` si vous voulez une police normale |
| `radius` | `float \| None` | `None` | (`LabeledDot`) rayon ; lorsque la valeur est `None`, il s'adapte à la taille de l'étiquette |
| `buff` | `float` | `0.1` | (`LabeledDot`) écart entre l'étiquette et le bord du point ; ne s'applique que lorsque `radius=None` et qu'il s'adapte automatiquement |
| `width` | `float` | `2` | (`Ellipse`) longueur de l'axe horizontal |
| `height` | `float` | `1` | (`Ellipse`) longueur de l'axe vertical |

> **Renvoie** : un objet point / ellipse (une sous-classe de `Dot` ou `Circle`). `AnnotationDot` diffère de `Dot` exactement par « contour blanc + remplissage bleu + une taille au-dessus » ; `LabeledDot` place `label` au centre du point et le met à l'échelle automatiquement.

#### Exemple : points d'emphase, points étiquetés et deux ellipses

De gauche à droite, il compare d'abord `AnnotationDot` avec le `Dot` par défaut (lequel est « le point d'emphase » saute aux yeux) ; au milieu, il place un `LabeledDot` dont le rayon s'adapte à son étiquette et un autre avec un `radius` manuel ; à droite, il dessine deux ellipses, une plate et une haute, à l'aide de `width` / `height`.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— AnnotationDot : un point d'emphase avec un contour blanc (par rapport au Dot par défaut) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # par défaut : remplissage bleu, contour blanc 5, rayon 0.104 (pas d'argument positionnel, déplacez-le après construction)
        d = Dot([-2.7, 0.6, 0])   # pour comparaison : le petit point blanc par défaut (rayon 0.08, sans contour)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # centre l'étiquette sous les deux points
        win.play(FadeIn(ad), FadeIn(d), run_time=1.0)   # faire apparaître les deux points ensemble
        win.play(FadeIn(l1), run_time=0.8)   # faire apparaître l'étiquette

        # —— LabeledDot : un point avec une étiquette en son centre (une chaîne est rendue automatiquement comme MathTex) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # le rayon s'adapte à l'étiquette
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # rayon donné à la main
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # place l'étiquette sous les deux points étiquetés
        win.play(FadeIn(ld1), run_time=1.0)   # un point étiqueté avec un rayon adaptatif
        win.play(FadeIn(ld2), run_time=1.0)   # un point étiqueté avec un rayon manuel
        win.play(FadeIn(l2), run_time=0.8)   # faire apparaître l'étiquette

        # —— Ellipse : width / height, les deux longueurs d'axe ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # ellipse plate
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # ellipse haute
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # place l'étiquette sous les deux ellipses
        win.play(Create(e1), run_time=1.2)   # dessiner l'ellipse plate
        win.play(Create(e2), run_time=1.2)   # dessiner l'ellipse haute
        win.play(FadeIn(l3), run_time=0.8)   # faire apparaître l'étiquette
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : l'image est découpée en trois blocs, de gauche à droite.

- À gauche, un point bleu et un point blanc côte à côte : `AnnotationDot` a un remplissage bleu et un contour blanc et est d'une taille au-dessus du `Dot` par défaut à côté de lui, donc on voit immédiatement lequel est le « point d'emphase ».
- Au milieu, `LabeledDot("x")` avec un rayon adapté à l'étiquette apparaît d'abord, puis `LabeledDot("42")` avec un `radius=0.55` manuel.
- À droite, une ellipse « plate » et une ellipse « haute » sont dessinées l'une après l'autre, montrant directement quel axe `width` / `height` étire.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> Remarque :
>
> - Une étiquette chaîne sur `LabeledDot` passe par `MathTex` (italique mathématique) ; pour utiliser une police normale (par exemple du texte courant), passez directement un objet `Text("label")`.
> - Le constructeur de `AnnotationDot` n'a **aucun argument positionnel** — le premier argument positionnel est `radius`. Écrire des coordonnées comme `AnnotationDot([-4.2, 0.6, 0])` les traite comme le rayon et dessine un immense cercle étrange à l'origine (l'exemple de cette page a rencontré ce cas lors des tests) ; déplacez-le plutôt avec `.move_to(...)` / `.shift(...)`.
> - Le remplissage bleu par défaut de `AnnotationDot` peut entrer en conflit avec d'autres formes bleutées, donc pensez à changer `fill_color=` lorsque la figure a déjà une couleur dominante.

### AnnularSector / Sector / Annulus (`_send_arc` natif, dans `01b-Basic-Shapes-Advanced-sectors.mp4`), CubicBezier / ArcPolygon / ArcPolygonFromArcs (repli générique, dans la même vidéo)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

La famille des secteurs annulaires (`Sector` et `Annulus` partagent tous deux les paramètres suivants avec `AnnularSector`) :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | rayon intérieur ; `Sector` n'a pas ce paramètre (c'est le cas particulier `inner_radius=0` et il ne prend que `radius`) |
| `outer_radius` | `float` | `2` | rayon extérieur (identique pour `Annulus`) ; **accepte** tout nombre positif supérieur au rayon intérieur |
| `radius` | `float` | `1` | (`Sector`) rayon du secteur |
| `angle` | `float` | `TAU/4` (90°) | angle de balayage (radians) ; une valeur négative l'inverse |
| `start_angle` | `float` | `0` | angle de départ (radians) |
| `fill_opacity` | `float` | `1` | opacité de remplissage ; couleur unie plate par défaut |
| `stroke_width` | `float` | `0` | largeur de contour ; **aucun contour** par défaut ; définissez-la vous-même si vous voulez un contour |
| `color` | `ManimColor` | `WHITE` | couleur (blanc par défaut ; pensez à la changer dans les scènes de diagramme) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) indicateur de chemin fermé, **ne pas modifier** |

Courbes dessinées à la main et polygones à arcs :

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | requis | (`CubicBezier`) début / fin de la courbe (les ancres se trouvent sur la courbe) |
| `start_handle` / `end_handle` | `Point3DLike` | requis | (`CubicBezier`) poignées de contrôle au début / à la fin (ces points ne sont pas sur la courbe, ils ne font que la « tirer ») |
| `*vertices` | `Point3DLike...` | requis | (`ArcPolygon`) coordonnées des sommets — **un groupe par paramètre ? Non — chaque argument positionnel est un sommet** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) l'angle de courbure partagé par chaque bord (radians) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) courbure à rayon fixe ; ignoré une fois que `angle` est donné |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) courbure personnalisée par bord (un dict `{"radius":..., "arc_center":...}` par bord) ; choisissez l'un entre ceci et `angle` |
| `*arcs` | `Arc \| ArcBetweenPoints...` | requis | (`ArcPolygonFromArcs`) arcs déjà dessinés, requis pour être **joints bout à bout** (le `end` précédent == le `start` suivant) |

> **Renvoie** : un objet bloc / courbe rempli. `Sector` ≡ `AnnularSector(inner_radius=0)` ; `CubicBezier` hérite de `VMobject`, et ses extrémités peuvent être lues avec `get_start()` / `get_end()`.

#### Exemple : la famille des secteurs annulaires en trois pièces, une Bézier et un polygone à bords en arc

La rangée du haut comporte trois formes remplies de gauche à droite : un `AnnularSector` avec rayon intérieur et extérieur réglables, un `Sector` de diagramme circulaire et un `Annulus` en forme de beignet ; la rangée du bas comporte trois « lignes » : une `CubicBezier` en forme de S tirée depuis quatre points, un `ArcPolygon` dont les trois sommets sont reliés par des bords courbés de `PI/6`, et un `ArcPolygonFromArcs` constitué de deux arcs joints bout à bout.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        # —— Première rangée : trois blocs remplis « secteur annulaire / anneau » ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # secteur annulaire
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=1.2)   # dessiner le secteur annulaire

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # secteur plein (une part de diagramme circulaire)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=1.2)   # dessiner le secteur plein

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # anneau (beignet)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=1.2)   # dessiner l'anneau

        # —— Deuxième rangée : une Bézier dessinée à la main, et un polygone avec des arcs entre ses sommets ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # deux ancres + deux poignées de contrôle
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=1.2)   # dessiner la courbe de Bézier en forme de S

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # trois sommets, bords reliés par des arcs
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=1.2)   # dessiner le triangle à bords en arc

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # le premier arc, bombé vers le haut
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # le second arc, plongeant vers le bas
        apa = ArcPolygonFromArcs(a1, a2)   # joindre les deux arcs bout à bout en un seul objet
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.9)   # dessiner le premier arc
        win.play(Create(a2), run_time=0.9)   # puis le second
        win.play(FadeIn(cap6), run_time=0.8)   # faire apparaître l'étiquette
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la rangée du haut dessine trois formes remplies l'une après l'autre, chacune avec une petite légende.

- Le secteur annulaire orange : `inner_radius=0.5` évide le centre.
- La part de diagramme circulaire rouge : un `Sector`, plein jusqu'au centre.
- L'anneau vert : un beignet avec un rayon intérieur de 0,4 et un rayon extérieur de 1,0.

La rangée du bas dessine trois « lignes » l'une après l'autre : d'abord une courbe de Bézier cubique violette en forme de S tirée depuis quatre points, puis un triangle à bords en arc « avec trois sommets dont les bords se courbent de `angle=PI/6` », et enfin deux `ArcBetweenPoints` (l'un bombé vers le haut, l'autre plongeant vers le bas) joints par `ArcPolygonFromArcs` en un seul objet continu.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> Remarque :
>
> - `Sector` est le secteur « découpé jusqu'au centre » ; pour évider le centre d'un anneau, vous devez utiliser `AnnularSector` ; la famille des secteurs annulaires utilise par défaut `fill_opacity=1, stroke_width=0` (couleur unie, sans lignes), donc ajoutez vous-même `stroke_width=2` si vous voulez un aspect filaire.
> - `ArcPolygonFromArcs` exige que les arcs voisins soient **strictement joints bout à bout** (le `end` du premier arc au même point que le `start` du second) ; un léger décalage laisse un espace.
> - L'ordre des quatre arguments positionnels de `CubicBezier` est « ancre de départ → poignée de départ → poignée d'arrivée → ancre d'arrivée » ; n'échangez pas les ancres et les poignées — échangées, la courbe s'échappe de la plage attendue.
> - La concavité de chaque bord d'`ArcPolygon` est décidée par **l'ordre d'écriture des sommets ainsi que par le signe de `angle`** : cet exemple écrit les points « haut → gauche → droite » et obtient des bords en arc concaves vers l'intérieur (comme une étoile à trois pointes) ; changer l'ordre des sommets ou le signe de `angle` inverse la concavité.

---

Voir aussi : [Formes de base](01-Formes-de-base-1-arcs-cercles-et-points.md) · [Lignes et flèches](02-Lignes-et-flèches-1-segments-de-ligne-lignes-pointillées-et-flèches.md) · [Polygones et étoiles](03-Polygones-et-étoiles-1-la-famille-Polygram.md) · [Rectangles et polygones spéciaux](03b-Polygones-et-étoiles-2-rectangles-et-polygones-spéciaux.md)