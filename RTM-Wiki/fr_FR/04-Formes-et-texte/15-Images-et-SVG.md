# Images et SVG

Les classes d'entrée pour insérer des photos bitmap et des fichiers vectoriels SVG dans une scène. Un exemple par classe, et chaque exemple modifie une fois chacun des **paramètres renseignables** de cette classe (`ImageMobjectFromCamera` et `VMobjectFromSVGPath` étaient auparavant « non filmés séparément » et ont désormais été ajoutés).

> **Trois pièges faciles à éviter (tous vérifiés dans les exemples, identiques sur les deux moteurs)**
> 1. Le nom de classe est **`ImageMobject`** (`m` minuscule), et non le `ImageMObject` des anciennes documentations ; `real_time_manim` exporte `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` et `Camera` au niveau supérieur ; `AbstractImageMobject` n'est **pas** au niveau supérieur et doit être importé depuis `manim.mobject.types.image_mobject` (en général, on ne le construit pas directement).
> 2. `SVGMobject(..., svg_default={...})` est la **totalité** de la table de styles par défaut : chaque clé doit être présente (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), et une clé manquante donne `KeyError: 'color'`.
> 3. `VMobjectFromSVGPath(path_obj, ...)` attend un **`svgelements.Path` déjà analysé** (`se.Path("M 0 0 L 2 0 L 2 2 Z")`) ; passer directement une chaîne `d` lève `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` — le `str` écrit dans l'ancien tableau de la page est incorrect.

## Paramètres

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | required | chemin d'image (png/jpg…) ou tableau de pixels ; l'exemple utilise `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` |
| `scale_to_resolution` | `int` | `1080` | hauteur de résolution cible à laquelle l'image est mise à l'échelle ; réglez-la sur `120` avec `NEAREST` et elle se pixellise nettement |
| `invert` | `bool` | `False` | inversion des couleurs (courante pour les scans/images à fond sombre) |
| `image_mode` | `str` | `'RGBA'` | mode de pixels (`'RGBA'` avec canal alpha, `'RGB'` sans) |

Méthodes : `set_opacity(alpha)`, `get_pixel_array()` (renvoie un tableau `uint8` de forme `(H, W, 4)`), `set_resampling_algorithm(algorithm)`.

#### Exemple : défaut / basse résolution + NEAREST / `invert` / `set_opacity` + `image_mode` / lecture du tableau de pixels

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre
        photo = os.path.join(ASSETS, "demo_photo.png")   # le paramètre "filename_or_array" : le chemin de l'image

        # —— défaut : scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution réduit + rééchantillonnage NEAREST : pixellisation ——
        b = ImageMobject(photo, scale_to_resolution=120)   # le paramètre "scale_to_resolution"
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # la méthode "set_resampling_algorithm"
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True : inverser les couleurs ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode : superposer en semi-transparence sur une autre ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # la méthode "set_opacity(alpha)"
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array : afficher la forme du tableau de pixels comme lecture ——
        arr = d.get_pixel_array()   # la méthode "get_pixel_array()"
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : ImageMobjectFromCamera —— utiliser l'image de la caméra comme image
```

Ce que fait ce code : le même fichier rendu cinq fois.

- Le premier utilise la valeur par défaut (`scale_to_resolution=1080`).
- Le deuxième réduit la résolution à 120 et passe l'algorithme de rééchantillonnage à `NEAREST`, ce qui donne un aspect de mosaïque une fois agrandi.
- Le troisième est `invert=True`, ce qui inverse toutes les couleurs.
- Le quatrième est `image_mode='RGB'` avec `set_opacity(0.5)`, superposé en semi-transparence à une autre copie de la même image, de sorte que l'on voit celle du dessous par transparence.
- Enfin, la forme et le dtype de `get_pixel_array()` sont affichés comme lectures.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> Remarque : `scale_to_resolution` détermine « jusqu'à quel point les pixels sont réduits au chargement », tandis que la taille à laquelle l'image apparaît à l'écran est décidée par `.scale()`/`.set(height=…)` ; la mosaïque n'est visible que lorsque les deux sont petits, c'est pourquoi l'exemple réduit délibérément les deux dimensions.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `camera` | `Camera` | required | la caméra source ; dans une scène, c'est `self.camera`, et vous devez d'abord appeler `capture_mobject(...)` pour capturer l'image dans `pixel_array` avant qu'il n'y ait du contenu |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | le style par défaut du cadre extérieur ; l'exemple donne un cadre jaune épais `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

Méthodes : `add_display_frame(**kwargs)` (ajoute/modifie le cadre extérieur par la suite ; les kwargs remplacent `default_display_frame_config`), `get_pixel_array()`.

#### Exemple : `capture_mobject` + le cadre du constructeur + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— placer d'abord quelques objets dans la scène, puis les « photographier » avec la caméra ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # dessiner ces trois objets dans le tableau de pixels de la caméra

        # —— default_display_frame_config : spécifier le style du cadre à la construction ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # les paramètres "camera / default_display_frame_config"
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # le cadre est un cadre jaune épais

        # —— add_display_frame : ajouter le cadre par la suite (peut remplacer le style) ——
        img2 = ImageMobjectFromCamera(self.camera)   # le paramètre "camera"
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # la méthode "add_display_frame(**kwargs)"
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : AbstractImageMobject —— les trois méthodes du tableau de pixels ===
```

Ce que fait ce code : il place d'abord trois objets dans la scène (un carré, un triangle, un point) et utilise `self.camera.capture_mobject(...)` pour les « photographier » dans la caméra. Ensuite, la même image de caméra est transformée en deux objets image — celui de gauche reçoit un cadre jaune épais à la construction (`default_display_frame_config`), et celui de droite utilise le cadre par défaut, puis `add_display_frame(stroke_color=TEAL, buff=0.1)` le remplace ensuite par un cadre turquoise.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> Remarque : il prend le `pixel_array` de la caméra à ce **moment**, donc l'ordre est « placer les objets → `capture_mobject` → puis construire l'objet image » ; modifier la scène par la suite ne réécrit pas cette image (c'est un instantané statique).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | required | hauteur de résolution cible (la classe concrète `ImageMobject` renseigne `1080` pour vous) |
| `pixel_array_dtype` | `str` | `'uint8'` | type du tableau de pixels ; l'exemple écrit `"uint8"` et l'affiche comme lecture |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | l'algorithme de rééchantillonnage utilisé lors de la mise à l'échelle ; l'exemple compare `Image.Resampling.BICUBIC` à `NEAREST` |

**Ne le construisez pas directement** (c'est une classe de base abstraite et elle n'est pas non plus exportée au niveau supérieur) : lorsque vous vous intéressez au tableau de pixels et au rééchantillonnage, utilisez ses méthodes — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### Exemple : `NEAREST` + `set_color` + une comparaison `BICUBIC`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— une classe de base abstraite ne se construit pas directement : prenez une instance concrète et utilisez ses méthodes ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # les paramètres "scale_to_resolution / pixel_array_dtype"
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # la méthode "set_resampling_algorithm"
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # la méthode "get_pixel_array()"
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color : teinter l'ensemble ——
        img.set_color(RED)   # la méthode "set_color(color)"
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— la même image avec un autre algorithme de rééchantillonnage (BICUBIC) : bords plus lisses ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # le paramètre "resampling_algorithm"
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : SVGMobject —— fichiers vectoriels ===============================
```

Ce que fait ce code : il utilise une instance d'`ImageMobject` pour démontrer l'interface de la classe de base.

- D'abord, `scale_to_resolution=200` et `pixel_array_dtype="uint8"` sont fournis, avec le rééchantillonnage `NEAREST`, et le dtype/la forme de `get_pixel_array()` sont lus une fois et affichés en dessous.
- Ensuite, `set_color(RED)` teinte toute l'image.
- À droite, la même image est placée mais avec `resampling_algorithm=BICUBIC`, et ses bords sont plus lisses que ceux de celle de gauche.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> Remarque : `set_color()` « dépose une couche de couleur » sur toute l'image (une multiplication), et non un remplacement de palette ; pour les fondus d'apparition/disparition, `set_opacity()` est plus naturel.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | chemin du fichier SVG (l'exemple utilise `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg`) |
| `should_center` | `bool` | `True` | détermine si la forme doit être déplacée vers l'origine et centrée ; `False` conserve l'origine des coordonnées du fichier |
| `height` | `float \| None` | `2` | la hauteur après chargement (l'exemple utilise `1.1`, `1.5`) |
| `width` | `float \| None` | `None` | mise à l'échelle par la largeur (choisissez l'un entre `height` et `width` ; l'exemple utilise `2.2`) |
| `color` | `ManimColor \| None` | `None` | une couleur unique pour tout (le remplissage et le contour changent tous les deux) ; l'exemple utilise `WHITE` |
| `opacity` | `float \| None` | `None` | opacité globale ; l'exemple utilise `0.6` |
| `fill_color` | `ManimColor \| None` | `None` | couleur de remplissage ; l'exemple utilise `TEAL` |
| `fill_opacity` | `float \| None` | `None` | opacité du remplissage ; l'exemple utilise `0.8` |
| `stroke_color` | `ManimColor \| None` | `None` | couleur de contour ; l'exemple utilise `ORANGE` |
| `stroke_opacity` | `float \| None` | `None` | opacité du contour ; l'exemple utilise `1.0` |
| `stroke_width` | `float \| None` | `None` | largeur du contour ; l'exemple utilise `8` |
| `svg_default` | `dict \| None` | `None` | la **totalité** de la table de styles par défaut (chaque clé doit être présente, sinon `KeyError: 'color'`) ; en général, les paramètres `fill_*`/`stroke_*` ci-dessus sont plus faciles |
| `path_string_config` | `dict \| None` | `None` | le config transmis à l'analyse de chaque chemin (par ex. `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | réutiliser le cache d'analyse pour le même fichier ; désactivez-le lors de la comparaison de dessins |

Renvoie un `SVGMobject` (ses sous-objets sont les chemins individuels, chacun pouvant être recoloré/animé) ; `Text` est lui-même une sous-classe de celui-ci.

#### Exemple : défaut / `height` + `color` / `width` / `should_center` / l'ensemble remplissage-et-contour / `svg_default` / recolorer chemin par chemin

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # le paramètre "file_name"

        # —— défaut : height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color : changer seulement la hauteur et unifier la couleur ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # les paramètres "height / color"
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width : mise à l'échelle par la largeur (choisissez l'un entre height et width) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # le paramètre "width"
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False : plus centré (l'origine reste à l'origine du fichier) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # le paramètre "should_center"
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— l'ensemble remplissage/contour + opacité ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # les paramètres "opacity / fill_* / stroke_* / use_svg_cache"
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config : remplacer les styles par défaut à l'intérieur du fichier ——
        # svg_default est la **totalité** de la table de styles par défaut (chaque clé doit être présente ; une seule manquante et c'est une KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # les paramètres "svg_default / path_string_config"
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— les sous-objets sont les chemins individuels : vous pouvez les recolorer un par un ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # le premier chemin (l'étoile)
        i7[1].set_color(GREEN)   # le second chemin (le cercle)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 5 : VMobjectFromSVGPath —— données de chemin sous la main =================
```

Ce que fait ce code : sept prises de la même icône.

- Défaut : hauteur 2, centrée.
- `height=1.1` avec `color=WHITE`.
- `width=2.2`.
- `should_center=False` : on voit qu'elle n'est pas ramenée à l'origine.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` fournis ensemble, avec `use_svg_cache=False`.
- `svg_default` reçoit une table de styles complète (remplissage rouge, contour jaune), avec `path_string_config`.
- Enfin, `i7[0]` (l'étoile) et `i7[1]` (le cercle) sont teintés en violet et en vert, ce qui prouve que les sous-objets sont les chemins individuels.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> Remarque : `color` remplace à la fois le remplissage et le contour ; donc si vous voulez un remplissage et un contour de couleurs différentes, n'utilisez pas `color`, utilisez `fill_color` + `stroke_color` ; une fois `svg_default` fourni, il **remplace** l'ensemble des styles par défaut (il n'est pas fusionné), c'est pourquoi l'exemple écrit les sept clés.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | required | un objet chemin **déjà analysé** : `se.Path("M 0 0 L 2 0 L 2 2 Z")` ; passer une `str` lève `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` |
| `long_lines` | `bool` | `False` | comment les longs segments droits sont découpés (l'exemple utilise `True`) |
| `should_subdivide_sharp_curves` | `bool` | `False` | subdiviser aux angles vifs (l'exemple utilise `True`) |
| `should_remove_null_curves` | `bool` | `False` | supprimer les segments de longueur nulle (l'exemple utilise `True` ; deux points dupliqués sont délibérément insérés dans le chemin) |

Chaque feuille de glyphe de `Text` / `MathTex` est un objet de ce type (elle est donc en fait rendue couramment depuis le début) ; vous n'avez besoin d'en construire un vous-même que lorsque « vous n'avez que les données `d` sous la main et aucun fichier SVG ».

#### Exemple : un triangle / `long_lines` / les trois interrupteurs / un `d` copié depuis un fichier SVG

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— path_obj doit être un svgelements.Path déjà analysé (passer directement une chaîne lève une exception) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # le paramètre "path_obj"
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines : comment les longs segments droits sont découpés ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # le paramètre "long_lines"
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves : subdiviser aux angles vifs ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # le paramètre "should_subdivide_sharp_curves"
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves : supprimer les segments de longueur nulle ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # le paramètre "should_remove_null_curves"
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— un d copié depuis un fichier SVG peut être utilisé de la même manière ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # maintenir pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre chaînes `d` sont passées à `se.Path(...)` pour être analysées, puis fournies à `VMobjectFromSVGPath`.

- Triangle : l'utilisation la plus basique.
- Un chemin avec une courbe : associé à `long_lines=True`.
- Carré : associé à `should_subdivide_sharp_curves=True`.
- Un chemin avec des points dupliqués : associé à `should_remove_null_curves=True`.

Enfin, le `d` de l'étoile est copié depuis `demo_icon.svg` et dessiné de la même manière.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> Remarque : les commentaires sur les trois interrupteurs `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` indiquent « seulement effectifs avec le moteur de rendu OpenGL » — sur les chemins non OpenGL, leur passage ne **lève pas** d'erreur, la forme ne change simplement pas, et l'exemple les dessine tous pour faciliter la comparaison.

---

Voir aussi : [Text](08-Texte.md) · [Accolades](16-Annotations-d-accolades.md) · [Conteneurs et regroupement](06-Conteneurs-VGroup-et-regroupement.md)