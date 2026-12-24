# Cadres d'écran

Rectangles de maquette de mise en page — les objets visuels à basse fréquence dans `frame.py`.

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
from real_time_manim import (
    Scene, Square, Text, ScreenRectangle, FullScreenRectangle,
    BLUE, GREEN, WHITE, BLACK, UP, DOWN, LEFT, RIGHT, FadeIn,
)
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
from real_time_manim import (
    Scene, Square, Text, ScreenRectangle, FullScreenRectangle,
    BLUE, GREEN, WHITE, BLACK, UP, DOWN, LEFT, RIGHT, FadeIn,
)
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

Après une pause de 0,9 seconde pour voir l'effet, `self.remove(mask)` retire le masque et rétablit l'original (puis marque une pause de 1,6 seconde pour montrer l'image restaurée). C'est la manière standard de réaliser un « assombrissement pour une transition ».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Remarque : le masque est construit à la **taille de l'image** (`frame_height`/`frame_width`), contrairement à `ScreenRectangle` ; `remove` le retire instantanément, donc pour le faire disparaître en fondu, animez sa `fill_opacity`.
>
> Si vous `add` plusieurs masques les uns sur les autres, le dernier ajouté est dessiné au-dessus.

---

Voir aussi : [API diverses](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md) | [Syntaxe de animate](07-La-syntaxe-.animate.md)