# Updaters : méthodes sur Mobject

Attachez à un objet une fonction « qui s'exécute à chaque image » : suivi, accumulation de mouvement, affichages en direct.

## Paramètres

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` est la forme non basée sur le temps, une fois par image ; `f(mob, dt)` est la forme basée sur le temps, où `dt` est le nombre de secondes depuis l'image précédente |
| `index` | `int` or `None` | `None` | position d'insertion ; `None` ajoute à la fin (cela détermine l'ordre d'exécution) |
| `call_updater` | `bool` | `False` | avec `True`, elle s'exécute une fois immédiatement après l'attachement (`dt=0`) |

> **Renvoie** : self. **Un objet doté d'un updater doit être ajouté à la scène via `self.add(...)` pour être piloté** (`ValueTracker` ne fait pas exception, voir [ValueTracker](10-ValueTracker-des-nombres-animables.md)). Les updaters continuent de s'exécuter pendant les animations.

#### Exemple : basé sur le temps vs. non basé sur le temps

Un carré en rotation porte un updater basé sur le temps (`f(mob, dt)`), une étiquette en porte deux non basés sur le temps : l'un écrit à chaque image la longueur de côté fixe `1.00` (il ne lit pas la largeur de la boîte englobante qui change avec la rotation, si bien que le nombre reste stable au lieu de trembler), l'autre utilise `index=0, call_updater=True` pour s'aligner immédiatement sous le carré et le suivre tout du long.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #carré bleu
        self.add(sq)   #ajout à la scène (un objet avec un updater doit être dans la scène pour être piloté)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #f(mob, dt) basé sur le temps : tourne de 90° par seconde
        sq.add_updater(spin)   #attache l'updater
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #étiquette d'affichage
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #non basé sur le temps : l'étiquette suit le carré
        lbl.add_updater(val)   #ajouté par défaut à la fin de la liste
        lbl.add_updater(pos, index=0, call_updater=True)   #inséré en tête et exécuté une fois immédiatement à l'attachement
        self.add(lbl)   #ajoute l'étiquette à la scène
        win.play(Wait(1.7))   #maintient 1.7 seconde : le carré continue de tourner et le nombre continue de se rafraîchir
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #les updaters continuent de piloter pendant l'animation
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : le carré bleu porte un updater **basé sur le temps** — `f(mob, dt)` tournant de `dt × 90°` à chaque image (exactement 90° en une seconde) — et tourne à une vitesse visiblement constante pendant le `Wait` de 1,7 seconde.

Tandis que le carré tourne, la largeur de sa boîte englobante ne cesserait de changer, mais l'updater de l'étiquette numérique jaune écrit à chaque image la valeur fixe `sq.side_length` (`1.00`), donc le nombre reste en place et ne saute plus ; l'autre updater non basé sur le temps maintient l'étiquette attachée sous le carré. `index=0` insère l'updater de position en tête de la liste d'exécution, et `call_updater=True` le met en place à l'instant même de son attachement.

Pendant l'animation finale `animate.shift`, la rotation continue, l'étiquette se translate avec le carré et le nombre reste un `1.00` stable.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> Remarque : **ne mettez pas de valeurs en cache dans les paramètres** d'un updater non basé sur le temps — écrire `d.next_to(sq, UP, buff=0.3)` de sorte que la position de `sq` soit relue à chaque fois, c'est ce qui permet de suivre ; il en va de même pour le sucre syntaxique `always.next_to`.
>
> Oublier `self.add` sur l'objet est la raison la plus fréquente pour laquelle « l'updater ne fait rien ».

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `update_function` | callable | — | ce qui est passé doit être **le même objet fonction** (gardez-le dans une variable) |
| `recursive` | `bool` | `True` | `clear_updaters` seulement : faut-il aussi vider les sous-objets |

> **Renvoie** : self. `remove_updater` en retire **un** par référence ; `clear_updaters` les vide tous (si la même fonction a été attachée plusieurs fois, toutes sont retirées).

#### Exemple : attacher, retirer, réattacher, vider

Un `spin` nommé est attaché et fait tourner ; `remove_updater(spin)` le retire par le même objet fonction ; une fonction anonyme est substituée pour le faire tomber, et enfin `clear_updaters()` efface tout d'un coup — chaque étape étant vérifiée par l'affichage du compte.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #carré vert
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #gardez-la nommée : le retrait exige le même objet fonction
        sq.add_updater(spin)   #attache
        self.add(sq)   #ajout à la scène
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #il commence à tourner
        sq.remove_updater(spin)   #retire par le même objet fonction
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #attache une autre fonction anonyme : chute de 1 par seconde
        win.play(Wait(1.0))   #il tombe
        sq.clear_updaters()   #vide tous les updaters (récursif)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : le carré vert attache d'abord le `spin` nommé et tourne pendant 1,2 s (console `updaters after attach = 1`) ; `remove_updater(spin)` passe **le même objet fonction** pour le retirer et le carré s'arrête aussitôt (`0`) ; puis une fonction anonyme est attachée pour le faire tomber régulièrement pendant 1,0 s ; enfin `clear_updaters()` vide tout et la chute s'arrête aussi (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> Remarque : `remove_updater` exige la même fonction par **égalité de référence** — un `lambda m, dt: ...` anonyme ne peut pas être désigné à nouveau, donc stockez-le dans une variable si vous voulez le retirer.
>
> `clear_updaters(recursive=True)` vide récursivement les sous-objets ; passez `recursive=False` pour ne vider que les siens.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | faut-il agir récursivement sur les sous-objets |
| `dt` | `float` | `0` | `update` seulement : les secondes transmises aux updaters basés sur le temps |

> **Renvoie** : self. `suspend_updating` suspend l'exécution mais **la fonction reste dans la liste** ; `resume_updating` s'exécute une fois immédiatement avec `dt=0` à la reprise ; `update(dt)` le déclenche une fois à la main — normalement c'est la boucle de rendu qui l'appelle, et vous n'en avez besoin qu'en dehors d'une `Scene` (scripts interactifs, tests unitaires) ; tant que l'exécution est suspendue, `update` l'ignore complètement.

#### Exemple : tourner → arrêter → tourner encore → déclencher à la main

Un carré en rotation joue pendant 1,0 s puis se met en pause (arrêté pendant 1,0 s), tourne de nouveau après la reprise pendant 0,8 s, et est enfin déclenché une fois à la main avec `update(dt=0)`.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #carré rouge
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #tourne de 120° par seconde
        self.add(sq)   #ajout à la scène
        win.play(Wait(1.0))   #il commence à tourner
        sq.suspend_updating(recursive=True)   #pause : la fonction est toujours dans la liste, elle ne s'exécute simplement plus
        win.play(Wait(1.0))   #il cesse de tourner
        sq.resume_updating(recursive=True)   #reprise : s'exécute une fois immédiatement avec dt=0
        win.play(Wait(0.8))   #il tourne de nouveau
        sq.update(dt=0, recursive=True)   #déclenche une fois à la main (nécessaire seulement hors de la boucle de rendu)
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : après que le carré rouge a attaché son updater de rotation, il passe par quatre étapes.

- Pendant le premier `Wait`, il tourne à une vitesse constante.
- Pendant le second `Wait`, après `suspend_updating(recursive=True)`, il s'arrête complètement (l'updater est toujours attaché à la liste, il ne s'exécute simplement plus).
- `resume_updating` le relance et il tourne de nouveau dans la troisième étape.
- Enfin `sq.update(dt=0, recursive=True)` le déclenche une fois à la main (`dt=0`, donc aucun effet visible — cette API sert hors de la boucle de rendu, et ce que montre la vidéo, c'est qu'elle ne casse pas le rythme normal).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> Remarque :
>
> - L'usage typique est de faire `suspend_updating` **pendant une animation** pour que l'updater n'interfère pas avec l'interpolation, puis `resume_updating` à la fin.
> - À la reprise, il exécute une fois les updaters non basés sur le temps avec `dt=0`, de sorte que les étiquettes de suivi se remettent aussitôt en place.
> - `update` est rarement nécessaire — RTM pilote chaque image automatiquement.

### always (propriété)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | paramètres transmis directement à la méthode cible |

> **Renvoie** : un `_UpdaterBuilder` (effectif dès qu'il est attaché). `t.always.next_to(sq, UP)` est équivalent à `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)` ; chaque méthode de la chaîne est son **propre** updater **indépendant**. N'écrivez pas de méthodes en lecture seule telles que `mob.always.get_value(...)` — les paramètres sont évalués une seule fois au moment de l'attachement, donc utilisez `add_updater` pour les valeurs qui doivent être recalculées à chaque image.

#### Exemple : une étiquette qui suit

Une seule ligne, `tag.always.next_to(sq, UP, buff=0.3)`, met en place le suivi — tandis que le carré se déplace, l'étiquette reste collée au-dessus de lui tout le temps.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #carré bleu
        self.add(sq)   #ajout à la scène
        tag = Text("tag", font_size=28, color=YELLOW)   #l'étiquette de suivi
        tag.always.next_to(sq, UP, buff=0.3)   #sucre syntaxique : équivalent à add_updater(..., call_updater=True)
        self.add(tag)   #ajout à la scène
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #l'étiquette suit tout du long
        win.play(Wait(1.6))   #attend 0,1.6 s
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : une seule ligne, `tag.always.next_to(sq, UP, buff=0.3)`, attache « l'étiquette toujours à 0,3 directement au-dessus du carré » comme updater (il s'exécute une fois au moment de l'attachement, donc elle est au bon endroit dès le départ) ; pendant les 1,5 s où le carré se déplace vers la droite, le `tag` jaune reste collé à lui tout du long. C'est du sucre syntaxique pour `add_updater(lambda m: m.next_to(...), call_updater=True)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> Remarque : les paramètres de `.always.method(...)` sont **évalués une seule fois au moment de l'attachement** — écrire `t.always.next_to(sq, UP)` convient (`sq` est une référence, donc sa position est relue à chaque exécution), mais n'attendez pas qu'il recalcule les expressions des paramètres à chaque image ; pour des paramètres dynamiques image par image, utilisez honnêtement `add_updater(lambda m: m.next_to(target(), UP))`.
>
> C'est une chose différente de la fonction `always` au niveau du module (voir [Utilitaires d'updater](08b-Utilitaires-d-updater-niveau-module.md)).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | `match_updaters` seulement : copie sa liste d'updaters (uniquement ceux de cet objet lui-même) |

> **Renvoie** : les trois premières renvoient des listes / un `bool` (une bénédiction pour le débogage) ; `match_updaters` renvoie self.

#### Exemple : interroger et copier

Après que le carré a attaché une rotation, trois résultats d'interrogation sont affichés ; après que `match_updaters(square)` du point rouge les a copiés, il tourne lui aussi.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crée une fenêtre RTM
        win.scene = self   #lie la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #carré vert
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #gardez-la nommée
        sq.add_updater(spin)   #attache
        self.add(sq)   #ajout à la scène
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #point rouge
        d2.match_updaters(sq)   #copie la liste d'updaters de sq (uniquement ceux de sq)
        self.add(d2)   #ajout à la scène
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #les deux tournent
        win.close()   #ferme la fenêtre RTM
```

Ce que fait ce code : après que le carré vert a attaché le `spin` basé sur le temps, les trois interrogations passent — `get_updaters` a une longueur de 1, `get_time_based_updaters` a une longueur de 1, et `has_time_based_updater` vaut `True`.

Un seul `match_updaters(sq)` sur le point rouge de droite copie la liste d'updaters du carré (`d2 updaters = 1`), si bien qu'il tourne lui aussi régulièrement — les deux objets partagent le même objet fonction et tournent tous deux correctement.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> Remarque : `match_updaters` ne copie que la liste **propre** de l'autre (il ne descend pas récursivement dans les sous-objets) ; ce qui est copié est une référence de fonction — quand la même fonction s'exécute sur deux objets, chacun reçoit son propre `mob`, sans interférence.
>
> Pour déboguer « l'updater est-il réellement attaché », les affichages de ces trois fonctions sœurs suffisent.

---

Voir aussi : [Utilitaires d'updater](08b-Utilitaires-d-updater-niveau-module.md) | [ValueTracker](10-ValueTracker-des-nombres-animables.md)