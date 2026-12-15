# Cadres d'écran et bannière de marque

Rectangles de maquette de mise en page et bannière officielle du logo Manim — les objets visuels à basse fréquence dans `frame.py` / `logo.py`.

## Paramètres

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | rapport d'aspect |
| `height` | `float` | `4` | hauteur |
| `**kwargs` | `Any` | — | transmis à `Rectangle` (`color=`, `fill_opacity=`, …) |

> **Renvoie** : un nouveau `ScreenRectangle` (hérite de toutes les méthodes de `Rectangle`). Un rectangle construit selon un « rapport d'écran », désignant généralement « un écran / une zone de mise en page », et agencé avec `arrange`, `to_edge`. **Propriété supplémentaire en lecture/écriture `aspect_ratio`** : lui affecter une valeur appelle automatiquement `stretch_to_fit_width`, ce qui change le rapport sans changer la hauteur.

#### Exemple : un écran maquette 16:9 et `aspect_ratio`

Deux rectangles d'écran 16:9 côte à côte ; définir l'`aspect_ratio` de celui de droite sur 1.0 conserve la hauteur et réduit la largeur jusqu'à l'égaler à la hauteur.

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # un écran maquette généré en 16:9
        s1.shift(LEFT * 3.4)   # le placer à gauche
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # une comparaison à droite
        self.add(s1, s2)   # ajouter à la scène
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=1.0)   # fondu d'entrée
        s2.aspect_ratio = 1.0   # propriété supplémentaire en lecture/écriture : devient un carré, hauteur inchangée (prise d'effet instantanée)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : deux rectangles d'écran de 2,6 de haut apparaissent en fondu côte à côte — le rapport largeur/hauteur de `s1` est 4,62 : 2,6 = 16 : 9 (vérifiable dans la console).

Ensuite, affecter directement `s2.aspect_ratio = 1.0` fait que le setter `stretch_to_fit_width` réduit la largeur à 2,6 tandis que la **hauteur reste la même**, de sorte que l'écran vert devient un carré à l'écran. C'est la brique de base pour « disposer selon le rapport d'écran ».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> Remarque : affecter `aspect_ratio` est **instantané** (pour une transition, écrivez `animate.set(aspect_ratio=...)`) ; cela ne change que la largeur et ne touche jamais à `height`.
>
> Le rectangle de maquette est une zone en **coordonnées monde** ; ne vous attendez pas à ce qu'il suive automatiquement le zoom de la caméra (voir la remarque sur l'accrochage aux bords dans [02 Positionnement](02-Positionnement.md)).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | transmis à `ScreenRectangle` (par ex. `fill_opacity=`, `color=`) |

> **Renvoie** : un nouveau `FullScreenRectangle`. Un rectangle couvrant tout l'écran (sa hauteur provient de `config.frame_height`), couramment utilisé comme masque ou arrière-plan assombri : `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### Exemple : un masque d'assombrissement plein écran

Un masque noir semi-transparent est posé sur une scène avec un texte blanc et un carré, assombrissant le tout ; `remove` retire le masque et rétablit le tout.

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        txt = Text("SCENE", font_size=48, color=WHITE)   # texte blanc
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # carré bleu
        self.add(txt, sq)   # ajouter à la scène
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.9)   # faire apparaître le contenu en fondu
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # un masque d'assombrissement couvrant tout l'écran
        self.add(mask)   # ajouter à la scène
        win.play(FadeIn(mask), run_time=1.0)   # le masque apparaît en fondu : tout l'écran s'assombrit
        win.play(Wait(0.9))   # pause pour voir l'effet du masque
        self.remove(mask)   # retirer le masque
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : le texte blanc et le carré bleu apparaissent d'abord en fondu, puis un `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` apparaît en fondu — il couvre automatiquement tout l'écran (aucun calcul de taille nécessaire), assombrissant le tout à 30 % de luminosité.

Après une pause de 0,4 seconde pour voir l'effet, `self.remove(mask)` retire le masque et rétablit l'original. C'est la manière standard de réaliser un « assombrissement pour une transition ».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Remarque : le masque est construit à la **taille de l'image** (`frame_height`/`frame_width`), contrairement à `ScreenRectangle` ; `remove` le retire instantanément, donc pour le faire disparaître en fondu, animez sa `fill_opacity`.
>
> Si vous `add` plusieurs masques les uns sur les autres, le dernier ajouté est dessiné au-dessus.

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` thème sombre (texte clair), `False` thème clair (texte sombre) |
| `run_time` | `float` | `2` / `1.5` | durée d'animation de `create` / `expand` |
| `direction` | `str` | `"center"` | la direction à laquelle l'icône de `expand` cède la place. **Seuls** `"left"` / `"right"` / `"center"` sont acceptés ; toute autre valeur lève `ValueError` |
| `scale_factor` | `float` | — | multiplicateur d'échelle |

> **Renvoie** : `create` renvoie un `AnimationGroup` (la forme du logo qui tourne pour entrer, plus la lettre `M` qui apparaît en fondu ; c'est une redéfinition de `Create`, donc `banner.create()` et `Create(banner)` fonctionnent tous les deux) ; `expand` renvoie une `Succession` (elle déploie le logo composé uniquement de l'icône en bannière « manim » complète, et ce n'est qu'après le déploiement que le groupe de lettres `anim` est ajouté via `add`) ; `scale` est une version redéfinie : elle enregistre en plus `self.scale_factor` et met à l'échelle en même temps le groupe de lettres `anim` pas encore monté, en conservant l'espacement correct lorsque `expand()` s'exécute — **vous devez utiliser cette version, ne la contournez pas**. Attributs courants : `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (n'apparaît qu'après le déploiement), `font_color`, `scale_factor`.

#### Exemple : create → expand → une direction illégale

Une bannière en thème sombre mise à l'échelle 0,8 en bas : `create` joue l'entrée du logo et `expand` la déploie en logotype complet ; puis un `try` démontre qu'une `direction` illégale lève `ValueError`, et enfin l'attribut `anim` est affiché pour confirmer qu'il est monté après le déploiement.

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        banner = ManimBanner(dark_theme=True)   # bannière en thème sombre
        banner.scale(0.8)   # doit utiliser la version redéfinie de scale : elle met à l'échelle en même temps le groupe de lettres pas encore monté
        banner.to_edge(DOWN, buff=0.8)   # le placer en bas
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # attributs courants
        self.add(banner)   # ajouter à la scène
        cap = Text("ManimBanner: ManimCE's own banner; the letters spell Manim", font_size=22,
                   color=GREY_B).to_edge(UP)   #say what this banner is -- not a plug
        self.add(cap)
        win.play(banner.create(run_time=2.0))   #the logo spins in; the letter M fades in
        win.play(banner.expand(run_time=1.7, direction="center"))   #expand to the full "manim" banner
        try:
            banner.expand(direction="up")   # une direction illégale lève ValueError
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim n'est monté qu'après le déploiement
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : la `ManimBanner` en thème sombre est d'abord passée par `scale(0.8)` (la version redéfinie est requise, sinon l'espacement de `expand` est incorrect) et placée en bas ; `banner.create(run_time=1.2)` joue l'entrée — la forme du logo tourne pour entrer et la lettre `M` apparaît en fondu ; puis `expand(run_time=1.0, direction="center")` fait céder l'icône et la déploie en logotype « manim » complet.

Enfin, un `try` exécute un `expand(direction="up")` illégal et la console affiche le message de `ValueError` (seuls `left/right/center` sont acceptés) ; l'attribut `anim` affiche `True` — le groupe de lettres n'est monté qu'après le déploiement.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> Remarque : `create` puis `expand` est l'ordre officiellement recommandé (`expand` suppose que le logo est déjà à l'écran) ; faire `expand` en premier montre l'icône qui cède la place avant même qu'elle soit entrée.
>
> `banner.scale(...)` doit utiliser la version redéfinie propre à la bannière (elle met à l'échelle en même temps le groupe `anim` pas encore monté) ; appeler directement `Mobject.scale(banner, ...)` désalignera l'espacement des lettres pendant le déploiement.

---

Voir aussi : [API diverses](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md) | [Syntaxe de animate](07-La-syntaxe-.animate.md)