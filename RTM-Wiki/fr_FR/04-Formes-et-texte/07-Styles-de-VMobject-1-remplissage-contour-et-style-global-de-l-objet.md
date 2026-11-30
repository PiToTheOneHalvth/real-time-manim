# Styles de VMobject (1) : remplissage, contour et style global de l'objet

Les méthodes suivantes sont définies sur `VMobject` dans `mobject/types/vectorized_mobject.py`, et elles sont **communes à toutes les formes / textes / matrices / tableaux** (`scale`/`rotate`/`shift` au niveau `Mobject` sont hors du périmètre de cette page). Ces canaux de style sont vérifiés par un rendu réel : les classes de base `set_fill` / `set_stroke` / `set_color` fonctionnent, le dégradé multi-arrêts et le sheen de `set_style` prennent effet, et seul le remplissage par texture `background_image` ne fonctionne pas.

## Paramètres de style du constructeur VMobject (les éléments fill/stroke)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)` : les paramètres de style que vous pouvez passer directement lors de la construction de n'importe quelle classe vectorielle ; ils transitent entièrement via `**kwargs` jusqu'à la forme concrète.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | couleur de remplissage |
| `fill_opacity` | `float` | `0.0` | opacité du remplissage (aucun remplissage par défaut) |
| `stroke_color` | `ManimColor` | `None` | couleur du contour |
| `stroke_opacity` | `float` | `1.0` | opacité du contour |
| `stroke_width` | `float` | `4` | largeur du contour (la valeur globale par défaut est `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | couleur du contour d'arrière-plan (le contour extérieur superposé sur un fond sombre) |
| `background_stroke_opacity` | `float` | `1.0` | opacité du contour d'arrière-plan |
| `background_stroke_width` | `float` | `0` | largeur du contour d'arrière-plan |
| `sheen_factor` | `float` | `0.0` | intensité du sheen / du dégradé |
| `sheen_direction` | `array-like` | `UL` | direction du sheen |
| `joint_type` | `str \| None` | `None` | style de jointure des coins (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | si les nouveaux points se referment |
| `cap_style` | `int \| str` | `AUTO` | style d'extrémité (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)` : définir la couleur et l'opacité du remplissage ; `opacity=None` signifie ne pas modifier l'opacité.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | couleur de remplissage (une liste de couleurs donne un remplissage multicolore) |
| `opacity` | `float \| None` | `None` | opacité du remplissage (de 0 à 1) |
| `family` | `bool` | `True` | si l'application s'étend aux sous-objets |

Lectures associées : `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)` : définir la couleur, la largeur et l'opacité du contour ; avec `background=True`, cela modifie le « contour d'arrière-plan ». Si vous ne voulez pas que la largeur du contour change d'échelle lors d'une mise à l'échelle, utilisez `mob.scale(2, scale_stroke=True)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | couleur du contour |
| `width` | `float \| None` | `None` | largeur du contour |
| `opacity` | `float \| None` | `None` | opacité du contour |
| `background` | `bool` | `False` | si l'on modifie le contour d'arrière-plan |
| `family` | `bool` | `True` | si l'application s'étend aux sous-objets |

Lectures associées : `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (seul `background_image` ne prend pas effet)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)` : définir tout le style vectoriel en une seule fois (une version fusionnée de `set_fill` + `set_stroke` + sheen) ; les éléments dont le paramètre est `None` conservent leurs valeurs d'origine.

> Remarque : le sheen (`sheen_factor`/`sheen_direction`) et le **remplissage par dégradé multicolore / multi-arrêts** sont en vigueur sur le chemin Vulkan de RTM — un dégradé multi-arrêts n'est plus moyenné en une seule couleur, mais prend le premier et le dernier arrêt et exécute un dégradé linéaire natif (voir `render/util.py:220-351`, test dédié `tests/test_gradient_fill_stops.py`). Seul `background_image` (remplissage par texture) ne prend pas effet sous RTM.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | couleur de remplissage |
| `fill_opacity` | `float \| None` | `None` | opacité du remplissage |
| `stroke_color` | `ManimColor \| None` | `None` | couleur du contour |
| `stroke_width` | `float \| None` | `None` | largeur du contour |
| `stroke_opacity` | `float \| None` | `None` | opacité du contour |
| `background_stroke_color` | `ManimColor \| None` | `None` | couleur du contour d'arrière-plan |
| `background_stroke_width` | `float \| None` | `None` | largeur du contour d'arrière-plan |
| `background_stroke_opacity` | `float \| None` | `None` | opacité du contour d'arrière-plan |
| `sheen_factor` | `float \| None` | `None` | intensité du sheen |
| `sheen_direction` | `array-like \| None` | `None` | direction du sheen |
| `background_image` | `str \| None` | `None` | chemin de l'image de texture d'arrière-plan — **le chemin Vulkan de RTM n'est pas relié pour cela, donc le renseigner n'a aucun effet visuel** |
| `family` | `bool` | `True` | si l'application s'étend aux sous-objets |

Lectures associées : `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)` : changer la couleur uniformément (un point d'entrée pratique qui affecte le remplissage et le contour à la fois, plus évident sur `Text`/`Dot` et similaires).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `color` | `ManimColor` | requis | la nouvelle couleur |
| `family` | `bool` | `True` | si l'application s'étend aux sous-objets |

Lectures associées : `get_color()`.

## Exemple

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # ManimCE equivalent: sq.set_stroke(...)
sq.set_color(GREEN)
```

Voir aussi : [Styles de VMobject (2)](07b-Styles-de-VMobject-2-opacité-reflet-et-gestion-des-chemins.md) · [Formes de base](01-Formes-de-base-1-arcs-cercles-et-points.md) · [Conteneurs et groupement](06-Conteneurs-VGroup-et-regroupement.md)