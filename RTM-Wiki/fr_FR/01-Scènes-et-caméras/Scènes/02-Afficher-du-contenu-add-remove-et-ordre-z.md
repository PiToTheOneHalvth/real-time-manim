# Afficher du contenu : add / remove et ordre z

Placez des objets à l'écran, retirez-les et ajustez leur ordre d'occlusion. RTM dessine chaque image en suivant l'ordre de `scene.mobjects`, donc l'ordre d'ajout est l'ordre de dessin : les ajouts antérieurs sont en dessous, les suivants les recouvrent. La liste de premier plan (`foreground_mobjects`) est toujours dessinée au-dessus.

## Paramètres

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | les objets à placer à l'écran ; vous pouvez en passer plusieurs à la fois. **accepte** tout `Mobject` ; dessinés de l'arrière-plan vers le premier plan dans l'ordre d'ajout (les plus anciens en dessous), et renvoie le `Scene` lui-même pour le chaînage. Un objet déjà présent dans la scène qui est de nouveau `add`é est déplacé au-dessus |

#### Exemple : `Scene.add`

Trois formes ajoutées une à une, pour que l'on voie d'un coup d'œil qui recouvre qui ; un objet nouvellement ajouté par une animation (le petit carré vert) va directement au-dessus.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        back = Square(color=BLUE, side_length=2.5)   #le premier carré ajouté
        mid = Circle(color=RED, radius=1.6)   #le deuxième cercle ajouté
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #le troisième triangle ajouté
        self.add(back)   #les ajouts antérieurs sont dessinés en bas
        self.add(mid, top)   #les ajouts suivants les recouvrent ; vous pouvez en passer plusieurs à la fois
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #le texte ajouté en dernier est au-dessus
        win.play(Wait(1.0))   #patientez 0,7.0 s pour voir qui recouvre qui
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=1.0)   #un objet nouvellement ajouté par une animation va directement au-dessus
        win.play(Wait(1.6))   #patientez encore 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il ajoute d'abord un carré bleu, puis un cercle rouge, puis un triangle jaune, et enfin une ligne de titre. Comme le dessin se fait de bas en haut dans l'ordre d'ajout, le cercle recouvre le carré, le triangle recouvre le cercle et le titre recouvre toutes les formes.

Ensuite `FadeIn` fait apparaître un petit carré vert ; il compte comme « un objet nouvellement ajouté par une animation » et va lui aussi directement au-dessus. Tout le processus ne contient aucun appel à l'ordre z — tout repose sur l'ordre d'ajout (`add`).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> Remarque : l'ajout d'un objet via une animation suit aussi cette règle : si le `x` dans `win.play(FadeIn(x))` n'est pas dans la scène, il est enregistré et ajouté à la fin de la liste (au-dessus) ; un objet déjà présent dans la scène (même un enfant d'un `Group`) n'est pas retrié, il reste à sa place.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | les objets à retirer de l'écran ; vous pouvez en passer plusieurs à la fois ; renvoie le `Scene` lui-même. Il gère aussi les objets enfants : retirer un enfant d'un `Group` « dissout » le groupe et conserve les membres restants comme objets de niveau supérieur |

#### Exemple : `Scene.remove`

Le cercle recouvre le carré ; `remove` le cercle et le carré en dessous apparaît.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        back = Square(color=BLUE, side_length=2.5)   #le carré recouvert
        front = Circle(color=RED, radius=1.6)   #le cercle au-dessus
        self.add(back, front)   #place à l'écran le cercle recouvrant le carré
        win.play(Wait(1.0))   #voyez d'abord clairement que « le cercle recouvre le carré »
        self.remove(front)   #retire le cercle de l'écran, révélant le carré en dessous
        win.play(Wait(1.6))   #patientez encore 0,1.6 s pour voir l'effet
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il place d'abord le carré et le cercle dans la scène (le cercle ajouté plus tard, recouvrant le carré) et attend 1,0 seconde pour que vous puissiez voir l'occlusion ; puis `remove` retire le cercle de l'écran — le carré bleu recouvert est immédiatement entièrement révélé — et il attend encore 1,6 seconde pour terminer.

`remove` prend effet immédiatement et ne nécessite aucune animation.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> Remarque : l'objet passé à `remove` doit être dans la scène (sinon, rien ne se passe). RTM passe en interne par la même entrée : les animations de « disparition » telles que `Uncreate`, `FadeOut` appellent `scene.remove` à la fin pour retirer l'objet.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (aucun paramètre) | — | — | mise hors écran en une seule touche : vide à la fois les listes `mobjects` et `foreground_mobjects`. Renvoie le `Scene` lui-même. Souvent utilisé pour des changements de scène de style « tourne-page » |

#### Exemple : `Scene.clear`

Après avoir vidé l'écran, un nouveau titre est affiché, comme pour tourner une page.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #affiche un carré
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #affiche un cercle
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #ajoute un titre
        win.play(Wait(1.0))   #voyez d'abord ce qui est à l'écran
        self.clear()   #effacement en une touche : mobjects et foreground_mobjects quittent tous deux l'écran
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #affiche un nouveau titre
        win.play(Wait(1.6))   #seul le nouveau titre reste à l'écran
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il affiche d'abord un carré, un cercle et un titre jaune et attend 1,0 seconde pour voir le contenu ; puis `clear()` retire tout de l'écran d'un coup (en vidant aussi la liste de premier plan), affiche un nouveau titre vert et attend 1,6 seconde — l'écran passe de « trois objets » à « un titre », soit un tourne-page.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> Remarque : `clear()` ne retire que les objets de la scène, il ne détruit pas les objets eux-mêmes ; pour les réutiliser, il suffit de les `add` à nouveau. Il vide aussi `foreground_mobjects`, donc après un effacement, vous devez réenregistrer le premier plan.

### Ajustement de l'ordre z : `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | les objets dont ajuster l'ordre z. `bring_to_front` les `add` de nouveau au-dessus ; `bring_to_back` les déplace en bas ; les deux renvoient le `Scene` lui-même |
| `*to_remove` / `mobject` | `Mobject` | — | les objets à enregistrer/désenregistrer comme premier plan. Les objets de premier plan sont toujours dessinés au-dessus (même lorsque d'autres objets sont ajoutés plus tard ou que des objets d'animation apparaissent et disparaissent) ; utiles pour les titres, les légendes et les bordures de cadre de loupe |

#### Exemple : ajustement de l'ordre z

Un carré change de couche et un grand cercle balaie l'étiquette de démo `front` sous le titre : voyez d'abord « qui est au-dessus » changer avec `bring_to_front` / `bring_to_back`, puis voyez comment l'étiquette, une fois enregistrée comme premier plan, recouvre le grand cercle et, une fois désenregistrée, est à nouveau recouverte par lui ; le titre de la page `z-order` reste en haut et n'est jamais recouvert par le cercle.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        self.play = win.play   #la règle du dessus retrie les objets à l'intérieur de win.play, alors branchez-le d'abord
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6 + DOWN * 0.25)   #the blue square added first (moved down to leave room above)
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6 + DOWN * 0.25)   #the red square added later, covering the blue
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #page title stays at the top, never covered by the circle
        self.add(blue, red)   #rouge au-dessus, bleu en dessous
        win.play(Wait(1.0))
        self.bring_to_front(blue)   #déplace le carré bleu au-dessus
        win.play(Wait(1.0))
        self.bring_to_back(blue)   #repousse le carré bleu en bas
        win.play(Wait(1.0))
        self.add(title)   #the title stays fixed at the top, separate from the demo area below
        tag = Text("front", font_size=28, color=YELLOW).move_to(UP * 1.95)   #demo label swept by the circle (below the title)
        self.add(tag)   #put the tag on screen as an ordinary object first
        sweep = Circle(color=GREEN, radius=0.95, fill_opacity=1).shift(LEFT * 8.5 + UP * 1.95)   #solid green circle: sweeps below the title and never covers it
        self.add(sweep)   #the circle added later, covering the tag
        win.play(sweep.animate.shift(RIGHT * 8.5), run_time=1.5)   #the circle sweeps across and covers the tag
        self.add_foreground_mobject(tag)   #register the tag as foreground: it floats straight to the top
        win.play(Wait(1.0))   #hold 1.0s: the tag covers the circle
        self.remove_foreground_mobject(tag)   #unregister the foreground; but the tag was already moved to the end of the list by add, so it is still on top
        self.bring_to_back(tag)   #to get back down you still have to push it back yourself
        win.play(Wait(1.6))   #hold 1.6s: the tag is covered by the circle again
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : deux carrés qui se chevauchent ; `bring_to_front(blue)` fait que le carré bleu recouvre le rouge, et `bring_to_back(blue)` le repousse sous le rouge — la priorité de superposition s'inverse en conséquence.

Ensuite, un cercle vert plein balaie de gauche à droite sous le titre (sans le toucher) et recouvre la petite étiquette `front` ; à ce moment, `add_foreground_mobject(tag)` enregistre l'étiquette comme premier plan et elle flotte immédiatement au-dessus du cercle vert. Enfin, `remove_foreground_mobject(tag)` désenregistre le premier plan et `bring_to_back(tag)` la repousse en bas, de sorte que l'étiquette est à nouveau recouverte par le cercle vert. Le titre `z-order` en haut reste visible tout le temps.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> Remarque : deux pièges.
>
> ① `add_foreground_mobject` ajoute à nouveau l'objet en interne (la règle de premier plan de `Scene.add` le déplace au passage à la fin de la liste), donc il monte souvent « incidemment » au-dessus ; `remove_foreground_mobject` **ne fait que quitter la liste de premier plan**, l'objet reste à la fin de la liste et est toujours dessiné au-dessus — pour le faire vraiment redescendre, vous devez le `bring_to_back` vous-même (la dernière partie de l'exemple démontre exactement cette étape).
>
> ② Chaque `win.play` ramène les objets de premier plan au-dessus conformément à la liste de premier plan, donc un objet de premier plan ne sera pas recouvert par des objets d'animation ajoutés plus tard (l'exemple le montre avec l'étiquette `front` ; le titre `z-order` en haut reste hors de portée du cercle et lisible).

### `Scene.replace` / utilitaires de requête de scène

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | l'objet remplacé ; il doit déjà être dans la scène, sinon une `ValueError` est levée. S'il est enfant d'un `Group`, il est remplacé sur place au sein du groupe |
| `new_mobject` | `Mobject` | — | le nouvel objet qui prend sa place ; il ne doit pas déjà être dans la scène. Aucune valeur de retour ; l'ordre de dessin reste identique et seul cet emplacement est échangé |

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*keys` | `str` | — | noms d'attributs (`get_attrs` uniquement). Les trois fonctions de requête renvoient respectivement une liste de valeurs d'attributs, une liste d'objets de niveau supérieur et une liste aplatie de tous les objets et de leurs enfants |

#### Exemple : `Scene.replace`

Le triangle est échangé sur place contre un carré tandis que le point rouge à côté reste en place — même ordre de dessin, un seul emplacement échangé.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #le triangle à remplacer
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #le point rouge à côté, comme témoin
        self.add(tri, dot)   #place les deux objets à l'écran
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #fonction de requête get_top_level_mobjects
        win.play(Wait(1.0))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #échange le triangle contre un carré sur place
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #le compte est inchangé ; il est simplement remplacé sur place
        win.play(Wait(1.6))
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : il place un triangle vert à gauche et un point rouge à droite comme témoin, et compte d'abord les objets de niveau supérieur avec `get_top_level_mobjects()` (2). Après avoir attendu 0,5 seconde, il échange le triangle contre un carré orange sur place avec `replace` et recompte — toujours 2, ce qui montre qu'il s'agit seulement d'un remplacement sans ajout ni suppression, et que le point rouge à côté n'est pas du tout affecté.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> Remarque : après `replace`, pensez à ne plus référencer l'ancien objet (il n'est plus dans la scène).
>
> Pour le comptage, notez : les attentes passant par le `Wait` de manim comme `self.wait(...)` laissent un `Mobject` vide dans `scene.mobjects` (comportement amont), ce qui fait que `len(self.mobjects)` vaut 1 de plus ; `win.play(Wait(...))` ne le fait pas (voir [Jouer et attendre](03-Lecture-et-attente-la-famille-play-wait.md) pour les détails).

---

Voir aussi : [Bases de la scène](01-Bases-de-la-scène.md) · [Jouer et attendre](03-Lecture-et-attente-la-famille-play-wait.md) · [Démarrage rapide](../../00-Premiers-pas/02-Démarrage-rapide.md) · [Syntaxe de animate](../../02-Mobject/07-La-syntaxe-.animate.md)
