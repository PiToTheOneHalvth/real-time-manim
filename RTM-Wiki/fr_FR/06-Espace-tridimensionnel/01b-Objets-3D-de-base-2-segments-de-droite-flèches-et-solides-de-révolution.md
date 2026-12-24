# Objets 3D de base (2) : segments de droite, flèches et solides de révolution

En poursuivant depuis la page précédente, cette page couvre le segment de droite 3D épais `Line3D`, la flèche 3D `Arrow3D`, ainsi que les deux solides de révolution `Cone` / `Cylinder` construits à partir d'une surface balayée.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

Un cylindre avec une épaisseur, utilisé comme « ligne » dans l'espace 3D ; `Arrow3D` en est une sous-classe. Les méthodes de classe `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` construisent un segment parallèle/perpendiculaire.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start` | `Point3DLike` ou `Mobject` | `LEFT` | point de départ ; **accepte** `[x, y, z]` ou un autre mobject (son centre est pris automatiquement) |
| `end` | `Point3DLike` ou `Mobject` | `RIGHT` | point d'arrivée |
| `thickness` | `float` | `0.02` | rayon du cylindre (épaisseur de la ligne) ; **accepte** tout nombre positif, l'exemple utilise 0.06 pour qu'il soit plus facile à voir |
| `color` | `ParsableManimColor \| None` | `None` | couleur ; `None` conserve le blanc par défaut |
| `resolution` | `int \| tuple[int,int]` | `24` | int = nombre de points d'échantillonnage ; passer `(u, v)` contrôle aussi le nombre de cases du damier |
| `**kwargs` | `Any` | — | transmis à `Cylinder` (`stroke_width`, `fill_opacity`, …) |

#### Exemple : variations de `Line3D`

Un segment principal jaune plus épais, dessiné pièce par pièce avec `Create`, avec deux segments de référence construits par les méthodes de classe `parallel_to` / `perpendicular_to`, et une orbite de 90° pour montrer la relation spatiale.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre (le Create de cet exemple passe par win.play et ne nécessite aucun câblage)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # segment principal jaune plus épais
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # un segment passant par le point donné, parallèle au segment principal
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # un segment passant par le point donné, perpendiculaire au segment principal
        self.add(para, perp)   # ajouter d'abord les deux segments de référence à la scène
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Create(line), run_time=1.5)   # dessiner le segment principal pièce par pièce
        win.play(Wait(1.0))   # pause de 0,7.0 s pour voir la relation parallèle/perpendiculaire
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place d'abord les deux segments de référence.

- L'un est construit avec `Line3D.parallel_to(segment principal, point=..., length=4)`, passant par le point donné et parallèle au segment principal.
- L'autre est construit avec `perpendicular_to` et est perpendiculaire au segment principal.

Ensuite, `Create` dessine le segment principal jaune pièce par pièce du début à la fin ; après une pause de 1,0 s, il effectue une orbite de 90°, confirmant de côté que la relation parallèle/perpendiculaire des trois segments tient dans l'espace 3D.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> Remarque :
>
> - `Create` fonctionne dans RTM (`Line3D` prend en charge le dessin pièce par pièce).
> - **Testé le 2026-10-17** : dans cet exemple, la seule chose qui a vraiment besoin du câblage `self.play = win.play` est `move_camera` (elle appelle `self.play` en interne, donc sans le câblage l'orbite ne bougera pas) ; `Create` est joué directement via `win.play(Create(...))`, en contournant `Scene.play`, donc il se dessine même sans le câblage.
> - La valeur par défaut `thickness=0.02` est très fine ; le clip l'agrandit à 0.06 pour la rendre visible.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

Une flèche 3D composée d'un fût cylindrique + d'une pointe conique (sous-classe de `Line3D`), utilisée pour les vecteurs d'axe, les directions de force/vitesse ; `get_end()` renvoie les coordonnées de la pointe.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | point de départ |
| `end` | `Point3DLike` | `RIGHT` | point d'arrivée (l'emplacement de la pointe de flèche) |
| `thickness` | `float` | `0.02` | rayon du fût |
| `height` | `float` | `0.3` | hauteur du cône ; **accepte** tout nombre positif |
| `base_radius` | `float` | `0.08` | rayon de la base du cône |
| `color` | `ParsableManimColor` | `WHITE` | couleur de l'ensemble de la flèche |
| `resolution` | `int \| tuple[int,int]` | `24` | nombre d'échantillons du fût |
| `**kwargs` | `Any` | — | transmis à `Line3D`/`Cone` |

#### Exemple : variations de `Arrow3D`

La flèche blanche par défaut est mise en contraste avec une flèche rouge à « grand cône » (`height=0.6`, `base_radius=0.18`), avec une étiquette suiveuse créée à partir des coordonnées de la pointe lues par `get_end()`.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # flèche 3D blanche par défaut
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # flèche rouge : cône plus grand
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # formater les coordonnées de la pointe de flèche dans une étiquette
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # le placer à côté de la pointe de flèche
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        self.add(a, b)   #add the two arrows to the scene
        self.add_fixed_in_frame_mobjects(tip)   #pin labels to the screen: no tilt, never hidden by solids
        tip.move_to([0, -3.1, 0])   #bottom centre
        print("arrow tip:", a.get_end())   # afficher aussi une copie dans la console
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir les deux flèches
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place deux flèches 3D.

- La blanche utilise toutes les valeurs par défaut.
- La rouge épaissit le fût (`thickness=0.08`) et agrandit le cône (`height=0.6`, `base_radius=0.18`), montrant d'un coup d'œil que le cône est réglable indépendamment.

Ensuite, `a.get_end()` relève les coordonnées de la pointe de la flèche blanche et les formate dans une étiquette texte fixée à côté de la pointe (`add_fixed_orientation_mobjects` verrouille uniquement l'orientation, de sorte que le texte fait toujours face à la caméra). Pendant l'orbite de 90°, l'étiquette suit la pointe à travers l'image.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> Remarque : `end` est l'emplacement de la **pointe de flèche**, pas l'extrémité du fût — la pointe conique dépasse donc un peu après `end` (de la hauteur du cône `height`). Pour pointer « de A vers B », passez directement les coordonnées de B comme `end`.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

Un cône défini par un rayon de base et une hauteur (sous-classe de `Surface`), avec le sommet le long de `direction` ; `set_direction()` change l'orientation et `get_start()`/`get_end()` renvoient le centre de la base / le sommet.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | rayon de base ; **accepte** tout nombre positif |
| `height` | `float` | `1` | hauteur de la base au sommet |
| `direction` | `Vector3DLike` | `Z_AXIS` | direction du sommet (le cône est tourné vers celle-ci) |
| `show_base` | `bool` | `False` | faut-il dessiner le disque de base ; **accepte** `True` / `False` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | plage d'azimut ; vous pouvez découper un cône en éventail (par ex. `(0, PI)` pour un demi-tour) |
| `u_min` | `float` | `0` | rayon au sommet (>0 donne un tronc de cône « tronqué ») |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | couleurs du damier ; `False` signifie une couleur unie |
| `**kwargs` | `Any` | — | transmis à `Surface` (`fill_color`, `resolution`, …) |

#### Exemple : variations de `Cone`

À gauche, un cône standard avec le disque de base (`show_base=True`) ; à droite, un cône en éventail découpé par `u_min=0.5` (sommet tronqué) + `v_range=(0, PI)` (seulement un demi-tour).

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        a = Cone(base_radius=1, height=2, show_base=True)   # un cône standard avec le disque de base
        a.shift(LEFT * 2.5)   # le placer à gauche
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # sommet tronqué + seulement un demi-tour
        b.set_color(GREEN)   # recolorer : le paramètre "color=" d'une sous-classe de Surface n'a aucun effet ; appeler set_color après la construction
        b.shift(RIGHT * 2.5)   # le placer à droite
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cones to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la différence de forme
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : à gauche, il place un cône standard avec `show_base=True`, sa base fermée par un disque ; celui de droite change trois choses à la fois :

- `u_min=0.5` aplatit le sommet en un tronc de cône.
- `v_range=(0, PI)` ne génère qu'un demi-tour d'azimut, devenant « un demi-cône découpé ouvert ».
- et il est recoloré en vert avec `.set_color(GREEN)` (le paramètre `color=` n'a aucun effet ; voir la remarque ci-dessous).

Une orbite de 90° sur le côté révèle la section découpée et le sommet aplati.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> Remarque :
>
> - `u_min > 0` tronque le sommet du cône en un tronc de cône, laissant un trou circulaire de rayon `u_min` au sommet.
> - Après le découpage de `v_range`, le cône est « ouvert » et vous pouvez voir directement à l'intérieur.
> - `direction` vaut `Z_AXIS` par défaut (sommet vers le haut) ; passer `RIGHT` le couche sur le côté.
> - Pour recolorer, **n'écrivez pas** `Cone(..., color=GREEN)` — une sous-classe de `Surface` absorbe `color=` pendant la construction avant la génération des faces, donc la couleur n'a aucun effet (comportement amont, identique dans les deux moteurs) ; la forme correcte est d'appeler `.set_color(...)` après la construction (comme dans l'exemple), ou de passer `checkerboard_colors=False, fill_color=...`.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

Un cylindre avec `direction` comme axe central (sous-classe de `Surface`), avec des couvercles en haut et en bas par défaut ; c'est la classe de base de `Line3D`. `set_direction()` et `add_bases()` sont couramment utilisées.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | rayon |
| `height` | `float` | `2` | hauteur le long de l'axe central |
| `direction` | `Vector3DLike` | `Z_AXIS` | direction de l'axe central ; **accepte** des vecteurs de direction tels que `Z_AXIS`, `RIGHT` |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | plage d'azimut ; un demi-cylindre est possible (par ex. `(0, PI)`) |
| `show_ends` | `bool` | `True` | faut-il dessiner les couvercles en haut/en bas ; **accepte** `True` / `False` |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | résolution d'échantillonnage |
| `**kwargs` | `Any` | — | transmis à `Surface` |

#### Exemple : variations de `Cylinder`

À gauche, le cylindre par défaut (avec couvercles en haut et en bas) ; à droite, `show_ends=False` + `v_range=(0, PI)` un demi-tour de paroi + `direction=RIGHT` couché à l'horizontale.

```python
from real_time_manim import (
    ThreeDScene, Line3D, Arrow3D, Cone, Cylinder, Text,
    GREEN, GREY_B, RED, YELLOW, PI,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
    Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # move_camera appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # titre de l'exemple
        self.add_fixed_in_frame_mobjects(title)   # fixer le titre à l'écran
        a = Cylinder(radius=0.8, height=2.5)   # un cylindre par défaut avec des couvercles en haut et en bas
        a.shift(LEFT * 2.5)   # le placer à gauche
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # sans couvercles + un demi-tour de paroi
                     direction=RIGHT)   # rendre l'axe central horizontal
        b.set_color(RED)   # recolorer : le paramètre "color=" d'une sous-classe de Surface n'a aucun effet ; appeler set_color après la construction
        b.shift(RIGHT * 2.5 + UP * 0.4)   # le placer à droite, un peu plus haut
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cylinders to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # définir une vue oblique
        win.play(Wait(1.5))   # pause de 0,8 s pour voir la différence de forme
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # animer une orbite de 90°
        win.play(Wait(1.6))   # pause de 0,1.6 s et fin
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : à gauche se trouve un cylindre avec les valeurs par défaut (`show_ends=True`, couvercles en haut et en bas, un tube plein) ; celui de droite change trois choses :

- `show_ends=False` supprime les couvercles.
- `v_range=(0, PI)` ne garde qu'un demi-tour de paroi, devenant un demi-cylindre en forme d'auge.
- `direction=RIGHT` fait passer l'axe central de la verticale à l'horizontale.

Enfin, `.set_color(RED)` le recolore en rouge. Une orbite de 90° montre l'intérieur de la paroi depuis le côté ouvert.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> Remarque :
>
> - `direction` change la **direction de l'axe central** : après avoir passé `RIGHT`, `height` est mesuré le long de l'axe x, donc ne continuez pas à le traiter comme une hauteur verticale.
> - `Cylinder` est la classe de base de `Line3D`, donc tous les paramètres de `Line3D` (`thickness` est en réalité `radius`) sont hérités d'ici.
> - La recoloration est identique à celle de `Cone` : le paramètre `color=` n'a aucun effet (il est écrasé par les faces du damier, comportement amont) ; appelez `.set_color(...)` après la construction.

---

Voir aussi : [Objets 3D de base (1)](01-Objets-3D-de-base-1-la-classe-de-base-des-faces-et-Cube.md) · [Surfaces](02-Surfaces-3D-Surface-Sphere-Torus.md)