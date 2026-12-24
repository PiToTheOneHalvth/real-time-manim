# Couleurs (1) : l’objet ManimColor et les transformations de couleurs

`ManimColor` est l’objet de couleur unifié de Manim ; presque tous les paramètres `color=` / `fill_color=` l’acceptent directement. Il est assez tolérant sur la façon d’écrire une couleur : les chaînes de noms de couleur, l’hexadécimal, les entiers et les tuples fonctionnent tous.

Il se trouve dans `utils/color/core.py` et tout est disponible via `from manim import ...`. Pour des couleurs écrites à la main, préférez les constantes prédéfinies (`RED`, `BLUE_C`, …) et ne l’utilisez directement que lorsque vous avez besoin de calculs, de dégradés ou de génération programmatique.

Les trois exemples de cette page ont été rendus dans RTM (RTM n’a pas de module dédié aux couleurs ; les couleurs accompagnent la géométrie vectorielle via le rendu générique).

## Paramètres

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

En interne, ce sont quatre flottants 0-1 `[r, g, b, a]`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | requis (`None` = noir pur) | Ce qui peut être passé figure dans le tableau ci-dessous : un `ManimColor` lui-même, une chaîne de nom de couleur prédéfinie, une chaîne hexadécimale, un int, un tuple int/float… |
| `alpha` | `float` | `1.0` | Opacité 0-1 ; lorsque `value` porte déjà un hexadécimal à 8 chiffres ou un tuple de 4 éléments, alpha est inclus — **passer `alpha` à nouveau l’écrase** |

> **Renvoie** : une instance `ManimColor`.

**Formes de `value` prises en charge (`ParsableManimColor`)** :

| Forme | Exemple | Description |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | réutilise directement la valeur interne |
| chaîne de nom de couleur prédéfinie | `"RED"`, `"blue_e"` | insensible à la casse ; un nom inconnu lève `ValueError` |
| chaîne hexadécimale | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | les formes à 3/4 chiffres sont développées automatiquement ; les deux derniers des 8 chiffres représentent alpha |
| int | `0xFF8800`, `16744448` | interprété comme `0xRRGGBB` |
| tuple/tableau d’int | `(255, 0, 0)`, `np.array([255,0,0])` | interprété comme 0-255 |
| tuple/tableau de flottants | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | interprété comme 0-1 ; un tuple de 4 éléments inclut alpha |
| objet avec `get_hex()` | — | l’appelle, puis l’analyse comme hexadécimal |

**Méthodes statiques / de classe pour la construction** :

| Signature | Signification |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | une couleur → un `ManimColor` ; une séquence → `list` (**un tuple est traité comme une séquence** et analysé élément par élément) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | construire à partir d’un RGB à 3 éléments (int ou float détecté automatiquement) |
| `ManimColor.from_rgba(rgba)` | construire à partir d’un RGBA à 4 éléments |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | construire à partir de `"#XXXXXX"` |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | construire à partir de `[h, s, v]` (chacun 0-1) ; testé dans RTM : **passez un tuple** — une `list` est mal interprétée comme un tableau RGB d’int et produit une couleur erronée |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | construire à partir de `[h, l, s]` (chacun 0-1) |

#### Exemple : cinq formes de `value` et `to_hex`

Cinq blocs dans une rangée, chacun construit avec une forme de `value` différente ; au-dessus de chaque bloc figure la forme source et en dessous la sortie de `to_hex()`. Le dernier bloc illustre aussi l’effet translucide du paramètre `alpha`.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   # chaîne hexadécimale / tuple d’int 0-255 / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   # nom de couleur prédéfini / nom de couleur + paramètre "alpha"
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   # comment chaque couleur est écrite dans la source
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   # cinq blocs de couleur, remplis à 0,9 d’opacité
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   # disposer de gauche à droite sur une rangée
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   # au-dessus de chaque bloc : comment la valeur est écrite
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   # sous chaque bloc : le résultat de to_hex()
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   # noter que la ligne du bas provient de to_hex
        self.add(sw, src, hx, hint)   # ajouter les blocs, les deux lignes d’étiquettes et l’indication à la scène
        win.play(FadeIn(sw), run_time=1.2)   # toute la rangée de blocs apparaît en fondu
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   # les lignes forme source et résultat hex apparaissent en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : cinq blocs sont construits à partir d’une chaîne hexadécimale, d’un tuple d’int `0-255`, d’un int, d’une chaîne de nom de couleur et d’un nom de couleur + `alpha=0.4`, disposés en rangée.

La ligne supérieure indique comment chaque bloc est écrit dans la source ; la ligne inférieure est le `#RRGGBB` renvoyé par `to_hex()` — les deux représentations de la même couleur se correspondent.

Le dernier bloc est visiblement plus sombre sur le fond noir à cause de `alpha=0.4` — preuve que l’opacité a bien pris effet.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> Remarque :
>
> - Le paramètre `alpha` entre en conflit avec tout alpha présent dans `value` : dans `ManimColor("#FF880080")`, le `80` est déjà alpha, donc écrire `alpha=0.9` l’écrase.
> - Les noms de couleur sont insensibles à la casse (`"RED"`, `"blue_e"` fonctionnent tous les deux) ; un nom erroné lève directement `ValueError`.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

Produit `"#RRGGBB"` en majuscules ; c’est la conversion la plus courante pour l’impression / l’écriture de configs / la journalisation. **Renvoie** `str`. Son effet visuel est intégré à l’exemple précédent — la ligne sous chaque bloc correspond à sa sortie.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` produit le `#RRGGBB` à 6 chiffres ; `True` produit le `#RRGGBBAA` à 8 chiffres |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` interpole vers `BLACK` pour obtenir une couleur plus profonde ; `lighter` interpole vers `WHITE` pour une couleur plus claire (utilisation entièrement symétrique). **Renvoie un nouvel objet, laisse l’original inchangé**, avec l’opacité préservée. Le moyen le plus simple de construire des nuances d’une même teinte (en-têtes / cellules / ombres).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker` : 0 = inchangé, 1 = noir pur ; `lighter` : 0 = inchangé, 1 = blanc pur. Tout flottant 0-1 fonctionne |

> **Renvoie** : un nouveau `ManimColor` (l’original n’est pas modifié).

#### Exemple : nuances d’une même teinte

En partant de `RED`, deux paliers plus clairs et deux paliers plus sombres, l’original étant conservé au milieu — le dégradé vers le blanc / vers le noir saute aux yeux.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        base = ManimColor("RED")   # couleur de base : nom prédéfini "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   # deux paliers vers le blanc + l’original
                base.darker(0.3), base.darker(0.6)]   # deux paliers vers le noir
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   # provenance de chaque bloc
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   # cinq blocs de couleur
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   # disposer de gauche à droite sur une rangée
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   # étiqueter l’appel de mélange au-dessus de chaque bloc
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   # souligner « renvoie un nouvel objet »
        self.add(sw, src, note)   # ajouter les blocs, les étiquettes et la note à la scène
        win.play(FadeIn(sw), run_time=1.2)   # toute la rangée de blocs apparaît en fondu
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   # les étiquettes et la note apparaissent en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : avec `ManimColor("RED")` comme base, les deux blocs de gauche sont `lighter(0.6)` / `lighter(0.3)` (plus on va à gauche, plus on s’approche du rose pâle), celui du milieu est l’original lui-même, et les deux blocs de droite sont `darker(0.3)` / `darker(0.6)` (plus on va à droite, plus on s’approche du rouge foncé). Le bloc du milieu reste rouge pur, ce qui montre que ces méthodes **renvoient un nouvel objet** et ne modifient jamais `base` lui-même.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> Remarque :
>
> - Un `blend` supérieur à 1 ou inférieur à 0 ne provoque pas d’erreur, mais est ramené aux effets des bornes 0/1.
> - `darker` / `lighter` ne touchent que la couleur, pas l’opacité : une couleur avec alpha change quand même de nuance, son opacité restant inchangée.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

Développe uniformément une liste de couleurs de référence en `length_of_output` couleurs (interpolation linéaire entre les arrêts adjacents) ; utilisez-la pour des barres de chaleur, des échelles de couleurs et pour colorer un `VGroup` élément par élément. **Renvoie** `list[ManimColor]`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | requis | couleurs de référence (≥1 ; une seule est répliquée pour remplir la sortie) ; toute couleur analysable convient |
| `length_of_output` | `int` | requis | nombre de couleurs en sortie (`0` renvoie une liste vide) ; tout int non négatif convient |

#### Exemple : mêmes couleurs de référence, deux `length_of_output`

Trois couleurs de référence `RED → YELLOW → BLUE` sont développées en deux rampes de 6 et 14 couleurs ; seul le nombre diffère.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=1.0)   # écrire le titre

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   # développer trois couleurs de référence en 6
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   # 6 grands blocs de couleur
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   # disposer en une rampe épaisse
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   # étiqueter l’appel au-dessus de la rampe épaisse

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   # mêmes couleurs de référence développées en 14
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   # 14 petits blocs de couleur
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   # disposer en une rampe fine
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   # étiqueter l’appel au-dessus de la rampe fine
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   # les deux lignes ne diffèrent que par le nombre
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : les mêmes couleurs de référence `[RED, YELLOW, BLUE]` passent deux fois par `color_gradient` — une ligne de 6 cases en haut et une ligne de 14 cases en bas, toutes deux allant du rouge au jaune puis au bleu. Les couleurs de référence sont inchangées et seul `length_of_output` varie, donc la seule chose qui change est la densité d’échantillonnage : plus de cases signifie des pas de couleur plus fins ; pour une barre de chaleur, choisissez donc un nombre d’autant plus grand que la fluidité souhaitée est élevée.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> Remarque : `color_gradient` est une **fonction de niveau module** (`from manim import color_gradient`) ; la méthode homonyme `ManimColor.gradient(...)` lève directement `NotImplementedError` — ne les confondez pas.

Non illustré : `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — les six sont des raccourcis de construction dont les couleurs sont identiques bit à bit à un appel direct à `ManimColor(...)` (l’exemple 1 couvre déjà le résultat final), donc une séquence séparée n’apporte aucune information supplémentaire.

`to_hex(with_alpha=True)` affiche simplement deux chiffres alpha de plus et n’a pas non plus de rendu visuel autonome ; savoir lequel de `alpha` et d’un hexadécimal à 8 chiffres l’emporte n’est visible que dans les nombres, et le bloc translucide de l’exemple 1 donne déjà la conclusion visuelle.

---

Voir aussi : [Couleurs avancées](01b-Couleurs-2-interpolation-et-outils-au-niveau-du-module.md) | [Rate Functions](02-Rate-functions.md)