# Transformations par correspondance : TransformMatchingShapes / Tex

Cette famille de transformations découpe la source et la cible en « parties », puis les apparie par clé : chaque partie reçoit d'abord une **clé**, les parties ayant la même clé subissent un `Transform` l'une vers l'autre, et les parties de clés différentes disparaissent / apparaissent en fondu (ou sont transformées de force, selon les paramètres).

Les scènes comme la dérivation d'une formule ou le réarrangement de lettres, où « seuls les termes qui changent bougent », sont son terrain de prédilection.

## Paramètres

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

Correspond par **forme**. Il prend tous les submobjects porteurs de points des deux côtés, les normalise (les déplace à l'origine, fixe la hauteur à 1, conserve les coordonnées à 3 décimales) et en calcule l'empreinte : des empreintes égales comptent comme « la même forme » et se transforment l'une en l'autre ; les parties source non appariées disparaissent en fondu et les parties cible apparaissent en fondu.

Un usage typique consiste à réarranger des lettres comme `Text("abcdef")` → `Text("uvwxyz")`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | la source (supprimée à la fin ; `target_mobject` prend le relais) |
| `target_mobject` | `Mobject` | — | la cible (ajoutée à la scène à la fin) |
| `transform_mismatches` | `bool` | `False` | `True` : les parties non appariées sont aussi déformées de force avec `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | `True` : les parties non appariées effectuent une transition avec `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | spécifie manuellement « les différentes clés qui doivent tout de même être appariées » : `{source key: target key}` |
| `**kwargs` | … | — | transmis à chaque sous-transformation interne (couramment `path_arc=PI/2`), ainsi que les paramètres communs de `Animation` |

> **Retourne** : une instance de `TransformMatchingShapes`.

#### Exemple : correspondance par défaut des mêmes formes (`path_arc` le long d'un arc)

`abcdef` est réarrangé en `uvwxyz`. Avec les paramètres par défaut, les lettres de même forme s'échangent le long d'un arc tandis que les parties de forme différente disparaissent en fondu et les nouvelles lettres apparaissent en fondu.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature sur deux lignes
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        self.add(src)   # ajoute d'abord la source à la scène (elle est supprimée à la fin et la cible prend le relais)
        win.play(
            TransformMatchingShapes(                # paramètre "mobject" (source, supprimée à la fin)
                src,
                tar,                                # paramètre "target_mobject" (prend le relais sur la scène à la fin)
                transform_mismatches=False,         # paramètre "transform_mismatches" : False, les parties de forme différente disparaissent et apparaissent en fondu
                fade_transform_mismatches=False,    # paramètre "fade_transform_mismatches" : False
                key_map=None,                       # paramètre "key_map" : None, pas d'appariement manuel
                path_arc=PI / 2,                    # paramètre "path_arc" (**kwargs) : les parties de même forme se déplacent le long d'un arc
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : la phrase source `src` est d'abord ajoutée à la scène avec `self.add`. `TransformMatchingShapes` normalise chaque lettre des deux côtés, puis les apparie par empreinte de forme : les lettres de même forme `h`/`e`/`o`… se déplacent le long de l'arc `path_arc=PI/2` vers leurs positions dans les nouveaux mots, et les lettres qui ne correspondent pas disparaissent sur place en fondu tandis que les lettres cible apparaissent en fondu. À la fin, la phrase source est supprimée et `tar` prend le relais sur la scène.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### Exemple : transform_mismatches=True force une déformation

La même phrase est rejouée avec une seule différence : `transform_mismatches=True`, de sorte que les parties qui ne correspondent pas ne disparaissent plus et n'apparaissent plus en fondu, mais sont déformées de force avec `Transform`.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        self.add(src2)   # ajoute d'abord la source à la scène (elle est supprimée à la fin et la cible prend le relais)
        win.play(
            TransformMatchingShapes(                # paramètre "mobject" (source, supprimée à la fin)
                src2,
                tar2,                               # paramètre "target_mobject" (prend le relais sur la scène à la fin)
                transform_mismatches=True,          # paramètre "transform_mismatches" : True, les parties de forme différente sont aussi déformées de force
                fade_transform_mismatches=False,    # paramètre "fade_transform_mismatches" : False
                key_map=None,                       # paramètre "key_map" : None, pas d'appariement manuel
                path_arc=PI / 2,                    # paramètre "path_arc" (**kwargs) : les parties de même forme se déplacent le long d'un arc
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : même source et même cible que la précédente, seule la valeur `transform_mismatches=True` change : les parties dont les empreintes ne correspondent pas sont elles aussi déformées de force avec `Transform` (un morphing forcé entre formes) au lieu de disparaître/apparaître chacune de son côté. Placez les deux côte à côte pour distinguer les deux façons de terminer : « disparition et apparition en fondu » contre « déformation forcée ».

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### Exemple : appariement manuel des clés avec key_map

`cat` → `hat` : `key_map` apparie manuellement la source `"c"` de forme différente avec la cible `"h"`, de sorte que seule la première lettre s'échange et se transforme.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # étiquette de signature
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # deuxième ligne de signature
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # mot source cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # mot cible hat (seule la première lettre change)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        self.add(src3)   # ajoute d'abord la source à la scène (elle est supprimée à la fin et la cible prend le relais)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # la clé de forme de la lettre source "c"
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # la clé de forme de la lettre cible "h"
        }
        win.play(
            TransformMatchingShapes(                # paramètre "mobject" (source, supprimée à la fin)
                src3,
                tar3,                               # paramètre "target_mobject" (prend le relais sur la scène à la fin)
                transform_mismatches=False,         # paramètre "transform_mismatches" : False
                fade_transform_mismatches=False,    # paramètre "fade_transform_mismatches" : False
                key_map=key_map,                    # paramètre "key_map" (appariement forcé "c" -> "h")
                path_arc=PI / 2,                    # paramètre "path_arc" (**kwargs) : les parties de même forme se déplacent le long d'un arc
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` calcule sur place les clés de forme de la première lettre `c` de la source et de la première lettre `h` de la cible (formes différentes, donc empreintes naturellement différentes). Une fois les deux clés placées dans `key_map`, cette paire de lettres est appariée de force : seule la première lettre s'échange et se transforme, tandis que `a`/`t` restent sur place.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

Correspond par le **`tex_string` du fragment LaTeX** : tant que la chaîne source TeX d'une sous-partie est identique des deux côtés, les parties se transforment l'une en l'autre — un excellent outil pour « pendant la dérivation d'une formule, seuls les termes qui changent bougent et le reste ne bouge pas ». Pour `Group`/`VGroup`, il descend récursivement jusqu'aux parties qui portent réellement un `tex_string`. (L'exemple MathTex a été mesuré dans RTM : MathTex passe par le canal de conversion Typst et la formule s'affiche caractère par caractère correctement)

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | source |
| `target_mobject` | `Mobject` | — | cible |
| `transform_mismatches` | `bool` | `False` | si les parties non appariées sont transformées de force avec `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | si les parties non appariées utilisent `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | appariement manuel des clés `{source key: target key}` |
| `**kwargs` | … | — | paramètres des sous-transformations internes et paramètres communs de `Animation` |

> **Retourne** : une instance de `TransformMatchingTex`.

#### Exemple : fade_transform_mismatches comparé au comportement par défaut

MathTex correspond par `tex_string` ; la même formule est exécutée deux fois, `x²+y²=z²` → `x²=z²−y²`, d'abord avec `fade_transform_mismatches=True`, puis de nouveau avec le comportement par défaut pour comparaison.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrit le titre

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # étiquette de signature sur deux lignes
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # formule source x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # formule cible x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # l'étiquette apparaît en fondu depuis le bas
        self.add(eq1)   # ajoute d'abord la formule source à la scène (elle est supprimée à la fin et la cible prend le relais)
        win.play(
            TransformMatchingTex(                  # paramètre "mobject" (source, supprimée à la fin)
                eq1,
                eq2,                                # paramètre "target_mobject" (prend le relais sur la scène à la fin)
                transform_mismatches=False,         # paramètre "transform_mismatches" : False
                fade_transform_mismatches=True,     # paramètre "fade_transform_mismatches" : True, les parties de forme différente utilisent FadeTransformPieces
                key_map=None,                       # paramètre "key_map" : None, pas d'appariement manuel
            ),
            run_time=3.7,
        )
        # comparaison avec le comportement par défaut de la même transformation : les parties de forme différente disparaissent / apparaissent directement en fondu
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # comparaison : la formule source est remise en place
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # comparaison : la même formule cible
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # ajoute la formule source de la comparaison à la scène
        win.play(
            TransformMatchingTex(                  # paramètre "mobject" (source, supprimée à la fin)
                eq3,
                eq4,                                # paramètre "target_mobject" (prend le relais sur la scène à la fin)
                transform_mismatches=False,         # paramètre "transform_mismatches" : False
                fade_transform_mismatches=False,    # paramètre "fade_transform_mismatches" : False, les parties de forme différente disparaissent et apparaissent directement en fondu
                key_map=None,                       # paramètre "key_map" : None, pas d'appariement manuel
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pause de 0,1.6 s
        win.close()   # ferme la fenêtre RTM
```

Ce que fait ce code : `x²+y²=z²` est transformé en `x²=z²−y²`. Les chaînes source TeX de `x²`/`=`/`z²` sont identiques des deux côtés, elles restent donc sur place ; seuls `+`/`y²` et `−`/`y²` bougent.

Le premier passage utilise `fade_transform_mismatches=True`, donc les parties de forme différente effectuent une transition avec `FadeTransformPieces` ; après l'échange de l'étiquette, le second passage utilise le comportement par défaut, où les parties de forme différente disparaissent en fondu et les nouvelles parties apparaissent directement en fondu. Placez les deux côte à côte pour voir la différence de paramètre.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> Remarque :
>
> - `TransformMatchingShapes` / `TransformMatchingTex` sont importés depuis `real_time_manim.vulkan_bind` (implémentation propre à RTM, voir le journal de correction en haut).
> - Les clés de `key_map` doivent être calculées sur place avec `Class.get_mobject_key(part)`, par exemple `TransformMatchingShapes.get_mobject_key(src3[0])` ; pensez à associer la clé source à la clé cible et n'écrivez pas la direction à l'envers.
> - N'oubliez pas d'ajouter d'abord l'objet source à la scène avec `self.add` : la source est supprimée à la fin et la cible prend le relais.

### `TransformMatchingAbstractBase` (classe de base abstraite)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

La **classe de base abstraite** des deux classes ci-dessus ; elle définit deux points d'extension statiques : `get_mobject_parts` (découper les parties) et `get_mobject_key` (calculer les clés). L'instancier directement provoque un `raise NotImplementedError` lors des appels aux points d'extension ; il suffit d'en hériter pour personnaliser « correspondance par contenu textuel / par un attribut personnalisé ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | source |
| `target_mobject` | `Mobject` | — | cible |
| `transform_mismatches` | `bool` | `False` | si les parties non appariées sont transformées de force avec `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | si les parties non appariées utilisent `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | appariement manuel des clés `{source key: target key}` |
| `**kwargs` | … | — | paramètres des sous-transformations internes et paramètres communs de `Animation` |

> **Retourne** : une instance de la classe de base (**ne peut pas être jouée directement**).
>
> **Règles de gestion des parties non appariées** (communes aux trois classes) :
>
> - `transform_mismatches=True` → utilise `Transform` ;
> - `fade_transform_mismatches=True` → utilise `FadeTransformPieces` ;
> - les deux à `False` (par défaut) → les parties source font un `FadeOut` vers la cible et les parties cible font un `FadeIn` vers la source.
>
> Pour personnaliser la correspondance, héritez-en et implémentez les deux points d'extension (l'exemple `MatchByColor` du manuel utilise `submobjects` + `str(get_color())` comme clé).

### `TransformMatchingStrings` (la « correspondance par chaîne » mentionnée dans le manuel)

La possibilité de faire correspondre par contenu de chaîne est déjà couverte par `TransformMatchingTex` (par `tex_string`). L'importer directement a été mesuré comme levant :

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

Non démontrable : `TransformMatchingAbstractBase` est une classe de base abstraite (`get_mobject_key` fait directement `raise NotImplementedError`) et ne peut pas être jouée directement ; une correspondance personnalisée (par exemple par couleur) nécessite d'en hériter et d'implémenter les deux points d'extension. `TransformMatchingStrings` n'existe dans aucun des deux moteurs actuels (voir la sous-section ci-dessus et l'erreur brute).

---

Voir aussi : [Create et la famille du dessin](../Création-et-suppression/01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Écriture et désécriture](../Texte-et-nombres/01-Écriture-et-effacement-lettre-par-lettre-AddTextLetterByLetter-et-compagnie.md)