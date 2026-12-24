# Objets 3D de base (1) : la classe de base des faces et Cube

Un objet 3D doit être placé dans une `ThreeDScene` et la vue de la caméra doit être définie (`set_camera_orientation(phi=..., theta=...)`) avant que sa forme solide n'apparaisse.

Cette page couvre la classe de base des faces vectorielles 3D `ThreeDVMobject`, ainsi que trois primitives courantes `Cube` / `Prism` / `Dot3D`.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

La variante 3D de `VMobject` et la classe de base de toute face vectorielle 3D ; elle est ombrée par l'éclairage 3D (l'aspect 3D « face avant lumineuse / côtés sombres » en découle). En usage courant, on passe directement à ses sous-classes (les faces de `Cube`, un `Polygon` transformé en 3D, etc.) et on la construit rarement seule.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | indique si elle participe à l'ombrage par éclairage 3D ; avec `False`, elle est ombrée comme un objet plat ordinaire (les six faces également lumineuses, l'aspect 3D disparaît) |
| `**kwargs` | `Any` | — | transmis à `VMobject.__init__` (`stroke_width`, `fill_color`, …) |

> **Retour** : aucun (construit une instance). La classe de base n'a pas de vidéo d'exemple propre ; l'effet d'éclairage est directement visible dans l'exemple `Cube` ci-dessous (les faces des deux cubes sont éclairées avec des luminosités différentes).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

Un cube constitué de 6 faces `Square` (une sous-classe de `VGroup`), bleu translucide sans contour par défaut.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | longueur d'arête ; **accepte** tout nombre positif |
| `fill_opacity` | `float` | `0.75` | opacité du remplissage (0–1) ; si on la réduit, les faces arrière deviennent visibles à travers |
| `fill_color` | `ParsableManimColor` | `BLUE` | couleur de remplissage ; **accepte** toute constante de couleur ou code hexadécimal |
| `stroke_width` | `float` | `0` | épaisseur du contour des faces ; **accepte** tout nombre positif ou nul, aucun contour par défaut |
| `**kwargs` | `Any` | — | transmis à `VGroup`/`Mobject` |

#### Exemple : variations de `Cube`

Un cube bleu translucide par défaut, mis en contraste avec un petit cube vert opaque doté d'un contour plus épais ; `move_camera` effectue une orbite de 90° pour montrer l'autre côté.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran pour qu'il fasse toujours face au spectateur
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # valeurs par défaut : longueur d'arête 2, bleu translucide, aucun contour
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # vert opaque, contour plus épais
        b.next_to(a, RIGHT, buff=1.2)   # le placer à droite du cube par défaut
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir l'effet 3D
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # animer une orbite de 90° pour voir l'autre côté
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il ouvre d'abord une fenêtre RTM, y lie la scène et fixe le titre de l'exemple à l'écran.

Ensuite, il place deux cubes : à gauche celui par défaut (longueur d'arête 2, bleu translucide, aucun contour), à droite celui modifié (longueur d'arête 1,2, vert opaque, contour 6), chacun avec une étiquette au sol.

`set_camera_orientation` bascule sur la vue oblique en une seule image et effectue une pause de 1,5 s ; puis `move_camera` anime une orbite de 90°, et l'on voit la luminosité des faces latérales du cube changer au fil de la rotation — c'est l'ombrage par éclairage 3D à l'œuvre.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> Remarque :
>
> - `move_camera` appelle `self.play` en interne ; dans RTM, vous devez d'abord écrire `self.play = win.play`, sinon la caméra ne bougera pas.
> - `Cube` utilise par défaut `fill_opacity=0.75` (translucide), de sorte que les faces arrière transparaissent légèrement ; passez `1.0` pour un cube opaque.
> - Les étiquettes sont du texte 3D ordinaire (posé au sol) et s'inclinent avec la vue — ce qui prouve précisément qu'elles vivent dans l'espace 3D.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

Généralisation de `Cube` : un pavé droit étiré selon les trois longueurs de côté `[x, y, z]`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | les trois longueurs de côté `[x, y, z]` ; **accepte** trois nombres positifs quelconques |
| `**kwargs` | `Any` | — | identiques à `Cube` (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### Exemple : variations de `Prism`

Le pavé droit plat `[3, 2, 1]` par défaut, contrasté avec un prisme rouge fin et haut `[1, 1, 3]`, avec une orbite de 90° pour montrer les trois rapports de côtés.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        a = Prism(dimensions=[3, 2, 1])   # longueurs de côté par défaut [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # prisme rouge fin et haut
        b.next_to(a, RIGHT, buff=1.2)   # le placer à droite du prisme par défaut
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la différence de longueurs de côté
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place deux prismes — celui par défaut `[3, 2, 1]` à gauche (large et plat), et `[1, 1, 3]` recoloré en rouge translucide à droite (fin et haut) — chacun avec une étiquette au sol indiquant ses longueurs de côté. Après une pause de 1,5 s sur la vue oblique, il effectue une orbite de 90°, et lorsqu'il arrive sur le côté, on voit clairement que le « pilier haut » `[1, 1, 3]` se tient droit.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> Remarque : `Prism` n'est qu'un `Cube` redimensionné selon les trois côtés ; `dimensions` est ordonné `[x, y, z]` (z est vertical), donc ne les intervertissez pas. Passer `[1, 1, 1]` donne un `Cube` de longueur d'arête 1.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

Une spécialisation de `Sphere` : une petite sphère à faible résolution servant à marquer un point dans l'espace 3D (l'analogue 3D du `Dot` 2D).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | centre de la sphère ; **accepte** `[x, y, z]` ou un vecteur de direction comme `UR` |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | rayon ; **accepte** tout nombre positif, l'exemple utilise `0.4` / `0.5` pour qu'il soit plus facile à voir |
| `color` | `ParsableManimColor` | `WHITE` | couleur |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | nombres d'échantillons u/v ; plus ils sont grands, plus c'est lisse et plus c'est lent ; l'exemple utilise `(4, 2)` pour contraster l'aspect facetté |
| `**kwargs` | `Any` | — | transmis à `Sphere` |

#### Exemple : variations de `Dot3D`

Trois sphères agrandies : une grande rouge marque un point, et deux vertes comparent la qualité de lissage entre la très faible résolution `(4, 2)` et la résolution par défaut `(8, 8)`.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # grande sphère rouge marquant un point 3D
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # très faible résolution : facettes nettes
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # par défaut (8, 8) : un peu plus lisse
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place trois sphères agrandies dans l'espace 3D.

- Une grande sphère rouge en haut à droite (`radius=0.5`) montrant comment marquer un point par ses coordonnées.
- Une sphère verte en bas à gauche, avec `resolution=(4, 2)`, comportant très peu de faces et des facettes nettes.
- Une sphère verte en bas à droite, avec la valeur par défaut `(8, 8)`, nettement plus lisse.

L'orbite de 90° montre les « bords polygonaux » de la sphère à faible résolution à côté de la surface lisse de celle à haute résolution.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> Remarque :
>
> - La valeur par défaut `radius=0.08` de `Dot3D` est très petite ; le clip l'agrandit à 0,4–0,5 uniquement pour qu'elle soit visible. Lorsque vous marquez de vrais points, choisissez le rayon en fonction de l'échelle de la scène.
> - Plus la `resolution` est faible, moins le temps de rendu est long ; pour un simple marquage, la valeur par défaut suffit telle quelle.

---

Voir aussi : [Objets 3D de base (2)](01b-Objets-3D-de-base-2-segments-de-droite-flèches-et-solides-de-révolution.md) · [Surfaces](02-Surfaces-3D-Surface-Sphere-Torus.md)