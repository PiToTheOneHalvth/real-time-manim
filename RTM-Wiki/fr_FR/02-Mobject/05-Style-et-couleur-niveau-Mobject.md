# Style et couleur (niveau Mobject)

Les points d'entrée de style que `Mobject` fournit lui-même ; `set_fill` / `set_stroke` / `set_opacity` sont définis sur `VMobject`, voir [04 Formes et texte](../04-Formes-et-texte/07-Styles-de-VMobject-1-remplissage-contour-et-style-global-de-l-objet.md). Toutes les méthodes ci-dessous renvoient `self`.

## Paramètres

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | chaîne de couleur / `ManimColor` | `PURE_YELLOW` | **vous pouvez passer** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | quelconque | `None` | n'existe que dans la signature de la classe de base `Mobject` ; `VMobject.set_color` **n'a pas ce paramètre**, donc le passer à un objet vectoriel lève immédiatement une `TypeError` |
| `family` | `bool` | `True` | `False` modifie uniquement ses propres attributs et ne **descend pas récursivement** dans les sous-mobjects |

> **Renvoie** : self. Par défaut, elle descend récursivement dans tous les sous-mobjects ; `color=` met aussi à jour `self.color` (que le `to_original_color` ultérieur utilise pour réinitialiser).

#### Exemple : `family` de `set_color`

Un petit carré jaune (un sous-mobject) imbriqué dans un grand carré bleu : `set_color(ORANGE)` modifie par défaut tout le groupe, sous-mobjects compris ; `set_color(GREEN, family=False)` ne modifie que les attributs propres au groupe — le sous-mobject reste orange (le groupe lui-même n'est pas dessiné, donc l'image ne change pas).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   # carré bleu
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   # petit carré jaune
        g = Group(sq, kid)   # mettre le petit carré dans le groupe comme sous-mobject
        self.add(g)   # ajouter à la scène
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   # family=True par défaut : modifier tout le groupe, sous-mobjects compris
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   # family=False : modifier uniquement les attributs propres au groupe
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   # le sous-mobject reste orange : family=False ne se propage pas vers le bas
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : avec un « grand carré autour d'un petit carré », le premier `set_color(ORANGE)` utilise le `family=True` par défaut et tout le groupe passe du bleu à l'orange (le petit carré aussi) ; le second `set_color(GREEN, family=False)` ne passe au vert que l'attribut de couleur propre au `Group` — mais le conteneur lui-même n'est pas dessiné, donc aucun des deux carrés ne bouge à l'écran, et la console affiche `sq = #FF862F | kid = #FF862F`, ce qui prouve que le sous-mobject est resté orange et que le changement avec `family=False` ne s'est pas propagé vers le bas.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> Remarque : le paramètre `alpha` n'existe que dans la signature de la classe de base `Mobject`, `VMobject.set_color` **n'en a aucun** — passer `set_color(RED, alpha=0.5)` à un carré lève immédiatement une `TypeError` (testé sur 0.21). Pour changer l'opacité, utilisez `set_fill(opacity=...)` / `fade_to`. Utiliser `family=False` sur un conteneur (`Group`) ne change pratiquement rien — ce que vous avez modifié ne fait pas partie du dessin.

### set_color_by_gradient / set_submobject_colors_by_gradient / dégradés radiaux

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*colors` | couleurs | — | les couleurs finales du dégradé linéaire, au moins 1, généralement 2–3 |
| `center` | point ou `None` | `None` | le centre du dégradé ; `None` utilise son propre centre (radial uniquement) |
| `radius` | `float` | `1` | la distance à laquelle la couleur extérieure est atteinte (radial uniquement) |
| `inner_color` / `outer_color` | couleurs | `WHITE` / `BLACK` | la couleur intérieure / extérieure du dégradé radial |

> **Renvoie** : self. Les deux versions `set_*` répartissent des couleurs unies entre les **descendants qui ont des sommets**, par ordre ou par distance — la couleur est **par objet**, pas un véritable dégradé à l'intérieur d'une seule forme. `set_color_by_gradient` appelle en interne `set_submobject_colors_by_gradient` ; idem pour les deux méthodes radiales.

#### Exemple : dégradés linéaires et radiaux

Quatre rangées de petites formes, une méthode par rangée : dégradé linéaire (bleu→rouge, vert→violet) et dégradé radial (blanc à l'intérieur / bleu à l'extérieur, jaune à l'intérieur / rouge à l'extérieur) — chaque rangée tire ses couleurs de l'ordre des sous-mobjects ou de leur distance au centre.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # une rangée de quatre carrés
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   # ajouter à la scène
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   # dégradé sur le groupe : les quatre carrés prennent tour à tour les couleurs intermédiaires
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # deuxième rangée
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   # ajouter à la scène
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   # colorer directement les sous-mobjects un par un (implémentation équivalente)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # troisième rangée : cercles de tailles différentes
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   # ajouter à la scène
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   # radial : couleurs prises selon la distance au centre
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # quatrième rangée
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   # ajouter à la scène
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   # identique à ci-dessus
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : quatre rangées de petites formes illustrent le quatuor de dégradés. La première rangée de quatre carrés `set_color_by_gradient(BLUE, RED)` prend les couleurs intermédiaires du bleu au rouge de gauche à droite (mesuré `#58C4DD → #8EA3AF → #C58282 → #FC6255`) ; la deuxième rangée utilise `set_submobject_colors_by_gradient` pour exactement le même résultat — la première appelle en interne la seconde. La troisième rangée de trois cercles de tailles différentes utilise `set_colors_by_radial_gradient`, en prenant des couleurs entre le blanc à l'intérieur et le bleu à l'extérieur selon la **distance au centre** de chaque sous-mobject (le cercle du milieu est le plus blanc) ; la quatrième rangée est la version correspondante `set_submobject_colors_by_radial_gradient`, jaune à l'intérieur et rouge à l'extérieur.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> Remarque : ceci répartit des couleurs unies **par sous-mobject**, pas un véritable dégradé à l'intérieur d'une seule forme — avec un seul sous-mobject dans le groupe, vous voyez une seule couleur unie. Pour faire un dégradé **à l'intérieur d'une seule forme**, utilisez autre chose que `set_fill(color1, opacity).set_style(...)` (les couleurs par sommet d'un `VMobject`) ou passez à un remplissage par texture/motif ; la couche `Mobject` n'offre rien de tel. `radius` / `center` ne comptent que pour les versions radiales.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | couleur | — | couleur cible (`fade_to` uniquement) |
| `alpha` | `float` | — | ratio de mélange 0–1 (`fade_to` uniquement) |
| `darkness` | `float` | `0.5` | combien plus sombre / plus pâle (`fade` uniquement) |
| `family` | `bool` | `True` | s'il faut descendre récursivement dans les sous-mobjects |

> **Renvoie** : self. `fade_to` mélange la couleur vers la cible selon le ratio `alpha` (`alpha=0.7` = sept dixièmes de la nouvelle couleur) ; la vraie logique de `fade` se trouve dans `VMobject.fade` — **elle change l'opacité, pas la couleur** — et fonctionne sur les objets vectoriels mais pas sur un `Mobject` nu.

#### Exemple : mélange avec `fade_to` et fondu avec `fade`

Deux carrés bleus : le `fade_to(RED, 0.7)` de celui de gauche le mélange vers le rouge ; le `fade(darkness=0.6)` de celui de droite le fait pâlir (`get_color` est toujours bleu).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   # gauche : mélanger les couleurs
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   # droite : fondu
        self.add(f1, f2)   # ajouter à la scène
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   # mélanger à 70 % vers le rouge
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   # faire un fondu de l'objet vectoriel à 60 %
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   # vérifier en lisant les couleurs
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux carrés bleus identiques, une méthode chacun. Le `fade_to(RED, 0.7)` de celui de gauche mélange la couleur à 70 % vers le rouge, et affiche `#CA7F7D` (environ sept parts de rouge, trois parts de bleu) ; le `fade(darkness=0.6)` de celui de droite fait visiblement pâlir le carré, mais `get_color` lit toujours **bleu** `#58C4DD` — parce que `VMobject.fade` ajuste le canal d'opacité et laisse l'attribut de couleur intact.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> Remarque : `fade_to` change la couleur tandis que `fade` change l'opacité — ils ne sont pas symétriques, ne les confondez pas ; pour une animation de disparition, utilisez directement `FadeOut`. Plus `darkness` est grand, plus c'est pâle (`1.0` = disparu complètement) ; pour un `Mobject` nu sans notion de couleur de remplissage/contour, `fade` est sans effet.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | l'objet de référence (`match_color` uniquement) |

> **Renvoie** : `get_color` renvoie un `ManimColor`, les deux autres renvoient self. `match_color` définit à la fois `self.color` et la couleur sur celle de l'objet de référence (**l'ancien `self.color` est aussi écrasé**) ; `to_original_color` réapplique `self.color` à toute la famille — son véritable usage est d'effacer les couleurs **par sous-mobject** d'objets comme `Text`.

#### Exemple : lire, copier et effacer des couleurs de sous-mobjects

Un carré rouge `match_color` sur la couleur du carré vert ; un texte blanc n'a que ses deux premières lettres colorées en rouge, et `to_original_color()` efface d'un coup les couleurs individuelles des glyphes.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   # carré rouge
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   # carré vert
        self.add(a, b)   # ajouter à la scène
        print("a =", a.get_color())   # lire la couleur actuelle
        win.play(a.animate.match_color(b), run_time=1.2)   # définir la couleur de a sur celle de b
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   # texte blanc : les glyphes peuvent être colorés individuellement
        w[0:2].set_color(RED)   # colorer uniquement les deux premières lettres en rouge
        self.add(w)   # ajouter à la scène
        win.play(FadeIn(w), run_time=0.9)   # faire apparaître le texte en fondu
        win.play(Wait(1.0))   # voir que les deux premières lettres sont rouges
        w.to_original_color()   # réinitialiser sur self.color partout : les couleurs individuelles des glyphes sont effacées
        print("after reset w =", w.get_color())   # l'attribut s'affiche en noir (la couleur de Text vaut noir par défaut)
        win.play(Wait(1.6))   # voir que tous les glyphes sont restaurés
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : dans la rangée du haut, le carré rouge lit d'abord sa propre couleur comme rouge (`#FC6255`) avec `get_color()`, puis après `match_color(b)` il correspond au carré vert (`#83C167`). Notez que cette étape écrase aussi le `self.color` de `a`, donc un `to_original_color()` ultérieur ne le rendra pas rouge à nouveau.

La rangée du bas montre le véritable usage de `to_original_color` : un texte blanc n'a que ses deux premières lettres colorées en rouge (les glyphes sont des sous-mobjects avec leurs propres couleurs), et `to_original_color()` réinitialise tous les glyphes sur la couleur d'ensemble d'un seul coup — le « co » rouge à l'écran redevient blanc et le mot entier redevient cohérent. Le `self.color` affiché dans la console est `#000000` (l'attribut `color` du `Text` vaut noir par défaut, ce qui est différent du fait que les glyphes soient dessinés en blanc ; la couleur réelle des glyphes est gérée par le `font_color` propre au `Text`).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> Remarque : après `match_color`, ne comptez pas sur `to_original_color` pour restaurer l'ancienne couleur — l'original a été écrasé ; pour le restaurer, faites d'abord `save_state()` (voir [Copie, dérivation et état](06-Copie-dérivation-et-état.md)). `to_original_color` sert aux cas comme « j'ai coloré quelques glyphes d'un `Text` / `MathTex` et je veux les rétablir en un clic ».

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | n'importe quel nombre ; plus grand = plus haut |
| `family` | `bool` | `True` | s'il faut définir tous les sous-mobjects en même temps |

> **Renvoie** : self. **L'ordre de rendu est décidé par `z_index`, indépendamment de l'ordre des `add`** (seules des valeurs de `z_index` égales retombent sur l'ordre d'insertion) ; la seconde méthode définit `z_index` sur la **coordonnée z du centre**, pour l'occlusion lointain/proche dans les scènes 3D.

#### Exemple : `set_z_index` inverse l'empilement

Deux carrés rouges et bleus qui se chevauchent : par défaut, le bleu ajouté plus tard est au-dessus ; après `zA.set_z_index(2)`, le rouge le dépasse ; puis `set_z(3.0)` sur le bleu suivi de `set_z_index_by_z_Point3D()` fixe son niveau à 3 à partir de sa coordonnée z, et il recouvre à nouveau le rouge.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   # carré rouge
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   # carré bleu
        self.add(zA, zB)   # le bleu ajouté plus tard est au-dessus (à niveaux égaux, l'ordre d'insertion s'applique)
        win.play(Wait(1.0))   # observer d'abord l'empilement par défaut
        zA.set_z_index(2)   # mettre le niveau du rouge à 2 : il passe instantanément à la couche supérieure
        win.play(Wait(1.0))   # pause pour voir le rouge couvrir le bleu
        zB.set_z(3.0)   # donner une coordonnée z au bleu (aucun changement de position visible sur un canevas 2D)
        zB.set_z_index_by_z_Point3D()   # niveau du bleu = coordonnée z du centre = 3 : il recouvre à nouveau
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   # pause pour voir le bleu couvrir le rouge
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux carrés semi-transparents se chevauchent avec un décalage ; le premier `Wait` montre la règle par défaut — les deux `z_index` valent 0, et **le bleu ajouté plus tard est au-dessus** ; puis `zA.set_z_index(2)` élève instantanément le niveau du rouge à 2, et dans la portion suivante de l'image le rouge dépasse et couvre le bleu ; enfin le bleu reçoit `set_z(3.0)` pour une coordonnée z (aucun changement de position visible sur un canevas 2D), et `set_z_index_by_z_Point3D()` fixe son `z_index` au centre z=3, donc le bleu le recouvre à nouveau. La console affiche `z_index: 2 3.0`.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> Remarque :
>
> - `set_z_index` change le niveau **instantanément**, sans transition ; pour un changement progressif de niveau, écrivez votre propre updater.
> - Ce n'est que lorsque deux objets partagent le même `z_index` que l'ordre des `add` compte, donc « le dernier est au-dessus » n'est qu'une coïncidence de défauts égaux.
> - `set_z_index_by_z_Point3D` n'a de sens que dans une scène 3D (en 2D, tous les z valent 0).

### add_background_rectangle (et les deux variantes récursives)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | couleur ou `None` | `None` | couleur d'arrière-plan |
| `opacity` | `float` | `0.75` | opacité de l'arrière-plan |
| `**kwargs` | `Any` | — | transmis à `BackgroundRectangle` (les deux dernières variantes prennent directement cet ensemble) |

> **Renvoie** : self. Le rectangle de fond est ajouté à la liste des sous-mobjects (dessiné en dessous), ce qui rend le texte/les formes plus faciles à lire sur un arrière-plan chargé. Les trois versions sont : se doter soi-même d'un fond / doter chaque sous-mobject direct de son propre fond / doter chaque membre de la famille qui a des sommets de son propre fond.

#### Exemple : fonds pour le texte et les formes

Texte blanc sur un fond rayé : un bloc derrière le mot entier via `add_background_rectangle` ; les lettres `A B` reçoivent chacune le leur via la variante deux ; les deux cercles reçoivent chacun le leur via la variante trois — tout est lisible sur l'arrière-plan chargé.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   # trois barres verticales colorées
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   # texte blanc
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   # placer un bloc noir semi-transparent derrière
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   # faire apparaître ensemble l'arrière-plan et le texte en fondu
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   # donner à chaque lettre son propre bloc
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   # donner à chaque membre avec des sommets son propre bloc
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   # faire apparaître les deux groupes en fondu
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : un titre en haut indique d’abord que cette section porte sur les trois variantes de `add_background_rectangle` ; puis trois barres verticales rouges, bleues et vertes sont posées comme « arrière-plan chargé », avec le texte blanc `READABLE` par-dessus — il a un bloc noir derrière lui (`add_background_rectangle(color=BLACK, opacity=0.95)`), donc les parties qui traversent les rayures vives restent clairement lisibles ; le `A B` du milieu utilise la variante deux `add_background_rectangle_to_submobjects`, avec un bloc derrière **chaque lettre** ; les deux cercles du bas utilisent la variante trois `add_background_rectangle_to_family_members_with_points`, en donnant un fond à chaque membre de la famille qui a des sommets. Trois lignes de légende en bas (`1.` / `2.` / `3.`) associent chaque appel à ses objets, et le rôle du fond est de faire ressortir le premier plan sur un arrière-plan chargé.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> Remarque : le rectangle de fond est **un sous-mobject de l'objet** et se déplace/se met à l'échelle avec lui ; mettre un fond derrière tout un `Text` fait que le rectangle englobe **tous les glyphes**, donc pour ne mettre un fond que derrière certaines lettres colorées, découpez les glyphes et utilisez la variante deux. `opacity` vaut 0.75 par défaut, ce qui peut sembler trop sombre sur un fond uni — baissez-la si nécessaire.

---

Voir aussi : [Construction et conteneurs](01-Construction-conteneurs-et-ajout-retrait.md) | [Syntaxe de animate](07-La-syntaxe-.animate.md)