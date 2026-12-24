# Construction, conteneurs et ajout/retrait

`Mobject` est la classe de base de tout objet visible. Cette page couvre ses paramètres de constructeur, le conteneur `Group`, ainsi que l'ajout, le retrait et l'accès par index aux enfants — quatre points d'entrée qu'aucun script d'animation ne peut éviter.

## Paramètres

### class Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | chaîne de couleur / `ManimColor` / liste de couleurs | `WHITE` | couleur de l'objet. **Accepte** : `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` ; accepte aussi une liste de couleurs (certaines sous-classes colorent chaque enfant à partir de la liste). Les sous-classes l'utilisent dans `init_colors()` pour configurer le contour et le remplissage |
| `name` | `str \| None` | `None` | nom de l'objet. **Accepte** toute chaîne ; par défaut, le nom de la classe (par ex. `Square`) ; n'affecte que la sortie de débogage comme `repr`, vous pouvez donc le changer librement |
| `dim` | `int` | `3` | dimension des coordonnées des sommets. **Ne pas modifier** : en pratique, seul `3` fonctionne ; toute autre valeur provoque une inadéquation de dimension du tableau de points. Paramètre purement interne des sous-classes personnalisées |
| `target` | `Mobject \| None` | `None` | l'emplacement de cache `.target`. **Ne pas définir manuellement** : il est rempli par `generate_target()` (voir [06-Copie-dérivation-et-état](06-Copie-dérivation-et-état.md)) ; forcer une valeur entre facilement en conflit avec `MoveToTarget` |
| `z_index` | `float` | `0` | ordre de peinture au rendu. **Accepte** tout nombre, plus la valeur est grande, plus l'objet est au-dessus ; sans rapport avec l'ordre d'`add` (seuls des `z_index` égaux retombent sur l'ordre d'ajout) |

> **Retourne** : rien (construit une instance). Ces 5 paramètres sont transmis via `**kwargs` sans modification par chaque sous-classe (`Square`, `Text`, `Circle`, …), vous pouvez donc les écrire dans le constructeur de **n'importe quelle** sous-classe.

#### Exemple : modification de `color` / `name` / `z_index`

Deux carrés de même taille décalés pour se chevaucher : celui ajouté à la scène plus tard est bleu, mais le rouge a le `z_index=2` plus grand, donc au niveau du chevauchement, le rouge est toujours au-dessus du bleu — voilà ce que fait `z_index`. `name` ne change pas l'image, seulement le nom de l'objet dans la sortie console. `dim` / `target` sont des paramètres internes ; l'exemple affiche simplement leurs valeurs actuelles pour observation.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # nom "hero", couche 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # tout le reste par défaut : nom repris de la classe, z_index=0
        back.shift(RIGHT * 1.2)   # le décaler un peu vers la droite pour que les deux carrés se chevauchent
        self.add(front, back)   # "front" ajouté avant "back", mais la couche supérieure reste au-dessus
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # couleur, nom, dimension des coordonnées des sommets
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # le cache target est vide par défaut
        win.play(FadeIn(front), FadeIn(back), run_time=1.2)   # faire apparaître les deux carrés ensemble
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il ouvre d'abord une fenêtre RTM et y lie la scène, puis crée deux carrés identiques — le rouge s'appelle `hero` avec la couche 2, le bleu ne passe rien et prend tous les défauts. Le bleu est décalé de 1,2 vers la droite pour qu'ils se chevauchent, puis les deux sont ajoutés à la scène « rouge d'abord, bleu ensuite ».

La console affiche les valeurs réelles des paramètres de constructeur `color` / `name` / `dim` / `target` / `z_index`. Sur l'image, on voit que bien que le bleu ait été ajouté à la scène plus tard, il ne **couvre pas** le rouge au chevauchement — car le `z_index` plus grand est rendu au-dessus.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> Remarque :
>
> - `Square` n'a qu'un contour et pas de remplissage par défaut ; l'exemple passe explicitement `fill_opacity=0.8`, sinon les deux carrés seraient creux et vous ne pourriez pas dire lequel couvre l'autre au chevauchement.
> - `z_index` ne retombe sur l'ordre d'ajout qu'en cas d'égalité, donc « le `add` plus tardif est au-dessus » n'est qu'une coïncidence due au fait que les `z_index` par défaut valent tous 0.
> - N'attribuez pas `target` à la main ; c'est le domaine de `generate_target()`.

### class Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | tout `Mobject` | — | objets à placer dans le groupe ; **accepte tout type** (y compris des objets non purement géométriques comme `Text`, `ImageMobject`) |
| `**kwargs` | `Any` | — | transmis à `Mobject.__init__`, donc les 5 paramètres de [la section précédente](#class-mobject) (comme `color=`, `z_index=`) fonctionnent ici aussi |

> **Retourne** : un nouveau `Group`, sans méthodes propres (il utilise toujours l'ensemble des méthodes de `Mobject`). Différence avec `VGroup` : `VGroup` n'accepte que les objets vectoriels (sous-classes de `VMobject`) et lève `TypeError` pour tout le reste, tandis que `Group` accepte tout. Ajouter deux fois le même objet à un groupe est ignoré (pour deux copies, appelez d'abord `.copy()`).

#### Exemple : `Group` mélangeant différents types

Un carré, un texte et un point — trois objets de types différents — sont placés dans un seul `Group`, puis positionnés et apparus comme un seul objet ; l'exemple montre aussi qu'un ajout en double est ignoré et que `VGroup` rejette les objets non vectoriels.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        sq = Square(color=BLUE, side_length=1.2)   # carré
        label = Text("G", font_size=48, color=YELLOW)   # texte : une classe différente de celle du carré
        dot = Dot(color=GREEN, radius=0.35)   # point : encore un autre type
        g = Group(sq, label, dot, z_index=1)   # "Group" accepte tout type ; "z_index" est transmis à Mobject
        g.arrange(RIGHT, buff=0.6)   # aligner les trois enfants sur une ligne
        self.add(g)   # ajouter le groupe entier à la scène
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # les trois enfants sont bien là
        g.add(sq)   # ajouter à nouveau le même objet : ignoré, une seule copie conservée
        print("len(g) after duplicate add =", len(g))   # toujours 3
        try:
            VGroup(Mobject())   # "VGroup" n'accepte que les objets vectoriels
        except TypeError as exc:   # un "Mobject" nu n'a pas de données vectorielles
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=1.2)   # faire apparaître le groupe entier
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il place un carré, le texte `G` et un point — trois objets de types différents — dans un seul `Group`, les aligne sur une ligne avec `arrange`, puis ajoute le groupe entier à la scène et le fait apparaître comme un tout. La console affiche que le groupe contient 3 enfants et le type de chacun. Ensuite le carré est ajouté avec `add` une fois de plus — le groupe ne contient toujours que 3 enfants, le doublon est ignoré. Enfin, un `Mobject` nu est utilisé pour construire un `VGroup`, ce qui lève `TypeError`, prouvant que `VGroup` n'accepte que les objets vectoriels.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> Remarque : les méthodes de positionnement comme `Group.arrange` utilisent la boîte englobante de chaque enfant, donc mélanger texte et objets géométriques ne pose pas de problème ; mais découper un `Group` (`g[1:3]`) renvoie aussi un `Group`, jamais un `VGroup`. Pour effectuer des opérations de style vectoriel comme `set_fill` sur tout un groupe, un `VGroup` est plus pratique.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | objets à ajouter/retirer (`add` / `remove` / `add_to_back`) ; `add` ignore les doublons et affiche un avertissement, `remove` ignore silencieusement les objets manquants |
| `index` | `int` | — | position d'`insert` ; les négatifs suivent les règles des listes Python |
| `mobject` | `Mobject` | — | objet que `insert` doit insérer |

> **Retourne** : toutes renvoient `self` pour chaînage. **Ordre de rendu = ordre de la liste `submobjects`** : la tête de liste est dessinée en premier (en bas), la queue en dernier (recouvre).
>
> - `add` ajoute à la queue (au-dessus).
> - `add_to_back` ajoute en tête (en bas).
> - `insert` définit exactement la position.
>
> Lorsque le parent est déjà sur la scène, les enfants nouvellement ajoutés apparaissent automatiquement.

#### Exemple : `add` / `remove` / `add_to_back` / `insert`

Un carré rouge et un disque bleu ajustent plusieurs fois leur empilement : ajouté à la queue, le disque couvre le carré ; `remove` le retire, ne laissant que le carré ; `add_to_back` le place en tête et il passe sous le carré ; et `insert(1, ...)` le remet à la queue.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # carré rouge (avec remplissage)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # disque bleu (avec remplissage)
        g = Group(box)   # placer d'abord le carré dans un "Group"
        g.add(disc)   # add : le disque s'ajoute à la queue, au-dessus du carré
        self.add(g)   # ajouter le groupe entier à la scène
        win.play(FadeIn(g), run_time=1.0)   # faire apparaître : le disque couvre le centre du carré
        g.remove(disc)   # remove : le disque quitte le groupe, seul le carré reste à l'écran
        win.play(Wait(0.9))   # pause de 0,5.5 s pour voir le résultat
        g.add_to_back(disc)   # add_to_back : le disque est placé en tête, sous le carré
        win.play(Wait(0.9))   # pause de 0,5.5 s pour voir le résultat
        g.remove(disc)   # le retirer d'abord : insert ne déduplique pas, un objet existant obtient une seconde référence
        g.insert(1, disc)   # insert : insérer par index à la queue, le disque couvre à nouveau le carré
        win.play(Wait(1.6))   # pause de 0,1.6 s pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : un carré rouge et un disque bleu entrent dans un `Group`, et quelques modifications de l'ordre de la liste montrent comment l'empilement change.

- `add` ajoute le disque à la queue, il couvre le carré.
- `remove` le retire, seul le carré reste à l'écran.
- `add_to_back` le place en tête, il passe donc sous le carré (son centre est couvert par le carré rouge).
- Enfin, `remove` d'abord, puis `insert(1, disc)` l'insère par index à la queue, et le disque repasse au-dessus du carré.

Les deux premiers `Wait` marquent chacun une pause de 0,9 seconde et le dernier une pause de 1,6 seconde, juste pour vous laisser voir le résultat de chaque étape.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> Remarque :
>
> - Ces méthodes prennent effet **instantanément**, sans animation de transition ; pour donner un processus à l'« ajout », utilisez une classe d'animation comme `FadeIn` / `Write`.
> - `remove` ne fait que rompre la relation parent-enfant ; l'objet lui-même existe toujours et peut être ajouté ailleurs avec `add` à tout moment.
> - Ajouter deux fois le même objet avec `add` est ignoré, mais `insert` ne **déduplique pas** — un objet déjà présent dans la liste obtient une seconde référence ; pour le déplacer, faites donc `remove` d'abord, puis `insert`.

### Indexation, découpage et itération

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | index d'enfant ou tranche ; les indices négatifs suivent les règles des listes Python |

> **Retourne** : un index `int` renvoie un `Mobject` enfant, une `slice` renvoie un nouveau groupe du **même type** (découper un `VGroup` donne toujours un `VGroup`), `len()` renvoie le nombre d'enfants, et une boucle `for` parcourt les enfants directs dans l'ordre. Cela repose sur `split()` (« self + enfants directs ») et n'étend pas automatiquement les niveaux plus profonds.

#### Exemple : `mob[i]` / `mob[a:b]` / itération

Cinq carrés s'alignent en rangée : un index extrait le 3e et le déplace vers le haut, une tranche prend les deux du milieu et les recolore, et enfin tout le groupe est parcouru pour afficher les types.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinq couleurs
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # placer cinq carrés dans un "VGroup"
        g.arrange(RIGHT, buff=0.35)   # les aligner sur une ligne
        self.add(g)   # ajouter le groupe entier à la scène
        print("len(g) =", len(g))   # nombre d'enfants
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # une tranche renvoie un nouveau groupe du même type
        win.play(g[2].animate.shift(UP * 1.2), run_time=1.0)   # un enfant extrait par index peut être animé directement
        part = g[1:3]   # découper les deux carrés du milieu
        win.play(part.animate.set_color(ORANGE), run_time=1.0)   # recolorer uniquement ces deux-là
        print("iteration =", [type(m).__name__ for m in g])   # une boucle for parcourt les enfants dans l'ordre
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : cinq carrés de couleurs différentes s'alignent en rangée et apparaissent à l'écran. Il affiche d'abord `len(g)` pour le nombre d'enfants et `type(g[1:3])` pour voir si une tranche renvoie un nouveau groupe du même type. Ensuite `g[2]` extrait le 3e carré par index et joue son `animate` pour le déplacer vers le haut ; puis `g[1:3]` découpe les deux du milieu (ce sont des références aux enfants du groupe d'origine, pas des copies) et les recolore tous les deux en orange. Enfin, une boucle `for` parcourt tout le groupe et affiche les types.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> Remarque : une tranche donne des **références aux enfants**, pas des copies, donc `part.animate.set_color(...)` modifie exactement ces deux carrés dans le groupe d'origine ; pour des copies indépendantes, utilisez `.copy()`. De plus, le découpage/l'itération ne voit que le niveau des « enfants directs » — un `VGroup` imbriqué dans un `VGroup` n'est pas étendu automatiquement, et son index reste un tout indivisible.

---

Voir aussi : [Positionnement](02-Positionnement.md) · [Copie, dérivation et état](06-Copie-dérivation-et-état.md)