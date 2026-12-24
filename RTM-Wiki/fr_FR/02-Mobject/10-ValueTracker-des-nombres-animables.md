# ValueTracker : des nombres animables

`ValueTracker` est un « conteneur de nombre » **invisible** qui encode une valeur dans des coordonnées de sommets, ce qui permet de l'animer avec `.animate` et de le lire depuis un updater.

C'est le pivot qui branche des paramètres changeants dans les animations.

## Paramètres

### Constructeur de ValueTracker

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` | `float` | `0` | valeur initiale |
| `**kwargs` | `Any` | — | transmis à `Mobject.__init__` |

> **Retourne** : une nouvelle instance de `ValueTracker`.
>
> **Notes d'utilisation** : pour le piloter avec un updater, vous **devez faire `self.add(tracker)`** (sinon la scène ne l'avancera pas) ; pour changer la valeur pendant la lecture, utilisez `win.play(tracker.animate.set_value(...))` ; vous pouvez aussi changer la valeur instantanément avec `tracker += 1.5` (sans animation). Il n'affiche rien par lui-même — pour dessiner le nombre, utilisez `DecimalNumber` + un updater ou `always_redraw`.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` | `float` | — | valeur cible (`set_value` uniquement) |
| `d_value` | `float` | — | incrément, peut être négatif (`increment_value` uniquement) |

> **Retourne** : `get_value` renvoie un `float` ; les deux autres renvoient l'objet lui-même et peuvent être enchaînés. Lire / définir / ajouter à la valeur courante.

#### Exemple : définir des valeurs, arithmétique et le piège du `+=`

Un affichage en haut montre la valeur du tracker en temps réel : animer 0→5, animer -2, `+= 2` pour changer instantanément ; puis divers résultats arithmétiques sont affichés (tous sont de **nouveaux objets**).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        tracker = ValueTracker(0.0)   # valeur initiale 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # lit la valeur à chaque image et l'affiche
        self.add(lbl, tracker)   # le tracker doit être ajouté à la scène pour être piloté
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # changement de valeur animé : 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # incrément animé : -2
        tracker += 2.0   # change la valeur sur place instantanément (la version sur place de +=)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → un nouvel objet, l'original est inchangé
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #chaque opérateur arithmétique → un nouveau ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool est équivalent à bool(get_value())
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : l'étiquette d'affichage appelle `get_value()` à chaque image pour montrer la valeur courante, si bien que les deux animations (0→5, puis -2) apparaissent comme un nombre qui défile ; ensuite `tracker += 2.0` change la valeur **sur place** instantanément — le nombre saute de 3.0 à 5.0 en une seule image. Les impressions console vérifient l'arithmétique : `tracker * 3`, `tracker - 1`, `/ // % **` renvoient tous un **nouveau** `ValueTracker` (l'original contient toujours 5.0), et `bool(tracker)` est équivalent à `bool(get_value())`.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> Remarque : `tracker += 1.5` et `tracker = tracker + 1.5` signifient des choses complètement différentes : le premier modifie l'objet original **sur place** (l'updater attaché y fait toujours référence), le second échange un nouvel objet — les anciennes références continuent de lire l'ancienne valeur, ce qui est l'accident « le nombre ne bouge pas » le plus courant.
>
> L'idiome le plus courant est `tracker += dt` à l'intérieur d'un updater temporel.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | état de départ / d'arrivée (généralement des `ValueTracker` temporaires) |
| `alpha` | `float` | — | 0 = départ, 1 = arrivée |
| `path_func` | callable | `straight_path()` | chemin d'interpolation |

> **Retourne** : l'objet lui-même. Elle surcharge `Mobject.interpolate` et n'interpole que le **tableau de points** (`ValueTracker` n'a pas de notion de couleur).

#### Exemple : récupérer instantanément l'état interpolé

Après une animation vers 4, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` fixe instantanément la valeur à 1.0 (le point milieu de 0 et 2) — l'affichage saute en une seule image.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        tracker = ValueTracker(0.0)   # tracker de nombre
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # lit la valeur à chaque image et l'affiche
        self.add(lbl, tracker)   # ajoute à la scène
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # anime d'abord vers 4.0
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # prend directement l'interpolation de 0 et 2 à 0.5 (instantané)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : l'affichage défile d'abord de 0 à 4.0 au rythme de l'animation.

Ensuite `interpolate` utilise deux `ValueTracker` temporaires (0 et 2) pour calculer le point milieu à `alpha=0.5` et fixe **instantanément** la valeur de cet objet à 1.0 — le nombre saute de 4.0 à 1.0 en une seule image.

C'est exactement ce que fait `Transform` en interne lorsqu'il transforme deux `ValueTracker` ; l'appeler manuellement convient au cas « je veux juste fixer directement une valeur intermédiaire ».

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> Remarque : `interpolate` est une fonction instantanée ; pour une transition continue, confiez l'`animate` à `Transform`.
>
> Les deux objets temporaires `ValueTracker(0)` / `ValueTracker(2)` sont jetés après création ; seuls leurs tableaux de points sont utilisés.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | valeur complexe initiale |

> **Retourne** : un nouveau `ComplexValueTracker`. Il suit un paramètre **complexe**, en stockant la valeur en interne sous la forme `[real, imaginary, 0]`, de sorte que `dot.move_to(ct.points)` peut l'utiliser comme position géométrique. Il surcharge `get_value -> complex` et `set_value(value) -> Self`.
>
> Les opérateurs arithmétiques hérités sont **vérifiés inutilisables** sur 0.21 (`tracker * 1j` / `tracker + 1` lèvent tous deux `TypeError: float argument must be a string or a real number, not 'complex'`), comportement amont cohérent sur les deux moteurs.

#### Exemple : un nombre complexe comme coordonnée

En partant de `ComplexValueTracker(-2 + 1j)`, un point bleu suit directement `ct.points` via un updater ; `animate.set_value(3 + 2j)` déplace le point en douceur de (-2, 1) à (3, 2).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée "self" à la fenêtre RTM nommée "win"
        ct = ComplexValueTracker(-2 + 1j)   # tracker complexe : la valeur est stockée en interne sous la forme [real, imaginary, 0]
        cdot = Dot(color=BLUE, radius=0.12)   # point bleu
        cdot.add_updater(lambda x: x.move_to(ct.points))   # le point suit directement la coordonnée interne
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # arrête le suivi
        print("ct.get_value() =", ct.get_value())   #3+2j
        #impossible à démontrer : les opérations comme ct * 1j / ct + 1
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # pause 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `ComplexValueTracker(-2 + 1j)` stocke sa valeur dans les coordonnées de points sous la forme `[real, imaginary, 0]`, et l'updater du point bleu appelle directement `move_to(ct.points)` — le nombre complexe est littéralement la coordonnée à l'écran.

`ct.animate.set_value(3 + 2j)` entraîne la partie réelle de -2 à 3 et la partie imaginaire de 1 à 2 en 1,7 seconde, et le point bleu vole en douceur vers le haut et la droite le long d'une ligne droite ; une fois le changement de valeur terminé, le suivi est arrêté et `ct.get_value()` (`3+2j`) est affiché.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> Impossible à démontrer : l'arithmétique de `ComplexValueTracker` `ct * 1j` / `ct + 1` / `ct * 2` — **comportement amont** : `TypeError: float argument must be a string or a real number, not 'complex'` (un scalaire complexe stocké dans des coordonnées de points réelles est relu comme un float).
>
> `set_value` / `get_value` / `.animate` fonctionnent parfaitement et tous les autres paramètres de cette page ont été rendus ; si vous avez besoin d'arithmétique complexe, prenez `get_value`, faites le calcul vous-même et réinjectez-le avec `set_value`.

---

Voir aussi : [Updaters](08-Updaters-méthodes-sur-Mobject.md) | [Utilitaires d'updater](08b-Utilitaires-d-updater-niveau-module.md)