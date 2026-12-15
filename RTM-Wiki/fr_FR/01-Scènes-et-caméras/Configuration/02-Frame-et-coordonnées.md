# Frame et coordonnées

Le **système de coordonnées logique** de l'image : par défaut, il mesure 8.0 de haut et 14.222... de large (= 8×16/9), avec le centre à l'origine — des coordonnées comme `to_edge(UP)` et `[7.11, 0, 0]` sont toutes calculées dans cette zone.

Ce lot de clés sert de **valeurs de référence de mise en page** dans RTM : les lire ne pose pas de problème (les fonctions de mise en page fonctionnent comme d'habitude, et les images des deux moteurs correspondent), mais **leur écriture n'est pas contrôlée** — le rendu d'image de RTM n'est pas garanti identique à celui de ManimCE (le bogue antérieur « les courbes ne se mettent pas à l'échelle avec les lignes droites » a été corrigé le 2026-10-16, mais les deux moteurs les lisent encore à des moments différents, voir les exemples ci-dessous).

Si vous voulez déplacer la caméra, utilisez `self.camera.frame` de `MovingCameraScene` (voir [Scènes spéciales / 01-MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md)).

## Paramètres

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (taille logique du frame)

```python
config.frame_width: float = 14.222222   # largeur logique de l'image ; frame_x_radius = moitié de celle-ci
config.frame_height: float = 8.0        # hauteur logique de l'image ; frame_y_radius = moitié de celle-ci
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | hauteur logique de l'image (unités manim). Lisible : les marges de `to_edge` / `next_to` sont calculées à partir de celle-ci. **Déconseillé en écriture** : CE la lit lors de la construction de la caméra, RTM ne la lit que lors de la conversion du rendu d'image, donc les images des deux moteurs ne sont pas garanties identiques (voir l'exemple ci-dessous ; le bogue où les courbes/lignes droites ne se mettaient pas à l'échelle de façon cohérente a été corrigé le 2026-10-16) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | largeur logique de l'image. Lisible ; **déconseillé en écriture**, idem ci-dessus |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`. L'écrire modifie aussi `frame_height`, même piège que ci-dessus |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`. L'écrire modifie aussi `frame_width`, même piège que ci-dessus |

#### Exemple : frame par défaut

Placez des points rouges aux quatre coins de l'image et mettez un carré et un cercle au milieu : les points rouges touchent exactement les quatre coins du frame, le carré est bien carré et le cercle bien rond — la zone visible est la boîte 14.222×8.0 en 16:9, et la conversion des coordonnées est uniforme et sans distorsion.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        edge_x = 14.222222 / 2   # x du bord droit de l'image : = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # y du bord haut de l'image : = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # étiqueter la taille du frame à l'écran
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # un point rouge à chaque coin : les quatre coins du frame
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # carré : preuve que le frame n'est pas déformé
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # cercle : idem ci-dessus
        self.add(label)   # placer l'étiquette dans la scène
        win.play(FadeIn(corners), run_time=1.2)   # faire apparaître en fondu les points rouges aux quatre coins
        win.play(Create(sq), Create(circ), run_time=1.5)   # dessiner le carré et le cercle
        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il calcule d'abord les quatre coins de la zone visible à partir de `frame_width/2 ≈ 7.111` et `frame_height/2 = 4.0` et place un point rouge à chacun ; puis il dessine un carré et un cercle au milieu.

Si le rapport d'aspect du frame était incorrect, le cercle serait étiré en ellipse et le carré en rectangle ; dans la vidéo, les deux formes sont correctes et les points rouges touchent exactement les quatre coins, ce qui montre que la zone visible est la boîte 14.222×8.0 en 16:9. Le texte en haut affiche la taille actuelle du frame.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> Remarque : les constantes comme `edge_x = 14.222222 / 2` écrites directement dans le code sont les plus robustes (elles correspondent aux valeurs par défaut de `config` de manim) ; vous pouvez aussi lire directement `config.frame_x_radius`, ce qui donne le même résultat avec les valeurs par défaut.
>
> Les points rouges sont rentrés de 0,25, ce qui leur fait juste révéler la frontière sans sortir de l'écran — trop près, et le bord de l'écran coupe la moitié d'un point.

#### Exemple : réécriture du frame (les deux moteurs se comportent différemment)

Le même code divise par deux `config.frame_x_radius` / `frame_y_radius` dans `__init__` (frame 7.11×4.0), puis place les mêmes objets.

- **Dans ManimCE, le champ de vision est réellement divisé par deux** (la caméra lit la config à la construction, et l'image est agrandie pour remplir tout l'écran).
- **Dans RTM, les lignes droites et les courbes sont mises à l'échelle du même facteur** (le bogue de conversion des courbes a été corrigé le 2026-10-16 ; RTM lit la même clé `config` lors de la conversion du rendu d'image).

Les deux côtés finissent par être cohérents ; la vidéo de cet exemple a été rendue à nouveau le 2026-10-17 (`mean|diff|` 0.417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # mémoriser d'abord les deux rayons par défaut
        config.frame_x_radius = 3.555   # réécrire "frame_x_radius" : la largeur de l'image devient 7.11
        config.frame_y_radius = 2.0     # réécrire "frame_y_radius" : la hauteur de l'image devient 4.0
        super().__init__(**kwargs)   # la caméra est construite ici, CE lit le frame modifié

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=18,
                     color=WHITE).to_edge(UP, buff=0.3)   # étiqueter les rayons réécrits à l'écran
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # les points rouges aux coins placés pour le frame réécrit
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # carré : idem que dans l'exemple précédent
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # cercle : idem que dans l'exemple précédent
        self.add(label)   # placer l'étiquette dans la scène
        win.play(FadeIn(corners), run_time=1.2)   # faire apparaître en fondu les points rouges aux quatre coins
        win.play(Create(sq), Create(circ), run_time=1.5)   # dessiner le carré et le cercle
        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
        config.frame_x_radius, config.frame_y_radius = self._saved   # restaurer les valeurs par défaut pour ne pas affecter les exemples suivants
```

Ce que fait ce code : il place exactement les mêmes objets que l'exemple précédent, mais il change d'abord les deux rayons du frame à 3.555 / 2.0 dans `__init__` (soit un frame 7.11×4.0) avant de construire la scène, et les restaure à la fin.

Le changement se situe entièrement dans le rendu d'image : ManimCE lit le nouveau frame, le champ de vision est divisé par deux et les mêmes objets remplissent tout l'écran ; RTM lit le même `config.frame_height` lors de la conversion du rendu d'image, les lignes droites et les courbes sont mises à l'échelle du même facteur, et l'image finale correspond à ManimCE (incohérence de conversion courbes/lignes droites corrigée le 2026-10-16, clip re-rendu le 2026-10-17).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> Remarque :
>
> - **Ne réglez pas le frame en modifiant les clés de frame de `config`** — CE et RTM en ont chacun leur propre compréhension (CE les lit lors de la construction de la caméra, RTM lors de la conversion du rendu d'image), et les images ne sont pas garanties identiques.
> - Pour le champ de vision souhaité, utilisez `self.camera.frame.animate.set(width=...)` de `MovingCameraScene` ([Scènes spéciales / 01-MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md)) ; ce chemin est cohérent entre les deux moteurs.
> - `config` est global : pensez à le restaurer après l'exemple, sinon la mise en page de toutes les scènes suivantes rétrécit aussi.

### `top` / `bottom` / `left_side` / `right_side` (milieux des bords), `aspect_ratio` / `frame_size` (lecture seule)

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | lecture seule : les coordonnées du milieu du bord supérieur/inférieur ; pour placer des étiquettes, utilisez simplement `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | lecture seule : les coordonnées du milieu du bord gauche/droit, idem ci-dessus |
| `aspect_ratio` | `float` | `1.777...` | lecture seule : rapport d'aspect en pixels. Il suit `MLWindow(w, h)` (16/9 lorsque c'est du 16:9), ce n'est pas une valeur fixe ; pour changer le frame, modifiez la taille de la fenêtre |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | lecture seule : `(pixel_width, pixel_height)`, idem ci-dessus |

#### Exemple : milieux des bords

Quatre points rouges sont placés aux positions de `top` / `bottom` / `left_side` / `right_side` et étiquetés avec leurs noms, et un curseur blanc fait le tour en boucle — ces quatre coordonnées sont les ancrages les plus utiles pour la mise en page.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        edge_x = 14.222222 / 2   # x du bord droit de l'image : la coordonnée x de "right_side"
        edge_y = 8.0 / 2   # y du bord haut de l'image : la coordonnée y de "top"
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top : le milieu du bord supérieur
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side : le milieu du bord droit
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom : le milieu du bord inférieur
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side : le milieu du bord gauche
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # curseur : part de "left_side"
        self.add(pts, names, walker)   # placer les quatre points de bord, les quatre lignes de noms et le curseur dans la scène
        win.play(FadeIn(pts), FadeIn(names), run_time=1.2)   # faire apparaître en fondu les quatre points de bord et les noms
        win.play(walker.animate.move_to(pts[0]), run_time=1.0)   # le curseur se déplace vers "top"
        win.play(walker.animate.move_to(pts[1]), run_time=1.0)   # le curseur se déplace vers "right_side"
        win.play(walker.animate.move_to(pts[2]), run_time=1.0)   # le curseur se déplace vers "bottom"
        win.play(Wait(1.6))   # attendre 1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place les quatre points rouges aux milieux des bords supérieur, droit, inférieur et gauche respectivement (les coordonnées sont `±frame_x_radius`, `±frame_y_radius`), les étiquette avec leurs noms à côté, puis fait partir un curseur blanc de `left_side` et le fait aller successivement vers `top`, `right_side`, `bottom`.

Dans la vidéo, on voit clairement ces quatre ancrages toucher exactement les centres des quatre bords de l'image — lors de l'écriture de la mise en page, utilisez-les pour coller à un bord, ou simplement `move_to(config.top)`.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> Remarque :
>
> - `top` / `bottom` / `left_side` / `right_side` sont des propriétés calculées en lecture seule ; n'essayez pas de leur assigner une valeur. Pour placer quelque chose au bord, `move_to(config.top)` ou `to_edge(UP, buff=...)` fonctionnent tous les deux.
> - `aspect_ratio` / `frame_size` sont également en lecture seule — pour « changer le frame », modifiez `MLWindow(w, h)` : le rapport d'aspect en pixels détermine `frame_width = frame_height * w / h` (démonstration dans l'exemple `MLWindow` de [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)).

Parmi les trois exemples, `frame_layout` et `edge_points` sont identiques pixel pour pixel (114 images / 1,90 s, 156 images / 2,60 s) ; `frame_override` a le même nombre d'images (114 images), et les deux côtés finissent par être cohérents (le bogue d'incohérence de conversion courbes/lignes droites a été corrigé le 2026-10-16, clip re-rendu le 2026-10-17) ; pour la comparaison, voir `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`.

---

Voir aussi : [01-Qualité-et-sortie](01-Qualité-et-sortie.md) | [03-Chemins-et-fenêtres](03-Chemins-et-fenêtres.md) | [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)
