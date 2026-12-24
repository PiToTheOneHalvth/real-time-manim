# Caméra (la caméra de base Cairo)

La caméra de base qui fait discrètement le travail derrière chaque scène : RTM la construit pour vous à partir de la fenêtre, et vous ne la construirez presque jamais à la main. À l’usage courant, seules trois choses sont réellement utilisables : la couleur d’arrière-plan, le test `is_in_frame` et l’ordre de dessin `use_z_index`.

Les paramètres de constructeur restants, ainsi que la moitié « lire les pixels / capturer des images à la main » de l’API, appartiennent au pipeline de pixels Cairo — RTM effectue le rendu avec Vulkan et ne les prend pas en charge (indiqué ci-dessous).

## Paramètres

### class Camera (paramètres du constructeur)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | chemin de l’image d’arrière-plan ; **non pris en charge** : les images d’arrière-plan relèvent de la composition de pixels Cairo, que le rendu vectoriel de RTM ne reconnaît pas |
| `frame_center` | `Point3D` | `ORIGIN` | centre de l’image ; **déconseillé de modifier** : CE décale l’image avec ce paramètre, tandis que l’image de RTM reste fixée au centre (il ne change que le centre utilisé par le test `is_in_frame`), donc les deux moteurs diffèrent |
| `image_mode` | `str` | `"RGBA"` | mode de pixels ; **non pris en charge** (réservé au tableau de pixels ; RTM n’a pas de `pixel_array`) |
| `n_channels` | `int` | `4` | nombre de canaux de pixels ; **non pris en charge**, comme ci-dessus |
| `pixel_array_dtype` | `str` | `"uint8"` | dtype du tableau de pixels ; **non pris en charge**, comme ci-dessus |
| `cairo_line_width_multiple` | `float` | `0.01` | multiple de largeur de trait Cairo ; **non pris en charge** : RTM rastérise lui-même les contours et n’utilise pas ce facteur |
| `use_z_index` | `bool` | `True` | faut-il dessiner trié par `z_index` ; **accepte** `True`/`False`, effectif dans les deux moteurs (modifier l’attribut à l’exécution fonctionne aussi, voir exemple 3) |
| `background` | `PixelArray \| None` | `None` | tableau de pixels d’arrière-plan initial ; **non pris en charge**, réservé au tableau de pixels |
| `pixel_height` | `int \| None` | `None` → prend `config` | hauteur en pixels enregistrée par la caméra Cairo ; **ne décide pas de la sortie RTM** : la hauteur de sortie vient de `MLWindow(w, h)` / du `height=` de l'enregistreur (1080 par défaut), donc la modifier ne change pas l'image |
| `pixel_width` | `int \| None` | `None` → prend `config` | largeur en pixels enregistrée par la caméra Cairo ; de même, la largeur de sortie vient de `MLWindow(w, h)` (1920 par défaut) |
| `frame_height` | `float \| None` | `None` → prend `config` | hauteur logique de l'image (8.0 par défaut) ; **déconseillé de modifier** : les coordonnées suivent l'image de `config`, et les paramètres du constructeur n'atteignent de toute façon pas la caméra |
| `frame_width` | `float \| None` | `None` → prend `config` | largeur logique de l'image (14.222 par défaut, mise à jour d'après le rapport d'aspect en pixels de `MLWindow`) ; comme ci-dessus |
| `frame_rate` | `float \| None` | `None` → prend `config` | fréquence d'images enregistrée par la caméra Cairo ; **ne décide pas de la sortie RTM** : la fréquence vient de `MLWindow(..., fps=)` / du `fps=` de l'enregistreur (60 par défaut) |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | couleur d’arrière-plan ; toute couleur est acceptée, mais le paramètre du constructeur ne peut pas passer (voir ci-dessous), la propriété est donc plus directe (exemple 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | opacité d’arrière-plan 0–1 ; lisible et modifiable, mais la sortie ne change pas (exemple 1) |
| `**kwargs` | `Any` | — | paramètres nommés supplémentaires (listés dans la signature) |

**Renvoie** : rien (construit une instance). Chaque paramètre qui vaut `None` prend automatiquement la valeur de même nom dans `config`.

Pourquoi cette section n’a pas de vidéo : `Scene` ne stocke que la **classe** `camera_class`, et le moteur de rendu construit la caméra avec un appel `camera_class()` sans argument — les paramètres du constructeur ne peuvent tout simplement pas passer (pour les transmettre, il faut utiliser `functools.partial(Camera, ...)` ou une sous-classe redéfinissant les valeurs par défaut).

Et aucun de ces paramètres ne mérite l’effort :

- les paramètres du pipeline de pixels, que RTM n’utilise pas du tout ;
- les deux liés à l’arrière-plan — modifiez directement la propriété (exemple 1) ;
- `use_z_index` — modifier l’attribut à l’exécution fonctionne tout aussi bien (exemple 3).

### Camera.background_color / Camera.background_opacity (propriétés)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | l’affectation reconstruit immédiatement l’arrière-plan ; **accepte** toute chaîne de couleur ou constante (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1 ; **lisible et modifiable, mais l’image de sortie ne change pas** — la vidéo ne stocke que du RGB, sans canal alpha |

**Renvoie** : l’accesseur en lecture renvoie `ManimColor` / `float` ; l’accesseur en écriture ne renvoie rien, et l’affectation prend effet immédiatement (pas besoin d’attendre l’animation de l’image suivante).

#### Exemple : background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #un carré bleu comme référence
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #légende en haut
        self.add(sq, cap)   #ajoute le carré et la légende à la scène
        win.play(FadeIn(sq), run_time=1.0)   #le carré apparaît en fondu : à ce stade, l’arrière-plan est encore le noir par défaut
        win.play(Wait(0.9))   #maintient 0.9 s
        self.camera.background_color = "#1E3A5F"   #change la couleur d’arrière-plan : l’affectation prend effet immédiatement
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #remplace le texte de la légende par la couleur d’arrière-plan
        win.play(Wait(1.5))   #maintient 1.5 s pour voir l’arrière-plan bleu marine
        self.camera.background_opacity = 0.6   #change l’opacité d’arrière-plan : lisible et modifiable
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #relit l’opacité : la sortie est un MP4 opaque
        self.add(info)   #ajoute la lecture à la scène
        win.play(Wait(1.6))   #maintient 1.6 s : l’image ne s’estompe pas
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il affiche d’abord un carré bleu ; à ce stade, l’arrière-plan est encore le noir par défaut de manim.

Ensuite, la simple ligne `self.camera.background_color = "#1E3A5F"` fait passer l’arrière-plan au bleu marine — aucune animation n’est nécessaire ; l’image change dès que l’affectation a lieu, et vous voyez clairement l’arrière-plan changer de couleur dans la vidéo.

Ensuite, il écrit `background_opacity = 0.6` et affiche la valeur courante à l’écran : la valeur est lisible et modifiable, mais la sortie est un MP4 opaque (RGB uniquement), donc l’image de la seconde moitié ne bouge pas.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> Remarque :
>
> - la couleur d’arrière-plan peut être changée à tout moment et prend effet immédiatement, donc une « transition par changement de couleur » ne nécessite aucune animation supplémentaire.
> - `background_opacity` n’est qu’un nombre enregistré sur la caméra et il est ignoré à l’export de la vidéo — pour un effet translucide, réglez `fill_opacity` sur le mobject lui-même, et n’attendez pas que l’arrière-plan s’estompe.
> - `MLWindow(w, h)` produit exactement la taille demandée ; une combinaison valide mais non testée imprime une ligne d’indication, et une taille hors limites lève `OutputFormatError`.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l’objet à tester ; **accepte** n’importe quel mobject (ses enfants ne sont pas comptés séparément) |

**Renvoie** : `bool`. Un test purement mathématique sur les limites du viseur : si l’objet entier est hors écran, il renvoie `False`, et **le simple fait d’en montrer une infime partie compte comme `True`** (avec RTM, le viseur suit l’image courante : par défaut 1920×1080 correspond à 14.222×8, `config.frame_width` évolue avec le rapport d’aspect de `MLWindow(w, h)`, centre `ORIGIN` ; avec `MovingCamera`, il est calculé à partir de son `frame`).

#### Exemple : is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #le carré au milieu de l’écran : à l’intérieur du viseur
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #le cercle éloigné : à l’extérieur du viseur
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #légende en haut
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #première série de lectures : carré True, cercle False
        self.add(near, far, cap, info)   #ajoute les quatre objets à la scène
        win.play(FadeIn(near), run_time=1.0)   #le carré apparaît en fondu
        win.play(Wait(1.0))   #maintient 1.0 s
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #pousse le carré hors du viseur
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #deuxième série de lectures : le carré devient False
        win.play(Wait(1.6))   #maintient 1.6 s et termine
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il place un carré au milieu de l’écran et un cercle très loin à droite (si loin qu’il est totalement invisible), puis affiche une première série de résultats de `is_in_frame` à l’écran — carré `True`, cercle `False` ; ensuite, il fait glisser le carré hors de l’image et refait le test après l’animation, et la lecture passe à `False`.

Le test entier est un calcul purement géométrique qui ne touche pas au rendu, donc l’appeler à n’importe quel moment renvoie instantanément ; il est souvent utilisé pour une logique du type « changer de plan quand un objet quitte l’image ».

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> Remarque :
>
> - le critère est « intersecte-t-il le viseur », et un objet à moitié hors écran renvoie encore `True` ; le cercle placé à `RIGHT * 10` et ajouté à la scène est totalement invisible, ce qui est exactement l’effet de `False` — pas besoin de deviner si quelque chose est à l’écran, il suffit de le lui demander.
> - le viseur d’une `Camera` simple suit l’image courante (par défaut 14.222×8, mis à jour avec le rapport d’aspect de `MLWindow`) ; `frame_center` décale aussi le centre du test (mais l’image ne bouge pas, voir le tableau ci-dessus), donc en cas de doute, ne touchez pas à `frame_center`.

### Camera.use_z_index

**Ce qu’il fait** : indique s’il faut dessiner trié par `z_index`. L’attribut est lisible et modifiable (`True`/`False`), et le modifier prend effet à l’image suivante.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **accepte** `True` (trié par `z_index`, un `z_index` plus grand est dessiné au-dessus) / `False` (dessiné selon l’ordre d’ajout, les ajouts plus récents au-dessus) |

**Renvoie** : rien (une affectation d’attribut ordinaire).

#### Exemple : use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #le carré bleu : ajouté à la scène en premier
        a.z_index = 1   #ordre z élevé : dessiné au-dessus quand use_z_index=True
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #le carré rouge : ajouté à la scène plus tard
        b.z_index = 0   #ordre z faible : dessiné au-dessus uniquement en dessin selon l’ordre d’ajout
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #légende en haut
        self.add(a, b, cap)   #ajoute a puis b à la scène
        win.play(Wait(1.7))   #maintient 1.7 s : bleu au-dessus (dessin trié par z_index)
        self.camera.use_z_index = False   #désactive l’ordre z : passe au dessin selon l’ordre d’ajout
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #remplace le texte de la légende en conséquence
        win.play(Wait(1.7))   #maintient 1.7 s : rouge au-dessus (les ajouts plus récents sont dessinés au-dessus)
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : deux carrés translucides empilés avec un décalage ; le bleu est ajouté en premier mais a `z_index=1`, le rouge est ajouté plus tard mais a `z_index=0`.

Dans la première moitié, `use_z_index=True` (la valeur par défaut), le dessin est trié par `z_index` et la zone de chevauchement montre le bleu au-dessus du rouge ; à mi-parcours, la simple ligne `self.camera.use_z_index = False` désactive l’ordre z et passe immédiatement au dessin selon l’ordre d’ajout, inversant le chevauchement pour mettre le rouge au-dessus du bleu.

La même paire d’objets à la même position ; changer ce seul booléen inverse tout l’empilement.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> Remarque : c’est un attribut d’exécution et la caméra n’a pas besoin d’être reconstruite — les paramètres du constructeur ne peuvent pas entrer dans `Camera` (voir le haut de cette page), donc écrivez simplement `self.camera.use_z_index = False`.
>
> De plus, lorsque deux objets ont le même `z_index`, les deux modes sont exactement identiques (les deux suivent l’ordre d’ajout), donc pour voir une différence, vous devez donner aux objets des valeurs de `z_index` différentes comme dans l’exemple.

### Lectures de pixels et capture manuelle (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects` : les objets à capturer |
| `mobject` | `Mobject` | — | `capture_mobject` : l’objet à capturer |
| `**kwargs` | `Any` | — | transmis à `get_mobjects_to_display`, par exemple `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image` : quand vaut `None`, prend l’image courante |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func` : prend une paire de coordonnées (x,y) et produit un tableau de flottants RGBA à 4 éléments |

**Renvoie** : `capture_mobjects` / `capture_mobject` / `set_background_from_func` ne renvoient rien ; `get_image` renvoie une `PIL.Image.Image`.

**Pas de vidéo** : ces quatre éléments sont des API du pipeline de tableaux de pixels Cairo — ils dessinent l’image dans `camera.pixel_array` et la relisent. RTM utilise le rendu vectoriel Vulkan et va directement à la fenêtre/à l’encodeur après le dessin, donc il n’y a aucun tableau de pixels lisible, et ces appels ne peuvent pas obtenir l’image courante.

Pour « récupérer une image », utilisez `fast_record_scene` pour produire un clip, puis extrayez une image avec ffmpeg.

**Une autre distinction** : le `background_image` de la **caméra** (un paramètre du constructeur) n’est pas pris en charge avec RTM (voir le tableau des paramètres en haut de cette page) ; ce qui est évoqué ici est `Mobject.color_using_background_image`, pour **un mobject** — RTM ne prend que la couleur moyenne de cette image comme couleur de contour de l’objet (`real_time_manim/background_color.py:1-40`), ce qui n’a rien à voir avec « récupérer une image comme arrière-plan » et n’est pas non plus une méthode de capture d’image.

---

Voir aussi : [MovingCamera](02-MovingCamera-la-caméra-mobile.md), [ThreeDCamera](03-ThreeDCamera-la-caméra-3D.md), [MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md), [Notions de base de Scene](../Scènes/01-Bases-de-la-scène.md)
