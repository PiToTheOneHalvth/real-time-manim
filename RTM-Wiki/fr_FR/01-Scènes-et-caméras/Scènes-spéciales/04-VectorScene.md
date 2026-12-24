# VectorScene

Une scène d'enseignement d'algèbre linéaire pour dessiner des vecteurs, écrire des coordonnées et étiqueter les vecteurs de base sur un plan de nombres ; pour le jeu de transformation de grille, voir [LinearTransformationScene](05-LinearTransformationScene.md). Lors des tests RTM, toutes les méthodes dotées d'une animation jouable fonctionnent.

D'abord, une condition préalable générale : le plan retourné par `add_plane()` n'est **pas** automatiquement attaché à `self.plane`, tandis que `get_vector` / `add_vector` doivent lire `self.plane`.

Ainsi, chaque `add_plane` des exemples est immédiatement suivi de `self.plane = plane` pour l'attacher à la main, et votre propre code devrait faire de même.

## Paramètres

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | largeur de contour des vecteurs de base (les `i_hat` / `j_hat` construits par `get_basis_vectors`) ; **accepte** des nombres positifs, les exemples comparent `6.0` et `2.0`, plus la valeur est petite, plus c'est fin |
| `**kwargs` | `Any` | — | transmis à `Scene.__init__` (`random_seed` et ainsi de suite, voir [Bases des scènes](../Scènes/01-Bases-de-la-scène.md)) |

> **Retours** : aucun (construit une instance).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | avec `True`, joue l'entrée de dessin de la grille / des axes avec `Create` (en interne `self.play`, donc sous RTM, définissez d'abord `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | `add_axes` uniquement : couleur des axes, **accepte** n'importe quelle couleur |
| `**kwargs` | `Any` | — | `add_plane` uniquement : transmis à `NumberPlane` (par ex. `x_range`, `y_range`) |

> **Retours** : `add_plane` retourne un `NumberPlane` (pensez à faire `self.plane = ...` à la main), `add_axes` retourne `Axes`.

#### Exemple : modification des paramètres du constructeur et de `add_plane`

La même scène exécutée deux fois en ne changeant que le paramètre de constructeur `basis_vector_stroke_width` : on `Create` d'abord la grille, puis on passe au dessin des axes, et enfin on affiche les vecteurs de base pour voir la différence de largeur de contour.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende supérieure sans dépenser de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # les sous-classes l'abaissent pour voir les vecteurs de base devenir plus fins
    TAG = ""       # les sous-classes renseignent le nombre de largeur de contour pour le titre

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # transmet "basis_vector_stroke_width" à VectorScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # add_plane / add_axes appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        cap = Text("", font_size=28, color=YELLOW)   # texte de la légende supérieure (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre vers le haut de l'image
        self.add(cap)   # l'ajoute à la scène

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # dessine le plan quadrillé avec Create
        self.plane = plane   # get_vector / add_vector lisent tous deux self.plane, donc attachez-le à la main
        win.play(Wait(1.2))   # pause de 0,6 s

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # retire la grille
        self.add_axes(animate=True, color=WHITE)   # dessine les axes avec Create
        win.play(Wait(0.9))   # pause de 0,5.5 s

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # affiche i_hat / j_hat à l'écran, à la largeur de contour du constructeur
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM




```

Ce que fait ce code : le premier extrait (largeur de contour 6.0) utilise `add_plane(animate=True)` pour `Create` la grille et l'attache à la main à `self.plane`, puis, après avoir retiré la grille, dessine les axes avec `add_axes(animate=True, color=WHITE)`, et enfin affiche les `i_hat`/`j_hat` par défaut — l'épaisseur des vecteurs de base est le paramètre du constructeur. Le second extrait est identique mot pour mot, à part la largeur de contour qui vaut `2.0`, et les deux extraits sont assemblés en une seule vidéo pour comparaison.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> Remarque : n'oubliez pas `self.plane = plane` (`get_vector` / `add_vector` / `label_vector` le lisent tous). Une fois que `add_axes` a dessiné les axes, l'exemple fait délibérément `self.remove(plane)` avant de les dessiner, pour que les deux étapes ne se chevauchent pas dans l'image. `basis_vector_stroke_width` n'affecte que `get_basis_vectors()` (et les vecteurs de base automatiquement affichés au démarrage de la scène), pas la largeur de contour des axes.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | le vecteur : une liste de coordonnées `[2, 1]` ou un objet `Arrow` déjà prêt |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | couleur du vecteur, **accepte** n'importe quelle couleur |
| `animate` | `bool` | `True` | s'il entre avec `GrowArrow` (en interne `self.play`, donc sous RTM, définissez d'abord `self.play = win.play`) |
| `numerical_vector` | `Vector3DLike` | — | `get_vector` uniquement : construit un `Arrow` à partir des coordonnées |
| `**kwargs` | `Any` | — | transmis à `Arrow` / à l'animation |

> **Retours** : les deux retournent un `Arrow` ; `add_vector` l'ajoute à la scène et l'enregistre dans `moving_vectors`, tandis que `get_vector` **ne fait que le construire et ne l'ajoute pas** — c'est à vous de décider quand faire `self.add`.

#### Exemple : modification de `add_vector` / `get_vector`

Sur une même grille : `add_vector` ajoute un vecteur jaune qui entre automatiquement, tandis que `get_vector` en construit un autre que vous ajoutez à la main avec `self.add`.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende supérieure sans dépenser de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # add_vector appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        cap = Text("", font_size=28, color=YELLOW)   # texte de la légende supérieure (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre vers le haut de l'image
        self.add(cap)   # l'ajoute à la scène
        plane = self.add_plane(animate=False)   # affiche la grille directement à l'écran
        self.plane = plane   # get_vector / add_vector lisent tous deux self.plane, donc attachez-le à la main

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # construit le vecteur à partir des coordonnées, en entrant avec GrowArrow
        win.play(Wait(1.5))   # pause de 0,8 s

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # construit seulement l'Arrow : non ajouté à la scène, non enregistré
        self.add(arrow)   # décidez vous-même quand l'ajouter
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : après avoir affiché la grille à l'écran et l'avoir attachée à `self.plane`, il appelle d'abord `add_vector([2, 1], animate=True)` — construit une flèche jaune à partir des coordonnées et la fait pousser avec `GrowArrow` ; ensuite `get_vector([-2, 1])` ne construit qu'un objet flèche blanc, et rien ne change dans la scène tant que `self.add(arrow)` n'est pas appelé à la main, moment où elle apparaît. À la fin, deux vecteurs se tiennent côte à côte dans une même image, montrant directement la différence entre les deux méthodes sur le thème « ajoute-t-il, joue-t-il ».

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> Remarque : `animate` de `add_vector` vaut `True` par défaut (`get_vector` ne joue aucune animation) ; pour « construire d'abord, afficher ensuite », utilisez `get_vector` + votre propre `self.add`. `color` ne prend effet que lorsque vous passez des coordonnées (plutôt qu'un `Arrow` déjà prêt). Les deux méthodes lisent `self.plane`, alors n'oubliez pas de l'attacher à la main.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | le vecteur à étiqueter / pour lequel écrire les coordonnées (un `Arrow` déjà dans la scène) |
| `label` | `ManimTextLabel \| str` | — | contenu de l'étiquette ; **un caractère unique est composé comme une lettre avec une flèche** (le `v` de l'exemple), plusieurs caractères sont disposés horizontalement comme d'habitude |
| `animate` | `bool` | `True` | `label_vector` uniquement : s'il entre avec `Write` (en interne `self.play`, donc sous RTM, définissez d'abord `self.play = win.play`) |
| `at_tip` | `bool` | `False` | `get_vector_label` uniquement : place l'étiquette à la pointe de la flèche |
| `direction` | `str` | `"left"` | `get_vector_label` uniquement : de quel côté du vecteur la placer, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | `get_vector_label` uniquement : s'il faut l'incliner selon la direction du vecteur |
| `color` | `ParsableManimColor \| None` | `None` (suit le vecteur) | `get_vector_label` uniquement : couleur de l'étiquette |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | `get_vector_label` uniquement : échelle de l'étiquette, l'exemple utilise `1.0` |
| `**kwargs` | `Any` | — | transmis à `Matrix` / à la création de l'étiquette / à l'animation |

> **Retours** : `write_vector_coordinates` retourne une `Matrix` (une matrice colonne, également ajoutée à la couche de premier plan) ; `label_vector` / `get_vector_label` retournent un mobject d'étiquette — le premier joue une animation et l'enregistre, le second **ne fait que le construire**, donc ajoutez-le vous-même avec `self.add`.

#### Exemple : modification de `write_vector_coordinates` / `label_vector`

Un vecteur fait trois choses successivement : écrire la matrice colonne `[2, 1]`, poser une étiquette avec `label_vector` (un caractère unique composé comme une lettre avec une flèche), et construire une autre étiquette à la pointe avec `get_vector_label` puis l'ajouter à la main.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende supérieure sans dépenser de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # plusieurs méthodes ci-dessous appellent self.play en interne, donc reliez-le d'abord à la fenêtre
        cap = Text("", font_size=28, color=YELLOW)   # texte de la légende supérieure (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre vers le haut de l'image
        self.add(cap)   # l'ajoute à la scène
        plane = self.add_plane(animate=False)   # affiche la grille directement à l'écran
        self.plane = plane   # add_vector lit self.plane, donc attachez-le à la main
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # il vous faut d'abord un objet vecteur

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # écrit la matrice colonne [2, 1] et l'enregistre dans la couche de premier plan
        win.play(Wait(1.5))   # pause de 0,8 s

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # écrit une étiquette à côté du vecteur avec Write ; un caractère unique est composé comme la lettre fléchée v
        win.play(Wait(1.5))   # pause de 0,8 s

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # construit seulement l'étiquette, ne joue aucune animation ; tous les paramètres sont ici
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # ajoutez-la vous-même à la scène
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il ajoute d'abord un vecteur jaune `[2, 1]`, puis fait apparaître trois annotations successivement.

- (1) `write_vector_coordinates(v)` écrit la matrice colonne `★[2, 1]` à côté du vecteur
- (2) `label_vector(v, "v")` utilise `Write` pour écrire une étiquette à côté du vecteur, et le caractère unique `v` est composé comme une lettre avec une flèche
- (3) `get_vector_label(v, "w", at_tip=True, ...)` ne construit qu'un `w` vert à la pointe de la flèche, qui apparaît une fois que vous l'avez ajouté à la main avec `self.add`

Les trois annotations finissent par partager l'écran.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> Remarque : `label_vector` joue une animation (`animate=True` par défaut), donc sous RTM, écrivez d'abord `self.play = win.play` ; `get_vector_label` ne joue aucune animation et est un « constructeur », alors n'oubliez pas `self.add`. La composition en lettre fléchée d'une `label` à caractère unique est une règle de composition amont, pas un problème de rendu.
>
> `at_tip=True` place l'étiquette à la pointe de la flèche — s'il y a aussi une matrice à proximité, les deux se retrouvent assez proches ; pour les espacer, utilisez la valeur par défaut `at_tip=False` + `direction="left"`.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (c'est-à-dire `GREEN_C`) | la couleur de `î` ; **accepte** n'importe quelle couleur, l'exemple remplace par le `GREEN` standard (juste un ton plus soutenu, une différence subtile dans l'image) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (c'est-à-dire `RED_C`) | la couleur de `ĵ` ; l'exemple remplace par `RED` |
| `**kwargs` | `Any` | — | `get_basis_vector_labels` uniquement : transmis à la création de l'étiquette |

> **Retours** : les deux retournent un `VGroup` (ils ne font que le construire et ne l'ajoutent pas à la scène, donc ajoutez-le vous-même avec `self.add`) ; la largeur de contour est décidée par le paramètre de constructeur `basis_vector_stroke_width`.

#### Exemple : modification de `get_basis_vectors`

Sur un même écran, d'abord les vecteurs de base + étiquettes dans les couleurs par défaut (`X_COLOR` / `Y_COLOR`), puis remplacés par `GREEN` / `RED` pour comparaison.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende supérieure sans dépenser de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        cap = Text("", font_size=28, color=YELLOW)   # texte de la légende supérieure (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre vers le haut de l'image
        self.add(cap)   # l'ajoute à la scène
        plane = self.add_plane(animate=False)   # affiche la grille directement à l'écran
        self.plane = plane   # sans rapport avec les vecteurs, juste un arrière-plan

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # par défaut : i_hat vert (X_COLOR), j_hat rouge (Y_COLOR)
        labels = self.get_basis_vector_labels()   # les étiquettes MathTex pour i_hat / j_hat
        self.add(basis, labels)   # les ajoute ensemble à la scène
        win.play(Wait(1.6))   # pause de 0,9 s

        self.remove(basis, labels)   # retire les vecteurs de base aux couleurs par défaut
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # remplace par les GREEN / RED standard de manim (différents des valeurs par défaut)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # réutilise les étiquettes, seules les couleurs ont changé
        win.play(Wait(1.6))   # pause de 0,1.6 s et termine
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : il appelle d'abord `get_basis_vectors()` pour les `î`/`ĵ` aux couleurs par défaut (`GREEN_C`/`RED_C` respectivement) et les affiche à l'écran avec les étiquettes `MathTex` de `get_basis_vector_labels()` ; 0,9 seconde plus tard, il les retire et les remplace par la version avec `GREEN`/`RED` passés explicitement (en réutilisant les étiquettes), puis observe encore 0,9 seconde.

Les deux étapes de couleur ne diffèrent que d'un ton, la comparaison est donc subtile à l'œil — pour une différence bien visible, passez simplement vos propres couleurs (comme `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> Remarque : les valeurs par défaut sont `X_COLOR = GREEN_C` et `Y_COLOR = RED_C`, à un seul ton de `GREEN`/`RED`, donc les deux extraits se ressemblent presque — remplacez par des couleurs fortement contrastées pour une différence évidente. Les deux méthodes ne font que construire et n'ajoutent pas à la scène. Les étiquettes sont des `MathTex` (rendues via le chemin de conversion Typst de RTM), et la largeur de contour est régie uniquement par `basis_vector_stroke_width`.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | les coordonnées à décomposer, par ex. `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | affiche les étiquettes arrondies à des entiers (`-1` au lieu de `-1.0`) ; **accepte** `False` pour voir des étiquettes décimales |
| `clean_up` | `bool` | `True` | restaure la scène ensuite (les lignes de décomposition et la matrice disparaissent automatiquement) |

> **Retours** : le triplet `(matrix, x line, y line)` (la méthode joue elle-même l'animation, donc sous RTM, définissez d'abord `self.play = win.play` ; cette méthode ne prend pas de `run_time`, son rythme est fixé à environ 6 secondes par appel).

#### Exemple : modification de `vector_to_coords`

Une scène qui décompose deux fois de suite : le vecteur entier `[-1, 2]` (`integer_labels=True`) et le vecteur décimal `[1.5, -1]` (`integer_labels=False`).

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # échange instantanément le texte de la légende supérieure sans dépenser de temps d'animation
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        self.play = win.play   # vector_to_coords appelle self.play en interne, donc reliez-le d'abord à la fenêtre
        cap = Text("", font_size=28, color=YELLOW)   # texte de la légende supérieure (contenu échangé plus tard)
        cap.to_edge(UP)   # déplace le titre vers le haut de l'image
        self.add(cap)   # l'ajoute à la scène
        plane = self.add_plane(animate=False)   # affiche la grille directement à l'écran
        self.plane = plane   # sans rapport avec les vecteurs, juste un arrière-plan
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : la première fois, il décompose `[-1, 2]` — un vecteur blanc pousse, puis la ligne verte de la composante x (étiquetée `-1`) et la ligne rouge de la composante y (étiquetée `2`) sont tracées, puis la matrice colonne `[-1, 2]` est écrite, et `clean_up=True` laisse tout disparaître automatiquement.

La seconde fois, il remplace par le vecteur décimal `[1.5, -1]` et désactive `integer_labels`, si bien que les étiquettes affichent `1.5` et `-1.0` (plutôt que `2` et `-1` arrondis). Les deux exécutions montrent la même animation de décomposition selon deux règles d'étiquetage.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> Remarque : `vector_to_coords` joue plusieurs animations à la suite (le vecteur se déploie, les lignes de composantes et les étiquettes sont tracées, puis la matrice colonne est écrite) et **n'a pas de paramètre `run_time`** (la signature est fixe) — chaque appel prend environ 5–6 secondes, donc un clip qui l'appelle deux fois dure un peu plus de 10 secondes, plus la pause finale.
>
> `clean_up=True` retire les lignes de décomposition et la matrice à la fin ; passez `False` pour garder le processus à l'écran.
>
> La direction inverse, `coords_to_vector` (matrice de coordonnées → vecteur), a un bug dans `manim` 0.21 en amont, voir la section suivante.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

Les trois méthodes ont leurs propres bugs dans `manim` 0.21 en amont, et **un rendu simple en ligne de commande plante tout autant** ; ce n'est pas un problème RTM, elles n'ont donc pas de vidéo :

| Méthode | Problème en amont | Statut |
| --- | --- | --- |
| `lock_in_faded_grid` | appelle en interne `renderer.update_frame()` sans l'argument `scene`, avec un commentaire TODO juste là dans la source | inutilisable |
| `coords_to_vector` | `Matrix(vector)` lève `TypeError: 'numpy.float64' object is not iterable` | inutilisable |
| `show_ghost_movement` | construire `VMobject(*Dots)` lève `ValueError` (dans 0.20.1 c'était `Dot object has no attribute 'hex'`) | inutilisable |

Si vous voulez juste l'aspect « grille estompée », utilisez plutôt `add_plane(animate=False)` puis `plane.set_opacity(0.3)` ou similaire ; pour l'aspect « fantôme en mouvement », voyez l'idée d'arc de trajectoire des animations `apply_*` (voir [LinearTransformationScene](05-LinearTransformationScene.md)).

---

Voir aussi : [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-scène-3D.md), [Bases des scènes](../Scènes/01-Bases-de-la-scène.md)